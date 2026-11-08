"""Close stopped observed preparation and its independent diagnosis.
REUSE CHECK: close_production_support_20261106 owner/retention accounting,
same canonical ledger and50GB meter. No new accounting framework or caps.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
out=ev/'production_observed_diagnosis_20261106';ip=out/'RETENTION.json';assert not ip.exists()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j=read(lp);ret=read(rp)
assert len(j['owners'])==259 and j['candidate_attempts_used']==5 and j['layout_baseline']+j['new_layouts']==82
paths=('prompts/CEAROI_SESSION_PRIMER.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md')
for index,path in enumerate([lp,rp]+[root/p for p in paths]):shutil.copy2(path,out/('before_close_%d_'%index+path.name))
names=['production_observed_landscape_20261106_recovery2','production_observed_diagnosis_20261106','production_observed_guard_20261106','production_observed_guard_20261106_r2'];works=['_w_pol_20261106_recovery2','_w_pod_20261106','_w_pog_20261106','_w_pog_20261106_r2'];owners=[];files=set()
for name in names:
 p=root/'ChatGPT/world_model/evidence'/f'{name}_owner.result.json';r=read(p);assert r['accounting']['active_processes']==0 and all(Path(x['result'])!=p for x in j['owners'])
 row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']);owners.append(row);j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds']
 for suffix in ('.start.json','.result.json','.lock'):files.add(p.with_name(name+'_owner'+suffix))
for row in j['owners']:assert read(row['result'])['accounting']['active_processes']==0
for name in names+works:files.update(p for p in (ev/name).rglob('*') if p.is_file())
for name in ('production_observed_readback_20261106','production_observed_diagnosis_20261106','production_observed_guard_20261106','close_production_observed_20261106'):files.add(s/'_scratch'/(name+'.py'))
for name in ('l3_plains_stage_v115.py','l3_plains_stage_v116.py','_s12_patchers/make_plains_stage_v116.py'):files.add(s/name)
# Earlier432samples are referenced in place, not copied or charged again.
prior_paths=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior_paths.update(str(Path(r['path']).resolve()) for r in read(path).get('files',[]))
assert not any(str(p.resolve()) in prior_paths for p in files),'New inventory overlaps charged payload'
diag=read(out/'READBACK.json');guard=read(ev/'production_observed_guard_20261106_r2/READBACK.json');assert guard['status']=='OBSERVED_REUSE_GUARD_AND_EXACT_DEFAULT_PASS'
accepted=j['profile_repair_review'];assert sha(root/accepted['surface'])==accepted['surface_sha256']
status='PRODUCTION_STRUCTURAL_METHOD_DECISION_AFTER_REPETITION_STOP';j['status']=status;j['active_owner_report']=None
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
p=j['production_receiving_plan'];a=p['proposed_completion_allowance'];a['used_seconds']=j['new_execution_seconds_charged']-a['execution_baseline_seconds'];a['remaining_seconds']=j['new_execution_seconds_remaining']
n=j['production_focused_plan_20261106'];n['status']=status;n['charged_seconds_this_cycle']+=sum(x['seconds'] for x in owners);n['execution_remaining_seconds']=j['new_execution_seconds_remaining']
n['full_source_preparation'].update(status='INTENTIONALLY_STOPPED_REPETITION_ALL_SAMPLES_PRESERVED',owner=None,stopped_owner=owners[0]['result'],completed_samples=diag['entries_checked'],qualified_full_guidance=False)
n['full_source_preparation']['prior_seconds']+=owners[0]['seconds'];n['full_source_preparation']['remaining_stage_seconds']=9000-n['full_source_preparation']['prior_seconds']
n['structural_method_decision']=dict(status='PENDING_AUTHOR_DIRECTION',recommended='A: qualify actual-target connected GIS structural adaptation in existing no-new-erosion scope',alternative='B: prepare separately measured physical-carving scope',diagnosis=str(out/'READBACK.json'),diagnosis_sha256=sha(out/'READBACK.json'),reuse_guard=str(ev/'production_observed_guard_20261106_r2/READBACK.json'),guard_sha256=sha(ev/'production_observed_guard_20261106_r2/READBACK.json'),required_next_observed_producer='l3_plains_stage_v116',required_observed_flag='require_distinct_observed_units=True',new_cap_requested=False)
j['field_review_pending']=False;j['pending_decision']='Structural GIS adaptation inside current scope (recommended), or prepare new physical-carving scope; source/support approvals remain valid.'
p['status']=status;p['pending_decision']=j['pending_decision'];p['variety_repair']['status']=status;p['next_action']='Resolve concrete method choice at canonical plan3032. Do not restart rigid repeated full placement, Earth-gap work, rejected deformation or unapproved erosion.'
q=out/'QUALIFICATION.json';save(q,dict(status=status,owners=owners,all_owners_stopped=len(j['owners']),sample_count=diag['entries_checked'],repeated_same_orientation_groups=diag['repeated_same_orientation_groups'],excluded_safe_observed_km2=sum(r['safe_observed_outside_pool_context_km2'] for r in diag['banks']),guard_pass=True,accepted_pilot_unchanged=True,remaining_seconds=j['new_execution_seconds_remaining'],layouts_used=82,terrain_attempts_used=5));files.add(q)
assert all(p.is_file() for p in files);rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)];payload=sum(r['bytes'] for r in rows);now=datetime.datetime.now(datetime.timezone.utc).isoformat()
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Prior432cached samples and unchanged inputs; previous inventories; existing-document/ledger rewrites. Fresh snapshots counted.')
for _ in range(8):
 save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes']:break
 inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'];j['new_cycle_payload_bytes']+=inv['new_payload_bytes'];j['new_payload_inventories'].append(str(ip));a['used_new_payload_bytes']=j['new_cycle_payload_bytes']-a['output_baseline_bytes'];assert a['used_new_payload_bytes']<=a['additional_output_bytes'];n['additional_output_remaining_bytes']=a['additional_output_bytes']-a['used_new_payload_bytes'];j['written_utc']=now;p['current_retention_sha256']=sha(ip);p['current_qualification']=str(q);save(lp,j)
ret['new_payload_bytes_since_audit']+=inv['new_payload_bytes'];free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'];ret['current_free_disk_bytes']=free;ret['written_utc']=now;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=inv['new_payload_bytes'],new_file_count=inv['new_file_count'],written_utc=now));save(rp,ret)
pointer=f'**6 November — SOURCE PLACEMENT STOPPED: STRUCTURAL REPETITION DIAGNOSED.** All263owners stopped; never restart recovery2 or repeat its rigid full-grid placement. All1,999samples verified and preserved, including432original samples reused in place.595same-orientation repeated groups; strict dry-tree pool excludes1,206.43km²of supported observations. No scalar terrain, erosion, new layout or terrain attempt. F116 early repeat guard passes exact actual-grid/default checks; it is not a morphology cure. Canonical LP plan3032 presents actual-target structural adaptation (recommended) versus preparing additional physical-carving scope; author direction pending, no new cap request. Six banks/guidance/fitting support/25m/detail/carving/outlet and pilot evidence remain accepted. Earth-gap work stays stopped; rejected deformation remains unadmitted. Balance{j["new_execution_seconds_remaining"]:.3f}s,82/90layouts,5/7attempts; repair25ledger binds exact bytes and all failed attempts. Earlier running pointers are historical.'
for rel in paths:
 path=root/rel;text=path.read_text(encoding='utf-8-sig');assert text.startswith('**6 November — SOURCE PLACEMENT CACHED CONTINUATION: RECOVERY2.');path.write_text(pointer+'\n'+text.split('\n',1)[1],encoding='utf-8')
summary=dict(owners=len(j['owners']),seconds_this_close=sum(x['seconds'] for x in owners),remaining_seconds=j['new_execution_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],remaining_additional_output_bytes=n['additional_output_remaining_bytes'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free)
with (root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md').open('a',encoding='utf-8') as f:f.write('\nClose checkpoint: '+json.dumps(summary)+'.\nWall-clock spent: interactive work not continuously metered.\nCompute and disk consumed: '+str(summary['seconds_this_close'])+' owned seconds; '+str(summary['new_bytes'])+' new bytes, all failures counted.\nFiles added: '+str(summary['new_files'])+' inventoried, audit only; no deletion or50GBtrigger.\nProduct value: actual production repetition caught before terrain fitting; completed source work preserved, false capacity assumption measured, repeat admission repaired and concrete structural alternatives prepared. Terrain repair remains incomplete.\n')
print(json.dumps(summary,indent=2))
