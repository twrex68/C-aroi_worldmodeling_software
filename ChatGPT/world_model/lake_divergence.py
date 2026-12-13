"""Build two coastal outlet valleys and the dry ground dividing their catchments."""
import hashlib
import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage, sparse
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import ConvexHull
from cearoi_native_geom_v1 import NativeTransform
from cearoi_metric_v1 import gc_km

from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .contracts import ContractError, exact_keys, number
from .lp_district_window import INPUTS, grid_window
from .lp_terrain_bindings import MODEL
from .obligations import declared
from .refinement_feedback import _writer_lock
from .safe_io import file_identity, load_json, resolve_asset


SCHEMA = 'district-carver-lake-divergence-v1'
TRANSFORMS = {'lp':'c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d',
              'arisca_ulthwain':'4e4e3e940fecfc180e7c608c544e0629c4e9769caf656c8128f8c751323ef4bd'}
SHAPES = {'lp':(7572,8192),'arisca_ulthwain':(4722,8192)}
NEIGHBOURS = ((0,1),(1,0),(1,1),(1,-1))


def require(test,message):
    if not test:
        raise ContractError(message)


def checked(root, reference):
    path = resolve_asset(root,reference['path'])
    require(file_identity(path)['sha256']==reference['sha256'],'Changed drainage control: '+reference['path'])
    return path


def branches(graph, lake):
    edges = {e['id']:e for e in graph['edges']}
    controls = [r for r in graph['divergent_lakes'] if r['water_body']==lake]
    require(len(controls)==1 and len(controls[0]['outlets'])>=2,'Expected multiple marked coastal outlets')
    courses=[]
    for outlet in controls[0]['outlets']:
        at=outlet['lake_node']
        seq=[outlet['lake_port_native_yx']]
        for key in outlet['edge_ids']:
            edge=edges[key]
            flow=edge['flow']
            require(flow['upstream_node']==at,'Discontinuous divergent outlet')
            vertices=edge['native_yx'] if at==edge['from_node'] else edge['native_yx'][::-1]
            seq.extend(vertices)
            at=flow['downstream_node']
        require(outlet['sea_node']==at,'Coastal outlet missing registered mouth')
        seq.append(outlet['sea_port_native_yx'])
        p=np.asarray(seq,float)
        require(p.ndim==2 and p.shape[1]==2 and np.isfinite(p).all(),'Missing matched water port')
        courses.append(p[np.r_[True,np.any(p[1:]!=p[:-1],axis=1)]])
    return courses


def raster_route(line):
    """Ordered eight-connected native centres along the guide, including both wet ports."""
    chunks=[]
    for a,b in zip(line[:-1],line[1:]):
        count=max(1,int(np.ceil(np.abs(b-a).max()*2)))
        chunks.append(a+np.arange(count)[:,None]/count*(b-a))
    xy=np.floor(np.vstack([*chunks,line[-1]])+.5).astype(np.int32)
    xy=xy[np.r_[True,np.any(xy[1:]!=xy[:-1],axis=1)]]
    require(len(xy)>2 and len(np.unique(xy,axis=0))==len(xy),'Outlet guide doubles back on a native cell')
    return xy


def native_box(lines,shape):
    p=np.vstack(lines)
    lo=np.maximum(0,np.floor(p.min(axis=0)-4).astype(int))
    hi=np.minimum(shape,np.ceil(p.max(axis=0)+5).astype(int))
    require(np.prod(hi-lo)<=2_000_000,'Outlet system exceeds bounded native panel')
    return [*map(int,lo),*map(int,hi)]


