"""Adapt the established mg14 closure protocol before executing it once."""
from pathlib import Path
D=Path(__file__).resolve().parent
source=(D.parent/'mg14/close_round.py').read_text(encoding='utf-8')
replacements={
    '.mgclose.tmp':'.pgclose.tmp',
    "len(ledger['owners'])==1142 and balance['owned_seconds_remaining']==17.81":"len(ledger['owners'])==1147 and balance['owned_seconds_remaining']==8.54",
    "balance['new_output_bytes_remaining']==614912407":"balance['new_output_bytes_remaining']==605316270",
    '20261114_mg14_local.json':'20261114_pg14_local.json',
    "attestation['tests_run']==428":"attestation['tests_run']==435",
    "(1 if job['id']=='verify_r1' else 0)":"(1 if job['id'] in ('probe_r1','probe_r2') else 0)",
    "source='codex_morphology_gate_tests'":"source='codex_request_guided_path_tests'",
    "assert len(owners)==5":"assert len(owners)==7",
    'advisory=8.1072644+1.1583740':'advisory=1.6863519+0.2730697+0.3165756',
    'ctl[\'unowned_failed_launch_seconds\']==0':'ctl[\'unowned_failed_launch_seconds\']==0.2320487',
    "status='MORPHOLOGY_STATUS_GATE_TESTED_TERRAIN_REPAIR_UNPROVEN'":"status='REQUEST_GUIDED_COMPONENT_REPAIRED_REAL_MORPHOLOGY_UNPROVEN'",
    'retained_failed_owners=1':'retained_failed_owners=2',
    'unreconciled_advisory_receipts=2':'unreconciled_advisory_receipts=6',
    'tests_passed=428':'tests_passed=435',
    'owners_reconciled=5':'owners_reconciled=7',
    'MORPHOLOGY_GATE_AND_FAN_CONSUMER_2026-11-14.md':'REQUEST_GUIDED_PATH_REPAIR_2026-11-14.md',
    "ledger['morphology_gate_and_fan_consumer_20261114']":"ledger['request_guided_path_repair_20261114']",
    'Five owned jobs charged':'Seven owned jobs charged',
    'Two fan-draft read durations remain unavailable, not zero.':'Six review/test-preparation read durations remain unavailable, not zero.'}
for old,new in replacements.items():
    assert old in source,old;source=source.replace(old,new)
