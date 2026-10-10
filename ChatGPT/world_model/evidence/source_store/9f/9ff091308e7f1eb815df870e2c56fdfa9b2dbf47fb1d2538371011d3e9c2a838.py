"""Independent saved-output checks; no import of the design adapter."""
from pathlib import Path
import math
import numpy as np
from scipy import ndimage as ndi
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_pool_profile_study_v1.json'

def worker(report):
    cfg=load_json(PROFILE);directory=PKG/'evidence/carrand_pool_profile_study_v1.work'
    receipt=load_json(PKG/'evidence/carrand_pool_profile_study_v1.json')
    r=load_json(directory/'CARRAND_POOL_PROFILE_STUDY_v1.json');checks={}
    inputs=cfg['inputs'];read=lambda k:load_json(ROOT/inputs[k]['path'])
    checks['bounded_result']=receipt['passed'] and receipt['accounting']['active_processes']==0
    checks['artifact_identities']=all(file_identity(directory/name)==v for name,v in receipt['result']['artifacts'].items())
    checks['pinned_sources']=r['inputs']==inputs and all(file_identity(ROOT/v['path'])['sha256']==v['sha256'] for v in inputs.values())
    approvals=[read(k) for k in ('flow_approval','falls_approval','saral_approval')]
    checks['approved_geography_preserved']=all(a['approved'] and all(file_identity(ROOT/a[k]['path'])['sha256']==a[k]['sha256'] for k in ('plate','control')) for a in approvals)
    with np.load(directory/'CARRAND_POOL_PROFILE_STUDY_v1.npz',allow_pickle=False) as a:
        domain=a['domain'];zones=a['pool_zone'];clear=a['bank_clearance_km'];origin=a['native_origin_yx']
    with np.load(ROOT/inputs['source_view']['path'],allow_pickle=False) as a:water=a['water_feature_id']
    with np.load(ROOT/inputs['outlet_patch']['path'],allow_pickle=False) as a:wet=a['wet_after'];removed=a['remove_artificial_barrier']
    old=read('previous_inventory')
    with np.load(ROOT/old['payload']['path'],allow_pickle=False) as a:expected=a['domain'].copy()
    oy,ox=map(int,origin)
    for p in old['lake_side_pockets']:
        for y,x in p['native_cells_yx']:expected[y-oy,x-ox]=False
    checks['exact_domain_and_lake_pockets']=np.array_equal(domain,expected) and domain.dtype==bool and int(domain.sum())==61108 and r['domain_cells']==61108
    checks['no_new_banks_or_named_lake_overlap']=not np.any(domain&~wet) and not np.any(domain&np.isin(water,(1,2,3,4))) and np.all(zones[~domain]==0) and np.all(domain[removed])
    checks['cardinal_connection']=ndi.label(domain,structure=ndi.generate_binary_structure(2,1))[1]==1
    world,frame=inv.geometry(read('geometry'));t=frame.transform
    # Vector spherical edge calculation, independent of the producer's pair helper.
    def lengths(coords):
        a=np.asarray(coords,float);lat=np.radians(t[3]+t[4]*a[:,1]+t[5]*a[:,0]);lon=np.radians(t[0]+t[1]*a[:,1]+t[2]*a[:,0])
        half=np.sin(np.diff(lat)/2)**2+np.cos(lat[:-1])*np.cos(lat[1:])*np.sin(np.diff(lon)/2)**2
        return world.planet.radius_m*2*np.arctan2(np.sqrt(half),np.sqrt(np.maximum(0,1-half)))/1000
    dy=float(lengths([[1700,4250],[1701,4250]])[0]);dx=float(lengths([[1700,4250],[1700,4251]])[0])
    computed=ndi.distance_transform_edt(wet,sampling=(dy,dx))
    checks['bank_clearance_uses_full_wet_geometry']=np.allclose(computed,clear,atol=4e-5,rtol=0)
    labels,n=ndi.label(domain&(computed>=cfg['morphology_radius_km']),structure=ndi.generate_binary_structure(2,1))
    large=[i for i in range(1,n+1) if int((labels==i).sum())>=cfg['minimum_core_cells']]
    checks['six_morphology_cores']=len(large)==len(r['cores'])==6 and {c['code'] for c in r['cores']}==set(range(10,16))
    core_ok=True;zone_ok=True
    for c in r['cores']:
        y,x=c['centroid_native_yx'];poss=sorted(large,key=lambda i:sum((np.array(np.nonzero(labels==i)).mean(axis=1)+origin-[y,x])**2))
        core=labels==poss[0];py,px=np.nonzero(core)
        core_ok &= len(py)==c['core_cells'] and np.allclose([py.mean()+oy,px.mean()+ox],[y,x],atol=1e-9)
        zone=zones==c['code'];zone_ok &= np.all(zone[core]) and ndi.label(zone,structure=ndi.generate_binary_structure(2,1))[1]==1 and int(zone.sum())==c['zone_cells']
    checks['morphology_centroids_and_counts']=bool(core_ok)
    checks['zones_connected_to_own_cores']=bool(zone_ok)
    expected_edges={('wuran','wuran_osul_confluence'),('osul','wuran_osul_confluence'),('wuran_osul_confluence','carrand_main_confluence'),('carrand','carrand_main_confluence'),('carrand_main_confluence','falls_head')}
    checks['accepted_combination_order']={(e['source'],e['destination']) for e in r['reaches']}==expected_edges and len(r['reaches'])==5
    parent={};path_ok=True;length_ok=True;profile_ok=True;node_levels=[s['node_surface_m'] for s in r['scenarios']]
    endpoint_coords={tuple(v['native_yx']) for v in r['nodes'].values()};seen_interiors=set()
    for e in r['reaches']:
        a=np.array(e['course_native_yx'],int);local=a-origin;ds=lengths(a);diff=np.diff(a,axis=0)
        path_ok &= np.all(domain[local[:,0],local[:,1]]) and np.all(np.max(np.abs(diff),axis=1)==1) and len({tuple(p) for p in a})==len(a)
        for (y,x),(sy,sx) in zip(local[:-1],diff):
            if sy and sx:path_ok &= bool(domain[y+sy,x] and domain[y,x+sx])
        for p,q in zip(map(tuple,a[:-1]),map(tuple,a[1:])):
            if p in parent:path_ok &= parent[p]==q
            parent[p]=q
        interiors={tuple(p) for p in a[1:-1]};path_ok &= not(interiors&seen_interiors) and not(interiors&endpoint_coords);seen_interiors.update(interiors)
        path_ok &= e['course_native_yx'][0]==r['nodes'][e['source']]['native_yx'] and e['course_native_yx'][-1]==r['nodes'][e['destination']]['native_yx']
        length_ok &= np.allclose(e['chainage_km'],np.r_[0,np.cumsum(ds)],atol=1e-7,rtol=0) and abs(ds.sum()-e['length_km'])<1e-7
        factor=np.where(zones[local[:,0],local[:,1]]>=11,cfg['pool_gradient_factor'],1.)
        length_ok &= np.array_equal(factor,np.array(e['grade_weight'])) and abs(float(np.sum(ds*(factor[:-1]+factor[1:])/2))-e['weighted_length_km'])<1e-7
        for j,(s,profile) in enumerate(zip(r['scenarios'],e['scenario_profiles_m'])):
            p=np.array(profile);drop=ds*(factor[:-1]+factor[1:])/2*s['connecting_reach_gradient_m_per_km']
            profile_ok &= np.all(np.diff(p)<0) and np.allclose(-np.diff(p),drop,atol=1e-8,rtol=0) and abs(p[0]-node_levels[j][e['source']])<1e-8 and abs(p[-1]-node_levels[j][e['destination']])<1e-8
    checks['all_paths_wet_no_dry_corners_no_crossing_interiors']=bool(path_ok)
    checks['independent_spherical_lengths_and_weights']=bool(length_ok)
    checks['positive_grades_and_shared_junction_heights']=bool(profile_ok)
    sink=tuple(r['nodes']['falls_head']['native_yx']);terminal=True
    for name in ('carrand','wuran','osul'):
        p=tuple(r['nodes'][name]['native_yx']);seen=set()
        while p!=sink:
            if p in seen or p not in parent:terminal=False;break
            seen.add(p);p=parent[p]
    checks['acyclic_tree_to_approved_falls']=terminal and list(sink)==np.rint(load_json(ROOT/approvals[1]['control']['path'])['falls']['course_native_yx'][0]).astype(int).tolist()
    flow=read('flow');loc_ok=True
    for name,item in flow['confluence_areas'].items():
        y,x=r['nodes'][name]['native_yx'];cy,cx=item['approximate_native_locator_yx']
        loc_ok &= 0<math.hypot((y-cy)*dy,(x-cx)*dx)<=cfg['design_search_radius_km'] and not r['nodes'][name]['approved_exact_point']
    checks['study_nodes_not_fixed_annotation_centroids']=bool(loc_ok) and not r['exact_current_geometry_approved']
    lake_ok=True;plain_ok=True;relief={v['name'].lower():v for v in read('relief')['lakes']}
    for s in r['scenarios']:
        lake_ok &= min(v['surface_m'] for v in s['lakes'].values())>=500-1e-8 and s['lakes']['saral']['surface_m']>s['lakes']['carrand']['surface_m'] and s['node_surface_m']['falls_head']==400
        for name,v in s['lakes'].items():
            plain=relief[name]['plain_class12_ring'];shore=relief[name]['shore']['minimum_m'];lift=v['plain_mean_raise_from_F80_m']
            plain_ok &= abs(v['required_surrounding_plain_mean_m']-v['surface_m']-35)<1e-8 and abs(lift-(v['surface_m']+35-plain['mean_m']))<1e-8 and abs(max(0.,v['surface_m']-(shore+lift))-v['uniform_translation_shore_deficit_m'])<1e-8
    checks['individual_lake_floor_and_saral_descent']=bool(lake_ok) and abs(min(v['surface_m'] for v in r['scenarios'][0]['lakes'].values())-500)<1e-8
    checks['plain_mean_requirements_and_unrepaired_shores']=bool(plain_ok)
    saral=load_json(ROOT/approvals[2]['control']['path']);main=next(f for f in saral['features'] if f['id']=='saral.main');key=next(k for k in main if k.startswith('course'))
    sl=float(lengths(main[key]).sum())
    checks['saral_approved_length_and_scenario_grade']=abs(sl-r['saral_course_km'])<1e-7 and all(abs(s['lakes']['saral']['surface_m']-s['lakes']['carrand']['surface_m']-s['connecting_reach_gradient_m_per_km']*sl)<1e-7 for s in r['scenarios'])
    bindings=read('receiving_bindings');source={k:v for k,v in bindings['primary_bindings'].items() if v['receiving_code']==5};receivers={m['id']:m for m in r['receiving_roots']}
    checks['six_local_mouths_depths_and_867_family_members']=set(receivers)==set(source) and len(receivers)==6 and all(m['mouth_native_yx']==source[k]['mouth_native_yx'] and m['support_cell_yx']==source[k]['native_support_cell_yx'] and m['depth_below_receiving_m']==source[k]['depth_below_receiving_m'] for k,m in receivers.items()) and sum(f['root'] in receivers for f in bindings['features'])==r['family_features_preserved']==867
    checks['no_distant_guide_datum_for_side_bays']=all(m['receiving_surface_m'] is None and m['resolved_mouth_abs_m'] is None for m in receivers.values())
    checks['design_only_no_terrain_or_level_adoption']=r['selected_scenario'] is None and all(not s['selected'] for s in r['scenarios']) and not r['physical_terrain_modified'] and not r['water_footprint_modified'] and not r['solve_ready'] and all(not c['physical_lake_proven'] for c in r['cores'])
    failed=[k for k,v in checks.items() if not v]
    write_new_json(report,{'passed':not failed,'checks':{k:bool(v) for k,v in checks.items()},'failed':failed,
        'scope':'Source preservation, native water geometry, accepted broad order and internal consistency of explicitly hypothetical profiles. Not hydraulic, bank-fitting, bed, climate, terrain or exact-course approval.'})

if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
