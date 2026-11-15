"""Producer v148 and the adapter's opt-in network-first route.

REUSE CHECK: the component identity/checkpoint pattern of test_ceiling_guided_paths, the metric frame of
test_metric_carver, the descriptor report of test_district_carver and the D8 oracle of
test_witness_construction. The fixture base is a near-level plane: the constructor inherits channel
levels from fixed roots, and a base with real fall across it is refused (asserted below).
"""
import ast
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from world_model.contracts import ContractError
from world_model.tests.test_district_carver import fixture as sloping_component, report
from world_model.tests.test_metric_carver import frame
from world_model.tests.test_witness_construction import raw_oracle

TARGETS = dict(slope_p50_deg=2., slope_p90_deg=5., relief_1km_mw_m=4.5, structure_hurst=.55)
CONSTRUCTION = dict(raise_relief_factor=2., max_lower_m=5.)


def level_component(n=121, collar=3, anchor=(60, 50)):
    y, x = np.mgrid[:n, :n]
    z = (100.-.002*(y+x)).astype(np.float32)
    context = (y < collar) | (y >= n-collar) | (x < collar) | (x >= n-collar)
    authored = np.zeros(z.shape, bool)
    authored[anchor] = True
    outlets = (y == n-1) | (x == n-1)
    return z, authored, context, outlets


