"""Independent saved-payload checks for the Carrand reach inventory."""
from collections import Counter,deque
from pathlib import Path
import math
import numpy as np
from scipy import ndimage as ndi
import inventory_carrand_v4 as registration
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_reaches_v1.json'
RESULT=PKG/'evidence/carrand_reaches_v3.json'

def worker(report):
    cfg=load_json(PROFILE); prior=load_json(RESULT); directory=RESULT.with_suffix('.work')
    data=load_json(directory/'CARRAND_NORTHERN_REACHES_v1.json')
    checks={'bounded_builder_passed':prior['passed'] and prior['accounting']['active_processes']==0}
    checks['artifact_identities']=all(file_identity(directory/name)==identity for name,identity in prior['result']['artifacts'].items())
    checks['input_identities']=all(file_identity(ROOT/v['path'])['sha256']==v['sha256'] for v in cfg['inputs'].values())
    approval=load_json(ROOT/cfg['inputs']['approval']['path'])
    checks['author_geography_bound']=approval['approved'] and all(file_identity(ROOT/approval[k]['path'])['sha256']==approval[k]['sha256'] for k in ('plate','control','topology_patch'))
    with np.load(directory/'CARRAND_NORTHERN_REACHES_v1.npz',allow_pickle=False) as a: owner=a['reach_id']; domain=a['domain']; origin=a['native_origin_yx']
    with np.load(ROOT/cfg['inputs']['source_view']['path'],allow_pickle=False) as a: source=a['water_feature_id']
    with np.load(ROOT/cfg['inputs']['patch']['path'],allow_pickle=False) as a: wet=a['wet_after']; removed=a['remove_artificial_barrier']
    oy,ox=[int(v) for v in origin]; h,w=source.shape
    ya,yb,xa,xb=cfg['approach_analysis_bbox_y0_y1_x0_x1']
    expected=(source==5)|removed
    expected[ya-oy:yb-oy,xa-ox:xb-ox] |= wet[ya-oy:yb-oy,xa-ox:xb-ox]
    checks['exact_water_domain']=np.array_equal(expected,domain) and int(domain.sum())==data['domain_cells']
    allowed={0,*[e['code'] for e in data['reaches']],*[p['ownership_code'] for p in data['lake_side_pockets']]}
    checks['complete_exclusive_ownership']=set(np.unique(owner))==allowed and np.array_equal(owner>0,domain)
    checks['named_lakes_untouched']=not np.any(domain&np.isin(source,(1,2,3,4)))
    checks['all_removed_barrier_cells_wet']=bool(np.all(domain[removed]))
    world,frame=registration.geometry(load_json(ROOT/cfg['inputs']['geometry_profile']['path'])); t=frame.transform; radius=world.planet.radius_m
    def distance(a,b):
        ay,ax=a; by,bx=b
        p=math.radians(t[3]+t[4]*ax+t[5]*ay); q=math.radians(t[3]+t[4]*bx+t[5]*by)
        dl=math.radians(t[1]*(bx-ax)+t[2]*(by-ay))
        z=math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin(dl/2)**2
        return 2*radius*math.atan2(math.sqrt(max(0,z)),math.sqrt(max(0,1-z)))/1000
    edges=data['reaches']; by_source={e['source']:e for e in edges}
    topology=len(by_source)==len(edges) and len(edges)==len(data['nodes'])-1
    routes_good=True; corners_good=True; lengths_good=True; nulls=True
    seen_edges=set(); recomputed={}
    for e in edges:
        start=e['source']; end=e['destination']; course=e['course_native_yx']; chainage=[0.]
        routes_good &= course[0]==data['nodes'][start]['native_yx'] and course[-1]==data['nodes'][end]['native_yx']
        for y,x in course: routes_good &= bool(domain[y-oy,x-ox])
        for a,b in zip(course,course[1:]):
            dy,dx=b[0]-a[0],b[1]-a[1]
            routes_good &= max(abs(dy),abs(dx))==1
            if dy and dx: corners_good &= bool(domain[a[0]-oy,b[1]-ox] and domain[b[0]-oy,a[1]-ox])
            chainage.append(chainage[-1]+distance(a,b))
        recomputed[e['id']]=chainage[-1]
        lengths_good &= math.isclose(chainage[-1],e['length_km'],rel_tol=1e-10) and np.allclose(chainage,e['chainage_km'],rtol=1e-10,atol=1e-9)
        seen=set(); current=start
        while current!='falls_head':
            if current in seen or current not in by_source: topology=False; break
            seen.add(current); seen_edges.add(by_source[current]['id']); current=by_source[current]['destination']
        nulls &= e['surface_profile_m'] is None and e['bed_profile_m'] is None
    checks['acyclic_all_reaches_to_falls']=topology and len(seen_edges)==len(edges)
    checks['paths_in_existing_water']=bool(routes_good); checks['no_dry_corner_crossings']=bool(corners_good)
    checks['independent_spherical_lengths']=bool(lengths_good)
    # Independently flood from the approved falls head with cardinal adjacency.
    y,x=data['nodes']['falls_head']['native_yx']; reached=np.zeros(domain.shape,bool); reached[y-oy,x-ox]=True; queue=deque([(y-oy,x-ox)])
    while queue:
        y,x=queue.popleft()
        for a,b in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
            if 0<=a<h and 0<=b<w and domain[a,b] and not reached[a,b]: reached[a,b]=True; queue.append((a,b))
    ports_good=True; profile=load_json(ROOT/cfg['inputs']['mask_profile']['path'])
    for p in profile['proposed_mouth_cuts']:
        port=data['ports'][p['lake']]; y,x=port['native_yx']; a,b=p['span']; code=port['code']
        ports_good &= bool(reached[y-oy,x-ox]) and int(source[y-oy,x-ox])==5
        ports_good &= (y==p['at'] and a<=x<=b) if p['axis']=='row' else (x==p['at'] and a<=y<=b)
        ports_good &= any(0<=r<h and 0<=c<w and source[r,c]==code for r,c in ((y-oy-1,x-ox),(y-oy+1,x-ox),(y-oy,x-ox-1),(y-oy,x-ox+1)))
    checks['approved_ports_reach_falls']=bool(ports_good)
    pockets=np.zeros(domain.shape,bool); pockets_good=True
    for p in data['lake_side_pockets']:
        for y,x in p['native_cells_yx']: pockets[y-oy,x-ox]=True; pockets_good &= owner[y-oy,x-ox]==p['ownership_code']
        touch=ndi.binary_dilation(owner==p['ownership_code'],structure=ndi.generate_binary_structure(2,1))
        pockets_good &= set(int(c) for c in np.unique(source[touch]) if 1<=c<=4)=={p['lake_code']}
    checks['lake_side_pockets_only']=bool(pockets_good) and np.array_equal(pockets,domain&~reached)
    # Integrate each coordinate-linear footprint with independent scalar sine factors.
    fy=math.radians(t[5]); fx=math.radians(t[4]); det=abs(t[1]*t[5]-t[2]*t[4])
    constant=radius**2*(math.pi/180)**2*det*(math.sin(fy/2)/(fy/2) if fy else 1)*(math.sin(fx/2)/(fx/2) if fx else 1)/1e6
    sums={int(c):[] for c in allowed if c}
    for y in range(h):
        for code in sums:
            xs=np.flatnonzero(owner[y]==code)
            if len(xs): sums[code].append(math.fsum(constant*math.cos(math.radians(t[3]+t[4]*(int(x)+ox)+t[5]*(y+oy))) for x in xs))
    totals={code:math.fsum(v) for code,v in sums.items()}
    checks['independent_area_and_counts']=all(math.isclose(totals[e['code']],e['area_km2'],rel_tol=1e-12) and int((owner==e['code']).sum())==e['owned_cells'] for e in edges)
    checks['pocket_area']=math.isclose(sum(totals[p['ownership_code']] for p in data['lake_side_pockets']),data['lake_side_pocket_area_km2'],rel_tol=1e-12)
    bindings=load_json(ROOT/cfg['inputs']['receiving_bindings']['path']); rows=data['receiving_roots']; roots={r['id']:r for r in rows}
    checks['six_receiving_roots_unchanged']=set(roots)=={k for k,v in bindings['primary_bindings'].items() if v['receiving_code']==5} and all(r['mouth_native_yx']==bindings['primary_bindings'][r['id']]['mouth_native_yx'] and r['support_cell_yx']==bindings['primary_bindings'][r['id']]['native_support_cell_yx'] and r['receiving_surface_m'] is None for r in rows)
    checks['receiving_reach_ownership']=all(int(owner[r['support_cell_yx'][0]-oy,r['support_cell_yx'][1]-ox])==r['reach_code'] and edges[r['reach_code']-1]['id']==r['reach_id'] and 0<=r['reference_station_km']<=edges[r['reach_code']-1]['length_km'] for r in rows)
    counts=Counter(roots[f['root']]['reach_id'] for f in bindings['features'] if f['root'] in roots)
    checks['all_867_descendants_accounted']=dict(counts)==data['receiving_family_counts'] and sum(counts.values())==867
    checks['physical_unknowns_retained']=nulls and all(v is None for v in data['vertical_constraints']['named_lake_levels_m'].values()) and not data['vertical_constraints']['ready_for_hydraulic_solve'] and not data['physical_terrain_modified'] and not data['water_footprint_modified']
    failures=[k for k,v in checks.items() if not v]
    write_new_json(report,{'passed':not failures,'checks':{k:bool(v) for k,v in checks.items()},'failed':failures,'independent_lengths_km':recomputed,'independent_area_km2':totals,
        'scope':'Saved bookkeeping network and source preservation only. Does not certify internal pool geometry, physical channel grades, lake levels, catchments or hydraulic flow.'})

if __name__=='__main__': raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(registration.__file__),)))
