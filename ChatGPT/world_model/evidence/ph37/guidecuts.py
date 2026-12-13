"""Lower closed LP-1 thalwegs along the original curved valley tree."""

import numpy as np
from scipy.spatial import cKDTree


def inherited_paths(start,end,grade,local):
    """Carry every selected Hermite branch through its actual downstream continuations."""
    count=len(start)
    _,nodes=np.unique(np.round(np.concatenate((start,end)),9),axis=0,return_inverse=True)
    s,t=nodes[:count],nodes[count:]
    parent=np.full(int(nodes.max())+1,-1,int)
    assert len(np.unique(s))==count
    parent[s]=np.arange(count)
    active=local.copy()
    for k in np.argsort(grade)[::-1]:
        if active[k] and parent[t[k]]>=0:
            active[parent[t[k]]]=True
    return active


def riverbed(points,start,vectors,bed,delta,halfwidth):
    error=points[:,None,:]-start
    parameter=np.clip(np.sum(error*vectors,axis=2)/np.sum(vectors*vectors,axis=2),0.,1.)
    distance=np.linalg.norm(error-vectors*parameter[:,:,None],axis=2)
    floor=bed+parameter*delta
    beyond=np.maximum(0.,distance-halfwidth)
    sides=285.*beyond**1.22+105.*beyond**1.78
    return np.min(floor+sides,axis=1)


def cut_curves(raw,filled,lower,fields,p,controls):
    """Select guides at demonstrated deep closures and reuse their natural banks and branch geometry."""
    with np.load(controls) as f:
        a=f['start_yx_km']; b=f['end_yx_km']; za=f['start_bed_m']; zb=f['end_bed_m']
        values=f['start_area_age_development_width_depth']
    n,h,w=raw.shape; box=fields['bbox'];step=fields['step_km']; place=p-box[:2]
    native=np.full(fields['dry'].shape,-1,int);native[tuple(place.T)]=np.arange(n)
    cell=(a/step)+.5
    source=np.floor(cell).astype(int); offset=cell-source
    face=np.clip(np.floor(offset*[h,w]).astype(int),0,[h-1,w-1]);source-=box[:2]
    valid=np.all((source>=0)&(source<native.shape),axis=1)
    source=np.clip(source,0,np.asarray(native.shape)-1)
    owner=native[tuple(source.T)]; valid&=owner>=0
    lift=filled[np.maximum(0,owner),*face.T]-raw[np.maximum(0,owner),*face.T]
    rough=fields['rough'][tuple(source.T)]==1
    seed=valid&rough&(lift>25.)&(values[:,0]>=3.8)
    carry=inherited_paths(a,b,za,seed)
    assert seed.any() and carry.sum()>=seed.sum()
    ids=np.flatnonzero(carry); aa=a[ids]; bb=b[ids]; zz=za[ids]; z1=zb[ids]
    radius=np.clip(.04+.32*values[ids,3],.055,.38)
    tree=cKDTree((aa+bb)*.5); change=bb-aa
    gy,gx=np.indices((h,w)); yy=(gy+.5)/h-.5;xx=(gx+.5)/w-.5
    preserve=fields['signed'][tuple(place.T)]>0
    inside=fields['rough'][tuple(place.T)]==1
    dist,_=tree.query(p*step)
    changed=raw.copy();selected=np.flatnonzero(inside&~preserve&(dist<3.75+.55*np.linalg.norm(step)))
    for k in selected:
        q=p[k]; y=(q[0]+yy)*step[0];x=(q[1]+xx)*step[1]
        xy=np.column_stack((y.ravel(),x.ravel()))
        distance,index=tree.query(xy,k=12)
        cap=riverbed(xy,aa[index],change[index],zz[index]-45.,(z1-zz)[index],radius[index]).reshape((h,w))
        # Broad interfluves remain exactly at their constructed height.
        far=distance[:,0].reshape((h,w))>3.75
        cap[far]=raw[k][far]
        changed[k]=np.minimum(raw[k],np.maximum(lower[k],cap))
    return changed,dict(source_segments=len(a),closure_segments=int(seed.sum()),connected_carried_segments=len(ids),
                        selected_canyonland_native_cells=int(len(selected)),geometric_rule='Existing true Hermite curves, benches retained outside trough cuts')
