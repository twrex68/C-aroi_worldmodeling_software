"""Close the explicit qualification batch after inspection; metadata only.
Never launches science, deletes work, changes limits or invents acceptance.
"""
from pathlib import Path
import json,hashlib,datetime,shutil,sys
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';scripts=root/'v3_new_world/modeling/scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
if len(sys.argv)!=2:raise SystemExit('Supply the inspected disposition JSON; no default acceptance.')
disposition=read(sys.argv[1]);assert disposition['viewed'] is True and disposition['final_terrain_approved'] is False
lp=ev/'repair25_approved_cycle_20261101.json';j=read(lp)
names=['production_rectangular_qualification_20261103','production_cover_qualification_20261103','production_sparse_qualification_20261103','production_parent_fit_20261103','production_source_banks_20261103','production_holistic_seed_20261103','production_holistic_seed_20261103_r2','production_placement_readback_20261103']
names+=disposition.get('additional_owner_names',[])
rows=[]
for name in names:
 path=root/'ChatGPT/world_model/evidence'/f'{name}_owner.result.json';r=read(path)
 assert r['accounting']['active_processes']==0,(name,r)
 row=dict(result=str(path),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'])
 rows.append(row)
 if not any(Path(o['result'])==path for o in j['owners']):j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds']
for entry in (j['profile_repair_review'],j['production_receiving_plan']['single_grid_review']):assert sha(root/entry['surface'])==entry['surface_sha256']
view=read(disposition['view_report']);plate=Path(view['plates'][0]['path']);assert sha(plate)==view['plates'][0]['sha256']
assert not (ev/'production_placement_readback_20261103/RETENTION.json').exists(),'Already reconciled; refuse duplicate charge'
j['new_layouts']+=disposition['additional_layouts_to_charge']
j['production_receiving_plan']['placement_review']=dict(disposition,plate=str(plate),plate_sha256=sha(plate))
j['pending_decision']=disposition['pending_decision'];j['production_receiving_plan']['pending_decision']=j['pending_decision']
j['status']=disposition['status'];j['production_receiving_plan']['status']=j['status'];j['active_owner_report']=None
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
a=j['production_receiving_plan']['proposed_completion_allowance'];a['used_seconds']=j['new_execution_seconds_charged']-a['execution_baseline_seconds'];a['remaining_seconds']=j['new_execution_seconds_remaining'];a['remaining_layouts']=j['layout_cap']-j['layout_baseline']-j['new_layouts']
assert j['new_execution_seconds_remaining']>=0 and a['remaining_layouts']>=0
output=ev/'production_placement_readback_20261103'
save(output/'QUALIFICATION.json',dict(status=j['status'],owners=rows,disposition=disposition,accepted_pilot_and_control_unchanged=True,natural_banks_qualified=False,actual_source_guided_fit_qualified=False,physical_steps=0,terrain_attempts_added=0,remaining_seconds=a['remaining_seconds'],remaining_layouts=a['remaining_layouts']))
dirs=['production_rectangular_qualification_20261103','_w_prq_20261103','production_cover_qualification_20261103','_w_pcq_20261103','production_sparse_qualification_20261103','_w_psq_20261103','production_parent_fit_20261103','_w_ppf_20261103','production_source_banks_20261103','_w_psb_20261103','production_holistic_seed_20261103','_w_phs_20261103','production_holistic_seed_20261103_r2','_w_phs_20261103_r2','production_placement_readback_20261103','_w_ppr_20261103']+disposition.get('additional_payload_directories',[])
files=set()
for name in dirs:
 folder=ev/name;assert folder.is_dir();files.update(p for p in folder.rglob('*') if p.is_file())
for name in names:
 for suffix in ('.start.json','.result.json','.lock'):
  p=root/'ChatGPT/world_model/evidence'/f'{name}_owner{suffix}';assert p.is_file();files.add(p)
code=[f'l3_plains_stage_v{v}.py' for v in range(97,103)]+[f'_s12_patchers/make_plains_stage_v{v}.py' for v in range(97,103)]
code+=['l3_source_support_v27.py','_s12_patchers/make_source_support_v27.py','_s12_patchers/make_plains_stage_v102_r2.py']
for v in (46,47):code += [f'_scratch/earth_source_inspection_20261031_v{v}.py',f'_s12_patchers/make_earth_source_inspection_v{v}.py']
code += [f'_scratch/{n}.py' for n in names[:8]]+['_scratch/close_production_qualification_20261103.ps1','_scratch/close_production_placement_20261103.py']+disposition.get('additional_code_paths',[])
for name in code:
 p=scripts/name;assert p.is_file(),p;files.add(p)
inventory_rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
payload=sum(r['bytes'] for r in inventory_rows);now=datetime.datetime.now(datetime.timezone.utc).isoformat();ip=output/'RETENTION.json'
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=inventory_rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(inventory_rows)+1,excluded='Unchanged inputs, prior inventories and existing-document/ledger rewrites.')
for _ in range(8):
 save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes']:break
 inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes']
j['new_cycle_payload_bytes']+=inv['new_payload_bytes'];j['new_payload_inventories'].append(str(ip));a['used_new_payload_bytes']=j['new_cycle_payload_bytes']-a['output_baseline_bytes']
assert a['used_new_payload_bytes']<=a['additional_output_bytes']
j['written_utc']=now;j['production_receiving_plan']['current_retention_sha256']=sha(ip);j['production_receiving_plan']['current_qualification']=str(output/'QUALIFICATION.json');save(lp,j)
rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';ret=read(rp);ret['new_payload_bytes_since_audit']+=inv['new_payload_bytes'];free=shutil.disk_usage(root).free;ret['current_free_disk_bytes']=free
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=inv['new_payload_bytes'],new_file_count=inv['new_file_count'],written_utc=now));ret['written_utc']=now;save(rp,ret)
assert free>=a['min_free_bytes']
for name in ['prompts/CEAROI_SESSION_PRIMER.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']:
 p=root/name;text=p.read_text(encoding='utf-8-sig');assert text.startswith('**3 November — HOLISTIC SOURCE PLACEMENT RUNNING.**');p.write_text(disposition['pointer_paragraph']+'\n'+text.split('\n',1)[1],encoding='utf-8')
print(json.dumps(dict(owners=len(j['owners']),charged_seconds=j['new_execution_seconds_charged'],remaining_seconds=a['remaining_seconds'],new_payload_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],cycle_bytes=j['new_cycle_payload_bytes'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_bytes=free,inventory_sha256=sha(ip),layouts_used=j['layout_baseline']+j['new_layouts'],attempts_used=j['candidate_attempts_used']),indent=2))
