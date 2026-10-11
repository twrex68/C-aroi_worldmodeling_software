"""Illustrative connected-water bed families, explicitly not inferred bathymetry."""
from pathlib import Path
import math
import numpy as np
from scipy.sparse.csgraph import dijkstra
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
import inventory_carrand_v4 as inv
import build_carrand_families_v1 as families
import carrand_channel_graph_v1 as water_graph
PROFILE=PKG/'profiles/carrand_channel_beds_v1.json'
def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    levels=load_json(paths['levels']);zpack=families.payload(levels);surface=zpack['water_surface_m'];origin=zpack['native_origin_yx'];oy,ox=origin
    part=load_json(paths['partition']);features=families.payload(part)['feature_code'];domain=features>0
    study=load_json(paths['study']);morph=families.payload(study);clear=morph['bank_clearance_km'][domain].astype(float)
    design=load_json(paths['design']);context=load_json(paths['context']);world,frame=inv.geometry(load_json(paths['geometry']));t=frame.transform
    graph,index,yy,xx=water_graph.graph(domain,origin,t,world.planet.radius_m);codes=features[domain]
    # Measured width supports the scale of a declared design prior. It does not
    # estimate past erosion, geology, lake age, flow or actual depth.
    background=cfg['cell_edge_depth_m']+cfg['flowing_depth_increment_m']*(-np.expm1(-clear/cfg['flowing_width_scale_km']))
    depression=np.zeros(len(yy));basins=[]
    for row in part['features']:
        if row['kind']!='lake basin':continue
        take=codes==row['code'];ids=np.flatnonzero(take);centre=int(ids[np.argmax(clear[take])]);maximum=float(clear[centre])
        proposal=next(v for v in design['proposal'] if v['code']==row['code']);length=proposal['guide_length_km'];scale=max(20.,.55*length)
        land=next(v for v in context['basin_land_context'] if v['code']==row['code']);relief=float(land['baseline_ring_m_p10_p50_p90'][2]-land['baseline_ring_m_p10_p50_p90'][0])
        exponent=float(np.clip(.9+relief/200,.9,1.5));distance=dijkstra(graph,indices=centre,directed=False)
        amplitude=cfg['middle_depth_scale_m_per_km']*maximum
        depression+=amplitude*np.exp(-(distance/scale)**2)*(-np.expm1(-clear/10.))**exponent
        basins.append(dict(code=row['code'],label=proposal['label'],area_km2=row['area_km2'],design_surface_m=row['design_surface_m'],
                           centre_native_yx=[int(yy[centre]+oy),int(xx[centre]+ox)],maximum_bank_clearance_km=maximum,
                           axial_decay_scale_km=scale,design_depression_amplitude_m=amplitude,shore_shape_exponent=exponent,
                           relief_context_m=relief,scope='Measured bank shape with a designer-selected depth prior; the land-relief proxy varies bed curvature but does not infer bathymetry.'))
    middle=background+depression
    # Each six fixed mouth depths retains its exact float64 authored value.
    # A compact support in water blends its local bed to the scenario; the
    # support radius is a modelling choice and never cuts through a dry bank.
    receivers=[]
    for row in levels['receivers']:
        y,x=row['support_cell_yx'];node=int(index[y-oy,x-ox]);dist=dijkstra(graph,indices=node,directed=False,limit=cfg['mouth_blend_radius_km']);u=np.clip(dist/cfg['mouth_blend_radius_km'],0,1)
        weight=(1-u)**2*(1+2*u);receivers.append((row,node,weight))
    lat=np.radians(t[3]+t[4]*(xx+ox)+t[5]*(yy+oy))
    area=world.planet.radius_m**2*(math.pi/180)**2*abs(t[1]*t[5]-t[2]*t[4])*float(np.sinc(t[4]/360)*np.sinc(t[5]/360))*np.cos(lat)/1e6
    arrays={'native_origin_yx':origin};scenarios=[];checks=[]
    def check(name,ok):checks.append(dict(check=name,passed=bool(ok)))
    for name,factor in cfg['depth_families'].items():
        depth=cfg['cell_edge_depth_m']+factor*(middle-cfg['cell_edge_depth_m'])
        for row,node,weight in receivers:depth+=weight*(row['depth_below_receiving_m']-depth[node])
        for row,node,weight in receivers:depth[node]=row['depth_below_receiving_m']
        check(name+'_all_water_open',np.isfinite(depth).all() and np.min(depth)>0)
        check(name+'_authored_mouth_depths_exact',all(depth[node]==row['depth_below_receiving_m'] for row,node,weight in receivers))
        grid=np.full(domain.shape,np.nan);grid[domain]=depth;arrays[name+'_depth_m']=grid
        summaries=[]
        for basin in basins:
            mask=codes==basin['code'];d=depth[mask];a=area[mask]
            summaries.append(dict(code=basin['code'],label=basin['label'],maximum_depth_m=float(d.max()),area_weighted_mean_depth_m=float(np.dot(d,a)/a.sum()),volume_km3=float(np.dot(d,a)/1000)))
        c4=next(v for v in design['proposal'] if v['code']==14);edge=next(v for v in study['reaches'] if v['source']=='carrand');points=np.array(edge['course_native_yx'])[c4['first_index']:c4['last_index']+1]-origin;c4depth=grid[points[:,0],points[:,1]]
        scenarios.append(dict(name=name,factor=factor,basins=summaries,total_corridor_volume_km3=float(np.dot(depth,area)/1000),
                              C4_guide_depth_range_m=[float(c4depth.min()),float(c4depth.max())],selected=False))
    check('nested_depth_families',np.all(arrays['shallower_depth_m'][domain]<=arrays['middle_depth_m'][domain]+1e-9) and np.all(arrays['middle_depth_m'][domain]<=arrays['deeper_depth_m'][domain]+1e-9))
    check('all_dry_cells_excluded',all(np.isnan(v[~domain]).all() for k,v in arrays.items() if k.endswith('_depth_m')))
    payload=report.with_name('CARRAND_CHANNEL_BED_FAMILIES_v1.npz')
    with payload.open('xb') as f:np.savez_compressed(f,**arrays)
    dest=report.with_name('CARRAND_CHANNEL_BED_FAMILIES_v1.json')
    record=dict(schema='carrand-channel-bed-families-v1',inputs=cfg['inputs'],parameters={k:v for k,v in cfg.items() if k!='inputs'},basins=basins,scenarios=scenarios,
                checks=checks,payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
                method='Width-scaled smooth basin depressions measured along connected water; varying shore curvature uses labelled inherited relief context. Flowing reaches retain positive submerged beds. Exact authored valley-mouth depths are blended locally in all three families.',
                uncertainty='Three illustrative design scenarios, not confidence limits or bathymetric observations. Width/relief supports morphology; amplitude, shape and blend scales are design assumptions.',
                scope='Candidate physical extents and bed character for four intermediate basins and their connected northern reaches. Named-lake beds, Saral and downstream Falls/estuary beds remain separate. No discharge, water-balance or hydraulic validation.',
                selected_family=None,physical_beds_approved=False,physical_partition_approved=False,terrain_adopted=False)
    write_new_json(dest,record)
    for k,p in paths.items():check('unchanged_'+k,file_identity(p)['sha256']==cfg['inputs'][k]['sha256'])
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),Path(families.__file__),Path(water_graph.__file__))))
