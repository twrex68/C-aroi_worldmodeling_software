"""C-016. Local tangent frame, 50 m spacing, indexed north to south."""
import numpy as np
from scipy.ndimage import gaussian_filter1d, gaussian_filter, distance_transform_edt, label
from scipy.interpolate import CubicSpline
from numba import njit
from heapq import heappop, heappush
from time import perf_counter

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

@njit
def deliver(z,valid,wet,station,n):
    """Strict dry D8, uniform unit runoff, slope-dependent sediment supply."""
    H,W=z.shape
    a=z.ravel()
    dest=np.full(a.size,-1,np.int32)
    indeg=np.zeros(a.size,np.int8)
    q=np.empty(a.size,np.int32)
    load=np.zeros(a.size)
    count=np.zeros(a.size,np.int32)
    flow=np.zeros(n,np.int64)
    sediment=np.zeros(n)
    for i in np.flatnonzero(valid):
        count[i]=1
        if wet.flat[i]:continue
        best=0.
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                j=i+dy*W+dx
                if valid.flat[j]:
                    slope=(a[i]-a[j])/(70.71067811865476 if dx*dy else 50.)
                    if slope>best:
                        best=slope
                        dest[i]=j
        assert dest[i]>=0
        indeg[dest[i]]+=1
        load[i]=min(5.,best/.005)
    tail=0
    for i in np.flatnonzero(valid):
        if indeg[i]==0:
            q[tail]=i
            tail+=1
    head=0
    while head<tail:
        i=q[head]
        head+=1
        j=dest[i]
        if j<0:
            k=station.flat[i]
            flow[k]+=count[i]
            sediment[k]+=load[i]
        else:
            count[j]+=count[i]
            load[j]+=load[i]
            indeg[j]-=1
            if indeg[j]==0:
                q[tail]=j
                tail+=1
    assert tail==valid.sum()
    return flow,sediment

