"""Close the experimental test without adopting its failed terrain recipe."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
prior=D.parent/'bf14/close_round.py';original=prior.read_text(encoding='utf-8')
helpers=original[original.index('read=lambda p:'):original.index("ctl=read(D/'CONTROL.json')")].replace('.bfclose.tmp','.hgclose.tmp')
exec(compile(helpers,str(prior)+':io_helpers','exec'))
ctl=read(D/'CONTROL.json');assert not ctl.get('closed_utc') and not O.exists()
ledger_path=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
retention_path=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(ledger_path),sha(retention_path)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']]
ledger,retention=read(ledger_path),read(retention_path)
production_plan=ledger['production_focused_plan_20261106'];allowance=production_plan['allowance_replacement_20261108'];balance=allowance['close_20261109']
assert len(ledger['owners'])==1176 and balance['owned_seconds_remaining']==.83
assert balance['new_output_bytes_remaining']==485189878
assert ledger['candidate_attempts_used']==ledger['candidate_attempts_max']==20
assert balance['comparison_layouts_used_cumulative']==197 and balance['comparison_layouts_remaining']==0
assert allowance['comparison_layouts_cumulative_ceiling']==157 and shutil.disk_usage(R).free>=ledger['min_free_bytes']
identity=read(D/'checks_r2/out/IDENTITY.json');assert identity['passed'] and identity['tests_passed']==443 and not identity['full_suite_rerun']
inputs_path=R/identity['source_identity']['path'];assert sha(inputs_path)==identity['source_identity']['sha256'];inputs=read(inputs_path)
actual=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*inputs['pathspecs']],cwd=R).decode('utf-8').strip('\0').split('\0')))
assert actual==[v['path'] for v in inputs['files']]
for row in inputs['files']:assert sha(R/row['path'])==row['sha256'],row['path']
old_attestation_path=R/identity['carried_attestation']['path'];assert sha(old_attestation_path)==identity['carried_attestation']['sha256']
attestation=dict(read(old_attestation_path))
for row in attestation['files']:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
assert sha(D/'verify_r1/out/VERIFY.json')==identity['fields_verification_sha256']
assert sha(D/'verify_r2/out/VERIFY.json')==identity['constraints_verification_sha256']
assert sha(D/'checks_r2/out/FEASIBILITY.npz')==identity['feasibility_sha256']
assert identity['diagnostic_feasibility_cases']['required_physical_and_historical_error']['unreachable_cells']==3034
expected={'probe_r1':0,'probe_r2':1,'focused_r1':124,'verify_r1':0,'verify_r2':0,'checks_r1':1,'checks_r2':0}
assert set(expected)=={j['id'] for j in ctl['jobs']}
owners=[]
for job in ctl['jobs']:
    result_path=D/(job['id']+'_owner.result.json');result=read(result_path)
    assert result['accounting']['active_processes']==0 and result['elapsed_seconds']<=600
    assert result['exit_code']==expected[job['id']]
    assert not any(v.get('result')==str(result_path) for v in ledger['owners'])
    assert sha(R/job['worker'])==job['sha256']
    owners.append(dict(result=str(result_path),seconds=result['elapsed_seconds'],state=result['state'],exit_code=result['exit_code'],active_processes=0,
        peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],source='codex_drainage_headroom_guidance_tests',authority='standing_short_test_20261114'))
    job.update(status=result['state'],elapsed_seconds=result['elapsed_seconds'])
assert len(owners)==7 and ctl['unowned_failed_launch_seconds']==0
owned=sum(v['seconds'] for v in owners);advisory=administrative=0.;ordinary_remaining=ctl['ordinary_non_test_seconds_start']
stamp=datetime.now(timezone.utc).isoformat();status='HEADROOM_GUIDANCE_HELD_ORIGINAL_REFERENCE_AND_DOWNSTREAM_FEASIBILITY'
next_work=('Trace the 3034 unreachable cells to their limiting bounds, then test a shared initialization/carving feasibility obligation under the original historical reference, controls, physical limits and morphology ranges. '
    'No third tuned guidance variant or real attempt. Keep original maximum-error and production fidelity gates. Standing 600-second short-test authority applies.')
attestation_path=R/'ChatGPT/world_model/attestations/20261114_hg14_local.json';assert not attestation_path.exists()
receipts=[old_attestation_path,inputs_path,D/'checks_r2/out/IDENTITY.json',D/'probe_r1/out/REPORT.json',D/'probe_r2/out/REFUSAL.json',
    D/'focused_r1/out/REPLAY.json',D/'verify_r1/out/VERIFY.json',D/'verify_r2/out/VERIFY.json',D/'checks_r1/out/FAILURE.txt']
receipts += [D/(j['id']+'_owner.result.json') for j in ctl['jobs']]
attestation.update(written_utc=stamp,full_suite_rerun=False,carried_from=dict(path=old_attestation_path.relative_to(R).as_posix(),sha256=sha(old_attestation_path)),
    source_identity_authority='All 10956 tested source identities and complete file set match; experimental evidence changes only.',
    files=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in receipts],new_diagnostic_checks_passed=True,morphology_repair_passed=False,
    limits_of_claim='443-test cg14 pass carried, not rerun. Complete fields, 21 transfers, exact reference errors and three all-path feasibility cases checked. First guidance fails frozen final reference and relief; strict guidance refuses. No production adoption, real terrain or layout.')
record=R/'ChatGPT/world_model/DRAINAGE_HEADROOM_GUIDANCE_2026-11-14.md';assert not record.exists()
base=(D/'WORK_RECORD_TEMPLATE.md').read_bytes()
pointer=('**14 November - drainage-aware headroom guidance improves structure but fails original-reference adoption.** '
    'The unchanged 177317-cell fixture retains 34273 controls and complete drainage. Final median slope 1.450518, p90 3.172576 and Hurst 0.461836 meet existing ranges; relief 18.519222 remains below 18.784897. Straight-run p99 falls from about 7.23 km to 0.500 km. '
    'Original initialization SSE worsens 21.97M to 39.02M; frozen historical final error 46.719879 m exceeds the unchanged 16.560059 m cap. The strict follow-up refuses 12 continuous conflicts caused by added conservative boxes. '
    'Separating those extra restrictions still leaves 3034 cells unable to drain under required physical/historical-reference bounds for that initializer. Complete independent Bellman checks verify this conditional finding; it is not global infeasibility. '
    'No production change or adoption. The 443-test zero-skip pass carries under all 10956 identities/file set. '
    f'Seven owners include three retained failures and charge {owned:.6f} actual test seconds under standing 600-second authority. Ordinary non-test balance stays 0.83 seconds. '
    'No new attempt/layout/source; attempts 20/20, layouts 197/allowance 157 preserve historical 40 overrun. Next: diagnose the 3034-cell obstruction and couple initialization to later carving feasibility. Full LP held. '
    'Record: ChatGPT/world_model/DRAINAGE_HEADROOM_GUIDANCE_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'];edits={}
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    edits[path]=bom+pointer.encode()+nl*2+raw[len(bom):]
index=R/'ChatGPT/world_model/attestations/README.md';raw=index.read_bytes();line=next(v for v in raw.splitlines() if v.startswith(b'Current evidence:'))
edits[index]=raw.replace(line,b'Current evidence: [14 November hg14 carried local pass](20261114_hg14_local.json), 443 tests with zero skips under all 10956 unchanged identities and complete file set. Independent guidance tests verify mechanics and identify failed original-reference fidelity and downstream feasibility. No production adoption or fresh full suite.',1)
testing=R/'ChatGPT/world_model/TESTING.md'
edits[testing]=testing.read_bytes()+b'\n\nThe hg14 guidance experiment retains both pre-guidance and frozen historical reference arrays. Per-call cap preservation cannot substitute for the original end-to-end error cap when initialization changes the later request. Independent fields, 21 transfer cases, full bound-source contradictions and all-path feasibility checks keep these claims separate. Extra conservative old-stage envelopes are distinguished from author requirements. The unchanged 443-test cg14 pass carries under all 10956 identities/file set; no production adoption or fresh suite. See DRAINAGE_HEADROOM_GUIDANCE_2026-11-14.md.\n'
readme=R/'README.md';raw=readme.read_bytes();heading=b'## Current capabilities';assert raw.count(heading)==1
position=raw.index(b'\n',raw.index(heading))+1;nl=b'\r\n' if raw[position-2:position]==b'\r\n' else b'\n'
update=('The [drainage-aware guidance experiment](ChatGPT/world_model/DRAINAGE_HEADROOM_GUIDANCE_2026-11-14.md) improves three of four morphology measures and shortens typical straight drainage in the failure fixture, but fails the original final error reference and increases squared error. A stricter initialization still cannot support complete later drainage within the original reference and cut limits. Extra conservative constraints were separately identified and removed from that diagnosis. Initialization and carving need a shared feasibility obligation before this approach can be adopted. Production code is unchanged; the 443-test pass carries and full LP remains held.').encode()
edits[readme]=raw[:position]+nl+update+nl+raw[position:]
tail=original[original.index('O.mkdir()'):]
tail=tail.replace('owners_reconciled=6,retained_failed_owners=1','owners_reconciled=7,retained_failed_owners=3').replace('tests_passed=435','tests_passed=443')
tail=tail.replace('Six owned jobs, including the retained first verification failure, charged','Seven owned jobs, including three retained failed owners, charged')
tail=tail.replace('Advisory read durations and the unavailable patch-tool duration are disclosed in ADVISORY_RECEIPT.json','The reasoning reviewer used no tools; zero tool usage is recorded in ADVISORY_RECEIPT.json')
tail=tail.replace("ledger['shallow_baseline_failure_fixture_20261114']","ledger['drainage_headroom_guidance_20261114']")
tail_code=compile(tail,str(prior)+':reused_accounting_tail','exec')
ctl.update(status=status,closed_utc=stamp,owned_test_seconds_charged=owned,known_advisory_seconds_charged=0.,total_known_processing_seconds_charged=owned,
    ordinary_non_test_seconds_remaining=ordinary_remaining,retained_failed_owners=3,tests_passed=443,tests_skipped=0,full_suite_rerun=False,reused_closure_sha256=sha(prior))
assert [sha(ledger_path),sha(retention_path)]==before
save(attestation_path,attestation);save(D/'CONTROL.json',ctl)
save(D/'ADVISORY_RECEIPT.json',dict(design_reviewer_tool_calls=0,total_known_seconds=0,unreconciled_read_receipts=0,numerical_execution_outside_owners=False))
for path,raw in edits.items():write(path,raw)
exec(tail_code)
