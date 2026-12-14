"""Bounded river centrelines and outlet-first tributary carving on a DEM."""
import numpy as np
from scipy.ndimage import gaussian_filter1d, distance_transform_edt, map_coordinates
from numba import njit
from .valley_landscape import drain


def centreline(guide, chain, allowed, ground, pitch, seed):
    """Smooth raster corners and weight lateral movement by valley elevation.

    Keep station order and both endpoints. Reject any course which cannot
    be rasterised as a single simple eight-neighbour line within the mask.
    """
    if len(guide)<3 or pitch<=0 or not np.all(np.diff(chain)>0):
        raise ValueError("A connected guide with increasing chainage is required")
    step=pitch/6
    s=np.r_[np.arange(0.,chain[-1],step),chain[-1]]
    raw=np.column_stack([np.interp(s,chain,k) for k in guide.T])
    spine=gaussian_filter1d(raw,830/step,axis=0,mode='nearest')
    tangent=np.gradient(spine,axis=0)
    normal=tangent[:,::-1]*[1,-1]/np.maximum(np.linalg.norm(tangent,axis=1)[:,None],1.e-12)
    rng=np.random.default_rng(seed)
    def band(length):
        return np.interp(s,np.arange(0,chain[-1]+length,length),
                         rng.normal(size=len(np.arange(0,chain[-1]+length,length))))
    # Broad and subsidiary arcs have varying lengths. Prefer the lower
    # adjacent bench without chasing single-cell pits.
    def bank(sign):
        return map_coordinates(ground.astype(float),(spine+sign*normal*400/pitch).T,order=1,mode='nearest')
    bias=gaussian_filter1d(np.tanh((bank(-1)-bank(1))/12),370/step)
    phase=np.cumsum(step/(1040+320*np.tanh(band(1500))))
    drift=300*np.sin(phase)+118*np.sin(phase*2.23+band(1250))+155*bias+115*band(2100)
    target=gaussian_filter1d(spine+normal*(drift/pitch)[:,None],210/step,axis=0)
    clearance=distance_transform_edt(allowed)[tuple(guide.T)]
    safe=np.maximum(0.,np.interp(s,chain,clearance)-2.)
    safe=np.minimum(safe,np.minimum(s,chain[-1]-s)/(2*pitch))
    delta=target-raw
    line=raw+delta*np.minimum(1.,safe/np.maximum(np.linalg.norm(delta,axis=1),1.e-12))[:,None]
    cells=np.rint(line).astype(int)
    valid=allowed.copy()
    valid[tuple(guide.T)]=True
    # Erase loops including longer re-entries, and skip diagonal hooks.
    ids={}
    path=[]
    pos=[]
    for i,(y,x) in enumerate(cells):
        if path and path[-1]==(y,x):continue
        near=min(ids.get((y+v,x+u),len(path)) for v in (-1,0,1) for u in (-1,0,1))
        if path and near==len(path):raise ValueError("centreline gap")
        while len(path)>near+1:
            del ids[path.pop()]
            pos.pop()
        if path and path[-1]==(y,x):continue
        ids[y,x]=len(path)
        path.append((y,x))
        pos.append(i)
    axis=np.asarray(path)
    along=s[pos]
    along[-1]=chain[-1]
    if not valid[tuple(axis.T)].all() or not np.array_equal(axis[[0,-1]],guide[[0,-1]]):
        raise ValueError("centreline crossed a protected margin")
    return axis,along


def connected_surface(z,inside,wet,grade):
    """Seed only the current water. Disconnected land components fail closed."""
    if not wet.any() or np.any(wet&~inside):raise ValueError("Unbound water")
    return drain(np.pad(z,1),np.pad(inside,1),np.pad(wet,1),np.pad(grade,1))[1:-1,1:-1].copy()


