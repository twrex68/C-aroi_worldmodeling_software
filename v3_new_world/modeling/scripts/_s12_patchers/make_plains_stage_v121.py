"""REUSE CHECK: F120 actual grid registration, F119 connected source graph,
existing prescribed_forest_witness and constrained gradient solver. Add only
an explicit graph-to-raster adapter; no invented receiver selection or solver.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v120.py').read_text(encoding='utf-8')
new=r'''
def register_earth_course_graph(target_yx, source_receivers, valid, terminal_index):
    """Represent accepted continuous source courses on a checked fine grid.

    ALL terrain subclasses need6-12 varied fine GIS/image examples, connected
    detail, natural banks and final repetition checks. These are source-guide
    links, not authored immutable rivers. No height or Earth gap is filled.
    Refuse conflicting geometry rather than deleting branches or merging them.
    """
    points=np.asarray(target_yx,float);r=np.asarray(source_receivers);v=np.asarray(valid)
    if points.ndim!=2 or points.shape[1]!=2 or r.shape!=(len(points),) or r.dtype.kind not in 'iu' or v.ndim!=2 or v.dtype.kind!='b' or not np.isfinite(points).all():raise ValueError('Course geometry registration')
    if not 0<=terminal_index<len(points) or r[terminal_index]>=0 or np.any((r<-1)|(r>=len(r))):raise ValueError('Course terminal or receiver identity')
    h,w=v.shape;nodes=np.rint(points).astype(np.int64)
    if np.any(nodes<0) or np.any(nodes>=np.array([h,w])) or not v[nodes[:,0],nodes[:,1]].all():raise ValueError('Course outside observed support')
    ids=nodes[:,0]*w+nodes[:,1]
    if len(np.unique(ids))!=len(ids):raise ValueError('Source course nodes collide on retained grid')
    receiver=np.full(v.size,-1,np.int64);present=np.zeros(v.size,bool);present[ids]=True;linked=np.flatnonzero(r>=0)
    spans=np.max(abs(nodes[linked]-nodes[r[linked]]),axis=1)
    if np.any((spans<1)|(spans>2)):raise ValueError('Course representation requires unqualified long projection')
    direct=linked[spans==1];receiver[ids[direct]]=ids[r[direct]];inserted=[]
    for i in linked[spans==2]:
        j=int(r[i]);a,b=nodes[i],nodes[j];lo=np.maximum(a-1,b-1);hi=np.minimum(a+1,b+1);choices=[]
        for y in range(int(lo[0]),int(hi[0])+1):
            for x in range(int(lo[1]),int(hi[1])+1):
                mid=y*w+x
                if not(0<=y<h and 0<=x<w and v[y,x]) or mid in (ids[i],ids[j]):continue
                if present[mid] and receiver[mid]!=ids[j]:continue
                segment=points[j]-points[i];t=np.clip(np.dot(np.array([y,x])-points[i],segment)/np.dot(segment,segment),0.,1.)
                distance=float(np.sum((np.array([y,x])-(points[i]+t*segment))**2));choices.append((distance,mid))
        if not choices:raise ValueError('No conflict-free adjacent representation for source link '+str((int(i),j)))
        _,mid=min(choices);receiver[ids[i]]=mid;receiver[mid]=ids[j];present[mid]=True;inserted.append((int(i),j,int(mid)))
    root=int(ids[terminal_index]);ends=np.arange(v.size,dtype=np.int64);move=receiver>=0;ends[move]=receiver[move]
    for _ in range(v.size.bit_length()+1):ends=ends[ends]
    if not np.all(ends[present]==root):raise ValueError('Registered course cycle or disconnected branch')
    return receiver.reshape(v.shape),present.reshape(v.shape),dict(status='SOURCE_COURSE_GEOMETRY_REGISTERED_NOT_HYDROLOGY',source_nodes=len(ids),source_links=len(linked),inserted_target_nodes=int(present.sum()-len(ids)),two_cell_source_links=len(inserted),terminal_flat_index=root,inserted_links=inserted,maximum_rounding_pixels=float(np.max(np.linalg.norm(nodes-points,axis=1))),all_source_paths_reach_same_receiving_cut=True,limitations=['Raster course membership is editable source guidance, not authored geography.','Strict height feasibility, natural longitudinal/lateral profile, actual drainage and final detail/repetition remain gates.'])

'''
anchor='def prescribed_forest_witness(';assert old.count(anchor)==1;text=old.replace(anchor,new+anchor,1)
a={n.name:ast.dump(n) for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)};b={n.name:ast.dump(n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)};assert all(b[k]==v for k,v in a.items())
dest=p/'l3_plains_stage_v121.py';assert not dest.exists();dest.write_text(text,encoding='utf-8')