def shore_routes(lines,land,box):
    """Grade only between the actual banks; retain the registered wet witnesses separately."""
    routes=[]
    contacts=[]
    for line in lines:
        complete=raster_route(line)-box[:2]
        wet=~land[tuple(complete.T)]
        dry=np.flatnonzero(~wet)
        require(len(dry)>=2,'Outlet has no dry valley between its banks')
        start=max(int(dry[0])-1,0)
        stop=min(int(dry[-1])+1,len(complete)-1)
        crossing=np.flatnonzero(wet[start+1:stop])+start+1
        require(not len(crossing),'Marked route meets additional water between its banks at native cells '+
                str((complete[crossing[:6]]+box[:2]).tolist()))
        route=complete[start:stop+1].copy()
        # The pen can cross a shoreline at a raster corner. Bind the actual
        # wet face of the final dry cell, choosing toward the matched witness.
        # Each eligible wet corner shares a face with the original wet pixel,
        # so it belongs to the same water body without carving a bypass.
        for end,inside,witness in ((0,1,complete[0]),(-1,-2,complete[-1])):
            port,bank=route[end],route[inside]
            if land[tuple(port)] or not np.all(np.abs(port-bank)==1):
                continue
            corners=np.array([[port[0],bank[1]],[bank[0],port[1]]])
            water=corners[~land[tuple(corners.T)]]
            if len(water):
                route[end]=water[np.argmin(np.sum((water-witness)**2,axis=1))]
        contacts.append(dict(lake_witness_yx=(complete[0]+box[:2]).tolist(),
            lake_shore_yx=(route[0]+box[:2]).tolist(),lake_approach_wet_steps=start,
            sea_witness_yx=(complete[-1]+box[:2]).tolist(),sea_shore_yx=(route[-1]+box[:2]).tolist(),
            sea_approach_wet_steps=len(complete)-stop-1))
        routes.append(route)
    return routes,contacts


def land_footprint(sheet, root, graph, box):
    if sheet=='lp':
        path,sha=INPUTS['partition']
        partition=checked(root,dict(path=path,sha256=sha))
        c=grid_window(partition,'cls',box)
        ids=grid_window(partition,'lake_id',box)
        return (c>=4)&(ids==0),sha,c
    reg=graph['map_registration']
    ref=dict(path=reg['reference'],sha256=reg['reference_sha256'])
    with Image.open(checked(root,ref)) as im:
        y,x,b,r=box
        rgb=np.asarray(im.crop((x,y,r,b)).convert('RGB'),dtype=np.int16)
    red,green,blue=rgb.transpose(2,0,1)
    return ~((blue-red>72)&(blue-green>25)),ref['sha256'],None


def grade_terrain(lines,land,box,distance,head,depth,side_grade,upland_grade):
    """A terrain surface computed from two fixed beds and positive landward rises.

    The least uphill cost from either fixed bed gives the dry terrain heights.
    The transition to the smaller upland grade produces elevated shoulders. The
    surface is accepted only when independent steepest descent finds both mouths.
    """
    require(all(np.isfinite([head,depth,side_grade,upland_grade])) and head>0 and depth>0
            and 0<upland_grade<=side_grade,'Invalid lake head, bed depth or upland gradient')
    routes,_=shore_routes(lines,land,box)
    require(2<=len(routes)<255 and len(np.unique(np.vstack(routes),axis=0))==sum(map(len,routes)),
            'Divergent valley courses must be separate')
    outline=Image.new('L',land.shape[::-1])
    all_points=np.vstack(routes)
    hull=all_points[ConvexHull(all_points).vertices]
    ImageDraw.Draw(outline).polygon([tuple(map(int,p[::-1])) for p in hull],fill=1)
    eligible=ndimage.binary_dilation(np.asarray(outline,dtype=bool),iterations=3)&land
    # Wet control points may touch a lake/coast. The terrain DEM contains dry
    # terrain and the two narrow channel lines only, never infills open water.
    active=eligible.copy()
    floor=np.full(land.shape,np.nan)
    channel=np.zeros(land.shape,np.uint8)
    paths=[]
    for code,route in enumerate(routes,1):
        p=tuple(route.T)
        steps=distance(route[:-1]+box[:2],route[1:]+box[:2])
        chain=np.r_[0.,np.cumsum(steps)]
        level=head*(1-chain/chain[-1])
        require(np.all(np.diff(level)<0),'Channel must descend continuously')
        require(land[p][1:-1].all(),'A valley interior must lie on dry terrain')
        channel[p]=code
        floor[p]=level-depth
        active[p]=True
        paths.append(np.column_stack((route+box[:2],chain,level,level-depth)))
    y,x=np.nonzero(active)
    idx=np.full(land.shape,-1,np.int32)
    idx[y,x]=np.arange(len(y))
    left,right,weights=[],[],[]
    # Material grades are positive throughout. Relative depth at the lake and
    # sea is common, so the bed and water surface have the same downstream fall.
    local_dist=ndimage.distance_transform_edt(channel==0)
    shoulder=upland_grade+(side_grade-upland_grade)*np.exp(-local_dist/8)
    for dy,dx in NEIGHBOURS:
        yy,xx=y+dy,x+dx
        ok=(yy>=0)&(xx>=0)&(yy<land.shape[0])&(xx<land.shape[1])
        a,b,c,d=y[ok],x[ok],yy[ok],xx[ok]
        linked=active[c,d]
        if dy and dx:
            linked &= active[a,d]|active[c,b]
        a,b,c,d=a[linked],b[linked],c[linked],d[linked]
        u,v=idx[a,b],idx[c,d]
        length=distance(np.column_stack((a,b))+box[:2],np.column_stack((c,d))+box[:2])
        cost=length*.5*(shoulder[a,b]+shoulder[c,d])
        left.extend([u,v]);right.extend([v,u]);weights.extend([cost,cost])
    cy,cx=np.nonzero(channel)
    extra=len(y)
    left.append(np.full(len(cy),extra));right.append(idx[cy,cx]);weights.append(floor[cy,cx]+depth+1)
    network=sparse.coo_matrix((np.concatenate(weights),(np.concatenate(left),np.concatenate(right))),
                              shape=(extra+1,extra+1)).tocsr()
    elevations=dijkstra(network,directed=True,indices=extra)[:-1]-depth-1
    surface=np.full(land.shape,np.nan)
    reached=np.isfinite(elevations)
    surface[y[reached],x[reached]]=elevations[reached]
    require(np.allclose(surface[cy,cx],floor[cy,cx],rtol=0,atol=1.e-8),
            'Requested land grades cannot protect both outlet floors')
    surface[cy,cx]=floor[cy,cx]
    return dict(surface_m=surface,channel_id=channel,eligible_land=eligible,
                **{f'outlet_{i}':path for i,path in enumerate(paths,1)})


