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
    temporary=p.with_name(p.name+'.mgclose.tmp')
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
assert len(ledger['owners'])==1142 and balance['owned_seconds_remaining']==17.81
assert balance['new_output_bytes_remaining']==614912407
assert ledger['candidate_attempts_used']==ledger['candidate_attempts_max']==20
assert balance['comparison_layouts_used_cumulative']==197 and balance['comparison_layouts_remaining']==0
assert allowance['comparison_layouts_cumulative_ceiling']==157
attestation_path=R/'ChatGPT/world_model/attestations/20261114_mg14_local.json'
attestation=read(attestation_path)
assert attestation['passed'] and attestation['tests_run']==428 and not attestation['skips'] and attestation['full_suite_rerun']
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
    assert result['exit_code']==(1 if job['id']=='verify_r1' else 0)
    assert not any(v.get('result')==str(result_path) for v in ledger['owners'])
    assert sha(R/job['worker'])==job['sha256']
    owners.append(dict(result=str(result_path),seconds=result['elapsed_seconds'],state=result['state'],
        exit_code=result['exit_code'],active_processes=0,
        peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],
        source='codex_morphology_gate_tests',authority='standing_short_test_20261114'))
    job.update(status=result['state'],elapsed_seconds=result['elapsed_seconds'])
assert len(owners)==5 and ctl['unowned_failed_launch_seconds']==0
owned=sum(v['seconds'] for v in owners)
advisory=8.1072644+1.1583740
ordinary_remaining=round(ctl['ordinary_non_test_seconds_start']-advisory,2)
assert ordinary_remaining>=0
stamp=datetime.now(timezone.utc).isoformat()
status='MORPHOLOGY_STATUS_GATE_TESTED_TERRAIN_REPAIR_UNPROVEN'
next_work=('Use bounded analytical fixtures to repair baseline-dominated path choice within actual height/control bounds. '
    'Require diverse drainage and the unchanged slope/Hurst ranges before proposing another real attempt. '
    'Retained fan evidence needs explicit sector/role measurements before more source screening. Intended-short tests use the standing 600-second authority.')
ctl.update(status=status,closed_utc=stamp,owned_test_seconds_charged=owned,
    known_advisory_seconds_charged=advisory,total_known_processing_seconds_charged=owned+advisory,
    ordinary_non_test_seconds_remaining=ordinary_remaining,retained_failed_owners=1,
    unreconciled_advisory_receipts=2,tests_passed=428,tests_skipped=0,full_suite_rerun=True)
save(D/'CONTROL.json',ctl)
save(D/'ADVISORY_RECEIPT.json',dict(fan_contract_known_seconds=8.1072644,
    test_preparation_known_seconds=1.1583740,total_known_seconds=advisory,
    unreconciled='Two fan-contract read-only shell durations were unavailable in truncated agent receipts. They are not treated as zero or invented charges.',
    numerical_execution_outside_owners=False))
