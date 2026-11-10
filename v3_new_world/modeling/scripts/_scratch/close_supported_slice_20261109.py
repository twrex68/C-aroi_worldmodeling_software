"""Close audit task 2: the supported receiving-join slice, in ledger and records.
REUSE CHECK: close_cascade_disposition_20261109 accounting conventions; the
clarabel restore and slice-replay owner receipts, the v127 producer and its
patcher, the typed LP profile, the new contract tests and the manifest v2
reconciliation. Preserve all owners, counters and prior fields; no cap or
attempt amendment. Work-record append is binary with LF; CRLF count stays 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';evd=root/'ChatGPT/world_model/evidence'
out=ev/'supported_slice_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==333 and j['status']=='UNIT1_CASCADE_DISPOSITION_COMPLETE_CONTINUATION_OPEN'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
stems=['clarabel_restore_20261109_owner','receiving_join_slice_replay_20261109_owner']
owners=[];used=0.
for stem in stems:
 p=evd/(stem+'.result.json');r=read(p);start=read(p.with_name(stem+'.start.json'))
 assert r['accounting']['active_processes']==0 and r['state']=='WORKER_EXITED' and r['exit_code']==0 and all(Path(x['result'])!=p for x in j['owners'])
 row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'])
 owners.append(row);j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds'];used+=r['elapsed_seconds']
 for suffix in ('.start.json','.result.json','.lock'):
  q=p.with_name(stem+suffix)
  if q.exists():files.add(q)
 for key in ('work','out'):
  if Path(start[key]).is_dir():files.update(q for q in Path(start[key]).rglob('*') if q.is_file())
for row in j['owners']:assert read(row['result'])['accounting']['active_processes']==0
for d in (ev/'clarabel_restore_20261109',ev/'_w_clarabel_restore_20261109',ev/'receiving_join_slice_replay_20261109',ev/'_w_rjsr_20261109'):
 files.update(q for q in d.rglob('*') if q.is_file())
files.update([s/'l3_plains_stage_v127.py',s/'_s12_patchers/make_plains_stage_v127.py',s/'_scratch/clarabel_restore_20261109.py',s/'_scratch/close_supported_slice_20261109.py',root/'ChatGPT/world_model/tests/test_receiving_join_slice.py',root/'ChatGPT/world_model/profiles/worlds/lp/receiving_join_unit1_v1.json'])
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
files={p for p in files if str(p.resolve()) not in prior}
rb=read(ev/'receiving_join_slice_replay_20261109/READBACK.json')
assert rb['status']=='RECEIVING_JOIN_SLICE_SAVED_NOT_ACCEPTANCE' and rb['regression_match'] is True
assert rb['payload_sha256']=='02e819419b86caad7d6c95c260283fc82a65ce50deb54a1292ae3e63cd31e2b7'
v127sha=sha(s/'l3_plains_stage_v127.py');assert v127sha=='c72e8d34e3f64c395293d4a831f321556bfa76e282f1f543a26d1f8d398b8116'
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='UNIT1_SUPPORTED_SLICE_COMPLETE_CONTINUATION_OPEN'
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
rj=rc['receiving_join_20261108'];rj['status']='RECEIVING_JOIN_SUPPORTED_SLICE_COMPLETE'
rj['supported_slice_20261109']=dict(
 producer='v3_new_world/modeling/scripts/l3_plains_stage_v127.py',producer_sha256=v127sha,
 patcher='v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v127.py',
 null_path='no function other than main changed (patcher AST proof); unconstrained joins bit-identical v126 vs v127 (contract test)',
 profile='ChatGPT/world_model/profiles/worlds/lp/receiving_join_unit1_v1.json',
 replay=dict(readback=str(ev/'receiving_join_slice_replay_20261109/READBACK.json'),payload_sha256=rb['payload_sha256'],bit_identical_to_accepted_attempt7=True,fit_seconds=rb['fit_seconds'],terrain_attempts=0),
 tests='15 new contract tests (refusals, atomic publish with saved readback, determinism, regression identity, interrupted-finalization resume, CLI entry, second authored-world fixture through the same entry point, v126 null path); full suite 249 green',
 hold='the Earth-reference hold stays on every other producer route; its stale 250 m wording corrected to the retained 25 m standard',
 runner_adoption='pending: runner v60 observes v126; stage-pin adoption of v127 requires a runner successor binding and manifest identity in the same commit',
 clarabel_restore='the host lost AppData/Roaming/Python between the 8 Nov r5 fit and 9 Nov; the recorded 31 Oct author-approved three-wheel installation was re-executed from the retained hash-verified wheels (clarabel 0.11.1 verified); receipt clarabel_restore_20261109',
 version_reconciliation_ta005='spike v1 / sea-cliff v1 / routing-QA v4 stay pinned from approval records (R110-1, R107-7/R108-1, D37); the v2/v2/v5 native-ownership candidates are unadopted pending saved real-input null proofs (recorded in manifest v2)')
j['written_utc']=now
q=out/'QUALIFICATION.json';save(q,dict(status=status,owner_rows=owners,all_owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],replacement_remaining_seconds=cl['owned_seconds_remaining'],layouts_used=91,terrain_attempts_used=7,replay_bit_identical=True,new_author_decision=None));files.add(q)
rows=[dict(path=str(p2),bytes=p2.stat().st_size,sha256=sha(p2)) for p2 in sorted(files)];payload=sum(x['bytes'] for x in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; new producer, patcher, tests, profile, restore and replay evidence counted.')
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
pointer=f'**9 November (night) – AUDIT TASK 2 DELIVERED: THE TYPED SUPPORTED PRODUCTION SLICE.** The demonstrated attempt-7 mechanism is now a supported producer route: l3_plains_stage_v127 (patcher, null path proven: only main changed, kernel bit-identical) adds --receiving-join-profile, a typed identity-checked JSON profile (profiles/worlds/lp/receiving_join_unit1_v1.json; case choices in configuration, no hardcoded paths), with loud refusals of stale/missing/unknown inputs, atomic publishes, saved-output readback, lock/resume recovery, and the Earth-reference hold intact on every other route (stale 250 m wording corrected to retained 25 m). The real unit-1 replay through this CLI reproduced the author-accepted attempt-7 payload BIT FOR BIT (sha 02e81941..., 53.26 s owned, zero attempts). A second authored-world fixture runs through the same entry point with no code edits; 15 new contract tests; full suite 249 green; CI is code verification, never terrain acceptance. TA-005: spike v1 / sea-cliff v1 / routing-QA v4 stay pinned from approvals; v2/v2/v5 unadopted pending real-input null proofs (manifest v2). HOST NOTE: AppData/Roaming/Python vanished after the 8 Nov fit; the recorded 31 Oct approved three-wheel installation was re-executed from retained hash-verified wheels (clarabel 0.11.1 restored, receipt clarabel_restore_20261109). Charges {used:.2f} s owned; replacement clock {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts 91/101. Runner adoption of v127 remains pending (v60 observes v126). Evidence: LP_R04_20261025/receiving_join_slice_replay_20261109.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=used,replacement_remaining=cl['owned_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (night) – audit task 2: the demonstrated LP mechanism as a typed supported production slice
On the author’s "Yes, task 2": l3_plains_stage_v127 was generated from v126 by patcher (make_plains_stage_v127) with the null path proven structurally (no function other than main changes; the join kernel is byte-identical) and behaviorally (unconstrained joins bit-identical between v126 and v127 in a contract test). The new route is one opt-in CLI, --receiving-join-profile: a typed JSON profile (schema receiving-join-slice-profile-v1) carries every case choice (inputs with pinned sha256 identities, window, anchor, fit options); unknown keys, missing files, stale identities, wrong solver routes and invalid anchors refuse loudly before any solve; outputs publish atomically (temp, fsync, rename, READBACK last) and the saved payload is reopened and verified, including the course inequalities on the saved arrays; a lock plus explicit resume gives documented double-launch refusal, stale-lock release and interrupted-finalization recovery. Every other producer route keeps the Earth-reference hold, whose stale 250 m wording now states the retained 25 m standard. Authored/case data live in configuration (profiles/worlds/lp/receiving_join_unit1_v1.json); the producer has no hardcoded paths.

Qualification: the real unit-1 case replayed through the supported CLI under the resource owner reproduced the author-accepted attempt-7 fitted payload BIT FOR BIT (payload sha256 02e819419b86caad7d6c95c260283fc82a65ce50deb54a1292ae3e63cd31e2b7, regression_match true, 53.26 s owned, zero terrain attempts: the accepted candidate was reproduced, not replaced). A second small authored-world fixture ("fixture-moon") runs through the same entry point with no code edits, satisfying the general-world condition. Fifteen new contract tests cover the refusals, atomic publish with saved readback, determinism, regression identity (a mismatch is loud and recorded), interrupted-finalization resume, the CLI entry and hold, and the v126 null path; the full suite is 249 green and the readiness validator still refuses production readiness, correctly. Runner adoption remains pending: the readiness audit enforces that the runner must observe the stage candidate, runner v60 observes v126, so the stage pin stays v126 and v127 is identity-pinned in the manifest code list and runner_gap with the adoption condition recorded (runner successor binding and manifest identity in one commit).

TA-005 reconciliation from approval records (never the largest suffix): spike grade v1 (R110-1), sea-cliff collapse v1 (R107-7, R108-1) and routing-QA v4 (D37 year basis) stay pinned; the v2/v2/v5 native-ownership candidates are explicitly unadopted pending saved bit-exact real-input null proofs on the swap_null_proofs_20261108 pattern, recorded in manifest v2.

Host regression, recorded: the Python user-site directory (AppData/Roaming/Python) vanished between the successful 8 Nov r5 fit and 9 Nov, taking the author-approved 31 Oct clarabel installation with it. The recorded approved installation was re-executed from the three retained hash-verified wheels (clarabel 0.11.1 import-verified; receipts BEFORE/RESTORE in clarabel_restore_20261109); no new package, version or index access, and no new installation decision. Charges: two owner runs this close; attempts stay 7/14, layouts 91/101; all accepted artifacts remain hash-exact. Implemented and tested are claimed; scientific validation beyond the bit-identical replay and author acceptance are NOT claimed. Next: onward receiving continuation and the unit-1 lifecycle (comparison, GIS readback, recovery) through this supported route, then the marine scope decisions.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
