"""Administrative ledger/retention reconciliation only; no terrain execution."""
from pathlib import Path
import json, hashlib, datetime, shutil
r=Path(__file__).resolve().parents[4]; ev=r/'ChatGPT/world_model/evidence'; e=ev/'LP_R04_20261025'; s=r/'v3_new_world/modeling/scripts'
lp=e/'repair25_approved_cycle_20261101.json'; l=json.loads(lp.read_text(encoding='utf-8-sig'))
name='holistic_catchment_scope_review_20261102'; rp=ev/(name+'_owner.result.json'); x=json.loads(rp.read_text(encoding='utf-8-sig')); assert x['exit_code']==0 and x['accounting']['active_processes']==0
if str(rp) not in [v['result'] for v in l['owners']]:
 l['owners'].append(dict(result=str(rp),seconds=x['elapsed_seconds'],state=x['state'],active_processes=0,peak_memory_bytes=x['accounting']['reported_peak_job_memory_bytes']))
 l['new_owned_seconds']+=x['elapsed_seconds']; l['new_execution_seconds_charged']+=x['elapsed_seconds']
if not l.get('capture_prelaunch_refusal_accounted'):
 l['unowned_failed_launch_seconds']+=.3631932; l['new_execution_seconds_charged']+=.3631932
 l['capture_prelaunch_refusal_accounted']={'seconds':.3631932,'reason':'Existing historical work directory; refused before worker; preserved'}
plate=json.loads((e/name/'visual/READBACK.json').read_text(encoding='utf-8-sig'))
if not l.get('fine_catchment_scope_review'): l['new_layouts']+=1
l['fine_catchment_scope_review']={'status':'AUTHOR_DECISION_PENDING','plate':plate['plates'][0],'recommended_area_km2':200.010522089225,'support_sha256':plate['support_sha256'],'surface_sha256':plate['source_surface_sha256'],'mask_adopted':False,'terrain_accepted':False}
l['active_owner_report']=None; l['status']='FINE_CATCHMENT_SCOPE_DECISION_PENDING'
l['pending_decision']='Use complete 200.01 km2 fine catchment for physical pilot, or plan external upstream support for original area; no budget increase proposed.'
l['new_execution_seconds_remaining']=l['new_owned_seconds_cap']-l['new_execution_seconds_charged']
h=l['holistic_proposal']; h['used_seconds']=l['new_execution_seconds_charged']-h['execution_baseline_seconds']; h['remaining_reserved_seconds']=h['reserved_existing_seconds']-h['used_seconds']
names=['holistic_capture_paths_20261102','holistic_abandon_isolation_20261102','holistic_local_port_fit_20261102','holistic_local_port_fit_20261102_r2','holistic_guarded_port_fit_20261102','holistic_guarded_port_readback_20261102','holistic_guarded_morphology_20261102','holistic_guarded_morphology_20261102_r2','holistic_receiving_relief_20261102','holistic_sparse_profile_20261102','holistic_sparse_profile_20261102_r2','holistic_sparse_profile_readback_20261102','holistic_sparse_local_20261102','holistic_sparse_capture_20261102','holistic_sparse_capture_20261102_r2','holistic_sparse_capture_readback_20261102','holistic_fine_catchment_audit_20261102','holistic_external_fraction_20261102',name]
paths={Path(__file__).resolve()}; starts=[]
for n in names:
 start=json.loads((ev/(n+'_owner.start.json')).read_text(encoding='utf-8-sig')); starts.append(start['written_utc'])
 result=json.loads((ev/(n+'_owner.result.json')).read_text(encoding='utf-8-sig')); assert result['accounting']['active_processes']==0
 paths.update(ev.glob(n+'_owner.*'))
 for key in ['work','out']: paths.update(p for p in Path(start[key]).rglob('*') if p.is_file())
 p=s/'_scratch'/(n+'.py')
 if p.exists(): paths.add(p)
for v in [89,90,91]: paths.update([s/f'l3_plains_stage_v{v}.py',s/f'_s12_patchers/make_plains_stage_v{v}.py'])
paths.update([s/'l3_drainage_integrity_v10.py',s/'_s12_patchers/make_drainage_integrity_v10.py',s/'_scratch/earth_source_inspection_20261031_v36.py',s/'_s12_patchers/make_earth_source_inspection_v36.py'])
regp=r/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'; reg=json.loads(regp.read_text(encoding='utf-8-sig')); prev=set()
for rec in reg['reconciled_run_records']:
 inv=json.loads(Path(rec['inventory']).read_text(encoding='utf-8-sig')); prev.update(str(Path(f['path'])).lower() for f in inv['files'])
paths={p for p in paths if str(p).lower() not in prev}
now=datetime.datetime.now(datetime.timezone.utc).isoformat(); invp=e/name/'RETENTION_OUTPUTS.json'
paths.discard(e/name/'RETENTION.json')
paths.discard(invp)
if str(invp) not in [a['inventory'] for a in reg['reconciled_run_records']]:
 files=[dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(paths)]
 inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=files,listed_payload_bytes=sum(v['bytes'] for v in files),listed_file_count=len(files),self_accounting='Own payload added once in registry; existing-document rewrites excluded')
 invp.write_text(json.dumps(inv,indent=2)+'\n',encoding='utf-8'); total=inv['listed_payload_bytes']+invp.stat().st_size
 reg['reconciled_run_records'].append(dict(inventory=str(invp),sha256=hashlib.sha256(invp.read_bytes()).hexdigest(),new_payload_bytes=total,new_file_count=len(files)+1,written_utc=now))
 reg['new_payload_bytes_since_audit']+=total; l['new_cycle_payload_bytes']+=total
 key=next(k for k,v in l.items() if isinstance(v,list) and v and isinstance(v[0],str) and 'RETENTION' in str(v[-1])); l[key].append(str(invp))
reg['current_free_disk_bytes']=shutil.disk_usage(r).free; reg['written_utc']=now; l['written_utc']=now
regp.write_text(json.dumps(reg,indent=2,ensure_ascii=False)+'\n',encoding='utf-8'); lp.write_text(json.dumps(l,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps(dict(charged=l['new_execution_seconds_charged'],remaining=l['new_execution_seconds_remaining'],holistic_remaining=h['remaining_reserved_seconds'],layouts=l['layout_baseline']+l['new_layouts'],batch=reg['reconciled_run_records'][-1],shared_bytes=reg['new_payload_bytes_since_audit'],cycle_bytes=l['new_cycle_payload_bytes'],free=reg['current_free_disk_bytes'],first_start=min(starts)),indent=2))
