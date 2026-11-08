"""Close the inspected source-variety batch using the existing scoped ledger protocol.
REUSE CHECK: close_production_placement_20261103 owner/retention reconciliation;
metadata only. No science, downloads, deletion, acceptance or limit changes.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
names=['source_variety_qualification_20261105','source_variety_replay_20261105','source_variety_replay_20261105_r2','source_variety_acquisition_20261105','source_variety_acquisition_20261105_r2','source_variety_acquisition_20261105_r3','source_variety_readback_20261105','source_variety_readback_20261105_r2','source_variety_proposal_20261105']
work=['_w_svq_20261105','_w_svr_20261105','_w_svr_20261105_r2','_w_sva_20261105','_w_sva_20261105_r2','_w_sva_20261105_r3','_w_svb_20261105','_w_svb_20261105_r2','_w_svp_20261105']
out=ev/names[-1];ip=out/'RETENTION.json';assert not ip.exists(),'Already closed; no duplicate charges'
lp=ev/'repair25_approved_cycle_20261101.json';j=read(lp);files=set();owner_rows=[]
for name in names:
 p=root/'ChatGPT/world_model/evidence'/f'{name}_owner.result.json';r=read(p);assert r['accounting']['active_processes']==0
 row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']);owner_rows.append(row)
 if not any(Path(o['result'])==p for o in j['owners']):
  j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds']
  if name==names[-1]:j['new_layouts']+=1
 for suffix in ('.start.json','.result.json','.lock'):files.add(p.with_name(name+'_owner'+suffix))
for name in names+work:
 folder=ev/name
 if folder.exists():files.update(p for p in folder.rglob('*') if p.is_file())
for name in [f'_scratch/{n}.py' for n in names]+['l3_plains_stage_v103.py','_s12_patchers/make_plains_stage_v103.py','_scratch/close_source_variety_20261105.py']:files.add(s/name)
for entry in (j['profile_repair_review'],j['production_receiving_plan']['single_grid_review']):assert sha(root/entry['surface'])==entry['surface_sha256']
proposal=read(out/'READBACK.json');assert sha(proposal['plate'])==proposal['plate_sha256'];assert sha(out/'proposed_masks.npz')==proposal['masks_sha256']
j['active_owner_report']=None;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
p=j['production_receiving_plan'];a=p['proposed_completion_allowance'];v=p['variety_repair'];a['used_seconds']=j['new_execution_seconds_charged']-a['execution_baseline_seconds'];a['remaining_seconds']=j['new_execution_seconds_remaining'];a['remaining_layouts']=j['layout_cap']-j['layout_baseline']-j['new_layouts'];v['used_seconds']=j['new_execution_seconds_charged']-v['execution_baseline_seconds'];v['layouts_used']=3
assert v['used_seconds']<=v['reservation_seconds'] and a['remaining_seconds']>0 and a['remaining_layouts']>=0
v['proposal']=str(out/'READBACK.json');v['proposal_viewed']=True;v['source_footprints_approved']=False;v['status']='SOURCE_FOOTPRINT_REVIEW_PENDING; ADAPTATION_NOT_YET_QUALIFIED'
j['status']=v['status'];p['status']=v['status'];j['pending_decision']='Review the three wider US source footprints in source_variety_proposal_20261105/proposal.png; existing sources and limits remain approved.';p['pending_decision']=j['pending_decision'];j['field_review_pending']=True
old=p['placement_review'];old['historical_pending_decision']=old.get('pending_decision');old['pending_decision']=None;old['direction_author_reply']='accepted, proceed';old['status']='REGIONAL_VARIETY_FAILED; SOURCE_ADAPTATION_REPAIR_AUTHORIZED'
now=datetime.datetime.now(datetime.timezone.utc).isoformat();q=out/'QUALIFICATION.json'
save(q,dict(status=j['status'],owners=owner_rows,proposal_viewed=True,proposal_sha256=sha(out/'READBACK.json'),accepted_pilot_and_controls_unchanged=True,layouts_used=j['layout_baseline']+j['new_layouts'],attempts_used=j['candidate_attempts_used'],seconds_this_batch=sum(r['seconds'] for r in owner_rows),remaining_seconds=a['remaining_seconds'],preparation_remaining_seconds=v['reservation_seconds']-v['used_seconds'],physical_steps=0,new_terrain_attempts=0));files.add(q)
rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)];payload=sum(r['bytes'] for r in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Unchanged inputs, prior inventories and existing-document/ledger rewrites.')
for _ in range(8):
 save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes']:break
 inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'];j['new_cycle_payload_bytes']+=inv['new_payload_bytes'];j['new_payload_inventories'].append(str(ip));a['used_new_payload_bytes']=j['new_cycle_payload_bytes']-a['output_baseline_bytes'];assert a['used_new_payload_bytes']<=a['additional_output_bytes'];assert j['new_cycle_payload_bytes']<=j['cumulative_output_cap_bytes'];j['written_utc']=now;p['current_retention_sha256']=sha(ip);p['current_qualification']=str(q);save(lp,j)
rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';ret=read(rp);ret['new_payload_bytes_since_audit']+=inv['new_payload_bytes'];free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'];ret['current_free_disk_bytes']=free;ret['written_utc']=now;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=inv['new_payload_bytes'],new_file_count=inv['new_file_count'],written_utc=now));save(rp,ret)
print(json.dumps(dict(owners=len(j['owners']),batch_seconds=sum(r['seconds'] for r in owner_rows),charged_seconds=j['new_execution_seconds_charged'],remaining_seconds=a['remaining_seconds'],preparation_remaining_seconds=v['reservation_seconds']-v['used_seconds'],new_payload_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],cycle_bytes=j['new_cycle_payload_bytes'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_bytes=free,inventory_sha256=sha(ip),layouts_used=j['layout_baseline']+j['new_layouts'],attempts_used=j['candidate_attempts_used']),indent=2))