class NetworkFirstProducerTests(unittest.TestCase):
    def test_new_producer_leaves_every_earlier_function_unchanged(self):
        import l3_plains_stage_v147 as old
        import l3_plains_stage_v148 as new
        functions = lambda module: {node.name: ast.dump(node) for node in ast.parse(Path(module.__file__).read_text()).body
                                    if isinstance(node, ast.FunctionDef)}
        before, after = functions(old), functions(new)
        self.assertEqual(set(after)-set(before), {'carve_reference_district_network_first'})
        self.assertTrue(all(before[key] == after[key] for key in before))
        self.assertTrue(Path(new.__file__).read_bytes().startswith(Path(old.__file__).read_bytes()))

    def test_route_drains_keeps_controls_and_the_raise_limit(self):
        import l3_plains_stage_v148 as producer
        z, a, c, o = level_component()
        call = lambda **kw: producer.carve_reference_district_network_first(z, a, c, o, TARGETS, seed=9, taper_m=250.,
            metric_frame=frame(z.shape), **kw)
        unchanged, stages, off = call(construction=CONSTRUCTION)
        np.testing.assert_array_equal(unchanged, z)
        self.assertEqual((stages, off), ({}, dict(enabled=False, terrain_changed=False)))
        height, stages, generation = call(enabled=True, construction=CONSTRUCTION)
        again, _, _ = call(enabled=True, construction=CONSTRUCTION)
        np.testing.assert_array_equal(height, again)
        np.testing.assert_array_equal(height[a | c], z[a | c])
        self.assertEqual(raw_oracle(height, o), z.size)
        self.assertTrue(generation['component_drainage_pass'])
        self.assertEqual((generation['raw_interior_terminals'], generation['raw_edges_downhill']), (0, True))
        rise = height.astype(float)-z
        self.assertLessEqual(rise.max(), 2*TARGETS['relief_1km_mw_m'])
        self.assertGreater(rise.max(), TARGETS['relief_1km_mw_m'])        # the room above the relief target is used
        self.assertGreaterEqual(rise.min(), -CONSTRUCTION['max_lower_m'])
        self.assertEqual((generation['raise_limit_m'], generation['design_relief_m']), (9., 4.5))
        self.assertEqual(generation['constructor']['design_relief_m'], 4.5)
        self.assertIsNone(generation['error_reference'])
        self.assertFalse(generation['scientific_acceptance'] or generation['production_authorized'])
        json.dumps(generation, allow_nan=False)

    def test_refusals(self):
        import l3_plains_stage_v148 as producer
        z, a, c, o = level_component()
        call = lambda base=z, authored=a, context=c, **kw: producer.carve_reference_district_network_first(
            base, authored, context, o, TARGETS, seed=9, taper_m=250., enabled=True,
            **dict(dict(metric_frame=frame(z.shape), construction=CONSTRUCTION), **kw))
        for bad in (None, dict(CONSTRUCTION, extra=1.), dict(raise_relief_factor=.5, max_lower_m=5.),
                    dict(raise_relief_factor=2, max_lower_m=0.), dict(max_initial_adjustment_m=4., max_cut_m=8., minimum_grade=.005)):
            with self.assertRaises(ValueError):
                call(construction=bad)
        with self.assertRaises(ValueError):
            call(metric_frame=None)
        # The existing valley fixture falls 60 m across its sides: outside this constructor's stated limit.
        v, va, vc, vo = sloping_component(121)
        with self.assertRaises(ValueError):
            producer.carve_reference_district_network_first(v, va, vc, vo, TARGETS, seed=9, taper_m=250., enabled=True,
                metric_frame=frame(v.shape), construction=CONSTRUCTION)

    def test_adapter_checkpoint_resume_custody_and_real_route_hold(self):
        import l3_plains_stage_v148 as producer
        from world_model.district_carver import NETWORK_FIRST_CODE_PATHS, NETWORK_FIELD_DTYPES, execute
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
            item = lambda rel: dict(path=rel, sha256=sha(root/rel))
            save = lambda rel, value: (root/rel).write_text(json.dumps(value))
            for rel in NETWORK_FIRST_CODE_PATHS:
                path = root/rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('fixture identity')
            z, a, c, o = level_component()
            np.savez(root/'terrain.npz', height_m=z, authored_fixed=a, context_fixed=c, outlets=o)
            measurements = report()
            for source in measurements['sources'].values():
                source['conditioning_ranges']['relief_1km_mw_m']['observed_range'] = [4., 5.]
            measurements.update(code=[], manifest=item(NETWORK_FIRST_CODE_PATHS[0]), profile=item(NETWORK_FIRST_CODE_PATHS[1]))
            save('measure.json', measurements)
            save('verify.json', dict(passed=True, report_sha256=sha(root/'measure.json')))
            profile = dict(schema='district-carver-component-v3', generation_id='temporary-network-first-test', world_id='fixture',
                inputs=dict(terrain=item('terrain.npz'), measurements=item('measure.json'), verification=item('verify.json')),
                code={rel: sha(root/rel) for rel in NETWORK_FIRST_CODE_PATHS}, spacing_m=50., height_datum='fixture',
                metric_frame=frame(z.shape), control_role='manufactured_component_fixture', seed=9,
                context_taper_m=250., required_connections=[], connectivity=dict(method='network_first', **CONSTRUCTION))
            save('profile.json', profile)
            with patch.object(producer, 'repair_district_connectivity', side_effect=AssertionError('unexpected repair')), \
                    patch.object(producer, 'carve_reference_district_feasible', side_effect=AssertionError('unexpected projector route')):
                state = execute(root/'profile.json', root, root/'out')
            self.assertEqual(state, execute(root/'profile.json', root, root/'out', resume=True))
            self.assertEqual(state, json.loads((root/'out/REPORT.json').read_text()))
            generation = state['generation']
            self.assertTrue(generation['component_drainage_pass'])
            self.assertEqual(generation['method'], 'network_first_trunks_forest_channels_hillslopes')
            self.assertEqual(set(state['measurements']), {'final'})
            self.assertIn(state['status'], ('COMPUTED_HELD_MORPHOLOGY', 'COMPUTED_UNREVIEWED'))
            self.assertFalse(state['scientific_acceptance'])
            self.assertFalse(state['real_unit_generated'])
            commit = json.loads((root/'out/journal/commit-000001.json').read_text())
            blob = root/'out/journal'/commit['blob']['path']
            with np.load(blob, allow_pickle=False) as fields:
                self.assertEqual({k: str(fields[k].dtype) for k in fields.files}, NETWORK_FIELD_DTYPES)
                self.assertEqual(raw_oracle(fields['height_m'], o), z.size)
                np.testing.assert_array_equal(fields['height_m'][a | c], z[a | c])
                rise = fields['height_m'].astype(float)-z
                self.assertLessEqual(rise.max(), 2*generation['targets']['relief_1km_mw_m'])
                self.assertTrue(np.all(fields['height_m'] <= fields['upper_m']) and np.all(fields['height_m'] >= fields['lower_m']))
            for rel in ('v3_new_world/modeling/scripts/l3_plains_stage_v148.py', 'ChatGPT/world_model/network_first.py'):
                path = root/rel
                original = path.read_bytes()
                path.write_bytes(original+b' changed')
                for dest, resume in ((root/'changed', False), (root/'out', True)):
                    with self.assertRaisesRegex(ContractError, 'Changed component code'):
                        execute(root/'profile.json', root, dest, resume=resume)
                self.assertFalse((root/'changed').exists())
                path.write_bytes(original)
            self.assertEqual(sha(blob), commit['blob']['sha256'])
            for schema in ('district-carver-real-unit-v1', 'district-carver-real-unit-v2', 'district-carver-component-v2'):
                save('held.json', dict(profile, schema=schema))
                with self.assertRaises(ContractError):
                    execute(root/'held.json', root, root/'held')
                self.assertFalse((root/'held').exists())
            save('wrong.json', dict(profile, connectivity=dict(method='network_first', max_initial_adjustment_m=4., max_cut_m=8., minimum_grade=.005)))
            with self.assertRaises(ContractError):
                execute(root/'wrong.json', root, root/'wrong')
            self.assertFalse((root/'wrong').exists())


if __name__ == '__main__':
    unittest.main()