record=R/'ChatGPT/world_model/MORPHOLOGY_GATE_AND_FAN_CONSUMER_2026-11-14.md';assert not record.exists()
base=f'''# Morphology gate and fan consumer, 14 November 2026

Serves S1's diagnosed acceptance gap and D11's missing consumer requirements.
The author's standing instruction permits intended-short test jobs up to 600 seconds
without repeated small time approvals. Actual usage is recorded separately from
the old finite non-test balance; unused time creates no terrain/general-compute credit.
No new terrain attempt, styled layout, source acquisition or source admission occurred.

## Reproduction, implementation and evidence

Before editing production, the actual v145 temporary adapter fixture drained fully
but failed all four recorded ranges and still returned COMPUTED_UNREVIEWED.
The existing adapter now returns COMPUTED_HELD_MORPHOLOGY for failed or unsupported
measurements. Drainage failures retain their previous higher-priority failure status.
The same pinned referee and observed ranges remain authoritative. Missing/nonfinite
values and incomplete support hold; malformed bounds refuse; endpoints are inclusive.
Saved stages and reports remain available. Passing these four ranges still does not
establish district realism, novelty or scientific acceptance.

An independent before/after comparison uses the same existing temporary adapter
fixture and reads both checkpoints. All 22 fields are byte-identical, as are the
generator report and physical measurements; resumed results are identical.
This 121-square fixture has its existing registered metric geometry. No new claim
that it is a uniform 50-by-50 m grid is made. No producer version, path-selection
method, height, control, seed, cut limit or source range changed.

Seven new regressions cover range endpoints and adjacent outside values, missing
or invalid measurements/ranges, explicit complete support, and the retained inland
failure. Its exact audit-derived numbers retain median slope 1.019372 degrees below
1.085242 and Hurst 0.371065 below 0.421064. An existing actual-generation regression
now requires the held status and verifies saved publication/resume/custody.
Eight focused checks pass. The first independent verifier compared a bound array
with its enclosing value/bounds/inside record and failed before array work. The
corrected verifier extracts the bounds; all numeric fixture values remain unchanged.
The failed worker, traceback and owner are retained and charged.

Fresh full local suite: **428 tests, zero skips**, including required Clarabel.
All {len(inputs['files'])} pre-run source identities and the complete file set match.
The manifest validator reports valid but not production-ready or authorized.
No hosted CI or Linux run is claimed. The local attestation binds the test-time
files rather than its future commit ID. Historical manifests and profiles remain
unchanged; the adapter edit correctly invalidates old pinned profiles for reuse.

## Fan consumer and shortest path

The [D11 draft](D11_CONSUMER_CONTRACT_DRAFT_2026-11-14.md) separates implemented
generic descriptors from proposed fan geometry, sector, apex/feeder/toe, channel,
works and uncertainty requirements. Each proposed descriptor needs complete
eligible support. It assesses retained Death Valley, Guadix and Canterbury evidence
without inventing a minimum pure-core area or numeric acceptance threshold.
It does not implement or calibrate a fan carver, admit an example or qualify a bank.
Source collection should follow these named missing measurements.

Implemented/tested: explicit result classification and retained-output custody.
Scientifically validated/author-accepted terrain: none from this pass. The existing
real inland morphology failure, eleven bank holds, novelty, plate tiling and marine
shoreline/construction obligations remain. {next_work}

Evidence: [reproduction](evidence/mg14/repro_r1/out/REPRODUCTION.json),
[independent comparison](evidence/mg14/verify_r2/out/VERIFY.json),
[local attestation](attestations/20261114_mg14_local.json).
'''.encode()
pointer=(f'**14 November - morphology status gate tested; short tests authorized up to 600 seconds.** '
    'The reproduced actual adapter reported unreviewed despite four failed ranges. The existing route now marks failed or unsupported morphology held, preserving drainage-failure priority and saved stages. '
    f'All 22 temporary fields and generator measurements remain identical; 428 fresh local tests pass with zero skips under all {len(inputs["files"])} unchanged identities/file set. '
    'The retained inland failure is a numeric regression, not repaired terrain. D11 now has a draft consumer/gap matrix, not a qualified bank. '
    f'Five test owners close, including one retained verifier structure error. Actual test usage {owned:.6f} seconds is recorded under standing authority; no small time request or 600-second bank. '
    f'Known advisory usage {advisory:.7f} seconds leaves {ordinary_remaining:.2f} ordinary non-test seconds; two unavailable advisory read durations remain explicit. '
    'Attempts 20/20; layouts 197/allowance 157 preserve historical 40 overrun, none available. No source/terrain/layout or scientific release; full LP held. '
    'Record: ChatGPT/world_model/MORPHOLOGY_GATE_AND_FAN_CONSUMER_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(path,bom+pointer.encode()+nl*2+raw[len(bom):])
index=R/'ChatGPT/world_model/attestations/README.md';raw=index.read_bytes()
line=next(v for v in raw.splitlines() if v.startswith(b'Current evidence:'))
new=(f'Current evidence: [14 November mg14 fresh local pass](20261114_mg14_local.json), 428 tests with zero skips under all {len(inputs["files"])} pre-run identities and complete input set. '
    'Seven new morphology regressions and the existing actual adapter reject known range failures; all 22 temporary fields remain identical before/after the status change. '
    'No real terrain repair or scientific acceptance. Prior af14 and earlier evidence remain unchanged.').encode()
write(index,raw.replace(line,new,1))
testing=R/'ChatGPT/world_model/TESTING.md'
write(testing,testing.read_bytes()+b'\n\n`test_generated_morphology.py` adds seven checks for complete-support range classification, inclusive bounds and adjacent failures, invalid/missing values and bounds, and the retained inland slope/Hurst failure. The existing bounded L2 adapter test requires the held status and retains stored-report/resume/custody checks. The mg14 full run passes 428 tests, zero skips. A separate before/after readback proves all 22 temporary fields and physical measurements unchanged. No range pass establishes novelty or terrain acceptance.\n')
O.mkdir()
for number,path in enumerate((ledger_path,retention_path)):shutil.copy2(path,O/f'before_{number}_{path.name}')
summary=dict(written_utc=stamp,owners_reconciled=5,retained_failed_owners=1,
    owned_test_seconds_charged=owned,known_advisory_seconds_charged=advisory,
    total_known_processing_seconds_charged=owned+advisory,ordinary_non_test_seconds_remaining=ordinary_remaining,
    unreconciled_advisory_receipts=2,standing_short_test_ceiling_seconds=600,
    additional_legacy_seconds_credited=0,unused_test_time_banked=False,
    tests_passed=428,skips=0,full_suite_rerun=True,local_attestation=attestation_path.relative_to(R).as_posix(),
    local_attestation_sha256=sha(attestation_path),new_terrain_attempts=0,new_layouts=0,
    source_admissions=0,newly_qualified_banks=0,full_lp_plate_held=True,production_manifest_unchanged=True,
    reclaimed_bytes=0,next=next_work)
write(record,base)
extra=['README.md','ChatGPT/world_model/TESTING.md','ChatGPT/world_model/attestations/README.md',
       'ChatGPT/world_model/district_carver.py','ChatGPT/world_model/tests/test_bounded_l2_selection.py',
       'ChatGPT/world_model/tests/test_generated_morphology.py','ChatGPT/world_model/tests/fixtures/morphology_failure_20261114.json',
       'ChatGPT/world_model/SHORT_TEST_EXECUTION_POLICY_2026-11-14.md','ChatGPT/world_model/D11_CONSUMER_CONTRACT_DRAFT_2026-11-14.md']
paths={p for p in D.rglob('*') if p.is_file()}|{record,attestation_path}|{R/rel for rel in docs+extra}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
inventory_path,summary_path=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0
capacity=balance['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed resources\n\nFive owned jobs charged {owned:.9f} test seconds under the standing 600-second-per-test ceiling; '
          f'known advisory preparation charged {advisory:.7f} ordinary seconds. Two fan-draft read durations remain unavailable, not zero. '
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
ledger['non_owner_advisory_seconds_charged']=ledger.get('non_owner_advisory_seconds_charged',0)+advisory
ledger['new_execution_seconds_charged']=ledger['new_owned_seconds']+ledger['unowned_failed_launch_seconds']+ledger['non_owner_advisory_seconds_charged']
ledger['new_execution_seconds_remaining']=ledger['new_owned_seconds_cap']-ledger['new_execution_seconds_charged']
production_plan['charged_seconds_this_cycle']+=owned+advisory
production_plan['execution_remaining_seconds']=ledger['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle']=round(balance['charged_seconds_receiving_join_cycle']+owned+advisory,2)
balance['owned_seconds_remaining']=ordinary_remaining
allowance['charged_since_approval_seconds']=round(allowance['charged_since_approval_seconds']+owned+advisory,2)
allowance['owned_seconds_remaining_at_record']=round(allowance['owned_seconds_remaining_at_record']-advisory,2)
policy=ledger['standing_short_test_policy_20261114'];policy['actual_usage_seconds']+=owned
policy.update(ordinary_non_test_seconds_remaining=ordinary_remaining,latest_checkpoint=str(summary_path),
    legacy_cumulative_cap_fields_are_not_short_test_authority=True)
ledger['new_cycle_payload_bytes']+=charge;ledger['new_payload_inventories'].append(str(inventory_path))
balance['new_output_bytes_this_cycle']+=charge;balance['new_output_bytes_remaining']-=charge
allowance['new_output_bytes_remaining_at_record']-=charge
ledger['morphology_gate_and_fan_consumer_20261114']=dict(record=str(record),checkpoint=str(summary_path),inventory=str(inventory_path),attestation=str(attestation_path),next=next_work)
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
