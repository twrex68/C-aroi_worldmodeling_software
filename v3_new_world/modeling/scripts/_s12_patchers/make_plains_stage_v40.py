"""Connected complete-branch recomposition in the existing Stage F line.
REUSE CHECK: S19 complete source trees; F33 gradient/constraint solver; F34
accepted footprint samples; F39 unchanged legacy mapper. No new runner.
Branch graph geometry is a seed, not a no-copy/naturalness/terrain certificate.
"""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v39.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='02de8481147ce34113fd1816f5ccfa11b485c5eb0087ed4e543fd47363a54bdc'
body=raw.decode()
old="retained_terminal, metric, *, routing_method='excavation_cost'):"
assert body.count(old)==1;body=body.replace(old,"retained_terminal, metric, *, routing_method='excavation_cost', prescribed_edges=None, receiving_pair=None):")
old="    root=int(lookup[root_node]);root_height=float(bf[root_fixed])"
new="""    if receiving_pair is not None:
        selected_port=np.asarray(receiving_pair)
        if selected_port.shape!=(2,) or selected_port.dtype.kind not in 'iu' or not np.any(np.all(ports==selected_port,axis=1)):
            raise ValueError('Prescribed receiving pair lacks immutable continuation')
        root_node,root_fixed=map(int,selected_port)
    root=int(lookup[root_node]);root_height=float(bf[root_fixed])"""
assert body.count(old)==1;body=body.replace(old,new)
old="    upper=np.full(len(ids),np.inf);np.minimum.at(upper,lookup[rf[incoming]],bf[incoming])"
new="""    branch_report=None
    if prescribed_edges is not None:
        e=np.asarray(prescribed_edges)
        if e.ndim!=2 or e.shape[1]!=2 or e.dtype.kind not in 'iu' or not len(e) or np.any(e<0) or np.any(e>=n):
            raise ValueError('Prescribed branch edge registration')
        if len(np.unique(e[:,0]))!=len(e) or not ff[e[:,0]].all():raise ValueError('Repeated or held branch node')
        if np.any(np.max(abs(np.stack((e//w,e%w),axis=-1)[:,0]-np.stack((e//w,e%w),axis=-1)[:,1]),axis=1)!=1):
            raise ValueError('Non-neighbour branch edge')
        forced=np.zeros(n,bool);forced[e[:,0]]=True
        if not forced[root_node] or not np.all(forced[e[:,1]]|(e[:,1]==root_fixed)):
            raise ValueError('Branch subtree is not closed to its receiving root')
        exits=e[e[:,1]==root_fixed]
        if exits.shape!=(1,2) or not np.array_equal(exits[0],[root_node,root_fixed]):
            raise ValueError('Branch subtree has another fixed exit')
        ends=np.arange(n);ends[e[:,0]]=e[:,1]
        for _ in range(n.bit_length()+1):
            new_ends=ends[ends]
            if np.array_equal(new_ends,ends):break
            ends=new_ends
        if not np.all(ends[e[:,0]]==root_fixed):raise ValueError('Cyclic/disconnected prescribed branch graph')
        parent[lookup[e[:,0]]]=lookup[e[:,1]];parent[root]=-1
        branch_report=dict(nodes=len(e),receiving_pair=[root_node,root_fixed],
            preservation='All supplied source-unit nodes/cuts retained; other proposal-tree paths attach to this closed rooted subtree.')
    upper=np.full(len(ids),np.inf);np.minimum.at(upper,lookup[rf[incoming]],bf[incoming])"""
