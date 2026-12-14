"""Reach-coherent shoulder fitting with a fixed steepest-descent graph."""
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.sparse import csr_matrix
from numba import njit
from .channel_network import forest
from .valley_sides import _fit, _project


def _paths(rec, area, locked, pitch):
    # Split at tributary junctions and after approximately 550 m. Count
    # physical path length, including diagonal steps, from the head.
    cols = area.shape[1]
    ids = np.flatnonzero((area>=.16) & ~locked)
    up = np.arange(rec.size)
    donors = np.flatnonzero(rec!=up)
    order = donors[np.argsort(area.ravel()[donors],kind='stable')]
    up[rec[order]] = order
    branches = np.bincount(rec[ids],minlength=rec.size)
    ids = ids[np.argsort(area.ravel()[ids],kind='stable')]
    group = np.full(rec.size,-1)
    length = np.zeros(rec.size)
    n = 0
    for i in ids:
        a = up[i]
        step = pitch*(1. if abs(i-a) in (1,cols) else np.sqrt(2.))
        if branches[i]!=1 or group[a]<0 or length[a]+step>550.:
            group[i] = n
            n += 1
        else:
            group[i] = group[a]
            length[i] = length[a]+step
    a,b = ids,ids
    for _ in range(max(1,round(165./pitch))):
        a,b = up[a],rec[b]
    dy,dx = a//cols-b//cols,a%cols-b%cols
    norm = np.hypot(dy,dx)
    y,x = np.divmod(ids,cols)
    width = (133.+54.*np.sqrt(area.ravel()[ids]))/pitch
    valid = (norm>0)&(np.minimum.reduce([y,x,area.shape[0]-1-y,cols-1-x])>2.1*width)
    ids = ids[valid]
    centres = np.array([y,x])[:,valid]
    normal = np.array([dx,-dy])[:,valid]/norm[valid]
    return ids,centres,normal,width[valid],np.unique(group[ids],return_inverse=True)[1].ravel()


def _geometry(p, normal, width, scale, angle):
    v = normal*np.cos(angle)+np.array([-normal[1],normal[0]])*np.sin(angle)
    return [p+sign*scale*width*v*r for sign in (-1.,1.) for r in (.30,1.,1.65)]


def _operator(h, ids, coords):
    # Bilinear rows for inside rise, slope change, and bank above bed.
    n = ids.size
    rr,cc,vv = [],[],[]
    for side in range(2):
        for k, weights in enumerate(((-1,1,0),(-1,2,-1),(0,1,0))):
            row = np.arange(n)+(side*3+k)*n
            if k==2:
                rr.append(row)
                cc.append(ids)
                vv.append(-np.ones(n))
            for j,gain in enumerate(weights):
                if not gain:continue
                r,c = coords[3*side+j]
                for dr in (0,1):
                    for dc in (0,1):
                        y,x = r.astype(int)+dr,c.astype(int)+dc
                        rr.append(row)
                        cc.append(y*h.shape[1]+x)
                        vv.append(gain*(1.-abs(r-y))*(1.-abs(c-x)))
    return csr_matrix((np.concatenate(vv),(np.concatenate(rr),np.concatenate(cc))),
                      shape=(6*n,h.size))


def _choose(probe, p, normal, width, group):
    # Choose one shared section frame per reach. Score the weakest bank
    # after the trial projection, with a penalty for unnecessary rotation.
    options = [(1.,0.),(.83,0.),(1.18,0.),(1.,-.21),(1.,.21)]
    costs = []
    for scale,angle in options:
        samples = [map_coordinates(probe,q,order=1) for q in _geometry(p,normal,width,scale,angle)]
        margin = np.minimum.reduce([np.minimum(b-a,2*b-a-c)
                                   for a,b,c in (samples[:3],samples[3:])])
        loss = np.maximum(0.,1.-margin)
        worst = np.zeros(group.max()+1)
        np.maximum.at(worst,group,loss)
        costs.append(.6*worst+.4*np.bincount(group,weights=loss)/np.bincount(group)
                     +abs(angle)+abs(scale-1.))
    choice = np.argmin(costs,axis=0)
    scale,angle = np.asarray(options)[choice[group]].T
    return _geometry(p,normal,width,scale,angle),np.bincount(choice,minlength=len(options)).tolist()


@njit
def _guard(a, start, rec, w):
    # Recheck rounded heights in the same order as forest. Each rollback
    # permanently fixes at least one more height, so termination is finite.
    changed = 0
    steps = (-w-1,-w,-w+1,-1,1,w-1,w,w+1)
    while True:
        previous = changed
        for i in range(a.size):
            if rec[i]==i:continue
            best, dest = 0., i
            for d in steps:
                dist = 1. if abs(d)==1 or abs(d)==w else np.sqrt(2.)
                slope = (a[i]-a[i+d])/dist
                if slope>best:
                    best,dest = slope,i+d
            if dest!=rec[i]:
                for d in (0,-w-1,-w,-w+1,-1,1,w-1,w,w+1):
                    if a[i+d]!=start[i+d]:
                        a[i+d]=start[i+d]
                        changed+=1
        if previous==changed:return changed


