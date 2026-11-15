"""Close short-test owners through the existing inventory and ledger protocol.

Actual test seconds remain charged, but are authorized by the standing per-job
ceiling rather than subtracted from the legacy non-test balance. No time bank.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,raw):
    temporary=p.with_name(p.name+'.bfclose.tmp')
    with temporary.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(temporary,p)
def save(p,value):
    old=p.read_bytes() if p.exists() else b''
    raw=(json.dumps(value,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
ctl=read(D/'CONTROL.json');assert not ctl.get('closed_utc') and not O.exists()
ledger_path=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
retention_path=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(ledger_path),sha(retention_path)]
assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']]
ledger,retention=read(ledger_path),read(retention_path)
production_plan=ledger['production_focused_plan_20261106']
allowance=production_plan['allowance_replacement_20261108'];balance=allowance['close_20261109']
assert len(ledger['owners'])==1154 and balance['owned_seconds_remaining']==6.03
assert balance['new_output_bytes_remaining']==584883756
assert ledger['candidate_attempts_used']==ledger['candidate_attempts_max']==20
assert balance['comparison_layouts_used_cumulative']==197 and balance['comparison_layouts_remaining']==0
assert allowance['comparison_layouts_cumulative_ceiling']==157
identity=read(D/'checks_r1/out/IDENTITY.json');assert identity['passed'] and not identity['full_suite_rerun']
old_attestation_path=R/identity['carried_attestation']['path']
assert sha(old_attestation_path)==identity['carried_attestation']['sha256']
old_attestation=read(old_attestation_path)
for row in old_attestation['files']:assert sha(R/row['path'])==row['sha256'],row['path']
inputs_path=D.parent/'pg14/TEST_INPUTS.json';inputs=read(inputs_path)
actual_files=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*inputs['pathspecs']],cwd=R).decode('utf-8').strip('\0').split('\0')))
assert actual_files==[v['path'] for v in inputs['files']]
for row in inputs['files']:assert sha(R/row['path'])==row['sha256'],row['path']
verification=read(D/'verify_r2/out/VERIFY.json');assert verification['passed']
comparison=read(D/'compare_r1/out/REPORT.json');assert comparison['passed'] and not comparison['morphology_ranges_met']
assert comparison['comparison']['changed_initial_cells']==comparison['comparison']['changed_final_cells']==0
attestation_path=R/'ChatGPT/world_model/attestations/20261114_bf14_local.json';assert not attestation_path.exists()
attestation=dict(old_attestation)
receipts=[old_attestation_path,inputs_path,D/'checks_r1/out/IDENTITY.json',D/'checks_r1_owner.result.json',
          D/'verify_r2/out/VERIFY.json',D/'verify_r2_owner.result.json',D/'verify_r1_owner.result.json',D/'verify_r1/out/FAILURE.txt',D/'baseline_r1/out/REPORT.json',
          D/'compare_r1/out/REPORT.json',D/'baseline_r1/out/CONFIG.json',D/'compare_r1/out/COMPARISON_INPUTS.json']
attestation.update(written_utc=datetime.now(timezone.utc).isoformat(),full_suite_rerun=False,
    carried_from=dict(path=old_attestation_path.relative_to(R).as_posix(),sha256=sha(old_attestation_path)),
    source_identity_authority='All 10953 prior tested inputs and the complete file set match before publication; evidence-only changes.',
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in receipts],
    new_comparison_passed=True,morphology_repair_passed=False,
    limits_of_claim='435-test pass carried from pg14, not rerun. Fresh owned numerical comparison reproduces the failure symptoms; v146 returns unchanged failed morphology. No production edit, terrain attempt, layout or full-size release.')
assert attestation['passed'] and attestation['tests_run']==435 and not attestation['skips']
save(attestation_path,attestation)
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
owners=[]
for job in ctl['jobs']:
    result_path=D/(job['id']+'_owner.result.json');result=read(result_path)
    assert result['accounting']['active_processes']==0 and result['elapsed_seconds']<=600
    assert result['exit_code']==(1 if job['id']=='verify_r1' else 0)
    assert not any(v.get('result')==str(result_path) for v in ledger['owners'])
    assert sha(R/job['worker'])==job['sha256']
    owners.append(dict(result=str(result_path),seconds=result['elapsed_seconds'],state=result['state'],
        exit_code=result['exit_code'],active_processes=0,
        peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],
        source='codex_banding_failure_fixture_tests',authority='standing_short_test_20261114'))
    job.update(status=result['state'],elapsed_seconds=result['elapsed_seconds'])
assert len(owners)==6 and ctl['unowned_failed_launch_seconds']==0
owned=sum(v['seconds'] for v in owners)
advisory_receipt=read(D/'ADVISORY_RECEIPT.json');advisory=advisory_receipt['total_known_seconds']
administrative=ctl['unowned_failed_launch_seconds']
ordinary_remaining=round(ctl['ordinary_non_test_seconds_start']-advisory-administrative,2)
assert ordinary_remaining>=0
stamp=datetime.now(timezone.utc).isoformat()
status='BANDING_FIXTURE_REPRODUCED_V146_UNCHANGED_FAILURE'
next_work=('Trace the 127 initial request-floor topology interval conflicts on the frozen bf14 fixture. '
    'Distinguish proposal-specific obstruction from global infeasibility while preserving controls, physical bounds and original morphology ranges. '
    'Do not propose another real attempt until the failure fixture drains and passes those unchanged ranges. '
    'The next bounded diagnostic is covered by standing 600-second short-test authority.')
ctl.update(status=status,closed_utc=stamp,owned_test_seconds_charged=owned,
    known_advisory_seconds_charged=advisory,administrative_failure_seconds_charged=administrative,total_known_processing_seconds_charged=owned+advisory+administrative,
    ordinary_non_test_seconds_remaining=ordinary_remaining,retained_failed_owners=1,
    unreconciled_advisory_receipts=0,tests_passed=435,tests_skipped=0,full_suite_rerun=False)
save(D/'CONTROL.json',ctl)
record=R/'ChatGPT/world_model/SHALLOW_BASELINE_FAILURE_FIXTURE_2026-11-14.md';assert not record.exists()
base=(D/'WORK_RECORD_TEMPLATE.md').read_bytes()
pointer=(f'**14 November - shallow-baseline failure reproduced; v146 leaves it unchanged.** '
    'The frozen 177317-cell analytical fixture uses measured real-frame gradients, one pilot anchor and a 21-cell fixed collar. '
    'The requested field meets all four existing ranges, while v145 and v146 return identical initial/final heights with median slope 0.139953 degrees and Hurst 0.086073, both below range. '
    'Initial witnesses are 71.07 percent southeast; 82.17 percent of interior constraints are near binding, all using half the baseline fall. Final raw straight runs reach 8.914 km. '
    'This reproduces numerical failure symptoms, not exact real-frame appearance. v146 rejects its initial proposal at 127 conflicting interval cells and its final proposal for worse squared error. '
    'Independent saved-field controls, physical budgets, witness drops/routes, raw drainage, slope and same-referee morphology verify. '
    f'The 435-test zero-skip local pass carries under all {len(inputs["files"])} exact identities/file set; no fresh full suite or production change. '
    f'Six owners, including one retained metric-precision verifier failure, charge {owned:.6f} actual test seconds under standing 600-second authority; {ordinary_remaining:.2f} ordinary non-test seconds remain. '
    'No new terrain, layout, source or full-size release. Attempts 20/20; layouts 197/allowance 157 retain historical 40 overrun. '
    'Next: diagnose the 127 topology conflicts on this fixed regression before any further real attempt. Full LP held. '
    'Record: ChatGPT/world_model/SHALLOW_BASELINE_FAILURE_FIXTURE_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(path,bom+pointer.encode()+nl*2+raw[len(bom):])
index=R/'ChatGPT/world_model/attestations/README.md';raw=index.read_bytes()
line=next(v for v in raw.splitlines() if v.startswith(b'Current evidence:'))
new=(f'Current evidence: [14 November bf14 carried local pass](20261114_bf14_local.json), 435 tests with zero skips under all {len(inputs["files"])} unchanged identities and complete input set. '
    'No fresh full suite or production edit. Fresh independent checks verify the frozen banding failure comparison; v146 returns the same failed terrain as v145. '
    'The original pg14 fresh pass remains unchanged.').encode()
write(index,raw.replace(line,new,1))
testing=R/'ChatGPT/world_model/TESTING.md'
write(testing,testing.read_bytes()+b'\n\nThe evidence-only bf14 shallow-baseline comparison freezes measured-gradient controls before running v145 and v146. It reproduces below-range slope/Hurst and long straight drainage; v146 falls back to identical failed heights. The 435-test pg14 pass is carried only under all 10953 unchanged identities and complete file set. Fresh independent saved-field checks are separate owned jobs, not a fresh full-suite claim. See SHALLOW_BASELINE_FAILURE_FIXTURE_2026-11-14.md.\n')
readme=R/'README.md';raw=readme.read_bytes();nl=b'\r\n' if b'\r\n' in raw else b'\n'
heading=b'## Current capabilities'+nl
assert raw.count(heading)==1
update=('The [shallow-baseline failure comparison](ChatGPT/world_model/SHALLOW_BASELINE_FAILURE_FIXTURE_2026-11-14.md) now reproduces the held terrain failure numerically in a 177,317-cell analytical fixture. The requested surface meets the original ranges, but v145 and v146 return identical failed slope/Hurst and long straight drainage. The new path proposal conflicts at 127 interval cells and falls back safely. Controls, bounds and ranges remain unchanged; the next repair must pass this frozen regression before another real attempt. No new production release or visual acceptance.').encode()
write(readme,raw.replace(heading,heading+nl+update+nl,1))
O.mkdir()
for number,path in enumerate((ledger_path,retention_path)):shutil.copy2(path,O/f'before_{number}_{path.name}')
summary=dict(written_utc=stamp,owners_reconciled=6,retained_failed_owners=1,
    owned_test_seconds_charged=owned,known_advisory_seconds_charged=advisory,administrative_failure_seconds_charged=administrative,
    total_known_processing_seconds_charged=owned+advisory+administrative,ordinary_non_test_seconds_remaining=ordinary_remaining,
    unreconciled_advisory_receipts=0,standing_short_test_ceiling_seconds=600,
    additional_legacy_seconds_credited=0,unused_test_time_banked=False,
    tests_passed=435,skips=0,full_suite_rerun=False,local_attestation=attestation_path.relative_to(R).as_posix(),
    local_attestation_sha256=sha(attestation_path),new_terrain_attempts=0,new_layouts=0,
    source_admissions=0,newly_qualified_banks=0,full_lp_plate_held=True,production_manifest_unchanged=True,
    reclaimed_bytes=0,next=next_work)
write(record,base)
extra=['README.md','ChatGPT/world_model/TESTING.md','ChatGPT/world_model/attestations/README.md']
paths={p for p in D.rglob('*') if p.is_file()}|{record,attestation_path}|{R/rel for rel in docs+extra}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
inventory_path,summary_path=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0
capacity=balance['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed resources\n\nSix owned jobs, including the retained first verification failure, charged {owned:.9f} test seconds under the standing 600-second-per-test ceiling; '
          f'known advisory preparation charged {advisory:.7f} ordinary seconds. Advisory read durations and the unavailable patch-tool duration are disclosed in ADVISORY_RECEIPT.json; no numerical work ran outside owners. '
          f'Charged {charge:,} retained bytes; {capacity-charge:,} bytes remain. The finite non-test balance is {ordinary_remaining:.2f} seconds and does not block authorized short tests. '
          'No new attempt, layout, storage credit, deletion or move. Attempts 20/20 and layouts 197/allowance 157 remain exhausted.\n')
    write(record,base+tail.encode())
    row=next(v for v in entries if v['path']==record.relative_to(R).as_posix())
    row.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
    raw=(json.dumps(summary,indent=2)+'\n').encode();payload=sum(v['bytes'] for v in entries)+len(raw)+size
    save(inventory_path,dict(written_utc=stamp,files=entries+[dict(path=summary_path.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],
        inventory_bytes=size,new_payload_bytes=payload,active_owners_uncharged=[]))
    actual=inventory_path.stat().st_size
    if actual==size and payload==charge:break
    size=actual;charge=sum(v['bytes'] for v in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(summary_path,raw);assert 0<charge<ctl['reservation_output_bytes']
ledger['owners'].extend(owners);ledger['new_owned_seconds']+=owned
ledger['unowned_failed_launch_seconds']+=administrative
ledger['non_owner_advisory_seconds_charged']=ledger.get('non_owner_advisory_seconds_charged',0)+advisory
ledger['non_owner_advisory_records'].append(dict(path=str(D/'ADVISORY_RECEIPT.json'),seconds=advisory,unreconciled_read_receipts=0))
ledger['new_execution_seconds_charged']=ledger['new_owned_seconds']+ledger['unowned_failed_launch_seconds']+ledger['non_owner_advisory_seconds_charged']
ledger['new_execution_seconds_remaining']=ledger['new_owned_seconds_cap']-ledger['new_execution_seconds_charged']
production_plan['charged_seconds_this_cycle']+=owned+advisory+administrative
production_plan['execution_remaining_seconds']=ledger['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle']=round(balance['charged_seconds_receiving_join_cycle']+owned+advisory+administrative,2)
balance['owned_seconds_remaining']=ordinary_remaining
allowance['charged_since_approval_seconds']=round(allowance['charged_since_approval_seconds']+owned+advisory+administrative,2)
allowance['owned_seconds_remaining_at_record']=round(allowance['owned_seconds_remaining_at_record']-advisory-administrative,2)
policy=ledger['standing_short_test_policy_20261114'];policy['actual_usage_seconds']+=owned
policy.update(ordinary_non_test_seconds_remaining=ordinary_remaining,latest_checkpoint=str(summary_path),
    legacy_cumulative_cap_fields_are_not_short_test_authority=True)
ledger['new_cycle_payload_bytes']+=charge;ledger['new_payload_inventories'].append(str(inventory_path))
balance['new_output_bytes_this_cycle']+=charge;balance['new_output_bytes_remaining']-=charge
allowance['new_output_bytes_remaining_at_record']-=charge
ledger['shallow_baseline_failure_fixture_20261114']=dict(record=str(record),checkpoint=str(summary_path),inventory=str(inventory_path),attestation=str(attestation_path),next=next_work)
ledger['qualification_round_20261110']['next']=next_work
ledger['status']=production_plan['status']=status;ledger['written_utc']=stamp
free=shutil.disk_usage(R).free
assert free>=ledger['min_free_bytes'] and [sha(ledger_path),sha(retention_path)]==before
save(ledger_path,ledger)
retention['new_payload_bytes_since_audit']+=charge
retention.update(current_free_disk_bytes=free,written_utc=stamp)
retention['reconciled_run_records'].append(dict(inventory=str(inventory_path),sha256=sha(inventory_path),new_payload_bytes=charge,
    new_file_count=len(entries)+2,written_utc=stamp,included_in_audit_closing_baseline=False))
save(retention_path,retention)
print(json.dumps(summary,indent=2))
