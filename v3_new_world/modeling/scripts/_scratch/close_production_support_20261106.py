"""Close actual-target support qualification using existing retention protocol.
REUSE CHECK: close_source_gap_matching accounting only; its stopped source
test is not resumed and receives no new reservation or charge attribution.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
out=ev/'production_fitting_support_view_20261106';ip=out/'RETENTION.json';assert not ip.exists(),'Already reconciled'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';j=read(lp);assert j['layout_cap']==90 and j['layout_baseline']+j['new_layouts']==79
names=['production_bank_coverage_20261106','production_fitting_support_20261106','production_fitting_support_view_20261106'];work=['_w_pbc_20261106','_w_pfs_20261106','_w_pfsv_20261106'];files=set();owners=[]
for name in names:
 p=root/'ChatGPT/world_model/evidence'/f'{name}_owner.result.json';r=read(p);assert r['accounting']['active_processes']==0 and r['exit_code']==0
 assert not any(Path(x['result'])==p for x in j['owners'])
 row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']);owners.append(row);j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds']
 for suffix in ('.start.json','.result.json','.lock'):files.add(p.with_name(name+'_owner'+suffix))
for row in j['owners']:assert read(row['result'])['accounting']['active_processes']==0
for name in names+work:files.update(p for p in (ev/name).rglob('*') if p.is_file())
for name in names+['close_production_support_20261106','earth_source_inspection_20261031_v55']:files.add(s/'_scratch'/f'{name}.py')
files.add(s/'_s12_patchers/make_earth_source_inspection_v55.py')
for entry in (j['profile_repair_review'],j['production_receiving_plan']['single_grid_review']):assert sha(root/entry['surface'])==entry['surface_sha256']
support=read(ev/'production_fitting_support_20261106/READBACK.json');view=read(out/'READBACK.json');assert view['fitting_support_sha256']==support['payload_sha256'] and sha(out/'comparison.png')==view['plate_sha256']
assert support['heights_changed']==0 and support['authored_fixed_cells']==1
status='PRODUCTION_FITTING_SUPPORT_VISUAL_REVIEW_PENDING';j['status']=status;j['production_receiving_plan']['status']=status;j['production_receiving_plan']['variety_repair']['status']=status
j['new_layouts']+=1;j['active_owner_report']=None;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
p=j['production_receiving_plan'];a=p['proposed_completion_allowance'];a['used_seconds']=j['new_execution_seconds_charged']-a['execution_baseline_seconds'];a['remaining_seconds']=j['new_execution_seconds_remaining']
n=j['production_focused_plan_20261106'];n['status']=status;n['charged_seconds_this_cycle']=sum(x['seconds'] for x in owners);n['execution_remaining_seconds']=j['new_execution_seconds_remaining']
n['fitting_support_review']=dict(approved=False,surface=str(ev/'production_fitting_support_20261106/fitting_support.npz'),surface_sha256=support['payload_sha256'],plate=str(out/'comparison.png'),plate_sha256=view['plate_sha256'],plate_inspected=True,adaptation_allowed_cells=support['adaptation_allowed_cells'],new_geographical_extent=False,heights_changed=0)
j['field_review_pending']=True;j['pending_decision']='New actual-target fitting-area visual review; cycle and90layouts already approved.';p['pending_decision']=j['pending_decision'];p['next_action']='After fitting-support review, qualify source-guided placement on actual target using larger approved banks. Do not resume Earth-gap work; receiving banks and actual fitting remain unqualified.'
q=out/'QUALIFICATION.json';save(q,dict(status=status,owners=owners,all_owners_stopped=len(j['owners']),accepted_pilot_control_and_heights_unchanged=True,support_sha256=support['payload_sha256'],plate_sha256=view['plate_sha256'],layout_used=80,layout_cap=90,terrain_attempts_used=j['candidate_attempts_used'],physical_steps=0,bank_coverage='Not certified from smooth coarse control',actual_fit_active_unknowns_qualified=False,remaining_seconds=j['new_execution_seconds_remaining']));files.add(q)
assert all(p.is_file() for p in files);rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)];payload=sum(r['bytes'] for r in rows);now=datetime.datetime.now(datetime.timezone.utc).isoformat()
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Unchanged inputs, prior inventories and existing-document/ledger rewrites.')
for _ in range(8):
 save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes']:break
 inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'];j['new_cycle_payload_bytes']+=inv['new_payload_bytes'];j['new_payload_inventories'].append(str(ip));a['used_new_payload_bytes']=j['new_cycle_payload_bytes']-a['output_baseline_bytes'];assert a['used_new_payload_bytes']<=a['additional_output_bytes'];n['additional_output_remaining_bytes']=a['additional_output_bytes']-a['used_new_payload_bytes'];j['written_utc']=now;p['current_retention_sha256']=sha(ip);p['current_qualification']=str(q);save(lp,j)
rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';ret=read(rp);ret['new_payload_bytes_since_audit']+=inv['new_payload_bytes'];free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'];ret['current_free_disk_bytes']=free;ret['written_utc']=now;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=inv['new_payload_bytes'],new_file_count=inv['new_file_count'],written_utc=now));save(rp,ret)
pointer=f'**6 November — ACTUAL CËAROI FITTING SUPPORT READY FOR VISUAL REVIEW.** Production cycle and90layouts author approved; Earth-gap work stopped. New fitting field opens ordinary surrounding terrain within the EXISTING25mframe; accepted pilot/control/carving/outlet unchanged, zero heights edited. Green/orange support view: evidence/LP_R04_20261025/production_fitting_support_view_20261106/comparison.png. New-field review is pending before dependent placement; do not repeat cycle/budget permission. Coarse receiving cross-sections are smooth placeholders, not banks to preserve. Natural banks, external drainage, novelty/detail and actual32GiBfit still require qualification. All{len(j["owners"])}owners stopped; {j["new_execution_seconds_remaining"]:.3f}s remain,80/90layouts,5/7attempts. Use larger approved GIS banks; no new erosion. Canonical plan final6November entries and repair25ledger govern. Earlier statuses are historical.'
for rel in ('prompts/CEAROI_SESSION_PRIMER.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md'):
 path=root/rel;text=path.read_text(encoding='utf-8-sig');assert text.startswith('**6 November — PRODUCTION-FOCUSED CYCLE AUTHOR APPROVED.');path.write_text(pointer+'\n'+text.split('\n',1)[1],encoding='utf-8')
summary=dict(owners=len(j['owners']),owned_seconds_this_batch=sum(x['seconds'] for x in owners),remaining_seconds=j['new_execution_seconds_remaining'],new_payload_bytes=inv['new_payload_bytes'],new_file_count=inv['new_file_count'],remaining_additional_output_bytes=n['additional_output_remaining_bytes'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_bytes=free,layouts=80,layout_cap=90,terrain_attempts=5,terrain_attempts_cap=7,plate_sha256=view['plate_sha256'],surface_sha256=support['payload_sha256'])
with (root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md').open('a',encoding='utf-8') as f:f.write('\n\n### 6 November — actual fitting-support field review checkpoint\n'+json.dumps(summary)+'.\nSaved field/readback and inspected same-line plate pass exact mask/control checks. Green+orange permits ordinary fitting within the existing frame; it does not require all cells to change or establish natural bank completeness. Numerical outer stencil is not authored geography. One physical outlet anchor is retained; no mapped feature overlap or heights changed. New-field visual question sent; cycle/budget already approved. Preserve all larger bank approvals and Earth-gap stop.\nWall-clock spent: interactive time not continuously metered.\nCompute/disk: '+str(summary['owned_seconds_this_batch'])+'owned seconds; '+str(inv['new_payload_bytes'])+'new bytes. No50GBaudit due.\nFiles added: '+str(inv['new_file_count'])+'inventoried, audit only; no deletions.\nProduct value: actual-Cëaroi fitting support replaces numerical catchment locking, with coarse-bank inadequacy explicitly diagnosed before placement; no terrain or drainage acceptance inferred.\n')
print(json.dumps(summary,indent=2))