def steepest_receivers(surface,box,distance):
    """First strictly steepest D8 receiver as a crop-local flat index per cell."""
    y,x=np.nonzero(np.isfinite(surface))
    h,w=surface.shape
    receivers=np.arange(h*w,dtype=np.int32).reshape(h,w)
    steepest=np.zeros((h,w))
    for dy,dx in (*NEIGHBOURS,*[(-y,-x) for y,x in NEIGHBOURS]):
        yy,xx=y+dy,x+dx
        ok=(yy>=0)&(xx>=0)&(yy<h)&(xx<w)
        a,b,c,d=y[ok],x[ok],yy[ok],xx[ok]
        if dy and dx:
            ok=np.isfinite(surface[a,d])|np.isfinite(surface[c,b])
            a,b,c,d=a[ok],b[ok],c[ok],d[ok]
        length=distance(np.column_stack((a,b))+box[:2],np.column_stack((c,d))+box[:2])
        slope=(surface[a,b]-surface[c,d])/length
        keep=slope>steepest[a,b]
        aa,bb=a[keep],b[keep]
        steepest[aa,bb]=slope[keep]
        receivers[aa,bb]=c[keep]*w+d[keep]
    return receivers


def drainage(fields,box,distance,*,diagnose=False):
    """Route raw terrain by its steepest downward D8 edge; report the separating ridge."""
    surface=fields['surface_m']
    h,w=surface.shape
    y,x=np.nonzero(np.isfinite(surface))
    receivers=steepest_receivers(surface,box,distance)
    dest=receivers.ravel()
    for _ in range((h*w).bit_length()):
        dest=dest[dest]
    dest=dest.reshape(h,w)
    ids=np.zeros((h,w),np.uint8)
    codes=range(1,int(fields['channel_id'].max())+1)
    route_checks=[]
    for k in codes:
        route=fields[f'outlet_{k}'][:,:2].astype(int)-box[:2]
        mouth=tuple(route[-1])
        terminal=mouth[0]*w+mouth[1]
        observed,counts=np.unique(dest[tuple(route.T)],return_counts=True)
        problems=[]
        for target,count in zip(observed,counts):
            if target==terminal:
                continue
            sy,sx=divmod(int(target),w)
            pad=np.pad(surface,1,constant_values=np.nan)
            surroundings=pad[sy:sy+3,sx:sx+3]
            around=[[None if np.isnan(v) else float(v) for v in row] for row in surroundings]
            where=np.flatnonzero(dest[tuple(route.T)]==target)
            problems.append(dict(sink_yx=(np.array([sy,sx])+box[:2]).tolist(),station_count=int(count),
                first_last_bad_route_index=where[[0,-1]].tolist(),sink_stencil_m=around))
        route_checks.append(dict(code=k,route_cells=len(route),mouth_yx=(route[-1]+box[:2]).tolist(),
            last_route_points=(route[-4:]+box[:2]).tolist(),other_terminals=problems))
        if not diagnose:
            require(not problems,'A marked outlet left its coastal catchment: '+str(problems[:2]))
        ids[np.isfinite(surface)&(dest==terminal)]=k
    if diagnose:
        return dict(routes=route_checks,terrain_cells=len(y),unassigned_cells=int((ids[y,x]==0).sum()))
    require(np.all(ids[y,x]>0),'Unintended dry sink in divergent terrain')
    boundary=np.zeros((h,w),bool)
    for k in codes:
        boundary |= (ids==k)&ndimage.binary_dilation((ids!=0)&(ids!=k))
    dry=fields['eligible_land']&(fields['channel_id']==0)
    # Count only genuinely elevated dry divide cells above *both* bordering
    # valley floors (their lake stage is the highest stream-floor datum).
    lake_floor=max(fields[f'outlet_{k}'][0,4] for k in codes)
    crest=boundary&dry&(surface>lake_floor)
    require(all((crest&(ids==k)).any() for k in codes),'No elevated interfluve separating the outlet catchments')
    stage=max(fields[f'outlet_{k}'][0,3] for k in codes)
    return ids,crest,dict(catchment_cells=[int((ids==k).sum()) for k in codes],
        raised_divide_cells=int(crest.sum()),maximum_divide_above_lake_floor_m=float(surface[crest].max()-lake_floor),
        divide_cells_above_common_lake_stage=int((crest&(surface>stage)).sum()),
        maximum_divide_above_common_lake_stage_m=float(surface[crest].max()-stage),
        unintended_sinks=0,verified_outlet_mouths=len(codes))


