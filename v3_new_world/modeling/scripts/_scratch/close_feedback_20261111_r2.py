"""Close this bounded round with the established snapshot/owner/inventory recipe."""
from pathlib import Path
import datetime
import hashlib
import json
import os
import shutil
import time
import uuid

R=Path(__file__).resolve().parents[4];E=R/'ChatGPT/world_model/evidence';B=E/'LP_R04_20261025';S=R/'v3_new_world/modeling/scripts/_scratch'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,raw):
    tmp=p.with_name(p.name+'.feedback-close-'+uuid.uuid4().hex+'.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    for attempt in range(8):
        try:
            os.replace(tmp,p)
            break
        except PermissionError:
            if attempt==7:raise
            time.sleep(.15)
def save(p,doc):
    old=p.read_bytes() if p.exists() else b'';nl='\r\n' if b'\r\n' in old else '\n'
    publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+(json.dumps(doc,indent=2,ensure_ascii=False)+'\n').replace('\n',nl).encode())

lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==624 and cl['owned_seconds_remaining']==420.41 and cl['new_output_bytes_remaining']==111244841
proof=read(B/'feedback_calibration_verify_r2_20261111/out/REPORT.json');tests=read(B/'feedback_full_tests_r2_20261111/out/TESTS.json');slice_proof=read(B/'feedback_slice_r3_20261111/out/READBACK.json')
assert proof['passed'] and proof['kept_shots']==1295 and proof['holdout_shots']==446
assert tests['passed'] and tests['tests_run']==305 and not tests['skipped'] and slice_proof['passed']
stems=['feedback_calibration_plan_20261111','feedback_calibration_plan_r2_20261111','feedback_holdout_audit_20261111','feedback_selection_check_20261111','feedback_calibration_plan_r3_20261111','feedback_calibration_crops_20261111','feedback_focused_20261111','feedback_calibration_verify_20261111','feedback_landcover_index_audit_20261111','feedback_calibration_crops_r2_20261111','feedback_calibration_verify_r2_20261111','feedback_slice_20261111','feedback_full_tests_20261111','feedback_slice_r2_20261111','feedback_full_tests_r2_20261111','feedback_slice_r3_20261111']
owners=[]
for stem in stems:
    p=E/(stem+'_owner.result.json');r=read(p)
    assert r['accounting']['active_processes']==0 and r['state'] in ('WORKER_EXITED','WORKER_FAILURE')
    assert not any(o['result']==str(p) for o in j['owners'])
    owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
