"""Independent saved-payload checks; imports no mask builder or channel designer."""
import math
from pathlib import Path
import numpy as np
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_system_contract_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    originals={k:load_json(PKG/'evidence'/f) for k,f in {
        'mask':'carrand_individual_masks_v1.json','replay':'carrand_individual_masks_replay_v1.json',
        'spatial':'carrand_spatial_v1.json','control':'carrand_control_v2.json','design':'saral_connection_design_v2.json'}.items()}
    checks={}
    checks['bounded_prerequisites']=all(r['passed'] and r['accounting']['active_processes']==0 and not r['changed'] for r in originals.values())
    result=originals['mask']['result']; replay=originals['replay']['result']
    masks_path=ROOT/cfg['mask_authority']['path']; plate_path=ROOT/cfg['mask_authority']['plate_path']
    checks['approval_binding']=file_identity(masks_path)['sha256']==cfg['mask_authority']['sha256'] and file_identity(plate_path)['sha256']==cfg['mask_authority']['plate_sha256']
    checks['replay_bytes']=result['artifacts']==replay['artifacts']
    with np.load(masks_path,allow_pickle=False) as a: mask=a['water_feature_id']
    with np.load(PKG/'evidence/carrand_detail_v1.work/native_crop.npz',allow_pickle=False) as a: old=a['lake_id']; cls=a['cls']
    checks['typed_distinct_masks']=mask.dtype==np.uint8 and list(mask.shape)==cfg['mask_authority']['shape'] and set(np.unique(mask))=={0,1,2,3,4,5,6}
    checks['exact_union']=np.array_equal(np.isin(mask,(1,2,3,4,5)),np.isin(old,(1,3)))
    checks['saral_unchanged']=np.array_equal(mask==4,old==3)
    checks['connector_locator']=bool(np.all(cls[mask==6]==3))
    counts=np.bincount(mask.ravel(),minlength=8)
    checks['all_counts']=all(int(counts[i])==result['area_by_code'][str(i)]['cells'] for i in range(1,8))
    checks['reference_spots']=all(r['passed'] for r in originals['spatial']['result']['result']['spatial']['reference_spots'])
    # Independent row counting and spherical strip formula; no production area function.
    t=result['geometry']['transform']; y0=cfg['mask_authority']['native_origin_yx'][0]
    if t[2]!=0 or t[4]!=0: raise ValueError('Independent oracle requires axis-aligned LP registration')
    radius=load_json(PKG/'profiles/cearoi_v1.json')['planet']['radius_m']
    unit=radius**2*abs(math.radians(t[1]))*2*math.sin(abs(math.radians(t[5]))/2)
    row_sums={i:[] for i in range(1,7)}
    for row in range(len(mask)):
        n=np.bincount(mask[row],minlength=8); cell=unit*math.cos(math.radians(t[3]+t[5]*(row+y0)))
        for i in row_sums: row_sums[i].append(int(n[i])*cell)
    areas={str(i):math.fsum(row_sums[i])/1e6 for i in row_sums}
    errors={k:abs(v-result['area_by_code'][k]['area_km2'])/v for k,v in areas.items()}
    checks['independent_areas']=max(errors.values())<=1e-12
    checks['distinct_surfaces']=cfg['lake_surface_rule']['shared_level_constraint'] is False and all(l['surface_m'] is None for l in cfg['lakes'])
    checks['failed_sensitivity_retained']=result['boundary_sensitivity']['-10']['7']['cells']==88
    c=originals['control']['result']['result']['control']; checks['unresolved_marker_carry']=c['marker_mismatch_count']==0 and c['lake_rooted_features']==3941
    design_path=ROOT/cfg['connectors'][1]['proposed_planform']; design=load_json(design_path)
    checks['design_identity']=file_identity(design_path)==originals['design']['result']['artifacts'][design_path.name]
    features=design['features']; by_id={f['id']:f for f in features}
    checks['unique_feature_ids']=len(by_id)==len(features)
    parents_ok=True
    for f in features:
        if f['parent'] is None: continue
        parent=by_id[f['parent']]; pos=parent['course_native_yx'][f['junction_parent_vertex']]
        parents_ok &= f['course_native_yx'][-1]==pos
        seen={f['id']}; cur=f
        while cur['parent'] is not None:
            if cur['parent'] in seen: parents_ok=False; break
            seen.add(cur['parent']); cur=by_id[cur['parent']]
    checks['exact_parent_attachments_and_tree']=parents_ok
    main=by_id['saral.main']['course_native_yx']; oy,ox=cfg['mask_authority']['native_origin_yx']
    checks['lake_endpoint_membership']=int(mask[round(main[0][0])-oy,round(main[0][1])-ox])==4 and int(mask[round(main[-1][0])-oy,round(main[-1][1])-ox])==1
    # Full exported segments, including self-crossings: a separate spatial-bin oracle.
    bins={}; segments=[]; proper_crossings=[]; checked=set()
    def orient(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    for f in features:
        line=f['course_native_yx']
        for idx,(a,b) in enumerate(zip(line,line[1:])):
            if a==b: continue
            sid=len(segments); segments.append((f['id'],idx,a,b))
            ylo,yhi=math.floor(min(a[0],b[0])/8),math.floor(max(a[0],b[0])/8)
            xlo,xhi=math.floor(min(a[1],b[1])/8),math.floor(max(a[1],b[1])/8)
            for y in range(ylo,yhi+1):
                for x in range(xlo,xhi+1):
                    bucket=bins.setdefault((y,x),[])
                    for other in bucket:
                        pair=(other,sid)
                        if pair in checked: continue
                        checked.add(pair); name,j,c,d=segments[other]
                        if name==f['id'] and abs(j-idx)<=1: continue
                        if orient(a,b,c)*orient(a,b,d)<-1e-10 and orient(c,d,a)*orient(c,d,b)<-1e-10:
                            proper_crossings.append([name,j,f['id'],idx])
                    bucket.append(sid)
    checks['full_export_proper_crossings']=not proper_crossings
    checks['no_invented_hydraulics']=all(design[k] is None for k in ('surface_elevations_m','bed_elevations_m','widths_m','discharges_m3s'))
    checks['physical_gates_remain_open']=cfg['solve_ready'] is False and bool(cfg['blockers']) and design['hydraulic_graph_validated'] is False
    write_new_json(report,dict(schema='carrand-independent-delivery-v1',passed=all(checks.values()),checks=checks,
        independent_area_km2=areas,area_relative_errors=errors,exported_segments=len(segments),tested_segment_pairs=len(checked),
        proper_crossings=proper_crossings[:30],reviewed_mask_identity=file_identity(masks_path),reviewed_plate_identity=file_identity(plate_path),
        design_identity=file_identity(design_path),physical_solve_verified=False,clean_checkout_reproduction_verified=False,
        scope='Saved central masks, fixed-environment replay, unresolved-state semantics, parent tree and full exported proper-crossing checks. Does not establish physical catchments, near-touch/collinear separation, grades or hydraulic closure.'))


if __name__=='__main__': raise SystemExit(bounded.run(__file__,PROFILE,worker))