def frame(a,points,route,chain,grade,start,mx,my,blocks,size):
    zero=np.array([3204.,6239.5])
    pitch=np.array([my,mx])/50
    extent=(points-zero)*pitch
    lo=np.minimum(np.floor(extent.min(0)-pitch).astype(int),-325)
    hi=np.maximum(np.ceil(extent.max(0)+pitch).astype(int),325)
    yy,xx=[np.floor(np.arange(i,j+1)/s+o+.5).astype(int) for i,j,s,o in zip(lo,hi,pitch,zero)]
    y=yy[:,None]-start[0]
    x=xx[None,:]-start[1]
    grid=(y,x)
    dist=blocks[yy[:,None]//size,xx[None,:]//size]
    base=np.isfinite(a['drainage_elevation_m'][grid])
    clip=tuple(slice(-i-320,-i+321) for i in lo)
    region=np.zeros_like(base)
    region[clip]=True
    valid=base|(region&a['admissible_plain'][grid]&np.isin(dist,[2,23]))
    sea=base&a['receiving_water'][grid]
    dist[sea]=0
    assert np.all(np.isin(dist[valid],[0,2,23]))
    # Preserve exact native route ends and the authorized district crossing.
    u=np.arange(0,chain[-1],10.)
    u=np.r_[u,chain[-1]]
    path=(route-zero)*pitch-lo
    line=np.column_stack([np.interp(u,chain,k) for k in path.T])
    line=gaussian_filter1d(line,93,axis=0,mode='nearest')
    taper=np.minimum(1,np.minimum(u,chain[-1]-u)/3200.)
    tangent=np.gradient(line,axis=0)
    normal=tangent[:,::-1]*[1,-1]/np.linalg.norm(tangent,axis=1)[:,None]
    wave=330*np.sin(u/1340+.55*np.sin(u/2800))+136*np.sin(u/638)+46*np.sin(u/310)
    line+=normal*(wave*taper/50)[:,None]
    for i in [0,-1]:
        delta=path[i]-line[i]
        line+=delta*np.maximum(0,1-abs(u-u[i])/2500)[:,None]
    axis=np.rint(line).astype(int)
    keep=np.r_[True,np.any(np.diff(axis,axis=0),axis=1)]
    axis=axis[keep]
    along=u[keep]
    assert np.all(valid[tuple(axis.T)]),'River leaves proved mask'
    # Remove single-pixel hooks without creating unconnected shortcuts.
    idx=[]
    for j,pt in enumerate(axis):
        while len(idx)>=2 and np.max(np.abs(axis[idx[-2]]-pt))<=1:idx.pop()
        idx.append(j)
    axis=axis[idx]
    along=along[idx]
    stop=int(np.flatnonzero(sea[tuple(axis.T)])[0])
    axis=axis[:stop+1]
    along=along[:stop+1]
    assert (abs(np.diff(axis,axis=0)).max(axis=1)==1).all()
    stage=np.interp(along,chain,grade)
    # End the final grade at first marine contact, without flattening dry land.
    last=along>chain[-2]
    stage[last]=grade[-2]*(along[-1]-along[last])/(along[-1]-chain[-2])
    assert stage[-1]==0 and (np.diff(stage)<0).all()
    hit=np.full(base.shape,-1,np.int32)
    hit[tuple(axis.T)]=np.arange(len(axis))
    distance,indices=distance_transform_edt(hit<0,return_indices=True)
    station=hit[tuple(indices)]
    station[sea]=stop
    distance*=50.
    assert not np.any(valid[[0,-1],:]) and not np.any(valid[:,[0,-1]])
    return valid,base,sea,dist,yy,xx,lo,axis,along,stage,station,distance,clip

def field(shape,seed):
    rng=np.random.default_rng(seed)
    from scipy.ndimage import zoom
    def noise(spacing):
        a=rng.normal(size=[max(4,round(i/spacing)) for i in shape])
        return zoom(a,np.array(shape)/a.shape,order=3)
    return sum(weight*noise(s) for s,weight in [(135,1.),(53,.54),(21,.27),(8,.11),(3,.036)])

def geometry(flow,sediment):
    area=np.cumsum(flow)*.0025
    supply=np.cumsum(sediment)*.0025
    # Dimensionless sediment proxy modifies conveyance width. Use a monotone
    # depth law so that downstream bed descent follows by construction.
    radius=52+93*(area/(area+750))**.55+16*supply/(supply+350)
    depth=1.2+2.1*(area/(area+900))**.5
    return radius,depth

def build(a,points,route,chain,grade,start,mx,my,blocks,size,out,save):
    t0=perf_counter()
    valid,base,sea,dist,yy,xx,lo,axis,along,stage,st,d,clip=frame(a,points,route,chain,grade,start,mx,my,blocks,size)
    assert np.all(np.isin(dist[tuple(axis.T)],[0,2,23]))
    n=len(axis)
    # Evaluate the unchanged pointwise laws on supported pixels only.
    idx=np.flatnonzero(valid)
    profile=gaussian_filter(stage[st],28).ravel()[idx]
    q=field(valid.shape,15012).ravel()[idx]
    d=d.ravel()[idx]
    local=st.ravel()[idx]
    marine=sea.ravel()[idx]
    background=profile+4.8+.00076*d+1.43*q
    background[marine]=0.
    def carve(radius,depth):
        # Construct the receiving stage and bed from marine to upland.
        bed=np.empty(n)
        level=np.empty(n)
        for i in range(n-1,-1,-1):
            level[i]=stage[i]
            bed[i]=level[i]-depth[i]
            if i<n-1: assert level[i]>level[i+1] and bed[i]>bed[i+1]
        r=radius[local]
        offset=np.maximum(0,d-r)
        wet=marine|(d<r)
        rise=.24+.0010*offset+1.45*(1-np.exp(-offset/260))
        mix=1-np.exp(-offset/1300)
        plain=background-level[local]
        bench=level[local]+np.maximum(.12,rise*(1-mix)+plain*mix+.25*q*(1-np.exp(-offset/100)))
        surface=np.full(valid.shape,np.nan)
        surface.flat[idx]=np.where(wet,level[local],bench)
        surface[sea]=0.
        water=np.zeros_like(valid)
        water.flat[idx]=wet
        interface(surface.T,valid.T,water.T,xx)
        fixed=drain(surface,valid,water)
        packed=fixed.ravel()[idx]
        low=np.where(wet,bed[local]+depth[local]*.78*np.minimum(1,(d/r)**2),packed)
        low[marine]=bed[-1]
        levels=np.where(wet,packed,np.nan)
        flow,sediment=deliver(fixed,valid,water,st,n)
        raw=surface.ravel()[idx]
        return low,levels,flow,sediment,float(np.max(packed-raw)),int(np.sum(packed>raw))
    t1=perf_counter()
    f0=np.full(n,60.)
    z0,s0,f,l,_,_=carve(f0,np.full(n,1.2))
    t2=perf_counter()
    radius,depth=geometry(f,l)
    z,s,f2,l2,lift,changed=carve(radius,depth)
    t3=perf_counter()
    radius2,depth2=geometry(f2,l2)
    idx=np.flatnonzero(valid)
    arrays=dict(ids=idx.astype('i4'),shape=np.array(valid.shape),lo=lo,axis=axis,along=along,stage=stage,
        radius=radius,depth=depth,flow_in=f,sediment_in=l,flow_out=f2,sediment_out=l2,
        native_rows=yy,native_cols=xx)
    for key,value in dict(before=background,initial=z0,initial_stage=s0,ground=z,water=s,station=st,owner=dist,strip=base).items():
        arrays[key]=value if value.ndim==1 else value.ravel()[idx]
    np.savez_compressed(out/'SURFACE.npz',**arrays)
    save('BUILD.json',dict(cells=len(idx),native_footprint=int(base.sum()),window=int(valid[clip].sum()),
       stations=n,max_bank_lift_m=lift,lifted=changed,width_range_m=[float(radius.min()*2),float(radius.max()*2)],
       next_width_delta_p95_m=float(np.percentile(abs(radius2-radius)*2,95)),next_depth_delta_max_m=float(abs(depth2-depth).max()),
       seconds=dict(frame=t1-t0,first_grade=t2-t1,feedback=t3-t2,write=perf_counter()-t3)))

def interface(surface,valid,wet,rows):
    """Joint cross section on the two banks at the 6239/6240 handoff."""
    up=int(np.flatnonzero(rows==6240)[0])
    down=up-1
    both=valid[down]&valid[up]&~(wet[down]|wet[up])
    mid=int(np.flatnonzero(wet[down]&wet[up]).mean())
    common=(surface[down]+surface[up])*.5
    for side in (-1,1):
        prior=-np.inf
        for col in range(mid, len(common) if side>0 else -1,side):
            if both[col]:
                prior=max(prior+.0005,common[col])
                common[col]=prior
            else:prior=-np.inf
    # Translate the correction smoothly into the adjoining bank. The common
    # profile has a strictly lower same-side neighbor toward the stream.
    for row,direction in [(up,1),(down,-1)]:
        delta=common-surface[row]
        for i in range(8):
            j=row+direction*i
            use=both&valid[j]&~wet[j]
            if i==0:surface[j,use]=common[use]
            else:surface[j,use]+=(.5+.5*np.cos(np.pi*i/8))*delta[use]

    # A stepped shoreline offers a diagonal wet receiver across the contact.
    # Keep the local approach above its own water but steeper than that edge.
    for j,k in ((down,up),(up,down)):
        for x in np.flatnonzero(valid[j]&~wet[j]&wet[k]):
            for step in (-1,1):
                if both[x+step] and wet[j,x-step]:
                    high=surface[j,x+step]
                    cap=high-(high-surface[k,x])/np.sqrt(2)-.001
                    if cap>surface[j,x-step]+.001:
                        surface[j,x]=min(surface[j,x],cap)


