"""Close the audit incorporation: TA-014 reconciliation and the connected
cascade disposition (audit task 1) in the ledger and records.
REUSE CHECK: close_pool_hierarchy_20261109 accounting conventions; the
reconciliation record, the four cascade owner receipts (r1 success with a
defective graph, r2 failure, r3 corrected, r4 with component 57 solved) and
the r3 readback. Preserve all owners, counters and prior fields; no cap or
attempt amendment. Work-record append is binary with LF; the plan file's
CRLF count stays 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';evd=root/'ChatGPT/world_model/evidence'
out=ev/'cascade_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==329 and j['status']=='UNIT1_POOL_HIERARCHY_COMPLETE_CONTINUATION_OPEN'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
stems=['receiving_cascade_disposition_20261109_owner','receiving_cascade_disposition_20261109_owner_r2','receiving_cascade_disposition_20261109_owner_r3','receiving_cascade_disposition_20261109_owner_r4']
owners=[];used=0.
for stem in stems:
 p=evd/(stem+'.result.json');r=read(p);start=read(p.with_name(stem+'.start.json'))
 assert r['accounting']['active_processes']==0 and all(Path(x['result'])!=p for x in j['owners'])
 row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'])
 owners.append(row);j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds'];used+=r['elapsed_seconds']
 for suffix in ('.start.json','.result.json','.lock'):
  q=p.with_name(stem+suffix)
  if q.exists():files.add(q)
 for key in ('work','out'):
  if Path(start[key]).is_dir():files.update(q for q in Path(start[key]).rglob('*') if q.is_file())
for row in j['owners']:assert read(row['result'])['accounting']['active_processes']==0
for d in (ev/'allowance_reconciliation_20261109',ev/'receiving_cascade_disposition_20261109',ev/'receiving_cascade_disposition_20261109_r2',ev/'receiving_cascade_disposition_20261109_r3',ev/'_w_rcd_20261109',ev/'_w_rcd2_20261109',ev/'_w_rcd3_20261109',ev/'_w_rcd4_20261109'):
 files.update(q for q in d.rglob('*') if q.is_file())
files.update([s/'_scratch/reconcile_allowance_retention_20261109.py',s/'_scratch/receiving_cascade_disposition_20261109.py',s/'_scratch/receiving_cascade_disposition_20261109_r2.py',s/'_scratch/receiving_cascade_disposition_20261109_r3.py',s/'_scratch/close_cascade_disposition_20261109.py'])
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
files={p for p in files if str(p.resolve()) not in prior}
rb=read(ev/'receiving_cascade_disposition_20261109_r3/READBACK.json')
assert rb['status']=='CONNECTED_CASCADE_DISPOSITION_R3_NOT_ACCEPTANCE' and rb['unresolved']==[] and rb['cyclic']==[] and rb['no_exit']==[]
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='UNIT1_CASCADE_DISPOSITION_COMPLETE_CONTINUATION_OPEN'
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
rj=rc['receiving_join_20261108'];rj['status']='RECEIVING_JOIN_CASCADE_DISPOSITION_COMPLETE'
rj['cascade_disposition_20261109']=dict(
 readback=str(ev/'receiving_cascade_disposition_20261109_r3/READBACK.json'),
 classes_after_cascade=rb['classes_after_cascade'],unresolved=[],cyclic=[],
 fixtures='two-pool cascade and split-flow residuals below 1.5e-9 m3 through the same solve and delivery functions',
 flood_validation='boundary-and-unowned-seeded priority flood reproduces the saved spill-depth field exactly (max abs 0.0) on all 9,725 labeled cells',
 system_balance=dict(solved_in_m3=rb['solved_system_in_m3'],solved_out_m3=rb['solved_system_out_m3'],residual_m3=rb['solved_system_residual_m3']),
 exits=dict(edge_direct_m3=rb['edge_direct_annual_m3'],unowned_footprint_m3=rb['unowned_outflow_annual_m3']),
 component_57='solved in 190 kernel calls once the cascade delivers its 6.18 M m3/yr upstream water (immediate merged regime); perennial-spilling, passing 5.91 M m3/yr into component 70',
 defect_record='r1 derived exits from raw-receiver terminals of sill rim cells and dropped the overflow of 156 locally-inward-draining sills, and double-signed unmet evaporative demand in the system report; r2 crashed on an UNOWNED adjacency key; both retained as records, superseded by r3',
 external_obligations=rb['external_obligations'])
rj['audit_incorporation_20261109']=dict(
 audit='ChatGPT/terrain_progress_audit_20261109/REPORT.md',
 ta_014='RECONCILED: 19 omitted post-approval receipts appended (seconds already charged), the replacement allowance clock declared authoritative, and the swap-null and receiving-join payload batches inventoried into retention (see allowance_reconciliation_20261109)',
 ta_015='Window-locally closed: disposition wording aligned, the 73 multi-part components solved through the verified hierarchy, and per-component outflow now propagated exactly once through the flood-validated spill graph; external inflow and onward receiving identity remain explicit admission failures',
 next='audit task 2: the supported production slice (typed profile, opt-in producer route through the existing F126 kernel, lifecycle and recovery proofs)')
j['written_utc']=now
q=out/'QUALIFICATION.json';save(q,dict(status=status,owner_rows=owners,all_owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],replacement_remaining_seconds=cl['owned_seconds_remaining'],layouts_used=91,terrain_attempts_used=7,classes_after_cascade=rb['classes_after_cascade'],new_author_decision=None));files.add(q)
rows=[dict(path=str(p2),bytes=p2.stat().st_size,sha256=sha(p2)) for p2 in sorted(files)];payload=sum(x['bytes'] for x in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; new snapshots, scripts, owner reports, reconciliation and cascade evidence counted; the two batch reconciliation inventories were booked by the reconciliation step.')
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
pointer=f'**9 November (evening) – AUDIT INCORPORATED: ALLOWANCE RECONCILED, CONNECTED CASCADE DISPOSITION COMPLETE.** The 9 Nov recurring audit (terrain_progress_audit_20261109) was analyzed and acted on. TA-014: the 19 omitted post-approval receipts are appended (seconds already charged), the replacement allowance clock is declared authoritative ({cl["owned_seconds_remaining"]:.2f} s remaining; the old cumulative counter is marked legacy), and the swap-null/receiving-join payload batches are inventoried into retention (12.96 GB since-audit total). TA-015 and audit task 1: on the immutable r5 surface a boundary-seeded priority flood (reproducing the saved spill depths exactly) gives every depression its spill destination; per-component overflow propagates exactly once in topological order through the qualified kernel and verified hierarchies. ALL 464 components classified: 228 seasonal, 228 perennial-spilling, 8 perennial-closed, 0 dry, 0 unresolved; system residual 1.7e-5 m3 on 265.7 M m3; component 57 solved (190 calls) once its 6.18 M m3/yr upstream water arrives, passing 5.91 M m3/yr onward. 7.43 M m3/yr exits into the UNOWNED downstream footprint and 0.87 M across the window border: the onward receiving continuation and external inflow stay explicit admission obligations, NOT solved. r1/r2 cascade defects (dropped inward-sill overflow; unmet-demand sign; adjacency key) recorded and superseded. Charges {used:.2f} s owned across four runs; attempts 7/14, layouts 91/101. NOT pond/lake/drainage acceptance. Next: audit task 2, the supported production slice. Evidence: LP_R04_20261025/receiving_cascade_disposition_20261109_r3, .../allowance_reconciliation_20261109.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=used,replacement_remaining=cl['owned_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (evening) – recurring-audit incorporation: allowance reconciled, connected cascade disposition complete
The 9 November recurring audit (ChatGPT/terrain_progress_audit_20261109/REPORT.md) was analyzed against the state after the pool-merge hierarchy. Findings already moved by that work (the empty hierarchy directory, the 73 unsolved components) are recorded as such; the actionable findings were TA-014 (diverged allowance/retention bookkeeping), TA-015 (water disposition stronger than its connected evidence) and its task 1 (a mass-balanced connected-window disposition on the fixed r5 surface).

TA-014: the 19 post-approval owner receipts omitted from the owners list (16 receiving-join, 3 swap-null; 722.97 s, already charged in the 8-9 Nov close records) are appended as reconciled rows; the replacement allowance close record is declared the authoritative execution clock, with the receipt-derived remainder agreeing to 8 ms; the legacy top-level counter is marked as such; and the swap-null (2,614,483,628 bytes) and receiving-join (58,438,755 bytes) payload batches, whose bytes the replacement clock already carried, are inventoried into retention reconciliation, bringing the since-audit creation total to 12.96 GB, consistent with the audit’s indicated subtotal. The drainage-disposition wording is aligned per TA-015: the per-pool statements were local model interpretations, and the earlier "not fitting defects" phrasing was stronger than the evidence permits.

Audit task 1, executed on the immutable r5 surface with two-pool cascade and split-flow fixtures proven first (residuals below 1.5e-9 m3): a boundary-and-unowned-seeded priority flood reproduces the saved spill-depth field EXACTLY (maximum absolute difference 0.0 on all 9,725 below-spill cells), and its parent chains give every depression a single validated spill destination; r1’s raw-receiver exit derivation had silently dropped the overflow of 156 locally-inward-draining sills and double-signed unmet evaporative demand, and r2 crashed on an adjacency key: both are retained as records and superseded. In the r3 cascade, per-component overflow propagates exactly once in topological order (no cycles), each receiving component re-solved through the qualified kernel or its verified pool-merge hierarchy with upstream water delivered at its landing leaf. Every one of the 464 components is now classified: 228 seasonal, 228 perennial-spilling, 8 perennial-closed, 0 dry, 0 unresolved; the solved-system balance closes to 1.7e-5 m3 on 265.7 M m3. Component 57, budget-bounded under local forcing, solves in 190 kernel calls once the cascade delivers its 6.18 M m3/yr of upstream water (immediate merged regime; perennial-spilling, passing 5.91 M m3/yr into component 70). Exits: 7.43 M m3/yr leaves through the UNOWNED unfitted downstream footprint and 0.87 M m3/yr across the window border. Explicit admission obligations, stated rather than zero-filled: inflow from outside the window (the authored course carries real upstream water of unestablished magnitude), the onward receiving identity beyond the open footprint end, and the unowned-footprint receiving support. This is disposition evidence; pond, lake and drainage acceptance stay with the author and the scientific gates.

Process: four cascade owner runs charged (70.21 s r1, 6.55 s r2 failure, 67.42 s r3, 69.63 s r4); the reconciliation itself was unowned bookkeeping. No terrain attempt, layout, installation, Earth-gap reconstruction or temporary-course work; all accepted artifacts remain hash-exact; attempts stay 7/14, layouts 91/101. Next per the audit and the integration plan: task 2, making the demonstrated LP mechanism a supported production slice (typed profile, opt-in producer route through the existing F126 kernel, lifecycle, recovery and readback proofs).
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