assert body.count(old)==1;body=body.replace(old,new)
old="    if routing_method=='priority_flood':\n        report['routing_method']"
assert body.count(old)==1;body=body.replace(old,"    if branch_report is not None:report['prescribed_branches']=branch_report\n"+old)
addition=r'''


def compose_earth_branch_units(banks, feature_key, *, root_height_m=100.):
    """Compose complete sampled source trees at their receiving sections.

    ALL terrain families need 6-12 fine GIS/image references, adapted source
    structure and saved final comparisons. Rotated constituent units are INPUTS,
    not an assertion of no-copy compliance. The compound hierarchy and fitted
    surface require actual source-to-output and repetition review.
    """
    if not 6<=len(banks)<=12 or len({b['id'] for b in banks})!=len(banks):raise ValueError('Distinct 6-12 references required')
    steps=[float(b['step_m']) for b in banks]
    if not np.isfinite(steps).all() or min(steps)<=0 or len(set(steps))!=1:raise ValueError('Branch composition requires a common measured cell spacing')
    rotations=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    rng=SS.rng(SEED,'earth-branch-composition',feature_key);order=rng.permutation(len(banks))
    occupied={(0,0):-1};unit_nodes=[];units=[];junctions=[];evaluated=0;rejected=0
    stencil=np.array([(y,x) for y in (-1,0,1) for x in (-1,0,1)])
    for bi in order:
        bi=int(bi);bank=banks[bi];z=np.asarray(bank['height_m']);labels=np.asarray(bank['labels']);recv=np.asarray(bank['receivers'])
        if z.ndim!=2 or z.shape!=labels.shape or recv.shape!=z.shape or not np.isfinite(z).all():raise ValueError('Branch source registration')
        ranked=sorted(bank['features'],key=lambda f:(-f['area_km2'],f['label']));chosen=None
        for feature in ranked:
            yy,xx=np.nonzero(labels==feature['label']);points=np.column_stack((yy,xx));outlet=np.asarray(feature['outlet_yx']);receiving=np.asarray(feature['receiver_yx'])
            rr=recv[yy,xx]
            if len(points)!=feature['cells'] or np.any(rr<0) or labels[tuple(outlet)]!=feature['label']:
                raise ValueError('Source feature identity mismatch')
            outside=labels.ravel()[rr]!=feature['label']
            if outside.sum()!=1 or not np.array_equal(points[outside][0],outlet):raise ValueError('Source feature has another cut')
            # Every source-cell/receiver gradient stencil is known; no padding.
            all_points=np.vstack((points,receiving))
            if np.any(all_points<2) or np.any(all_points>=np.array(z.shape)-2):continue
            candidates=[]
            parents=units if units else [None]
            for quarter,rotation in enumerate(rotations):
                for parent in parents:
                    evaluated+=1
                    target=np.asarray(parent['outlet_yx_global']) if parent is not None else np.array([0,0])
                    shift=target-receiving@rotation.T;moved=points@rotation.T+shift
                    if any(tuple(q) in occupied for q in moved):rejected+=1;continue
                    offset=(parent['outlet_height_m'] if parent is not None else root_height_m)-float(z[tuple(receiving)])
                    if parent is None:cost=0.
                    else:
                        pbank=banks[parent['bank_index']];pz=pbank['height_m'];pr=np.asarray(parent['rotation']);ps=np.asarray(parent['shift_yx'])
                        target_stencil=target+stencil;pi=(target_stencil-ps)@pr;ci=(target_stencil-shift)@rotation
                        if np.any(pi<0) or np.any(pi>=np.array(pz.shape)) or np.any(ci<0) or np.any(ci>=np.array(z.shape)):continue
                        a=pz[pi[:,0],pi[:,1]]+parent['datum_shift_m'];b=z[ci[:,0],ci[:,1]]+offset
                        cost=float(np.mean((a-b)**2))
                    candidates.append((cost,quarter,-1 if parent is None else parent['unit_id'],rotation,shift,moved,offset,target))
            if candidates:
                chosen=min(candidates,key=lambda c:c[:3]);break
        if chosen is None:raise ValueError('No complete nonoverlapping branch graft for '+bank['id'])
        cost,quarter,parent_id,rotation,shift,moved,offset,target=chosen;uid=len(units)+1
        source_indices=yy*z.shape[1]+xx;outlet_global=outlet@rotation.T+shift
        record=dict(unit_id=uid,bank_index=bi,reference_id=bank['id'],source_label=int(feature['label']),
            source_cells=len(points),source_area_km2=float(feature['area_km2']),quarter_turn=quarter,rotation=rotation.tolist(),shift_yx=shift.tolist(),
            datum_shift_m=offset,parent_unit=parent_id,outlet_yx_global=outlet_global.tolist(),receiving_yx_global=target.tolist(),
            outlet_height_m=float(z[tuple(outlet)]+offset),junction_stencil_mean_square_m2=cost)
        for q in moved:occupied[tuple(q)]=uid
        units.append(record);unit_nodes.append(dict(unit_id=uid,source_indices=source_indices,coordinates_yx=moved))
        junctions.append(dict(unit_id=uid,parent_unit=parent_id,source=outlet_global.tolist(),receiver=target.tolist()))
    points=np.concatenate([u['coordinates_yx'] for u in unit_nodes]);source_ids=np.concatenate([u['source_indices'] for u in unit_nodes])
    node_units=np.concatenate([np.full(len(u['source_indices']),u['unit_id'],np.int16) for u in unit_nodes])
    points=np.vstack((points,[0,0]));terminal=len(points)-1;index={tuple(p):i for i,p in enumerate(points)}
    receivers=np.full(len(points),-1,np.int64);start=0
    for unit,nodes in zip(units,unit_nodes):
        bank=banks[unit['bank_index']];r=np.asarray(unit['rotation']);shift=np.asarray(unit['shift_yx']);sw=bank['height_m'].shape[1]
        for local,src in enumerate(nodes['source_indices']):
            destination=int(bank['receivers'].ravel()[src]);dy,dx=divmod(destination,sw);q=np.array([dy,dx])@r.T+shift
            if tuple(q) not in index:raise ValueError('Lost source branch node or receiving cut')
            receivers[start+local]=index[tuple(q)]
        start+=len(nodes['source_indices'])
    ends=np.arange(len(points));linked=receivers>=0;ends[linked]=receivers[linked]
    for _ in range(len(points).bit_length()+1):ends=ends[ends]
    if len(index)!=len(points) or not np.all(ends==terminal):raise ValueError('Compound branch coverage/connectivity')
    return dict(coordinates_yx=points,receivers=receivers,source_indices=np.r_[source_ids,-1],unit_ids=np.r_[node_units,0]),dict(
        status='CONNECTED_BRANCH_SEED_NOT_TERRAIN_ADMISSION',units=units,junctions=junctions,terminal_index=terminal,
        source_nodes=terminal,step_m=steps[0],feature_key=feature_key,seed=int(SS.feature_seed(SEED,'earth-branch-composition',feature_key)),
        seed_schema=SS.SEED_SCHEMA,evaluated_layouts=evaluated,rejected_overlaps=rejected,
        selection='Largest geometrically feasible complete source tree; minimum 3x3 receiving-context squared height mismatch; deterministic ties.',
        limitations=['Source D8 trees are not surveyed/perennial channels.','Constituent seed resemblance is expected; fitted no-copy and repetition checks remain mandatory.',
                    'No actual target geography, height fit, source naturalness or morphological acceptance.'])


def prepare_earth_branch_field(banks, graph, composition):
    """Source gradient ownership follows whole branch footprints, not squares.

    ALL terrain families require 6-12 fine GIS/image examples before/after.
    Nearest-footprint context only supplies known source gradients. No height
    averaging, synthetic texture, extrapolation, scale change or amplitude gain.
    """
    units=composition['units'];points=np.asarray(graph['coordinates_yx']);corners=[]
    for unit in units:
        shape=banks[unit['bank_index']]['height_m'].shape;h,w=shape
        c=np.array([[1,1],[1,w-2],[h-2,w-2],[h-2,1]])@np.asarray(unit['rotation']).T+unit['shift_yx'];corners.extend(c)
    corners=np.asarray(corners);origin=corners.min(axis=0);shape=tuple(corners.max(axis=0)-origin+1)
    yy,xx=np.indices(shape);target=np.stack((yy+origin[0],xx+origin[1]),axis=-1)
    owner=np.zeros(shape,np.int16);best=np.full(shape,np.inf);source_y=np.full(shape,-1,np.int32);source_x=source_y.copy()
    differences=np.zeros((4,*shape));seed=np.full(shape,np.nan)
    for unit in units:
        uid=unit['unit_id'];bank=banks[unit['bank_index']];z=bank['height_m'];rotation=np.asarray(unit['rotation']);shift=np.asarray(unit['shift_yx'])
        local=(target-shift)@rotation;sy=local[...,0];sx=local[...,1]
        support=(sy>=1)&(sx>=1)&(sy<z.shape[0]-1)&(sx<z.shape[1]-1)
        footprint=np.zeros(shape,bool);coords=points[np.asarray(graph['unit_ids'])==uid]-origin;footprint[coords[:,0],coords[:,1]]=True
        distance=ndimage.distance_transform_edt(~footprint);take=support&(distance<best)
        owner[take]=uid;best[take]=distance[take];source_y[take]=sy[take];source_x[take]=sx[take]
        seed[take]=z[sy[take],sx[take]]+unit['datum_shift_m']
        for axis,delta in enumerate(((0,1),(0,-1),(1,0),(-1,0))):
            dy,dx=np.asarray(delta)@rotation
            values=z[sy[take]+dy,sx[take]+dx]-z[sy[take],sx[take]]
            differences[axis][take]=values if axis in (0,2) else -values
    valid=owner>0;gx=.5*(differences[0,:,:-1]+differences[1,:,1:]);gy=.5*(differences[2,:-1]+differences[3,1:])
    local_points=points-origin;global_indices=local_points[:,0]*shape[1]+local_points[:,1];r=np.asarray(graph['receivers']);linked=r>=0
    edges=np.column_stack((global_indices[linked],global_indices[r[linked]]));terminal=int(global_indices[composition['terminal_index']])
    unit_cells=np.asarray(graph['unit_ids'])>0
    if not np.array_equal(owner.ravel()[global_indices[unit_cells]],np.asarray(graph['unit_ids'])[unit_cells]):raise ValueError('Branch context stole selected source nodes')
    root_edges=edges[edges[:,1]==terminal]
    if root_edges.shape!=(1,2):raise ValueError('Multiple compound root cuts')
    return dict(seed=seed,valid=valid,owner=owner,source_y=source_y,source_x=source_x,
        east_difference_m=gx,south_difference_m=gy,prescribed_edges=edges,
        terminal=np.array(terminal),receiving_pair=root_edges[0],origin_yx=origin),dict(
        status='BRANCH_SOURCE_GRADIENTS_NOT_TARGET_TERRAIN',shape=list(shape),valid_cells=int(valid.sum()),
        complete_source_nodes=len(edges),context_rule='nearest complete source footprint within verified source gradient support',
        seam_rule='mean of the two adjacent source differences; exact within-source differences',
        spacing_m=composition['step_m'],deformation=False,amplitude_scale=1.,
        limitations=['Context ownership is a numerical join partition, not a geological boundary.','Unfitted seed has datum jumps; it is not a terrain output.'])
'''
body+=addition
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items() if k!='source_guided_drainage_witness')
data=('# REUSE CHECK v40: complete branch recomposition; see patcher and derivation.\n'+body).encode();p=here/'l3_plains_stage_v40.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
