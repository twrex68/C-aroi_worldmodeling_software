"""Adapt the established pd14 closure, preserving frozen previous evidence."""
from pathlib import Path
D=Path(__file__).resolve().parent
s=(D.parent/'pd14/close_diagnosis.py').read_text(encoding='utf-8-sig')
def change(old,new):
    global s
    assert old in s,old;s=s.replace(old,new)
change('Reconcile the bounded analytical path diagnosis using immutable receipts.','Reconcile the delivered audit and verified baseline-drop follow-up.')
change('round inventories only new analytical output; prior terrain is never loaded.','round inventories new diagnostic output and the unchanged delivered audit; retained terrain is read-only.')
change('.pdclose.tmp','.afclose.tmp')
change("len(j['owners'])==1135 and cl['owned_seconds_remaining']==80.63 and cl['new_output_bytes_remaining']==622863118", "len(j['owners'])==1139 and cl['owned_seconds_remaining']==67.54 and cl['new_output_bytes_remaining']==619190427")
change('codex_analytical_drainage_path_diagnosis','codex_audit_baseline_drop_followup')
begin=s.index("diagnosisp=D/'diagnosis_r1/out/REPORT.json'")
end=s.index("owned=sum(v['seconds'] for v in owners)",begin)
s=s[:begin]+'''bp=D/'binding_r1/out/REPORT.json';fp=D/'fixture_r1/out/REPORT.json';vp=D/'verify_r1/out/VERIFY.json'
b,f,v=read(bp),read(fp),read(vp)
passed=b['passed'] is True and f['passed'] is True and v['passed'] is True
assert passed and all(row['exit_code']==0 for row in owners)
assert v['binding_report_sha256']==sha(bp) and v['fixture_report_sha256']==sha(fp)
assert v['fixture_arrays_sha256']==sha(D/'fixture_r1/out/FIXTURE.npz')
assert v['fixture_edges_checked']==3844 and v['nulls_bit_exact']==2
assert v['complete_real_edge_counts']==b['counts'] and v['real_direction_populations_independently_reproduced']
intake=read(D/'AUDIT_INTAKE.json');assert intake['reported_advisory_seconds']==ctl['audit_advisory_seconds_to_charge']
for row in intake['files']:assert sha(R/row['path'])==row['sha256'],row['path']
''' +s[end:]
change("owned=sum(v['seconds'] for v in owners);advisory=read(D/'ADVISORY_ACCOUNTING.json')['charged_shell_seconds']", "owned=sum(v['seconds'] for v in owners);preparation=read(D/'ADVISORY_ACCOUNTING.json')['charged_shell_seconds'];advisory=preparation+intake['reported_advisory_seconds']\nassert owned<=28 and preparation<=2.5")
change('assert total<=60','assert total<=ctl[\'starting_owned_seconds\']')
change("status='ANALYTICAL_PATH_DIAGNOSIS_VERIFIED_REAL_MORPHOLOGY_HELD' if passed else 'ANALYTICAL_PATH_DIAGNOSIS_INCOMPLETE'", "status='BASELINE_DEPENDENCE_VERIFIED_REPAIR_NOT_ESTABLISHED'")
change("priorp=R/'ChatGPT/world_model/attestations/20261114_ia14_local.json'", "priorp=R/'ChatGPT/world_model/attestations/20261114_pd14_local.json'")
change("attp=R/'ChatGPT/world_model/attestations/20261114_pd14_local.json'", "attp=R/'ChatGPT/world_model/attestations/20261114_af14_local.json'")
change("analytical_avoidable_forest_restriction_verified=directv['prior_selected_forest_excludes_feasible_optimum']", "baseline_drop_sensitivity_verified=True")
change('analytical_path_diagnosis_passed=passed','baseline_drop_followup_passed=passed')
change("'This separate pass verifies small analytical fixtures and mapped solutions; no real terrain is generated or reloaded.'", "'This pass verifies the full retained binding-edge census and controlled analytical baseline comparison; no real terrain is generated.'")
change("for pattern in ('*_owner.result.json','diagnosis_r1/out/*.json','diagnosis_r1/out/*.txt','verify_r1/out/*.json','verify_r1/out/*.txt','direct_r1/out/*.json','direct_verify_r1/out/*.json'):", "for pattern in ('*_owner.result.json','binding_r1/out/*.json','fixture_r1/out/*.json','verify_r1/out/*.json'):")
change('DRAINAGE_PATH_DIAGNOSIS_2026-11-14.md','AUDIT_BASELINE_DROP_FOLLOWUP_2026-11-14.md')
change('avoidable_forest_restriction_proved_on_fixture=True,real_frame_causality_not_proved=True,', 'controlled_baseline_dependence_verified=True,real_morphology_repair_not_proved=True,reported_external_audit_seconds=intake[\'reported_advisory_seconds\'],')
change("paths={p for p in D.rglob('*') if p.is_file()}|", "paths={p for p in D.rglob('*') if p.is_file()}|{R/row['path'] for row in intake['files']}|")
change('reported runner preparation','reported external audit and runner preparation')
change('No real terrain is loaded, copied or charged again.','Retained real terrain is read only, never copied or charged again.')
change('assert 0<charge<10000000','assert 0<charge<5000000')
change("j['analytical_drainage_path_diagnosis_20261114']", "j['audit_baseline_drop_followup_20261114']")
path=D/'close_followup.py';assert not path.exists();path.write_text(s,encoding='utf-8')
print('Prepared existing-pattern audit follow-up closure; not executed.')
