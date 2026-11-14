"""Repair path choice in the same opt-in producer; historical defaults exact.

REUSE CHECK: extend v142's constructor and drainage_contracts interval
solver. All noise, metric dissection, limits and journal entry points remain
in the installed chain. No second carver or post-hoc smoothing is added.
"""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
s=(R/'l3_plains_stage_v142.py').read_text(encoding='utf-8')
def change(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
change('from world_model.drainage_contracts import baseline_witness, project_witness',
       'from world_model.drainage_contracts import project_requested')
change("        witness, witness_order, witness_drop, witness_report = baseline_witness(\n            base, fixed, receiving, witness_geom, minimum_grade=construction['minimum_grade'])\n",'')
change('''        initial, initial_lower, initial_upper = project_witness(base, base.astype(float)+desired,
            fixed, receiving, witness, witness_order, witness_drop,
            down_m=initial_budget, up_m=initial_budget)''',
'''        initial, initial_lower, initial_upper, initial_witness, initial_drop, initial_report = project_requested(
            base, base.astype(float)+desired, fixed, receiving, witness_geom,
            down_m=initial_budget, up_m=initial_budget, minimum_grade=construction['minimum_grade'])''')
change('''        carved, feasible_floor, cut_upper = project_witness(initial, requested_carved,
            fixed, receiving, witness, witness_order, witness_drop,
            down_m=cut_budget, up_m=0.)''',
'''        carved, feasible_floor, cut_upper, witness, witness_drop, witness_report = project_requested(
            initial, requested_carved, fixed, receiving, witness_geom,
            down_m=cut_budget, up_m=0., minimum_grade=construction['minimum_grade'])''')
change('''            initial_lower_m=initial_lower, initial_upper_m=initial_upper,''',
'''            initial_lower_m=initial_lower, initial_upper_m=initial_upper,
            initial_witness_receiver=initial_witness.reshape(base.shape),
            initial_witness_drop_m=initial_drop.reshape(base.shape),''')
change("report.update(method='bounded_witness_initialization_and_dissection',\n            receiving_bound_method='two_sided_inward_float32_intervals',",
"report.update(method='requested_path_initialization_and_dissection',\n            receiving_bound_method='all_paths_interval_flood_then_request_error_bracket',\n            initial_witness=initial_report, baseline_directions_required=False,")
out=R/'l3_plains_stage_v143.py'
assert not out.exists()
out.write_bytes(s.encode('utf-8'))
