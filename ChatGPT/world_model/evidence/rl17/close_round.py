"""Close the explicitly released real comparison once, preserving all receipts.

Reuse hp17 close: guarded atomic publication, stable byte inventory including
positive growth, current full-suite snapshot. Storage was credited by release.py;
this close only charges actual retention and consumes the one attempt/layout.
"""
from datetime import datetime,timezone
import copy,hashlib,json,os,runpy,shutil
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def encode(data,previous=b''):
    raw=(json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode('utf-8')
    if b'\r\n' in previous:raw=raw.replace(b'\n',b'\r\n')
    return (b'\xef\xbb\xbf' if previous.startswith(b'\xef\xbb\xbf') else b'')+raw
def write(path,raw):
    temp=path.with_name(path.name+'.rl17.tmp')
    with temp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(temp,path)
assert not O.exists(),'Fresh close required; inspect any partial publication before retrying'
lp=D.parent/'LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
oldl,oldr=lp.read_bytes(),rp.read_bytes();ledger,retention=read(lp),read(rp)
assert encode(ledger,oldl)==oldl and encode(retention,oldr)==oldr
release=ledger['level_real_release_20261117']
assert release['credited_once'] and release['credited_output_bytes']==700000000 and release['state']=='RELEASED_NOT_STARTED'
assert 'level_real_comparison_20261117' not in ledger
tests=read(D.parent/'hp17/tests_r2/out/TESTS.json')
snapshot=runpy.run_path(str(D.parent/'ri16/tests.py'))['snapshot']
assert tests['passed'] and tests['tests']==484 and tests['skipped']==0
assert snapshot(R)==tests['snapshot_before']==tests['snapshot_after']
ctl=read(D/'CONTROL.json');assert ctl['attempts_started']==ctl['layouts_started']==1
verify=read(D/'verify_r1/out/VERIFY.json');render=read(D/'render_r1/out/RENDER.json')
assert verify['passed'] and verify['referee_passed'] and render['passed'] and render['image_saved']
assert sha(D/'render_r1/out/REVIEW.png')==render['image_sha256']
entry=read(D/'candidate_r1/out/journal/commit-000001.json')
blob=D/'candidate_r1/out/journal'/entry['blob']['path']
assert sha(blob)==entry['blob']['sha256']==verify['candidate_blob_sha256']
assert sha(D/'candidate_r1/out/REPORT.json')==verify['candidate_report_sha256']
assert entry['state']==read(D/'candidate_r1/out/REPORT.json')
assert sha(D/'REQUEST.json')==read(D/'APPROVAL.json')['request']['sha256']
refs=read(D.parent/'hp17/refresh_r1/out/DESCRIPTORS.json')
for info in refs['inputs']+refs['code']+[refs['manifest'],refs['profile']]:assert sha(R/info['path'])==info['sha256'],info['path']
owners=[]
for start in sorted(D.glob('*_owner.start.json')):
    result_path=start.with_name(start.name.replace('.start.','.result.'));result=read(result_path)
    candidate=start.name.startswith('candidate_');wall=900 if candidate else 600;memory=17179869184 if candidate else 4294967296
    assert result['accounting']['active_processes']==0 and result['elapsed_seconds']<=wall
    assert result['accounting']['applied_memory_limit_bytes']==memory
    assert not any(row.get('result')==str(result_path) for row in ledger['owners'])
    owners.append(dict(result=str(result_path),seconds=result['elapsed_seconds'],state=result['state'],exit_code=result['exit_code'],active_processes=0,
        peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],source='codex_level_real_comparison',authority='author_D38_attempt23' if candidate else 'standing_short_test_20261114'))
assert len(owners)==6 and sum(row['exit_code']!=0 for row in owners)==1
assert read(D/'layoutcheck_r1_owner.result.json')['exit_code']==1
owned=sum(row['seconds'] for row in owners);test_seconds=sum(row['seconds'] for row in owners if row['authority']=='standing_short_test_20261114')
plan=ledger['production_focused_plan_20261106'];allowance=plan['allowance_replacement_20261108'];balance=allowance['close_20261109']
assert balance['owned_seconds_remaining']==.83
assert ledger['candidate_attempts_used']==22 and ledger['candidate_attempts_max']==23
assert balance['comparison_layouts_used_cumulative']==198 and allowance['comparison_layouts_cumulative_ceiling']==159
assert balance['new_output_bytes_remaining']==870966889 and balance['comparison_layouts_remaining']==1
free=shutil.disk_usage(R).free;assert free>=ledger['min_free_bytes']
stamp=datetime.now(timezone.utc).isoformat();O.mkdir()
(O/'before_ledger.json').write_bytes(oldl);(O/'before_retention.json').write_bytes(oldr)
paths=sorted(p for p in D.rglob('*') if p.is_file());handoff=R/'CEAROI_CODEX_TO_CLAUDE_HANDOFF_2026-11-17.md';paths.append(handoff)
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in paths]
growth=[]
for baseline in read(D/'BEFORE.json'):
    name=baseline['path'];old=(D/'before'/name.replace('/','__')).read_bytes();assert len(old)==baseline['bytes'] and hashlib.sha256(old).hexdigest()==baseline['sha256']
    path=R/name;growth.append(dict(path=name,before_bytes=len(old),bytes=path.stat().st_size,charged_growth=max(0,path.stat().st_size-len(old)),sha256=sha(path)))
