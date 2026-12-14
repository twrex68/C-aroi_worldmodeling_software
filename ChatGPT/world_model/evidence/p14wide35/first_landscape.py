"""A bounded valley landscape around a prescribed graded river.

All lengths in metres. No world coordinates or named reach exceptions.
The uplift, migration and incision laws are illustrative, not calibrated.
"""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.spatial import cKDTree
from numba import njit
from .floodplain import bend_frame, ease
from heapq import heappop, heappush

@njit
def drain(z,valid,wet):
    """Find minimum local lift to give every bank cell a strict descent to water."""
    flat=z.ravel().copy()
    w=z.shape[1]
    seen=~valid.ravel().copy()
    q=[(0.,np.int64(-1))]
    heappop(q)
    for i in np.flatnonzero(wet):
        seen[i]=True
        heappush(q,(flat[i],np.int64(i)))
    while q:
        level,i=heappop(q)
        for d in (-w-1,-w,-w+1,-1,1,w-1,w,w+1):
            j=i+d
            if not seen[j]:
                seen[j]=True
                flat[j]=max(flat[j],level+.0005)
                heappush(q,(flat[j],np.int64(j)))
    assert seen.all()
    return flat.reshape(z.shape)




def fabric(shape, pitch, rng, scales):
    value=np.zeros(shape)
    for length,amplitude in scales:
        layer=gaussian_filter(rng.standard_normal(shape),length/pitch)
        value+=amplitude*(layer-layer.mean())/max(1.e-9,layer.std())
    return value


def landscape(axis, radius, stage, depth, station, inherited, pitch, seed):
    """Broad irregular valley margins, inset terraces, relict belts and bars."""
    rng=np.random.default_rng(seed)
    shape=station.shape
    y,x=np.indices(shape)
    path=axis*pitch
    frame=bend_frame(path,pitch)
    r=radius[station]
    d=np.hypot(y-axis[station,0],x-axis[station,1])*pitch
    u=(d-r).clip(0)
    side=((y-axis[station,0])*frame[station,0]+(x-axis[station,1])*frame[station,1])*pitch
    bend=gaussian_filter(frame[station,2],9.)
    inside=bend*np.tanh(side/r)
    broad=fabric(shape,pitch,rng,[(2400,1.),(980,.58),(380,.26)])
    small=fabric(shape,pitch,rng,[(490,1.),(180,.54),(85,.27),(36,.105)])
    rock=.5*np.tanh(inherited/2.)+.5*np.tanh(broad)
    # The valley walls follow the long wavelength corridor. Do not extend
    # each modern meander across the upland.
    corridor=gaussian_filter(d,1400/pitch)
    width=3200-1370*rock+530*inside
    rim=corridor-width+300*small
    lower=ease((rim+900)/1650)
    upper=ease((rim-700)/3550)
    high=upper*(75+36*rock+22*broad+11*small)+lower*(28+10*rock+5*small)
    hills=high.clip(0)+.0022*rim.clip(0)
    # Older lateral positions are displaced toward the inner bank and
    # upstream of the current bend. Use continuous paths for swales.
    p=gaussian_filter1d(path,130/pitch,axis=0)
    points=np.stack((y,x),axis=-1)*pitch
    lag=np.arange(len(p))
    swale=np.zeros(shape)
    for age in (.52,1.):
        forcing=np.interp(lag-age*920/pitch,lag,frame[:,2])
        line=p+frame[:,:2]*(age*radius*13*forcing)[:,None]
        dist=cKDTree(line).query(points)[0]
        swale=np.maximum(swale,np.exp(-.5*(dist/(r*(.63+age*.33)))**2))
    terrace=ease((u-1300+550*rock-600*inside+165*small)/420)
    bench=(9+4*rock+1.4*small)*terrace
    # Free-draining levees and an inset low strip on the sheltered bank.
    cut=ease(.51-.66*inside+.27*rock)
    bank=depth[station]*(.24+1.94*cut)*np.exp(-u/(r*(1.5+.52*inside)))
    plain=(3.6+.0019*u+1.85*rock+1.1*small-2.7*swale)*(1-np.exp(-u/230))
    relative=(bank+plain+bench+hills).clip(.22)
    return stage[station]+relative, lower


@njit
def incise(z,valid,wet,order,strength):
    """Implicit stream power step on a strict downhill forest."""
    h,w=z.shape
    a=z.ravel()
    dest=np.full(a.size,-1,np.int32)
    area=np.ones(a.size)
    length=np.zeros(a.size)
    for i in order[::-1]:
        if wet.flat[i]:
            continue
        best=0.
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                j=i+dy*w+dx
                if j==i or not valid.flat[j]:
                    continue
                step=1.4142135623730951 if dx*dy else 1.
                slope=(a[i]-a[j])/step
                if slope>best:
                    best=slope
                    dest[i]=j
                    length[i]=step
        assert dest[i]>=0
        area[dest[i]]+=area[i]
    result=a.copy()
    for i in order:
        j=dest[i]
        if j>=0:
            power=strength.flat[i]*np.sqrt(area[i])/length[i]
            result[i]=(a[i]+power*result[j])/(1+power)
    return result.reshape(z.shape)


def dissect(ground,stage,wet,valid,wall,pitch,cycles=8):
    """Alternate runoff incision and hillslope transport on a padded patch."""
    mask=np.pad(valid,1)
    water=np.pad(wet&valid,1)
    a=np.pad(np.where(wet,stage,ground),1)
    strength=np.pad((.038+.135*wall),1)
    ids=np.flatnonzero(mask)
    assert water.any()
    for _ in range(cycles):
        fixed=drain(a,mask,water)
        order=ids[np.argsort(fixed.ravel()[ids],kind='stable')]
        cut=incise(fixed,mask,water,order,strength)
        # Blend eroded relief across nearby slopes, leaving wet stages fixed.
        z=np.where(mask,cut,0.)
        mean=gaussian_filter(z,54/pitch)/np.maximum(gaussian_filter(mask.astype(float),54/pitch),1.e-9)
        a=np.where(mask&~water,.56*cut+.26*mean+.18*a,a)
    return a[1:-1,1:-1]
