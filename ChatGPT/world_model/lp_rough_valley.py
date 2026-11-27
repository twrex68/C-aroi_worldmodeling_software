"""Grade the P11 lake approach through LP-2 raised ridge and hill terrain."""
import hashlib
import io
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.sparse.csgraph import dijkstra
from cearoi_metric_v1 import gc_km
from cearoi_native_geom_v1 import NativeTransform

from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .contracts import exact_keys
from .lake_divergence import steepest_receivers
from .lp_basin_corridor import RANGES, ROUGH, graph, require
from .lp_district_window import INPUTS, grid_window
from .lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from .lp_terrain_bindings import MODEL, checked_sha
from .obligations import declared
from .refinement_feedback import _writer_lock
from .safe_io import file_identity, load_json, resolve_asset

SCHEMA = 'district-carver-lp-rough-valley-v1'
ROUTE = 'ChatGPT/world_model/evidence/bc27/build_r1/out/0f/journal/commit-000001.json'
ROUTE_SHA = '40ff8f0cd92eb267a9b98c13ba482764d47f0f0ed2a6def9104788792600f29c'
TABLE = 'v3_new_world/modeling/intermediates/rf1/uplift_field_20260927_v2_lp/lp_uplift_table.json'
TABLE_SHA = '35c7dea4bb37cd269c9fca2a6dc259524092475aa6477374d4b1c3d8bd1f3854'
RULE = 'AUTHOR_RULINGS_2026-09-26_R102.md'
RULE_SHA = '71fe6b3c067ff43371a64203223d18df32b71a4468f88e457dd55aa5b8fddfe9'


def construct(allowed, route, floor, origin, spacing, distance, mean_target, peak_target,
              membership, valley_width_km):
    """An uphill forest preserves a raised outer surface and carries the inner valley to its lake."""
    channel=np.zeros(allowed.shape,bool)
    local=route-origin
    channel[tuple(local.T)]=True
    require(allowed[tuple(local.T)][:-1].all() and (np.diff(floor)<0).all(), 'Lost dry corridor or floor grade')
    # The context follows the validated channel. The forest computes actual path distances
    # on the sphere; this preliminary outer cut only bounds its computational footprint.
    radius=ndimage.distance_transform_edt(~channel,sampling=spacing)
    land=allowed & (radius<=36.)
    domain=land|channel
    # Retain a single shared-face wet contact, identically to the signed guide.
    for dy,dx in ((1,1),(1,-1),(-1,1),(-1,-1)):
        cell=local[-1]+[dy,dx]
        if np.all(cell>=0) and np.all(cell<domain.shape) and not channel[tuple(cell)]:
            domain[tuple(cell)]=False
    network,ids,nodes=graph(domain,distance,origin,np.ones(domain.shape))
    seeds=ids[tuple(local.T)]
    cost,parent,root=dijkstra(network, indices=seeds, min_only=True, return_predecessors=True)
    found=np.flatnonzero(np.isfinite(cost))
    order=found[np.argsort(cost[found],kind='stable')]
    is_trunk=np.zeros(len(nodes),bool)
    is_trunk[seeds]=True
    route_index=np.full(len(nodes),-1,int)
    route_index[seeds]=np.arange(len(seeds))
    root_index=route_index[root[found]]
    require(np.all(root_index>=0),'Dry bank lacks a route to the valley floor')
    base=np.full(len(nodes),np.nan)
    base[found]=floor[root_index] + .00005*cost[found]
    y,x=nodes.T
    # Sinuous elongated hill crests. Mean and peak rise are separately carried targets.
    # The direction follows the mapped mountain front broadly north/south on native LP.
    ny=(y+origin[0])*spacing[0]
    nx=(x+origin[1])*spacing[1]
    ridge=np.cos(2*np.pi*(nx/45.+.26*np.sin(ny/42.)))
    regional_rise=mean_target[y,x]+(peak_target[y,x]-mean_target[y,x])*ridge
    valley_weight=np.clip(cost/(1000.*valley_width_km),0.,1.)
    valley_weight=valley_weight**2*(3.-2.*valley_weight)
    rises=np.maximum(0.,regional_rise)
    background=base+rises
    shaped=base+valley_weight*rises
    # Impose strict descent toward the trunk. Lowering the near-channel surface cannot
    # disturb exterior cells: background is itself strictly graded on these same edges.
    for k in order:
        if is_trunk[k]:
            continue
        prev=parent[k]
        require(prev>=0 and cost[prev]<cost[k],'Ungraded rough-country bank')
        rise=.00005*(cost[k]-cost[prev])
        background[k]=max(background[k],background[prev]+rise)
        desired=base[k]+valley_weight[k]*(background[k]-base[k])
        shaped[k]=background[k] if valley_weight[k]==1. else max(desired,shaped[prev]+rise)
    exterior=cost[found]>=1000.*valley_width_km
    require(np.array_equal(background[found[exterior]],shaped[found[exterior]]),
            'Valley incision changed an outer hill')
    def grid(values):
        result=np.full(domain.shape,np.nan)
        cells=nodes[found]
        result[tuple(cells.T)]=values[found]
        return result
    original_z=grid(background)
    surface=grid(shaped)
    receivers=steepest_receivers(surface,[*origin,0,0],distance).ravel()
    terminal=receivers.copy()
    for _ in range(terminal.size.bit_length()):
        terminal=terminal[terminal]
    sink=np.ravel_multi_index(local[-1],surface.shape)
    require(np.all(terminal[np.isfinite(surface.ravel())]==sink),'A hill-country cell drains to another sink')
    at=np.ravel_multi_index(local[0],surface.shape)
    raw=[at]
    while at!=sink:
        at=receivers[at]
        raw.append(at)
    actual=np.column_stack(np.unravel_index(raw,surface.shape))+origin
    outside=(grid(cost)>=valley_width_km*1000.) & (membership>0.)
    require(outside.any() and (original_z[outside]-grid(base)[outside]).max()>0., 'Missing raised outer hills')
    return dict(surface_m=surface,background_m=original_z,plain_datum_m=grid(base),
                distance_to_channel_m=grid(cost),membership=membership,mean_rise_target_m=mean_target,
                peak_rise_target_m=peak_target,rough_outside_valley=outside),actual