release_growth=max(0,len(oldl)-(D/'before/release_ledger.json').stat().st_size)
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json'
inventory_raw=encode(dict(written_utc=stamp,files=entries,tracked_growth=growth,release_ledger_growth_bytes=release_growth,
    note='Only new retained files and positive task-file growth; source and historical terrain blobs are not recharged.'))
base_charge=sum(v['bytes'] for v in entries)+sum(v['charged_growth'] for v in growth)+len(inventory_raw)+release_growth
summary=dict(written_utc=stamp,state='CLOSED',owners=len(owners),owned_seconds=owned,owned_test_seconds=test_seconds,
    released_attempt_seconds=owned-test_seconds,tests=484,skips=0,carried_full_suite='hp17/tests_r2',base_revision=tests['revision'],tested_source_snapshot=tests['snapshot_after'],
    source_changes_uncommitted=True,publication_attestation=False,retained_failures=['layoutcheck_r1: startup failure before worker output; cause not localized; initialization reordered; layoutcheck_r2 passed without image'],
    candidate_attempt=23,candidate_status=verify['status'],saved_verification_passed=True,referee_passed=True,scientific_acceptance=False,
    image=str(D/'render_r1/out/REVIEW.png'),handoff=str(handoff),new_attempts=1,new_layouts=1,automatic_retries=0,no_new_sources=True,
    attempts_used=23,attempts_allowed=23,layouts_used=199,layouts_allowed=159,historical_layout_overrun=40,
    ordinary_non_test_seconds_remaining=.83,storage_release_credited_by='release.py once, before launch; not credited at close',
    nonowner_reading_editing_time='Unmeasured; disclosed, not charged as numerical execution',audit_20261116='Separate prior audit receipt/payload remains uncharged; not included in this close',
    new_payload_bytes=0,remaining_output_bytes=0)
next_work='Claude handoff written. Author review of existing attempt-23 comparison remains; preserve form/ranges. Attempt/layout releases exhausted; no retry. Diagnose saved fields within actual scoped instructions.'
ledger['owners'].extend(owners);ledger['new_owned_seconds']+=owned
ledger['new_execution_seconds_charged']=ledger['new_owned_seconds']+ledger['unowned_failed_launch_seconds']+ledger['non_owner_advisory_seconds_charged']
ledger['new_execution_seconds_remaining']=ledger['new_owned_seconds_cap']-ledger['new_execution_seconds_charged']
plan['charged_seconds_this_cycle']+=owned;plan['execution_remaining_seconds']=ledger['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle']=round(balance['charged_seconds_receiving_join_cycle']+owned,2)
allowance['charged_since_approval_seconds']=round(allowance['charged_since_approval_seconds']+owned,2)
ledger['standing_short_test_policy_20261114']['actual_usage_seconds']+=test_seconds
ledger['standing_short_test_policy_20261114']['latest_checkpoint']=str(sp)
ledger['candidate_attempts_used']=23;balance['comparison_layouts_used_cumulative']=199;balance['comparison_layouts_remaining']=0
release.update(state='CONSUMED_CLOSED',checkpoint=str(sp),storage_credit_repeated_at_close=False)
ledger['new_payload_inventories'].append(str(ip))
ledger['level_real_comparison_20261117']=dict(checkpoint=str(sp),inventory=str(ip),record=str(handoff),authority='Author D-38 and D-39',next=next_work)
ledger['status']=plan['status']='ATTEMPT23_VERIFIED_UNREVIEWED_CLAUDE_HANDOFF_WRITTEN'
ledger['qualification_round_20261110']['next']=next_work;ledger['written_utc']=stamp
retention.update(current_free_disk_bytes=free,written_utc=stamp)
retention['reconciled_run_records'].append(dict(inventory=str(ip),sha256=hashlib.sha256(inventory_raw).hexdigest(),new_payload_bytes=0,new_file_count=len(entries)+2,written_utc=stamp,included_in_audit_closing_baseline=False))
charge=base_charge
for _ in range(12):
    final_l,final_r=copy.deepcopy(ledger),copy.deepcopy(retention)
    fa=final_l['production_focused_plan_20261106']['allowance_replacement_20261108'];fb=fa['close_20261109']
    final_l['new_cycle_payload_bytes']+=charge;fb['new_output_bytes_this_cycle']+=charge;fb['new_output_bytes_remaining']-=charge;fa['new_output_bytes_remaining_at_record']-=charge
    final_r['new_payload_bytes_since_audit']+=charge;final_r['reconciled_run_records'][-1]['new_payload_bytes']=charge
    summary.update(new_payload_bytes=charge,remaining_output_bytes=fb['new_output_bytes_remaining'])
    lr,rr=encode(final_l,oldl),encode(final_r,oldr);sr=encode(summary)
    actual=base_charge+len(sr)+max(0,len(lr)-len(oldl))+max(0,len(rr)-len(oldr))
    if actual==charge:break
    charge=actual
else:raise AssertionError('Accounting metadata byte count did not converge')
assert summary['remaining_output_bytes']>0 and charge<700000000
assert lp.read_bytes()==oldl and rp.read_bytes()==oldr
write(ip,inventory_raw);write(lp,lr);write(rp,rr);write(sp,sr)
print(json.dumps(summary,indent=2))
