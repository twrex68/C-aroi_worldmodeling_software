"""Complete the saved closure tail once, then account for its admin failure.

REUSE CHECK: close_followup.py saved verified evidence but stopped before either
shared ledger write. Its fp dictionary was overwritten by a fixture-report Path.
Preserve that script and all closed records. Reconstruct its saved variables,
restore fp to the existing production-plan dictionary, and execute only its
unchanged aggregate-publication tail. Add a separate accounting correction.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];A=D/'administrative_recovery'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.afrecover.tmp')
    with tmp.open('xb') as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
    os.replace(tmp,p)
def save(p,value):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(value,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
assert not A.exists();ctl=read(D/'CONTROL.json');assert 'closed_utc' in ctl
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']]
sp=D/'checkpoint/CHECKPOINT.json';ip=D/'checkpoint/RETENTION.json'
summary=read(sp);inventory=read(ip);entries=[row for row in inventory['files'] if row['path']!=sp.relative_to(R).as_posix()]
assert summary['baseline_drop_followup_passed'] and summary['owners_reconciled']==3
for row in inventory['files']:
    path=R/row['path'];assert path.stat().st_size==row['bytes'] and sha(path)==row['sha256'],row['path']
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1139 and cl['owned_seconds_remaining']==67.54
owners=[]
for job in ctl['jobs']:
    path=D/(job['id']+'_owner.result.json');v=read(path)
    assert v['exit_code']==0 and v['accounting']['active_processes']==0
    owners.append(dict(result=str(path),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],active_processes=0,
        peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_audit_baseline_drop_followup'))
owned=sum(v['seconds'] for v in owners);assert owned==summary['owned_seconds_charged']
advisory=summary['advisory_seconds_charged'];total=summary['total_processing_seconds_charged'];remaining=summary['remaining_seconds']
charge=summary['new_payload_bytes'];layouts=0;record=R/'ChatGPT/world_model/AUDIT_BASELINE_DROP_FOLLOWUP_2026-11-14.md'
content=read(D/'CLOSE_CONTENT.json');status=ctl['status'];stamp=summary['written_utc'];attp=R/summary['local_attestation']
assert sha(attp)==summary['local_attestation_sha256']
original=D/'close_followup.py';raw=original.read_text(encoding='utf-8-sig');original_hash=sha(original)
assert raw.count("fp=D/'fixture_r1/out/REPORT.json'")==1
assert raw.count("j['owners'].extend(owners)")==1
tail=raw[raw.index("j['owners'].extend(owners)"):]
# Every numerical receipt and saved inventory already passed. Only the
# previously unexecuted, unchanged aggregate tail is replayed with correct fp.
exec(compile(tail,str(original)+'[aggregate-tail-recovery]','exec'),globals())
assert len(read(lp)['owners'])==1142 and read(lp)['audit_baseline_drop_followup_20261114']['checkpoint']==str(sp)
A.mkdir()
failure_seconds=3.0918392
save(A/'FAILURE_RECEIPT.json',dict(error="TypeError: 'WindowsPath' object is not subscriptable",
    source_path=original.relative_to(R).as_posix(),source_sha256=original_hash,line=120,
    failed_command='Project-local Python -B evidence/af14/close_followup.py',tool_receipt_chunk_id='0c18e2',
    measured_wall_seconds=failure_seconds,cause='fp production-plan dictionary was shadowed by the fixture-report Path.',
    before_shared_ledger_write=True,original_script_and_closed_records_preserved=True,scope='Administrative metadata closure, no worker or numerical retry.'))
new_stamp=datetime.now(timezone.utc).isoformat();j,ret=read(lp),read(rp)
production=j['production_focused_plan_20261106'];allowance=production['allowance_replacement_20261108'];balance=allowance['close_20261109']
assert balance['owned_seconds_remaining']==20.9 and balance['new_output_bytes_remaining']==616122202
new_remaining=round(balance['owned_seconds_remaining']-failure_seconds,2);assert new_remaining==17.81
proposal=read(D/'NEXT_ROUND_PLAN.json');proposal.update(additional_seconds_requested=230,
    supersedes='evidence/af14/NEXT_ROUND_PLAN.json: the +220 proposal preceded the administrative failure charge and was never approved or credited.',
    starting_remaining_seconds=new_remaining,funded_seconds_if_approved=round(new_remaining+230,2))
proposal_path=D/'NEXT_ROUND_PLAN_v2.json';assert not proposal_path.exists();save(proposal_path,proposal)
next_step='240-second fixture-gate/consumer-contract pass requests +230 processing seconds and 30 MB existing storage; no attempt/layout/download, pending and uncredited.'
pointer=('**14 November - audit follow-up accounting completed after administrative closure failure.** '
    'All three scientific checks remain passed and unchanged. The original close stopped before shared-ledger writes because a fixture-report path shadowed the production-plan dictionary: '
    'TypeError: WindowsPath object is not subscriptable. Its original script and closed evidence are preserved; the unchanged aggregate tail is completed once with the correct dictionary. '
    'Charge the measured 3.0918392 administrative seconds as well as the already recorded 34.15 external-audit seconds, 12.1700569 owned seconds and 0.3193363 runner-preparation seconds. '
    '17.81 processing seconds remain; no new attempt/layout or resource credit. The +220 proposal is superseded by a concrete +230-second proposal for the same 240-second fixture-gate/consumer-contract pass, pending/uncredited. '
    'The 421-test carried attestation remains applicable; no fresh suite or production edit. Scientific findings: ChatGPT/world_model/AUDIT_BASELINE_DROP_FOLLOWUP_2026-11-14.md. '
    'Recovery: ChatGPT/world_model/evidence/af14/administrative_recovery/RECOVERY.json. Plan: ChatGPT/world_model/evidence/af14/NEXT_ROUND_PLAN_v2.json.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;old=p.read_bytes();bom=b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in old else b'\n'
    write(p,bom+pointer.encode()+nl*2+old[len(bom):])
result=dict(written_utc=new_stamp,original_checkpoint=sp.relative_to(R).as_posix(),original_checkpoint_sha256=sha(sp),
    original_closure_script_sha256=original_hash,original_failed_records_preserved=True,aggregate_tail_completed_once=True,
    new_owned_runs=0,administrative_seconds_charged=failure_seconds,total_round_processing_seconds=total+failure_seconds,
    remaining_seconds=new_remaining,new_attempts=0,new_layouts=0,source_inputs_unchanged=True,
    scientific_attestation=attp.relative_to(R).as_posix(),scientific_attestation_sha256=sha(attp),
    next=next_step,proposal=proposal_path.relative_to(R).as_posix())
result_path=A/'RECOVERY.json';inv_path=A/'RETENTION.json'
paths={Path(__file__),proposal_path,A/'FAILURE_RECEIPT.json'}|{R/rel for rel in docs}
rows=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
size=extra=0;capacity=balance['new_output_bytes_remaining']
for _ in range(16):
    result.update(additional_payload_bytes=extra,total_round_payload_bytes=charge+extra,remaining_output_bytes=capacity-extra)
    raw=(json.dumps(result,indent=2,ensure_ascii=False)+'\n').encode();payload=sum(v['bytes'] for v in rows)+len(raw)+size
    save(inv_path,dict(written_utc=new_stamp,files=rows+[dict(path=result_path.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],
        inventory_bytes=size,new_payload_bytes=payload))
    actual=inv_path.stat().st_size
    if actual==size and payload==extra:break
    size=actual;extra=sum(v['bytes'] for v in rows)+len(raw)+actual
else:raise AssertionError('Recovery inventory did not stabilize')
write(result_path,raw);assert 0<charge+extra<5000000
j['non_owner_advisory_seconds_charged']+=failure_seconds
j['new_execution_seconds_charged']+=failure_seconds;j['new_execution_seconds_remaining']-=failure_seconds
production['charged_seconds_this_cycle']+=failure_seconds;production['execution_remaining_seconds']=j['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle']=round(balance['charged_seconds_receiving_join_cycle']+failure_seconds,2);balance['owned_seconds_remaining']=new_remaining
allowance['charged_since_approval_seconds']=round(allowance['charged_since_approval_seconds']+failure_seconds,2)
allowance['owned_seconds_remaining_at_record']=round(allowance['owned_seconds_remaining_at_record']-failure_seconds,2)
j['new_cycle_payload_bytes']+=extra;j['new_payload_inventories'].append(str(inv_path))
balance['new_output_bytes_this_cycle']+=extra;balance['new_output_bytes_remaining']-=extra;allowance['new_output_bytes_remaining_at_record']-=extra
j['audit_followup_closure_recovery_20261114']=dict(record=str(result_path),inventory=str(inv_path),seconds=failure_seconds,next=next_step)
j['qualification_round_20261110']['next']=next_step;j['audit_baseline_drop_followup_20261114']['next']=next_step;j['written_utc']=new_stamp
ret['new_payload_bytes_since_audit']+=extra;ret['written_utc']=new_stamp;ret['current_free_disk_bytes']=shutil.disk_usage(R).free
assert ret['current_free_disk_bytes']>=j['min_free_bytes']
ret['reconciled_run_records'].append(dict(inventory=str(inv_path),sha256=sha(inv_path),new_payload_bytes=extra,new_file_count=len(rows)+2,
    written_utc=new_stamp,included_in_audit_closing_baseline=False))
save(lp,j);save(rp,ret)
print(json.dumps(result,indent=2))
