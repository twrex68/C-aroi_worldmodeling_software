"""Synthetic production-entry and geometry regressions for the Saral–Carrand bed."""
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from world_model.contracts import ContractError
from world_model.district_carver import execute
from world_model.lp_waterway import Course, SCHEMA, build_sections, load_course, sectional_clearance


def straight_course():
    radius = 10512070.
    # Equatorial eastward course; each x unit is exactly 100 m.
    deg = math.degrees(100./radius)
    return Course(np.array([[100.,100.],[100.,130.],[100.,200.01]]),np.array([0.,3000.,10001.]),
                  np.array([1600.,1600.,2400.]),np.array([50.,40.,25.]),np.array([20.,18.,10.]),
                  np.array([800.,800.,600.]),.04,radius,(0.,deg,0.,100*deg,0.,-deg),
                  {'saral':1280.16,'carrand':914.4},
                  {'maximum_length_m':24.384,'maximum_beam_m':9.144,'minimum_simultaneous_vessels':2},
                  1000.,{}, {'fixture':'equatorial synthetic course'})


class LPWaterwayTests(unittest.TestCase):
    def test_two_bounded_tiles_share_every_sample_and_preserve_fractional_stage_guide(self):
        course = straight_course()
        narrow = build_sections(course,50,91)
        broad = build_sections(course,30,111)
        for key, value in narrow.items():
            if key == 'offset_m':
                np.testing.assert_array_equal(value,broad[key])
            else:
                np.testing.assert_array_equal(value,broad[key][20:61])
        m = len(narrow['offset_m'])//2
        np.testing.assert_allclose(narrow['native_y'][:,m],100.,atol=1.e-8,rtol=0)
        np.testing.assert_allclose(narrow['native_x'][:,m],100+narrow['chainage_m']/100,atol=1.e-8,rtol=0)
        self.assertLess(narrow['native_y'][0,m+1],narrow['native_y'][0,m])
        np.testing.assert_array_equal(narrow['stage_m'][:11,m],1280.16)
        self.assertLess(narrow['stage_m'][11,m],1280.16)
        np.testing.assert_allclose(narrow['stage_m'][:,m]-narrow['bed_m'][:,m],narrow['centre_depth_m'])
        self.assertTrue(np.isnan(narrow['bed_m'][0,m+16]))
        stage = narrow['stage_m'][0,m]
        expect = narrow['centre_depth_m'][0]*((1-0.5)/.96)**narrow['flank_exponent'][0]
        self.assertAlmostEqual(stage-narrow['bed_m'][0,m+8],expect)
        end = build_sections(course,199,202)
        np.testing.assert_array_equal(end['chainage_m'],[9950.,10000.,10001.])
        self.assertEqual(end['stage_m'][-1,m],914.4)
        self.assertTrue((np.diff(broad['stage_m'][:,m])<=0).all())
        check = sectional_clearance(broad,course.cargo,course.width_floor_m)
        self.assertTrue(check['sectional_pass'])
        self.assertEqual(check['folded_cargo_corridor_quads'],0)
        self.assertAlmostEqual(check['required_width_m'],2*math.hypot(24.384,9.144)+3*9.144)
        self.assertFalse(check['powered_round_trip_proven'])

    def test_registered_lake_bed_owns_wet_sample_and_out_of_channel_lake_samples(self):
        course = straight_course()
        with TemporaryDirectory() as temp:
            lake = Path(temp)/'lake.npz'
            np.savez(lake,cell_y=np.array([10,0]),cell_x=np.array([0,0]),depth_m=np.array([112.,6.]))
            course.lakes = {'saral':((90,100),(11,1),lake)}
            fields = build_sections(course,0,2)
        m = len(fields['offset_m'])//2
        for col, depth in ((m,112.),(m+20,6.)):
            self.assertTrue(fields['wet'][0,col])
            self.assertEqual(fields['named_lake_id'][0,col],4)
            self.assertEqual(fields['stage_m'][0,col],1280.16)
            self.assertEqual(fields['bed_m'][0,col],1280.16-depth)
        self.assertTrue(np.isnan(fields['bed_m'][0,m+19]))

    def test_saved_trial_requires_contiguous_central_depth_and_local_orientation(self):
        course = straight_course()
        fields = build_sections(course,50,53)
        mid = len(fields['offset_m'])//2
        fields['bed_m'][1,mid] = fields['stage_m'][1,mid]-4.99
        check = sectional_clearance(fields,course.cargo,course.width_floor_m)
        self.assertFalse(check['sectional_pass'])
        self.assertEqual(check['minimum_contiguous_width_at_trial_depth_m'],0.)
        self.assertEqual(check['insufficient_depth_or_clearance_stations'],1)
        self.assertTrue(check['terrain_geometry_pass'])
        self.assertFalse(check['trial_is_terrain_build_gate'])
        self.assertEqual(check['cargo_detail_review'],'DEFERRED_UNTIL_HYDROLOGY_CARVED')
        fields['native_x'][1] = fields['native_x'][0]
        fields['native_y'][1] = fields['native_y'][0]
        self.assertGreater(sectional_clearance(fields,course.cargo,course.width_floor_m)['folded_cargo_corridor_quads'],0)
        self.assertFalse(sectional_clearance(fields,course.cargo,course.width_floor_m)['terrain_geometry_pass'])

    def test_trial_depth_failure_does_not_hold_valid_terrain_sections(self):
        course=straight_course()
        course.centre_depth_m[:]=4.99
        course.mean_depth_m[:]=2.
        with TemporaryDirectory() as temp, \
             patch('world_model.lp_waterway.declared.require_inside'), \
             patch('world_model.lp_waterway.load_course',return_value=course):
            request=Path(temp)/'request.json'
            request.write_text(json.dumps(dict(schema=SCHEMA,waterway='saral_carrand',station_cells=[50,53])))
            state=execute(request,Path(temp),Path(temp)/'out')
            self.assertEqual(state['status'],'CROSS_SECTIONS_BUILT')
            self.assertFalse(state['cargo']['sectional_pass'])
            self.assertFalse(state['scientific_acceptance'])

    def test_authored_width_remains_a_geometry_requirement(self):
        course=straight_course()
        fields=build_sections(course,50,53)
        check=sectional_clearance(fields,course.cargo,3000.)
        self.assertGreater(check['insufficient_water_width_stations'],0)
        self.assertFalse(check['terrain_geometry_pass'])

    def test_entry_gates_before_sources_and_recovers_interrupted_durable_output(self):
        course = straight_course()
        with TemporaryDirectory() as temp:
            root = Path(temp)
            request, out = root/'request.json', root/'output'
            request.write_text(json.dumps(dict(schema=SCHEMA,waterway='saral_carrand',station_cells=[50,91])))
            with patch('world_model.lp_waterway.declared.require_inside',side_effect=RuntimeError('outside')), \
                 patch('world_model.lp_waterway.LPGeologyMap.load',side_effect=AssertionError('input accessed')):
                with self.assertRaisesRegex(RuntimeError,'outside'):
                    execute(request,root,out)
                with self.assertRaisesRegex(RuntimeError,'outside'):
                    load_course(root)
                self.assertFalse(out.exists())
            def interrupt(phase):
                if phase == 'blob_published':
                    raise RuntimeError('interrupted')
            with patch('world_model.lp_waterway.declared.require_inside'), \
                 patch('world_model.lp_waterway.load_course',return_value=course):
                with self.assertRaisesRegex(RuntimeError,'interrupted'):
                    execute(request,root,out,on_phase=interrupt)
                self.assertFalse((out/'journal/commit-000001.json').exists())
                saved = execute(request,root,out,resume=True)
                self.assertEqual(saved['status'],'CROSS_SECTIONS_BUILT')
                self.assertEqual(execute(request,root,out,resume=True),saved)
                clean = root/'clean'
                self.assertEqual(execute(request,root,clean),saved)
                self.assertEqual((out/'journal/commit-000001.json').read_bytes(),
                                 (clean/'journal/commit-000001.json').read_bytes())
                with self.assertRaisesRegex(ContractError,'explicit resume'):
                    execute(request,root,out)
                course.sources['fixture'] = 'revised'
                with self.assertRaisesRegex(ContractError,'signature'):
                    execute(request,root,out,resume=True)

    def test_request_boundaries_and_metric_mismatch_refused(self):
        course = straight_course()
        with self.assertRaisesRegex(ContractError,'stations'):
            build_sections(course,199,203)
        course.chainage_m[1] += 10
        with self.assertRaisesRegex(ContractError,'planetary metric'):
            build_sections(course,50,53)


if __name__ == '__main__':
    unittest.main()
