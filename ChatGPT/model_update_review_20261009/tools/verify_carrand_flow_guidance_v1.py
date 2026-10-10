"""Independent checks of saved broad-flow authority, graph and precision limits."""
import numpy as np
from PIL import Image
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_flow_guidance_v3.json'

def worker(report):
    cfg=load_json(PROFILE); directory=PKG/'evidence/carrand_flow_guidance_v3.work'
    receipt=load_json(PKG/'evidence/carrand_flow_guidance_v3.json')
    flow=load_json(directory/'CARRAND_BROAD_FLOW_v1.json'); checks={}
    checks['bounded_result']=receipt['passed'] and receipt['accounting']['active_processes']==0
    checks['output_identities']=all(file_identity(directory/n)==v for n,v in receipt['result']['artifacts'].items())
    checks['source_identities']=all(file_identity(ROOT/cfg[k]['path'])['sha256']==cfg[k]['sha256'] for k in ('author_image','base_plate','source_view','outlet_patch','falls_approval','previous_inventory','receiving_bindings'))
    expected={('wuran','wuran_osul_confluence'),('osul','wuran_osul_confluence'),('wuran_osul_confluence','carrand_main_confluence'),('carrand','carrand_main_confluence'),('carrand_main_confluence','falls_head')}
    actual={(e['source'],e['destination']) for e in flow['flow_edges']}
    checks['author_flow_order']=actual==expected and len(flow['flow_edges'])==5
    next_node={a:b for a,b in actual}; terminal=True
    for start in ('wuran','osul','carrand'):
        seen=set(); cur=start
        while cur!='falls_head':
            if cur in seen or cur not in next_node: terminal=False; break
            seen.add(cur); cur=next_node[cur]
    checks['acyclic_to_falls']=terminal
    checks['broad_not_precise']=not flow['exact_current_geometry_approved'] and not flow['exact_junction_coordinates_approved'] and all(a['exact_physical_point'] is None and a['physical_boundary'] is None and a['uncertainty_extent'] is None for a in flow['confluence_areas'].values())
    checks['old_precision_retired']=flow['current_physical_reach_partition'] is None and flow['current_guide_lengths_km'] is None and flow['superseded']['inventory']==cfg['previous_inventory']
    checks['clarification_exact']=flow['author_precision_clarification']==cfg['author_precision_clarification']
    with Image.open(ROOT/cfg['author_image']['path']) as im: a=np.array(im.convert('RGB'))
    with Image.open(ROOT/cfg['base_plate']['path']) as im: b=np.array(im.convert('RGB'))
    diff=np.any(a!=b,axis=2); panel=cfg['panel']; x,y=panel['pixel_origin_xy']; w,h=panel['size_xy']
    outside=diff.copy(); outside[y:y+h,x:x+w]=False
    checks['source_plate_registration']=a.shape==b.shape and not outside.any() and int(diff.sum())==flow['image_registration']['changed_map_pixels']
    locators=True
    for name,colour in (('wuran_osul_confluence',(181,0,9)),('carrand_main_confluence',(255,4,0))):
        x0,y0,x1,y1=cfg['symbol_search_regions_px'][name]; roi=a[y0:y1,x0:x1]
        iy,ix=np.nonzero(np.all(roi==colour,axis=2))
        recorded=flow['confluence_areas'][name]['symbol_centroid_pixel_xy']
        locators &= len(iy)>100 and abs(float(ix.mean()+x0)-recorded[0])<=1 and abs(float(iy.mean()+y0)-recorded[1])<=1
    checks['independent_symbol_registration']=bool(locators)
    checks['confluence_spatial_order']=flow['confluence_areas']['wuran_osul_confluence']['approximate_native_locator_yx'][1]<flow['confluence_areas']['carrand_main_confluence']['approximate_native_locator_yx'][1]
    bindings=load_json(ROOT/cfg['receiving_bindings']['path']); roots={r['id']:r for r in flow['receiving_roots']}
    source={k:v for k,v in bindings['primary_bindings'].items() if v['receiving_code']==5}
    checks['exact_mouths_retained']=set(roots)==set(source) and all(r['mouth_native_yx']==source[k]['mouth_native_yx'] and r['support_cell_yx']==source[k]['native_support_cell_yx'] for k,r in roots.items())
    checks['stale_stations_not_reused']=all(r['station_km'] is None and r['local_reach_id'] is None and r['receiving_surface_m'] is None for r in roots.values())
    checks['families_retained']=sum(f['root'] in roots for f in bindings['features'])==flow['family_features_preserved']==867
    approval=load_json(ROOT/cfg['falls_approval']['path'])
    checks['falls_approval_unchanged']=approval['approved'] and flow['retained']['falls_geography_approval']==cfg['falls_approval'] and all(file_identity(ROOT/approval[k]['path'])['sha256']==approval[k]['sha256'] for k in ('plate','control','topology_patch'))
    checks['no_physical_adoption']=not flow['physical_terrain_modified'] and not flow['water_masks_modified'] and not flow['solve_ready']
    failed=[k for k,v in checks.items() if not v]
    write_new_json(report,{'passed':not failed,'checks':{k:bool(v) for k,v in checks.items()},'failed':failed,
        'scope':'Author direction, approximate map registration, graph order and source preservation; no precise-current, physical-grade or hydraulic claim.'})

if __name__=='__main__': raise SystemExit(bounded.run(__file__,PROFILE,worker))
