"""Requested-path scope, stored publication, custody and full-size refusal."""
from pathlib import Path
import hashlib,io,json,tempfile,unittest,zipfile
from unittest.mock import patch
import numpy as np
import l3_plains_stage_v143 as prior
import l3_plains_stage_v144 as scoped
from world_model.contracts import ContractError
from world_model.district_carver import REAL_BOUNDED_CODE_PATHS, bounded_stage_budget, execute, validate_real_authority
from world_model.drainage_contracts import project_requested
from world_model.tests.test_district_carver import fixture,report
from world_model.tests.test_inland_execution import scope_for
from world_model.tests.test_metric_carver import frame
from world_model.tests.test_witness_construction import TARGETS,CONSTRUCTION,raw_oracle


class ScopedRequestedExecutionTests(unittest.TestCase):
    def test_storage_budget_and_numeric_scope_refusals(self):
        self.assertEqual(bounded_stage_budget([4179,2839]),
            dict(raw_stage_bytes=1186418100,journal_blob_cap_bytes=1186483636))
        for shape in ([True,3],[0,4],[3.0,4],[5000,5000],[3]):
            with self.assertRaises(ContractError):bounded_stage_budget(shape)
        z,a,c,o=fixture(41);f=frame(z.shape);_,g=prior.district_latlon_geometry(f,z.shape)
        for limit in (True,0,z.size-1,11864182):
            with self.assertRaisesRegex(ContractError,'cell limit'):
                project_requested(z,z,a|c,o,g,down_m=0.,up_m=0.,minimum_grade=.005,cell_limit=limit)

    def test_explicit_scope_reaches_final_witness_validation(self):
        # Just above the ordinary guard, including the public projection's
        # final witness validation, not only its internal flood kernel.
        h,w=513,512
        z=np.broadcast_to((100.+.5*(h-1-np.arange(h)))[:,None],(h,w)).astype(np.float32)
        fixed=np.ones(z.shape,bool);fixed[1:-1,1:-1]=False
        ports=np.zeros(z.shape,bool);ports[-1,:]=True
        geometry={k:np.full(z.shape,v) for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=.031).items()}
        args=dict(down_m=0.,up_m=0.,minimum_grade=.005)
        with self.assertRaisesRegex(ContractError,'cell limit'):
            project_requested(z,z,fixed,ports,geometry,**args)
        result,lo,hi,receiver,drop,_=project_requested(z,z,fixed,ports,geometry,cell_limit=z.size,**args)
        for field in (result,lo,hi):np.testing.assert_array_equal(field,z)
        np.testing.assert_array_equal(receiver<0,ports.ravel())
        ids=np.flatnonzero(receiver>=0);targets=receiver[ids]
        dy=targets//w-ids//w;dx=targets%w-ids%w
        self.assertTrue(np.all(np.maximum(abs(dy),abs(dx))==1))
        length=np.hypot(dy*50.,dx*31.);fall=z.ravel()[ids].astype(float)-z.ravel()[targets]
        np.testing.assert_allclose(drop[ids],np.minimum(.005*length,.5*fall),rtol=1e-14)
        self.assertTrue(np.all(fall>=drop[ids]) and np.all(drop[ids]>0))
        # Strict descent plus only ports as terminals proves every cell drains.

    def test_complete_constructor_above_default_size(self):
        z,a,c,o=fixture(513);a[:]=False;a[256,256]=True
        f=frame(z.shape);scope=scope_for(f)
        kwargs=dict(seed=9,taper_m=250.,enabled=True,metric_frame=f,construction=CONSTRUCTION)
        with self.assertRaises(ValueError):
            scoped.carve_reference_district_feasible(z,a,c,o,TARGETS,**kwargs)
        result,stages,meta=scoped.carve_reference_district_feasible(z,a,c,o,TARGETS,execution_scope=scope,**kwargs)
        np.testing.assert_array_equal(result[a|c],z[a|c])
        self.assertTrue(np.all(abs(stages['initial_m'].astype(float)-z)<=CONSTRUCTION['max_initial_adjustment_m']))
        self.assertTrue(np.all(result<=stages['initial_m']))
        self.assertTrue(np.all(stages['initial_m'].astype(float)-result<=CONSTRUCTION['max_cut_m']))
        receiver=stages['receiver'].ravel();edge=receiver>=0
        np.testing.assert_array_equal(~edge,o.ravel())
        self.assertTrue(np.all(result.ravel()[edge]>result.ravel()[receiver[edge]]))
        self.assertTrue(meta['component_drainage_pass'])
        self.assertFalse(stages['conditioning_delta_m'].any())

    def test_scoped_constructor_preserves_accepted_algorithm(self):
        z,a,c,o=fixture(121);f=frame(z.shape);scope=scope_for(f)
        kwargs=dict(seed=9,taper_m=250.,enabled=True,metric_frame=f,construction=CONSTRUCTION)
        expected,stages,meta=prior.carve_reference_district_feasible(z,a,c,o,TARGETS,**kwargs)
        result,actual,other=scoped.carve_reference_district_feasible(z,a,c,o,TARGETS,execution_scope=scope,**kwargs)
        np.testing.assert_array_equal(result,expected);self.assertEqual(meta,other)
        self.assertEqual(set(stages),set(actual))
        for name in stages:np.testing.assert_array_equal(stages[name],actual[name])
        self.assertEqual(raw_oracle(result,o),z.size)
        for bad in (dict(scope,main_shape=[121,122]),dict(scope,chart_shape=[5000,5000])):
            with self.assertRaises(ValueError):
                scoped.carve_reference_district_feasible(z,a,c,o,TARGETS,execution_scope=bad,**kwargs)

    def test_real_v2_stored_fields_resume_custody_and_full_size_hold(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
            item=lambda rel:dict(path=rel,sha256=sha(root/rel))
            save=lambda rel,data:(root/rel).write_text(json.dumps(data))
            helper_rel='v3_new_world/modeling/scripts/l3_plains_stage_v141.py'
            for rel in set(REAL_BOUNDED_CODE_PATHS)|{helper_rel}:
                path=root/rel;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('fixture identity')
            z,a,c,o=fixture(121);f=frame(z.shape);scope=scope_for(f)
            np.savez(root/'terrain.npz',height_m=z,authored_fixed=a,context_fixed=c,outlets=o)
            np.savez(root/'support.npz',baseline_m=z)
            np.savez(root/'controls.npz',authored_fixed=a,context_fixed=c,outlets=o)
            measurements=report()
            for source in measurements['sources'].values():source['conditioning_ranges']['relief_1km_mw_m']['observed_range']=[4.,5.]
            measurements.update(code=[],manifest=item(REAL_BOUNDED_CODE_PATHS[0]),profile=item(REAL_BOUNDED_CODE_PATHS[1]))
            save('measure.json',measurements);save('verify.json',dict(passed=True,report_sha256=sha(root/'measure.json')))
            save('interface.json',dict(metric_frame=f,raw_interface_complete=True,boundary_receiver_dependencies_fixed=True,
                inputs=dict(support=item('support.npz')),unavailable_author_fields=[]))
            save('interface_verify.json',dict(passed=True,profile_sha256=sha(root/'interface.json'),controls_sha256=sha(root/'controls.npz')))
            recipe=dict(seed=9,context_taper_m=250.,connectivity=dict(method='bounded_witness',**CONSTRUCTION))
            request=dict(schema='bounded-full-run-proposal-v2',metric_frame=f,profile=item('interface.json'),controls=item('controls.npz'),
                interface_verification=item('interface_verify.json'),scalar_measurements=item('measure.json'),measurement_verification=item('verify.json'),
                recipe=recipe,main_cells=z.size,chart_cells=int(np.prod(scope['chart_shape'])),chart_shape=scope['chart_shape'],
                raw_stage_bytes=100*z.size,journal_blob_cap_bytes=100*z.size+65536)
            save('request.json',request)
            approval=dict(schema='inland-50m-author-approval-v1',execution_authorized=True,added_terrain_attempts=1,request=item('request.json'))
            save('approval.json',approval)
            p=dict(schema='district-carver-real-unit-v2',generation_id='temporary-scoped-path-test',world_id='cearoi',
                inputs=dict(terrain=item('terrain.npz'),measurements=item('measure.json'),verification=item('verify.json')),
                code={rel:sha(root/rel) for rel in REAL_BOUNDED_CODE_PATHS},spacing_m=50.,height_datum='fixture',metric_frame=f,
                control_role='qualified_real_unit_controls',required_connections=[],authority=dict(request=item('request.json'),approval=item('approval.json')),**recipe)
            save('profile.json',p)
            with patch.object(scoped,'repair_district_connectivity',side_effect=AssertionError('post-hoc repair must not run')):
                result=execute(root/'profile.json',root,root/'out')
            self.assertEqual(result,execute(root/'profile.json',root,root/'out',resume=True))
            self.assertTrue(result['generation']['component_drainage_pass']);self.assertFalse(result['scientific_acceptance'])
            commit=json.loads((root/'out/journal/commit-000001.json').read_text())
            blob=root/'out/journal'/commit['blob']['path']
            with zipfile.ZipFile(blob) as archive:
                self.assertEqual(len(archive.infolist()),22)
                self.assertTrue(all(v.compress_type==zipfile.ZIP_STORED for v in archive.infolist()))
            with np.load(blob,allow_pickle=False) as fields:
                self.assertEqual(sum(fields[k].nbytes for k in fields.files),100*z.size)
                self.assertEqual(raw_oracle(fields['height_m'],o),z.size)
                np.testing.assert_array_equal(fields['height_m'][a|c],z[a|c])
                np.testing.assert_array_equal(fields['conditioning_delta_m'],np.zeros(z.shape))
                for key in ('initial_witness_receiver','initial_witness_drop_m','witness_receiver','witness_drop_m'):
                    self.assertIn(key,fields.files)
            self.assertLessEqual(blob.stat().st_size,request['journal_blob_cap_bytes'])
            # Called geometry must stay bound for fresh execution and resume.
            helper=root/helper_rel;original=helper.read_bytes()
            helper.write_bytes(original+b' changed')
            with patch.object(scoped,'carve_reference_district_feasible',side_effect=AssertionError('changed helper reached constructor')):
                for dest,resume in ((root/'changed_helper',False),(root/'out',True)):
                    with self.assertRaisesRegex(ContractError,'Changed component code: '+helper_rel):
                        execute(root/'profile.json',root,dest,resume=resume)
            self.assertFalse((root/'changed_helper').exists())
            self.assertEqual(hashlib.sha256(blob.read_bytes()).hexdigest(),commit['blob']['sha256'])
            helper.write_bytes(original)
            save('bad_request.json',dict(request,raw_stage_bytes=68*z.size,journal_blob_cap_bytes=1024**3))
            save('bad_approval.json',dict(approval,request=item('bad_request.json')))
            save('bad_profile.json',dict(p,authority=dict(request=item('bad_request.json'),approval=item('bad_approval.json'))))
            with self.assertRaisesRegex(ContractError,'retained-stage'):
                execute(root/'bad_profile.json',root,root/'bad')
            self.assertFalse((root/'bad').exists())
            # Real dimensions with newly bound headers still cannot bypass the
            # full-size hold. No large arrays or constructor are invoked.
            bigf=dict(f,H=4179,W=2839)
            save('big_interface.json',dict(json.loads((root/'interface.json').read_text()),metric_frame=bigf))
            save('big_verify.json',dict(passed=True,profile_sha256=sha(root/'big_interface.json'),controls_sha256=sha(root/'controls.npz')))
            big=dict(request,metric_frame=bigf,profile=item('big_interface.json'),interface_verification=item('big_verify.json'),
                main_cells=11864181,chart_cells=12306987,chart_shape=[4257,2891],**bounded_stage_budget([4179,2839]))
            save('big_request.json',big);save('big_approval.json',dict(approval,request=item('big_request.json')))
            save('big_profile.json',dict(p,metric_frame=bigf,authority=dict(request=item('big_request.json'),approval=item('big_approval.json'))))
            with patch.object(scoped,'carve_reference_district_feasible',side_effect=AssertionError('full constructor must not run')):
                with self.assertRaisesRegex(ContractError,'Full-size construction held'):
                    execute(root/'big_profile.json',root,root/'big')
            self.assertFalse((root/'big').exists())
            # Release validation is metadata-only: no large arrays/constructor.
            release=dict(real_unit_v2_only=True,main_cells=11864181,chart_cells=12306987,
                exact_author_approved_request_required=True,unchanged_default_component_max_cells=262144,
                unchanged_default_chart_max_cells=1048576,legacy_real_unit_v1_stays_held=True,
                full_lp_production_stays_held=True)
            released=dict(big,requested_guard_amendment=release,terrain=item('terrain.npz'),support=item('support.npz'))
            save('released_request.json',released)
            released_approval=dict(approval,request=item('released_request.json'),scope_release=release,
                full_suite_required_before_constructor=True)
            save('released_approval.json',released_approval)
            released_profile=dict(p,metric_frame=bigf,authority=dict(request=item('released_request.json'),approval=item('released_approval.json')))
            _,_,accepted=validate_real_authority(released_profile,root)
            self.assertEqual(accepted['main_shape'],[4179,2839])
            self.assertEqual(accepted['chart_shape'],[4257,2891])
            for bad in (None,dict(release,main_cells=11864180)):
                save('released_approval.json',dict(released_approval,scope_release=bad))
                changed=dict(released_profile,authority=dict(released_profile['authority'],approval=item('released_approval.json')))
                with self.assertRaisesRegex(ContractError,'Full-size construction held'):validate_real_authority(changed,root)
            save('released_approval.json',released_approval)
            for key,value in (('real_unit_v2_only',1),('main_cells',11864181.0),('unchanged_default_component_max_cells',999999)):
                bad_release=dict(release,**{key:value});bad_request=dict(released,requested_guard_amendment=bad_release)
                save('invalid_release_request.json',bad_request)
                save('invalid_release_approval.json',dict(released_approval,request=item('invalid_release_request.json'),scope_release=bad_release))
                changed=dict(released_profile,authority=dict(request=item('invalid_release_request.json'),approval=item('invalid_release_approval.json')))
                with self.assertRaisesRegex(ContractError,'scope release bounds'):validate_real_authority(changed,root)
            with self.assertRaisesRegex(ContractError,'recipe'):validate_real_authority(dict(released_profile,seed=10),root)
            with self.assertRaisesRegex(ContractError,'terrain/support'):
                validate_real_authority(dict(released_profile,inputs=dict(p['inputs'],terrain=item('support.npz'))),root)
            control_bytes=(root/'controls.npz').read_bytes();(root/'controls.npz').write_bytes(control_bytes+b'changed')
            with self.assertRaisesRegex(ContractError,'identity'):validate_real_authority(released_profile,root)
            (root/'controls.npz').write_bytes(control_bytes)
            request_bytes=(root/'released_request.json').read_bytes();(root/'released_request.json').write_bytes(request_bytes+b' ')
            with self.assertRaisesRegex(ContractError,'identity'):validate_real_authority(released_profile,root)
            (root/'released_request.json').write_bytes(request_bytes)
            approval['execution_authorized']=False;save('approval.json',approval)
            p['authority']['approval']=item('approval.json');save('profile.json',p)
            with self.assertRaisesRegex(ContractError,'authority'):execute(root/'profile.json',root,root/'denied')
            self.assertFalse((root/'denied').exists())
