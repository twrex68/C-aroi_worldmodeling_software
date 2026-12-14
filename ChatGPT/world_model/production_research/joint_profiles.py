"""Fit bilateral rise on a fixed network inside the drainage projection."""
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.sparse import csr_matrix
from .channel_network import forest
from .valley_sides import _fit, _project


def _sections(rec, area, locked, pitch, bend=False):
    """Two linear rise operators per station with one shared floor sample."""
    ids = np.flatnonzero((area >= .16) & ~locked)
    donors = np.flatnonzero(rec != np.arange(rec.size))
    upstream = np.arange(rec.size)
    order = donors[np.argsort(area.ravel()[donors],kind='stable')]
    upstream[rec[order]] = order
    a, b = ids, ids
    for _ in range(max(1, round(185./pitch))):
        a, b = upstream[a], rec[b]
    rows, cols = area.shape
    y, x = np.divmod(ids, cols)
    dy, dx = a//cols-b//cols, a%cols-b%cols
    length = np.maximum(np.hypot(dy,dx), 1.)
    # Integrate a short span of each bank with bilinear weights. Reject
    # truncated sections instead of folding them onto a panel boundary.
    span = (144. + 51.*np.sqrt(area.ravel()[ids]))/pitch
    ok = (np.minimum.reduce([y,x,rows-1-y,cols-1-x]) > 1.85*span)
    source = np.flatnonzero(ok)
    bed = ids[ok]
    rid = np.arange(bed.size)
    col, row, coeff = [], [], []
    for side,sign in enumerate((-1.,1.)):
        k = rid + side*bed.size
        row.append(k)
        col.append(bed)
        coeff.append(np.zeros(bed.size) if bend else -np.ones(bed.size))
        samples = ((.28,-.5),(.91,1.),(1.54,-.5)) if bend else ((.78,1/3),(1.,1/3),(1.22,1/3))
        for scale, gain in samples:
            step = sign*span*scale/length
            r, c = (y+dx*step)[source], (x-dy*step)[source]
            for dr in (0,1):
                for dc in (0,1):
                    rr, cc = r.astype(int)+dr, c.astype(int)+dc
                    row.append(k)
                    col.append(rr*cols+cc)
                    coeff.append((1.-abs(r-rr))*(1.-abs(c-cc))*gain)
    return csr_matrix((np.concatenate(coeff),(np.concatenate(row),np.concatenate(col))),
                      shape=(2*bed.size,area.size))


def solve(z, start, target, inside, seeds, editable, pitch, *, coupled=True):
    """Use feasible start and fixed proposal. Disable coupling for a matched control."""
    if (z.ndim!=2 or any(h.shape!=z.shape or h.dtype!=np.float64 or
            not np.isfinite(h).all() for h in (z,start,target))
            or not np.isfinite(pitch) or pitch<=0 or min(z.shape)<3
            or any(m.shape!=z.shape or m.dtype!=bool for m in (inside,seeds,editable))
            or not inside.all() or not seeds[[0,-1]].all() or not seeds[:,[0,-1]].all()):
        raise ValueError('Expected a finite bound panel and positive pitch')
    rec, counts, _ = forest(z,inside,seeds)
    area = counts.reshape(z.shape)*(pitch*pitch/1.e6)
    locked = seeds | ~editable | (area>=1.)
    if (not np.array_equal(start[locked],z[locked]) or
            not np.array_equal(target[locked],z[locked]) or
            not np.array_equal(forest(start,inside,seeds)[0],rec)):
        raise ValueError('Inconsistent controls or starting graph')
    A = _sections(rec,area,locked,pitch)
    if not A.shape[0]:
        return start.copy(), dict(stations=0)
    def blur(h, metres):
        return gaussian_filter(h,metres/pitch)
    def spread(v):
        return blur(v.reshape(z.shape),65.)
    weight = np.maximum(spread(abs(A).T@np.ones(A.shape[0])), .22*pitch/50.)
    B = _sections(rec,area,locked,pitch,bend=True)
    bend_weight = np.maximum(spread(abs(B).T@np.ones(B.shape[0])), .22*pitch/50.)
    mobile = (~locked).ravel().astype(float)
    dry = np.flatnonzero(~seeds.ravel())
    u = np.ascontiguousarray(start-z)
    # Alternate bounded bank-error descent and D8 half-space projections.
    # The transpose puts opposing adjustments on both shoulders and their
    # common bed. Spatial averaging shares the load along adjoining sections.
    for step in range(10):
        h = z+u
        residual = target-h
        force = np.clip(A@residual.ravel(),-5.,5.)
        joint = spread(A.T@force)/weight
        # Damp pixel grain with a scale-selective penalty. Keep the broad
        # form anchored to the input, including away from tributaries.
        grain = h-blur(h,39.)
        update = .10*residual - .70*(grain-blur(grain,65.)) - .12*blur(u,290.)
        if coupled:
            curvature = spread(B.T@np.clip(B@residual.ravel(),-3.,3.))/bend_weight
            update += (.51*joint + .63*curvature)*min(1.,(11-step)/3.)
        u += update
        u[locked] = 0.
        _project(z.ravel(),u.ravel(),mobile,rec,dry,z.shape[1],8)
    visits = _fit(z.ravel(),u.ravel(),mobile,rec,dry,z.shape[1])
    # Tight D8 ties introduce short-wavelength deviations at the final
    # feasibility step. Penalize this error against the same design in
    # both arms of the comparison, then enforce the original links.
    fitted = u.copy()
    error = (z+u)-target
    u -= 1.1*(error-blur(error,52.)) + .30*((z+u)-blur(z+u,41.))
    u[locked] = 0.
    visits += _fit(z.ravel(),u.ravel(),mobile,rec,dry,z.shape[1])
    # Both iterates satisfy the same linear link constraints. Relax the
    # final correction to preserve some of the directly fitted slope.
    result = z + (.25*fitted + .75*u)
    result[locked] = z[locked]
    graph, totals, _ = forest(result,inside,seeds)
    if not np.array_equal(rec,graph) or not np.array_equal(counts,totals):
        raise ValueError('Drainage changed')
    if not np.array_equal(result[locked],z[locked]):
        raise ValueError('Controls moved')
    def bank_error(h):
        return float(np.mean(np.abs(A@(target-h).ravel())))
    return result,dict(stations=A.shape[0]//2, coupled=coupled, visits=visits,
                       start_mae=bank_error(start), final_mae=bank_error(result))
