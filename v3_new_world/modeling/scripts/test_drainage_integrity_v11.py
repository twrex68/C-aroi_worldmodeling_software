"""Regression cases for the opt-in saved-profile integrity repair.
Reuse integrity10's existing hybrid kernel and source23 actual routing. No
physical terrain attempt: these are small deterministic mathematical fixtures.
"""
import ast
from pathlib import Path
import numpy as np
import cearoi_erosion_v7 as E
import l3_drainage_integrity_v10 as old
import l3_drainage_integrity_v11 as new


def run():
    p = Path(__file__).parent
    funcs = lambda f: {n.name: ast.dump(n) for n in ast.parse(f.read_text(encoding='utf-8')).body if isinstance(n, ast.FunctionDef)}
    a, b = funcs(p/'l3_drainage_integrity_v10.py'), funcs(p/'l3_drainage_integrity_v11.py')
    assert all(b[k] == v for k, v in a.items())
    reference = np.full((5, 8), 50.)
    reference[2, 1:7] = [10, 9, 7, 6, 2, 0]
    reference[0, 0] = -4.  # Unrelated pre-existing depression must survive.
    after = reference.copy()
    after[2, 2:5] = [10.8, 10.4, 10.2]
    required = np.zeros(reference.shape, bool); required[2, 1] = True
    held = np.zeros(reference.shape, bool); held[2, 6] = True
    floor = np.full(reference.shape, -100.)
    expected = np.full(reference.shape, 22, np.int32)
    geom = E.geom_from_rows(np.arange(5) * .001 + .025, .025, None, 5, 8)
    refs = list('abcdef')
    def repair(z=after, protected=held, lower=floor, targets=expected, mask=required):
        return new.repair_required_profiles(reference, z, mask, targets, protected, lower, geom, refs)
    fixed, report = repair()
    assert report['required_connections_pass'], report
    assert np.array_equal(fixed, reference)
    assert report['changed_cells'] == 3 and report['physical_sediment_export_claimed'] is False
    assert np.isclose(report['geometric_removed_m_km2'], np.sum((after-reference)*geom['area_km2']))
    null, null_report = repair(reference)
    assert np.array_equal(null, reference) and null_report['changed_cells'] == 0
    held_block = held.copy(); held_block[2, 2] = True
    blocked, failed = repair(protected=held_block)
    assert not failed['required_connections_pass'] and np.array_equal(blocked, after)
    high_floor = floor.copy(); high_floor[2, 3] = 10.3
    blocked, failed = repair(lower=high_floor)
    assert not failed['required_connections_pass'] and np.array_equal(blocked, after)
    wrong = expected.copy(); wrong[required] = 0
    try:
        repair(targets=wrong)
        raise AssertionError('Wrong authored destination admitted')
    except ValueError as exc:
        assert 'reference does not prove' in str(exc)
    # A new off-obligation pit is not silently classified or repaired.
    extra = after.copy(); extra[0, 0] = -5.
    fixed, report = repair(extra)
    assert report['required_connections_pass'] and fixed[0, 0] == -5.
    unbounded, report = repair(lower=np.full(reference.shape, -np.inf))
    assert report['required_connections_pass'] and np.array_equal(unbounded, reference)
    # The legacy hybrid path must retain exact numerical behavior.
    geo=np.array([1.,0.,0.,1.,.025,.025,0.,0.,0.,0.,0.])
    outputs=[]
    for module in (old,new):
        candidate=after.copy()
        counts=module.hybrid_flood(candidate.ravel(),after.ravel(),held.astype(np.uint8).ravel(),held.astype(np.uint8).ravel(),floor.ravel(),5,8,geo,1e-6,10.,10.,10000.,np.empty(40,np.int32),np.empty(40,float))
        outputs.append((candidate,counts))
    assert np.array_equal(outputs[0][0],outputs[1][0]) and outputs[0][1]==outputs[1][1]
    return dict(status='FIXTURES_PASS', inherited_functions_exact=len(a),
                tests=['inherited-profile restoration', 'variable-area cut accounting',
                       'null identity', 'held-feature refusal without partial cut',
                       'floor refusal without partial cut', 'wrong-destination refusal',
                       'unrelated-depression preservation','unbounded lower-bound semantics',
                       'legacy hybrid bit-exact output and counts'], physical_steps=0)


if __name__ == '__main__':
    import json
    print(json.dumps(run(), indent=2))
