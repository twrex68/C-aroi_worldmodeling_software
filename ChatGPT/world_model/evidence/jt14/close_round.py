"""Close the experimental test without adopting its failed terrain recipe."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
prior=D.parent/'bf14/close_round.py';original=prior.read_text(encoding='utf-8')
helpers=original[original.index('read=lambda p:'):original.index("ctl=read(D/'CONTROL.json')")].replace('.bfclose.tmp','.jtclose.tmp')
exec(compile(helpers,str(prior)+':io_helpers','exec'))
ctl=read(D/'CONTROL.json');assert not ctl.get('closed_utc') and not O.exists()
ledger_path=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
retention_path=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(ledger_path),sha(retention_path)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']]
ledger,retention=read(ledger_path),read(retention_path)
production_plan=ledger['production_focused_plan_20261106'];allowance=production_plan['allowance_replacement_20261108'];balance=allowance['close_20261109']
assert len(ledger['owners'])==1189 and balance['owned_seconds_remaining']==.83
assert balance['new_output_bytes_remaining']==375009132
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
assert sha(D/'checks_r1/out/LOWER_BOUND.npz')==identity['lower_bound_sha256']
assert identity['exact_tree_closure'] and identity['final_sse_lower_bound']>identity['old_final_sse']
expected={'focused_r1':0,'probe_r1':0,'focused_r2':0,'verify_r1':0,'checks_r1':0}
assert set(expected)=={j['id'] for j in ctl['jobs']}
owners=[]
for job in ctl['jobs']:
    result_path=D/(job['id']+'_owner.result.json');result=read(result_path)
    assert result['accounting']['active_processes']==0 and result['elapsed_seconds']<=600
    assert result['exit_code']==expected[job['id']]
    assert not any(v.get('result')==str(result_path) for v in ledger['owners'])
    assert sha(R/job['worker'])==job['sha256']
    owners.append(dict(result=str(result_path),seconds=result['elapsed_seconds'],state=result['state'],exit_code=result['exit_code'],active_processes=0,
        peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],source='codex_joint_drainage_topology_tests',authority='standing_short_test_20261114'))
    job.update(status=result['state'],elapsed_seconds=result['elapsed_seconds'])
assert len(owners)==5 and ctl['unowned_failed_launch_seconds']==0
owned=sum(v['seconds'] for v in owners);advisory=administrative=0.;ordinary_remaining=ctl['ordinary_non_test_seconds_start']
stamp=datetime.now(timezone.utc).isoformat();status='JOINT_DRAINAGE_MECHANICS_VERIFIED_SELECTED_TREE_FAILS_FINAL_FIDELITY'
next_work=('Investigate original per-stage fidelity during joint path selection or coupled separate stage forests, under unchanged references, controls, physical limits and morphology ranges. '
    'No more weight changes on the excluded fixed-incision shared tree. These are proposed investigations, not proved necessary or sufficient repairs. '
    'Require complete drainage, original maximum-error and squared-error gates, and all morphology ranges before any real-attempt proposal. Standing 600-second short-test authority applies.')
attestation_path=R/'ChatGPT/world_model/attestations/20261114_jt14_local.json';assert not attestation_path.exists()
receipts=[old_attestation_path,inputs_path,D/'checks_r1/out/IDENTITY.json',D/'focused_r1/out/TESTS.json',
    D/'probe_r1/out/REPORT.json',D/'focused_r2/out/REPORT.json',D/'verify_r1/out/VERIFY.json']
receipts += [D/(j['id']+'_owner.result.json') for j in ctl['jobs']]
attestation.update(written_utc=stamp,full_suite_rerun=False,carried_from=dict(path=old_attestation_path.relative_to(R).as_posix(),sha256=sha(old_attestation_path)),
    source_identity_authority='All 10956 tested source identities and complete file set match; experimental evidence changes only.',
    files=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in receipts],new_diagnostic_checks_passed=True,morphology_repair_passed=False,
    limits_of_claim='443-test cg14 pass carried, not rerun. 2646 rational checks and all 3000 represented fields in 24 tiny cases pass. Complete paired fixture obeys original controls, limits and maximum errors, but final squared error and morphology fail. Independent closed-tree lower bound certifies the scoped final-SSE exclusion. No production adoption, real terrain or layout.')
record=R/'ChatGPT/world_model/JOINT_DRAINAGE_TOPOLOGY_2026-11-14.md';assert not record.exists()
base=(D/'WORK_RECORD_TEMPLATE.md').read_bytes()
pointer=('**14 November - joint drainage construction works mechanically; the selected tree fails final fidelity.** '
    'The fixed-incision experiment chooses a new shared forest, changes 61205 initialization and 66586 final receivers, drains all 177317 cells and preserves 34273 controls, exact incision, physical limits and both original maximum-error caps. '
    'Initial SSE improves to 21.032M from 21.972M, but final SSE rises to 4.203M from 3.590M. Only slope p90 passes original morphology ranges. '
    'Independent closure gives a final-SSE lower bound of 3602119.7769122357, above retained 3589530.4949564757 by 12589.281955759972. Objective weights cannot rescue this fixed-incision shared tree; other paths and incision families are not ruled out. '
    '2646 rational checks, 24 exhaustive tiny cases/3000 fields, complete original-law/raw-route checks and independent lower-bound verification pass. '
    'The 443-test zero-skip result carries under all 10956 identities/file set; no production edit, full-suite rerun or adoption. '
    f'Five successful owners charge {owned:.6f} actual test seconds under standing 600-second authority; ordinary non-test balance remains 0.83 seconds. '
    'No new terrain/layout/source; attempts 20/20, layouts 197/allowance 157 preserve historical 40 overrun. Next proposed test: fidelity-aware joint paths or coupled separate stage forests, with the same references and limits. Full LP held. '
    'Record: ChatGPT/world_model/JOINT_DRAINAGE_TOPOLOGY_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'];edits={}
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    edits[path]=bom+pointer.encode()+nl*2+raw[len(bom):]
index=R/'ChatGPT/world_model/attestations/README.md';raw=index.read_bytes();line=next(v for v in raw.splitlines() if v.startswith(b'Current evidence:'))
edits[index]=raw.replace(line,b'Current evidence: [14 November jt14 carried local pass](20261114_jt14_local.json), 443 tests with zero skips under all 10956 unchanged identities and complete file set. Fresh exhaustive and complete-field checks verify joint drainage mechanics; final fidelity and morphology remain held, with an independently certified scoped error lower bound. No production adoption or fresh full suite.',1)
testing=R/'ChatGPT/world_model/TESTING.md'
edits[testing]=testing.read_bytes()+b'\n\nThe jt14 fixed-incision joint-path prototype is checked against both original stage edge laws, not just its reduced formula. Exact rational tests and exhaustive represented-height cases verify the reduction. Complete original-reference errors and morphology remain separate acceptance gates; improved combined SSE cannot replace per-stage fidelity. Independent tree closure and a relaxed pointwise error bound exclude the selected tree only, not all joint methods. The unchanged 443-test pass carries under all 10956 identities/file set. No production adoption or fresh suite. See JOINT_DRAINAGE_TOPOLOGY_2026-11-14.md.\n'
readme=R/'README.md';raw=readme.read_bytes();heading=b'## Current capabilities';assert raw.count(heading)==1
position=raw.index(b'\n',raw.index(heading))+1;nl=b'\r\n' if raw[position-2:position]==b'\r\n' else b'\n'
update=('The [joint drainage topology experiment](ChatGPT/world_model/JOINT_DRAINAGE_TOPOLOGY_2026-11-14.md) now changes initialization and final paths together while preserving the original controls, physical limits, incision and maximum-error references. It drains the complete analytical fixture, but final squared error worsens and three terrain measures still fail. An independent lower bound excludes this particular shared tree from the old final-error gate, so further weight tuning on it is deferred. Other joint paths or coupled separate forests remain possible investigations. Production code is unchanged; the 443-test result carries and full LP remains held.').encode()
edits[readme]=raw[:position]+nl+update+nl+raw[position:]
tail=original[original.index('O.mkdir()'):]
tail=tail.replace('owners_reconciled=6,retained_failed_owners=1','owners_reconciled=5,retained_failed_owners=0').replace('tests_passed=435','tests_passed=443')
tail=tail.replace('Six owned jobs, including the retained first verification failure, charged','Five successful owned jobs charged')
tail=tail.replace('Advisory read durations and the unavailable patch-tool duration are disclosed in ADVISORY_RECEIPT.json','The reasoning reviewer used no tools; zero tool usage is recorded in ADVISORY_RECEIPT.json')
tail=tail.replace("ledger['shallow_baseline_failure_fixture_20261114']","ledger['joint_drainage_topology_20261114']")
tail_code=compile(tail,str(prior)+':reused_accounting_tail','exec')
ctl.update(status=status,closed_utc=stamp,owned_test_seconds_charged=owned,known_advisory_seconds_charged=0.,total_known_processing_seconds_charged=owned,
    ordinary_non_test_seconds_remaining=ordinary_remaining,retained_failed_owners=0,tests_passed=443,tests_skipped=0,full_suite_rerun=False,reused_closure_sha256=sha(prior))
assert [sha(ledger_path),sha(retention_path)]==before
save(attestation_path,attestation);save(D/'CONTROL.json',ctl)
save(D/'ADVISORY_RECEIPT.json',dict(design_reviewer_tool_calls=0,total_known_seconds=0,unreconciled_read_receipts=0,numerical_execution_outside_owners=False))
for path,raw in edits.items():write(path,raw)
exec(tail_code)
