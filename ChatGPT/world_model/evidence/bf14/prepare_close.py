"""Adapt the established closure protocol for evidence-only failure comparison."""
from pathlib import Path
D=Path(__file__).resolve().parent
source=(D.parent/'pg14/close_round.py').read_text(encoding='utf-8')
def replace(old,new):
    global source
    assert old in source,old
    source=source.replace(old,new)
def block(start,end,new):
    global source
    left=source.index(start);right=source.index(end,left)
    source=source[:left]+new+source[right:]
replace('.pgclose.tmp','.bfclose.tmp')
replace("len(ledger['owners'])==1147 and balance['owned_seconds_remaining']==8.54", "len(ledger['owners'])==1154 and balance['owned_seconds_remaining']==6.03")
replace("balance['new_output_bytes_remaining']==605316270", "balance['new_output_bytes_remaining']==584883756")
block("attestation_path=R/", "assert sha(R/'ChatGPT/world_model/profiles/", '''identity=read(D/'checks_r1/out/IDENTITY.json');assert identity['passed'] and not identity['full_suite_rerun']
old_attestation_path=R/identity['carried_attestation']['path']
assert sha(old_attestation_path)==identity['carried_attestation']['sha256']
old_attestation=read(old_attestation_path)
for row in old_attestation['files']:assert sha(R/row['path'])==row['sha256'],row['path']
inputs_path=D.parent/'pg14/TEST_INPUTS.json';inputs=read(inputs_path)
actual_files=sorted(set(subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard','--',*inputs['pathspecs']],cwd=R).decode('utf-8').strip('\\0').split('\\0')))
assert actual_files==[v['path'] for v in inputs['files']]
for row in inputs['files']:assert sha(R/row['path'])==row['sha256'],row['path']
verification=read(D/'verify_r1/out/VERIFY.json');assert verification['passed']
comparison=read(D/'compare_r1/out/REPORT.json');assert comparison['passed'] and not comparison['morphology_ranges_met']
assert comparison['comparison']['changed_initial_cells']==comparison['comparison']['changed_final_cells']==0
attestation_path=R/'ChatGPT/world_model/attestations/20261114_bf14_local.json';assert not attestation_path.exists()
attestation=dict(old_attestation)
receipts=[old_attestation_path,inputs_path,D/'checks_r1/out/IDENTITY.json',D/'checks_r1_owner.result.json',
          D/'verify_r1/out/VERIFY.json',D/'verify_r1_owner.result.json',D/'baseline_r1/out/REPORT.json',
          D/'compare_r1/out/REPORT.json',D/'baseline_r1/out/CONFIG.json',D/'compare_r1/out/COMPARISON_INPUTS.json']
attestation.update(written_utc=datetime.now(timezone.utc).isoformat(),full_suite_rerun=False,
    carried_from=dict(path=old_attestation_path.relative_to(R).as_posix(),sha256=sha(old_attestation_path)),
    source_identity_authority='All 10953 prior tested inputs and the complete file set match before publication; evidence-only changes.',
    files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in receipts],
    new_comparison_passed=True,morphology_repair_passed=False,
    limits_of_claim='435-test pass carried from pg14, not rerun. Fresh owned numerical comparison reproduces the failure symptoms; v146 returns unchanged failed morphology. No production edit, terrain attempt, layout or full-size release.')
assert attestation['passed'] and attestation['tests_run']==435 and not attestation['skips']
save(attestation_path,attestation)
''')
replace("assert result['exit_code']==(1 if job['id'] in ('probe_r1','probe_r2') else 0)", "assert result['exit_code']==0")
replace("source='codex_request_guided_path_tests'", "source='codex_banding_failure_fixture_tests'")
replace("assert len(owners)==7 and ctl['unowned_failed_launch_seconds']==0.2320487", "assert len(owners)==5 and ctl['unowned_failed_launch_seconds']==0")
replace('advisory=1.6863519+0.2730697+0.3165756', "advisory_receipt=read(D/'ADVISORY_RECEIPT.json');advisory=advisory_receipt['total_known_seconds']")
replace("status='REQUEST_GUIDED_COMPONENT_REPAIRED_REAL_MORPHOLOGY_UNPROVEN'", "status='BANDING_FIXTURE_REPRODUCED_V146_UNCHANGED_FAILURE'")
block('next_work=', 'ctl.update(', '''next_work=('Trace the 127 initial request-floor topology interval conflicts on the frozen bf14 fixture. '
    'Distinguish proposal-specific obstruction from global infeasibility while preserving controls, physical bounds and original morphology ranges. '
    'Do not propose another real attempt until the failure fixture drains and passes those unchanged ranges. '
    'The next bounded diagnostic is covered by standing 600-second short-test authority.')
''')
replace('retained_failed_owners=2','retained_failed_owners=0')
replace('unreconciled_advisory_receipts=6','unreconciled_advisory_receipts=0')
replace('full_suite_rerun=True','full_suite_rerun=False')
block("save(D/'ADVISORY_RECEIPT.json'", "record=R/", '')
replace('REQUEST_GUIDED_PATH_REPAIR_2026-11-14.md','SHALLOW_BASELINE_FAILURE_FIXTURE_2026-11-14.md')
block('pointer=(', "docs=['AGENTS.md'", '''pointer=(f'**14 November - shallow-baseline failure reproduced; v146 leaves it unchanged.** '
    'The frozen 177317-cell analytical fixture uses measured real-frame gradients, one pilot anchor and a 21-cell fixed collar. '
    'The requested field meets all four existing ranges, while v145 and v146 return identical initial/final heights with median slope 0.139953 degrees and Hurst 0.086073, both below range. '
    'Initial witnesses are 71.07 percent southeast; 82.17 percent of interior constraints are near binding, all using half the baseline fall. Final raw straight runs reach 8.914 km. '
    'This reproduces numerical failure symptoms, not exact real-frame appearance. v146 rejects its initial proposal at 127 conflicting interval cells and its final proposal for worse squared error. '
    'Independent saved-field controls, physical budgets, witness drops/routes, raw drainage, slope and same-referee morphology verify. '
    f'The 435-test zero-skip local pass carries under all {len(inputs["files"])} exact identities/file set; no fresh full suite or production change. '
    f'Five successful owners charge {owned:.6f} actual test seconds under standing 600-second authority; {ordinary_remaining:.2f} ordinary non-test seconds remain. '
    'No new terrain, layout, source or full-size release. Attempts 20/20; layouts 197/allowance 157 retain historical 40 overrun. '
    'Next: diagnose the 127 topology conflicts on this fixed regression before any further real attempt. Full LP held. '
    'Record: ChatGPT/world_model/SHALLOW_BASELINE_FAILURE_FIXTURE_2026-11-14.md.')
''')
block("new=(f'Current evidence:", 'O.mkdir()', '''new=(f'Current evidence: [14 November bf14 carried local pass](20261114_bf14_local.json), 435 tests with zero skips under all {len(inputs["files"])} unchanged identities and complete input set. '
    'No fresh full suite or production edit. Fresh independent checks verify the frozen banding failure comparison; v146 returns the same failed terrain as v145. '
    'The original pg14 fresh pass remains unchanged.').encode()
write(index,raw.replace(line,new,1))
testing=R/'ChatGPT/world_model/TESTING.md'
write(testing,testing.read_bytes()+b'\\n\\nThe evidence-only bf14 shallow-baseline comparison freezes measured-gradient controls before running v145 and v146. It reproduces below-range slope/Hurst and long straight drainage; v146 falls back to identical failed heights. The 435-test pg14 pass is carried only under all 10953 unchanged identities and complete file set. Fresh independent saved-field checks are separate owned jobs, not a fresh full-suite claim. See SHALLOW_BASELINE_FAILURE_FIXTURE_2026-11-14.md.\\n')
readme=R/'README.md';raw=readme.read_bytes();nl=b'\\r\\n' if b'\\r\\n' in raw else b'\\n'
heading=b'## Current capabilities'+nl
assert raw.count(heading)==1
update=('The [shallow-baseline failure comparison](ChatGPT/world_model/SHALLOW_BASELINE_FAILURE_FIXTURE_2026-11-14.md) now reproduces the held terrain failure numerically in a 177,317-cell analytical fixture. The requested surface meets the original ranges, but v145 and v146 return identical failed slope/Hurst and long straight drainage. The new path proposal conflicts at 127 interval cells and falls back safely. Controls, bounds and ranges remain unchanged; the next repair must pass this frozen regression before another real attempt. No new production release or visual acceptance.').encode()
write(readme,raw.replace(heading,heading+nl+update+nl,1))
''')
replace('owners_reconciled=7','owners_reconciled=5')
block("extra=['README.md'", "paths={p for p in D.rglob", "extra=['README.md','ChatGPT/world_model/TESTING.md','ChatGPT/world_model/attestations/README.md']\n")
replace('Seven owned jobs charged','Five owned jobs charged')
replace('Six review/test-preparation read durations remain unavailable, not zero.', 'Advisory read durations are recorded in ADVISORY_RECEIPT.json; no numerical work ran outside owners.')
replace('unreconciled_read_receipts=6','unreconciled_read_receipts=0')
replace("ledger['request_guided_path_repair_20261114']", "ledger['shallow_baseline_failure_fixture_20261114']")
assert '20261114_pg14_local.json' not in source
assert 'unreconciled_advisory_receipts=6' not in source
compile(source,str(D/'close_round.py'),'exec')
with (D/'close_round.py').open('x',encoding='utf-8',newline='\n') as stream:stream.write(source)
