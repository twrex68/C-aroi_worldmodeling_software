"""Reuse ca14 accounting closure, retaining both incomplete validation owners."""
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parents[3]
s=(R/'ChatGPT/world_model/evidence/ca14/close_round.py').read_text(encoding='utf-8')
def change(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b)
change('Close component acceptance and scale checks using the existing ledger protocol.','Close scoped integration with incomplete validation using the existing ledger protocol.')
change('REUSE CHECK: rr14 closure, with no new attempt/layout or resource credit.','REUSE CHECK: ca14 closure, with no new attempt/layout or resource credit.')
change('.caclose.tmp','.siclose.tmp')
change("len(j['owners'])==1091 and cl['owned_seconds_remaining']==132.68 and cl['new_output_bytes_remaining']==3067804841",
       "len(j['owners'])==1093 and cl['owned_seconds_remaining']==129.01 and cl['new_output_bytes_remaining']==3065492907")
change("ret['new_payload_bytes_since_audit']==179527416","ret['new_payload_bytes_since_audit']==181839350")
change('20261114_ca14_local.json','20261114_si14_incomplete.json')
change("assert att['passed'] and att['tests_run']==410 and not att['full_suite_rerun'] and att['evidence_only_carry_forward']\nassert att['author_component_improvement_accepted']",
       "assert not att['passed'] and att['tests_run'] is None and att['full_suite_rerun'] and not att['evidence_only_carry_forward']")
change('evidence/rp14/TEST_INPUTS_BEFORE.json','evidence/si14/TEST_INPUTS_BEFORE.json')
change("and v['exit_code']==0","and v['exit_code']==124 and v['state']=='TIME_LIMIT'")
change('codex_component_acceptance_scale','codex_scoped_requested_integration')
change('COMPONENT_IMPROVEMENT_ACCEPTED_BOUNDED_SCALE_CHECKED_FULL_LP_HELD','SCOPED_INTEGRATION_VALIDATION_INCOMPLETE_PUBLICATION_HELD')
change("tests_passed_carried_forward=410,\n    tests_skipped=0,full_suite_rerun=False,retained_failed_owners=0,source_admissions=0,\n    author_component_improvement_accepted=True",
       "tests_passed_carried_forward=0,\n    tests_skipped=None,full_suite_rerun=True,retained_failed_owners=2,source_admissions=0,\n    complete_local_pass=False,publication_held=True")
start=s.index('next_work=(');end=s.index("record=R/",start)
s=s[:start]+'''next_work=('Approve the prepared +200-second continuation: complete the unchanged-source local suite within180 seconds, '
    'then the prepared20-second analytical memory census if it passes. Existing50 MB output allowance; no terrain, layout or elevation. '
    'No automatic retry. Publication and full-size release remain held; the accepted rr14 component judgment stays closed.')
'''+s[end:]
change('COMPONENT_ACCEPTANCE_AND_SCALE_PLAN_2026-11-14.md','SCOPED_REQUESTED_INTEGRATION_2026-11-14.md')
start=s.index('pointer=(');end=s.index("docs=[",start)
s=s[:start]+'''pointer=('**14 November - scoped requested-path integration prepared; validation incomplete.** '
    'Plains v144 passes the registered scope into the accepted algorithm; real-unit v2 binds the existing descriptor/journal route and22 retained fields. '
    'The inland blob budget is1,186,483,636 bytes including64 KiB archive headroom; no global storage or memory limit changed. '
    'Full-size construction still refuses before output. Source commit e45ec9018 is local only. '
    'The full suite timed out at120.128220 seconds without a final report; the focused diagnostic timed out at7.028642 seconds during its first integration test. '
    'No completed test count or assertion outcome is claimed. Both failed owners are retained and closed. '
    'The prior410-test pass does not cover the changed source; all10,945 current snapshot identities and the file set match. '
    f'{remaining:.2f} owned seconds remain. Attempts17/17; layouts195/allowance155 retain the historical40 overrun, none available. '
    'No new saved terrain, layout or source admission. Publication is held pending a complete local pass. '
    'A concrete200-second continuation requests+200 seconds for180-second full testing and20-second analytical memory inspection, using50 MB existing storage. '
    'This request is pending and uncredited; no automatic retry or full-size release. The accepted rr14 component is not reopened. '
    'Record: ChatGPT/world_model/SCOPED_REQUESTED_INTEGRATION_2026-11-14.md.')
'''+s[end:]
change('owners_reconciled=2,retained_failed_owners=0','owners_reconciled=2,retained_failed_owners=2')
change('tests_carried_forward=410,skips=0,full_suite_rerun=False','tests_carried_forward=0,skips=None,full_suite_rerun=True,complete_local_pass=False,publication_held=True')
change("author_component_improvement_accepted=True,prior_retention_audit_preserved=True",
       "prior_rr14_author_acceptance_preserved=True,prior_retention_audit_preserved=True")
change("paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'README.md',R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs}",
'''sources=['ChatGPT/world_model/district_carver.py','ChatGPT/world_model/drainage_contracts.py',
    'ChatGPT/world_model/tests/test_scoped_requested_execution.py','v3_new_world/modeling/scripts/l3_plains_stage_v144.py',
    'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v144.py','ChatGPT/world_model/TESTING.md']
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'README.md',R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs+sources}''')
change('Both owners closed successfully. Total processing:','Both owners closed after retained timeouts. Total processing:')
change('The 410-test zero-skip local pass remains applicable after all 10,942 input identities and file set match. No fresh suite or hosted run. ',
       'The fresh suite and focused check are incomplete; no passing attestation. All10,945 changed-source snapshot identities and file set match. No hosted run. ')
change('No additional resource allowance requested. No files deleted or moved.',
       'The prepared+200-second request is pending and uncredited. No files deleted or moved.')
change('Product value: the author decision is bound to the accepted component; measured schema and analytical kernel checks identify concrete integration work toward the full 50 m inland plate.',
       'Product value: the registered requested-path route and checkpoint contract are implemented locally; incomplete validation is retained honestly and the next bounded pass is ready.')
change("cl['layout_note']+=' | ca14: author accepts unchanged rr14 v143 component improvement; no new attempt or layout. Existing counts and historical40 overrun unchanged.'",
       "cl['layout_note']+=' | si14: no new attempt or layout; local scoped integration validation incomplete. Accepted rr14 judgment and historical40 overrun unchanged.'")
change("j['component_acceptance_scale_20261114']=dict(record=str(record),acceptance=str(D/'ACCEPTANCE.json'),checkpoint=str(sp),",
       "j['scoped_requested_integration_20261114']=dict(record=str(record),plan=str(D/'NEXT_ROUND_PLAN.json'),checkpoint=str(sp),")
dest=D/'close_round.py';assert not dest.exists();dest.write_text(s,encoding='utf-8')