def execute_rough_valley(p,root,out,*,resume=False,on_phase=None):
    exact_keys(p,{'schema','basin','summit_relief_trial_m','valley_half_width_km','native_bbox'},'P11 rough valley')
    relief,width=p['summit_relief_trial_m'],p['valley_half_width_km']
    require(p['schema']==SCHEMA and p['basin']=='P11' and type(relief) in (int,float) and
            np.isfinite(relief) and relief>0 and type(width) in (int,float) and 0<width<36,'Invalid P11 trial')
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    path=resolve_asset(MODEL.parents[1],ROUTE)
    checked_sha(path,ROUTE_SHA)
    record=load_json(path)
    old=record['state']
    require(old['source_obligation']=='OBL-R127-1-P11' and old['ruled_leg']['partition_lake_id']==2
            and old['request']['receiver_stage_m']==35.,'Wrong P11 receiving controls')
    sources={ROUTE:ROUTE_SHA}
    def asset(rel,sha):
        file=resolve_asset(root,rel)
        sources[rel]=checked_sha(file,sha)
        return file
    checked_sha(MODEL.parents[1]/RULE,RULE_SHA)
    sources[RULE]=RULE_SHA
    settings=load_json(asset(TABLE,TABLE_SHA))['uplands_v9']['regions_v16']
    region,=[i for i in settings['regions'] if i['region']=='LP-2']
    kind=region['kind']
    fractions=settings['kinds_used'][kind]
    require(kind=='raised ridge and hill' and fractions==[.25,.45] and region['index']==6
            and settings['env_sigma_km']==60., 'R102/103 regional envelope changed')
    box=old['system_bbox']
    origin=np.array(box[:2])
    a,b,c,d=box
    panel=resolve_asset(path.parent,record['blob']['path'])
    sources['candidate_terrain_blob_sha256']=checked_sha(panel,record['blob']['sha256'])
    with np.load(panel,allow_pickle=False) as f:
        admissible=f['admissible_plain']
        route=f['raw_route_yx']
        levels=f['route_elevation_m']
        water=f['receiving_water']
        source_basin=f['source_basin']
    require(water[tuple(route[-1]-origin)] and source_basin[tuple(route[0]-origin)],'Lost P11 basin or lake')
    rough_source=asset(*ROUGH)
    rough=grid_window(rough_source,'region_id',box)
    with np.load(rough_source,allow_pickle=False) as f:
        membership=f['region_m'][a:c,b:d].astype(float)
    membership=np.where(rough==region['index'],membership,0.)
    require(np.isfinite(membership).all() and np.all((membership>=0)&(membership<=1)),'Invalid regional support')
    ranges=grid_window(asset(*RANGES),'range_id',box)
    transform=NativeTransform.from_json(asset(TRANSFORM,TRANSFORM_SHA))
    def distance(u,v):
        return 1000.*gc_km(*transform.latlon(*u.T),*transform.latlon(*v.T))
    lat,_=transform.latlon((a+c-1)*.5,(b+d-1)*.5)
    spacing=np.asarray(transform.mean_step_km(lat))
    cls=grid_window(asset(*INPUTS['partition']),'cls',box)
    hills=np.isin(cls,[5,6])
    # These are trial summit heights placed on mapped lone and hill footprints.
    # Registered 60 km regional averaging and both height fractions are kept.
    # A wide support window limits the effect of outer boundaries on the proven corridor.
    pad=np.ceil(4.*60./spacing).astype(int)+1
    large=[max(0,a-int(pad[0])),max(0,b-int(pad[1])),min(7572,c+int(pad[0])),min(8192,d+int(pad[1]))]
    part=resolve_asset(root,INPUTS['partition'][0])
    wide=grid_window(part,'cls',large)
    sample=np.isin(wide,[5,6])
    require(hills.any() and sample.any(),'No mapped lone/hill summit support')
    weights=ndimage.gaussian_filter(sample.astype(float),60./spacing,mode='constant')
    sums=ndimage.gaussian_filter(np.where(wide==5,relief,np.where(wide==6,.65*relief,0.)),60./spacing,mode='constant')
    inset=np.s_[a-large[0]:c-large[0], b-large[1]:d-large[1]]
    envelope=np.divide(sums[inset],weights[inset],out=np.zeros_like(membership),where=weights[inset]>0.)
    # Preserve the established R124 square window and also the extrema of local 30 km
    # pixel radii across this approach. No rebuilt crest datum can be bypassed by the curve.
    mountain=np.isin(cls,[4,5])
    interior=np.zeros_like(mountain)
    radii=sorted({max(1,int(round(30./k))) for k in (*spacing,np.sqrt(spacing.prod()))})
    for r in radii:
        interior |= ndimage.uniform_filter(mountain.astype(float),2*r+1,mode='nearest')>=.35
    allowed=admissible & (ranges==0) & np.isin(rough,[0,region['index']]) & ~interior
    mean,peak=(membership*f*envelope for f in fractions)
    fields,raw=construct(allowed,route,levels,origin,spacing,distance,mean,peak,membership,width)
    finite=np.isfinite(fields['surface_m'])
    raw_ix=tuple((raw-origin).T)
    surface=fields['surface_m']
    outside=fields['rough_outside_valley']
    positive=outside & (membership>.5)
    require(positive.any() and (finite&water).sum()==1 and not (finite&~(allowed|water)).any(),
            'The rough valley has an unsupported or extra wet cell')
    require(np.all(np.diff(surface[raw_ix])<0) and surface[raw_ix][-1]==35., 'Raw P11 route lost grade or stage')
    require(np.abs(raw[-2]-raw[-1]).sum()==1,'P11 inlet must meet the lake on a cell face')
    cut=p['native_bbox'] if p['native_bbox'] is not None else box
    require(isinstance(cut,list) and len(cut)==4 and all(type(i) is int for i in cut)
            and a<=cut[0]<cut[2]<=c and b<=cut[1]<cut[3]<=d,'Invalid P11 trial window')
    clip=np.s_[cut[0]-a:cut[2]-a,cut[1]-b:cut[3]-b]
    delta=surface[positive]-fields['plain_datum_m'][positive]
    state=dict(schema='lp-rough-valley-result-v1',status='BOUNDED_ENGINEERING_TRIAL',request=p,
               native_bbox=cut,system_bbox=box,sources=sources,source_yx=raw[0].tolist(),shore_yx=raw[-1].tolist(),
               sources_of_rulings=['R100-2.LP-2','R101-1.LP-2','R102-1','R103-3','R124-1','R127-1.P11'],
               code={n:file_identity(MODEL/n)['sha256'] for n in ('lp_rough_valley.py','lp_basin_corridor.py',
                   'lake_divergence.py','district_carver.py')},
               region='LP-2',summit_envelope_sigma_km=60.,summit_basis='Trial lone summit relief and 0.65 times '
               'that relief on mapped hills, smoothed across neighbouring mapped summit support. Production requires '
               'the rebuilt summit envelope and plain datum.',mean_peak_fractions=fractions,r124_radius_px=radii,
               finite_cells=int(finite.sum()),raw_route_cells=len(raw),raw_route_rough_cells=int((membership[raw_ix]>0).sum()),
               raw_length_km=float(distance(raw[:-1],raw[1:]).sum()/1000), wet_contacts=int((finite&water).sum()),
               exterior_rough_cells=int(outside.sum()),outer_core_cells=int(positive.sum()),
               exterior_rough_max_change_m=float(np.max(np.abs(surface[outside]-fields['background_m'][outside]))),
               core_rise_p10_p50_p90_max_m=[float(i) for i in np.percentile(delta,[10,50,90,100])],
               unintended_sinks=0,mountain_interior_hits=int((finite&interior).sum()),
               range_hits=int((finite&(ranges!=0)).sum()),production_height_application=False)
    fields={k:f[clip] for k,f in fields.items()}
    fields.update(raw_route_yx=raw,raw_route_height_m=surface[raw_ix],candidate_route_yx=route,
                  r124_interior=interior[clip],allowed_dry=allowed[clip],receiving_water=water[clip])
    signature=hashlib.sha256(canonical_bytes(state)).hexdigest()
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    with _writer_lock(out/'carver.lock'):
        store=CheckpointStore(out/'journal',signature,max_entries=1,
                              max_blob_bytes=2*sum(v.nbytes for v in fields.values())+65536)
        prior=store.recover()
        if prior:
            require(resume,'Existing rough valley requires explicit resume')
            return prior[0]['state']
        with io.BytesIO() as stream:
            np.savez_compressed(stream,**fields)
            store.commit(stream.getvalue(),state,on_phase=on_phase)
    return state
