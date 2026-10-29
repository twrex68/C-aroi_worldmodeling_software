"""Bounded saved-native audit of the inherited 10 km stamp-rise cutoff.
REUSE CHECK: VerifiedNativeSource supplies hash-checked saved tiles; the final
source reader already owns nearest-upland rise and Gaussian smoothing. Replay
its arithmetic from retained rise/carry fields, then screen complete interiors.
No source regeneration, erosion, terrain writes, or adopted repair formula.
"""
import hashlib, json, time, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from l3_source_support_v9 import VerifiedNativeSource
root=Path(__file__).resolve().parents[4]; ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
selected=next((int(v.split('=')[1]) for v in sys.argv if v.startswith('--component=')),None)
ranges='--ranges' in sys.argv; all_components='--all-components' in sys.argv or selected is not None or ranges; all_findings='--all-findings' in sys.argv
dest=ev/('source_bed_audit_20261029_r5.json' if ranges else 'source_bed_audit_20261029_r4.json' if selected is not None else 'source_bed_audit_20261029_r3.json' if all_components else 'source_bed_audit_20261029_r2.json' if all_findings else 'source_bed_audit_20261029_r1.json'); assert not dest.exists(); started=time.perf_counter()
cfg=json.loads((root/'ChatGPT/world_model/profiles/lp_verified_native_source_contract_v1.json').read_text())
reader=VerifiedNativeSource(root,root/cfg['rollout']['path'],cfg['rollout']['sha256'])
plan=json.loads((root/'ChatGPT/world_model/profiles/carrand_full_native_tile_plan_v1.json').read_text())
groups={t:g['group_number'] for g in plan['groups'] for t in g['tile_ids']}
geo=json.loads((root/'ChatGPT/world_model/profiles/carrand_northern_background_part_1_v1.json').read_text())
dy,dx=geo['dy_km'],geo['dx_km']; sigma=5./((dy+dx)/2.); support=int(4*sigma+.5)
keys=('legacy_cls','legacy_reference_m','legacy_lake_id','z_start','ceiling','lone_target','upl_type',
      'carrand_feature_shift_m','saral_native_land_shift_m','stamp_base_applied_rise_m',
      'stamp_base_nominal_rise_m','lone_stamp_label','driver_protect','saral_design_fixed','carrand_reference_m')
rows=[]; sources={}; untouched=[]; held=[]
cases=[(18,527,4539,1792),(34,727,4265,1210),(70,1127,4027,2353)]
if all_findings:
    audit=json.loads((ev/'lone_fit_saved_audit_20261028_v8.json').read_text())
    cases=[(r['lone'],*r['source_crest_yx'],r['px']) for r in audit['failing_rows']]
if all_components:
    part=root/cfg['legacy_inputs']['partition']['path']; ref=root/cfg['legacy_inputs']['reference']['path']
    with np.load(part) as p: labels,n=nd.label(p['cls']==(4 if ranges else 5),np.ones((3,3),bool))
    reference=np.load(ref,mmap_mode='r'); cases=[]
    for i,sl in enumerate(nd.find_objects(labels),1):
        m=labels[sl]==i; y,x=np.unravel_index(np.argmax(np.where(m,reference[sl],-np.inf)),m.shape)
        cases.append((i,sl[0].start+y,sl[1].start+x,int(m.sum()),[sl[0].start,sl[0].stop,sl[1].start,sl[1].stop]))
    del labels,reference
