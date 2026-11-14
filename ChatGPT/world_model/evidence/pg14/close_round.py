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
    temporary=p.with_name(p.name+'.pgclose.tmp')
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
assert len(ledger['owners'])==1147 and balance['owned_seconds_remaining']==8.54
assert balance['new_output_bytes_remaining']==605316270
assert ledger['candidate_attempts_used']==ledger['candidate_attempts_max']==20
assert balance['comparison_layouts_used_cumulative']==197 and balance['comparison_layouts_remaining']==0
assert allowance['comparison_layouts_cumulative_ceiling']==157
attestation_path=R/'ChatGPT/world_model/attestations/20261114_pg14_local.json'
attestation=read(attestation_path)
assert attestation['passed'] and attestation['tests_run']==435 and not attestation['skips'] and attestation['full_suite_rerun']
for row in attestation['files']:assert sha(R/row['path'])==row['sha256'],row['path']
inputs=read(D/'TEST_INPUTS.json')
actual_files=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*inputs['pathspecs']],cwd=R).decode('utf-8').strip('\0').split('\0')))
assert actual_files==[v['path'] for v in inputs['files']]
for row in inputs['files']:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
owners=[]
for job in ctl['jobs']:
    result_path=D/(job['id']+'_owner.result.json');result=read(result_path)
    assert result['accounting']['active_processes']==0 and result['elapsed_seconds']<=600
    assert result['exit_code']==(1 if job['id'] in ('probe_r1','probe_r2') else 0)
    assert not any(v.get('result')==str(result_path) for v in ledger['owners'])
    assert sha(R/job['worker'])==job['sha256']
    owners.append(dict(result=str(result_path),seconds=result['elapsed_seconds'],state=result['state'],
        exit_code=result['exit_code'],active_processes=0,
        peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],
        source='codex_request_guided_path_tests',authority='standing_short_test_20261114'))
    job.update(status=result['state'],elapsed_seconds=result['elapsed_seconds'])
assert len(owners)==7 and ctl['unowned_failed_launch_seconds']==0.2320487
owned=sum(v['seconds'] for v in owners)
advisory=1.6863519+0.2730697+0.3165756
administrative=ctl['unowned_failed_launch_seconds']
ordinary_remaining=round(ctl['ordinary_non_test_seconds_start']-advisory-administrative,2)
assert ordinary_remaining>=0
stamp=datetime.now(timezone.utc).isoformat()
status='REQUEST_GUIDED_COMPONENT_REPAIRED_REAL_MORPHOLOGY_UNPROVEN'
next_work=('Use a small failure fixture for the saved shallow-baseline/fixed-anchor regime. '
    'Require old banding to reproduce, then complete drainage, exact controls and unchanged slope/Hurst ranges before another real attempt. '
    'Standing 600-second short-test authority already covers the next bounded test.')
ctl.update(status=status,closed_utc=stamp,owned_test_seconds_charged=owned,
    known_advisory_seconds_charged=advisory,administrative_failure_seconds_charged=administrative,total_known_processing_seconds_charged=owned+advisory+administrative,
    ordinary_non_test_seconds_remaining=ordinary_remaining,retained_failed_owners=2,
    unreconciled_advisory_receipts=6,tests_passed=435,tests_skipped=0,full_suite_rerun=True)
save(D/'CONTROL.json',ctl)
save(D/'ADVISORY_RECEIPT.json',dict(design_and_review_known_seconds=1.6863519,
    independent_verifier_preparation_known_seconds=0.2730697,test_preparation_known_seconds=0.3165756,
    total_known_seconds=advisory,unreconciled_receipts=6,
    unreconciled='Six read-only shell durations were unavailable from agent receipts. Rounded outer orchestration times are not substituted for exact shell timing.',
    numerical_execution_outside_owners=False))
