"""Request-guided forests preserve actual bounds and the historical null path.

REUSE CHECK: existing pd14/af14 analytical designs, raw D8 oracle, component
fixture and checkpoint tests. These fixtures do not certify real morphology.
"""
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
from world_model.drainage_contracts import project_requested
from world_model.tests.test_requested_construction import fixture as anchor_fixture
from world_model.tests.test_district_carver import fixture as component, report
from world_model.tests.test_metric_carver import frame
from world_model.tests.test_witness_construction import CONSTRUCTION, TARGETS, raw_oracle


def outlier_fixture():
    y,x=np.mgrid[:33,:33]
    base=(100.+.02*(32-y)+.01*(32-x)+2*np.sin(2*np.pi*x/32)).astype(np.float32)
    fixed=(y==0)|(x==0)|(y==32)|(x==32)
    ports=(y==32)|(x==32)
    geometry={key:np.full(base.shape,value,float) for key,value in
              dict(gyy=.05,gxy=0.,gyx=0.,gxx=.05).items()}
    wish=base.copy();wish[16,8]+=100.
    return base,wish,fixed,ports,geometry


def project(base,wish,fixed,ports,geometry,*,guided=False,down=4.,up=4.,**kwargs):
    return project_requested(base,wish,fixed,ports,geometry,down_m=down,up_m=up,
        minimum_grade=.005,selection='bounded_tree_l2',
        **({'path_guidance':'request_floor'} if guided else {}),**kwargs)


