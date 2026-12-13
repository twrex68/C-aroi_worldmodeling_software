"""Reconstruct a dry alluvial belt around an immutable modern channel."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from numba import njit
from .floodplain import ease


def migration(axis, frame, radius, points, pitch):
    """Backtrack lateral motion with a lag between curvature and bank erosion.
    Evaluate distance to whole former paths, avoiding nearest-station seams.
    """
    step = np.median(np.linalg.norm(np.diff(axis, axis=0), axis=1))
    path = gaussian_filter1d(axis, 170/step, axis=0, mode='nearest')
    bend = frame[:, 2]
    # Erosion is strongest downstream of the bend apex. Backtracking moves
    # the earlier channel towards the inside of the present bend.
    memory = np.zeros(len(points))
    swale = np.zeros(len(points))
    for age in (.38, .74, 1.):
        lag = np.arange(len(path))-age*780/step
        forcing = np.interp(lag, np.arange(len(path)), bend)
        old = path + frame[:, :2]*(radius*age*9*forcing)[:, None]
        d, k = cKDTree(old).query(points)
        width = np.maximum(pitch*2, radius[k]*(1+age*.7))
        memory = np.maximum(memory, np.exp(-.5*(d/(width*2.1))**2))
        swale = np.maximum(swale, age*np.exp(-.5*(d/width)**2))
    return memory, swale


def relief(z, stage, distance, radius, depth, fabric, memory, swale, weight):
    """Retained terrace remnants, reworked bars and abandoned low courses."""
    off = np.maximum(0., distance-radius)
    u = off/radius
    inherited = np.tanh(.72*fabric)
    # Broad alluvium follows earlier occupation. A surviving surface between
    # courses can reach the river as a high cutbank.
    shelf = ease((u-1.6+2.8*inherited)/5.5)
    remnant = (1-memory)*(.6+.4*inherited)
    riser = ease((u+.8+1.7*inherited-3.6*memory)/1.65)
    scarp = (1.25+.60*inherited)*(1-.72*memory)
    bank = scarp*(.78+.32*np.exp(-u)) + .45*(1-np.exp(-u))
    high = riser*(.42+.85*remnant)+shelf*(.63+.35*inherited)
    relative = .19+depth*(bank+high-.34*swale)
    share = weight*(1-ease((u-9)/9))
    return np.where((distance>=radius)&(share>0),
                    z+share*(stage+np.maximum(.16,relative)-z), z)


@njit(boundscheck=True)
def _project(base, target, editable, valid, wet, steps):
    """Project heights onto the parent's strict D8 receiver inequalities.

    For every competing neighbour k of i, the old receiver j must still
    maximize (z_i-z_j)/length_ij. The projection moves only editable land.
    A small strict margin protects against floating-point ties.
    """
    h,w = base.shape
    out = target.copy().ravel()
    z = base.ravel()
    move = editable.ravel()
    offsets = (-w-1,-w,-w+1,-1,1,w-1,w,w+1)
    lengths = (np.sqrt(2.),1.,np.sqrt(2.),1.,1.,np.sqrt(2.),1.,np.sqrt(2.))
    # Compact the constraint list to the editable corridor and its halo.
    n = int(move.sum())
    ids = np.empty((max(1,n*72),3),np.int32)
    co = np.empty((len(ids),5))
    m = 0
    for i in np.flatnonzero(valid & ~wet):
        if i<w or i>=h*w-w or i%w==0 or i%w==w-1:
            continue
        best = 0.
        j = -1
        length = 1.
        active = move[i]
        for a in range(8):
            k = i+offsets[a]
            if not valid.flat[k]:
                continue
            active = active or move[k]
            drop = (z[i]-z[k])/lengths[a]
            if drop > best:
                j,best,length = k,drop,lengths[a]
        if not active:
            continue
        assert j>=0
        for a in range(9):
            k = i if a==8 else i+offsets[a]
            if k==j or not valid.flat[k]:
                continue
            r = 0. if a==8 else length/lengths[a]
            ci = (1.-r) if move[i] else 0.
            cj = -1. if move[j] else 0.
            ck = r if move[k] else 0.
            norm = ci*ci+cj*cj+ck*ck
            if norm==0:
                continue
            assert m<len(ids)
            ids[m,0],ids[m,1],ids[m,2] = i,j,k
            co[m,0],co[m,1],co[m,2],co[m,3] = ci,cj,ck,r
            co[m,4] = 1.42/norm
            m+=1
    active_rows = np.arange(m)
    count = m
    for iteration in range(steps):
        if iteration%20==0 or count==0:
            count = m
            for t in range(m):
                active_rows[t] = t
        left = 0
        worst = 0.
        for t in range(count):
            a = active_rows[t]
            i,j,k = ids[a,0],ids[a,1],ids[a,2]
            err = 1.e-5-(out[i]-out[j])+co[a,3]*(out[i]-out[k])
            if err > 0:
                worst = max(worst,err)
                adj = err*co[a,4]
                out[i] += adj*co[a,0]
                out[j] += adj*co[a,1]
                out[k] += adj*co[a,2]
            if err > -1.e-4:
                active_rows[left] = a
                left+=1
        if worst<1.e-6 and count==m:
            break
        count = left
    return out.reshape(base.shape)


def constrain(base, target, editable, valid, wet):
    """Keep an immutable two-cell halo. Retreat locally if a tie persists."""
    from scipy.ndimage import binary_dilation, distance_transform_edt
    move = editable & valid & ~wet
    move[:2] = move[-2:] = False
    move[:, :2] = move[:, -2:] = False
    belt = binary_dilation(move, structure=np.ones((3,3))) & valid & ~wet
    y,x = np.nonzero(belt)

    def receivers(z):
        best = np.zeros(len(y))
        code = np.zeros(len(y),np.int8)
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if dy==dx==0:
                    continue
                slope = (z[y,x]-z[y+dy,x+dx])/(50*np.hypot(dy,dx))
                take = valid[y+dy,x+dx] & (slope>best)
                code[take] = 3*dy+dx
                best[take] = slope[take]
        return code

    original = receivers(base)
    assert np.all(original)
    current = np.where(move,target,base)
    for attempt in range(12):
        current = _project(base,current,move,valid,wet,3000 if attempt==0 else 550)
        bad = receivers(current)!=original
        if not np.any(bad):
            return current
        safe = np.ones_like(valid)
        safe[y[bad],x[bad]] = False
        d = distance_transform_edt(safe)
        radius = 2**(attempt//2+1)
        move &= d>radius
        blend = ease((d-radius)/max(6,radius))
        current = np.where(move,base+blend*(current-base),base)
    raise ArithmeticError('Could not preserve the original drainage graph')
