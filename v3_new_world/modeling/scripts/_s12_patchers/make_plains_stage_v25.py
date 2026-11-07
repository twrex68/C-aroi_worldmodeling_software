"""Transport complete Earth features through the already checked stored map.
REUSE CHECK: Stage F v24/v21 owns fitting/map validation; source-support v19
owns full source membership. Extend this line, using installed Matplotlib's
explicit triangular mesh. No new terrain runner or continuous inverse warp.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v24.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='a7df41c08cdb94d4a92b6cdd4e9cdc622f0f26ce85013804ac34b62f6cffc248'
addition=r'''

def transport_earth_features(target_xy_m, mapped_source_xy_m, source_labels,
                             source_receivers, source_step_m, *, source_origin_m=(0.,0.)):
    """Transport every admitted feature's nodes and cut through the stored map.

    ALL terrain families require 6-12 varied fine GIS examples before shaping
    and saved-output comparison. Geometry admission here is NOT hydrology,
    naturalness, novelty, source-bank or terrain acceptance. A complete source
    cell must fit; a point inside the map is insufficient.
    """
    import matplotlib.tri as tri
    target=np.asarray(target_xy_m,dtype=float);mapped=np.asarray(mapped_source_xy_m,dtype=float)
    embedding=verify_sampled_feature_map(target,mapped)
    labels=np.asarray(source_labels);receivers=np.asarray(source_receivers)
    origin=np.asarray(source_origin_m,dtype=float)
    if labels.ndim!=2 or labels.dtype.kind not in 'iu' or np.any(labels<0):
        raise ValueError('Nonnegative integer source labels required')
    if receivers.size!=labels.size or receivers.dtype.kind not in 'iu':
        raise ValueError('Source receiver registration')
    if origin.shape!=(2,) or not np.isfinite(origin).all() or not np.isfinite(source_step_m) or source_step_m<=0:
        raise ValueError('Source coordinate units/origin')
    recv=receivers.ravel();lab=labels.ravel();size=lab.size
    if np.any((recv < -1)|(recv>=size)):raise ValueError('Source receiver index outside frame')
    h,w=target.shape[:2];y,x=np.indices((h-1,w-1));ul=(y*w+x).ravel()
    triangles=np.concatenate((np.column_stack((ul,ul+1,ul+w+1)),np.column_stack((ul,ul+w+1,ul+w))))
    points=mapped.reshape(-1,2);world=target.reshape(-1,2)
    def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
    if cross(points[triangles[0,1]]-points[triangles[0,0]],points[triangles[0,2]]-points[triangles[0,0]])<0:
        triangles=triangles[:,[0,2,1]]
    mesh=tri.Triangulation(points[:,0],points[:,1],triangles=triangles);finder=mesh.get_trifinder()
    nodes=np.flatnonzero(lab>0);required=np.unique(np.concatenate((nodes,recv[nodes][recv[nodes]>=0])))
    sy,sx=np.divmod(required,labels.shape[1]);query=origin+np.column_stack((sx*source_step_m,-sy*source_step_m))
    found=np.asarray(finder(query[:,0],query[:,1]),dtype=np.int32)
    # Boundary of the exact UL->LR triangular disk. Distance >= half the source
    # cell diagonal conservatively encloses every corner/edge/point of the cell.
    boundary=np.concatenate((mapped[0],mapped[1:,-1],mapped[-1,-2::-1],mapped[-2:0:-1,0]))
    distance2=np.full(len(query),np.inf)
    for a,b in zip(boundary,np.roll(boundary,-1,axis=0)):
        edge=b-a;t=np.clip(((query-a)@edge)/np.dot(edge,edge),0.,1.)
        distance2=np.minimum(distance2,np.sum((query-a-t[:,None]*edge)**2,axis=1))
    radius=source_step_m/np.sqrt(2.)
    safe=(found>=0)&(distance2>radius**2)
    safe_lookup=np.zeros(size,bool);safe_lookup[required]=safe
    inverse=np.full((len(required),2),np.nan);selected=np.flatnonzero(found>=0)
    vertices=triangles[found[selected]];a,b,c=(points[vertices[:,i]] for i in range(3))
    ab=b-a;ac=c-a;aq=query[selected]-a;den=cross(ab,ac)
    v=cross(aq,ac)/den;u=cross(ab,aq)/den;weights=np.column_stack((1-v-u,v,u))
    inverse[selected]=np.sum(world[vertices]*weights[:,:,None],axis=1)
    back=np.sum(points[vertices]*weights[:,:,None],axis=1)
    error=float(np.max(abs(back-query[selected]))) if len(selected) else 0.
    tol=512*np.finfo(float).eps*max(1.,float(np.max(abs(points))))
    if error>tol:raise ValueError('Stored-map inverse residual')
    links=np.flatnonzero(recv>=0);rows=[];accepted=[];rejected=[]
    for label in np.unique(lab[nodes]):
        members=np.flatnonzero(lab==label);inside=np.zeros(size,bool);inside[members]=True
        if np.any(inside[recv[links]]&~inside[links]):raise ValueError('Incomplete source upstream membership')
        exits=members[(recv[members]<0)|~inside[np.maximum(recv[members],0)]]
        if len(exits)!=1 or recv[exits[0]]<0:raise ValueError('Source feature needs one descending receiving cut')
        cut=int(exits[0]);receiver=int(recv[cut]);footprint=np.append(members,receiver)
        if not safe_lookup[footprint].all():
            rejected.append(dict(label=int(label),source_cells=len(members),unsupported_cells=int(np.sum(~safe_lookup[footprint]))));continue
        # Retain every graph edge; no resampling to an alleged target D8 graph.
        selected_nodes=np.searchsorted(required,members);end=np.searchsorted(required,receiver)
        cutindex=np.searchsorted(required,cut);accepted.extend(members.tolist())
        rows.append(dict(label=int(label),source_cells=len(members),source_cut_index=cut,source_receiver_index=receiver,
                         target_cut_xy_m=inverse[cutindex].tolist(),target_receiver_xy_m=inverse[end].tolist(),
                         source_boundary_clearance_m=float(np.sqrt(distance2[np.append(selected_nodes,end)]).min())))
    accepted=np.asarray(sorted(accepted),dtype=np.int64);indices=np.searchsorted(required,accepted)
    result=dict(source_indices=accepted,source_labels=lab[accepted],source_receivers=recv[accepted],
                target_xy_m=inverse[indices],receiver_target_xy_m=inverse[np.searchsorted(required,recv[accepted])])
    report=dict(status='COMPLETE_SOURCE_CELL_GEOMETRY_TRANSPORTED_NOT_TARGET_DRAINAGE',features=rows,rejected_features=rejected,
                admitted_features=len(rows),admitted_source_cells=len(accepted),source_step_m=float(source_step_m),
                conservative_cell_radius_m=radius,inverse_residual_m=error,embedding=embedding,
                limitations=['No assertion of target raster ownership, D8 topology, natural origin or recognizable-copy absence.',
                             'Whole-cell support test is conservative and may reject some geometrically contained cells.',
                             'Transported graph edges are continuous geometry, not target-cell flow directions.'])
    return result,report
'''
body=raw.decode('utf-8')+addition
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items())
data=('# REUSE CHECK v25: exact stored-map complete feature transport; see patcher.\n'+body).encode()
p=here/'l3_plains_stage_v25.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
