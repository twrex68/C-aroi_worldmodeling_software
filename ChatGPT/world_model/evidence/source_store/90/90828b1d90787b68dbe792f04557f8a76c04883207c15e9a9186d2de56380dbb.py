"""Independent saved-payload/source checks for the approved-layout continuation."""
from pathlib import Path
import math
import numpy as np
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_receiving_bindings_v1.json'


def worker(report):
    cfg=load_json(PROFILE); checks={}
    approval=load_json(PKG/'profiles/saral_connection_approval_v1.json')
    checks['approved_saral_exact_bytes']=approval['approved'] and all(file_identity(ROOT/approval[k]['path'])['sha256']==approval[k]['sha256'] for k in ('plate','control'))
    receipts={k:load_json(PKG/'evidence'/f) for k,f in [('survey','carrand_relief_survey_v1.json'),('outlet','carrand_outlet_design_v2.json'),('bindings','carrand_receiving_bindings_v1.json')]}
    checks['bounded_prerequisites']=all(r['passed'] and r['accounting']['active_processes']==0 and not r['changed'] for r in receipts.values())
    bindings_path=PKG/'evidence/carrand_receiving_bindings_v1.work/CARRAND_RECEIVING_BINDINGS_v1.json'
    outlet_path=PKG/'evidence/carrand_outlet_design_v2.work/CARRAND_OUTLET_PROPOSAL_v2.json'
    checks['saved_artifact_hashes']=file_identity(bindings_path)==receipts['bindings']['result']['artifacts'][bindings_path.name] and file_identity(outlet_path)==receipts['outlet']['result']['artifacts'][outlet_path.name]
    binding=load_json(bindings_path); outlet=load_json(outlet_path); by_id={r['id']:r for r in binding['features']}; roots=binding['primary_bindings']
    checks['unique_bindings']=len(by_id)==len(binding['features'])==3941 and len(roots)==34
    with np.load(ROOT/cfg['mask'],allow_pickle=False) as a: mask=a['water_feature_id']
    checks['source_mask_hash']=file_identity(ROOT/cfg['mask'])['sha256']==cfg['mask_sha256']
    checked=set(); source_ok=True; parents_ok=True
    with (ROOT/cfg['control']).open(encoding='utf-8') as stream:
        for key,row in inv.JsonStream(stream).events():
            if key!='features': continue
            rc=row.get('r136_2c',{}); fid=row['id']
            marked=rc.get('receiving_level_m')=='design >=500m, resolve actual at chain time (R138)'
            if marked!=(fid in by_id): source_ok=False
            if not marked: continue
            checked.add(fid); r=by_id[fid]; parent=row.get('joins')
            source_ok &= r['parent']==parent and r['junction_arc_km']==rc.get('junction_arc_km') and r['preserved_depth_below_receiving_m']==rc.get('mouth_depth_below_receiving_m')
            if parent is None:
                p=row['centreline_native'][0]; yy=int(math.floor(p['y']+.5))-1120; xx=int(math.floor(p['x']+.5))-2100
                owner=int(mask[yy,xx]); source_ok &= owner==roots[fid]['receiving_code']==r['root_receiving_code'] and roots[fid]['mouth_native_yx']==[p['y'],p['x']]
            else:
                parents_ok &= parent in by_id and r['root']==by_id[parent]['root'] and r['root_receiving_feature']==by_id[parent]['root_receiving_feature']
    checks['exact_source_membership_and_stations']=source_ok and checked==set(by_id)
    checks['source_control_unchanged']=file_identity(ROOT/cfg['control'])['sha256']==cfg['control_sha256']
    checks['parent_receiving_identity_continuity']=parents_ok
    acyclic=True
    for fid in by_id:
        seen=set(); cur=fid
        while cur is not None:
            if cur in seen or cur not in by_id: acyclic=False; break
            seen.add(cur); cur=by_id[cur]['parent']
        if not acyclic: break
    checks['exported_parent_acyclic']=acyclic
    checks['no_common_surface_or_stale_absolute']=all(r['receiving_surface_m'] is None and r['resolved_mouth_abs_m'] is None for r in by_id.values())
    checks['corridor_floor_not_inherited']=all(r['minimum_500m_applies_to_this_receiver']==(r['receiving_code']<=4) for r in roots.values())
    line=np.array(outlet['falls_course_native_yx']); box=outlet['registered_bbox']
    checks['falls_inside_accepted_site']=bool(np.all((line[:,0]>=box['y0'])&(line[:,0]<=box['y1'])&(line[:,1]>=box['x0'])&(line[:,1]<=box['x1'])))
    checks['falls_course_non_crossing']=bool(np.isfinite(line).all() and np.all(np.diff(line[:,1])>0))
    # Independent spherical distance uses vector cross/dot and atan2, not the producer's haversine helper.
    geometry=load_json(PKG/'evidence/carrand_individual_masks_v1.work/worker.json')['geometry']['transform']; radius=load_json(PKG/'profiles/cearoi_v1.json')['planet']['radius_m']
    lon=np.deg2rad(geometry[0]+geometry[1]*line[:,1]+geometry[2]*line[:,0]); lat=np.deg2rad(geometry[3]+geometry[4]*line[:,1]+geometry[5]*line[:,0])
    p=np.c_[np.cos(lat)*np.cos(lon),np.cos(lat)*np.sin(lon),np.sin(lat)]
    ds=np.arctan2(np.linalg.norm(np.cross(p[:-1],p[1:]),axis=1),np.einsum('ij,ij->i',p[:-1],p[1:]))*radius/1000
    length=math.fsum(ds); checks['independent_falls_length']=abs(length-outlet['falls_length_km'])<1e-7
    steps=outlet['steps']; stations=np.array([a['chainage_km'] for a in steps]); intervals=np.diff(np.r_[0,stations])
    checks['isolated_then_clustered_stations']=len(steps)==5 and np.all((intervals[:3]>=8)&(intervals[:3]<=15)) and np.all((intervals[3:]>=.5)&(intervals[3:]<=2)) and abs(stations[-1]-length)<1e-7
    checks['nominal_vertical_closure']=steps[0]['nominal_top_m']==400 and steps[-1]['nominal_tail_m']==0 and all(a['nominal_tail_m']==b['nominal_top_m'] for a,b in zip(steps,steps[1:])) and sum(a['nominal_drop_m'] for a in steps)==400
    with np.load(PKG/'evidence/carrand_relief_survey_v1.work/northern_source_view.npz',allow_pickle=False) as a:
        first=np.floor(np.array(outlet['approach_native_yx'][0])+.5).astype(int)-[1180,3400]
        last=np.floor(line[-1]+.5).astype(int)-[1180,3400]
        checks['actual_terminal_membership']=int(a['water_feature_id'][tuple(first)])==5 and not bool(a['land_final'][tuple(last)])
    checks['new_geography_not_silently_adopted']=not outlet['author_visual_approval'] and not outlet['terrain_modified'] and not outlet['mask_modified'] and not outlet['hydraulic_validated'] and outlet['physical_width_m'] is None
    checks={k:bool(v) for k,v in checks.items()}
    failed=[k for k,v in checks.items() if not v]
    write_new_json(report,dict(passed=not failed,checks=checks,failed=failed,independent_falls_length_km=length,
        inputs={'bindings':file_identity(bindings_path),'outlet':file_identity(outlet_path)},
        scope='Source-checked feature identity/parent station carry, geometric site and station checks. No reconstructed banks, hydraulic closure, physical grades or terrain acceptance certified.'))
    if failed: raise ValueError('Failed independent checks '+str(failed))


if __name__=='__main__': raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
