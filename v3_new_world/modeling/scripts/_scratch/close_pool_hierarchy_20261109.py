"""Close the pool-merge hierarchy build and solve in the ledger and records.
REUSE CHECK: close_attempt7_water_checks_20261109 accounting conventions; the
saved hierarchy evidence and both owner records (the stopped first run and
the completed r2). Preserve all owners, counters and prior fields; no cap or
attempt amendment. Work-record append is binary with LF; the plan file's
CRLF count stays 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'pool_hierarchy_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==309 and j['status']=='UNIT1_ATTEMPT7_ACCEPTED_WINDOW_CHECKS_COMPLETE_CONTINUATION_OPEN'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
evd=root/'ChatGPT/world_model/evidence'
# The completed r2 owner run.
p=evd/'receiving_fit_pool_hierarchy_20261109_owner_r2.result.json';r=read(p);start=read(p.with_name('receiving_fit_pool_hierarchy_20261109_owner_r2.start.json'))
assert r['accounting']['active_processes']==0 and r['state']=='WORKER_EXITED' and r['exit_code']==0 and all(Path(x['result'])!=p for x in j['owners'])
row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'])
j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds']
for suffix in ('.start.json','.result.json','.lock'):
 q=evd/('receiving_fit_pool_hierarchy_20261109_owner_r2'+suffix)
 if q.exists():files.add(q)
for key in ('work','out'):files.update(q for q in Path(start[key]).rglob('*') if q.is_file())
# The stopped first run (no result record; the supervisor was terminated) and
# the 1 s argparse launch refusal: both charged as unowned/stopped seconds.
stopnote=read(evd/'receiving_fit_pool_hierarchy_20261109_owner.stopped.json')
stopped=float(stopnote['elapsed_seconds_charged']);failed=1.0
j['unowned_failed_launch_seconds']=j.get('unowned_failed_launch_seconds',0.0)+stopped+failed
j.setdefault('stopped_run_notes',[]).append(dict(date='2026-11-09',stem='receiving_fit_pool_hierarchy_20261109_owner',seconds_charged=stopped,launch_refusal_seconds_charged=failed,note='First pool-hierarchy run stopped by the integrator after 19 minutes without progress (exponential sibling-exchange recursion); repaired and rerun as r2. The preceding argparse refusal (work/out pre-created) is charged at 1 s. No worker survived the stop; no result record exists.'))
for suffix in ('.start.json','.lock','.stopped.json'):
 q=evd/('receiving_fit_pool_hierarchy_20261109_owner'+suffix)
 if q.exists():files.add(q)
for rr in j['owners']:assert read(rr['result'])['accounting']['active_processes']==0
for d in (ev/'_w_rfph_20261109',ev/'receiving_fit_pool_hierarchy_20261109'):
 files.update(q for q in d.rglob('*') if q.is_file())
files.update([s/'_scratch/receiving_fit_pool_hierarchy_20261109.py',s/'_scratch/close_pool_hierarchy_20261109.py'])
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
assert not any(str(p2.resolve()) in prior for p2 in files)
rb=read(ev/'receiving_fit_pool_hierarchy_20261109/READBACK.json')
assert rb['status']=='POOL_HIERARCHY_SOLVED_WINDOW_CLASSIFICATION_COMPLETE_NOT_ACCEPTANCE'
used=float(r['elapsed_seconds'])+stopped+failed;now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='UNIT1_POOL_HIERARCHY_COMPLETE_CONTINUATION_OPEN'
j['status']=status;j['active_owner_report']=None;j['field_review_pending']=False;j['pending_decision']=None
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp=j['production_focused_plan_20261106'];fp['status']=status;fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2)
cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2)
al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
ca=fp['connected_adaptation'];rc=ca['receiving_correction'];ca['status']=status;rc['status']=status
rj=rc['receiving_join_20261108'];rj['status']='RECEIVING_JOIN_ATTEMPT7_ACCEPTED_HIERARCHY_COMPLETE'
rj['pool_hierarchy_20261109']=dict(
 readback=str(ev/'receiving_fit_pool_hierarchy_20261109/READBACK.json'),
 components_solved=72,components_budget_open=[57],total_nodes=rb['total_nodes'],leaves=290,
 classes=rb['hierarchy_classes'],combined_window_classes=rb['combined_window_classes'],
 added_perennial_mean_wet_area_m2=round(rb['added_perennial_mean_wet_area_m2'],1),
 course_pool_classes_counts=dict(seasonal=24,perennial_spilling=20,solver_budget_exceeded=1),
 stage_connectivity='every hierarchy node verified one connected part at all represented stages; per-component capacity identity held against the recorded depression capacity',
 wet_start_bias='merged-regime years hold below-saddle storage full, so perennial standing is an upper bound; 12 of the 13 perennial-closed systems have net-evaporative catchments and read as evaporation-limited closed pool systems',
 component_57='660 cells, 34 leaves, merge depth 21, net-evaporative catchment (-264,824 m3/yr): exceeded the 60,000 kernel-call composition budget; hierarchy verified and saved, water classification open')
rj['drainage_disposition_addendum_20261109']='With the pool-merge hierarchy built and solved, the window classification completes: 281 seasonal, 169 perennial-spilling, 13 perennial-closed, 0 dry, 1 open (component 57, budget-bounded). The 13 perennial-closed systems revise the earlier zero-closed-perennial line, which covered only the single-pool components; under the declared wet-start merged approximation their perennial standing is an upper bound and all but one have net-evaporative catchments. Disposition evidence only; pond, lake and drainage ACCEPTANCE stay with the author and the scientific gates.'
j['written_utc']=now
q=out/'QUALIFICATION.json';save(q,dict(status=status,owner_row=row,stopped_seconds=stopped,failed_launch_seconds=failed,all_owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],layouts_used=91,terrain_attempts_used=7,hierarchy_classes=rb['hierarchy_classes'],combined_window_classes=rb['combined_window_classes'],new_author_decision=None));files.add(q)
rows=[dict(path=str(p2),bytes=p2.stat().st_size,sha256=sha(p2)) for p2 in sorted(files)];payload=sum(x['bytes'] for x in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; new snapshots, scripts, owner reports, hierarchy evidence and work logs counted.')
for _ in range(8):
 save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes']:break
 inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes']
j['new_cycle_payload_bytes']+=inv['new_payload_bytes'];j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']=cl['new_output_bytes_this_cycle']+inv['new_payload_bytes']
cl['new_output_bytes_remaining']=cl['new_output_bytes_remaining']-inv['new_payload_bytes']
al['new_output_bytes_remaining_at_record']=al['new_output_bytes_remaining_at_record']-inv['new_payload_bytes']
save(lp,j)
free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes']
ret['new_payload_bytes_since_audit']+=inv['new_payload_bytes'];ret['current_free_disk_bytes']=free;ret['written_utc']=now
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=inv['new_payload_bytes'],new_file_count=inv['new_file_count'],written_utc=now))
save(rp,ret)
pointer=f'**9 November (later) – POOL-MERGE HIERARCHY BUILT, VERIFIED AND SOLVED.** On the author’s "Yes, hierarchy": the 73 multi-part-stage depressions each got a merge tree by rising-level union-find flooding (507 nodes, 290 leaves), every node verified one connected pool at all represented stages with its own baselined stage-storage slab (capacity identity held per component), and water was re-solved bottom-up by composing ONLY the qualified transient kernel (fill-spill-merge; 62,421 kernel calls). Window classification completes: 281 seasonal, 169 perennial-spilling, 13 perennial-closed (wet-start upper bound; 12 have net-evaporative catchments), 0 dry, 1 open (component 57: 34 leaves, depth 21, net-evaporative; budget-bounded, hierarchy saved). First run stopped for an exponential-recursion defect and repaired (charged). Charges this close: {used:.2f} s ({r["elapsed_seconds"]:.2f} owned + {stopped+failed:.2f} stopped/refused); {j["new_execution_seconds_remaining"]:.2f} s remain; attempts 7/14, layouts 91/101. NOT pond/lake/drainage acceptance. Evidence: LP_R04_20261025/receiving_fit_pool_hierarchy_20261109.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (later) – pool-merge hierarchy built, verified and solved for the 73 multi-part-stage depressions
On the author’s "Yes, hierarchy" (2026-11-09), each of the 73 components received a merge tree built by rising-level union-find flooding inside the component mask: 507 nodes (290 leaves, 217 internal merges), each node a stage-storage slab baselined at its formation level over its subtree region, explicitly verified as ONE connected part at every represented stage, with the per-component capacity identity (sum of slabs equals the recorded depression capacity) held on all 73. Saddle widths were measured from saddle-level contact cells; raw-routing terminals map onto the leaves (no reassignments were needed). This is exactly the verified hierarchy the qualified transient kernel names as its missing precondition.

Water was then re-solved bottom-up with the same approved frozen forcing, composing ONLY the qualified transient level-pool kernel per node (fill-spill-merge): leaves spill at their saddles into sibling subtrees with per-input result caching; two simultaneously spilling children engage the merged regime, where below-saddle storage is held full (wet-start) with the children refill deducted from positive inflow phases and the merged pool solved on the parent slab. 62,421 kernel calls, 15-year periodicity, no stage-coverage refusals, no partial-refill fallbacks. Results for the 73: 57 perennial-spilling, 13 perennial-closed, 2 seasonal, 1 budget-bounded. The completed window classification over all 464 components: 281 seasonal, 169 perennial-spilling, 13 perennial-closed, 0 dry, 1 open; added perennial mean wet area 1.528 km2 (these multi-pit systems hold 10.64 of the window’s 12.03 M m3 capacity). The 13 perennial-closed systems revise the earlier zero-closed-perennial disposition line, which covered only the single-pool components; the wet-start approximation can only overstate persistence, and 12 of the 13 have net-evaporative catchments, so they read as evaporation-limited closed pool systems pending the open outlet/loss calibration. Of the 45 course-touching components: 24 seasonal, 20 perennial-spilling, 1 open. Component 57 (660 cells, 34 leaves, merge depth 21, net-evaporative catchment at -264,824 m3/yr) exceeded the 60,000 kernel-call composition budget; its verified hierarchy is saved and its water classification stays open.

Process record: the first solver run was stopped by the integrator after 19 minutes without progress (the sibling-exchange composition re-solved whole child subtrees each iteration, exponential in merge-tree depth); it is charged in full (1,138.62 s plus a 1 s launch refusal) and documented beside its start record. The repaired solver (caching, eager merged detection, per-component progress logging, call budget) completed in 866.81 s owned. No terrain attempt, layout, installation, Earth-gap reconstruction or temporary-course work; all accepted artifacts remain hash-exact; attempts stay 7/14, layouts 91/101. Hierarchy and disposition evidence only: pond, lake and drainage acceptance stay with the author and the scientific gates.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
