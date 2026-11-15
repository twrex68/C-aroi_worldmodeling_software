"""Close the original-error test through the existing accounting protocol.

REUSE CHECK: jt14/close_round.py supplies evidence binding and doc pointers;
bf14/close_round.py supplies unchanged atomic writes and accounting tail.
This script specializes those established records for four successful jobs.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
prior=D.parent/'bf14/close_round.py';original=prior.read_text(encoding='utf-8')
helpers=original[original.index('read=lambda p:'):original.index("ctl=read(D/'CONTROL.json')")].replace('.bfclose.tmp','.erclose.tmp')
exec(compile(helpers,str(prior)+':io_helpers','exec'))
ctl=read(D/'CONTROL.json');assert not ctl.get('closed_utc') and not O.exists()
ledger_path=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
retention_path=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(ledger_path),sha(retention_path)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']]
ledger,retention=read(ledger_path),read(retention_path)
production_plan=ledger['production_focused_plan_20261106'];allowance=production_plan['allowance_replacement_20261108'];balance=allowance['close_20261109']
assert len(ledger['owners'])==1194 and balance['owned_seconds_remaining']==.83
assert balance['new_output_bytes_remaining']==358720128
assert ledger['candidate_attempts_used']==ledger['candidate_attempts_max']==20
assert balance['comparison_layouts_used_cumulative']==197 and balance['comparison_layouts_remaining']==0
assert allowance['comparison_layouts_cumulative_ceiling']==157 and shutil.disk_usage(R).free>=ledger['min_free_bytes']
identity=read(D/'checks_r1/out/IDENTITY.json');assert identity['passed'] and identity['tests_passed']==443 and not identity['full_suite_rerun']
inputs_path=R/identity['source_identity']['path'];assert sha(inputs_path)==identity['source_identity']['sha256'];inputs=read(inputs_path)
actual=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*inputs['pathspecs']],cwd=R).decode('utf-8').strip('\0').split('\0')))
assert actual==[v['path'] for v in inputs['files']]
for row in inputs['files']:assert sha(R/row['path'])==row['sha256'],row['path']
old_attestation_path=R/identity['carried_attestation']['path'];assert sha(old_attestation_path)==identity['carried_attestation']['sha256']
attestation=dict(read(old_attestation_path))
for row in attestation['files']:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
assert sha(D/'verify_r1/out/VERIFY.json')==identity['verification_sha256']
assert sha(D/'focused_r1/out/TESTS.json')==identity['focused_sha256']
assert identity['no_selected_pair']
expected={'focused_r1':0,'probe_r1':0,'verify_r1':0,'checks_r1':0}
assert set(expected)=={j['id'] for j in ctl['jobs']}
owners=[]
for job in ctl['jobs']:
    result_path=D/(job['id']+'_owner.result.json');result=read(result_path)
    assert result['accounting']['active_processes']==0 and result['elapsed_seconds']<=600
    assert result['exit_code']==expected[job['id']]
    assert not any(v.get('result')==str(result_path) for v in ledger['owners'])
    assert sha(R/job['worker'])==job['sha256']
    owners.append(dict(result=str(result_path),seconds=result['elapsed_seconds'],state=result['state'],exit_code=result['exit_code'],active_processes=0,
        peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],source='codex_original_error_path_tests',authority='standing_short_test_20261114'))
    job.update(status=result['state'],elapsed_seconds=result['elapsed_seconds'])
assert len(owners)==4 and ctl['unowned_failed_launch_seconds']==0
owned=sum(v['seconds'] for v in owners);advisory=administrative=0.;ordinary_remaining=ctl['ordinary_non_test_seconds_start']
stamp=datetime.now(timezone.utc).isoformat();status='ORIGINAL_ERROR_PATH_PROPOSALS_REFUSED_BEFORE_HEIGHT_FITTING'
next_work=('Trace selected-tree interval propagation responsible for final-error excess above the all-path bound, then test bounded path exchanges under both original stage errors, controls, physical limits and unchanged morphology ranges. '
    'No weight tuning on the excluded tree. All-path bounds do not exclude every shared forest; separate coupled forests remain an alternative. '
    'Stop variants after the two completed refusals; next intended-short diagnostic remains within standing 600-second authority. No terrain/layout release.')
attestation_path=R/'ChatGPT/world_model/attestations/20261114_er14_local.json';assert not attestation_path.exists()
receipts=[old_attestation_path,inputs_path,D/'checks_r1/out/IDENTITY.json',D/'focused_r1/out/TESTS.json',
    D/'probe_r1/out/REPORT.json',D/'verify_r1/out/VERIFY.json']
receipts += [D/(j['id']+'_owner.result.json') for j in ctl['jobs']]
attestation.update(written_utc=stamp,full_suite_rerun=False,carried_from=dict(path=old_attestation_path.relative_to(R).as_posix(),sha256=sha(old_attestation_path)),
    source_identity_authority='All 10956 tested source identities and complete file set match; experimental evidence changes only.',
    files=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in receipts],new_diagnostic_checks_passed=True,morphology_repair_passed=False,
    limits_of_claim='443-test cg14 pass carried, not rerun. 3000 exhaustive fields, 48 tiny proposals and 24 exact nulls pass. Both large original-error proposals are refused before fitting: conservative route incomplete, guided tree final-SSE lower bound too high. Broader all-path bounds do not exclude other shared forests. No new fixture heights, morphology repair or production adoption.')
record=R/'ChatGPT/world_model/ORIGINAL_ERROR_PATH_SELECTION_2026-11-14.md';assert not record.exists()
base=(D/'WORK_RECORD_TEMPLATE.md').read_bytes()
pointer=('**14 November - original-error path proposals rejected before new height fitting.** '
    'The pointwise nonregression corridor contains the retained pair but blocks 106731 of 177317 cells under common routing. Prior-pair guidance changes 41339 paths and reaches every cell; independent closure gives final-SSE lower bound 3593524.126826877, exceeding original 3589530.4949564757 by 3993.631870401092. '
    'Both proposals are refused before fitting. The broader all-path final bound 3571137.969143552 stays below budget, so other shared trees are not excluded. References, 34273 controls, physical limits, incision and morphology ranges are unchanged. '
    '3000 exhaustive fields, 48 tiny proposals, 24 exact nulls and complete independent Bellman/path/closure checks pass. No new morphology claim or production change. The 443-test zero-skip pass carries under all 10956 identities/file set. '
    f'Four successful owners charge {owned:.6f} test seconds under standing 600-second authority; ordinary non-test balance remains 0.83 seconds. '
    'No terrain/layout/source; attempts 20/20, layouts 197/allowance 157 preserve historical 40 overrun. Next diagnose the selected-tree error cost before bounded path exchanges; no more variants or weight tuning this round. Full LP held. '
    'Record: ChatGPT/world_model/ORIGINAL_ERROR_PATH_SELECTION_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'];edits={}
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    edits[path]=bom+pointer.encode()+nl*2+raw[len(bom):]
index=R/'ChatGPT/world_model/attestations/README.md';raw=index.read_bytes();line=next(v for v in raw.splitlines() if v.startswith(b'Current evidence:'))
edits[index]=raw.replace(line,b'Current evidence: [14 November er14 carried local pass](20261114_er14_local.json), 443 tests with zero skips under all 10956 unchanged identities and complete file set. Fresh exhaustive and full-field checks verify both original-error path refusals before fitting. No new morphology, production adoption or full-suite rerun.',1)
testing=R/'ChatGPT/world_model/TESTING.md'
edits[testing]=testing.read_bytes()+b'\n\nThe er14 evidence-only path selector tests both original stage errors independently before fitting. 3000 exhaustive fields, 48 tiny proposals and 24 exact nulls pass; the larger fixture verifies conservative routing refusal and a certified selected-tree error exclusion. The all-path lower bound does not exclude every shared tree. All 10956 identities/file set preserve the 443-test pass; no fresh suite, fitted large pair or production adoption. See ORIGINAL_ERROR_PATH_SELECTION_2026-11-14.md.\n'
readme=R/'README.md';raw=readme.read_bytes();heading=b'## Current capabilities';assert raw.count(heading)==1
position=raw.index(b'\n',raw.index(heading))+1;nl=b'\r\n' if raw[position-2:position]==b'\r\n' else b'\n'
update=('The [original-error path tests](ChatGPT/world_model/ORIGINAL_ERROR_PATH_SELECTION_2026-11-14.md) reject unsuitable routes before fitting new heights. The conservative pointwise proposal blocks part of the fixture; prior-pair guidance drains the complete fixture but has a provably excessive final-error lower bound. Other shared trees are not ruled out by the broader all-path bound. Controls, references and physical/morphology limits stay fixed. This adds experimental refusal evidence, not a terrain repair; production code is unchanged and the 443-test pass carries.').encode()
edits[readme]=raw[:position]+nl+update+nl+raw[position:]
tail=original[original.index('O.mkdir()'):]
tail=tail.replace('owners_reconciled=6,retained_failed_owners=1','owners_reconciled=4,retained_failed_owners=0').replace('tests_passed=435','tests_passed=443')
tail=tail.replace('Six owned jobs, including the retained first verification failure, charged','Four successful owned jobs charged')
tail=tail.replace('Advisory read durations and the unavailable patch-tool duration are disclosed in ADVISORY_RECEIPT.json','The reasoning reviewer used no tools; zero tool usage is recorded in ADVISORY_RECEIPT.json')
tail=tail.replace("ledger['shallow_baseline_failure_fixture_20261114']","ledger['original_error_path_selection_20261114']")
tail_code=compile(tail,str(prior)+':reused_accounting_tail','exec')
ctl.update(status=status,closed_utc=stamp,owned_test_seconds_charged=owned,known_advisory_seconds_charged=0.,total_known_processing_seconds_charged=owned,
    ordinary_non_test_seconds_remaining=ordinary_remaining,retained_failed_owners=0,tests_passed=443,tests_skipped=0,full_suite_rerun=False,reused_closure_sha256=sha(prior))
assert [sha(ledger_path),sha(retention_path)]==before
save(attestation_path,attestation);save(D/'CONTROL.json',ctl)
save(D/'ADVISORY_RECEIPT.json',dict(design_reviewer_tool_calls=0,total_known_seconds=0,unreconciled_read_receipts=0,numerical_execution_outside_owners=False))
for path,raw in edits.items():write(path,raw)
exec(tail_code)