for case in cases:
    lone,cy,cx,expected=map(int,case[:4]); H,W=cfg['native_shape_yx']
    if selected is not None and lone!=selected: continue
    b=case[4] if len(case)>4 else [cy-50,cy+51,cx-50,cx+51]
    pad=200 if selected is not None else 100
    box=(max(0,b[0]-pad),min(H,b[1]+pad),max(0,b[2]-pad),min(W,b[3]+pad)); h,w=box[1]-box[0],box[3]-box[2]; iy,ix=cy-box[0],cx-box[2]; arrays={}; covered=np.zeros((h,w),bool)
    if h*w>(3000000 if ranges else 1000000): held.append(dict(lone=lone,reason='diagnostic cell budget',cells=h*w)); continue
    for tile in plan['tiles']:
        a,b,c,d=tile['bbox']; y0,y1=max(a,box[0]),min(b,box[1]); x0,x1=max(c,box[2]),min(d,box[3])
        if y0>=y1 or x0>=x1: continue
        values,bounds=reader.read(groups[tile['id']],tile['id'],list(keys)); assert list(bounds)==tile['bbox']
        source=(slice(y0-a,y1-a),slice(x0-c,x1-c)); target=(slice(y0-box[0],y1-box[0]),slice(x0-box[2],x1-box[2]))
        assert not covered[target].any(); covered[target]=True
        for key,value in values.items():
            if key not in arrays: arrays[key]=np.empty((h,w),value.dtype)
            arrays[key][target]=value[source]
        ref=reader._group_cache[groups[tile['id']]][tile['id']]['payload']; sources[ref['path']]=ref
    assert covered.all(); q=arrays; cls=q['legacy_cls']; stamp=np.isin(cls,(4,5))
    lab=nd.label(cls==4,np.ones((3,3),bool))[0] if ranges else q['lone_stamp_label']; mask=lab==lab[iy,ix]
    assert mask.sum()==expected and not (mask[[0,-1],:].any() or mask[:,[0,-1]].any())
    if not (mask&(q['stamp_base_applied_rise_m']>0)).any():
        untouched.append(lone); continue
    donors=(q['upl_type']!=0)&~stamp&~np.isin(cls,(0,1,2))&(q['legacy_lake_id']==0)
    dist,(ny,nx)=nd.distance_transform_edt(~donors,sampling=(dy,dx),return_indices=True)
    yy,xx=np.indices((h,w)); omitted=np.minimum.reduce(((yy+1)*dy,(h-yy)*dy,(xx+1)*dx,(w-xx)*dx))
    needed=nd.maximum_filter(mask,size=2*support+1,mode='constant'); clearance=float((omitted-dist)[needed].min())
    if clearance<=0: held.append(dict(lone=lone,reason='incomplete donor support',clearance_km=clearance)); continue
    original_ceiling=q['ceiling']-q['carrand_feature_shift_m']-q['saral_native_land_shift_m']
    rise=np.where(donors,np.maximum(original_ceiling-q['legacy_reference_m'],0),0)
    smooth=nd.gaussian_filter(rise[ny,nx],sigma); old_nominal=np.where(stamp&(dist<=10),smooth,0)
    replay_error=float(np.abs(old_nominal-q['stamp_base_nominal_rise_m'])[mask].max())
    assert replay_error<.001, ('Source replay mismatch',lone,replay_error)
    writable=mask&~q['driver_protect']&~q['saral_design_fixed']; far=writable&(dist>10)
    touched=bool((mask&(q['stamp_base_applied_rise_m']>0)).any())
    nominal=np.where(far& touched,smooth,0); delta=np.minimum(nominal,np.maximum(8424.-q['ceiling'],0))
    start=q['z_start']+delta; ceiling=q['ceiling']+delta; original_target=q['ceiling'] if ranges else q['lone_target']; target=original_target+delta
    assert np.allclose(ceiling-start,q['ceiling']-q['z_start'],rtol=0,atol=1e-9)
    assert np.array_equal(start[~writable],q['z_start'][~writable]) and np.array_equal(ceiling[mask],target[mask])
    source_peak=np.unravel_index(np.argmax(np.where(mask,q['carrand_reference_m'],-np.inf)),mask.shape)
    assert all_components or source_peak==(iy,ix)
    rows.append(dict(lone=lone,source_yx=[cy,cx],complete_footprint_cells=int(mask.sum()),
        box_y0_y1_x0_x1=list(box),donor_clearance_km=clearance,old_nominal_replay_error_m=replay_error,
        core_distance_to_upland_km=float(dist[iy,ix]),core_old_rise=float(q['stamp_base_applied_rise_m'][iy,ix]),
        core_added_rise=float(delta[iy,ix]),core_old_start=float(q['z_start'][iy,ix]),core_new_start=float(start[iy,ix]),
        core_old_target=float(original_target[iy,ix]),core_new_target=float(target[iy,ix]),
        changed_cells=int((delta>0).sum()),cap_binding_cells=int((nominal>delta+1e-6).sum()),
        current_target_newly_above_3000_cells=int(((ceiling>3000)&(q['ceiling']<=3000)).sum()),
        same_start_target_rise=True,held_changed_cells=0,
        scope='Counterfactual source-preparation arithmetic only; no erosion or final morphology'))
record=dict(status='BOUNDED_SOURCE_RISE_REPLAY_AND_INTERIOR_EXTENSION_SCREEN_NOT_ADOPTED',seconds=time.perf_counter()-started,
    rule='Extend the inherited local smoothed rise into the rest of each affected complete stamp; add only missing rise',
    source_reader_sha256=hashlib.sha256(Path(__import__('l3_source_support_v9').__file__).read_bytes()).hexdigest(),
    rollout=cfg['rollout'],source_tiles=list(sources.values()),inherited_source_metric_km=[dy,dx],feature_class=4 if ranges else 5,rows=rows,untouched_components=untouched,held_components=held)
dest.write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(dict(seconds=record['seconds'],cases=len(rows),changed_cells=sum(r['changed_cells'] for r in rows),
    cap_binding_cells=sum(r['cap_binding_cells'] for r in rows),held_changed_cells=sum(r['held_changed_cells'] for r in rows),
    source_replay_max_error_m=max(r['old_nominal_replay_error_m'] for r in rows),
    core_target_minmax=[min(r['core_new_target'] for r in rows),max(r['core_new_target'] for r in rows)],
    core_zero_old_rise=sum(r['core_old_rise']==0 for r in rows),untouched_components=len(untouched)),indent=2))
