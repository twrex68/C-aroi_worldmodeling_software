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
def drain(z,valid,wet,grade=None):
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
                rise=.0005 if grade is None else grade.flat[j]
                flat[j]=max(flat[j],level+rise)
                heappush(q,(flat[j],np.int64(j)))
    assert seen.all()
    return flat.reshape(z.shape)




def fabric(shape, pitch, rng, scales):
    value=np.zeros(shape)
    for length,amplitude in scales:
        layer=gaussian_filter(rng.standard_normal(shape),length/pitch)
        value+=amplitude*(layer-layer.mean())/max(1.e-9,layer.std())
    return value


def landscape(axis, radius, stage, depth, station, inherited, pitch, seed, *, noise_field=fabric):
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
    broad=noise_field(shape,pitch,rng,[(2400,1.),(980,.58),(380,.26)])
    small=noise_field(shape,pitch,rng,[(490,1.),(180,.54),(85,.27),(36,.105)])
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
    bench=(18+9*rock+3.1*small)*terrace
    # Free-draining levees and an inset low strip on the sheltered bank.
    cut=ease(.51-.66*inside+.27*rock)
    bank=depth[station]*(.56+4.2*cut)*np.exp(-u/(r*(2.8+.52*inside)))
    plain=(8.4+.0038*u+3.8*rock+2.65*small-8.1*swale)*(1-np.exp(-u/230))
    relative=(bank+plain+bench+hills).clip(.22)
    return stage[station]+relative, lower


@njit
def incise(z,valid,wet,order,strength,original):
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
    # Mix excavation and alluviation where a closed basin would otherwise
    # turn into a large flat spill surface. Downstream excavation propagates
    # along the valley and is spread across slopes by transport below.
    result=a.copy()
    limit=original.ravel().copy()
    for i in order[::-1]:
        j=dest[i]
        if j>=0 and not wet.flat[j]:
            limit[j]=min(limit[j],limit[i]-.003*length[i])
    source=.6*a+.4*limit
    for i in order:
        j=dest[i]
        if j>=0:
            power=strength.flat[i]*min(38.,np.sqrt(area[i]))/length[i]
            result[i]=(source[i]+power*result[j])/(1+power)
    return result.reshape(z.shape)


def dissect(ground,stage,wet,valid,wall,pitch,cycles=8):
    """Alternate runoff incision and hillslope transport on a padded patch."""
    mask=np.pad(valid,1)
    water=np.pad(wet&valid,1)
    a=np.pad(np.where(wet,stage,ground),1)
    strength=np.pad((.036+.139*wall),1)
    ids=np.flatnonzero(mask)
    assert water.any()
    # A spatially varying positive grade keeps spill flats from routing
    # down long grid diagonals. It is a minimum fall per sample in metres.
    texture=ground-gaussian_filter(ground,135/pitch)
    fall=np.pad(.016+(.22+.35*wall)*(.85+.65*np.tanh(texture/3.)),1)
    diffusion=np.pad(.115+.19*wall,1)
    for _ in range(cycles):
        fixed=drain(a,mask,water,fall)
        order=ids[np.argsort(fixed.ravel()[ids],kind='stable')]
        cut=incise(fixed,mask,water,order,strength,a)
        # Blend eroded relief across nearby slopes, leaving wet stages fixed.
        z=np.where(mask,cut,0.)
        mean=gaussian_filter(z,70/pitch)/np.maximum(gaussian_filter(mask.astype(float),70/pitch),1.e-9)
        a=np.where(mask&~water,(.8-diffusion)*cut+diffusion*mean+.20*a,a)
    return a[1:-1,1:-1]


def boundary_grade(z,valid,wet):
    """Keep inflow contacts at or below the old ground on lateral edges."""
    for col in (0,z.shape[1]-1):
        line=z[:,col]
        wet_rows=np.flatnonzero(wet[:,col])
        if not wet_rows.size:
            continue
        for edge,step in [(wet_rows[0],-1),(wet_rows[-1],1)]:
            rows=np.arange(edge+step,len(line) if step>0 else -1,step)
            rows=rows[valid[rows,col]]
            # The inner bank stays above its own water. Propagate upper
            # bounds inwards, retaining the old height wherever feasible.
            if rows.size:
                grade=.001*np.arange(1,len(rows)+1)
                cap=np.minimum.accumulate((line[rows]-grade)[::-1])[::-1]+grade
                line[rows]=np.maximum(cap,line[edge]+grade)


def contact_grade(raw,valid,wet,col,grade=None):
    """Drain both sides independently, then match the two contact columns.

    A shared dry profile prevents a lower diagonal in the other district.
    Each side must retain an exit into its own interior or water.
    """
    left,right=col-1,col
    pair=valid[:,left]&valid[:,right]&~(wet[:,left]|wet[:,right])
    separate=valid.copy()
    separate[pair,left]=False
    separate[pair,right]=False
    fixed=drain(raw,separate,wet,grade)
    common=.5*(raw[pair,left]+raw[pair,right])
    for c in (left-1,right+1):
        line=np.where(valid[:,c],fixed[:,c],np.inf)
        exit_z=np.minimum(np.minimum(np.roll(line,1),np.roll(line,-1)),line)
        common=np.maximum(common,exit_z[pair]+.001)
    assert np.isfinite(common).all()
    fixed[pair,left]=common
    fixed[pair,right]=common
    # A stepped shoreline may present an opposite-bank water pixel
    # diagonally. Keep the adjacent same-district path steeper.
    for c,other in ((left,right),(right,left)):
        for y in np.flatnonzero(valid[:,c]&~wet[:,c]&wet[:,other]):
            for step in (-1,1):
                if pair[y+step] and wet[y-step,c]:
                    high=fixed[y+step,c]
                    cap=high-(high-fixed[y,other])/np.sqrt(2.)-.002
                    if cap>fixed[y-step,c]+.001:
                        fixed[y,c]=min(fixed[y,c],cap)
    return fixed