def execute_divergence(profile,root,out,*,resume=False,on_phase=None):
    keys={'schema','sheet','network','water_body','lake_stage_m','stage_basis',
          'channel_depth_m','valley_side_grade','upland_grade','native_bbox'}
    want_feeders='tributary_thresholds_km2' in profile
    if want_feeders:
        keys.add('tributary_thresholds_km2')
    exact_keys(profile,keys,'Lake divergence terrain request')
    if want_feeders:
        thresholds=profile['tributary_thresholds_km2']
        require(isinstance(thresholds,list) and thresholds,'Expected tributary initiation areas in km2')
        thresholds=[number(v,'tributary_thresholds_km2',positive=True) for v in thresholds]
        require(all(a<b for a,b in zip(thresholds,thresholds[1:])),'Tributary thresholds must increase')
    sheet=profile['sheet']
    require(sheet in SHAPES,'Unknown divergent lake sheet')
    declared.require_inside(sheet,[0,0,*SHAPES[sheet]],root=root)
    ref=profile['network']
    graph=load_json(checked(MODEL.parents[1],ref))
    require(graph['sheet']==sheet and graph['authority']=='D-112' and
            tuple(graph['native_shape'])==SHAPES[sheet] and graph['route_policy']['sea_stage_m']==0,
            'A registered divergent lake and exact marine stage are required')
    basis=profile['stage_basis']
    trial=basis=='engineering_trial'
    if not trial:
        require(isinstance(basis,dict) and set(basis)=={'path','sha256'},
                'A stage requires an identified lake boundary control or a labelled trial')
        source=load_json(checked(root,basis))
        require(source['sheet']==sheet and source['water_body']==profile['water_body'] and
                source['datum']=='planet_mean_sea_level' and source['lake_stage_m']==profile['lake_stage_m']
                and source['sea_stage_m']==0,'Supplied boundary elevations belong to a different lake or datum')
    lines=branches(graph,profile['water_body'])
    box=native_box(lines,SHAPES[sheet])
    land,land_identity,classes=land_footprint(sheet,root,graph,box)
    _,contacts=shore_routes(lines,land,box)
    tr=dict(path=f'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/{sheet}/candidate_transform.json',
            sha256=TRANSFORMS[sheet])
    transform=NativeTransform.from_json(checked(root,tr))
    def distance(a,b):
        return 1000*gc_km(*transform.latlon(*a.T),*transform.latlon(*b.T))
    fields=grade_terrain(lines,land,box,distance,profile['lake_stage_m'],
                         profile['channel_depth_m'],profile['valley_side_grade'],profile['upland_grade'])
    ids,crest,proof=drainage(fields,box,distance)
    fields.update(catchment=ids,raised_divide=crest)
    dry=fields['eligible_land']&np.isfinite(fields['surface_m'])
    context=dict(finite_dry_cells=int(dry.sum()),class_cells=None)
    if classes is not None:
        values,counts=np.unique(classes[dry],return_counts=True)
        context['class_cells']={str(int(v)):int(c) for v,c in zip(values,counts)}
        context['fixed_role_candidates']=int((dry&np.isin(classes,[4,5,7,9,10,11])).sum())
    # A requested window always takes its grades and divide from the complete
    # anchored system; neighbouring requests therefore share identical heights.
    cut=profile['native_bbox']
    if cut is None:
        cut=box
    require(isinstance(cut,list) and len(cut)==4 and all(type(v) is int for v in cut) and
            box[0]<=cut[0]<cut[2]<=box[2] and box[1]<=cut[1]<cut[3]<=box[3],'Invalid divergence window')
    if want_feeders:
        from .lake_tributaries import build_tributaries
        network,measurements=build_tributaries(fields,box,transform,thresholds)
        fields.update({'tributary_'+name:value for name,value in network.items()})
    window=(slice(cut[0]-box[0],cut[2]-box[0]),slice(cut[1]-box[1],cut[3]-box[1]))
    for key in ('surface_m','channel_id','eligible_land','catchment','raised_divide'):
        fields[key]=fields[key][window]
    state=dict(schema='divergent-lake-terrain-result-v1',status='BOUNDED_NATIVE_TRIAL' if trial else 'BOUNDED_NATIVE_PROPOSAL',
        request=profile,native_bbox=cut,system_bbox=box,land_source_sha256=land_identity,transform=tr,
        code={n:file_identity(MODEL/n)['sha256'] for n in ('district_carver.py','lake_divergence.py')},
        controls=ref,native_shore_contacts=contacts,raw_drainage=proof,ground_context=context,
        water_stage_at_every_sea_mouth_m=0.,production_height_application=False,
        route_columns=['native_y','native_x','chainage_m','water_surface_m','channel_bed_m'],
        datum='planet_mean_sea_level',stage_basis=basis,
        terrain_role='Finite eligible_land cells carry proposed interfluve elevations. Merge requires the actual '
                     'R12-2 shore-plain mean and all protected local heights, including any existing summits, passes '
                     'or structural margins. Wet endpoint elevations are boundary witnesses; lake and sea keep their own beds.',
        scientific_acceptance=False)
    if want_feeders:
        state['code']['lake_tributaries.py']=file_identity(MODEL/'lake_tributaries.py')['sha256']
        state['tributaries']=dict(schema='terrain-feeder-network-v1',scope='complete_native_system',
            system_bbox=box,array_prefix='tributary_',coordinate_order='native_yx',thresholds_km2=thresholds,
            threshold_basis='Requested engineering stream-initiation areas in square kilometres of dry catchment.',
            encoding='For threshold index i, t{i}_path_offsets partitions t{i}_path_node. Each node index '
                     'addresses node_yx, receiver_yx, first_contact_yx, contributing_km2 and outlet_code. '
                     'Follow the receiver on the last node to the next confluence, main channel or coastal mouth.',
            measurements=measurements)
    signature=hashlib.sha256(canonical_bytes(state)).hexdigest()
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    with _writer_lock(out/'carver.lock'):
        journal=CheckpointStore(out/'journal',signature,max_entries=1,
                                max_blob_bytes=2*sum(v.nbytes for v in fields.values())+65536)
        stored=journal.recover()
        if stored:
            require(resume,'Existing divergent terrain requires resume')
            return stored[0]['state']
        with io.BytesIO() as stream:
            np.savez_compressed(stream,**fields)
            journal.commit(stream.getvalue(),state,on_phase=on_phase)
    return state
