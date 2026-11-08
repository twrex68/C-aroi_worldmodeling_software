"""Reconcile stopped source-water diagnosis before the approved next test.
REUSE CHECK: existing scoped owner/retention closure. Metadata only; no cleanup,
terrain acceptance, cap change, new owner or resetting historical charges.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
names=['source_recomposition_fit_20261106','source_recomposition_fit_readback_20261106','source_fit_attribution_20261106','source_fit_view_20261106','source_context_release_20261106','source_context_release_readback_20261106','source_reach_imagery_20261106','source_water_inventory_20261106','source_surface_admission_20261106','source_quality_view_20261106','source_dryland_capacity_20261106','source_admission_termination_20261106']
work=['_w_srf_20261106','_w_srfr_20261106','_w_sfa_20261106','_w_sfv_20261106','_w_screl_20261106','_w_scrrb_20261106','_w_sri_image_20261106','_w_swi_20261106','_w_ssa_20261106','_w_sqv_20261106','_w_sdc_20261106','_w_sat_20261106']
out=ev/names[-1];ip=out/'RETENTION.json';assert not ip.exists(),'Already reconciled'
lp=ev/'repair25_approved_cycle_20261101.json';j=read(lp);files=set();owner_rows=[]
for name in names:
 p=root/'ChatGPT/world_model/evidence'/f'{name}_owner.result.json';r=read(p);assert r['accounting']['active_processes']==0 and r['exit_code']==0
 row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']);owner_rows.append(row)
 if not any(Path(o['result'])==p for o in j['owners']):j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds']
 for suffix in ('.start.json','.result.json','.lock'):files.add(p.with_name(name+'_owner'+suffix))
for row in j['owners']:assert read(row['result'])['accounting']['active_processes']==0
assert j['layout_baseline']+j['new_layouts']==72;j['new_layouts']+=2
for name in names+work:
 folder=ev/name
 if folder.exists():files.update(p for p in folder.rglob('*') if p.is_file())
codes=[f'_scratch/{n}.py' for n in names if n!='source_context_release_readback_20261106']+['_scratch/source_recomposition_fit_readback_20261106_r2.py','_s12_patchers/make_source_fit_readback_r2.py','_scratch/close_source_water_20261106.py']
for v in (107,108):codes.extend([f'l3_plains_stage_v{v}.py',f'_s12_patchers/make_plains_stage_v{v}.py'])
for v in (49,50):codes.extend([f'_scratch/earth_source_inspection_20261031_v{v}.py',f'_s12_patchers/make_earth_source_inspection_v{v}.py'])
files.update(s/name for name in codes)
for entry in (j['profile_repair_review'],j['production_receiving_plan']['single_grid_review']):assert sha(root/entry['surface'])==entry['surface_sha256']
view=read(ev/'source_quality_view_20261106/visual/READBACK.json');assert sha(view['plate'])==view['plate_sha256']
j['active_owner_report']=None;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
p=j['production_receiving_plan'];a=p['proposed_completion_allowance'];v=p['variety_repair'];a['used_seconds']=j['new_execution_seconds_charged']-a['execution_baseline_seconds'];a['remaining_seconds']=j['new_execution_seconds_remaining'];a['remaining_layouts']=j['layout_cap']-j['layout_baseline']-j['new_layouts'];v['used_seconds']=j['new_execution_seconds_charged']-v['execution_baseline_seconds'];v['layouts_used']+=2
assert v['used_seconds']<v['reservation_seconds'] and a['remaining_seconds']>0 and a['remaining_layouts']==6
v['gap_reconstruction_qualification']=dict(approved=True,author_reply='Qualify reconstruction against known dry valleys (recommended)',reservation_seconds=600,execution_baseline_seconds=j['new_execution_seconds_charged'],output_bytes=256*2**20,layouts_reserved=2,terrain_attempts=0,physical_steps=0,status='APPROVED_KNOWN_GROUND_VALIDATION; GUIDANCE_SELECTION_NEXT')
v['status']='WATER_EXCLUSIONS_AND_RECONSTRUCTION_TEST_AUTHOR_APPROVED';j['status']=v['status'];p['status']=v['status'];j['pending_decision']=None;p['pending_decision']=None;j['field_review_pending']=False
now=datetime.datetime.now(datetime.timezone.utc).isoformat();q=out/'QUALIFICATION.json'
save(q,dict(status=j['status'],owners=owner_rows,viewed=True,plate_sha256=view['plate_sha256'],water_exclusion_author_approved=True,reconstruction_test_author_approved=True,accepted_pilot_and_controls_unchanged=True,layouts_used=74,attempts_used=j['candidate_attempts_used'],seconds_this_batch=sum(r['seconds'] for r in owner_rows),remaining_seconds=a['remaining_seconds'],preparation_remaining_seconds=v['reservation_seconds']-v['used_seconds'],physical_steps=0,new_terrain_attempts=0,source_method_fit_not_accepted=True,production_morphology_qualified=False));files.add(q)
assert all(p.is_file() for p in files),[str(p) for p in files if not p.is_file()]
rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)];payload=sum(r['bytes'] for r in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Unchanged inputs, earlier inventories and existing-document/ledger rewrites.')
for _ in range(8):
 save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes']:break
 inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'];j['new_cycle_payload_bytes']+=inv['new_payload_bytes'];j['new_payload_inventories'].append(str(ip));a['used_new_payload_bytes']=j['new_cycle_payload_bytes']-a['output_baseline_bytes'];assert a['used_new_payload_bytes']<=a['additional_output_bytes'] and j['new_cycle_payload_bytes']<=j['cumulative_output_cap_bytes'];j['written_utc']=now;p['current_retention_sha256']=sha(ip);p['current_qualification']=str(q);save(lp,j)
rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';ret=read(rp);ret['new_payload_bytes_since_audit']+=inv['new_payload_bytes'];free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'];ret['current_free_disk_bytes']=free;ret['written_utc']=now;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=inv['new_payload_bytes'],new_file_count=inv['new_file_count'],written_utc=now));save(rp,ret)
pointer=f'**6 November — WATER EXCLUSIONS AND KNOWN-GROUND RECONSTRUCTION TEST AUTHOR APPROVED.** Author accepted the exact water flags/quality plate and chose reconstruction qualification against known dry valleys. No repeat source/exclusion/budget decision. F107/F108 reject non-bed gradients and terminate invalid source trials; actual default arrays remain exact. A reservoir caused the source-fit680mnear-flat reach; fit is diagnostic, not accepted terrain. Only1.245%of approvedUSsource cells are mapped water, but whole-observation rectangle rules reject large connected landforms. Do not use tiny fragments, zero missing slopes or water-conditioned paths as surveyed beds. Next: qualify six dry valley guidance/test sections, retain hidden measured truth, then test explicit missing-terrain adaptation under the prepared600s/256MiB/two-layout reservation inside existing limits. New guidance/result visual reviews remain. All{len(j["owners"])}owners stopped; {a["remaining_seconds"]:.3f}s remain; layouts74/80, attempts5/7. Pilot/control/carving/outlet and prior failures preserved; no new erosion. Canonical repair-plan final section and repair25ledger govern.'
for relative in ('prompts/CEAROI_SESSION_PRIMER.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md'):
 path=root/relative;text=path.read_text(encoding='utf-8-sig');assert text.startswith('**6 November — CORRECTED SOURCE DETAIL');path.write_text(pointer+'\n'+text.split('\n',1)[1],encoding='utf-8')
summary=dict(owners=len(j['owners']),batch_seconds=sum(r['seconds'] for r in owner_rows),charged_seconds=j['new_execution_seconds_charged'],remaining_seconds=a['remaining_seconds'],preparation_remaining_seconds=v['reservation_seconds']-v['used_seconds'],new_payload_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],cycle_bytes=j['new_cycle_payload_bytes'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_bytes=free,inventory_sha256=sha(ip),layouts_used=74,attempts_used=j['candidate_attempts_used'])
print(json.dumps(summary,indent=2))
