"""Use the established ledger/inventory closure for an evidence-only diagnosis.

REUSE CHECK: bf14's IO helpers and accounting tail already close standing short
tests. Reuse those frozen sections; prepare all document edits and validate all
inputs before publication. The README insertion uses its actual heading ending.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
prior=D.parent/'bf14/close_round.py';original=prior.read_text(encoding='utf-8')
helpers=original[original.index('read=lambda p:'):original.index("ctl=read(D/'CONTROL.json')")]
helpers=helpers.replace('.bfclose.tmp','.tcclose.tmp')
exec(compile(helpers,str(prior)+':io_helpers','exec'))
ctl=read(D/'CONTROL.json');assert not ctl.get('closed_utc') and not O.exists()
ledger_path=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
retention_path=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(ledger_path),sha(retention_path)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']]
ledger,retention=read(ledger_path),read(retention_path)
production_plan=ledger['production_focused_plan_20261106'];allowance=production_plan['allowance_replacement_20261108'];balance=allowance['close_20261109']
assert len(ledger['owners'])==1160 and balance['owned_seconds_remaining']==1.25
assert balance['new_output_bytes_remaining']==566558789
assert ledger['candidate_attempts_used']==ledger['candidate_attempts_max']==20
assert balance['comparison_layouts_used_cumulative']==197 and balance['comparison_layouts_remaining']==0
assert allowance['comparison_layouts_cumulative_ceiling']==157
assert shutil.disk_usage(R).free>=ledger['min_free_bytes']
identity=read(D/'checks_r1/out/IDENTITY.json');assert identity['passed'] and identity['tests_passed']==435 and not identity['full_suite_rerun']
inputs_path=R/identity['source_identity']['path'];assert sha(inputs_path)==identity['source_identity']['sha256'];inputs=read(inputs_path)
actual=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*inputs['pathspecs']],cwd=R).decode('utf-8').strip('\0').split('\0')))
assert actual==[v['path'] for v in inputs['files']]
for row in inputs['files']:assert sha(R/row['path'])==row['sha256'],row['path']
old_attestation_path=R/identity['carried_attestation']['path'];assert sha(old_attestation_path)==identity['carried_attestation']['sha256']
attestation=dict(read(old_attestation_path))
for row in attestation['files']:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
verification=read(D/'verify_r1/out/VERIFY.json');assert verification['passed'] and verification['sensitivity']['resolved_conflicts']==0
owners=[]
for job in ctl['jobs']:
    result_path=D/(job['id']+'_owner.result.json');result=read(result_path)
    assert result['accounting']['active_processes']==0 and result['elapsed_seconds']<=600 and result['exit_code']==0
    assert not any(v.get('result')==str(result_path) for v in ledger['owners'])
    assert sha(R/job['worker'])==job['sha256']
    owners.append(dict(result=str(result_path),seconds=result['elapsed_seconds'],state=result['state'],exit_code=0,active_processes=0,
        peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],source='codex_topology_conflict_diagnosis_tests',authority='standing_short_test_20261114'))
    job.update(status=result['state'],elapsed_seconds=result['elapsed_seconds'])
assert len(owners)==3 and ctl['unowned_failed_launch_seconds']==0
owned=sum(v['seconds'] for v in owners);advisory=administrative=0.;ordinary_remaining=ctl['ordinary_non_test_seconds_start']
stamp=datetime.now(timezone.utc).isoformat();status='REQUEST_FLOOR_CONFLICT_LOCALIZED_TO_SINGLE_ERROR_CAP'
next_work=('Test a bound-aware alternative route around bf14 cell 149679 under the original minimax box, controls and physical limits. '
    'Require complete feasibility and strict request-fit improvement before integration, then the original morphology ranges before another real attempt. '
    'The next bounded test is covered by standing 600-second authority.')
attestation_path=R/'ChatGPT/world_model/attestations/20261114_tc14_local.json';assert not attestation_path.exists()
receipts=[old_attestation_path,inputs_path,D/'checks_r1/out/IDENTITY.json',D/'checks_r1_owner.result.json',
    D/'diagnose_r1/out/REPORT.json',D/'diagnose_r1/out/CHAINS.json',D/'diagnose_r1_owner.result.json',D/'verify_r1/out/VERIFY.json',D/'verify_r1_owner.result.json']
attestation.update(written_utc=stamp,full_suite_rerun=False,carried_from=dict(path=old_attestation_path.relative_to(R).as_posix(),sha256=sha(old_attestation_path)),
    source_identity_authority='All 10953 tested source identities and the complete file set match; evidence-only diagnostic changes.',
    files=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in receipts],
    new_diagnostic_checks_passed=True,morphology_repair_passed=False,
    limits_of_claim='435-test local pass carried from pg14, not rerun. Fresh independent path certificates prove a proposal-specific single-cap conflict. No production changes, new terrain, changed control/range or morphology success.')
record=R/'ChatGPT/world_model/REQUEST_FLOOR_CONFLICT_DIAGNOSIS_2026-11-14.md';assert not record.exists()
base=(D/'WORK_RECORD_TEMPLATE.md').read_bytes()
pointer=(f'**14 November - rejected request-floor proposal traced to one error cap.** '
    'All 127 conflicting bf14 cells share one editable upper source at row431/column122 and 21 fixed southern-collar lower sources. '
    'The proposed forest has zero conflicts in the physical box; the pilot anchor is uninvolved. All 127 are continuous contradictions, not rounding-only. '
    'A diagnostic-only 0.10955810546875 m increase to that one algorithmic cap makes this forest feasible; one float32 step below retains 107 conflicts. No cap, control or production policy is changed. '
    'Keeping fixed ceilings during proposal generation returns the identical forest and conflicts. The old forest remains feasible in the original minimax box, so alternative paths are not globally ruled out. '
    'Independent complete bounds/edges/routes and all 127 chains verify; no new selected terrain or morphology success. '
    f'The 435-test zero-skip pass carries under all 10953 exact identities/file set. Three successful owners charge {owned:.6f} test seconds under standing 600-second authority; {ordinary_remaining:.2f} ordinary non-test seconds remain. '
    'No new attempt/layout/source or full-size release. Attempts20/20; layouts197/allowance157 preserve historical40 overrun. Full LP held. '
    'Next: test bound-aware routing under the unchanged error box and physical bounds. Record: ChatGPT/world_model/REQUEST_FLOOR_CONFLICT_DIAGNOSIS_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
edits={}
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    edits[path]=bom+pointer.encode()+nl*2+raw[len(bom):]
index=R/'ChatGPT/world_model/attestations/README.md';raw=index.read_bytes();line=next(v for v in raw.splitlines() if v.startswith(b'Current evidence:'))
new=('Current evidence: [14 November tc14 carried local pass](20261114_tc14_local.json), 435 tests with zero skips under all 10953 unchanged identities and the complete input set. Fresh diagnostic checks localize all 127 proposal conflicts to one algorithmic cap; physical bounds and fixed controls remain unchanged. No fresh full suite, production edit or accepted morphology.').encode()
edits[index]=raw.replace(line,new,1)
testing=R/'ChatGPT/world_model/TESTING.md'
edits[testing]=testing.read_bytes()+b'\n\nThe evidence-only tc14 pass traces all 127 bf14 proposal conflicts to one request-error upper cap, verifies each path independently, and checks a derived single-cap threshold without selecting new heights. The original physical and minimax obligations remain unchanged. The 435-test pass carries under the exact 10953-input identity set; fresh diagnostic tests are separately recorded. See REQUEST_FLOOR_CONFLICT_DIAGNOSIS_2026-11-14.md.\n'
readme=R/'README.md';raw=readme.read_bytes();heading=b'## Current capabilities';assert raw.count(heading)==1
position=raw.index(b'\n',raw.index(heading))+1;nl=b'\r\n' if raw[position-2:position]==b'\r\n' else b'\n'
update=('The [request-floor diagnosis](ChatGPT/world_model/REQUEST_FLOOR_CONFLICT_DIAGNOSIS_2026-11-14.md) localizes the rejected proposal to one algorithmic fitting-error cap. All 127 conflicts disappear in the unchanged physical bounds; preserving fixed ceilings does not change the proposal. Independent path certificates identify an 11 cm cap discrepancy for this forest, without changing controls or selecting new terrain. The next test must find a better route under the original error cap; morphology remains held.').encode()
edits[readme]=raw[:position]+nl+update+nl+raw[position:]
# Reuse the existing byte inventory and ledger update, with this pass's labels.
tail=original[original.index('O.mkdir()'):]
replacements={"owners_reconciled=6,retained_failed_owners=1":"owners_reconciled=3,retained_failed_owners=0",
    'Six owned jobs, including the retained first verification failure, charged':'Three successful owned jobs charged',
    'Advisory read durations and the unavailable patch-tool duration are disclosed in ADVISORY_RECEIPT.json':'The reasoning reviewer used no tools; its zero tool usage is recorded in ADVISORY_RECEIPT.json',
    "ledger['shallow_baseline_failure_fixture_20261114']":"ledger['request_floor_topology_conflicts_20261114']"}
for old,new in replacements.items():assert old in tail,old;tail=tail.replace(old,new)
tail_code=compile(tail,str(prior)+':reused_accounting_tail','exec')
ctl.update(status=status,closed_utc=stamp,owned_test_seconds_charged=owned,known_advisory_seconds_charged=0.,
    total_known_processing_seconds_charged=owned,ordinary_non_test_seconds_remaining=ordinary_remaining,
    retained_failed_owners=0,tests_passed=435,tests_skipped=0,full_suite_rerun=False,reused_closure_sha256=sha(prior))
assert [sha(ledger_path),sha(retention_path)]==before
save(attestation_path,attestation);save(D/'CONTROL.json',ctl)
for path,raw in edits.items():write(path,raw)
exec(tail_code)
