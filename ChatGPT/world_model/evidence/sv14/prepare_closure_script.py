"""Reuse the ca14 ledger/inventory closure for fresh validation and memory checks."""
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parents[3]
s=(R/'ChatGPT/world_model/evidence/ca14/close_round.py').read_text(encoding='utf-8')
def change(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b)
change('Close component acceptance and scale checks using the existing ledger protocol.',
       'Close fresh scoped-integration validation and memory checks with the existing ledger protocol.')
change('.caclose.tmp','.svclose.tmp')
change("len(j['owners'])==1091 and cl['owned_seconds_remaining']==132.68 and cl['new_output_bytes_remaining']==3067804841",
       "len(j['owners'])==1095 and cl['owned_seconds_remaining']==201.85 and cl['new_output_bytes_remaining']==3058216303")
change("ret['new_payload_bytes_since_audit']==179527416","ret['new_payload_bytes_since_audit']==189115954")
change('20261114_ca14_local.json','20261114_sv14_local.json')
change("assert att['passed'] and att['tests_run']==410 and not att['full_suite_rerun'] and att['evidence_only_carry_forward']\nassert att['author_component_improvement_accepted']",
       "assert att['passed'] and att['tests_run']==413 and att['full_suite_rerun'] and not att['evidence_only_carry_forward']")
change('evidence/rp14/TEST_INPUTS_BEFORE.json','evidence/sv14/TEST_INPUTS_BEFORE.json')
change('codex_component_acceptance_scale','codex_scoped_validation_memory')
change("len(owners)==len(ctl['jobs'])==2","len(owners)==len(ctl['jobs'])==3")
change('COMPONENT_IMPROVEMENT_ACCEPTED_BOUNDED_SCALE_CHECKED_FULL_LP_HELD','SCOPED_INTEGRATION_TESTED_MEMORY_CENSUS_COMPLETE_FULL_SIZE_HELD')
change('tests_passed_carried_forward=410','tests_passed=413')
change('full_suite_rerun=False,retained_failed_owners=0','full_suite_rerun=True,retained_failed_owners=0,prior_si14_timeouts_preserved=2')
change('author_component_improvement_accepted=True','prior_rr14_component_acceptance_preserved=True')
start=s.index('next_work=(');end=s.index('record=R/',start)
s=s[:start]+'''next_work=('Complete the explicit v141 helper binding and mutation-refusal regression, then measure full-size native workspace/runtime '
    'before any new real-unit profile release. Current full test snapshot binds the helper; per-profile closure remains incomplete. '
    'Maintain reference-bank and scientific gates. No new terrain, layout or resource request for this completed validation pass.')
'''+s[end:]
change('COMPONENT_ACCEPTANCE_AND_SCALE_PLAN_2026-11-14.md','SCOPED_INTEGRATION_VALIDATION_2026-11-14.md')
start=s.index('pointer=(');end=s.index('docs=[',start)
s=s[:start]+'''pointer=('**14 November - scoped integration passes413 local tests; memory overlap measured.** '
    'The unchanged v144/real-unit v2 integration passes the complete Windows suite with zero skips, including three new regressions. '
    'All10,945 input identities and file set match; si14 timeouts remain retained. Stored22-field publication/resume and full-size refusal verify on temporary fixtures. '
    'Both analytical memory probes drain all14,641 cells and preserve controls/cut bounds. The stronger fixture exercises32 search iterations in each stage. '
    'Visible flood callers plus named native arrays project to4,950,462,216 bytes on the inland frame, not a full-size RSS measurement or complete memory bound. '
    'All three owners close successfully. The called v141 helper is bound by the full test snapshot but must be explicitly added to the v2 profile code list, with mutation-refusal coverage, before full-size release. '
    'Native-workspace/runtime and scientific qualification remain open; full-size construction stays held. '
    f'{remaining:.2f} owned seconds remain. Attempts17/17; layouts195/allowance155 preserve the historical40 overrun, none available. '
    'The approved200 seconds were credited once; no extra allowance, saved terrain, layout or admission. No additional resource request for this completed pass. '
    'Record: ChatGPT/world_model/SCOPED_INTEGRATION_VALIDATION_2026-11-14.md.')
'''+s[end:]
change('owners_reconciled=2,retained_failed_owners=0','owners_reconciled=3,retained_failed_owners=0,prior_si14_timeouts_preserved=2')
change('tests_carried_forward=410,skips=0,full_suite_rerun=False','fresh_tests_passed=413,skips=0,full_suite_rerun=True')
change("R/'ChatGPT/world_model/attestations/README.md'}","R/'ChatGPT/world_model/attestations/README.md',R/'ChatGPT/world_model/TESTING.md'}")
change('Both owners closed successfully.','All three owners closed successfully.')
change('The 410-test zero-skip local pass remains applicable after all 10,942 input identities and file set match. No fresh suite or hosted run. ',
       'The fresh413-test local suite passes with zero skips; all10,945 input identities and file set match. Earlier timeouts retained, no hosted run. ')
change('Product value: the author decision is bound to the accepted component; measured schema and analytical kernel checks identify concrete integration work toward the full 50 m inland plate.',
       'Product value: scoped requested-path integration and stored-stage custody pass the complete suite; measured search overlap informs the remaining full-size memory plan.')
change("cl['layout_note']+=' | ca14: author accepts unchanged rr14 v143 component improvement; no new attempt or layout. Existing counts and historical40 overrun unchanged.'",
       "cl['layout_note']+=' | sv14: scoped integration tests and two analytical memory probes pass; no new attempt or layout. Accepted rr14 judgment and historical40 overrun unchanged.'")
change("j['component_acceptance_scale_20261114']=dict(record=str(record),acceptance=str(D/'ACCEPTANCE.json'),checkpoint=str(sp),",
       "j['scoped_validation_memory_20261114']=dict(record=str(record),approval=str(D/'APPROVAL.json'),checkpoint=str(sp),")
dest=D/'close_round.py';assert not dest.exists();dest.write_text(s,encoding='utf-8')
