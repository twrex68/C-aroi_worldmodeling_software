"""Close the runner v62 chain proof of the typed slice in ledger and records.
REUSE CHECK: close_runner_v61_20261109 conventions plus one owner receipt
(the unit-1 chain proof). Preserve all owners, counters and prior fields; no
cap or attempt amendment. Work-record append is binary with LF; the plan
file's CRLF count stays 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';evd=root/'ChatGPT/world_model/evidence'
out=ev/'chain_proof_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==335 and j['status']=='UNIT1_RUNNER_V61_BOUND_CONTINUATION_OPEN'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
stem='receiving_join_chain_proof_20261109_owner'
p=evd/(stem+'.result.json');r=read(p);start=read(p.with_name(stem+'.start.json'))
assert r['accounting']['active_processes']==0 and r['state']=='WORKER_EXITED' and r['exit_code']==0 and all(Path(x['result'])!=p for x in j['owners'])
row=dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'])
j['owners'].append(row);j['new_owned_seconds']+=r['elapsed_seconds'];used=float(r['elapsed_seconds'])
for suffix in ('.start.json','.result.json','.lock'):
 q=p.with_name(stem+suffix)
 if q.exists():files.add(q)
for key in ('work','out'):
 if Path(start[key]).is_dir():files.update(q for q in Path(start[key]).rglob('*') if q.is_file())
for rrow in j['owners']:assert read(rrow['result'])['accounting']['active_processes']==0
for d in (ev/'receiving_join_chain_proof_20261109',ev/'_w_rjcp_20261109'):
 files.update(q for q in d.rglob('*') if q.is_file())
v62=s/'c1_s12_medium_chain_v62.py';v62sha=sha(v62)
assert v62sha=='d0a6bb8acf7c3d5c2b870600cb2f98d491c858c4698c7457591e2a942ccd650c'
rb=read(ev/'receiving_join_chain_proof_20261109/READBACK.json')
assert rb['regression_match'] is True and rb['payload_sha256']=='02e819419b86caad7d6c95c260283fc82a65ce50deb54a1292ae3e63cd31e2b7'
files.update([v62,s/'_s12_patchers/make_medium_chain_v62.py',root/'ChatGPT/world_model/tests/test_runner_v62_slice.py',s/'_scratch/close_chain_proof_20261109.py'])
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
files={p2 for p2 in files if str(p2.resolve()) not in prior}
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='UNIT1_CHAIN_SLICE_PROVEN_CONTINUATION_OPEN'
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
rj=rc['receiving_join_20261108'];rj['status']='RECEIVING_JOIN_CHAIN_SLICE_PROVEN'
rj['chain_proof_20261109']=dict(
 runner='v3_new_world/modeling/scripts/c1_s12_medium_chain_v62.py',runner_sha256=v62sha,
 patcher='v3_new_world/modeling/scripts/_s12_patchers/make_medium_chain_v62.py',
 branch='--receiving-join-slice: the chain verifies the manifest plains_fit pin (schema, authorization false, candidate name equals the runner declaration, producer sha equals the code pin) and invokes the producer profile route; every other invocation still hits EARTH_WORKFLOW_HOLD',
 proof=dict(readback=str(ev/'receiving_join_chain_proof_20261109/READBACK.json'),payload_sha256=rb['payload_sha256'],bit_identical_to_accepted_attempt7=True,fit_seconds=rb['fit_seconds'],owner_seconds=used,terrain_attempts=0),
 tests='8 new chain regressions (null-path and selection equality against v61, declarations and hold unchanged, runtime hold, manifest identity, missing-profile stop, doctored-pin holds, fixture chain run bit-identical to the direct CLI); full suite 262 green',
 provenance='the identity-pinned producer by manifest sha, the profile-pinned inputs by sha, the atomic saved readback and the owner receipt carry this route’s provenance (the receiving-join convention); the tracked-run wrapper requires rf1 outputs and is not used here',
 remaining='the unit-1 lifecycle through the chain (before/after comparison, GIS readback, interruption recovery at chain scope), onward receiving continuation and the marine scope decisions stay open; the chain route is execution plumbing, never qualification, acceptance or launch')
j['written_utc']=now
q=out/'QUALIFICATION.json';save(q,dict(status=status,owner_row=row,all_owners=len(j['owners']),seconds_this_close=used,remaining_seconds=j['new_execution_seconds_remaining'],replacement_remaining_seconds=cl['owned_seconds_remaining'],layouts_used=91,terrain_attempts_used=7,chain_bit_identical=True,new_author_decision=None));files.add(q)
rows=[dict(path=str(p2),bytes=p2.stat().st_size,sha256=sha(p2)) for p2 in sorted(files)];payload=sum(x['bytes'] for x in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; the new runner, patcher, tests, chain-proof evidence and close records counted.')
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
pointer=f'**9 November (close of day) – CHAIN ROUTE PROVEN: RUNNER v62 EXECUTES THE TYPED SLICE BIT-EXACTLY.** c1_s12_medium_chain_v62 (patcher make_medium_chain_v62) adds one exempted branch, --receiving-join-slice: the chain itself verifies the manifest plains_fit pin (candidate name equals the runner declaration; producer sha equals the code pin) before invoking the v127 profile route; every other invocation still hits EARTH_WORKFLOW_HOLD, and the no-bind selections equal v61 by extraction. The unit-1 chain proof under the owner reproduced the author-accepted attempt-7 payload BIT FOR BIT (sha 02e81941..., 57.84 s owned, zero attempts); a fixture chain run also matches the direct CLI exactly. Manifest v2 rebinds the runner identity; 8 new regressions; full suite 262 green. Charges {used:.2f} s; replacement clock {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14, layouts 91/101. Execution plumbing only, never qualification, acceptance or launch. Open next: the unit-1 lifecycle through the chain (comparison, GIS readback, recovery), onward receiving continuation, marine decisions. Evidence: LP_R04_20261025/receiving_join_chain_proof_20261109.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=used,replacement_remaining=cl['owned_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (close of day) – the chain route executes the typed slice, proven bit-exact
On the author’s "Chain proof": c1_s12_medium_chain_v62 was generated from v61 by patcher (make_medium_chain_v62), adding exactly one exempted branch, --receiving-join-slice, on the pattern of the existing fine-review branch. Before any producer runs, the chain itself verifies the production manifest (schema, production_authorized false, in-project path), that the manifest’s plains_fit candidate name equals this runner’s bound declaration, and that the producer file’s sha256 equals the manifest code pin; only then does it invoke the producer’s own --receiving-join-profile route, whose profile-pinned input identities, atomic saved readback and regression gate carry the run’s provenance together with the owner receipt (the receiving-join convention; the tracked-run wrapper requires rf1 outputs and is not used on evidence-directory slices). No selection, guard or hold changes: the EARTH_WORKFLOW_HOLD still fires on every other invocation, and the no-bind null path equals v61 by static extraction.

Proof: the real unit-1 case, invoked THROUGH THE CHAIN under the resource owner, reproduced the author-accepted attempt-7 fitted payload bit for bit (payload sha256 02e819419b86caad7d6c95c260283fc82a65ce50deb54a1292ae3e63cd31e2b7, matching the profile’s expected identity; regression_match true; 57.84 s owned; zero terrain attempts). The synthetic authored-world fixture also runs through the chain route and matches its direct-CLI result exactly. Eight new regressions cover the null-path and selection equality against v61, unchanged declarations and hold, the runtime hold, the manifest identity binding, the missing-profile stop, two doctored-manifest holds, and the fixture bit-identity; manifest v2 rebinds runner_path/runner_sha256 to v62 in the same commit; the readiness audit resolves all 14 stages and still refuses production readiness, correctly; the full suite is 262 green.

The chain route is execution plumbing, never qualification, acceptance or launch authority. Open next, in plan order: the unit-1 lifecycle through the chain (before/after source comparison, GIS export readback and interruption recovery at chain scope), the onward receiving continuation past the open footprint end with its author extent decisions, and the W-SEA-LIBERA / W-SEA-KUNIS / shelf marine scope decisions.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
