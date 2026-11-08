"""Close source-test selection/recovery, preserving all failures and approvals.
REUSE CHECK: close_source_water_20261106 owner/retention protocol; metadata only.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
names=['source_gap_cases_20261106','source_gap_imagery_20261106','source_gap_imagery_20261106_r2','source_gap_imagery_20261106_r3','source_gap_view_20261106','source_gap_image_protocol_20261106','source_gap_cases_20261106_r2','source_gap_cases_20261106_r3','source_gap_screen_20261106','source_gap_view_20261106_r2']
work=['_w_sgc_20261106','_w_sgi_20261106','_w_sgi_20261106_r2','_w_sgi_20261106_r3','_w_sgv_20261106','_w_sgip_20261106','_w_sgcn_20261106','_w_sgcn_20261106_r3','_w_sgs_20261106','_w_sgv_20261106_r2']
out=ev/names[-1];ip=out/'RETENTION.json';assert not ip.exists(),'Already reconciled'
lp=ev/'repair25_approved_cycle_20261101.json';j=read(lp);files=set();owner_rows=[]
for name in names:
 p=root/'ChatGPT/world_model/evidence'/f'{name}_owner.result.json';r=read(p);assert r['accounting']['active_processes']==0
 row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']);owner_rows.append(row)
 if not any(Path(o['result'])==p for o in j['owners']):j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds']
 for suffix in ('.start.json','.result.json','.lock'):files.add(p.with_name(name+'_owner'+suffix))
for row in j['owners']:assert read(row['result'])['accounting']['active_processes']==0
assert j['layout_baseline']+j['new_layouts']==74;j['new_layouts']+=2
for name in names+work:
 folder=ev/name
 if folder.exists():files.update(p for p in folder.rglob('*') if p.is_file())
code_names=['source_gap_cases_20261106','source_gap_imagery_20261106','source_gap_imagery_20261106_r2','source_gap_imagery_recovery_20261106','source_gap_view_20261106','source_gap_image_protocol_20261106','source_gap_natural_course_20261106','source_gap_natural_course_20261106_r3','source_gap_screen_20261106','source_gap_view_20261106_r2','close_source_gap_selection_20261106']
codes=[f'_scratch/{name}.py' for name in code_names]+['_s12_patchers/make_source_gap_imagery_r2.py','_s12_patchers/make_source_gap_natural_course_r3.py']
for v in (51,52):codes.extend([f'_scratch/earth_source_inspection_20261031_v{v}.py',f'_s12_patchers/make_earth_source_inspection_v{v}.py'])
files.update(s/name for name in codes)
for entry in (j['profile_repair_review'],j['production_receiving_plan']['single_grid_review']):assert sha(root/entry['surface'])==entry['surface_sha256']
view=read(out/'visual/READBACK.json');assert sha(view['plate'])==view['plate_sha256']=='9c342af621ed92c54ecb40c6e3a05e444b1072000d472acb1d9b614811251acd'
cases=read(ev/'source_gap_screen_20261106/READBACK.json');assert len(cases['references'])==6
for c in cases['references']:
 assert sha(c['truth'])==c['truth_sha256'] and sha(c['observations'])==c['observations_sha256']
j['active_owner_report']=None;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
p=j['production_receiving_plan'];a=p['proposed_completion_allowance'];v=p['variety_repair'];test=v['gap_reconstruction_qualification'];a['used_seconds']=j['new_execution_seconds_charged']-a['execution_baseline_seconds'];a['remaining_seconds']=j['new_execution_seconds_remaining'];a['remaining_layouts']=j['layout_cap']-j['layout_baseline']-j['new_layouts'];v['used_seconds']=j['new_execution_seconds_charged']-v['execution_baseline_seconds'];v['layouts_used']+=2;test['used_seconds']=j['new_execution_seconds_charged']-test['execution_baseline_seconds'];test['remaining_seconds']=test['reservation_seconds']-test['used_seconds'];test['layouts_used']=2
assert v['used_seconds']<v['reservation_seconds'] and test['remaining_seconds']>0 and a['remaining_layouts']==4
test['selection_review']=dict(approved=True,author_reply='Accept test selections; continue reconstruction qualification',plate=view['plate'],plate_sha256=view['plate_sha256'],cases=str(ev/'source_gap_screen_20261106/READBACK.json'),cases_sha256=sha(ev/'source_gap_screen_20261106/READBACK.json'),references=view['references'],uruguay_known_ground_hidden_cells=603,water_is_not_ground_truth=True)
test['status']='TEST_SELECTIONS_AUTHOR_APPROVED; RECONSTRUCTION_PENDING';v['status']=test['status'];j['status']=test['status'];p['status']=test['status'];j['pending_decision']=None;p['pending_decision']=None;j['field_review_pending']=False
now=datetime.datetime.now(datetime.timezone.utc).isoformat();q=out/'QUALIFICATION.json'
save(q,dict(status=j['status'],owners=owner_rows,viewed=True,plate_sha256=view['plate_sha256'],source_tests_author_approved=True,accepted_pilot_and_controls_unchanged=True,layouts_used=76,attempts_used=j['candidate_attempts_used'],seconds_this_batch=sum(r['seconds'] for r in owner_rows),remaining_seconds=a['remaining_seconds'],test_remaining_seconds=test['remaining_seconds'],physical_steps=0,new_terrain_attempts=0,reconstruction_performed=False));files.add(q)
assert all(p.is_file() for p in files),[str(p) for p in files if not p.is_file()]
rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)];payload=sum(r['bytes'] for r in rows);assert payload<test['output_bytes']
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Unchanged inputs, earlier inventories and existing-document/ledger rewrites.')
for _ in range(8):
 save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes']:break
 inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'];test['used_payload_bytes']=inv['new_payload_bytes'];j['new_cycle_payload_bytes']+=inv['new_payload_bytes'];j['new_payload_inventories'].append(str(ip));a['used_new_payload_bytes']=j['new_cycle_payload_bytes']-a['output_baseline_bytes'];assert a['used_new_payload_bytes']<=a['additional_output_bytes'] and j['new_cycle_payload_bytes']<=j['cumulative_output_cap_bytes'];j['written_utc']=now;p['current_retention_sha256']=sha(ip);p['current_qualification']=str(q);save(lp,j)
rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';ret=read(rp);ret['new_payload_bytes_since_audit']+=inv['new_payload_bytes'];free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'];ret['current_free_disk_bytes']=free;ret['written_utc']=now;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=inv['new_payload_bytes'],new_file_count=inv['new_file_count'],written_utc=now));save(rp,ret)
pointer=f'**6 November — SIX RECONSTRUCTION TEST SELECTIONS AUTHOR APPROVED.** Author: Accept test selections; continue reconstruction qualification. Exact corrected plate SHA9c342af621ed92c54ecb40c6e3a05e444b1072000d472acb1d9b614811251acd and source_gap_screen_20261106cases are approved; no repeat review. Hidden known ground is separate from observations; Uruguay wet/uncertain cells are excluded from truth (603/706hidden cells evaluable). Nebraska now uses photographed natural valley; wrong roadside case preserved. Five aerial downloads reused; Uruguay endpoint/axis and blank-image validation corrected. All{len(j["owners"])}owners stopped, including three preserved failed owners; {a["remaining_seconds"]:.3f}soverall and {test["remaining_seconds"]:.3f}s of600stest reservation remain. Layouts76/80, attempts5/7; no new physical erosion/terrain attempt. Next: one bounded reference-guided gap reconstruction and independent held-out detail/shape/drainage checks. Do not leak target truth or promote modelled gaps to measured Earth beds. Reconcile any next comparison within the existing overall80layout cap; two initial test layouts used. Accepted pilot/control/carving/outlet and six references remain exact. Canonical plan/repair25ledger govern.'
for relative in ('prompts/CEAROI_SESSION_PRIMER.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md'):
 path=root/relative;text=path.read_text(encoding='utf-8-sig');assert text.startswith('**6 November — WATER EXCLUSIONS');path.write_text(pointer+'\n'+text.split('\n',1)[1],encoding='utf-8')
print(json.dumps(dict(owners=len(j['owners']),batch_seconds=sum(r['seconds'] for r in owner_rows),charged_seconds=j['new_execution_seconds_charged'],remaining_seconds=a['remaining_seconds'],test_remaining_seconds=test['remaining_seconds'],preparation_remaining_seconds=v['reservation_seconds']-v['used_seconds'],new_payload_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],cycle_bytes=j['new_cycle_payload_bytes'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_bytes=free,inventory_sha256=sha(ip),layouts_used=76),indent=2))