used=sum(o['seconds'] for o in owners);remaining=round(420.41-used,2);assert used<380
O=B/'feedback_checkpoint_20261111';assert O.is_dir();stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
first=min(datetime.datetime.fromisoformat(read(E/(stem+'_owner.start.json'))['written_utc']) for stem in stems)
wall=(datetime.datetime.fromisoformat(stamp)-first).total_seconds()
docs=['AGENTS.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
handoff=R/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';plan=R/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md'
assert all((O/f'before_{i}_{p.name}').exists() for i,p in enumerate([lp,rp,handoff,plan]+[R/d for d in docs]))
shutil.copy2(O/'RETENTION.json',O/'incomplete_first_close_RETENTION.json')
old_pointer=(R/'AGENTS.md').read_bytes().split(b'\n',1)[0]
approval=dict(author_verbatim='proceed with the calibration checks and integrating the refinement feedback loop, keeping us on the shortest path to the 50m Lishan and Palantine test plate',policy_path='ChatGPT/world_model/profiles/worlds/cearoi/policy_v1.json',policy_sha256=sha(R/'ChatGPT/world_model/profiles/worlds/cearoi/policy_v1.json'),owned_seconds_added=0,output_bytes_added=0,layouts_added=0,production_authorized=False,recorded_utc=stamp)
assert read(O/'APPROVAL.json')['author_verbatim']==approval['author_verbatim']
pointer=f'**11 November - calibration checked and diagnostic refinement step integrated.** The author released calibration checks and feedback integration toward the 50 m Lishan/Palantine test plate. Five corrected New Guinea windows independently verify 1,295 paired observations, 446 reserved; each window has only one reserved orbit, so no weights are qualified. The highland development-derived 95 percent interval covers only 41.54 percent of reserved observations. Signed/unsigned ID exclusion and a cross-tile WorldCover indexing error were diagnosed and corrected; failed evidence is retained. Runner v63 adds an opt-in, identity-bound step using hydrology v3 and runoff-aware erosion v8; it retains parent terrain, preserves protected features and invalidates affected downstream products. The 50 m manufactured proof passes, but physical calibration and a full real-unit climate/refinement cycle remain unverified. Local suite: 305 tests, zero skips. All {len(owners)} new owners are closed, failures charged; {remaining:.2f} execution seconds remain, one layout (106/107), attempts 7/14. A1 stays 6,920.196875 km2, short by 853.803125 km2; USGS 92.72 percent. Record and shortest remaining path: ChatGPT/world_model/CALIBRATION_REFINEMENT_INTEGRATION_2026-11-11.md. No source admission, real-unit composition/fitting, applied confidence weights or stereo production.'
for p in [R/d for d in docs]+[handoff,plan]:
    data=p.read_bytes();assert data.count(old_pointer)==1
    publish(p,data.replace(old_pointer,pointer.encode()))
record=R/'ChatGPT/world_model/CALIBRATION_REFINEMENT_INTEGRATION_2026-11-11.md'
base=record.read_bytes().split(b'\nWall-clock spent:',1)[0].replace(old_pointer,pointer.encode())
base=base.replace(b'feedback_slice_r2_20261111/out/READBACK.json',b'feedback_slice_r3_20261111/out/READBACK.json')
base+=b'\nBookkeeping recovery: the first close hit a Windows file-replacement access error while updating the summary. No ledger or retention-state mutation had occurred. Its intermediate inventory and temporary output remain retained. This close reuses the original snapshots, charges all 16 closed owners once, and uses bounded replacement retries. The final runner receipt refreshes its pin after an inherited trailing space was removed; functions and arrays are unchanged.\n'
publish(record,base)
j['owners'].extend(owners);j['new_owned_seconds']+=used;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining'];cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
files=set(O.rglob('*'));files.update(record.parent.glob(record.name+'.feedback-close*'))
for stem in stems:files.update((B/stem).rglob('*'));files.update(E.glob(stem+'_owner.*'))
files.update(S.glob('*feedback*20261111*.py'))
source=['ChatGPT/world_model/refinement_feedback.py','ChatGPT/world_model/gedi_calibration.py','ChatGPT/world_model/tests/test_refinement_feedback.py','ChatGPT/world_model/tests/test_production_readiness.py','ChatGPT/world_model/TESTING.md','ChatGPT/world_model/LP_PRODUCTION_INTEGRATION_PLAN_2026-11-07.md','ChatGPT/world_model/profiles/worlds/cearoi/policy_v1.json','v3_new_world/modeling/scripts/cearoi_erosion_v8.py','v3_new_world/modeling/scripts/c1_s12_medium_chain_v63.py','v3_new_world/modeling/scripts/_s12_patchers/make_erosion_v8.py','v3_new_world/modeling/scripts/_s12_patchers/make_medium_chain_v63.py']
files.update(R/p for p in source+docs);files.update([Path(__file__),record,handoff,plan])
files.update((R/'v3_new_world/modeling/scripts/__pycache__').glob('cearoi_erosion_v8*'))
new=[dict(path=str(p.resolve()),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';se=dict(path=str(sp),bytes=0,sha256='0'*64)
payload=sum(x['bytes'] for x in new)
inv=dict(written_utc=stamp,kind='calibration-feedback-checkpoint',files=new+[se],inventoried_path_count=len(new)+2,inventory_bytes=0,new_payload_bytes=payload,active_owners_uncharged=[],external_bytes=0,raw_physical_copies_added=0,accounting_note='Full changed code/guidance payloads, pre-close snapshots, retained failures, all bounded crops and observed new erosion v8 caches are conservatively charged. Existing raw GEDI and reused prior crops are not copied.')
for _ in range(12):
    charge=payload+inv['inventory_bytes']+se['bytes']
    tail=f'\nWall-clock spent: {wall:.2f} seconds from first owner to close; later Git/CI excluded.\nCompute and disk consumed: {used:.6f} owned seconds; {charge:,} newly charged bytes; no allowance increase.\nFiles retained/accounted: {len(new)+2} paths; zero raw GEDI copies, layouts or terrain attempts. Remaining output allowance: {cl["new_output_bytes_remaining"]-charge:,} bytes; retention since audit: {ret["new_payload_bytes_since_audit"]+charge:,.0f} bytes, below 50 GB.\nProduct value: independently checked reserved-orbit calibration limitations and an executable identity-bound 50 m feedback step with durable recovery and explicit downstream invalidation. Full real-unit calibration, regeneration and terrain acceptance remain open.\n'
    publish(record,base+tail.encode());entry=next(x for x in new if x['path']==str(record));entry.update(bytes=record.stat().st_size,sha256=sha(record));payload=sum(x['bytes'] for x in new)
    summary=dict(owners_charged=len(owners),owned_seconds=used,remaining_seconds=remaining,new_bytes=charge,remaining_bytes=cl['new_output_bytes_remaining']-charge,storage_approval_added_bytes=0,retention_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge,active_owners_uncharged=[],layouts_remaining=1,newly_admitted_area_km2=0,paired_shots=1295,new_window_holdout_shots=446,independent_readback_passed=True,local_tests=305,local_skips=0,feedback_cycle_status='diagnostic_step_integrated_full_cycle_unverified',global_land_goal_m=50)
    raw=(json.dumps(summary,indent=2,ensure_ascii=False)+'\n').encode();se.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());inv['new_payload_bytes']=payload+inv['inventory_bytes']+len(raw);save(ip,inv);size=ip.stat().st_size
    if size==inv['inventory_bytes'] and charge==inv['new_payload_bytes']:break
    inv['inventory_bytes']=size
else:raise AssertionError('Inventory did not stabilize')
publish(sp,raw);charge=inv['new_payload_bytes'];assert 0<cl['new_output_bytes_remaining']-charge and charge<80_000_000
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['status']='CALIBRATION_CHECKED_DIAGNOSTIC_FEEDBACK_INTEGRATED';j['written_utc']=stamp;j['feedback_checkpoint_20261111']=dict(inventory=str(ip),summary=str(sp),approval=str(O/'APPROVAL.json'),owners=owners,qualified_new_sources=0,applied_weights=False)
j['qualification_round_20261110']['next']='Use existing bare-earth/receiving proof for the first 50 m unit; resolve exact qualified support, bind real climate/hydrology and calibrated physical parameters, then refine and recompute affected outputs before the author plate. No further tropical provider round without a measured critical-path need. See CALIBRATION_REFINEMENT_INTEGRATION_2026-11-11.md.'
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['inventoried_path_count'],written_utc=stamp));save(rp,ret)
print(json.dumps(summary,indent=2))
