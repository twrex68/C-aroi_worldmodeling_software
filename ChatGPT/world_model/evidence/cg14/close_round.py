"""Close the verified short tests using the existing inventory/accounting tail."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
prior=D.parent/'bf14/close_round.py';original=prior.read_text(encoding='utf-8')
helpers=original[original.index('read=lambda p:'):original.index("ctl=read(D/'CONTROL.json')")].replace('.bfclose.tmp','.cgclose.tmp')
exec(compile(helpers,str(prior)+':io_helpers','exec'))
ctl=read(D/'CONTROL.json');assert not ctl.get('closed_utc') and not O.exists()
ledger_path=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
retention_path=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(ledger_path),sha(retention_path)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']]
ledger,retention=read(ledger_path),read(retention_path)
production_plan=ledger['production_focused_plan_20261106'];allowance=production_plan['allowance_replacement_20261108'];balance=allowance['close_20261109']
assert len(ledger['owners'])==1163 and balance['owned_seconds_remaining']==1.25
assert balance['new_output_bytes_remaining']==552168955
assert ledger['candidate_attempts_used']==ledger['candidate_attempts_max']==20
assert balance['comparison_layouts_used_cumulative']==197 and balance['comparison_layouts_remaining']==0
assert allowance['comparison_layouts_cumulative_ceiling']==157
assert shutil.disk_usage(R).free>=ledger['min_free_bytes']
attestation_path=R/'ChatGPT/world_model/attestations/20261114_cg14_local.json';attestation=read(attestation_path)
assert attestation['passed'] and attestation['tests_run']==443 and not attestation['skips'] and attestation['full_suite_rerun']
for row in attestation['files']:assert sha(R/row['path'])==row['sha256'],row['path']
inputs=read(D/'TEST_INPUTS.json')
actual=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*inputs['pathspecs']],cwd=R).decode('utf-8').strip('\0').split('\0')))
assert actual==[v['path'] for v in inputs['files']]
for row in inputs['files']:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
verification=read(D/'verify_r2/out/VERIFY.json');assert verification['passed'] and all(verification['retained_fields_match_prototype'].values())
owners=[]
for job in ctl['jobs']:
    result_path=D/(job['id']+'_owner.result.json');result=read(result_path)
    assert result['accounting']['active_processes']==0 and result['elapsed_seconds']<=600
    assert result['exit_code']==(1 if job['id'] in ('probe_r1','verify_r1') else 0)
    assert not any(v.get('result')==str(result_path) for v in ledger['owners'])
    assert sha(R/job['worker'])==job['sha256']
    owners.append(dict(result=str(result_path),seconds=result['elapsed_seconds'],state=result['state'],exit_code=result['exit_code'],active_processes=0,
        peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes'],source='codex_ceiling_guided_routing_tests',authority='standing_short_test_20261114'))
    job.update(status=result['state'],elapsed_seconds=result['elapsed_seconds'])
assert len(owners)==8
owned=sum(v['seconds'] for v in owners);advisory=0.;administrative=.1840509+.2406813
ordinary_remaining=round(ctl['ordinary_non_test_seconds_start']-administrative,2);assert ordinary_remaining>=0
stamp=datetime.now(timezone.utc).isoformat();status='CEILING_GUIDED_COMPONENT_IMPROVED_MORPHOLOGY_HELD'
next_work=('Diagnose the remaining loss of median slope/relief and longer straight paths on the frozen fixture, separating initialization from dissection. '
    'Keep the original error cap, physical limits, controls and morphology ranges. No real attempt before the fixture demonstrates acceptable morphology. Standing 600-second short-test authority applies.')
record=R/'ChatGPT/world_model/CEILING_GUIDED_ROUTING_2026-11-14.md';assert not record.exists()
base=(D/'WORK_RECORD_TEMPLATE.md').read_bytes()
pointer=(f'**14 November - generic ceiling-guided routing improves fit; morphology remains held.** '
    'Opt-in v147 uses the existing feasible upper witness to propose a complete forest inside the original error box. '
    'Initialization SSE falls 21.96 percent on the frozen 177,317-cell fixture, with the same 66.17204284667969 m maximum error, exact 34,273 controls, zero interval conflicts and complete drainage. '
    'Slope p50 0.190237, relief 14.705902 m and Hurst 0.350259 still fail; p90 4.560112 now passes. Long straight paths persist and p99 grows to 7.23 km. '
    'The shared inward-rounding defect on float64 varying distances is fixed without tolerance changes. Twenty-one generic transfer cases, independent complete saved fields and all 22 prototype matches verify. '
    f'Fresh full suite 443, zero skips; all {len(inputs["files"])} identities/file set match. Eight owners, including two retained failures, charge {owned:.6f} test seconds; administrative failures {administrative:.7f} seconds leave {ordinary_remaining:.2f} ordinary seconds. '
    'Standing 600-second short-test authority remains independent. No new real terrain/layout/source or full-size release. Attempts 20/20; layouts 197/allowance 157 retain historical 40 overrun. Full LP held. '
    'Record: ChatGPT/world_model/CEILING_GUIDED_ROUTING_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'];edits={}
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    edits[path]=bom+pointer.encode()+nl*2+raw[len(bom):]
index=R/'ChatGPT/world_model/attestations/README.md';raw=index.read_bytes();line=next(v for v in raw.splitlines() if v.startswith(b'Current evidence:'))
edits[index]=raw.replace(line,b'Current evidence: [14 November cg14 fresh local pass](20261114_cg14_local.json), 443 tests with zero skips and all 10956 source identities/file set verified. Generic ceiling-guided routing improves the frozen failure fixture under its original cap. Complete independent readback passes; three morphology ranges still fail and real terrain remains held.',1)
testing=R/'ChatGPT/world_model/TESTING.md'
edits[testing]=testing.read_bytes()+b'\n\n`test_ceiling_guided_paths.py` adds eight reusable regressions: strict represented rounding/minimality, float64 variable geometry, dihedral exact nulls, a controlled shallow plane, cut-only anchor fallback, guards, byte-preserved producer nulls and actual component checkpoint/resume/custody with real-route refusal. The cg14 fresh suite passes 443 tests, zero skips. Independent checks cover all 22 saved fields and 21 transfer cases. The frozen bands fixture improves inside its original error box, but three of four morphology ranges still fail and long straight paths persist. See CEILING_GUIDED_ROUTING_2026-11-14.md.\n'
readme=R/'README.md';raw=readme.read_bytes();heading=b'## Current capabilities';assert raw.count(heading)==1
position=raw.index(b'\n',raw.index(heading))+1;nl=b'\r\n' if raw[position-2:position]==b'\r\n' else b'\n'
update=('The [ceiling-guided routing repair](ChatGPT/world_model/CEILING_GUIDED_ROUTING_2026-11-14.md) adds a generic opt-in path proposal to the existing district generator. It improves the frozen failure fixture by 21.96 percent in initialization squared error under the unchanged maximum-error cap, exact controls and physical limits. A shared represented-drop rounding defect is also fixed. All 443 local tests and independent saved-field checks pass. Three morphology ranges still fail and long straight drainage remains, so the full LP and real-attempt holds remain. No source patches or world-specific exception enter the method.').encode()
edits[readme]=raw[:position]+nl+update+nl+raw[position:]
tail=original[original.index('O.mkdir()'):]
tail=tail.replace('owners_reconciled=6,retained_failed_owners=1','owners_reconciled=8,retained_failed_owners=2').replace('tests_passed=435','tests_passed=443').replace('full_suite_rerun=False','full_suite_rerun=True')
tail=tail.replace('Six owned jobs, including the retained first verification failure, charged','Eight owned jobs, including two retained failures, charged')
tail=tail.replace('Advisory read durations and the unavailable patch-tool duration are disclosed in ADVISORY_RECEIPT.json', 'The reasoning reviewer used no tools; two administrative failures charged {administrative:.7f} seconds')
tail=tail.replace("ledger['shallow_baseline_failure_fixture_20261114']","ledger['ceiling_guided_routing_20261114']")
tail=tail.replace("extra=['README.md','ChatGPT/world_model/TESTING.md','ChatGPT/world_model/attestations/README.md']", "extra=['README.md','ChatGPT/world_model/TESTING.md','ChatGPT/world_model/attestations/README.md','ChatGPT/world_model/district_carver.py','ChatGPT/world_model/drainage_contracts.py','ChatGPT/world_model/tests/test_ceiling_guided_paths.py','v3_new_world/modeling/scripts/l3_plains_stage_v147.py','v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v147.py']")
tail_code=compile(tail,str(prior)+':reused_accounting_tail','exec')
ctl.update(status=status,closed_utc=stamp,owned_test_seconds_charged=owned,known_advisory_seconds_charged=0.,
    unowned_failed_launch_seconds=administrative,total_known_processing_seconds_charged=owned+administrative,
    ordinary_non_test_seconds_remaining=ordinary_remaining,retained_failed_owners=2,tests_passed=443,tests_skipped=0,
    full_suite_rerun=True,reused_closure_sha256=sha(prior))
assert [sha(ledger_path),sha(retention_path)]==before
save(D/'CONTROL.json',ctl)
save(D/'ADMIN_FAILURE.json',dict(failures=[dict(seconds=.1840509,reason='Sandbox denied base interpreter before administrative edit script started'),
    dict(seconds=.2406813,reason='Preparation asserted all-CRLF input; no file written before assertion; corrected to preserve mixed endings')],total_seconds=administrative))
save(D/'ADVISORY_RECEIPT.json',dict(design_reviewer_tool_calls=0,total_known_seconds=0,unreconciled_read_receipts=0,numerical_execution_outside_owners=False))
for path,raw in edits.items():write(path,raw)
exec(tail_code)