@njit
def forest(z,inside,wet):
    # Strict descent gives a topological ordering. Stop flow at first water.
    h,w=z.shape
    a=z.ravel()
    rec=np.arange(a.size)
    area=inside.ravel().astype(np.int64)
    order=np.argsort(a)
    for i in order[::-1]:
        if not inside.flat[i] or wet.flat[i]:continue
        best=0.
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if not (dy or dx):continue
                if not (0<=i//w+dy<h and 0<=i%w+dx<w):continue
                j=i+dy*w+dx
                if not inside.flat[j]:continue
                slope=(a[i]-a[j])/(1.4142135623730951 if dx*dy else 1.)
                if slope>best:
                    rec[i]=j
                    best=slope
        if rec[i]==i:raise ValueError("No lower receiver on channel surface")
        area[rec[i]]+=area[i]
    return rec,area,order


@njit
def breach(proposal,reference,rec,order,starts,wet,editable):
    # Shared paths are visited once, in upstream-to-downstream order.
    used=starts.ravel().copy()
    for i in order[::-1]:
        if used[i] and not wet.flat[i]:
            if editable.flat[i]:
                proposal.flat[i]=min(proposal.flat[i],reference.flat[i])
            used[rec[i]]=True
    return used.reshape(wet.shape)


@njit
def cut(z,rec,area,order,editable,wet,pitch):
    # Work uphill. Incision cannot cross a downstream bed or water stage.
    bed=z.copy()
    changed=0
    for i in order:
        if not editable.flat[i] or wet.flat[i]:continue
        km2=area[i]*pitch*pitch/1.e6
        if km2<.12:continue
        incision=min(4.5,1.25*np.log1p((km2-.12)/.45))
        tail=bed.flat[rec[i]]
        floor=tail+min(.002*pitch,.4*(z.flat[i]-tail))
        bed.flat[i]=max(floor,z.flat[i]-incision)
        if bed.flat[i]<z.flat[i]:changed+=1
    return bed,changed


@njit
def distribute_fall(z,inside,wet,editable,rec,order,target):
    """Share head along a tree with fixed stages and immutable donors.

    Each path between fixed points can spend at most its available head.
    At confluences the tightest incoming limit wins. Reserve half of the
    head when the achievable grade is small, for floating-point margin.
    """
    heights=z.ravel()
    mobile=(editable & ~wet).ravel()
    base=heights.copy()
    length=np.zeros(z.size,np.int32)
    step=np.full(z.size,target)
    ceiling=np.full(z.size,np.inf)
    for i in order:
        if not inside.flat[i] or wet.flat[i]:continue
        j=rec[i]
        if mobile[i]:
            length[i]=length[j]+1
            base[i]=base[j]
        elif mobile[j]:
            step[i]=min(target,.5*(heights[i]-base[j])/(length[j]+1))
    for i in order[::-1]:
        if not inside.flat[i] or wet.flat[i]:continue
        j=rec[i]
        if not mobile[i]:ceiling[i]=heights[i]
        if mobile[j]:
            step[j]=min(step[j],step[i])
            ceiling[j]=min(ceiling[j],ceiling[i]-step[i])
    out=heights.copy()
    for i in order:
        if mobile[i]:
            out[i]=min(ceiling[i],max(heights[i],out[rec[i]]+step[i]))
    for i in order:
        if inside.flat[i] and not wet.flat[i] and out[i]<=out[rec[i]]:
            raise ValueError("Channel grade spent fixed head")
    return out.reshape(z.shape)


def _tributaries(proposal,previous,inside,wet,editable,starts,pitch,*,crossfall=False):
    """Reconnect blocked feeders across bars, then grade converging channels."""
    tiny=np.full_like(proposal,1.e-9)
    reference=connected_surface(previous,inside,wet,tiny)
    rec,area,order=forest(reference,inside,wet)
    lateral = np.zeros_like(wet)
    if crossfall:
        from .flow_form import preserve_crossfall
        proposal, lateral = preserve_crossfall(reference, proposal, inside, wet, editable,
                                              pitch, (rec, order))
    candidate=proposal.copy()
    # Preserve tributary mouths even when backing up affects only the bank.
    basin_area=area.reshape(wet.shape)*pitch**2
    donors=starts|((basin_area>=1.e6)&editable&~wet)
    touched=breach(candidate,reference,rec,order,donors,wet,editable)
    grade=np.where(editable&~wet&~lateral,.0025*pitch,1.e-9)
    if crossfall:
        from .valley_landscape import fabric
        # Spatially coherent travel costs let neighboring valleys compete
        # instead of enforcing a constant step along every grid diagonal.
        resistance = fabric(candidate.shape, pitch, np.random.default_rng(0),
                            [(425.,.55),(180.,.86),(78.,.72),(38.,.5)])
        grade[editable & ~wet & ~lateral] *= np.exp(np.clip(resistance[editable & ~wet & ~lateral],-2.7,2.1))
    raised=connected_surface(candidate,inside,wet,grade)
    # The inherited drainage may have an exceptionally small fall. Resolve
    # those paths explicitly rather than moving protected upstream heights.
    blocked=inside&~editable&(raised>proposal)
    if blocked.any():
        touched|=breach(candidate,reference,rec,order,blocked,wet,editable)
        grade[touched]=1.e-9
        raised=connected_surface(candidate,inside,wet,grade)
    rec,area,order=forest(raised,inside,wet)
    if crossfall:
        from .flow_form import shape_before_cut
        raised = shape_before_cut(raised, inside, wet, editable, pitch, (rec,area,order))
        rec,area,order=forest(raised,inside,wet)
    carved,count=cut(raised,rec,area,order,editable,wet,pitch)
    links,_,seq=forest(carved,inside,wet)
    carved=distribute_fall(carved,inside,wet,editable,links,seq,.001)
    return carved,dict(repaired_reference=int(np.sum((reference>previous)&inside)),
                       backed_up=int(starts.sum()),traced=int(touched.sum()),incised=int(count))


def tributaries(proposal, previous, inside, wet, editable, starts, pitch):
    """Grade feeders and check the final joined watershed before returning."""
    from .flow_form import finish_channels

    carved, info = _tributaries(proposal, previous, inside, wet, editable, starts, pitch, crossfall=True)
    if not np.array_equal(carved[~editable | wet], proposal[~editable | wet]):
        raise ValueError("Tributary grading moved a fixed control")
    carved = finish_channels(carved, inside, wet, wet, editable, pitch, 0)
    return carved, info
