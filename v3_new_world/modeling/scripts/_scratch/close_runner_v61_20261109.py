"""Close the runner v61 adoption of the typed slice in the ledger and records.
REUSE CHECK: close_supported_slice_20261109 conventions. No owned execution
this step: the runner successor, manifest rebinding and tests are unowned
code verification. Preserve all owners, counters and prior fields; no cap or
attempt amendment. Work-record append is binary with LF; CRLF count stays 498.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];s=root/'v3_new_world/modeling/scripts';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'runner_v61_close_20261109';out.mkdir();ip=out/'RETENTION.json'
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==335 and j['status']=='UNIT1_SUPPORTED_SLICE_COMPLETE_CONTINUATION_OPEN'
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
files=set()
for i,path in enumerate([lp,rp]+[root/p for p in docs]):
 q=out/('before_close_%d_'%i+Path(path).name);shutil.copy2(path,q);files.add(q)
for row in j['owners']:assert read(row['result'])['accounting']['active_processes']==0
v61=s/'c1_s12_medium_chain_v61.py';v61sha=sha(v61)
assert v61sha=='16c8aa76a70159541b834abfef99bc35a7f984c8714bb59ca52e9e8de69abcb0'
m=read(root/'ChatGPT/world_model/profiles/lp_production_manifest_v2.json')
assert m['runner_binding']['runner_sha256']==v61sha
assert next(st for st in m['stages'] if st['id']=='plains_fit')['candidate_path'].endswith('l3_plains_stage_v127.py')
files.update([v61,s/'_s12_patchers/make_medium_chain_v61.py',root/'ChatGPT/world_model/tests/test_runner_v61_bindings.py',s/'_scratch/close_runner_v61_20261109.py'])
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
files={p for p in files if str(p.resolve()) not in prior}
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
status='UNIT1_RUNNER_V61_BOUND_CONTINUATION_OPEN'
j['status']=status;j['active_owner_report']=None;j['field_review_pending']=False;j['pending_decision']=None
fp=j['production_focused_plan_20261106'];fp['status']=status
ca=fp['connected_adaptation'];rc=ca['receiving_correction'];ca['status']=status;rc['status']=status
rj=rc['receiving_join_20261108'];rj['status']='RECEIVING_JOIN_SLICE_RUNNER_BOUND'
rj['runner_v61_20261109']=dict(
 runner='v3_new_world/modeling/scripts/c1_s12_medium_chain_v61.py',runner_sha256=v61sha,
 patcher='v3_new_world/modeling/scripts/_s12_patchers/make_medium_chain_v61.py',
 change='exactly the three opt-in plains_fit literals move from v126 to v127 (declaration, signature check, bound command selection); the no-bind null path still presents runner v59 selections, proven by extraction equality against v60',
 manifest='lp_production_manifest_v2.json rebinds runner_path/runner_sha256 to v61 and adopts the v127 stage pin; audit_manifest resolves all 14 stages with the hold intact',
 tests='5 new v61 binding regressions (null-path equality, single-literal move, declarations, runtime hold with manifest spacing, manifest identity); full suite 254 green',
 charges='none: unowned code verification only',
 remaining='window proofs for the bound chain route, the unit-1 lifecycle (comparison, GIS readback, recovery) through the chain, onward receiving continuation and the marine scope decisions stay open; binding is selection evidence, never qualification, acceptance or launch')
j['written_utc']=now
q=out/'QUALIFICATION.json';save(q,dict(status=status,all_owners=len(j['owners']),seconds_this_close=0.0,remaining_seconds=j['new_execution_seconds_remaining'],replacement_remaining_seconds=fp['allowance_replacement_20261108']['close_20261109']['owned_seconds_remaining'],layouts_used=91,terrain_attempts_used=7,suite='254 green',new_author_decision=None));files.add(q)
rows=[dict(path=str(p2),bytes=p2.stat().st_size,sha256=sha(p2)) for p2 in sorted(files)];payload=sum(x['bytes'] for x in rows)
inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing accepted data and ledger/document rewrites; the new runner, patcher, tests and close records counted.')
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
pointer=f'**9 November (late night) – RUNNER v61 BINDS THE TYPED SLICE.** c1_s12_medium_chain_v61 (patcher make_medium_chain_v61) moves exactly the three opt-in plains_fit literals from v126 to v127; the no-bind null path still presents runner v59 selections (extraction equality against v60, tested). Manifest v2 rebinds the runner identity and adopts the v127 stage pin; audit_manifest resolves all 14 stages with the EARTH_WORKFLOW_HOLD intact. Five new binding regressions; full suite 254 green. No owned execution, no charge; attempts 7/14, layouts 91/101, replacement clock {cl["owned_seconds_remaining"]:.2f} s. Binding is selection evidence, never qualification, acceptance or launch: window proofs for the bound route, the unit-1 lifecycle through the chain, onward receiving continuation and the marine decisions stay open.'
for rel in docs:
 path=root/rel;b=path.open('rb').read();term=b'\r\n' if b.split(b'\n',1)[0].endswith(b'\r') else b'\n'
 with path.open('wb') as f:f.write(pointer.encode('utf-8')+term+b);f.flush()
summary=dict(owners=len(j['owners']),seconds_this_close=0.0,replacement_remaining=cl['owned_seconds_remaining'],new_bytes=inv['new_payload_bytes'],new_files=inv['new_file_count'],since_audit_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free)
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';before=plan.open('rb').read().count(b'\r\n');assert before==498
entry='''
### 9 November (late night) – runner v61 binds the typed slice producer
On the author’s "Yes, runner": c1_s12_medium_chain_v61 was generated from v60 by patcher (make_medium_chain_v61) changing exactly the three opt-in plains_fit literals (the binding declaration, the bound-branch signature check and the bound command selection) from l3_plains_stage_v126.py to l3_plains_stage_v127.py. The no-bind null path presents runner v59’s selections unchanged, proven by static extraction equality against v60 and covered by five new binding regressions (null-path equality, the single-literal move, declaration equality elsewhere, the runtime EARTH_WORKFLOW_HOLD reading the manifest’s retained 25 m spacing, and the manifest identity). Manifest v2 rebinds runner_path/runner_sha256 to v61 and adopts the v127 plains_fit stage pin in the same commit; the readiness audit resolves all 14 stages against the new runner with the hold intact, and the validator still refuses production readiness, correctly. The full suite is 254 green. No owned execution ran and nothing was charged.

Binding remains selection evidence, never qualification, acceptance or launch authority. Open next, in order of the plan: window proofs for the bound chain route (the chain has never executed the v127 slice; only the direct CLI replay is proven, bit-identical to the accepted attempt-7 payload), the unit-1 lifecycle through the chain (before/after comparison, GIS readback, interruption recovery at chain scope), the onward receiving continuation past the open footprint end, and the marine scope decisions for W-SEA-LIBERA / W-SEA-KUNIS and the shelf.
'''
with plan.open('ab') as f:f.write(entry.encode('utf-8')+b'Close checkpoint: '+json.dumps(summary).encode()+b'\n')
after=plan.open('rb').read().count(b'\r\n');assert after==498,(before,after)
print(json.dumps(summary,indent=2))
