"""Reuse stopped-owner/byte accounting from close_production_observed_20261106.
No file caps, deletion, terrain execution or new accounting system.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
out=ev/'production_connected_readback_20261106';ip=out/'RETENTION.json';assert not ip.exists()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j=read(lp);ret=read(rp)
assert len(j['owners'])==263 and j['candidate_attempts_used']==5 and j['layout_baseline']+j['new_layouts']==82
paths=('prompts/CEAROI_SESSION_PRIMER.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md')
for index,path in enumerate([lp,rp]+[root/p for p in paths]):shutil.copy2(path,out/('before_close_%d_'%index+path.name))
names=['production_connected_adaptation_20261106','production_connected_adaptation_20261106_r2','production_connected_adaptation_20261106_r3','production_connected_readback_20261106','production_connected_view_20261106','production_connected_view_20261106_r2']
works=['_w_pca_20261106','_w_pca_20261106_r2','_w_pca_20261106_r3','_w_pcr_20261106','_w_pcv_20261106','_w_pcv_20261106_r2'];owners=[];files=set()
for name in names:
 p=root/'ChatGPT/world_model/evidence'/f'{name}_owner.result.json';r=read(p);assert r['accounting']['active_processes']==0 and all(Path(x['result'])!=p for x in j['owners'])
 row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']);owners.append(row);j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds']
 for suffix in ('.start.json','.result.json','.lock'):files.add(p.with_name(name+'_owner'+suffix))
for row in j['owners']:assert read(row['result'])['accounting']['active_processes']==0
for name in names+works:files.update(p for p in (ev/name).rglob('*') if p.is_file())
for name in ('production_connected_adaptation_20261106','production_connected_readback_20261106','production_connected_view_20261106','production_connected_view_20261106_r2','close_production_connected_20261106','earth_source_inspection_20261031_v57','earth_source_inspection_20261031_v58'):files.add(s/'_scratch'/(name+'.py'))
for version in (117,118,119):
 files.add(s/f'l3_plains_stage_v{version}.py');files.add(s/f'_s12_patchers/make_plains_stage_v{version}.py')
for version in (57,58):files.add(s/f'_s12_patchers/make_earth_source_inspection_v{version}.py')
files.add(ev/'production_observed_diagnosis_20261106/before_adaptation_approval_ledger.json')
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(r['path']).resolve()) for r in read(path).get('files',[]))
assert not any(str(p.resolve()) in prior for p in files),'Do not charge previous evidence again'
diag=read(out/'READBACK.json');view=ev/'production_connected_view_20261106_r2/visual/READBACK.json';v=read(view)
assert diag['status']=='CONNECTED_PROPOSAL_READBACK_PASS_NOT_TERRAIN' and diag['unsupported_context_cells']==0 and diag['all_saved_guidance_differences_exact']
assert sha(v['plate'])==v['plate_sha256']
accepted=j['profile_repair_review'];assert sha(root/accepted['surface'])==accepted['surface_sha256']
unowned=0.2113445;j['unowned_failed_launch_seconds']+=unowned;j['new_layouts']+=1
status='CONNECTED_GIS_PROPOSAL_PENDING_FIELD_REVIEW';j['status']=status;j['active_owner_report']=None
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
p=j['production_receiving_plan'];a=p['proposed_completion_allowance'];a['used_seconds']=j['new_execution_seconds_charged']-a['execution_baseline_seconds'];a['remaining_seconds']=j['new_execution_seconds_remaining']
n=j['production_focused_plan_20261106'];n['status']=status;used=sum(x['seconds'] for x in owners)+unowned;n['charged_seconds_this_cycle']+=used;n['execution_remaining_seconds']=j['new_execution_seconds_remaining']
assert used<600 and j['new_execution_seconds_remaining']>0
n['structural_method_decision']['first_qualification_used_seconds']=used
n['connected_adaptation']=dict(status=status,producer='l3_plains_stage_v119',proposal=str(ev/'production_connected_adaptation_20261106_r3'),check=str(out/'READBACK.json'),check_sha256=sha(out/'READBACK.json'),view=str(view),plate=v['plate'],plate_sha256=v['plate_sha256'],known_cells=174474,source_links=37945,source_count=6,whole_tributary_replacements=5,unsupported_context_cells=0,scalar_terrain_generated=False,regional_novelty_qualified=False,earth_gap_reconstruction=False,accepted_pilot_unchanged=True,visual_inspection='Inspected full comparison: six reference/arrangement/imagery rows legible; unfitted contacts explicit, slopes displayed from each observed source, not an integrated height surface.')
j['field_review_pending']=True;j['pending_decision']='Review new connected source arrangement/detail only before actual target sampling/fitting; scope A, source selections, fitting support and budgets remain approved.'
p['status']=status;p['pending_decision']=j['pending_decision'];p['variety_repair']['status']=status;p['next_action']='Obtain new-field review of connected arrangement. Then qualify actual25m sampling, continuous height/contact profiles and natural receiving banks before scalar terrain; final recognizable-feature/repetition checks still required. Never restart rigid repeated preparation or Earth-gap work.'
q=out/'QUALIFICATION.json';save(q,dict(status=status,owners=owners,unowned_failed_launch_seconds=unowned,all_owners_stopped=len(j['owners']),readback_pass=True,view_inspected=True,plate=v['plate'],plate_sha256=v['plate_sha256'],accepted_pilot_unchanged=True,remaining_seconds=j['new_execution_seconds_remaining'],layouts_used=83,terrain_attempts_used=5));files.add(q)
assert all(p.is_file() for p in files);rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)];payload=sum(r['bytes'] for r in rows);now=datetime.datetime.now(datetime.timezone.utc).isoformat()
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Previous1999samples, unchanged inputs and prior inventories; existing document/ledger rewrites. All new snapshots, producer versions, failed attempts and render logs counted.')
for _ in range(8):
 save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes']:break
 inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'] and inv['new_payload_bytes']<268435456
j['new_cycle_payload_bytes']+=inv['new_payload_bytes'];j['new_payload_inventories'].append(str(ip));a['used_new_payload_bytes']=j['new_cycle_payload_bytes']-a['output_baseline_bytes'];assert a['used_new_payload_bytes']<=a['additional_output_bytes'];n['additional_output_remaining_bytes']=a['additional_output_bytes']-a['used_new_payload_bytes'];j['written_utc']=now;p['current_retention_sha256']=sha(ip);p['current_qualification']=str(q);save(lp,j)
ret['new_payload_bytes_since_audit']+=inv['new_payload_bytes'];free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'];ret['current_free_disk_bytes']=free;ret['written_utc']=now;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=inv['new_payload_bytes'],new_file_count=inv['new_file_count'],written_utc=now));save(rp,ret)
pointer=f'**7 November — CONNECTED GIS PROPOSAL: NEW FIELD REVIEW PENDING.** Approved scope A continues; no repeated budget/source/support question. F119 uses six observed landscapes and five whole-tributary replacements at the actual physical anchor. Independent readback:174,474known context cells,37,945source links,zero unavailable context; source differences exact. New arrangement/root/attachments differ from preserved prior proposal, but regional novelty is NOT qualified. View: ChatGPT/world_model/evidence/LP_R04_20261025/production_connected_view_20261106_r2/visual/comparison.png (inspected; unfitted joins marked). This is source guidance, not continuous finished terrain. Author review only of this new organization/detail field is pending before building on it. All269owners stopped; no scalar terrain, erosion or new terrain attempt. Accepted carving/outlet/pilot evidence and1999samples preserved; Earth-gap work stays stopped. Balance{j["new_execution_seconds_remaining"]:.3f}s,83/90layouts,5/7terrain attempts; all failures/time/bytes counted. Canonical LP plan and repair25ledger govern; earlier pointers are historical.'
for rel in paths:
 path=root/rel;text=path.read_text(encoding='utf-8-sig');assert text.startswith('**6 November — CONNECTED GIS ADAPTATION AUTHOR APPROVED.');path.write_text(pointer+'\n'+text.split('\n',1)[1],encoding='utf-8')
summary=dict(owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],remaining_additional_output_bytes=n['additional_output_remaining_bytes'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free)
with (root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md').open('a',encoding='utf-8') as f:
 f.write('\n### 7 November — connected source proposal qualification and new-field review\nF119 retained-context compositor passes source/graph readback. Six landscapes, five complete upstream replacements;174,474known context cells(109.04625km²),37,945proposed source links,zero unavailable context andzero Earth infill. Root and allfive attachment identities differ from previous composition; source-scale terrain differences remain exact. This is necessary structural-selection evidence, not final no-copy or regional repetition acceptance. Full target array has not been sampled/fitted. Observed-source proposed receivers are not authored drainage obligations. Earlier376-hole proposal and failed collar/render attempts remain preserved.\n\nInspected comparison: '+v['plate']+'. Shared-scale reference/arrangement/registered-imagery panels show retained terrain, while magenta marks unfitted source contacts. The overview shades each donor from observed slopes independently; it is explicitly not a continuous scalar terrain surface. No seam, natural-bank or physical-drainage pass is inferred. Request only new-field organization/detail sign-off under physical master before building on this field; scope/reference/support approvals stand. After acceptance, qualify actual25m sampling and contact/receiving profile continuity before scalar solve, retaining final geographic/repetition checks. Do not stamp this compound throughout the parent; explicit prior-composition history is required, and assignment diversity alone is insufficient.\n\nClose checkpoint: '+json.dumps(summary)+'.\nWall-clock spent: interactive work not continuously metered. Compute/disk: all six new stopped owners and0.2113445s refused pre-owner launch charged; one delivered layout83/90;5/7terrain attempts unchanged. Files inventoried as audit only; no deletion or50GBtrigger. Product value: removes whole-dry-tree exclusion, qualifies a connected broader-source arrangement and rejects deterministic reuse before terrain; final terrain repair remains incomplete.\n')
print(json.dumps(summary,indent=2))
