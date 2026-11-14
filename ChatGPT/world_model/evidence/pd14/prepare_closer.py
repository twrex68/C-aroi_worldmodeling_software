"""Adapt the established ia14 close script to this separate analytical round."""
from pathlib import Path
D=Path(__file__).resolve().parent
s=(D.parent/'ia14/close_audit.py').read_text(encoding='utf-8-sig')
def change(old,new):
    global s
    assert old in s,old
    s=s.replace(old,new)
change('Reconcile the separate read-only audit using existing immutable receipts.','Reconcile the bounded analytical path diagnosis using immutable receipts.')
change('round inventories only new audit output, never recharges the retained payload.','round inventories only new analytical output; prior terrain is never loaded.')
change('.iaclose.tmp','.pdclose.tmp')
change("len(j['owners'])==1130 and cl['owned_seconds_remaining']==129.93 and cl['new_output_bytes_remaining']==633610368", "len(j['owners'])==1135 and cl['owned_seconds_remaining']==80.63 and cl['new_output_bytes_remaining']==622863118")
change("cl['comparison_layouts_remaining']==1", "cl['comparison_layouts_remaining']==0")
change("cl['comparison_layouts_used_cumulative']==196", "cl['comparison_layouts_used_cumulative']==197")
change("source='codex_retained_inland_array_audit'", "source='codex_analytical_drainage_path_diagnosis'")
start=s.index("assert ctl['attempts_started']==0 and ctl['render_jobs_started'] in (0,1)")
end=s.index("owned=sum(v['seconds'] for v in owners)",start)
s=s[:start]+'''assert ctl['attempts_started']==ctl['render_jobs_started']==0
layouts=0
diagnosisp=D/'diagnosis_r1/out/REPORT.json';verifyp=D/'verify_r1/out/VERIFY.json'
diagnosis=read(diagnosisp) if diagnosisp.exists() else dict(passed=False)
verification=read(verifyp) if verifyp.exists() else dict(passed=False)
passed=diagnosis['passed'] is True and verification['passed'] is True
if passed:
    assert all(v['exit_code']==0 for v in owners)
    assert verification['report_sha256']==sha(diagnosisp) and verification['arrays_sha256']==sha(D/'diagnosis_r1/out/ARRAYS.npz')
    assert verification['cases_checked']==32 and verification['transforms_checked']==16 and verification['nulls_bit_exact']==16
    assert verification['all_raw_flood_levels_match_exhaustive_oracle'] and verification['all_geometry_steps_transformed_exactly']
''' +s[end:]
change('assert total<=90','assert total<=60')
change("status='RETAINED_ARRAYS_VERIFIED_PRODUCTION_PUBLICATION_INCOMPLETE' if passed else 'RETAINED_ARRAY_AUDIT_FAILED'", "status='ANALYTICAL_PATH_DIAGNOSIS_VERIFIED_REAL_MORPHOLOGY_HELD' if passed else 'ANALYTICAL_PATH_DIAGNOSIS_INCOMPLETE'")
change('20261114_il14_local.json','20261114_ia14_local.json')
# The output attestation must be fresh; previous replace also changed its name.
change("attp=R/'ChatGPT/world_model/attestations/20261114_ia14_local.json'", "attp=R/'ChatGPT/world_model/attestations/20261114_pd14_local.json'")
change('retained_array_audit_passed=passed','analytical_path_diagnosis_passed=passed')
change("'The separate audit derives measurements from retained arrays; missing producer metadata stays unavailable.'", "'This separate pass verifies small analytical fixtures and mapped solutions; no real terrain is generated or reloaded.'")
change("'No production checkpoint is recovered or promoted. Morphology, novelty, banks and full LP acceptance remain separate.'", "'No production edit or checkpoint recovery. Analytical evidence does not accept real morphology, novelty, banks or the full LP plate.'")
start=s.index("for pattern in ('*_owner.result.json'")
end=s.index(':\n',start)
s=s[:start]+"for pattern in ('*_owner.result.json','diagnosis_r1/out/*.json','diagnosis_r1/out/*.txt','verify_r1/out/*.json','verify_r1/out/*.txt')"+s[end:]
change('RETAINED_INLAND_ARRAY_AUDIT_2026-11-14.md','DRAINAGE_PATH_DIAGNOSIS_2026-11-14.md')
change('unused_approved_layouts=1-layouts','unused_approved_layouts=0')
change('{196+layouts}/allowance 157','197/allowance 157')
change('{1-layouts} available','0 available')
change('The earlier terrain payload is not copied or charged again.','No real terrain is loaded, copied or charged again.')
change('assert 0<charge<50000000','assert 0<charge<10000000')
change("cl['layout_note']+=' | ia14: retained attempt20 array audit; '+str(layouts)+' diagnostic layout, no new terrain. Production publication incomplete; historical40 overrun unchanged.'", "assert cl['comparison_layouts_used_cumulative']==197 and cl['comparison_layouts_remaining']==0")
change("j['retained_inland_array_audit_20261114']", "j['analytical_drainage_path_diagnosis_20261114']")
out=D/'close_diagnosis.py';assert not out.exists();out.write_text(s,encoding='utf-8')
print('Established closure adapted; not executed.')
