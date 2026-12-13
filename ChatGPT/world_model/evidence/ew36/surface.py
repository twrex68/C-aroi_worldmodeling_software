"""Continuous bank and thalweg construction on the native lower plain chart."""
import heapq
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

DIR=((-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1))
R=10512070.
def smooth(t):
    u=np.clip(t,0,1);return u*u*(3-2*u)

def stationed(g,source):
    s=g['s'];raw=g['p'];base=ndimage.gaussian_filter1d(raw,22,axis=0,mode='nearest')
    normal=np.gradient(base,axis=0);normal=np.column_stack((-normal[:,1],normal[:,0]));normal/=np.linalg.norm(normal,axis=1)[:,None]
    phase=s/2230.+.8*np.sin(s/4400.+1.2)
    offset=390*np.sin(phase+.15)+145*np.sin(s/1060.-.9*np.cos(s/2900.))+42*np.cos(s/530.+.2)
    taper=smooth(-s/3100)*smooth((s-s[0])/1200)
    line=raw+(base-raw+offset[:,None]*normal)*taper[:,None]
    # Round the final eastward bend while honoring the signed water face exactly.
    mouthbend=smooth(-s/390.)*(1.-smooth(-s/2800.))
    line+=(base-raw)*mouthbend[:,None]
    mx,my=g['mx'],g['my'];af=g['frame'];rr,cc=g['gap'];lon0=af.c+cc*af.a;lat0=af.f+rr*af.e
    def nyx(xy):
        lat=lat0+xy[...,1]/my;lon=lon0+xy[...,0]/mx;origin,step=source['origin'],source['step']
        return np.stack(((lat-origin[0])/step[0],(lon-origin[1])/step[1]),axis=-1)
    def classes(xy):
        ids=np.floor(nyx(xy)+.5).astype(int)-source['bbox'][:2];y,x=ids[...,0],ids[...,1]
        return source['cls'][y,x],source['lid'][y,x]
    oldcl,_=classes(raw);cl,_=classes(line)
    for _ in range(15):
        bad=(s<-1.e-6)&(cl<4)
        if not np.any(bad):break
        if np.any(oldcl[bad]<4):raise ValueError('Signed upstream guide assigned to historical hydrologic feature')
        line[bad]=.5*(line[bad]+raw[bad]);cl,_=classes(line)
    assert np.all((s>=0)|(cl>=4));end=int(np.flatnonzero(s==0)[0]);assert np.array_equal(line[end],raw[end])
    # Exact projections onto incident segments avoid rasterized nearest-station steps.
    xy=g['xy'];dist,idx=cKDTree(line).query(xy);best=dist.copy();along=s[idx].copy();side=np.zeros(idx.shape)
    for j in [np.maximum(0,idx-1),np.minimum(len(s)-2,idx)]:
        a=line[j];v=line[j+1]-a;q=xy-a;d2=np.sum(v*v,axis=2);t=np.clip(np.sum(q*v,axis=2)/np.maximum(d2,1.e-15),0.,1.)
        rem=q-t[...,None]*v;ds=np.linalg.norm(rem,axis=2);take=ds<=best+1.e-9
        along[take]=(s[j]+t*(s[j+1]-s[j]))[take];best[take]=ds[take];side[take]=np.sign((v[...,0]*rem[...,1]-v[...,1]*rem[...,0])[take])
    return line,along,best,side,nyx(xy),classes(xy)[0],classes(xy)[1]

def lift(values,active,seed,epsilon,diagonal_wet=False):
    """Minimal elevations allowing a strictly descending D8 path to an existing fixed receiver."""
    h,w=values.shape;out=values.copy();queue=[(float(values[y,x]),int(y),int(x)) for y,x in zip(*np.nonzero(seed))];heapq.heapify(queue)
    seen=seed.copy();walk=active|seed
    while queue:
        z,y,x=heapq.heappop(queue)
        for dy,dx in DIR:
            a,b=y+dy,x+dx
            if not (0<=a<h and 0<=b<w) or seen[a,b] or not active[a,b]:continue
            if diagonal_wet and dy and dx and not(walk[y,b] and walk[a,x]):continue
            seen[a,b]=True;out[a,b]=max(values[a,b],z+epsilon*(1.4142135623730951 if dy and dx else 1.))
            heapq.heappush(queue,(float(out[a,b]),a,b))
    assert seen[active].all(),('unconnected',np.count_nonzero(active&~seen));return out

