"""Same-line opt-in feasible witness construction; v141 null path unchanged.

REUSE CHECK: v141 already supplies seeded noise, physical taper, metric
dissection and raw routing. Extend its constructor via the patcher convention.
drainage_contracts now owns the proved fp13 interval kernel; no second carver.
"""
from pathlib import Path
R = Path(__file__).resolve().parents[1]
s = (R/'l3_plains_stage_v141.py').read_text(encoding='utf-8')
start = s.index('def carve_reference_district_feasible(')
end = s.index('\ndef local_receiving_perturbation(', start)
before, body, after = s[:start], s[start:end], s[end:]

def change(a, b):
    global body
    assert body.count(a) == 1, a
    body = body.replace(a, b)

change('metric_frame=None, execution_scope=None):',
       'metric_frame=None, execution_scope=None, construction=None):')
change('    metric_geometry = metric = None', '''    if construction is not None:
        if (execution_scope is not None or base.size > 262144
                or not isinstance(construction, dict)
                or set(construction) != {'max_initial_adjustment_m', 'max_cut_m', 'minimum_grade'}
                or any(type(v) not in (int, float) or not np.isfinite(v) or v <= 0
                       for v in construction.values())):
            raise ValueError('Explicit bounded component construction required')
    metric_geometry = metric = None''')
begin = body.index('    ulp=float(')
finish = body.index('    s = spacing_m/1000.', begin)
old = body[begin:finish]
new = '''    if construction is None:
'''+''.join('    '+line+'\n' for line in old.splitlines())+'''    else:
        from world_model.drainage_contracts import baseline_witness, project_witness
        step = spacing_m/1000.
        witness_geom = ({k:np.full(base.shape,v) for k,v in
            dict(gyy=step,gxy=0.,gyx=0.,gxx=step,area_km2=step*step).items()}
            if metric is None else metric)
        witness, witness_order, witness_drop, witness_report = baseline_witness(
            base, fixed, receiving, witness_geom, minimum_grade=construction['minimum_grade'])
        desired = noise*amplitude*taper
        initial_budget = construction['max_initial_adjustment_m']*taper
        initial, initial_lower, initial_upper = project_witness(base, base.astype(float)+desired,
            fixed, receiving, witness, witness_order, witness_drop,
            down_m=initial_budget, up_m=initial_budget)
        perturbation = initial.astype(float)-base
        numerical_drop = 0.  # Per-edge metric drops are retained explicitly below.
'''
body = body[:begin]+new+body[finish:]
change("        limit=(initial.astype(float)-spent).astype(np.float32)",
'''        if construction is not None:
            spent = np.minimum(spent, construction['max_cut_m']*taper)
        limit=(initial.astype(float)-spent).astype(np.float32)''')
begin = body.index('    filled, _, _, _ = network(carved')
finish = body.index('    g = [geom[k]', begin)
old = body[begin:finish]
new = '''    if construction is None:
'''+''.join('    '+line+'\n' for line in old.splitlines())+'''    else:
        requested_carved = carved.copy()
        cut_budget = np.minimum(.55*targets['relief_1km_mw_m'], construction['max_cut_m'])*taper
        carved, feasible_floor, cut_upper = project_witness(initial, requested_carved,
            fixed, receiving, witness, witness_order, witness_drop,
            down_m=cut_budget, up_m=0.)
        result = carved.copy()
        conflict = np.zeros(int(fixed.sum()), bool)
        used_conditioning = True  # Already feasible; no post-construction fill.
'''
body = body[:begin]+new+body[finish:]
change('    return result,stages,report', '''    if construction is not None:
        stages.update(requested_carved_m=requested_carved,
            cut_bound_adjustment_m=carved.astype(float)-requested_carved,
            witness_receiver=witness.reshape(base.shape),
            witness_drop_m=witness_drop.reshape(base.shape),
            initial_lower_m=initial_lower, initial_upper_m=initial_upper,
            cut_upper_m=cut_upper)
        report.update(method='bounded_witness_initialization_and_dissection',
            receiving_bound_method='two_sided_inward_float32_intervals',
            construction=dict(construction), witness=witness_report,
            conditioning_applied=False, final_conditioning_raises=0,
            maximum_initial_downward_adjustment_m=float(np.max(desired-perturbation)),
            maximum_cut_relaxation_m=float(np.max(carved.astype(float)-requested_carved)),
            maximum_added_cut_m=float(np.max(requested_carved.astype(float)-carved)),
            maximum_total_cut_m=float(np.max(initial.astype(float)-carved)),
            requested_cut_volume_m3=float(np.sum((initial.astype(float)-requested_carved)*geom['area_km2'])*1e6),
            realized_cut_volume_m3=float(np.sum((initial.astype(float)-carved)*geom['area_km2'])*1e6),
            witness_is_authored_geography=False, optimal_projection=False)
    return result,stages,report''')
out = R/'l3_plains_stage_v142.py'
assert not out.exists()
out.write_bytes((before+body+after).encode('utf-8'))