start=source.index('next_work=');end=source.index('ctl.update(',start)
source=source[:start]+'''next_work=('Use a small failure fixture for the saved shallow-baseline/fixed-anchor regime. '
    'Require old banding to reproduce, then complete drainage, exact controls and unchanged slope/Hurst ranges before another real attempt. '
    'Standing 600-second short-test authority already covers the next bounded test.')
'''+source[end:]
start=source.index("save(D/'ADVISORY_RECEIPT.json'");end=source.index('record=R/',start)
source=source[:start]+'''save(D/'ADVISORY_RECEIPT.json',dict(design_and_review_known_seconds=1.6863519,
    independent_verifier_preparation_known_seconds=0.2730697,test_preparation_known_seconds=0.3165756,
    total_known_seconds=advisory,unreconciled_receipts=6,
    unreconciled='Six read-only shell durations were unavailable from agent receipts. Rounded outer orchestration times are not substituted for exact shell timing.',
    numerical_execution_outside_owners=False))
'''+source[end:]
start=source.index("base=f'''");end=source.index("docs=['AGENTS.md'",start)
source=source[:start]+'''base=(D/'WORK_RECORD_TEMPLATE.md').read_bytes()
pointer=(f'**14 November - request-guided component paths repaired; real morphology remains held.** '
    'Opt-in v146 preserves feasible clipped requests or proposes one request-floor forest, closes it against the original minimax intervals and retains it only for strictly lower float32 squared error without worse maximum error. '
    'The pd14 outlier changes one cell rather than 186 and attains SSE 9216. Flat/tilted fixtures improve. The 66049-cell component reduces initialization squared error 14.8 percent; both prior/new versions already meet the four original ranges, so real banding is not proved repaired. '
    'Independent controls, physical budgets, all edges/routes and same-referee morphology verify. All 22 adapter fields match the prototype and resume exactly. '
    f'Fresh full suite 435 tests, zero skips; all {len(inputs["files"])} identities/file set match. Seven owners close, including startup and metric-grid preflight failures. '
    f'Actual test usage {owned:.6f} seconds is charged under standing 600-second authority. Known preparation {advisory:.7f} seconds leaves {ordinary_remaining:.2f} ordinary non-test seconds; six unavailable read durations remain explicit. '
    'No small time request, new terrain/layout/source or full-size release. Real-unit schemas and the helper guard refuse the new path above component scope. Attempts 20/20; layouts 197/allowance 157 preserve historical 40 overrun. Full LP held. '
    'Record: ChatGPT/world_model/REQUEST_GUIDED_PATH_REPAIR_2026-11-14.md.')
'''+source[end:]
start=source.index("new=(f'Current evidence:");end=source.index('O.mkdir()',start)
source=source[:start]+'''new=(f'Current evidence: [14 November pg14 fresh local pass](20261114_pg14_local.json), 435 tests with zero skips under all {len(inputs["files"])} pre-run identities and complete input set. '
    'Seven new regressions cover request-guided component paths, exact defaults, guards and stored custody. Independent complete-field checks pass; all 22 adapter fields match the frozen prototype. '
    'Both old/new manufactured components meet unchanged scalar ranges; real morphology remains unproved. Prior mg14 and earlier evidence remain unchanged.').encode()
write(index,raw.replace(line,new,1))
testing=R/'ChatGPT/world_model/TESTING.md'
write(testing,testing.read_bytes()+b'\\n\\n`test_request_guided_paths.py` adds seven regressions for explicit request-floor guidance: exact physical clipping, controlled baseline comparisons, fixed-anchor fallback, unchanged defaults/nulls, invalid options and component-size refusal, and actual checkpoint/resume/custody with real-route refusal. The pg14 complete local pass is 435 tests, zero skips. Independent checks cover all saved edges and physical budgets; all 22 adapter fields match the prototype. Both old/new manufactured components already pass the original ranges, so this is not a regression reproduction or repair of real banding. Exact-clipped guidance returns physically closed intervals; other branches return minimax-closed intervals. The returned height still respects the previous maximum error in every case.\\n')
'''+source[end:]
start=source.index("extra=['README.md'");end=source.index('paths={p for p in D.rglob',start)
source=source[:start]+'''extra=['README.md','ChatGPT/world_model/TESTING.md','ChatGPT/world_model/attestations/README.md',
       'ChatGPT/world_model/district_carver.py','ChatGPT/world_model/drainage_contracts.py',
       'ChatGPT/world_model/tests/test_request_guided_paths.py',
       'v3_new_world/modeling/scripts/l3_plains_stage_v146.py',
       'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v146.py']
'''+source[end:]
line="ledger['non_owner_advisory_seconds_charged']=ledger.get('non_owner_advisory_seconds_charged',0)+advisory"
source=source.replace(line,line+"\nledger['non_owner_advisory_records'].append(dict(path=str(D/'ADVISORY_RECEIPT.json'),seconds=advisory,unreconciled_read_receipts=6))")
source=source.replace('ordinary_remaining=round(ctl[', 'administrative=ctl[\'unowned_failed_launch_seconds\']\nordinary_remaining=round(ctl[')
source=source.replace("-advisory,2)","-advisory-administrative,2)")
source=source.replace('owned+advisory','owned+advisory+administrative')
source=source.replace('known_advisory_seconds_charged=advisory,',
    'known_advisory_seconds_charged=advisory,administrative_failure_seconds_charged=administrative,')
source=source.replace("ledger['owners'].extend(owners);ledger['new_owned_seconds']+=owned",
    "ledger['owners'].extend(owners);ledger['new_owned_seconds']+=owned\nledger['unowned_failed_launch_seconds']+=administrative")
source=source.replace("'known advisory preparation charged {advisory:.7f} ordinary seconds.",
    "'known advisory preparation charged {advisory:.7f} ordinary seconds; the retained administrative preparation failure adds {administrative:.7f} seconds.")
assert '428' not in source and 'evidence/mg14' not in source
compile(source,str(D/'close_round.py'),'exec')
with (D/'close_round.py').open('x',encoding='utf-8',newline='\n') as f:f.write(source)