def solve(z, start, target, inside, seeds, editable, pitch, *, coupled=True):
    """Adapt sections by reach, or hold geometry fixed for the control."""
    if (z.ndim!=2 or any(h.shape!=z.shape or h.dtype!=np.float64 or
            not np.isfinite(h).all() for h in (z,start,target))
            or not np.isfinite(pitch) or pitch<=0 or min(z.shape)<3
            or any(m.shape!=z.shape or m.dtype!=bool for m in (inside,seeds,editable))
            or not inside.all() or not seeds[[0,-1]].all() or not seeds[:,[0,-1]].all()):
        raise ValueError('Expected finite bound panel and positive pitch')
    rec,counts,_ = forest(z,inside,seeds)
    area = counts.reshape(z.shape)*(pitch*pitch/1.e6)
    locked = seeds | ~editable | (area>=1.)
    if (not np.array_equal(start[locked],z[locked]) or not np.array_equal(target[locked],z[locked])
            or not np.array_equal(forest(start,inside,seeds)[0],rec)):
        raise ValueError('Inconsistent controls or starting graph')
    ids,p,normal,width,group = _paths(rec,area,locked,pitch)
    n = ids.size
    if not n:return start.copy(),dict(stations=0)
    mobile = (~locked).ravel().astype(float)
    dry = np.flatnonzero(~seeds.ravel())
    def project(u, sweeps):
        u[locked] = 0.
        _project(start.ravel(),u.ravel(),mobile,rec,dry,z.shape[1],sweeps)
    def blur(a,metres):
        return gaussian_filter(a.reshape(z.shape),metres/pitch)
    u = np.ascontiguousarray(target-start)
    project(u,18)
    probe = start+u
    coords,choices = _choose(probe,p,normal,width,group)
    if not coupled:
        coords = _geometry(p,normal,width,1.,0.)
        choices = [sum(choices),0,0,0,0]
    A = _operator(z,ids,coords)
    # The trial is a response estimate, not a feasibility certificate.
    # Bound requests by the observed response, keeping a modest positive
    # minimum for weak segments. Apply forces only where a bank falls short.
    requested = (A@target.ravel()).reshape(2,3,n)
    response = (A@probe.ravel()).reshape(2,3,n)
    floor = np.array([1.2,1.,3.])[:,None]
    goal = np.maximum(floor,np.minimum(requested,response+2.5))
    norm = np.maximum(blur(abs(A).T@np.ones(A.shape[0]),46.),.42*pitch/50.)
    u *= .45
    for step in range(10):
        h = start+u
        gap = np.clip(goal-(A@h.ravel()).reshape(2,3,n),0.,4.)
        weak = gap.max(axis=(0,1))
        worst = np.zeros(sum(choices))
        np.maximum.at(worst,group,weak)
        gain = 1.+.45*weak/np.maximum(.5,worst[group])
        force = gap*np.array([.75,.92,.95])[:,None]*gain
        push = blur(A.T@force.ravel(),46.)/norm
        grain = h-blur(h,48.)
        u += .80*push-.65*(grain-blur(grain,78.))-.09*blur(u,290.)
        project(u,7)
    visits = _fit(start.ravel(),u.ravel(),mobile,rec,dry,z.shape[1])
    # Keep the reach-scale inclination of the starting hills. Suppress
    # sub-bank chatter in the fitted displacement without blurring the
    # original shoulders. Recheck the profile against the same D8 rules.
    shoulder = blur(start,110.)-blur(start,390.)
    fine = u-blur(u,48.)
    u += .17*shoulder - .93*fine - .37*(start-blur(start,40.))
    u[locked] = 0.
    visits += _fit(start.ravel(),u.ravel(),mobile,rec,dry,z.shape[1])
    # Relax toward the original feasible heights to limit projection grain.
    result = np.ascontiguousarray(start+.58*u)
    rolled = _guard(result.ravel(),start.ravel(),rec,z.shape[1])
    graph,totals,_ = forest(result,inside,seeds)
    if not np.array_equal(rec,graph) or not np.array_equal(counts,totals):
        raise ValueError('Drainage changed')
    if not np.array_equal(result[locked],z[locked]):
        raise ValueError('Controls moved')
    return result,dict(stations=n,rolled=rolled,reach_choices=choices,visits=visits,
                       final_mae=float(np.mean(abs(A@(target-result).ravel()))))
