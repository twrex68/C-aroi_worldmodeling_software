"""Register the unit-1 complete-support plan in the ledger and records.
REUSE CHECK: close_unit1_lifecycle_20261109 conventions; records only, no
owner runs, no charge, no cap or attempt amendment. Work-record append is
binary with LF; the plan file's CRLF count stays 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'unit1_plan_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==340 and j['status']=='UNIT1_WINDOW_LIFECYCLE_PROVEN_CONTINUATION_OPEN'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
for rrow in j['owners']:assert read(rrow['result'])['accounting']['active_processes']==0
plan_doc=root/'ChatGPT/world_model/LP_UNIT1_COMPLETE_SUPPORT_PLAN_2026-11-09.md';psha=sha(plan_doc)
files.update([plan_doc,s/'_scratch/close_unit1_plan_20261109.py'])
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
files={p2 for p2 in files if str(p2.resolve()) not in prior}
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='UNIT1_COMPLETE_SUPPORT_PLAN_AWAITING_AUTHOR'
j['status']=status;j['active_owner_report']=None;j['field_review_pending']=False
j['pending_decision']='LP_UNIT1_COMPLETE_SUPPORT_PLAN_2026-11-09.md section 6: approve the complete-support selection and staged forecast (releases P1-P5 then the candidate fit, attempt 1 of 7 remaining, under the recorded gates)'
fp=j['production_focused_plan_20261106'];fp['status']=status
ca=fp['connected_adaptation'];rc=ca['receiving_correction'];ca['status']=status;rc['status']=status
rj=rc['receiving_join_20261108'];rj['status']='RECEIVING_JOIN_COMPLETE_SUPPORT_PLAN_PRESENTED'
rj['unit1_complete_support_plan_20261109']=dict(
 document='ChatGPT/world_model/LP_UNIT1_COMPLETE_SUPPORT_PLAN_2026-11-09.md',sha256=psha,
 selection='the accepted production_single_support_20261103 frame is the smallest complete support: the complete catchment is in-frame (source_basin_touches_frame false), closing the external-inflow obligation by construction; the one open boundary obligation is the named receiving water at the fixed outlet (precondition P2)',
 preconditions='P1 unit-scale course constraints; P2 named receiving water; P3 TA-019 Carrand mask non-overlap; P4 Riftlands rim non-overlap; P5 host checkpoint and clarabel verification',
 forecast='about 9,500 s staged plus a 3,600 s diagnosed-retry reserve against 25,631.04 s remaining; 1 of 7 attempts; at most 4 of 10 layouts; under 6 GB of 23.07 GB output; the constrained-at-scale solve is gated (3,600 s hard limit, 32 GiB cap), never promised',
 route='the proven chain slice (c1_s12_medium_chain_v62 --receiving-join-slice) with a unit-scale typed profile; independent closure per the preflight step 4',
 awaiting='the author approval in section 6; no launch, charge or terrain change from this registration')
j['written_utc']=now
q=out/'QUALIFICATION.json';save(q,dict(status=status,plan_sha256=psha,all_owners=len(j['owners']),seconds_this_close=0.0,remaining_seconds=j['new_execution_seconds_remaining'],replacement_remaining_seconds=fp['allowance_replacement_20261108']['close_20261109']['owned_seconds_remaining'],layouts_used=91,terrain_attempts_used=7,new_author_decision='unit-1 complete-support plan approval'));files.add(q)
rows=[dict(path=str(p2),bytes=p2.stat().st_size,sha256=sha(p2)) for p2 in sorted(files)];payload=sum(x['bytes'] for x in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; the plan document, close script and snapshots counted.')
for _ in range(8):
 save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes']:break
 inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes']
j['new_cycle_payload_bytes']+=inv['new_payload_bytes'];j['new_payload_inventories'].append(str(ip))
al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
cl['new_output_bytes_this_cycle']=cl['new_output_bytes_this_cycle']+inv['new_payload_bytes']
cl['new_output_bytes_remaining']=cl['new_output_bytes_remaining']-inv['new_payload_bytes']
al['new_output_bytes_remaining_at_record']=al['new_output_bytes_remaining_at_record']-inv['new_payload_bytes']
save(lp,j)
free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes']
ret['new_payload_bytes_since_audit']+=inv['new_payload_bytes'];ret['current_free_disk_bytes']=free;ret['written_utc']=now
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=inv['new_payload_bytes'],new_file_count=inv['new_file_count'],written_utc=now))
save(rp,ret)
adq=root/'AUTHOR_DECISION_QUEUE.md'
entry_adq=f'**ADQ 9 Nov (batch: unit-1 launch) – THE UNIT-1 COMPLETE-SUPPORT PLAN AWAITS YOUR APPROVAL.** ChatGPT/world_model/LP_UNIT1_COMPLETE_SUPPORT_PLAN_2026-11-09.md (sha {psha[:16]}...): the accepted 47.4 M-cell frame is the smallest complete support (complete catchment in-frame closes external inflow); preconditions P1-P5 (unit course constraints, named receiving water at the outlet, TA-019 Carrand non-overlap, Riftlands rim non-overlap, host checkpoint); staged forecast about 9,500 s + 3,600 s retry reserve against 25,631.04 s remaining, 1 of 7 attempts, at most 4 of 10 layouts, gated constrained solve (3,600 s / 32 GiB). Section 6 asks: (1) approve the selection and forecast, releasing P1-P5 then the candidate fit; (2) confirm the named receiving water after the P2 trace if ambiguous; (3) the candidate field review stands as promised. No launch before your word.'
pointer=f'**9 November (night) – UNIT-1 COMPLETE-SUPPORT PLAN PRESENTED, AWAITING THE AUTHOR.** The audit task-3 planning deliverable is written: the accepted production frame is argued as the smallest complete support (complete catchment in-frame; every window cascade obligation mapped closed, interior or to the one open outlet naming), with preconditions P1-P5, a measured staged forecast (about 9,500 s + 3,600 s reserve vs 25,631.04 s; 1 of 7 attempts; at most 4 of 10 layouts; the constrained-at-scale solve gated, not promised) and the proven chain-slice route. Document: ChatGPT/world_model/LP_UNIT1_COMPLETE_SUPPORT_PLAN_2026-11-09.md (sha {psha[:16]}...). Records only; nothing launched or charged.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 head=(entry_adq if rel=='AUTHOR_DECISION_QUEUE.md' else pointer)
 with path.open('wb') as f:f.write(head.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=0.0,plan_sha256=psha,new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (night) – the unit-1 complete-support plan presented
On the author’s "Yes, plan", the audit task-3 planning deliverable was written and registered: LP_UNIT1_COMPLETE_SUPPORT_PLAN_2026-11-09.md. Its selection argument: the accepted production_single_support_20261103 frame (47,434,332 cells, 12,438,181 editable, retained 25 m) is the smallest complete support because the complete native catchment is in-frame (1,978 of 1,978 native basin cells; source_basin_touches_frame false), which closes the window cascade’s external-inflow obligation by construction; the window’s unowned-footprint and border fluxes become interior; the one open boundary obligation is the named receiving water at the fixed outlet, scheduled as precondition P2. Preconditions P1-P5 cover unit-scale course constraints, the outlet naming, the TA-019 Carrand raise-mask non-overlap demonstration, the Riftlands rim non-overlap demonstration and a host checkpoint with clarabel re-verification. The staged forecast is built on receipts (seed preparation 1,983.26 s; the 816.97 s / 26.11 GiB qualification fit; the 51.9-64.7 s constrained window fit; about 5 s routing on 7.58 M cells; 1.9 s window GIS readback): about 9,500 s plus a 3,600 s diagnosed-retry reserve against the 25,631.04 s reconciled allowance, 1 of the 7 remaining attempts, at most 4 of the 10 remaining layouts, under 6 GB of the 23.07 GB output allowance. The constrained quadratic solve at course scale is the declared unknown and is gated (3,600 s hard solver limit, the 32 GiB owner cap, stop-on-checkpoint with recorded measurements), never promised. The execution route is the proven chain slice with a unit-scale typed profile and the preflight’s full independent closure. Physical-process shaping, acceptance semantics, the 104 blocked instances, rollout and the marine scope are expressly out of this plan. Registered awaiting the author’s section-6 approval; nothing launched, charged or changed.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
