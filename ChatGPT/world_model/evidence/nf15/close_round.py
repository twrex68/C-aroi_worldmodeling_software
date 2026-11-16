"""Close rounds bs14, rd15 and nf15 in the shared ledger and retention state (author D-13, "Yes, do that").

REUSE CHECK: the same ledger fields, owner row shape, checkpoint and inventory files as the accounting
tail of bf14/close_round.py (reused by every round to hf14). Written out directly instead of executing
that tail, so the arithmetic is readable in one place. Differences, stated: three evidence rounds are
closed together because they ran without a CONTROL file while Claude was advisory and then primary
writer; payload bytes are charged in one pass with a fixed 4096-byte reserve for the checkpoint summary
instead of a fixed-point loop; non-owner tool time was not measured and is disclosed, not charged.
Run once. Refuses if any of its outputs exist or the ledger already carries these owners.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3];E=D.parent;O=D/'checkpoint'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
# ERRATUM, same day: the one run of this script used a plain save (LF, ASCII escapes) because the edit
# that was to install the form below failed and the run was not chained to it. The ledger and retention
# files were rewritten with correct content in the wrong text form. A follow-up step restored the form
# (CRLF, unescaped), after proving the pre-close copies round-trip exactly through it. The functions
# below are the form that should have run; the script is not to be run again.
def write(path,raw):
    tmp=path.with_name(path.name+'.nfclose.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
def save(path,data):                                   # as bf14: keep an existing file's BOM and line endings
    old=path.read_bytes() if path.exists() else b''
    raw=(json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(path,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
assert not O.exists()
ledger_path=E/'LP_R04_20261025/repair25_approved_cycle_20261101.json';retention_path=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(ledger_path),sha(retention_path)];ledger,retention=read(ledger_path),read(retention_path)
plan=ledger['production_focused_plan_20261106'];allowance=plan['allowance_replacement_20261108'];balance=allowance['close_20261109'];policy=ledger['standing_short_test_policy_20261114']
assert len(ledger['owners'])==1200 and balance['owned_seconds_remaining']==.83 and 'network_first_constructor_20261115' not in ledger
assert ledger['candidate_attempts_used']==ledger['candidate_attempts_max']==20 and balance['comparison_layouts_used_cumulative']==197
assert shutil.disk_usage(R).free>=ledger['min_free_bytes']
attestation_path=R/'ChatGPT/world_model/attestations/20261115_nf15_local.json';attestation=read(attestation_path)
assert attestation['passed'] and attestation['tests_run']==454 and not attestation['skips'] and attestation['full_suite_rerun']
for row in attestation['files']:assert sha(R/row['path'])==row['sha256'],row['path']
inputs=read(D/'TEST_INPUTS.json')
actual=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*inputs['pathspecs']],cwd=R).decode('utf-8').strip('\0').split('\0')))
assert actual==[v['path'] for v in inputs['files']]
for row in inputs['files']:assert sha(R/row['path'])==row['sha256'],row['path']
owners=[];rounds={}
for name,source in (('bs14','claude_er14_bound_source_diagnosis'),('rd15','claude_request_datum_test'),('nf15','claude_network_first_constructor')):
    rows=[]
    for result_path in sorted((E/name).glob('*_owner.result.json')):
        result=read(result_path)
        assert result['accounting']['active_processes']==0 and result['elapsed_seconds']<=600
        assert not any(v.get('result')==str(result_path) for v in ledger['owners'])
        rows.append(dict(result=str(result_path),seconds=result['elapsed_seconds'],state=result['state'],exit_code=result['exit_code'],active_processes=0,
            peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],source=source,authority='standing_short_test_20261114'))
    rounds[name]=dict(owners=len(rows),seconds=sum(v['seconds'] for v in rows),failed_owners=sum(v['exit_code']!=0 for v in rows),longest_seconds=max(v['seconds'] for v in rows))
    owners+=rows
assert [rounds[k]['owners'] for k in rounds]==[4,4,29] and sum(v['failed_owners'] for v in rounds.values())==3
owned=sum(v['seconds'] for v in owners);stamp=datetime.now(timezone.utc).isoformat();status='NETWORK_FIRST_COMPONENT_ROUTE_INTEGRATED_REAL_FRAME_HELD'
next_work=('Measure the fall of the coarse heights across the inland frame (read-only) and decide whether channel levels must follow the coarse surface. '
    'Then make the network-first constructor practical at 11.86 M cells on an analytical frame and bind the route to the real-unit schema with the registered crossings as ports. '
    'Authored water levels hold (D-8); raise limit twice the relief target in this route (D-9). No terrain on the real frame until the author releases an attempt. Standing 600-second short-test authority applies.')
record=R/'ChatGPT/world_model/NETWORK_FIRST_CONSTRUCTOR_2026-11-15.md'
pointer=('**15 November - rounds bs14, rd15 and nf15 closed; local attestation written for pull request 100.** Author: "Yes, do that" (D-13). '
    'The complete suite ran through run_contract_tests_v5 in one owned worker at committed revision '+inputs['tested_revision'][:9]+': 454 tests, zero skips, Clarabel imported; '
    f'all {len(inputs["files"])} source identities and the file set match before and after. Attestation: ChatGPT/world_model/attestations/20261115_nf15_local.json. '
    f'{len(owners)} owners across the three rounds, three retained failures, charge {owned:.6f} test seconds under the standing 600-second authority; the longest single job ran {max(v["seconds"] for v in owners):.2f} seconds. '
    'Ordinary non-test balance stays 0.83 seconds; my non-owner tool time (file reads, patch scripts, report summaries) was not measured and is disclosed, not charged. '
    'Network-first plains construction is an opt-in manufactured-component route in producer v148; every earlier route is unchanged; real-unit schemas refuse it. '
    'No real attempt, layout, acquisition or terrain acceptance. Attempts 20/20; layouts 197/allowance 157 preserve the historical 40 overrun. Full LP held. '
    'Record: ChatGPT/world_model/NETWORK_FIRST_CONSTRUCTOR_2026-11-15.md. Decisions: ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md.')
assert '—' not in pointer
edits={}
for rel in ('AGENTS.md','CEAROI_CURRENT_STATE_MANIFEST.md'):
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    edits[path]=bom+pointer.encode()+nl*2+raw[len(bom):]
index=R/'ChatGPT/world_model/attestations/README.md';raw=index.read_bytes();line=next(v for v in raw.splitlines() if v.startswith(b'Current evidence:'));nl=b'\r\n' if b'\r\n' in raw else b'\n'
edits[index]=raw.replace(line,b'Current evidence: [15 November nf15 fresh local pass](20261115_nf15_local.json), 454 tests with zero skips at a committed revision, all '+str(len(inputs['files'])).encode()+
    b' source identities and the file set verified before and after. Network-first plains construction is an opt-in component route (producer v148); every earlier route is unchanged. On the frozen fixture it reproduces independently verified heights on four seeds. No real-frame terrain.'+nl*2+line.replace(b'Current evidence:',b'Earlier evidence:',1),1)
testing=R/'ChatGPT/world_model/TESTING.md';raw=testing.read_bytes();nl=b'\r\n' if b'\r\n' in raw else b'\n'
edits[testing]=raw+nl+('`test_network_first.py` (seven) and `test_network_first_producer.py` (four) cover the network-first plains constructor and its opt-in route: drainage checked by the independent D8 oracle, exact controls, registered limits, trunk descent, determinism, transposition, both opt-in arguments, refusals, byte-preserved earlier producer functions, and the adapter end to end (checkpoint, resume, retained field schema, code-mutation refusal, real-unit holds). '
    'The nf15 fresh suite passes 454 tests, zero skips. The route needs a near-level coarse base; a base with real fall is refused and a test asserts it. See NETWORK_FIRST_CONSTRUCTOR_2026-11-15.md.').encode()+nl
O.mkdir()
for number,path in enumerate((ledger_path,retention_path)):shutil.copy2(path,O/f'before_{number}_{path.name}')
source_files=['ChatGPT/world_model/network_first.py','ChatGPT/world_model/district_carver.py','ChatGPT/world_model/tests/test_network_first.py','ChatGPT/world_model/tests/test_network_first_producer.py',
    'v3_new_world/modeling/scripts/l3_plains_stage_v148.py','v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v148.py','ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md',
    'consulting - claude/2026-11-15_er14_bound_source_diagnosis.md','consulting - claude/2026-11-15_rd15_request_datum_test.md','ChatGPT/terrain_progress_audit_20261114_b/REPORT.md']
for path,raw in edits.items():write(path,raw)
paths={p for name in rounds for p in (E/name).rglob('*') if p.is_file()}|{record,attestation_path}|{R/rel for rel in source_files}|set(edits)
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
inventory_path,summary_path=O/'RETENTION.json',O/'CHECKPOINT.json'
save(inventory_path,dict(written_utc=stamp,files=entries,file_bytes=sum(v['bytes'] for v in entries),checkpoint_summary_reserve_bytes=4096,
    note='Charge is file_bytes plus this inventory plus the reserve. The work record and decision log gain a closing section after this inventory; their later bytes are small and not recharged.',active_owners_uncharged=[]))
charge=sum(v['bytes'] for v in entries)+inventory_path.stat().st_size+4096;capacity=balance['new_output_bytes_remaining'];assert 0<charge<capacity
summary=dict(written_utc=stamp,rounds=rounds,owners_reconciled=len(owners),retained_failed_owners=3,owned_test_seconds_charged=owned,
    known_advisory_seconds_charged=0.,non_owner_tool_time='not measured; disclosed, not charged',administrative_failure_seconds_charged=0.,
    total_known_processing_seconds_charged=owned,ordinary_non_test_seconds_remaining=balance['owned_seconds_remaining'],standing_short_test_ceiling_seconds=600,
    additional_legacy_seconds_credited=0,unused_test_time_banked=False,tests_passed=454,skips=0,full_suite_rerun=True,
    local_attestation=attestation_path.relative_to(R).as_posix(),local_attestation_sha256=sha(attestation_path),tested_revision=inputs['tested_revision'],
    new_terrain_attempts=0,new_layouts=0,diagnostic_plates_not_review_layouts=['probe_r1 to probe_r5','probe_r8','probe_r10','probe_r11','probe_r13'],
    source_admissions=0,newly_qualified_banks=0,full_lp_plate_held=True,production_manifest_unchanged=True,reclaimed_bytes=0,
    new_payload_bytes=charge,remaining_output_bytes=capacity-charge,author_decisions='ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md D-1 to D-13',next=next_work)
raw=(json.dumps(summary,indent=2)+'\n').encode();assert len(raw)<=4096;write(summary_path,raw)
ledger['owners'].extend(owners);ledger['new_owned_seconds']+=owned
ledger['non_owner_advisory_records'].append(dict(path=str(summary_path),seconds=0.,unreconciled_read_receipts=None,note='Claude non-owner tool time not measured; disclosed, not charged'))
ledger['new_execution_seconds_charged']=ledger['new_owned_seconds']+ledger['unowned_failed_launch_seconds']+ledger['non_owner_advisory_seconds_charged']
ledger['new_execution_seconds_remaining']=ledger['new_owned_seconds_cap']-ledger['new_execution_seconds_charged']
plan['charged_seconds_this_cycle']+=owned;plan['execution_remaining_seconds']=ledger['new_execution_seconds_remaining']
balance['charged_seconds_receiving_join_cycle']=round(balance['charged_seconds_receiving_join_cycle']+owned,2)
allowance['charged_since_approval_seconds']=round(allowance['charged_since_approval_seconds']+owned,2)
policy['actual_usage_seconds']+=owned;policy.update(latest_checkpoint=str(summary_path),legacy_cumulative_cap_fields_are_not_short_test_authority=True)
ledger['new_cycle_payload_bytes']+=charge;ledger['new_payload_inventories'].append(str(inventory_path))
balance['new_output_bytes_this_cycle']+=charge;balance['new_output_bytes_remaining']-=charge;allowance['new_output_bytes_remaining_at_record']-=charge
ledger['network_first_constructor_20261115']=dict(record=str(record),decision_log=str(R/'ChatGPT/world_model/AUTHOR_DECISION_LOG_2026-11-15.md'),checkpoint=str(summary_path),inventory=str(inventory_path),
    attestation=str(attestation_path),primary_code_writer='Claude from 15 November 2026 until the author hands back (D-5)',next=next_work)
ledger['qualification_round_20261110']['next']=next_work;ledger['status']=plan['status']=status;ledger['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=ledger['min_free_bytes'] and [sha(ledger_path),sha(retention_path)]==before
save(ledger_path,ledger)
retention['new_payload_bytes_since_audit']+=charge;retention.update(current_free_disk_bytes=free,written_utc=stamp)
retention['reconciled_run_records'].append(dict(inventory=str(inventory_path),sha256=sha(inventory_path),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp,included_in_audit_closing_baseline=False))
save(retention_path,retention)
print(json.dumps(summary,indent=2))
