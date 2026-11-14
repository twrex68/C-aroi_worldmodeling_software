"""Scoped real-profile custody, publication and unchanged component defaults."""
from pathlib import Path
import ast,hashlib,json,tempfile,unittest,zipfile
from unittest.mock import patch
import numpy as np
import l3_plains_stage_v140 as old
import l3_plains_stage_v141 as new
from world_model.contracts import ContractError
from world_model.district_carver import REAL_CODE_PATHS,execute
from world_model.district_descriptors_v4 import generated_metric_summary as old_measure
from world_model.district_descriptors_v5 import generated_metric_summary
from world_model.tests.test_metric_carver import frame
from world_model.tests.test_district_carver import fixture,report

def scope_for(f):
    e,n,_=new.district_metric_chart(f);_,m=new.district_latlon_geometry(f,(f['H'],f['W']))
    pitch=float(min(np.min(np.hypot(m['gyy'],m['gxy'])),np.min(np.hypot(m['gyx'],m['gxx']))))*1000.
    return dict(metric_frame=f,main_shape=[f['H'],f['W']],chart_shape=[int(np.ceil((n.max()-n.min())/pitch+2))+3,int(np.ceil((e.max()-e.min())/pitch+2))+3])

class InlandExecutionTests(unittest.TestCase):
    def test_scope_refusals_and_default_custody(self):
        f=frame((121,121));scope=scope_for(f)
        self.assertEqual(new.district_execution_limits((121,121),f,None),(262144,1048576))
        self.assertEqual(new.district_execution_limits((121,121),f,scope),(14641,int(np.prod(scope['chart_shape']))))
        for bad in (dict(scope,main_shape=[121,122]),dict(scope,chart_shape=[5000,5000]),dict(scope,metric_frame=dict(f,lon_w=0))):
            with self.assertRaises(ValueError):new.district_execution_limits((121,121),f,bad)
        with self.assertRaisesRegex(ValueError,'cap'):new.district_metric_noise(dict(f,H=1000,W=1000),9,.6)
        with self.assertRaisesRegex(ValueError,'auxiliary'):
            new.district_metric_noise(f,9,.6,execution_scope=dict(scope,chart_shape=[scope['chart_shape'][0]+1,scope['chart_shape'][1]]))
        funcs=lambda mod:{n.name:ast.dump(n) for n in ast.parse(Path(mod.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
        a,b=funcs(old),funcs(new)
        self.assertTrue(all(b[k]==v for k,v in a.items() if k not in ('repair_district_connectivity','carve_reference_district_feasible','district_metric_noise')))
        z,af,cf,ports=fixture(121);targets=dict(slope_p50_deg=2.,slope_p90_deg=5.,relief_1km_mw_m=5.,structure_hurst=.6)
        first,stages,r=old.carve_reference_district_feasible(z,af,cf,ports,targets,metric_frame=f,seed=9,enabled=True)
        second,other,q=new.carve_reference_district_feasible(z,af,cf,ports,targets,metric_frame=f,seed=9,enabled=True,execution_scope=scope)
        np.testing.assert_array_equal(first,second);self.assertEqual(r,q)
        for key in stages:np.testing.assert_array_equal(stages[key],other[key])
        mask=new.district_control_distance(af,cf,f)>=250.
        self.assertEqual(old_measure(first,mask,f),generated_metric_summary(second,mask,f,execution_scope=scope))

    def test_authorized_adapter_stored_archive_resume_and_custody_refusals(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
            item=lambda rel:dict(path=rel,sha256=sha(root/rel))
            save=lambda rel,data:(root/rel).write_text(json.dumps(data))
            for rel in REAL_CODE_PATHS:
                path=root/rel;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('fixture identity')
            z,a,c,o=fixture(121);f=frame(z.shape);scope=scope_for(f)
            np.savez(root/'terrain.npz',height_m=z,authored_fixed=a,context_fixed=c,outlets=o)
            np.savez(root/'support.npz',baseline_m=z)
            np.savez(root/'controls.npz',authored_fixed=a,context_fixed=c,outlets=o)
            measurements=report()
            for source in measurements['sources'].values():source['conditioning_ranges']['relief_1km_mw_m']['observed_range']=[4.,5.]
            measurements.update(code=[],manifest=item(REAL_CODE_PATHS[0]),profile=item(REAL_CODE_PATHS[1]))
            save('measure.json',measurements);save('verify.json',dict(passed=True,report_sha256=sha(root/'measure.json')))
            save('interface.json',dict(metric_frame=f,raw_interface_complete=True,boundary_receiver_dependencies_fixed=True,
                inputs=dict(support=item('support.npz')),unavailable_author_fields=[]))
            save('interface_verify.json',dict(passed=True,profile_sha256=sha(root/'interface.json'),controls_sha256=sha(root/'controls.npz')))
            recipe=dict(seed=9,context_taper_m=250.,connectivity=dict(method='retained_precision_breach',max_cut_m=20.,max_breach_m=2000.,minimum_grade=.002,valley_slope_deg=8.))
            request=dict(schema='bounded-full-run-proposal-v1',metric_frame=f,profile=item('interface.json'),controls=item('controls.npz'),
                interface_verification=item('interface_verify.json'),scalar_measurements=item('measure.json'),measurement_verification=item('verify.json'),
                recipe=recipe,main_cells=z.size,chart_cells=int(np.prod(scope['chart_shape'])),chart_shape=scope['chart_shape'],journal_blob_cap_bytes=1024**3,raw_stage_bytes=68*z.size)
            save('request.json',request)
            approval=dict(schema='inland-50m-author-approval-v1',execution_authorized=True,added_terrain_attempts=1,request=item('request.json'))
            save('approval.json',approval)
            p=dict(schema='district-carver-real-unit-v1',generation_id='temporary-approved-profile-test',world_id='cearoi',
                inputs=dict(terrain=item('terrain.npz'),measurements=item('measure.json'),verification=item('verify.json')),
                code={rel:sha(root/rel) for rel in REAL_CODE_PATHS},spacing_m=50.,height_datum='fixture',metric_frame=f,
                control_role='qualified_real_unit_controls',required_connections=[],authority=dict(request=item('request.json'),approval=item('approval.json')),**recipe)
            save('profile.json',p);result=execute(root/'profile.json',root,root/'out')
            self.assertTrue(result['real_unit_generated']);self.assertFalse(result['scientific_acceptance'])
            self.assertFalse(result['real_unit_scope']['complete_sea_connection'])
            self.assertEqual(result,execute(root/'profile.json',root,root/'out',resume=True))
            record=json.loads((root/'out/journal/commit-000001.json').read_text());blob=root/'out/journal'/record['blob']['path']
            with zipfile.ZipFile(blob) as archive:self.assertTrue(all(x.compress_type==zipfile.ZIP_STORED for x in archive.infolist()))
            with np.load(blob,allow_pickle=False) as fields:
                self.assertEqual(len(fields.files),16);np.testing.assert_array_equal(fields['height_m'][a|c],z[a|c])
                stages={k:fields[k] for k in fields.files if k not in ('height_m','baseline_m',
                    'authored_fixed','context_fixed','outlets','measurement_mask')}
            # A deep editable pit is below the finite-cut path barrier. Neither
            # the repair nor a successful checkpoint may run after this guard.
            index=tuple(np.argwhere(~(a|c))[0])
            stages['carved_m'][index]=-10000.
            stages['feasibility_floor_m'][index]=-20000.
            with patch.object(new,'carve_reference_district_feasible',return_value=(z,stages,{})), \
                 patch.object(new,'repair_district_connectivity',side_effect=AssertionError('repair must not run')):
                with self.assertRaisesRegex(ContractError,'preflight failed'):
                    execute(root/'profile.json',root,root/'blocked')
                self.assertTrue((root/'blocked/REFUSED_STAGES.npz').is_file())
                refusal=json.loads((root/'blocked/REPAIR_REFUSAL.json').read_text())
                self.assertFalse(refusal['passed'])
                self.assertGreater(refusal['cut_infeasible_cells'],0)
                self.assertFalse(list((root/'blocked/journal').glob('commit-*')))
                with self.assertRaisesRegex(ContractError,'Refused generation'):
                    execute(root/'profile.json',root,root/'blocked',resume=True)
            # A newly bound large scope cannot bypass the scientific hold and
            # reach construction. Reuse tiny files; mock only geometry limits.
            large=dict(request,main_cells=11864181,chart_cells=12306987,raw_stage_bytes=68*11864181)
            save('large_request.json',large)
            save('large_approval.json',dict(approval,request=item('large_request.json')))
            save('large_profile.json',dict(p,authority=dict(request=item('large_request.json'),approval=item('large_approval.json'))))
            with patch.object(new,'district_execution_limits',side_effect=[(11864181,12306987),(262144,1048576)]), \
                 patch.object(new,'carve_reference_district_feasible',side_effect=AssertionError('constructor must not run')):
                with self.assertRaisesRegex(ContractError,'Full-size construction held'):
                    execute(root/'large_profile.json',root,root/'large')
                self.assertFalse((root/'large').exists())
            changed=z.copy();changed[0,0]+=1
            np.savez(root/'terrain.npz',height_m=changed,authored_fixed=a,context_fixed=c,outlets=o)
            p['inputs']['terrain']=item('terrain.npz');save('profile.json',p)
            with self.assertRaisesRegex(ContractError,'baseline'):execute(root/'profile.json',root,root/'changed')
            self.assertFalse((root/'changed').exists())
            approval['execution_authorized']=False;save('approval.json',approval);p['authority']['approval']=item('approval.json');save('profile.json',p)
            with self.assertRaisesRegex(ContractError,'authority'):execute(root/'profile.json',root,root/'refused')
            self.assertFalse((root/'refused').exists())
