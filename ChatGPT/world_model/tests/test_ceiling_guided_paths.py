"""Generic original-box routing and exact represented-drop regressions."""
import ast
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
import cearoi_noise_v1 as noise
from world_model.contracts import ContractError
from world_model.drainage_contracts import project_requested, _inward_up, _inward_down
from world_model.tests.test_request_guided_paths import outlier_fixture
from world_model.tests import test_request_guided_paths as earlier
from world_model.tests.test_requested_construction import fixture as anchor_fixture
from world_model.tests.test_district_carver import fixture as component, report
from world_model.tests.test_metric_carver import frame
from world_model.tests.test_witness_construction import CONSTRUCTION, TARGETS, raw_oracle

def project(z,w,f,o,g,mode='ceiling_guided',down=4.,up=4.):
    return project_requested(z,w,f,o,g,down_m=down,up_m=up,minimum_grade=.005,
        selection='bounded_tree_l2',path_guidance=mode)

class CeilingGuidedPathTests(unittest.TestCase):
    assert_constraints=earlier.RequestGuidedPathTests.assert_constraints

    def test_inward_rounding_obeys_actual_difference_and_is_minimal(self):
        for datum in (101.,-101.,0.,1e7,-1e7):
            value=np.float32(datum)
            for drop in (np.nextafter(.21875,-np.inf),.21875,np.nextafter(.21875,np.inf),1e-20):
                for direction,fn in ((1,_inward_up),(-1,_inward_down)):
                    with self.subTest(datum=datum,drop=drop,direction=direction):
                        result=fn(value,drop)
                        self.assertTrue(np.isfinite(result))
                        self.assertGreater(direction*(float(result)-float(value)),0.)
                        self.assertGreaterEqual(direction*(float(result)-float(value)),drop)
                        nearer=np.nextafter(np.float32(result),np.float32(-direction*np.inf))
                        self.assertTrue(direction*(float(nearer)-float(value))<drop or nearer==value)
                        if datum in (101.,-101.) and drop<=.21875 and drop>1e-10:
                            self.assertEqual(result,np.float32(datum+direction*.21875))

    def test_float64_metric_failure_has_strictly_valid_witnesses(self):
        z,w,f,o,g=outlier_fixture()
        g['gxx']=np.broadcast_to(np.linspace(.04,.05,33)[:,None],z.shape).copy()
        for mode in ('none','request_floor','ceiling_guided'):
            with self.subTest(mode=mode):
                result=project(z,w,f,o,g,mode)
                self.assert_constraints(z,w,f,o,g,result,4.,4.)

    def test_rotations_and_reflections_preserve_pointwise_null(self):
        z,w,f,o,g=outlier_fixture()
        for turn in range(4):
            for reflected in (False,True):
                transform=lambda a:np.ascontiguousarray(np.fliplr(np.rot90(a,turn)) if reflected else np.rot90(a,turn))
                base,wish,locked,ports=[transform(v) for v in (z,w,f,o)]
                for target in (base,wish):
                    old=project(base,target,locked,ports,g,'request_floor')
                    new=project(base,target,locked,ports,g)
                    for a,b in zip(old[:5],new[:5]):np.testing.assert_array_equal(a,b)
                    self.assertFalse(new[5]['ceiling_guidance_attempted'])
                    self.assert_constraints(base,target,locked,ports,g,new,4.,4.)

    def test_ceiling_proposal_preserves_error_box_on_shallow_controlled_plane(self):
        y,x=np.mgrid[:65,:65]
        z=(300.+.00006*(64-y)*50.+.00004*(64-x)*50.).astype(np.float32)
        f=(x<3)|(y<3)|(x>=62)|(y>=62);f[23,19]=True;z[23,19]+=7.
        o=(y==64)|(x==64)
        w=(z+12*noise.value_noise(z.shape,9.,20261114,'generic-ceiling-fixture',octaves=3,persistence=.55)).astype(np.float32)
        g={k:np.full(z.shape,v,float) for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=.05).items()}
        old=project(z,w,f,o,g,'request_floor',down=20.,up=20.)
        new=project(z,w,f,o,g,down=20.,up=20.)
        self.assertTrue(new[5]['ceiling_guidance_attempted'])
        self.assertEqual(new[5]['ceiling_complete_cells'],z.size)
        self.assertEqual(new[5]['ceiling_conflicts'],0)
        self.assertEqual(new[5]['error_bracket_m'],old[5]['error_bracket_m'])
        self.assertLessEqual(new[5]['maximum_request_error_m'],old[5]['maximum_request_error_m'])
        self.assertLessEqual(new[5]['guidance_final_sse'],old[5]['guidance_final_sse'])
        self.assert_constraints(z,w,f,o,g,new,20.,20.)

    def test_cut_only_fixed_anchor_keeps_exact_fallback(self):
        z,w,f,o,g=anchor_fixture();f[4,4]=True;w[4,4]=-1000.
        old=project(z,w,f,o,g,'request_floor',down=3.,up=0.)
        new=project(z,w,f,o,g,down=3.,up=0.)
        for a,b in zip(old[:5],new[:5]):np.testing.assert_array_equal(a,b)
        self.assert_constraints(z,w,f,o,g,new,3.,0.)

    def test_option_requires_l2_and_retains_component_guard(self):
        z,w,f,o,g=anchor_fixture()
        with self.assertRaisesRegex(ContractError,'require bounded tree L2'):
            project_requested(z,w,f,o,g,down_m=3.,up_m=0.,minimum_grade=.005,path_guidance='ceiling_guided')
        z=np.full((513,513),100.,np.float32);f=np.ones(z.shape,bool)
        with self.assertRaisesRegex(ContractError,'component-size only'):
            project_requested(z,z,f,f,{},down_m=0.,up_m=0.,minimum_grade=.005,
                cell_limit=11864181,selection='bounded_tree_l2',path_guidance='ceiling_guided')

    def test_new_producer_preserves_the_historical_null_path(self):
        import l3_plains_stage_v146 as old
        import l3_plains_stage_v147 as new
        functions=lambda module:{node.name:ast.dump(node) for node in ast.parse(Path(module.__file__).read_text()).body
                                 if isinstance(node,ast.FunctionDef)}
        before,after=functions(old),functions(new)
        self.assertEqual(set(before),set(after))
        self.assertTrue(all(before[key]==after[key] for key in before if key!='carve_reference_district_feasible'))
        z,a,c,o=component(81)
        expected,s0,m0=old.carve_reference_district_feasible(z,a,c,o,TARGETS,seed=9,enabled=True)
        actual,s1,m1=new.carve_reference_district_feasible(z,a,c,o,TARGETS,seed=9,enabled=True)
        np.testing.assert_array_equal(actual,expected);self.assertEqual(m0,m1);self.assertEqual(set(s0),set(s1))
        for key in s0:np.testing.assert_array_equal(s0[key],s1[key])

    def test_component_checkpoint_resume_custody_and_real_route_hold(self):
        import l3_plains_stage_v147 as producer
        from world_model.district_carver import CEILING_GUIDED_CODE_PATHS,execute
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
            item=lambda rel:dict(path=rel,sha256=sha(root/rel))
            save=lambda rel,value:(root/rel).write_text(json.dumps(value))
            for rel in CEILING_GUIDED_CODE_PATHS:
                path=root/rel;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('fixture identity')
            z,a,c,o=component(121)
            np.savez(root/'terrain.npz',height_m=z,authored_fixed=a,context_fixed=c,outlets=o)
            measurements=report()
            for source in measurements['sources'].values():source['conditioning_ranges']['relief_1km_mw_m']['observed_range']=[4.,5.]
            measurements.update(code=[],manifest=item(CEILING_GUIDED_CODE_PATHS[0]),profile=item(CEILING_GUIDED_CODE_PATHS[1]))
            save('measure.json',measurements);save('verify.json',dict(passed=True,report_sha256=sha(root/'measure.json')))
            profile=dict(schema='district-carver-component-v3',generation_id='temporary-guided-test',world_id='fixture',
                inputs=dict(terrain=item('terrain.npz'),measurements=item('measure.json'),verification=item('verify.json')),
                code={rel:sha(root/rel) for rel in CEILING_GUIDED_CODE_PATHS},spacing_m=50.,height_datum='fixture',
                metric_frame=frame(z.shape),control_role='manufactured_component_fixture',seed=9,
                context_taper_m=250.,required_connections=[],connectivity=dict(method='ceiling_guided_witness',**CONSTRUCTION))
            save('profile.json',profile)
            with patch.object(producer,'repair_district_connectivity',side_effect=AssertionError('unexpected repair')):
                state=execute(root/'profile.json',root,root/'out')
            self.assertEqual(state,execute(root/'profile.json',root,root/'out',resume=True))
            self.assertEqual(state,json.loads((root/'out/REPORT.json').read_text()))
            self.assertTrue(state['generation']['component_drainage_pass'])
            for key in ('initial_witness','witness'):
                self.assertEqual(state['generation'][key]['path_guidance'],'ceiling_guided')
            self.assertFalse(state['scientific_acceptance']);self.assertFalse(state['real_unit_generated'])
            commit=json.loads((root/'out/journal/commit-000001.json').read_text())
            blob=root/'out/journal'/commit['blob']['path']
            with np.load(blob,allow_pickle=False) as fields:
                self.assertEqual(len(fields.files),22)
                self.assertEqual(raw_oracle(fields['height_m'],o),z.size)
                np.testing.assert_array_equal(fields['height_m'][a|c],z[a|c])
                self.assertTrue(np.all(abs(fields['initial_m'].astype(float)-z)<=CONSTRUCTION['max_initial_adjustment_m']))
                self.assertTrue(np.all(fields['height_m']<=fields['initial_m']))
                self.assertTrue(np.all(fields['initial_m'].astype(float)-fields['height_m']<=CONSTRUCTION['max_cut_m']))
            for rel in ('v3_new_world/modeling/scripts/l3_plains_stage_v147.py','ChatGPT/world_model/drainage_contracts.py'):
                path=root/rel;original=path.read_bytes();path.write_bytes(original+b' changed')
                for dest,resume in ((root/'changed',False),(root/'out',True)):
                    with self.assertRaisesRegex(ContractError,'Changed component code'):
                        execute(root/'profile.json',root,dest,resume=resume)
                self.assertFalse((root/'changed').exists());path.write_bytes(original)
            self.assertEqual(sha(blob),commit['blob']['sha256'])
            for schema in ('district-carver-real-unit-v1','district-carver-real-unit-v2'):
                save('real.json',dict(profile,schema=schema,control_role='qualified_real_unit_controls'))
                with patch.object(producer,'carve_reference_district_feasible',side_effect=AssertionError('unexpected constructor')):
                    with self.assertRaisesRegex(ContractError,'manufactured-component only'):
                        execute(root/'real.json',root,root/'real')
                self.assertFalse((root/'real').exists())

if __name__=='__main__':unittest.main()
