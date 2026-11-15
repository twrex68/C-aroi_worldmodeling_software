"""Close an evidence-only diagnosis using the established atomic ledger tail."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
prior=D.parent/'bf14/close_round.py';original=prior.read_text(encoding='utf-8')
helpers=original[original.index('read=lambda p:'):original.index("ctl=read(D/'CONTROL.json')")].replace('.bfclose.tmp','.slclose.tmp')
exec(compile(helpers,str(prior)+':io_helpers','exec'))
ctl=read(D/'CONTROL.json');assert not ctl.get('closed_utc') and not O.exists()
ledger_path=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
retention_path=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(ledger_path),sha(retention_path)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']]
ledger,retention=read(ledger_path),read(retention_path)
production_plan=ledger['production_focused_plan_20261106'];allowance=production_plan['allowance_replacement_20261108'];balance=allowance['close_20261109']
assert len(ledger['owners'])==1171 and balance['owned_seconds_remaining']==.83
assert balance['new_output_bytes_remaining']==524732586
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
verification=read(D/'verify_r2/out/VERIFY.json');floors=read(D/'diagnose_r2/out/REPORT.json')
assert verification['passed'] and floors['passed'] and len(identity['floor_certificates_read_back'])==4
owners=[]
for job in ctl['jobs']:
    result_path=D/(job['id']+'_owner.result.json');result=read(result_path)
    assert result['accounting']['active_processes']==0 and result['elapsed_seconds']<=600
    assert result['exit_code']==(1 if job['id']=='verify_r1' else 0)
    assert not any(v.get('result')==str(result_path) for v in ledger['owners'])
    assert sha(R/job['worker'])==job['sha256']
    owners.append(dict(result=str(result_path),seconds=result['elapsed_seconds'],state=result['state'],exit_code=result['exit_code'],active_processes=0,
        peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],source='codex_stage_loss_and_headroom_tests',authority='standing_short_test_20261114'))
    job.update(status=result['state'],elapsed_seconds=result['elapsed_seconds'])
assert len(owners)==5 and ctl['unowned_failed_launch_seconds']==0
owned=sum(v['seconds'] for v in owners);advisory=administrative=0.;ordinary_remaining=ctl['ordinary_non_test_seconds_start']
stamp=datetime.now(timezone.utc).isoformat();status='REQUESTED_VALLEYS_CONFLICT_WITH_NECESSARY_DRAINAGE_FLOOR'
next_work=('Test generic drainage-aware guidance in the existing component generator, retaining the original request as the error reference and keeping its caps, controls, physical limits and morphology ranges. '
    'Require complete drainage, improved original morphology and branching/run-length evidence before any new real attempt. Standing 600-second short-test authority applies; no extra time approval.')
attestation_path=R/'ChatGPT/world_model/attestations/20261114_sl14_local.json';assert not attestation_path.exists()
receipts=[old_attestation_path,inputs_path,D/'checks_r1/out/IDENTITY.json',D/'checks_r1_owner.result.json',D/'diagnose_r1/out/REPORT.json',
    D/'diagnose_r1_owner.result.json',D/'verify_r1/out/FAILURE.txt',D/'verify_r1_owner.result.json',D/'verify_r2/out/VERIFY.json',D/'verify_r2_owner.result.json',
    D/'diagnose_r2/out/REPORT.json',D/'diagnose_r2_owner.result.json']
attestation.update(written_utc=stamp,full_suite_rerun=False,carried_from=dict(path=old_attestation_path.relative_to(R).as_posix(),sha256=sha(old_attestation_path)),
    source_identity_authority='All 10956 tested source identities and the complete file set match; evidence-only diagnostic changes.',
    files=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in receipts],
    new_diagnostic_checks_passed=True,morphology_repair_passed=False,
    limits_of_claim='443-test cg14 pass carried, not rerun. Exact 22-field replay, stage decomposition, independent raw routes and four all-path floor certificates diagnose incompatible requested valleys. No production edit, terrain change, new attempt/layout or morphology acceptance.')
record=R/'ChatGPT/world_model/STAGE_LOSS_AND_DRAINAGE_HEADROOM_2026-11-14.md';assert not record.exists()
base=(D/'WORK_RECORD_TEMPLATE.md').read_bytes()
pointer=(f'**14 November - stage losses trace to incompatible requested valleys and restored straight paths.** '
    'Unchanged v147 replay matches all 22 fields and its report. Physical clipping retains median slope 2.035514 degrees and relief 27.566860 m; initialization projects them to 0.241856/14.793610. '
    'Carving restores 1.861890/27.322983; final projection returns 0.190237/14.705902. Independent all-path certificates show 56378 initialization and 59311 cut-request core heights below necessary drainage floors; the chosen tree excludes 201/296 additional requests, with extra displacement separately recorded. '
    'Of 8562 complete long-run edges, 8558 existed initially and 7509 are restored by final projection. Uniform cuts and exact receiver ties do not explain that set. '
    'Full nominal channel depths and the non-downhill receiver limiter are diagnosed, not repaired. All controls, caps and morphology ranges remain unchanged; three final measures still fail. '
    f'The 443-test zero-skip pass carries under all {len(inputs["files"])} identities/file set. Five owners include one retained verifier metre-representation failure and charge {owned:.6f} actual test seconds under standing 600-second authority. '
    f'Ordinary non-test balance stays {ordinary_remaining:.2f} seconds; no new attempt/layout/source or full-size release. Attempts 20/20; layouts 197/allowance 157 preserve historical 40 overrun. '
    'Next: drainage-aware guidance with the original error reference preserved. Full LP held. Record: ChatGPT/world_model/STAGE_LOSS_AND_DRAINAGE_HEADROOM_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'];edits={}
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    edits[path]=bom+pointer.encode()+nl*2+raw[len(bom):]
index=R/'ChatGPT/world_model/attestations/README.md';raw=index.read_bytes();line=next(v for v in raw.splitlines() if v.startswith(b'Current evidence:'))
edits[index]=raw.replace(line,b'Current evidence: [14 November sl14 carried local pass](20261114_sl14_local.json), 443 tests with zero skips under all 10956 unchanged identities and complete file set. Fresh diagnostic checks reproduce all 22 saved fields, verify stage losses and certify necessary drainage floors over all allowed paths. No fresh full suite, production edit or morphology acceptance.',1)
testing=R/'ChatGPT/world_model/TESTING.md'
edits[testing]=testing.read_bytes()+b'\n\nThe sl14 evidence-only pass exactly replays v147 and separates physical clipping, original error-box clipping, selected-forest interval closure, edge selection and both carving passes. Independent complete raw routes and all-path Bellman certificates distinguish selected-tree constraints from necessary drainage floors. The 443-test cg14 pass carries only under all 10956 unchanged input identities and complete file set. No new production/test source, full suite or morphology acceptance. See STAGE_LOSS_AND_DRAINAGE_HEADROOM_2026-11-14.md.\n'
readme=R/'README.md';raw=readme.read_bytes();heading=b'## Current capabilities';assert raw.count(heading)==1
position=raw.index(b'\n',raw.index(heading))+1;nl=b'\r\n' if raw[position-2:position]==b'\r\n' else b'\n'
update=('The [stage-loss diagnosis](ChatGPT/world_model/STAGE_LOSS_AND_DRAINAGE_HEADROOM_2026-11-14.md) now separates request generation, clipping, routing constraints and carving. Exact replay and independent all-path certificates show that many requested valleys lie below any height that can drain to the fixed outlets. Carving temporarily restores detail, then final projection removes inadmissible cuts and restores most initial long straight paths. The next software test is drainage-aware request guidance under the original error reference, controls, limits and morphology ranges. This is evidence, not a production fix; the 443-test pass carries unchanged and full LP remains held.').encode()
edits[readme]=raw[:position]+nl+update+nl+raw[position:]
tail=original[original.index('O.mkdir()'):]
tail=tail.replace('owners_reconciled=6,retained_failed_owners=1','owners_reconciled=5,retained_failed_owners=1').replace('tests_passed=435','tests_passed=443')
tail=tail.replace('Six owned jobs, including the retained first verification failure, charged','Five owned jobs, including the retained first verification failure, charged')
tail=tail.replace('Advisory read durations and the unavailable patch-tool duration are disclosed in ADVISORY_RECEIPT.json','The reasoning reviewer used no tools; its zero tool usage is recorded in ADVISORY_RECEIPT.json')
tail=tail.replace("ledger['shallow_baseline_failure_fixture_20261114']","ledger['stage_loss_and_drainage_headroom_20261114']")
tail_code=compile(tail,str(prior)+':reused_accounting_tail','exec')
ctl.update(status=status,closed_utc=stamp,owned_test_seconds_charged=owned,known_advisory_seconds_charged=0.,
    total_known_processing_seconds_charged=owned,ordinary_non_test_seconds_remaining=ordinary_remaining,retained_failed_owners=1,
    tests_passed=443,tests_skipped=0,full_suite_rerun=False,reused_closure_sha256=sha(prior))
assert [sha(ledger_path),sha(retention_path)]==before
save(attestation_path,attestation);save(D/'CONTROL.json',ctl)
save(D/'ADVISORY_RECEIPT.json',dict(design_reviewer_tool_calls=0,total_known_seconds=0,unreconciled_read_receipts=0,numerical_execution_outside_owners=False))
for path,raw in edits.items():write(path,raw)
exec(tail_code)