record=R/'ChatGPT/world_model/REQUEST_GUIDED_PATH_REPAIR_2026-11-14.md';assert not record.exists()
base=(D/'WORK_RECORD_TEMPLATE.md').read_bytes()
pointer=(f'**14 November - request-guided component paths repaired; real morphology remains held.** '
    'Opt-in v146 preserves feasible clipped requests or proposes one request-floor forest, closes it against the original minimax intervals and retains it only for strictly lower float32 squared error without worse maximum error. '
    'The pd14 outlier changes one cell rather than 186 and attains SSE 9216. Flat/tilted fixtures improve. The 66049-cell component reduces initialization squared error 14.8 percent; both prior/new versions already meet the four original ranges, so real banding is not proved repaired. '
    'Independent controls, physical budgets, all edges/routes and same-referee morphology verify. All 22 adapter fields match the prototype and resume exactly. '
    f'Fresh full suite 435 tests, zero skips; all {len(inputs["files"])} identities/file set match. Seven owners close, including startup and metric-grid preflight failures. '
    f'Actual test usage {owned:.6f} seconds is charged under standing 600-second authority. Known preparation {advisory:.7f} seconds leaves {ordinary_remaining:.2f} ordinary non-test seconds; six unavailable read durations remain explicit. '
    'No small time request, new terrain/layout/source or full-size release. Real-unit schemas and the helper guard refuse the new path above component scope. Attempts 20/20; layouts 197/allowance 157 preserve historical 40 overrun. Full LP held. '
    'Record: ChatGPT/world_model/REQUEST_GUIDED_PATH_REPAIR_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(path,bom+pointer.encode()+nl*2+raw[len(bom):])
index=R/'ChatGPT/world_model/attestations/README.md';raw=index.read_bytes()
line=next(v for v in raw.splitlines() if v.startswith(b'Current evidence:'))
new=(f'Current evidence: [14 November pg14 fresh local pass](20261114_pg14_local.json), 435 tests with zero skips under all {len(inputs["files"])} pre-run identities and complete input set. '
    'Seven new regressions cover request-guided component paths, exact defaults, guards and stored custody. Independent complete-field checks pass; all 22 adapter fields match the frozen prototype. '
    'Both old/new manufactured components meet unchanged scalar ranges; real morphology remains unproved. Prior mg14 and earlier evidence remain unchanged.').encode()
write(index,raw.replace(line,new,1))
testing=R/'ChatGPT/world_model/TESTING.md'
write(testing,testing.read_bytes()+b'\n\n`test_request_guided_paths.py` adds seven regressions for explicit request-floor guidance: exact physical clipping, controlled baseline comparisons, fixed-anchor fallback, unchanged defaults/nulls, invalid options and component-size refusal, and actual checkpoint/resume/custody with real-route refusal. The pg14 complete local pass is 435 tests, zero skips. Independent checks cover all saved edges and physical budgets; all 22 adapter fields match the prototype. Both old/new manufactured components already pass the original ranges, so this is not a regression reproduction or repair of real banding. Exact-clipped guidance returns physically closed intervals; other branches return minimax-closed intervals. The returned height still respects the previous maximum error in every case.\n')
O.mkdir()
for number,path in enumerate((ledger_path,retention_path)):shutil.copy2(path,O/f'before_{number}_{path.name}')
summary=dict(written_utc=stamp,owners_reconciled=7,retained_failed_owners=2,
    owned_test_seconds_charged=owned,known_advisory_seconds_charged=advisory,administrative_failure_seconds_charged=administrative,
    total_known_processing_seconds_charged=owned+advisory+administrative,ordinary_non_test_seconds_remaining=ordinary_remaining,
    unreconciled_advisory_receipts=6,standing_short_test_ceiling_seconds=600,
    additional_legacy_seconds_credited=0,unused_test_time_banked=False,
    tests_passed=435,skips=0,full_suite_rerun=True,local_attestation=attestation_path.relative_to(R).as_posix(),
    local_attestation_sha256=sha(attestation_path),new_terrain_attempts=0,new_layouts=0,
    source_admissions=0,newly_qualified_banks=0,full_lp_plate_held=True,production_manifest_unchanged=True,
    reclaimed_bytes=0,next=next_work)
write(record,base)
extra=['README.md','ChatGPT/world_model/TESTING.md','ChatGPT/world_model/attestations/README.md',
       'ChatGPT/world_model/district_carver.py','ChatGPT/world_model/drainage_contracts.py',
       'ChatGPT/world_model/tests/test_request_guided_paths.py',
       'v3_new_world/modeling/scripts/l3_plains_stage_v146.py',
       'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v146.py']
paths={p for p in D.rglob('*') if p.is_file()}|{record,attestation_path}|{R/rel for rel in docs+extra}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
inventory_path,summary_path=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0
capacity=balance['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed resources\n\nSeven owned jobs charged {owned:.9f} test seconds under the standing 600-second-per-test ceiling; '
          f'known advisory preparation charged {advisory:.7f} ordinary seconds; the retained administrative preparation failure adds {administrative:.7f} seconds. Six review/test-preparation read durations remain unavailable, not zero. '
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
ledger['non_owner_advisory_records'].append(dict(path=str(D/'ADVISORY_RECEIPT.json'),seconds=advisory,unreconciled_read_receipts=6))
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
ledger['request_guided_path_repair_20261114']=dict(record=str(record),checkpoint=str(summary_path),inventory=str(inventory_path),attestation=str(attestation_path),next=next_work)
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
