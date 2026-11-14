"""Close the one failed real attempt and checked repair using the fm14 ledger protocol.

REUSE CHECK: fm14 close supplies exact owner accounting and fixed-point payload
inventory. Preserve every failure, consume only the single started attempt,
leave the approved layout unused, and grant no new retry allowance.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,raw):
    temp=p.with_name(p.name+'.fuclose.tmp')
    with temp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(temp,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
ctl=read(D/'CONTROL.json')
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']] and not O.exists()
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1103 and cl['owned_seconds_remaining']==1530.38 and cl['new_output_bytes_remaining']==3046214423
assert j['candidate_attempts_used']==17 and j['candidate_attempts_max']==18 and cl['terrain_attempts_remaining']==1
assert cl['comparison_layouts_used_cumulative']==195 and cl['comparison_layouts_remaining']==1 and al['comparison_layouts_cumulative_ceiling']==156
assert ret['new_payload_bytes_since_audit']==201117834
attp=R/'ChatGPT/world_model/attestations/20261114_fu14_local.json';att=read(attp)
assert att['passed'] and att['tests_run']==415 and not att['skips'] and att['full_suite_rerun']
for row in att['files']:assert sha(R/row['path'])==row['sha256'],row['path']
for row in read(D/'TEST_INPUTS_REPAIR.json')['files']:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
    v=read(p);assert v['accounting']['active_processes']==0 and v['exit_code']==(1 if p.name=='candidate_r1_owner.result.json' else 0)
    assert not any(x.get('result')==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],active_processes=0,
        peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_full_frame_attempt_scope_repair'))
assert len(owners)==len(ctl['jobs'])==8 and ctl['unowned_failed_launch_seconds']==0
assert ctl['terrain_attempts_authorized']==ctl['layouts_authorized']==1 and ctl['attempts_started']==1 and ctl['render_jobs_started']==0
owned=sum(v['seconds'] for v in owners);assert owned<ctl['reservation_owned_seconds']
remaining=round(ctl['starting_owned_seconds']-owned,2);plan=read(D/'NEXT_ROUND_PLAN.json')
assert remaining>=plan['total_owned_envelope_seconds']==1080 and plan['additional_owned_seconds_requested']==0
stamp=datetime.now(timezone.utc).isoformat();wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
for job in ctl['jobs']:
    v=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256']
    job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
status='REAL_ATTEMPT_INNER_GUARD_FAILURE_REPAIRED_415_TESTS_RETRY_NEEDS_ATTEMPT'
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=owned,total_processing_seconds_charged=owned,
    owned_seconds_remaining=remaining,retained_failed_owners=1,tests_passed=415,tests_skipped=0,full_suite_rerun=True,
    new_terrain_attempts=1,completed_terrain_candidates=0,new_layouts=0,source_admissions=0,unused_layouts=1)
save(D/'CONTROL.json',ctl)
next_work='Author decision on one additional real attempt using1080 existing seconds,3GB existing storage and the unused approved layout. Carry the415-test pass only with exact source/file-set identity; same controls/seed/bounds, no automatic retry.'
record=R/'ChatGPT/world_model/FULL_FRAME_REQUESTED_PATH_TEST_2026-11-14.md';base=record.read_bytes().split(b'\nWall-clock: pending')[0]
pointer=('**14 November - real attempt stopped on missed inner cap; scope propagation repaired and415 tests pass.** '
    'Attempt18 reached final initial-witness validation, then refused at an unpropagated262144-cell guard after147.543198 seconds, peak3,846,811,648 bytes. No completed terrain/checkpoint was saved. '
    'The same defect reproduces at262656 analytical cells. The repair passes the already validated limit into the final checker, preserving defaults and numerical behavior. '
    'A complete263169-cell analytical constructor now passes; fresh full local suite415 tests, zero skips, all10945 pre-run identities/file set match. '
    'The earlier413-test pass and failed real receipt remain. Eight owners close, one real failure; no retry, layout, acquisition or admission. '
    f'{remaining:.2f} owned seconds remain. Attempts18/18; layouts195/allowance156 preserve historical40 overrun and one unused approved layout. '
    'The new1080-second proposal asks for one attempt only, using existing time/storage/layout; pending/uncredited. '
    'Full LP, missing banks, final shoreline and scientific holds remain. Record: ChatGPT/world_model/FULL_FRAME_REQUESTED_PATH_TEST_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=8,retained_failed_owners=1,administrative_failed_launches=0,
    wall_seconds_since_reservation=wall,owned_seconds_charged=owned,total_processing_seconds_charged=owned,remaining_seconds=remaining,
    fresh_tests_passed=415,skips=0,full_suite_rerun=True,local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),
    new_terrain_attempts=1,completed_terrain_candidates=0,new_layouts=0,unused_approved_layouts=1,source_admissions=0,newly_qualified_banks=0,
    full_lp_plate_held=True,production_manifest_unchanged=True,prior_rr14_acceptance_preserved=True,prior_retention_audit_preserved=True,reclaimed_bytes=0,next=next_work)
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'README.md',R/'ChatGPT/world_model/attestations/README.md',R/'ChatGPT/world_model/TESTING.md'}|{R/x for x in docs}|{
    R/'ChatGPT/world_model/district_carver.py',R/'ChatGPT/world_model/drainage_contracts.py',R/'ChatGPT/world_model/tests/test_scoped_requested_execution.py'}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed resources\n\nEight owners closed, including the retained real-attempt failure. Charged **{owned:.9f} processing seconds** and **{charge:,} conservatively inventoried bytes**. '
        f'Remaining: **{remaining:.2f} seconds and {capacity-charge:,} output bytes**. '
        'Attempts18/18 are exhausted. Layouts195/allowance156 preserve the historical40 overrun and one unused approved layout. '
        'Fresh415-test local pass, zero skips. No real retry or saved-output verification/render occurred. No deletion or move. '
        'The pending proposal requests one attempt only; no added time, storage or layout credit.\n\n'
        f'Wall-clock since approval: {wall:.3f} seconds. Files inventoried: {len(entries)+2}. '
        'Product value: actual full-frame launch exposed and isolated an inner scope defect; the tested repair and unchanged-input retry proposal are ready.\n')
    write(record,base+tail.encode());row=next(v for v in entries if v['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
    raw=(json.dumps(summary,indent=2)+'\n').encode();payload=sum(v['bytes'] for v in entries)+len(raw)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],inventory_bytes=size,new_payload_bytes=payload,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and payload==charge:break
    size=actual;charge=sum(v['bytes'] for v in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<ctl['reservation_output_bytes'] and capacity-charge>=plan['existing_output_reservation_bytes']
j['owners'].extend(owners);j['new_owned_seconds']+=owned
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']+j.get('non_owner_advisory_seconds_charged',0)
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=owned;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+owned,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+owned,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-owned,2)
j['candidate_attempts_used']+=1;cl['terrain_attempts_remaining']=0
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
cl['layout_note']+=' | fu14: attempt18 failed at inner guard; no layout used. One approved layout remains; historical40 overrun unchanged.'
j['full_frame_requested_test_20261114']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),attestation=str(attp),pending_retry=str(D/'NEXT_ROUND_PLAN.json'),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and [sha(lp),sha(rp)]==before
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret.update(current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp,included_in_audit_closing_baseline=False));save(rp,ret)
print(json.dumps(summary,indent=2))
