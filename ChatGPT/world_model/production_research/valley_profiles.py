"""Continuous reach profiles on a fixed drainage template, in metres."""
import numpy as np
from scipy.ndimage import gaussian_filter
from numba import njit
from .channel_network import forest
from .valley_sides import _fit


@njit
def _sweep(area, rec, ids, gy, gx, pitch):
    rows, cols = area.shape
    donor = np.arange(area.size)
    for i in range(area.size):
        j = rec[i]
        if i != j and (donor[j] == j or area.flat[i] > area.flat[donor[j]]):
            donor[j] = i
    weights = np.zeros_like(area)
    offsets = np.zeros_like(area)
    steps = max(1, round(155./pitch))
    radius = int(np.ceil(400./pitch))
    for i in ids:
        # Estimate the reach direction and subcell centre from the dominant
        # upstream branch and the downstream path. Short heads taper out.
        a, b = i, i
        cy, cx = float(i//cols), float(i%cols)
        for k in range(steps):
            a, b = donor[a], rec[b]
            cy += a//cols + b//cols
            cx += a%cols + b%cols
        dy, dx = a//cols-b//cols, a%cols-b%cols
        length = np.hypot(dy,dx)
        if length == 0.:
            continue
        ty, tx = dy/length, dx/length
        y, x = i//cols, i%cols
        cy = .6*y + .4*cy/(1+2*steps)
        cx = .6*x + .4*cx/(1+2*steps)
        flow = np.sqrt(area.flat[i])
        # The local cross-valley tilt shifts the shoulder of the lower bank
        # outward. Blend both flanks into the regional surface beyond it.
        tilt = np.tanh((gy[y,x]*tx-gx[y,x]*ty)/.042)
        width = 144. + 51.*flow
        depth = (6.5 + 2.*flow)*min(1., (area.flat[i]-.085)/.09)
        for r in range(max(0,y-radius), min(rows,y+radius+1)):
            for c in range(max(0,x-radius), min(cols,x+radius+1)):
                along = ((r-cy)*ty+(c-cx)*tx)*pitch
                cross = ((r-cy)*tx-(c-cx)*ty)*pitch
                d = abs(cross)/(width*(1.-.17*tilt*np.tanh(cross/65.)))
                if d >= 2. or abs(along) >= 300.:
                    continue
                s = min(1., d)
                rise = s*s*(3.-2.*s)
                outer = max(0.,d-1.)
                fade = 1.-outer*outer*(3.-2.*outer)
                w = np.exp(-.5*(along/100.)**2)*fade*pitch/250.
                offsets[r,c] += w*depth*(rise-.73)
                weights[r,c] += w
    return offsets/np.maximum(weights, .85)


def construct(z, inside, seeds, editable, pitch, template=None):
    """Return terrain, the unconstrained profile proposal and solver counts."""
    if (z.ndim != 2 or z.dtype != np.float64 or not np.isfinite(z).all()
            or not np.isfinite(pitch) or pitch <= 0
            or any(a.shape != z.shape or a.dtype != bool for a in (inside,seeds,editable))
            or not inside.all() or not seeds[[0,-1]].all() or not seeds[:,[0,-1]].all()):
        raise ValueError('Expected finite heights, positive pitch and bound panel')
    rec, counts, _ = forest(z, inside, seeds)
    if template is not None:
        if template.shape != z.shape or not np.array_equal(template[seeds], z[seeds]):
            raise ValueError('Incompatible drainage controls')
        ref, _, _ = forest(template, inside, seeds)
        if not np.array_equal(rec, ref):
            raise ValueError('Incompatible drainage template')
        rec = ref
    area = counts.reshape(z.shape)*(pitch*pitch/1.e6)
    locked = seeds | ~editable | (area >= 1.)
    ids = np.flatnonzero((area > .085) & ~locked)
    # Taper into feeders only on panels containing eligible minor valleys.
    if not np.any((area >= .16) & ~locked):
        return z.copy(), z.copy(), dict(visits=0, changed=0)
    def blur(h, length):
        return gaussian_filter(h, length/pitch)
    broad = blur(z, 300.)
    gy,gx = np.gradient(broad, pitch)
    profile = _sweep(area, rec, ids, gy, gx, pitch)
    # Build the entire proposed landscape before projecting any cell.
    # Suppress pixel texture while keeping mid-scale interfluve relief.
    base = blur(z, 61.)
    proposal = base + .08*(base-blur(base,170.)) + blur(profile,32.)
    proposal[locked] = z[locked]
    delta = np.ascontiguousarray(proposal-z)
    visits = _fit(z.ravel(), delta.ravel(), (~locked).ravel().astype(float),
                  rec, np.flatnonzero(~seeds.ravel()), z.shape[1])
    # Penalize fine-scale constraint error, retaining the designed curvature
    # of the section itself. Reproject against the original feasible surface.
    error = (z+delta)-proposal
    delta -= 1.12*(error-blur(error, 53.))
    delta[locked] = 0.
    visits += _fit(z.ravel(), delta.ravel(), (~locked).ravel().astype(float),
                   rec, np.flatnonzero(~seeds.ravel()), z.shape[1])
    result = z+delta
    graph, totals, _ = forest(result, inside, seeds)
    if not np.array_equal(rec,graph) or not np.array_equal(counts,totals):
        raise ValueError('Changed drainage')
    if not np.array_equal(result[locked],z[locked]):
        raise ValueError('Changed protected heights')
    return result, proposal, dict(visits=visits, changed=int((delta != 0.).sum()),
                                   stations=int(ids.size))


def restore(*args):
    h, _, info = construct(*args)
    return h, info
