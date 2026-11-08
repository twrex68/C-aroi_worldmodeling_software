"""Reuse close_production_connected_fit stopped-owner/byte reconciliation.
REUSE CHECK: the existing repair25 ledger and retention inventory format,
owner-v3 completion records, and the prior close helper. No new accounting
system, credits, file-count limit, deleted evidence or terrain attempt.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';s=root/'v3_new_world/modeling/scripts'
out=ev/'production_receiving_arrangement_readback_20261107';ip=out/'RETENTION.json';assert not ip.exists()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j=read(lp);ret=read(rp)
assert len(j['owners'])==277 and j['candidate_attempts_used']==6 and j['layout_baseline']+j['new_layouts']==84
paths=('prompts/CEAROI_SESSION_PRIMER.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md')
for index,path in enumerate([lp,rp]+[root/p for p in paths]):shutil.copy2(path,out/('before_close_%d_'%index+path.name))
names=['production_course_constraints_20261107','production_course_constraints_20261107_r2','production_receiving_course_support_20261107','production_receiving_course_overlap_20261107','production_receiving_arrangement_20261107','production_receiving_arrangement_readback_20261107','production_receiving_arrangement_view_20261107']
owners=[];files=set()
for name in names:
 p=root/'ChatGPT/world_model/evidence'/f'{name}_owner.result.json';r=read(p);start=read(p.with_name(name+'_owner.start.json'))
 assert r['accounting']['active_processes']==0 and all(Path(x['result'])!=p for x in j['owners'])
 row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']);owners.append(row);j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds']
 for suffix in ('.start.json','.result.json','.lock'):files.add(p.with_name(name+'_owner'+suffix))
 for key in ('work','out'):files.update(q for q in Path(start[key]).rglob('*') if q.is_file())
 files.add(s/'_scratch'/(name+'.py'))
for row in j['owners']:assert read(row['result'])['accounting']['active_processes']==0
for name in ('l3_plains_stage_v121.py','l3_plains_stage_v122.py','_s12_patchers/make_plains_stage_v121.py','_s12_patchers/make_plains_stage_v122.py','_s12_patchers/make_earth_source_inspection_v61.py','_scratch/earth_source_inspection_20261031_v61.py','_scratch/close_production_receiving_arrangement_20261107.py'):files.add(s/name)
files.add(ev/'production_connected_fit_readback_resume_20261107/before_detail_acceptance_ledger.json')
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(r['path']).resolve()) for r in read(path).get('files',[]))
assert not any(str(p.resolve()) in prior for p in files)
viewpath=ev/'production_receiving_arrangement_view_20261107/visual/READBACK.json';view=read(viewpath);assert sha(view['plate'])==view['plate_sha256']
checkpath=out/'READBACK.json';check=read(checkpath);assert check['receiving']['upstream_course_overlaps']==0 and check['unsupported_context_cells']==0
accepted=j['profile_repair_review'];assert sha(root/accepted['surface'])==accepted['surface_sha256']
n=j['production_focused_plan_20261106'];c=n['connected_adaptation'];assert c['fitted_detail_review']['approved']
assert sha(ev/'production_connected_fit_20261107/fitted.npz')=='8c7a77ce12e51c8995958afd32b0eee9d9dfc25fd5bd066cf42e795e3279301d'
status='RECEIVING_AWARE_ARRANGEMENT_REVIEW_PENDING';j['status']=status;j['active_owner_report']=None;j['new_layouts']+=1
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
p=j['production_receiving_plan'];a=p['proposed_completion_allowance'];a['used_seconds']=j['new_execution_seconds_charged']-a['execution_baseline_seconds'];a['remaining_seconds']=j['new_execution_seconds_remaining']
used=sum(x['seconds'] for x in owners);n['status']=status;n['charged_seconds_this_cycle']+=used;n['execution_remaining_seconds']=j['new_execution_seconds_remaining'];c['status']=status
c['receiving_correction']=dict(status=status,producer='l3_plains_stage_v122',proposal=str(ev/'production_receiving_arrangement_20261107'),check=str(checkpath),check_sha256=sha(checkpath),prior_overlap_cells=27,prior_first_overlap_distance_m=60.35533905932738,corrected_upstream_receiving_overlaps=0,known_receiving_nodes=394,known_context_cells=211606,terrain_attempts_added=0,accepted_fit_unchanged=True,earth_gap_reconstruction=False,complete_receiving_banks_qualified=False,regional_novelty_qualified=False,review=dict(approved=False,plate=view['plate'],plate_sha256=view['plate_sha256'],inspected=True,basis='Physical master new-field visual review',scope='New receiving-aware connected source arrangement only; not scalar terrain, full banks, drainage or final novelty.'))
j['field_review_pending']=True;j['pending_decision']='New receiving-aware arrangement field review only. Prior fitted detail, sources, support, carving/outlet and budgets remain approved.'
p['status']=status;p['pending_decision']=j['pending_decision'];p['variety_repair']['status']=status
p['next_action']='After the new arrangement field review, qualify actual-grid source sampling and compatible longitudinal/bank guidance before the one remaining terrain retry. Known 11.44 km receiving course stops at unavailable Earth observations; adapt to Cearoi receiving terrain, do not reconstruct Earth gaps or treat this source route as authored. No blanket fill, fixed coarse perimeter, new erosion or repetition pass inferred.'
q=out/'QUALIFICATION.json';save(q,dict(status=status,owners=owners,all_owners_stopped=len(j['owners']),view_inspected=True,plate=view['plate'],plate_sha256=view['plate_sha256'],accepted_fit_and_pilot_unchanged=True,remaining_seconds=j['new_execution_seconds_remaining'],layouts_used=85,terrain_attempts_used=6));files.add(q)
assert all(p.is_file() for p in files)
rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)];payload=sum(r['bytes'] for r in rows);now=datetime.datetime.now(datetime.timezone.utc).isoformat()
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and document/ledger rewrites; new snapshots, failures, proof arrays, proposal and plot counted.')
for _ in range(8):
 save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes']:break
 inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'];j['new_cycle_payload_bytes']+=inv['new_payload_bytes'];j['new_payload_inventories'].append(str(ip))
a['used_new_payload_bytes']=j['new_cycle_payload_bytes']-a['output_baseline_bytes'];assert a['used_new_payload_bytes']<=a['additional_output_bytes'];n['additional_output_remaining_bytes']=a['additional_output_bytes']-a['used_new_payload_bytes'];j['written_utc']=now;p['current_retention_sha256']=sha(ip);p['current_qualification']=str(q);save(lp,j)
ret['new_payload_bytes_since_audit']+=inv['new_payload_bytes'];free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'];ret['current_free_disk_bytes']=free;ret['written_utc']=now;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=inv['new_payload_bytes'],new_file_count=inv['new_file_count'],written_utc=now));save(rp,ret)
pointer=f'**7 November — RECEIVING-AWARE ARRANGEMENT REVIEW PENDING.** Prior fitted detail remains AUTHOR ACCEPTED. Correction qualification found27upstream/source-receiving overlaps; F122 opt-in checks the known receiving course and prevents those collisions, with exact default replay. New six-source arrangement has211,606observed cells,zero source infill/unsupported context andzero receiving/upstream overlaps; independent saved readback passes. New view: ChatGPT/world_model/evidence/LP_R04_20261025/production_receiving_arrangement_view_20261107/visual/comparison.png. Review covers new source organization only; actual sampling, profiles/banks, drainage and final recognizable repetition remain open. Source course is adaptable guidance, not authored river geography; stop at missing Earth observations, no Earth-gap reconstruction. Accepted fit/pilot/carving/outlet unchanged; no new terrain/erosion. All{len(j["owners"])}owners stopped; balance{j["new_execution_seconds_remaining"]:.3f}s,85/90layouts,6/7attempts. One terrain retry remains; no cap increase needed. Canonical plan/repair25ledger govern; earlier statuses historical.'
for rel in paths:
 path=root/rel;t=path.read_text(encoding='utf-8-sig');assert t.startswith('**7 November — FITTED DETAIL AUTHOR ACCEPTED;');path.write_text(pointer+'\n'+t.split('\n',1)[1],encoding='utf-8')
summary=dict(owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],remaining_additional_output_bytes=n['additional_output_remaining_bytes'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free)
with (root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md').open('a',encoding='utf-8') as f:
 f.write('\n### 7 November — receiving-aware correction checkpoint\nThe accepted fitted field is preserved and its detail approval remains active. F121 maps every source tree node to the actual grid. Its numerical witness is not a terrain repair: 4,857 almost-flat links and 4,131 lower surrounding contacts block adoption. The original failed witness call is retained, with the corrected partial-forest call separately recorded.\n\nReceiving diagnosis found27upstream proposal cells on the root source downstream course, beginning60.36m below the physical cut. Appending that Earth course to the old upstream graph would cycle. This does NOT establish an authored river violation or require exact Earth route preservation. It reveals the compositor ignored receiving-side compatibility. F122 adds an opt-in receiving-context check to the same branch search, using known observed source context and no reconstruction. Default arrangement/graph and prior context arrays replay exactly. It rejects373incompatible candidates and produces six connected source units withzero receiving/upstream overlap. Its one-cell stencil is engineering support, not natural bank width.\n\nIndependent saved readback verifies all source derivatives, masks, retained source nodes, removed-branch exclusion and physical anchor registration. New context211,606cells (132.25375km² on the source metric),37,787upstream links,394known receiving-course nodes/11.44km. No missing Earth data infilled. The course ends at unavailable derivative support; do not turn that endpoint into an approved exit. Complete actual banks, onward Cëaroi receiving terrain, target sampling, longitudinal fit, drainage and final regional no-copy remain open. No new scalar terrain or erosion has run; final retry stays unused.\n\nInspected new comparison: '+view['plate']+'. It clearly distinguishes per-source guidance from continuous fitted terrain, marks unfitted joins and the proposed receiving course, and compares all six sources with registered imagery. Source organization survives, but large retained source structures are still recognizable; do not report novelty acceptance. New arrangement visual review under physical master precedes building on this changed field. Existing source/fitted-detail/support/resource approvals remain valid.\n\nClose checkpoint: '+json.dumps(summary)+'.\nWall-clock interactive time not continuously metered. All seven new owners, including the original failed witness, charged; no deletions, file-count stop or50GBaudit trigger. One layout delivered (85/90), attempts6/7unchanged. Product value: removes a production-relevant upstream/receiving topology conflict before the last terrain retry; terrain correction remains unfinished.\n')
print(json.dumps(summary,indent=2))