class RequestGuidedPathTests(unittest.TestCase):
    def assert_constraints(self,origin,requested,fixed,ports,geometry,result,down,up):
        height,lo,hi,receiver,drops,meta=result
        np.testing.assert_array_equal(height[fixed],origin[fixed])
        self.assertTrue(np.all(height.astype(float)>=origin.astype(float)-down))
        self.assertTrue(np.all(height.astype(float)<=origin.astype(float)+up))
        self.assertTrue(np.all((height>=lo)&(height<=hi)))
        self.assertEqual(raw_oracle(height,ports),height.size)
        ids=np.flatnonzero(receiver>=0);parents=receiver[ids];width=height.shape[1]
        dy=parents//width-ids//width;dx=parents%width-ids%width
        self.assertTrue(np.all((np.abs(dy)<=1)&(np.abs(dx)<=1)&((dy!=0)|(dx!=0))))
        length=np.hypot(dy*geometry['gyy'].ravel()[ids]+dx*geometry['gyx'].ravel()[ids],
                        dy*geometry['gxy'].ravel()[ids]+dx*geometry['gxx'].ravel()[ids])*1000.
        fall=origin.ravel()[ids].astype(float)-origin.ravel()[parents]
        required=np.where(fall>0,np.minimum(.005*length,.5*fall),.005*length)
        np.testing.assert_allclose(drops[ids],required,rtol=1e-14,atol=0.)
        self.assertTrue(np.all(height.ravel()[ids].astype(float)-height.ravel()[parents]>=required))
        wish=np.where(fixed,origin,requested).astype(np.float32)
        self.assertEqual(meta['maximum_request_error_m'],float(np.max(abs(height.astype(float)-wish))))

    def test_pointwise_optimum_changes_only_the_outlier(self):
        z,w,f,o,g=outlier_fixture()
        prior=project(z,w,f,o,g)
        actual=project(z,w,f,o,g,guided=True)
        expected=z.copy();expected[16,8]+=4.
        np.testing.assert_array_equal(actual[0],expected)
        self.assertEqual(np.count_nonzero(actual[0]!=z),1)
        self.assertEqual(float(np.sum((actual[0].astype(float)-w)**2)),9216.)
        self.assertEqual(actual[5]['guidance_selected'],'exact_clipped_request')
        self.assertTrue(actual[5]['guidance_pointwise_squared_error_bound_attained'])
        self.assertLess(actual[5]['guidance_final_sse'],float(np.sum((prior[0].astype(float)-w)**2)))
        self.assertEqual(actual[5]['maximum_request_error_m'],96.)
        self.assert_constraints(z,w,f,o,g,actual,4.,4.)

    def test_default_is_unchanged_and_feasible_request_is_exact(self):
        z,w,f,o,g=outlier_fixture()
        implicit=project(z,w,f,o,g)
        explicit=project(z,w,f,o,g,path_guidance='none')
        for first,second in zip(implicit[:5],explicit[:5]):np.testing.assert_array_equal(first,second)
        self.assertEqual(implicit[5],explicit[5])
        # Independently retained pre-repair pd14 result, not a new golden.
        self.assertEqual(np.count_nonzero(implicit[0]!=z),186)
        self.assertAlmostEqual(float(np.sum((implicit[0].astype(float)-w)**2)),9252.238309208013,places=8)
        self.assertNotIn('path_guidance',implicit[5])
        exact=project(z,z,f,o,g,guided=True)
        np.testing.assert_array_equal(exact[0],z)
        self.assertEqual(exact[5]['guidance_final_sse'],0.)
        self.assert_constraints(z,z,f,o,g,exact,4.,4.)

    def test_request_floor_improves_both_controlled_baseline_cases(self):
        y,x=np.mgrid[:33,:33];fixed=(y==0)|(x==0)|(y==32)|(x==32)
        flat=np.full((33,33),100,np.float32)
        tilted=(100.+.0025*(32-y-x)).astype(np.float32);tilted[fixed]=100.
        g={key:np.full(flat.shape,value,float) for key,value in
           dict(gyy=.05,gxy=0.,gyx=0.,gxx=.05).items()}
        n=noise.value_noise(flat.shape,400./50.,20261114,'baseline-drop-fixture',octaves=3,persistence=.55)
        wish=(100.+4*n).astype(np.float32);wish[fixed]=100.
        for label,z in [('flat',flat),('tilted',tilted)]:
            with self.subTest(origin=label):
                down=z.astype(float)-80.;up=120.-z.astype(float)
                prior=project(z,wish,fixed,fixed,g,down=down,up=up)
                actual=project(z,wish,fixed,fixed,g,guided=True,down=down,up=up)
                self.assertEqual(actual[5]['guidance_selected'],'request_floor_topology')
                self.assertLess(float(np.sum((actual[0].astype(float)-wish)**2)),
                                float(np.sum((prior[0].astype(float)-wish)**2)))
                self.assertLessEqual(actual[5]['maximum_request_error_m'],prior[5]['maximum_request_error_m'])
                self.assertFalse(np.array_equal(actual[3],prior[3]))
                self.assert_constraints(z,wish,fixed,fixed,g,actual,down,up)

    def test_fixed_anchor_and_cut_only_fallback_remain_exact(self):
        z,w,f,o,g=anchor_fixture();f[4,4]=True;w[4,4]=-1000.
        prior=project(z,w,f,o,g,down=3.,up=0.)
        actual=project(z,w,f,o,g,guided=True,down=3.,up=0.)
        for first,second in zip(prior[:5],actual[:5]):np.testing.assert_array_equal(first,second)
        self.assertEqual(actual[5]['guidance_selected'],'baseline')
        self.assertEqual(actual[5]['guidance_rejection'],'no_strict_error_improvement')
        for key,value in prior[5].items():self.assertEqual(actual[5][key],value)
        self.assert_constraints(z,w,f,o,g,actual,3.,0.)

    def test_unknown_options_and_large_component_are_refused(self):
        z,w,f,o,g=anchor_fixture()
        for option in ('anything',True,None):
            with self.subTest(option=option),self.assertRaisesRegex(ContractError,'Unknown requested path guidance'):
                project(z,w,f,o,g,path_guidance=option)
        with self.assertRaisesRegex(ContractError,'require bounded tree L2'):
            project_requested(z,w,f,o,g,down_m=3.,up_m=0.,minimum_grade=.005,
                              selection='root_first',path_guidance='request_floor')
        large=np.full((513,513),100,np.float32);locked=np.ones(large.shape,bool)
        with self.assertRaisesRegex(ContractError,'component-size only'):
            project_requested(large,large,locked,locked,{},down_m=0.,up_m=0.,minimum_grade=.005,
                cell_limit=11864181,selection='bounded_tree_l2',path_guidance='request_floor')

    def test_new_producer_preserves_the_historical_null_path(self):
        import l3_plains_stage_v145 as old
        import l3_plains_stage_v146 as new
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
        import l3_plains_stage_v146 as producer
        from world_model.district_carver import GUIDED_CODE_PATHS,execute
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
            item=lambda rel:dict(path=rel,sha256=sha(root/rel))
            save=lambda rel,value:(root/rel).write_text(json.dumps(value))
            for rel in GUIDED_CODE_PATHS:
                path=root/rel;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('fixture identity')
            z,a,c,o=component(121)
            np.savez(root/'terrain.npz',height_m=z,authored_fixed=a,context_fixed=c,outlets=o)
            measurements=report()
            for source in measurements['sources'].values():source['conditioning_ranges']['relief_1km_mw_m']['observed_range']=[4.,5.]
            measurements.update(code=[],manifest=item(GUIDED_CODE_PATHS[0]),profile=item(GUIDED_CODE_PATHS[1]))
            save('measure.json',measurements);save('verify.json',dict(passed=True,report_sha256=sha(root/'measure.json')))
            profile=dict(schema='district-carver-component-v3',generation_id='temporary-guided-test',world_id='fixture',
                inputs=dict(terrain=item('terrain.npz'),measurements=item('measure.json'),verification=item('verify.json')),
                code={rel:sha(root/rel) for rel in GUIDED_CODE_PATHS},spacing_m=50.,height_datum='fixture',
                metric_frame=frame(z.shape),control_role='manufactured_component_fixture',seed=9,
                context_taper_m=250.,required_connections=[],connectivity=dict(method='request_guided_witness',**CONSTRUCTION))
            save('profile.json',profile)
            with patch.object(producer,'repair_district_connectivity',side_effect=AssertionError('unexpected repair')):
                state=execute(root/'profile.json',root,root/'out')
            self.assertEqual(state,execute(root/'profile.json',root,root/'out',resume=True))
            self.assertEqual(state,json.loads((root/'out/REPORT.json').read_text()))
            self.assertTrue(state['generation']['component_drainage_pass'])
            for key in ('initial_witness','witness'):
                self.assertEqual(state['generation'][key]['path_guidance'],'request_floor')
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
            for rel in ('v3_new_world/modeling/scripts/l3_plains_stage_v146.py','ChatGPT/world_model/drainage_contracts.py'):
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
