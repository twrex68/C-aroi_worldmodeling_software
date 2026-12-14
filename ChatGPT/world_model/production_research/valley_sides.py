"""Shape continuous valley flanks under a fixed steepest-descent graph."""
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from numba import njit

from .channel_network import forest


def _shape(z, area, fixed, pitch):
    def blur(h, metres):
        return gaussian_filter(h, metres/pitch)
    # Follow contours over longer distances than we cross them. Derive the
    # tangent from the smoothed slope rather than individual channel pixels.
    mid = blur(z, 110.)
    gy, gx = np.gradient(mid)
    norm = np.hypot(gy, gx)
    tangent = np.array([gx, -gy])/np.maximum(norm, .001)
    grid = np.indices(z.shape, dtype=float)
    flank = blur(z, 52.)
    traced = .4*flank
    for step, weight in ((85.,.21),(175.,.09)):
        for sign in (-1., 1.):
            coords = grid + sign*step/pitch*tangent
            traced += weight*map_coordinates(flank,coords,order=1,mode='nearest')

    # Where fine structure dominates, redistribute the peaks into a
    # continuous cross-slope profile. Retain long-wavelength hillside tilt.
    texture = blur(np.abs(z-flank), 170.)
    form = blur(np.abs(mid-blur(z,370.)), 170.)
    grain = np.clip((texture/(form+.5)-.065)/.22,0.,1.)
    channels = area>=.16
    if not channels.any():
        return np.zeros_like(z)
    dist = distance_transform_edt(~channels)*pitch
    small = (area>=.16)&(area<1.)
    if not small.any():
        return np.zeros_like(z)
    near = distance_transform_edt(~small)*pitch
    reach = np.exp(-.5*(near/420.)**2)
    # A rounded toe below a broad shoulder. Use the union of channels
    # across a junction, so two overlapping flanks cannot stack.
    toe = blur(1.-np.exp(-.5*(dist/158.)**2), 55.)
    bank = toe-blur(toe, 365.)
    valley = np.clip(traced-blur(traced, 375.),-14.,14.)
    target = (.52+.46*grain)*(traced-z) + .175*valley + 11.*reach*bank
    weight = np.maximum(grain,reach)
    target = np.clip(target*weight,-8.,8.)
    target[fixed] = 0.
    return target


@njit
def _project(z, u, movable, rec, ids, w, sweeps):
    """Project a signed displacement onto the original flow inequalities."""
    diag = np.sqrt(2.)
    offsets = (-w-1,-w,-w+1,-1,1,w-1,w,w+1)
    # For receiver r and competing neighbour j use
    # u[r] + (q-1)*u[i] - q*u[j] <= fall(r) - q*fall(j)
    # where q is the ratio of the two step lengths. Include j=i as a
    # separate strict fall constraint and never move a protected sample.
    for sweep in range(sweeps):
        for t in range(ids.size):
            i = ids[t if sweep%2==0 else ids.size-1-t]
            r = rec[i]
            dr = diag if abs(i-r)!=1 and abs(i-r)!=w else 1.
            fall = z[i]-z[r]
            for d in offsets:
                j=i+d
                if j==r:continue
                dj=diag if abs(d)!=1 and abs(d)!=w else 1.
                q=dr/dj
                slack=max(0.,fall-q*(z[i]-z[j]))
                excess=u[r]+(q-1.)*u[i]-q*u[j]-.985*slack
                if excess<=0.:continue
                denom=movable[r]+movable[i]*(q-1.)**2+movable[j]*q*q
                if denom>0.:
                    change=excess/denom
                    u[r]-=movable[r]*change
                    u[i]-=movable[i]*(q-1.)*change
                    u[j]+=movable[j]*q*change
            diff=u[r]-u[i]-.985*fall
            if diff>0.:
                step=diff/(movable[r]+movable[i])
                u[r]-=step*movable[r]
                u[i]+=step*movable[i]


