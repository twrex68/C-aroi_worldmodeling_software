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
        import l3_plains_stage_v153 as producer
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
            self.assertNotIn('shape_comparison', state)  # Earlier unnamed route is unchanged.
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
            for rel in ('v3_new_world/modeling/scripts/l3_plains_stage_v148.py',
                        'v3_new_world/modeling/scripts/l3_plains_stage_v153.py', 'ChatGPT/world_model/network_first.py'):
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

    def test_v149_adds_only_the_named_forms(self):
        import l3_plains_stage_v148 as old
        import l3_plains_stage_v149 as new
        functions = lambda module: {node.name: ast.dump(node) for node in ast.parse(Path(module.__file__).read_text(encoding='utf-8')).body
                                    if isinstance(node, ast.FunctionDef)}
        before, after = functions(old), functions(new)
        self.assertEqual(set(after)-set(before), {'carve_reference_district_network_first_form'})
        self.assertTrue(all(before[key] == after[key] for key in before))
        self.assertTrue(Path(new.__file__).read_bytes().startswith(Path(old.__file__).read_bytes()))
        self.assertEqual(set(new.NETWORK_FIRST_PLAINS_FORMS), {'plains_feathered_graded_v1', 'plains_continuous_v1'})

    def test_v150_adds_only_the_follow_form(self):
        import l3_plains_stage_v149 as old
        import l3_plains_stage_v150 as new
        functions = lambda module: {node.name: ast.dump(node) for node in ast.parse(Path(module.__file__).read_text(encoding='utf-8')).body
                                    if isinstance(node, ast.FunctionDef)}
        self.assertEqual(functions(old), functions(new))
        self.assertTrue(Path(new.__file__).read_bytes().startswith(Path(old.__file__).read_bytes()))
        self.assertEqual(set(new.NETWORK_FIRST_PLAINS_FORMS)-set(old.NETWORK_FIRST_PLAINS_FORMS), {'plains_feathered_graded_follow_v1'})
        self.assertEqual({k: new.NETWORK_FIRST_PLAINS_FORMS[k] for k in old.NETWORK_FIRST_PLAINS_FORMS}, old.NETWORK_FIRST_PLAINS_FORMS)
        self.assertEqual(new.NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_v1'],
                         dict(old.NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_v1'], floor_mode='surface'))

    def test_v151_adds_only_the_level_channel_form(self):
        import l3_plains_stage_v150 as old
        import l3_plains_stage_v151 as new
        functions = lambda module: {node.name: ast.dump(node) for node in ast.parse(Path(module.__file__).read_text(encoding='utf-8')).body
                                    if isinstance(node, ast.FunctionDef)}
        self.assertEqual(functions(old), functions(new))
        self.assertTrue(Path(new.__file__).read_bytes().startswith(Path(old.__file__).read_bytes()))
        self.assertEqual(set(new.NETWORK_FIRST_PLAINS_FORMS)-set(old.NETWORK_FIRST_PLAINS_FORMS), {'plains_feathered_graded_follow_level_v1'})
        self.assertEqual({k: new.NETWORK_FIRST_PLAINS_FORMS[k] for k in old.NETWORK_FIRST_PLAINS_FORMS}, old.NETWORK_FIRST_PLAINS_FORMS)
        self.assertEqual(new.NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_level_v1'],
                         dict(old.NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_v1'], level_channel_quantile=.9))

    def test_level_channel_form_equals_the_constructor_and_leaves_the_follow_form_unchanged(self):
        import l3_plains_stage_v150 as old
        import l3_plains_stage_v151 as producer
        from world_model import network_first
        from world_model.district_carver import REAL_NETWORK_FORMS
        self.assertEqual(REAL_NETWORK_FORMS, ('plains_feathered_graded_follow_v1', 'plains_feathered_graded_follow_level_v1'))
        z, a, c, o = level_component()
        y, x = np.mgrid[:z.shape[0], :z.shape[1]]
        z = (300.-.5*(y+x)).astype(np.float32)
        f = frame(z.shape)
        call = lambda module, name: module.carve_reference_district_network_first_form(z, a, c, o, TARGETS, seed=9, taper_m=250.,
            metric_frame=f, enabled=True, construction=dict(CONSTRUCTION, form=name))
        np.testing.assert_array_equal(call(producer, 'plains_feathered_graded_follow_v1')[0], call(old, 'plains_feathered_graded_follow_v1')[0])
        height, stages, generation = call(producer, 'plains_feathered_graded_follow_level_v1')
        np.testing.assert_array_equal(height[a | c], z[a | c])
        self.assertEqual(raw_oracle(height, o), z.size)
        self.assertTrue(generation['component_drainage_pass'])
        self.assertEqual(generation['constructor']['level_channel_quantile'], .9)
        rise = height.astype(float)-z
        self.assertLessEqual(rise.max(), 2*TARGETS['relief_1km_mw_m'])
        self.assertGreaterEqual(rise.min(), -CONSTRUCTION['max_lower_m'])
        _, metric = producer.district_latlon_geometry(f, z.shape)
        noise, _ = producer.district_metric_noise(f, 9, TARGETS['structure_hurst'])
        extra = dict(producer.NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_level_v1'])
        direct, _, _ = network_first.construct(z, a, c, o, metric, noise, producer.district_control_distance(a, c, f), targets=TARGETS,
            max_raise_m=2*TARGETS['relief_1km_mw_m'], max_lower_m=CONSTRUCTION['max_lower_m'], taper_m=250.,
            design_relief_m=extra.pop('design_over_relief_target')*TARGETS['relief_1km_mw_m'], **extra)
        np.testing.assert_array_equal(height, direct)
        json.dumps(generation, allow_nan=False)

    def test_follow_form_builds_on_a_falling_base_and_equals_the_constructor(self):
        import l3_plains_stage_v150 as producer
        from world_model import network_first
        z, a, c, o = level_component()
        y, x = np.mgrid[:z.shape[0], :z.shape[1]]
        z = (300.-.5*(y+x)).astype(np.float32)                         # 1 percent fall along each axis, 120 m across
        f = frame(z.shape)
        call = lambda name: producer.carve_reference_district_network_first_form(z, a, c, o, TARGETS, seed=9, taper_m=250.,
            metric_frame=f, enabled=True, construction=dict(CONSTRUCTION, form=name))
        with self.assertRaises(ValueError):
            call('plains_feathered_graded_v1')
        height, stages, generation = call('plains_feathered_graded_follow_v1')
        np.testing.assert_array_equal(height[a | c], z[a | c])
        self.assertEqual(raw_oracle(height, o), z.size)
        self.assertTrue(generation['component_drainage_pass'])
        self.assertEqual((generation['constructor']['floor_mode'], generation['constructor']['hillslope_form']), ('surface', 'graded'))
        rise = height.astype(float)-z
        self.assertLessEqual(rise.max(), 2*TARGETS['relief_1km_mw_m'])
        self.assertGreaterEqual(rise.min(), -CONSTRUCTION['max_lower_m'])
        self.assertGreater(rise.max(), TARGETS['relief_1km_mw_m'])
        _, metric = producer.district_latlon_geometry(f, z.shape)
        noise, _ = producer.district_metric_noise(f, 9, TARGETS['structure_hurst'])
        extra = dict(producer.NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_v1'])
        direct, _, _ = network_first.construct(z, a, c, o, metric, noise, producer.district_control_distance(a, c, f), targets=TARGETS,
            max_raise_m=2*TARGETS['relief_1km_mw_m'], max_lower_m=CONSTRUCTION['max_lower_m'], taper_m=250.,
            design_relief_m=extra.pop('design_over_relief_target')*TARGETS['relief_1km_mw_m'], **extra)
        np.testing.assert_array_equal(height, direct)
        json.dumps(generation, allow_nan=False)

    def test_form_route_equals_the_constructor_and_refuses_free_settings(self):
        import l3_plains_stage_v149 as producer
        from world_model import network_first
        z, a, c, o = level_component()
        f = frame(z.shape)
        call = lambda **kw: producer.carve_reference_district_network_first_form(z, a, c, o, TARGETS, seed=9, taper_m=250.,
            metric_frame=f, enabled=True, **kw)
        heights = {}
        for name, settings in producer.NETWORK_FIRST_PLAINS_FORMS.items():
            height, stages, generation = call(construction=dict(CONSTRUCTION, form=name))
            np.testing.assert_array_equal(height[a | c], z[a | c])
            self.assertEqual(raw_oracle(height, o), z.size)
            self.assertTrue(generation['component_drainage_pass'])
            self.assertEqual((generation['form'], generation['form_settings']), (name, settings))
            self.assertEqual(generation['constructor']['hillslope_form'], settings['hillslope_form'])
            self.assertEqual(generation['design_relief_m'], 1.5*TARGETS['relief_1km_mw_m'])
            self.assertLessEqual((height.astype(float)-z).max(), 2*TARGETS['relief_1km_mw_m'])
            self.assertFalse(generation['scientific_acceptance'] or generation['production_authorized'])
            json.dumps(generation, allow_nan=False)
            _, metric = producer.district_latlon_geometry(f, z.shape)
            noise, _ = producer.district_metric_noise(f, 9, TARGETS['structure_hurst'])
            extra = dict(settings)
            direct, _, _ = network_first.construct(z, a, c, o, metric, noise, producer.district_control_distance(a, c, f), targets=TARGETS,
                max_raise_m=2*TARGETS['relief_1km_mw_m'], max_lower_m=CONSTRUCTION['max_lower_m'], taper_m=250.,
                design_relief_m=extra.pop('design_over_relief_target')*TARGETS['relief_1km_mw_m'], **extra)
            np.testing.assert_array_equal(height, direct)
            heights[name] = height
        self.assertFalse(np.array_equal(*heights.values()))
        for bad in (CONSTRUCTION, dict(CONSTRUCTION, form='other'), dict(CONSTRUCTION, form='plains_continuous_v1', upland_ratio=.5),
                    dict(CONSTRUCTION, form=None)):
            with self.assertRaises((ValueError, TypeError)):
                call(construction=bad)

    def test_v152_adds_only_the_level_interior_form(self):
        import l3_plains_stage_v151 as old
        import l3_plains_stage_v152 as new
        functions = lambda module: {node.name: ast.dump(node) for node in ast.parse(Path(module.__file__).read_text(encoding='utf-8')).body
                                    if isinstance(node, ast.FunctionDef)}
        self.assertEqual(functions(old), functions(new))
        self.assertTrue(Path(new.__file__).read_bytes().startswith(Path(old.__file__).read_bytes()))
        self.assertEqual(set(new.NETWORK_FIRST_PLAINS_FORMS)-set(old.NETWORK_FIRST_PLAINS_FORMS), {'plains_level_interior_v1'})
        self.assertEqual({k: new.NETWORK_FIRST_PLAINS_FORMS[k] for k in old.NETWORK_FIRST_PLAINS_FORMS}, old.NETWORK_FIRST_PLAINS_FORMS)
        self.assertEqual(new.NETWORK_FIRST_PLAINS_FORMS['plains_level_interior_v1'],
                         dict(old.NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_level_v1'], texture_share=.2))

    def test_level_interior_form_equals_the_constructor_and_leaves_the_level_form_unchanged(self):
        import l3_plains_stage_v151 as old
        import l3_plains_stage_v152 as producer
        from world_model import network_first
        z, a, c, o = level_component()
        f = frame(z.shape)
        call = lambda module, name: module.carve_reference_district_network_first_form(z, a, c, o, TARGETS, seed=9, taper_m=250.,
            metric_frame=f, enabled=True, construction=dict(CONSTRUCTION, form=name))
        untextured = call(producer, 'plains_feathered_graded_follow_level_v1')[0]
        np.testing.assert_array_equal(untextured, call(old, 'plains_feathered_graded_follow_level_v1')[0])
        height, stages, generation = call(producer, 'plains_level_interior_v1')
        np.testing.assert_array_equal(height[a | c], z[a | c])
        self.assertEqual(raw_oracle(height, o), z.size)
        self.assertTrue(generation['component_drainage_pass'])
        self.assertEqual((generation['constructor']['texture_share'], generation['constructor']['level_channel_quantile']), (.2, .9))
        self.assertGreater(generation['constructor']['textured_cells'], 0)
        self.assertFalse(np.array_equal(height, untextured))
        rise = height.astype(float)-z
        self.assertLessEqual(rise.max(), 2*TARGETS['relief_1km_mw_m'])
        self.assertGreaterEqual(rise.min(), -CONSTRUCTION['max_lower_m'])
        _, metric = producer.district_latlon_geometry(f, z.shape)
        noise, _ = producer.district_metric_noise(f, 9, TARGETS['structure_hurst'])
        extra = dict(producer.NETWORK_FIRST_PLAINS_FORMS['plains_level_interior_v1'])
        direct, _, _ = network_first.construct(z, a, c, o, metric, noise, producer.district_control_distance(a, c, f), targets=TARGETS,
            max_raise_m=2*TARGETS['relief_1km_mw_m'], max_lower_m=CONSTRUCTION['max_lower_m'], taper_m=250.,
            design_relief_m=extra.pop('design_over_relief_target')*TARGETS['relief_1km_mw_m'], **extra)
        np.testing.assert_array_equal(height, direct)
        json.dumps(generation, allow_nan=False)

    def test_v153_reports_lifts_and_breaches_for_both_routes(self):
        import l3_plains_stage_v153 as producer
        from world_model import network_first
        z, a, c, o = level_component()
        for wrapper, recipe in (
            (producer.carve_reference_district_network_first, CONSTRUCTION),
            (producer.carve_reference_district_network_first_form, dict(CONSTRUCTION, form='plains_level_interior_v1')),
        ):
            call = dict(seed=9, taper_m=250., metric_frame=frame(z.shape), enabled=True, construction=recipe)
            # Reuse one real construction per route to isolate the reporting truth table.
            construct = network_first.construct
            built = []

            def capture(*args, **kwargs):
                built.append(construct(*args, **kwargs))
                return built[0]

            with patch.object(network_first, 'construct', side_effect=capture):
                original, _, _ = wrapper(z, a, c, o, TARGETS, **call)
            height, fields, constructor = built[0]
            for lifts, breaches in ((0, 0), (0, 4), (49, 0), (49, 4)):
                with self.subTest(route=wrapper.__name__, lifts=lifts, breaches=breaches):
                    reported = dict(constructor, lifted_pits=lifts, breached_cells=breaches)
                    with patch.object(network_first, 'construct', return_value=(height, fields, reported)):
                        result, _, generation = wrapper(z, a, c, o, TARGETS, **call)
                    np.testing.assert_array_equal(result, original)
                    self.assertEqual((generation['lifted_pits'], generation['breached_cells']), (lifts, breaches))
                    self.assertIs(generation['conditioning_applied'], lifts + breaches > 0)
                    self.assertEqual(generation['final_conditioning_raises'], lifts)

    def test_adapter_runs_the_named_form_and_binds_v153(self):
        from world_model.district_carver import NETWORK_FORM_CODE_PATHS, NETWORK_FIELD_DTYPES, execute
        self.assertIn('v3_new_world/modeling/scripts/l3_plains_stage_v153.py', NETWORK_FORM_CODE_PATHS)
        self.assertFalse(any('v149' in rel or 'v150' in rel or 'v151' in rel for rel in NETWORK_FORM_CODE_PATHS))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
            item = lambda rel: dict(path=rel, sha256=sha(root/rel))
            save = lambda rel, value: (root/rel).write_text(json.dumps(value))
            for rel in NETWORK_FORM_CODE_PATHS:
                path = root/rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('fixture identity')
            z, a, c, o = level_component()
            np.savez(root/'terrain.npz', height_m=z, authored_fixed=a, context_fixed=c, outlets=o)
            measurements = report()
            for source in measurements['sources'].values():
                source['conditioning_ranges']['relief_1km_mw_m']['observed_range'] = [4., 5.]
            measurements.update(code=[], manifest=item(NETWORK_FORM_CODE_PATHS[0]), profile=item(NETWORK_FORM_CODE_PATHS[1]))
            save('measure.json', measurements)
            save('verify.json', dict(passed=True, report_sha256=sha(root/'measure.json')))
            profile = dict(schema='district-carver-component-v3', generation_id='temporary-network-form-test', world_id='fixture',
                inputs=dict(terrain=item('terrain.npz'), measurements=item('measure.json'), verification=item('verify.json')),
                code={rel: sha(root/rel) for rel in NETWORK_FORM_CODE_PATHS}, spacing_m=50., height_datum='fixture',
                metric_frame=frame(z.shape), control_role='manufactured_component_fixture', seed=9,
                context_taper_m=250., required_connections=[],
                connectivity=dict(method='network_first_form', form='plains_feathered_graded_v1', **CONSTRUCTION))
            save('profile.json', profile)
            state = execute(root/'profile.json', root, root/'out')
            self.assertEqual(state, execute(root/'profile.json', root, root/'out', resume=True))
            generation = state['generation']
            self.assertTrue(generation['component_drainage_pass'])
            self.assertEqual(generation['form'], 'plains_feathered_graded_v1')
            self.assertFalse(state['scientific_acceptance'] or state['real_unit_generated'])
            self.assertFalse(state['shape_comparison']['acceptance_gate'])
            self.assertGreater(state['shape_comparison']['complete_windows'], 0)
            commit = json.loads((root/'out/journal/commit-000001.json').read_text())
            self.assertEqual(commit['state']['shape_comparison'], state['shape_comparison'])
            with np.load(root/'out/journal'/commit['blob']['path'], allow_pickle=False) as fields:
                self.assertEqual({k: str(fields[k].dtype) for k in fields.files}, NETWORK_FIELD_DTYPES)
                self.assertEqual(raw_oracle(fields['height_m'], o), z.size)
                np.testing.assert_array_equal(fields['height_m'][a | c], z[a | c])
                import l3_plains_stage_v153 as producer
                direct, _, _ = producer.carve_reference_district_network_first_form(z, a, c, o,
                    generation['targets'], seed=profile['seed'], taper_m=profile['context_taper_m'],
                    metric_frame=profile['metric_frame'], enabled=True,
                    construction={k:v for k,v in profile['connectivity'].items() if k != 'method'})
                np.testing.assert_array_equal(fields['height_m'], direct)
            for name, bad in (('noform', dict(profile, connectivity=dict(method='network_first_form', **CONSTRUCTION))),
                              ('oldcode', dict(profile, connectivity=dict(method='network_first', **CONSTRUCTION))),
                              ('real', dict(profile, schema='district-carver-real-unit-v2')),
                              ('free', dict(profile, connectivity=dict(profile['connectivity'], form='anything')))):
                save(name+'.json', bad)
                with self.assertRaises((ContractError, ValueError)):
                    execute(root/(name+'.json'), root, root/name)


class RealUnitNetworkFormTests(unittest.TestCase):
    """Real-unit v3: the floors-follow plains form under explicit one-attempt authority (author D-26)."""

    def test_real_v3_runs_the_follow_form_with_authority_custody_and_full_size_hold(self):
        import zipfile
        import l3_plains_stage_v153 as producer
        from world_model.district_carver import (REAL_NETWORK_FORM_CODE_PATHS, NETWORK_FIELD_DTYPES, execute,
                                                 network_stage_budget, validate_real_authority)
        from world_model.tests.test_inland_execution import scope_for
        per_cell = sum(np.dtype(v).itemsize for v in NETWORK_FIELD_DTYPES.values())
        self.assertEqual(network_stage_budget([4179, 2839]), dict(raw_stage_bytes=per_cell*11864181, journal_blob_cap_bytes=per_cell*11864181+65536))
        with self.assertRaises(ContractError):
            network_stage_budget([5000, 5000])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
            item = lambda rel: dict(path=rel, sha256=sha(root/rel))
            save = lambda rel, value: (root/rel).write_text(json.dumps(value))
            for rel in REAL_NETWORK_FORM_CODE_PATHS:
                path = root/rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('fixture identity')
            _, a, c, o = level_component()
            y, x = np.mgrid[:121, :121]
            z = (300.-.5*(y+x)).astype(np.float32)                     # 120 m of fall: the level forms refuse it
            f = frame(z.shape)
            scope = scope_for(f)
            np.savez(root/'terrain.npz', height_m=z, authored_fixed=a, context_fixed=c, outlets=o)
            np.savez(root/'support.npz', baseline_m=z)
            np.savez(root/'controls.npz', authored_fixed=a, context_fixed=c, outlets=o)
            measurements = report()
            for source in measurements['sources'].values():
                source['conditioning_ranges']['relief_1km_mw_m']['observed_range'] = [4., 5.]
            measurements.update(code=[], manifest=item(REAL_NETWORK_FORM_CODE_PATHS[0]), profile=item(REAL_NETWORK_FORM_CODE_PATHS[1]))
            save('measure.json', measurements)
            save('verify.json', dict(passed=True, report_sha256=sha(root/'measure.json')))
            save('interface.json', dict(metric_frame=f, raw_interface_complete=True, boundary_receiver_dependencies_fixed=True,
                inputs=dict(support=item('support.npz')), unavailable_author_fields=[]))
            save('interface_verify.json', dict(passed=True, profile_sha256=sha(root/'interface.json'), controls_sha256=sha(root/'controls.npz')))
            recipe = dict(seed=9, context_taper_m=250.,
                connectivity=dict(method='network_first_form', form='plains_feathered_graded_follow_v1', **CONSTRUCTION))
            request = dict(schema='network-form-full-run-proposal-v1', metric_frame=f, profile=item('interface.json'), controls=item('controls.npz'),
                interface_verification=item('interface_verify.json'), scalar_measurements=item('measure.json'),
                measurement_verification=item('verify.json'), recipe=recipe, main_cells=z.size,
                chart_cells=int(np.prod(scope['chart_shape'])), chart_shape=scope['chart_shape'], **network_stage_budget(list(z.shape)))
            save('request.json', request)
            approval = dict(schema='inland-50m-author-approval-v1', execution_authorized=True, added_terrain_attempts=1, request=item('request.json'))
            save('approval.json', approval)
            p = dict(schema='district-carver-real-unit-v3', generation_id='temporary-real-network-form-test', world_id='cearoi',
                inputs=dict(terrain=item('terrain.npz'), measurements=item('measure.json'), verification=item('verify.json')),
                code={rel: sha(root/rel) for rel in REAL_NETWORK_FORM_CODE_PATHS}, spacing_m=50., height_datum='fixture', metric_frame=f,
                control_role='qualified_real_unit_controls', required_connections=[],
                authority=dict(request=item('request.json'), approval=item('approval.json')), **recipe)
            save('profile.json', p)
            with patch.object(producer, 'repair_district_connectivity', side_effect=AssertionError('unexpected repair')), \
                    patch.object(producer, 'carve_reference_district_feasible', side_effect=AssertionError('unexpected projector route')):
                state = execute(root/'profile.json', root, root/'out')
            self.assertEqual(state, execute(root/'profile.json', root, root/'out', resume=True))
            generation = state['generation']
            self.assertTrue(generation['component_drainage_pass'] and state['real_unit_generated'])
            self.assertEqual((generation['form'], generation['constructor']['floor_mode']), ('plains_feathered_graded_follow_v1', 'surface'))
            self.assertFalse(state['scientific_acceptance'])
            self.assertNotIn('repair_preflight', state)
            self.assertFalse(state['shape_comparison']['acceptance_gate'])
            self.assertEqual(state['shape_comparison']['role'], 'generated_measurement_support')
            self.assertEqual(state['real_unit_scope']['execution_scope'], scope)
            commit = json.loads((root/'out/journal/commit-000001.json').read_text())
            blob = root/'out/journal'/commit['blob']['path']
            with zipfile.ZipFile(blob) as archive:
                self.assertEqual(len(archive.infolist()), len(NETWORK_FIELD_DTYPES))
                self.assertTrue(all(v.compress_type == zipfile.ZIP_STORED for v in archive.infolist()))
            self.assertLessEqual(blob.stat().st_size, request['journal_blob_cap_bytes'])
            with np.load(blob, allow_pickle=False) as fields:
                self.assertEqual({k: str(fields[k].dtype) for k in fields.files}, NETWORK_FIELD_DTYPES)
                self.assertEqual(sum(fields[k].nbytes for k in fields.files), request['raw_stage_bytes'])
                self.assertEqual(raw_oracle(fields['height_m'], o), z.size)
                np.testing.assert_array_equal(fields['height_m'][a | c], z[a | c])
                rise = fields['height_m'].astype(float)-z
                self.assertLessEqual(rise.max(), 2*generation['targets']['relief_1km_mw_m'])
            # Every bound file, including the called geometry helper, is checked on fresh runs and on resume.
            for rel in ('v3_new_world/modeling/scripts/l3_plains_stage_v141.py', 'v3_new_world/modeling/scripts/l3_plains_stage_v153.py',
                        'ChatGPT/world_model/network_first.py', 'ChatGPT/world_model/district_descriptors.py'):
                path = root/rel
                original = path.read_bytes()
                path.write_bytes(original+b' changed')
                for dest, resume in ((root/'changed', False), (root/'out', True)):
                    with self.assertRaisesRegex(ContractError, 'Changed component code'):
                        execute(root/'profile.json', root, dest, resume=resume)
                self.assertFalse((root/'changed').exists())
                path.write_bytes(original)

            def refused(name, profile, pattern=None):
                save(name+'.json', profile)
                with (self.assertRaisesRegex(ContractError, pattern) if pattern else self.assertRaises(ContractError)):
                    execute(root/(name+'.json'), root, root/name)
                self.assertFalse((root/name).exists())
            # Only the floors-follow form, only through the named-form method, only with matching authority.
            level = dict(recipe, connectivity=dict(recipe['connectivity'], form='plains_feathered_graded_v1'))
            save('level_request.json', dict(request, recipe=level))
            save('level_approval.json', dict(approval, request=item('level_request.json')))
            refused('level', dict(p, **level, authority=dict(request=item('level_request.json'), approval=item('level_approval.json'))), 'floors-follow')
            refused('free', dict(p, connectivity=dict(method='network_first', **CONSTRUCTION)))
            refused('recipe', dict(p, seed=10), 'recipe')
            refused('v2', dict(p, schema='district-carver-real-unit-v2'))
            refused('component', dict(p, schema='district-carver-component-v3'))
            save('bad_request.json', dict(request, raw_stage_bytes=100*z.size, journal_blob_cap_bytes=100*z.size+65536))
            save('bad_approval.json', dict(approval, request=item('bad_request.json')))
            refused('budget', dict(p, authority=dict(request=item('bad_request.json'), approval=item('bad_approval.json'))), 'retained-stage')
            # Real dimensions stay held without the explicit release; validation is metadata only.
            bigf = dict(f, H=4179, W=2839)
            save('big_interface.json', dict(json.loads((root/'interface.json').read_text()), metric_frame=bigf))
            save('big_verify.json', dict(passed=True, profile_sha256=sha(root/'big_interface.json'), controls_sha256=sha(root/'controls.npz')))
            big = dict(request, metric_frame=bigf, profile=item('big_interface.json'), interface_verification=item('big_verify.json'),
                main_cells=11864181, chart_cells=12306987, chart_shape=[4257, 2891], **network_stage_budget([4179, 2839]))
            save('big_request.json', big)
            save('big_approval.json', dict(approval, request=item('big_request.json'), execution_authorized=True))
            with patch.object(producer, 'carve_reference_district_network_first_form', side_effect=AssertionError('full constructor must not run')):
                refused('big', dict(p, metric_frame=bigf, authority=dict(request=item('big_request.json'), approval=item('big_approval.json'))),
                        'Full-size construction held')
            release = dict(real_unit_v3_network_form_only=True, main_cells=11864181, chart_cells=12306987,
                exact_author_approved_request_required=True, unchanged_default_component_max_cells=262144,
                unchanged_default_chart_max_cells=1048576, legacy_real_unit_v1_stays_held=True, full_lp_production_stays_held=True)
            released = dict(big, requested_guard_amendment=release, terrain=item('terrain.npz'), support=item('support.npz'))
            save('released_request.json', released)
            released_approval = dict(approval, request=item('released_request.json'), scope_release=release, full_suite_required_before_constructor=True)
            save('released_approval.json', released_approval)
            released_profile = dict(p, metric_frame=bigf, authority=dict(request=item('released_request.json'), approval=item('released_approval.json')))
            _, _, accepted = validate_real_authority(released_profile, root)
            self.assertEqual((accepted['main_shape'], accepted['chart_shape']), ([4179, 2839], [4257, 2891]))
            # A v2 release flag does not release v3.
            old = dict(release)
            old['real_unit_v2_only'] = old.pop('real_unit_v3_network_form_only')
            save('old_request.json', dict(released, requested_guard_amendment=old))
            save('old_approval.json', dict(released_approval, request=item('old_request.json'), scope_release=old))
            with self.assertRaises(ContractError):
                validate_real_authority(dict(released_profile, authority=dict(request=item('old_request.json'), approval=item('old_approval.json'))), root)
            approval['execution_authorized'] = False
            save('approval.json', approval)
            refused('denied', dict(p, authority=dict(request=item('request.json'), approval=item('approval.json'))), 'authority')


if __name__ == '__main__':
    unittest.main()
