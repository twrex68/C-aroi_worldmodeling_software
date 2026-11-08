"""Close this batch using the existing scoped owner/retention protocol.
REUSE CHECK: close_source_variety_20261105; metadata only, no new science,
deletion, terrain acceptance, installation, limit change or owner restart.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
names=['source_adaptation_inventory_20261106','source_route_inventory_20261106','source_branch_replacement_20261106','source_branch_replacement_20261106_r2','source_recomposition_readback_20261106','source_recomposition_view_20261106','source_recomposition_attribution_20261106','source_context_repair_20261106','source_recomposition_readback_20261106_r2','source_recomposition_view_20261106_r2']
work=['_w_sai_20261106','_w_sri_20261106','_w_sbr_20261106','_w_sbr_20261106_r2','_w_srr_20261106','_w_srv_20261106','_w_sra_20261106','_w_scr_20261106','_w_srr_20261106_r2','_w_srv_20261106_r2']
out=ev/names[-1];ip=out/'RETENTION.json';assert not ip.exists(),'Already closed; do not charge again'
lp=ev/'repair25_approved_cycle_20261101.json';j=read(lp);files=set();owner_rows=[]
for name in names:
 p=root/'ChatGPT/world_model/evidence'/f'{name}_owner.result.json';r=read(p);assert r['accounting']['active_processes']==0
 row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']);owner_rows.append(row)
 if not any(Path(o['result'])==p for o in j['owners']):j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds']
 for suffix in ('.start.json','.result.json','.lock'):files.add(p.with_name(name+'_owner'+suffix))
for row in j['owners']:assert read(row['result'])['accounting']['active_processes']==0
assert j['layout_baseline']+j['new_layouts']==70;j['new_layouts']+=2
for name in names+work:
 folder=ev/name
 if folder.exists():files.update(p for p in folder.rglob('*') if p.is_file())
codes=[f'_scratch/{n}.py' for n in names]+[f'l3_plains_stage_v{v}.py' for v in (104,105,106)]+[f'_s12_patchers/make_plains_stage_v{v}.py' for v in (104,105,106)]+['_s12_patchers/make_earth_source_inspection_v48.py','_scratch/earth_source_inspection_20261031_v48.py','_s12_patchers/make_source_recomposition_readback_r2.py','_scratch/close_source_adaptation_20261106.py']
files.update(s/name for name in codes)
for entry in (j['profile_repair_review'],j['production_receiving_plan']['single_grid_review']):assert sha(root/entry['surface'])==entry['surface_sha256']
view=read(out/'visual/READBACK.json');assert sha(view['plate'])==view['plate_sha256'];scalar=read(ev/'source_recomposition_readback_20261106_r2/READBACK.json');assert sha(ev/'source_recomposition_readback_20261106_r2/projection.npz')==scalar['projection_sha256']
j['active_owner_report']=None;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
p=j['production_receiving_plan'];a=p['proposed_completion_allowance'];v=p['variety_repair'];a['used_seconds']=j['new_execution_seconds_charged']-a['execution_baseline_seconds'];a['remaining_seconds']=j['new_execution_seconds_remaining'];a['remaining_layouts']=j['layout_cap']-j['layout_baseline']-j['new_layouts'];v['used_seconds']=j['new_execution_seconds_charged']-v['execution_baseline_seconds'];v['layouts_used']=5
assert v['used_seconds']<=v['reservation_seconds'] and a['remaining_seconds']>0 and a['remaining_layouts']==0
v['status']='CONTEXT_OWNERSHIP_REPAIRED; NEW_DETAIL_REVIEW_AND_LAYOUT_AMENDMENT_PENDING';v['field_viewed']=True;v['field_plate']=view['plate'];v['field_plate_sha256']=view['plate_sha256'];v['field_surface']=str(ev/'source_recomposition_readback_20261106_r2/projection.npz');v['field_surface_sha256']=scalar['projection_sha256'];v['natural_joins_qualified']=False;v['novelty_qualified']=False;v['drainage_qualified']=False
v['proposed_layout_amendment']=dict(approved=False,current_cap=72,proposed_cap=80,additional_layouts=8,compute_and_storage_unchanged=True,attempts_unchanged=True,manifest='Canonical repair plan final6November section: source fit/correction2, bank/support1, target-placement1, context candidate/retry2, final independent comparisons2.')
j['status']=v['status'];p['status']=v['status'];j['pending_decision']='New corrected source-field initial-detail review, and proposed72-to80layout amendment; no acceptance of joins/drainage/novelty or new terrain attempt.';p['pending_decision']=j['pending_decision'];j['field_review_pending']=True
now=datetime.datetime.now(datetime.timezone.utc).isoformat();q=out/'QUALIFICATION.json'
save(q,dict(status=j['status'],owners=owner_rows,source_context_bug_fixed=True,removed_source_cells_reintroduced_before=25554,removed_source_cells_reintroduced_after=0,viewed=True,plate_sha256=view['plate_sha256'],accepted_pilot_and_controls_unchanged=True,layouts_used=j['layout_baseline']+j['new_layouts'],attempts_used=j['candidate_attempts_used'],seconds_this_batch=sum(r['seconds'] for r in owner_rows),remaining_seconds=a['remaining_seconds'],preparation_remaining_seconds=v['reservation_seconds']-v['used_seconds'],physical_steps=0,new_terrain_attempts=0,natural_joins_qualified=False,novelty_qualified=False,drainage_qualified=False));files.add(q)
assert all(p.is_file() for p in files),[str(p) for p in files if not p.is_file()]
rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)];payload=sum(r['bytes'] for r in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Unchanged inputs, earlier inventories and existing-document/ledger rewrites.')
for _ in range(8):
 save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes']:break
 inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'];j['new_cycle_payload_bytes']+=inv['new_payload_bytes'];j['new_payload_inventories'].append(str(ip));a['used_new_payload_bytes']=j['new_cycle_payload_bytes']-a['output_baseline_bytes'];assert a['used_new_payload_bytes']<=a['additional_output_bytes'] and j['new_cycle_payload_bytes']<=j['cumulative_output_cap_bytes'];j['written_utc']=now;p['current_retention_sha256']=sha(ip);p['current_qualification']=str(q);save(lp,j)
rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';ret=read(rp);ret['new_payload_bytes_since_audit']+=inv['new_payload_bytes'];free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'];ret['current_free_disk_bytes']=free;ret['written_utc']=now;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=inv['new_payload_bytes'],new_file_count=inv['new_file_count'],written_utc=now));save(rp,ret)
hours=a['remaining_seconds']/3600.;pointer=f'**6 November — CONTEXT OWNERSHIP REPAIRED; NEW DETAIL REVIEW AND LAYOUT AMENDMENT PENDING.** Wider source footprints remain author approved. F104 exact-mask admission/default checks pass; F105 whole-tributary assembly exposed25,554removed source cells returning through context. F106 prevents all such reinstatement with full coverage and preserved source graph; actual25mcomparison inspected. Local source detail survives; Guadalete broad-band support remains unknown. Actual raw drainage, natural joins and regional no-copy/repetition remain unqualified; do not launch production or erosion. Exact new field/plate and eight-layout72→80proposal are in the canonical repair plan final6November section; amendment NOT approved. Existing compute/storage/attempt caps stay unchanged. All{len(j["owners"])}owners stopped; {hours:.3f}hours remain, layouts72/72, attempts5/7. Accepted pilot/control hashes, carving/outlet and all failures preserved. No repeated source/footprint/control/preservation approval. Canonical repair25ledger governs. Lesson: a changed source graph can be undone by context ownership; inspect the actual scalar and physical connections before claiming morphological adaptation.'
for relative in ('prompts/CEAROI_SESSION_PRIMER.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md'):
 path=root/relative;text=path.read_text(encoding='utf-8-sig');assert text.startswith('**6 November — WIDER SOURCE FOOTPRINTS');path.write_text(pointer+'\n'+text.split('\n',1)[1],encoding='utf-8')
summary=dict(owners=len(j['owners']),batch_seconds=sum(r['seconds'] for r in owner_rows),charged_seconds=j['new_execution_seconds_charged'],remaining_seconds=a['remaining_seconds'],preparation_remaining_seconds=v['reservation_seconds']-v['used_seconds'],new_payload_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],cycle_bytes=j['new_cycle_payload_bytes'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_bytes=free,inventory_sha256=sha(ip),layouts_used=j['layout_baseline']+j['new_layouts'],attempts_used=j['candidate_attempts_used'])
print(json.dumps(summary,indent=2))