def render(g,source,ordinary,kd,ks):
    s=g['s'];line,along,d,side,idx,cl,lid=stationed(g,source)
    h,w=ordinary.shape;i,j=g['gap'];box=np.zeros(d.shape,bool);box[i:i+h,j:j+w]=True
    rawstage=np.interp(along,s,g['z']);width=580.+73*np.sin(along/4400+.6)+48*np.sin(along/1750.-.5)+23*side*np.cos(along/2410.)
    inlet=(along>s[0]+5.)&(along<s[-1]-.1)
    # The offshore extension stays inside the original marine cell east of the authored face.
    onsea=(cl==0)&(lid==0);salt=(np.floor(idx[...,0]+.5)==2336)&(np.floor(idx[...,1]+.5)==7136)&onsea
    wet=(d<width)&inlet&(((~onsea)&(along<=0)&(cl>=3)&(lid==0))|(salt&(along>-1500.)))
    assert not np.any(wet&np.isfinite(kd)) and not np.any(wet&np.isfinite(ks))
    marine=wet&salt;fresh=wet&~marine;assert marine.any() and fresh.any()
    w0=np.where(marine,0.,np.where(fresh,np.maximum(rawstage,1.e-6),np.nan))
    wave=lift(w0,fresh,marine,2.e-8,True);delta=wave[fresh]-w0[fresh]
    assert delta.max()<.045,('water-fix',delta.max())
    ebb=-30.0+(s[-1]-np.clip(along,s[0],s[-1]))*.000055
    # Continuous asymmetric bars and erosional outer banks. Sharp turns do not produce bed raking.
    signed=side*d/width
    bend=np.sin(along/1830.+.9*np.cos(along/3300.))
    shift=.17*bend+.035*np.sin(along/640.+1.6)
    t=np.clip(np.abs(signed-shift)/(1.-np.sign(signed-shift)*shift),0.,1.)
    p=2.1+.30*side*bend
    depth=(wave-ebb)*(1.-t**p)**.7+.32*t**4
    # A migrating inner-bend bar and two smaller shoals leave a continuous, deeper
    # sinuous thalweg. Bankward deposit envelopes die out on the actual wet edge.
    bar_lobe=.55*np.sin(along/980.+.9*np.sin(along/2360.))
    bars=(2.3+1.1*np.cos(along/760.))*np.exp(-((signed-bar_lobe)/.24)**2)
    bars+=1.35*np.exp(-((signed+.50*np.sin(along/1540.+1.4))/.19)**2)
    bars+=.25*np.sin(along/271.+2.1*signed+.43*np.sin(along/667.-4.*signed))
    margin=smooth(t/.34)*smooth((1.-t)/.21)
    depth=np.maximum(.12,depth-bars*margin);bed=np.where(wet,wave-depth,np.nan)
    scaffold=np.full(d.shape,np.nan);scaffold[i:i+h,j:j+w]=ordinary
    ledge=.17+1.35*(1.-np.exp(-np.maximum(d-width,0.)/180.))+.12*np.sin(along/470.+side)
    neck=1.-smooth((d-width-170.)/(910.+135*np.cos(along/1450.)))
    bank=rawstage+ledge
    dry=box&~wet;prior=np.where(np.isfinite(kd),kd,ks);solid=np.where(dry,scaffold+neck*np.maximum(0.,bank-scaffold),np.where(wet,wave,prior))
    # New ground has exactly two physical exit types, the local river and the immutable original eastern coast.
    boundary=(wet|np.isfinite(prior))&ndimage.binary_dilation(dry,structure=np.ones((3,3)))
    fitted=lift(solid,dry,boundary,.000025)
    bed[dry]=fitted[dry]
    assert np.all(bed[wet]<wave[wet]) and not np.any(dry&np.isfinite(prior))
    return bed,wave,dict(raw_stage=w0,raw_ground=solid,extent=box,dry=dry,wet=wet,fresh=fresh,sea=marine,bank=(neck>0.)&dry,s=s,line=line,station_stage=g['z'],along=along,original_xy=g['p'],max_wet_lift_m=float(delta.max()),max_dry_lift_m=float(np.max(fitted[dry]-solid[dry])))
