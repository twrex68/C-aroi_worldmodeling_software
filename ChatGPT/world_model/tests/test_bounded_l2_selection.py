"""Observable constraints and independent optima for requested height selection."""
import ast
from pathlib import Path
import unittest
import hashlib
import json
import tempfile
import numpy as np
from world_model.contracts import ContractError
from world_model.drainage_contracts import (
    _close_witness_intervals, _least_squares_forest, _select_witness, project_requested)
from world_model.tests.test_requested_construction import fixture
from world_model.tests.test_witness_construction import raw_oracle, TARGETS, CONSTRUCTION


class BoundedL2SelectionTests(unittest.TestCase):
    def test_branch_balances_requests_without_arbitrary_upstream_raises(self):
        r=np.array([-1,0,1,1,2],np.int32)
        order=np.array([4,2,3,1,0],np.int32)
        d=np.array([0.,1.,1.,1.,1.])
        lo=np.array([0,1,2,2,3],np.float32)
        hi=np.array([0,8,9,9,10],np.float32)
        wish=np.array([0,8,3,5,5],np.float32)
        actual,_=_least_squares_forest(wish,lo,hi,r,order,d)
        # The four editable nodes share transformed mean (7+1+3+2)/4.
        expected=np.array([0,4.25,5.25,5.25,6.25])
        np.testing.assert_array_equal(actual,expected)
        before=_select_witness(wish,lo,hi,r,order,d)
        self.assertLess(np.sum((actual-wish)**2),np.sum((before-wish)**2))

    def test_active_bounds_retain_original_targets_and_fixed_interior(self):
        # Subtracting the one-metre drop gives requests (10,0). Clipping the
        # targets first would incorrectly produce (.5,.5), not optimum (1,1).
        r=np.array([-1,0],np.int32);order=np.array([1,0],np.int32);d=np.array([0.,1.])
        for wish,lo,hi,expected in (
            ([10,1],[0,1],[1,11],[1,2]),
            ([10,1],[9,1],[10,11],[9,10])):
            lower,upper=_close_witness_intervals(np.array(lo,np.float32),np.array(hi,np.float32),r,order,d)
            actual,_=_least_squares_forest(np.array(wish,np.float32),lower,upper,r,order,d)
            np.testing.assert_array_equal(actual,expected)
        r=np.array([-1,0,1,-1,3],np.int32);order=np.array([2,1,0,4,3],np.int32)
        d=np.array([0.,.5,1.25,0.,.25])
        lo=np.array([0,2,3.25,10,10.25],np.float32);hi=np.array([0,2,8,10,15],np.float32)
        wish=np.array([0,99,1,10,12],np.float32)
        result,_=_least_squares_forest(wish,lo,hi,r,order,d)
        np.testing.assert_array_equal(result,[0,2,3.25,10,12])

    def test_pooling_order_and_float32_positive_drop(self):
        r=np.array([-1,0,0],np.int32);order=np.array([2,1,0],np.int32)
        d=np.array([0.,1.,2.]);wish=np.array([10,1,11],np.float32)
        lo=np.array([0,1,2],np.float32);hi=np.array([20,21,22],np.float32)
        actual,_=_least_squares_forest(wish,lo,hi,r,order,d)
        # Transformed targets (10,0,9) must pool the smaller child first.
        np.testing.assert_array_equal(actual,[5,6,11])
        for sign in (-1.,1.):
            lo=np.full(3,sign*1e6,np.float32);hi=lo+4.
            lo,hi=_close_witness_intervals(lo,hi,r,order,np.array([0.,1e-7,2e-7]))
            wish=np.full(3,sign*1e6+2.,np.float32)
            continuous,_=_least_squares_forest(wish,lo,hi,r,order,np.array([0.,1e-7,2e-7]))
            result=_select_witness(continuous.astype(np.float32),lo,hi,r,order,np.array([0.,1e-7,2e-7]))
            self.assertTrue(np.all(result[1:].astype(float)-result[0]>=np.array([1e-7,2e-7])))
            self.assertTrue(np.all((result>=lo)&(result<=hi)))

    def test_public_selection_exact_null_determinism_bounds_and_refusals(self):
        z,wish,fixed,ports,g=fixture()
        args=dict(down_m=3.,up_m=0.,minimum_grade=.005)
        default=project_requested(z,wish,fixed,ports,g,**args)
        explicit=project_requested(z,wish,fixed,ports,g,selection='root_first',**args)
        for a,b in zip(default[:-1],explicit[:-1]):np.testing.assert_array_equal(a,b)
        self.assertEqual(default[-1],explicit[-1])
        selected=project_requested(z,wish,fixed,ports,g,selection='bounded_tree_l2',**args)
        again=project_requested(z,wish,fixed,ports,g,selection='bounded_tree_l2',**args)
        for a,b in zip(selected[:-1],again[:-1]):np.testing.assert_array_equal(a,b)
        self.assertEqual(selected[-1],again[-1])
        result,lo,hi,r,d,meta=selected;edge=r>=0
        self.assertEqual(raw_oracle(result,ports),z.size)
        np.testing.assert_array_equal(result[fixed],z[fixed])
        self.assertTrue(np.all((result>=lo)&(result<=hi)))
        self.assertTrue(np.all((result<=z)&(z.astype(float)-result<=3.)))
        self.assertTrue(np.all(result.ravel()[edge].astype(float)-result.ravel()[r[edge]]>=d[edge]))
        self.assertFalse(meta['exact_optimizer']);self.assertFalse(meta['selection_exact_float32_optimizer'])
        for selection in ('root_first','bounded_tree_l2'):
            null=project_requested(z,z,fixed,ports,g,down_m=0.,up_m=0.,minimum_grade=.005,selection=selection)
            np.testing.assert_array_equal(null[0],z)
        with self.assertRaisesRegex(ContractError,'Unknown requested selection'):
            project_requested(z,wish,fixed,ports,g,selection='unknown',**args)
        z[4,4]=-1000.;fixed[4,4]=True
        with self.assertRaisesRegex(ContractError,'No drainage path'):
            project_requested(z,wish,fixed,ports,g,selection='bounded_tree_l2',**args)

    def test_versioned_constructor_null_and_bounded_metric_contract(self):
        import l3_plains_stage_v144 as old
        import l3_plains_stage_v145 as new
        from world_model.tests.test_district_carver import fixture as component
        from world_model.tests.test_metric_carver import frame
        funcs=lambda mod:{n.name:ast.dump(n) for n in ast.parse(Path(mod.__file__).read_text()).body if isinstance(n,ast.FunctionDef)}
        before,after=funcs(old),funcs(new)
        self.assertTrue(all(after[k]==v for k,v in before.items() if k!='carve_reference_district_feasible'))
        z,a,c,o=component(81)
        expected,s0,m0=old.carve_reference_district_feasible(z,a,c,o,TARGETS,seed=9,enabled=True)
        actual,s1,m1=new.carve_reference_district_feasible(z,a,c,o,TARGETS,seed=9,enabled=True)
        np.testing.assert_array_equal(actual,expected);self.assertEqual(m0,m1)
        self.assertEqual(set(s0),set(s1))
        for key in s0:np.testing.assert_array_equal(s0[key],s1[key])
        z,a,c,o=component(121)
        result,s,meta=new.carve_reference_district_feasible(z,a,c,o,TARGETS,seed=9,enabled=True,
            metric_frame=frame(z.shape),taper_m=250.,construction=CONSTRUCTION)
        np.testing.assert_array_equal(result[a|c],z[a|c])
        self.assertEqual(raw_oracle(result,o),z.size)
        self.assertTrue(np.all(abs(s['initial_m'].astype(float)-z)<=CONSTRUCTION['max_initial_adjustment_m']))
        self.assertTrue(np.all(result<=s['initial_m']))
        self.assertTrue(np.all(s['initial_m'].astype(float)-result<=CONSTRUCTION['max_cut_m']))
        self.assertFalse(s['conditioning_delta_m'].any())
        for name,prefix in (('initial_m','initial_'),('carved_m','')):
            field=s[name].ravel();r=s[prefix+'witness_receiver'].ravel();d=s[prefix+'witness_drop_m'].ravel();edge=r>=0
            self.assertTrue(np.all(field[edge].astype(float)-field[r[edge]]>=d[edge]))

    def test_explicit_adapter_publication_resume_and_recipe_custody(self):
        from world_model.district_carver import REAL_L2_BOUNDED_CODE_PATHS, execute, validate_real_authority
        from world_model.tests.test_district_carver import fixture as component, report
        from world_model.tests.test_metric_carver import frame
        from world_model.tests.test_inland_execution import scope_for
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
            item=lambda rel:dict(path=rel,sha256=sha(root/rel))
            save=lambda rel,data:(root/rel).write_text(json.dumps(data))
            for rel in REAL_L2_BOUNDED_CODE_PATHS:
                p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('fixture identity')
            z,a,c,o=component(121);f=frame(z.shape);scope=scope_for(f)
            np.savez(root/'terrain.npz',height_m=z,authored_fixed=a,context_fixed=c,outlets=o)
            np.savez(root/'support.npz',baseline_m=z)
            np.savez(root/'controls.npz',authored_fixed=a,context_fixed=c,outlets=o)
            measurements=report()
            for source in measurements['sources'].values():source['conditioning_ranges']['relief_1km_mw_m']['observed_range']=[4.,5.]
            measurements.update(code=[],manifest=item(REAL_L2_BOUNDED_CODE_PATHS[0]),profile=item(REAL_L2_BOUNDED_CODE_PATHS[1]))
            save('measure.json',measurements);save('verify.json',dict(passed=True,report_sha256=sha(root/'measure.json')))
            save('interface.json',dict(metric_frame=f,raw_interface_complete=True,boundary_receiver_dependencies_fixed=True,
                inputs=dict(support=item('support.npz')),unavailable_author_fields=[]))
            save('interface_verify.json',dict(passed=True,profile_sha256=sha(root/'interface.json'),controls_sha256=sha(root/'controls.npz')))
            recipe=dict(seed=9,context_taper_m=250.,connectivity=dict(method='bounded_l2_witness',**CONSTRUCTION))
            request=dict(schema='bounded-full-run-proposal-v2',metric_frame=f,profile=item('interface.json'),controls=item('controls.npz'),
                interface_verification=item('interface_verify.json'),scalar_measurements=item('measure.json'),measurement_verification=item('verify.json'),
                recipe=recipe,main_cells=z.size,chart_cells=int(np.prod(scope['chart_shape'])),chart_shape=scope['chart_shape'],
                raw_stage_bytes=100*z.size,journal_blob_cap_bytes=100*z.size+65536)
            save('request.json',request)
            approval=dict(schema='inland-50m-author-approval-v1',execution_authorized=True,added_terrain_attempts=1,request=item('request.json'))
            save('approval.json',approval)
            p=dict(schema='district-carver-real-unit-v2',generation_id='temporary-l2-test',world_id='cearoi',
                inputs=dict(terrain=item('terrain.npz'),measurements=item('measure.json'),verification=item('verify.json')),
                code={rel:sha(root/rel) for rel in REAL_L2_BOUNDED_CODE_PATHS},spacing_m=50.,height_datum='fixture',metric_frame=f,
                control_role='qualified_real_unit_controls',required_connections=[],authority=dict(request=item('request.json'),approval=item('approval.json')),**recipe)
            save('profile.json',p)
            result=execute(root/'profile.json',root,root/'out')
            self.assertEqual(result,execute(root/'profile.json',root,root/'out',resume=True))
            self.assertTrue(result['generation']['component_drainage_pass']);self.assertFalse(result['scientific_acceptance'])
            self.assertEqual(result['status'],'COMPUTED_HELD_MORPHOLOGY')
            self.assertFalse(result['all_reference_ranges_met'])
            self.assertFalse(result['morphology_gate']['passed'])
            self.assertEqual(set(result['reference_comparisons']),
                {'slope_p50_deg','slope_p90_deg','relief_1km_mw_m','structure_hurst'})
            self.assertTrue(all(not row['inside'] and row['reason']=='outside_reference_range'
                for row in result['reference_comparisons'].values()))
            self.assertEqual(result['reference_comparisons'],result['morphology_gate']['comparisons'])
            self.assertEqual(result,json.loads((root/'out/REPORT.json').read_text()))
            commit=json.loads((root/'out/journal/commit-000001.json').read_text())
            blob=root/'out/journal'/commit['blob']['path']
            with np.load(blob,allow_pickle=False) as fields:
                self.assertEqual(len(fields.files),22)
                self.assertEqual(raw_oracle(fields['height_m'],o),z.size)
                np.testing.assert_array_equal(fields['height_m'][a|c],z[a|c])
            # Existing approval of root-first selection cannot release L2.
            old_recipe=dict(recipe,connectivity=dict(recipe['connectivity'],method='bounded_witness'))
            save('old_request.json',dict(request,recipe=old_recipe))
            save('old_approval.json',dict(approval,request=item('old_request.json')))
            unauthorized=dict(p,authority=dict(request=item('old_request.json'),approval=item('old_approval.json')))
            with self.assertRaisesRegex(ContractError,'Changed approved recipe'):
                validate_real_authority(unauthorized,root)
            for rel in ('v3_new_world/modeling/scripts/l3_plains_stage_v145.py','ChatGPT/world_model/drainage_contracts.py'):
                path=root/rel;original=path.read_bytes();path.write_bytes(original+b' changed')
                for dest,resume in ((root/'changed',False),(root/'out',True)):
                    with self.assertRaisesRegex(ContractError,'Changed component code'):
                        execute(root/'profile.json',root,dest,resume=resume)
                self.assertFalse((root/'changed').exists());path.write_bytes(original)
            self.assertEqual(sha(blob),commit['blob']['sha256'])


if __name__=='__main__':unittest.main()