@njit
def _fit(z, u, movable, rec, ids, w):
    _project(z, u, movable, rec, ids, w, 80)
    diag = np.sqrt(2.)
    # A remaining violation can always be resolved towards the known
    # feasible parent. Shrink only displacement terms opposing that link.
    # Each change invalidates at most the immediate neighbourhood.
    pending=np.zeros(z.size,np.bool_)
    pending[ids]=True
    queue=np.empty(z.size,np.int64)
    queue[:ids.size]=ids
    head=0
    tail=ids.size
    while head<tail:
        if head>500*ids.size:
            raise ValueError('Side projection did not converge')
        i=queue[head%queue.size]
        head+=1
        pending[i]=False
        r=rec[i]
        dr=diag if abs(i-r)!=1 and abs(i-r)!=w else 1.
        fall=z[i]-z[r]
        for d in (0,-w-1,-w,-w+1,-1,1,w-1,w,w+1):
            j=i+d
            if j==r:continue
            q=0. if d==0 else dr/(diag if abs(d)!=1 and abs(d)!=w else 1.)
            slack=max(0.,fall-q*(z[i]-z[j]))
            a,b,c=u[r],(q-1.)*u[i],-q*u[j]
            excess=a+b+c-.999*slack
            if excess<=0.:continue
            positive=max(0.,a)+max(0.,b)+max(0.,c)
            factor=max(0.,1.-(excess+.00001)/positive)
            for cell,term in ((r,a),(i,b),(j,c)):
                if term<=0.:continue
                u[cell]*=factor
                for step in (0,-w-1,-w,-w+1,-1,1,w-1,w,w+1):
                    p=cell+step
                    if rec[p]!=p and not pending[p]:
                        queue[tail%queue.size]=p
                        tail+=1
                        pending[p]=True
    return head


def _fair(h, area, pitch):
    # The constrained bed can leave one- or two-cell ridges at a bend.
    # Average curvature along the flank more strongly than across it.
    # The structure tensor remains usable at the crest of a ridge.
    def blur(field,length):
        return gaussian_filter(field,length/pitch)
    gy,gx=np.gradient(blur(h,60.),pitch)
    xx=blur(gx*gx,135.)
    yy=blur(gy*gy,135.)
    xy=blur(gx*gy,135.)
    total=xx+yy+1.e-8
    # Horizontally facing slopes have a north-south tangent.
    u=blur(h,40.)
    y,x=np.gradient(u)
    dy,dyx=np.gradient(y)
    dxy,dx=np.gradient(x)
    along=(xx*dy+yy*dx-xy*(dxy+dyx))/total
    across=dx+dy-along
    # Remove small irregularities from the final landform. The broader
    # band retains valley-side contrast without increasing regional tilt.
    mask=blur((area>=.16).astype(float),250.)
    activity=np.clip(mask/.045,0.,1.)
    bend=(50./pitch)**2
    change=.86*(u-h)+bend*(.62*along+.12*across)
    change+=.12*(blur(u,105.)-blur(u,280.))
    return np.clip(change,-4.,4.)*activity


def restore(z, inside, seeds, editable, pitch):
    """Return a new dry surface on a rectangular panel with bound perimeter."""
    if (z.ndim!=2 or z.dtype!=np.float64 or not np.isfinite(z).all()
            or not np.isfinite(pitch) or pitch<=0
            or any(a.shape!=z.shape or a.dtype!=bool for a in (inside,seeds,editable))
            or not inside.all() or not seeds[[0,-1]].all() or not seeds[:,[0,-1]].all()):
        raise ValueError('Expected finite heights, positive pitch and bound panel')
    rec,counts,_=forest(z,inside,seeds)
    area=counts.reshape(z.shape)*(pitch**2/1.e6)
    fixed=seeds | ~editable | (area>=1.)
    u=_shape(z,area,fixed,pitch).ravel()
    ids=np.flatnonzero(~seeds.ravel())
    visits=_fit(z.ravel(),u,(~fixed).ravel().astype(float),rec,ids,z.shape[1])
    first=z+u.reshape(z.shape)
    correction=np.ascontiguousarray(_fair(first,area,pitch))
    correction[fixed]=0.
    visits+=_fit(first.ravel(),correction.ravel(),(~fixed).ravel().astype(float),rec,ids,z.shape[1])
    result=first+correction
    u=result-z
    graph,totals,_=forest(result,inside,seeds)
    if not np.array_equal(rec,graph) or not np.array_equal(counts,totals):
        raise ValueError('Changed drainage graph')
    if not np.array_equal(result[fixed],z[fixed]):
        raise ValueError('Changed a fixed height')
    return result,dict(visits=visits,changed=int((result!=z).sum()),
                       range_m=[float(u.min()),float(u.max())])
