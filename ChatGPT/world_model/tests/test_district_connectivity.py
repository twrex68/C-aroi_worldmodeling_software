"""Analytical barriers, fixed features and cut bounds for connectivity repair.
REUSE CHECK: existing manufactured carver controls and same production kernels.
Tests check physical outcomes, not the breacher's own success counters.
"""
import ast
from pathlib import Path
import unittest
import tempfile,json,hashlib
import numpy as np
import l3_plains_stage_v131 as P

def barrier():
    y,x=np.mgrid[:41,:41]
    z=(100.+.5*(40-y)+.1*np.abs(x-20)).astype(np.float32)
    z[28,3:38]+=8
    fixed=np.zeros(z.shape,bool);fixed[[0,-1],:]=True;fixed[:,[0,-1]]=True
    outlets=np.zeros(z.shape,bool);outlets[-1,:]=True
    return z,fixed,outlets

def run(z,f,o,**kwargs):
    return P.repair_district_connectivity(z,f,o,enabled=True,spacing_m=50.,
        max_cut_m=kwargs.get('max_cut_m',20.),max_breach_m=2000.,minimum_grade=.002,valley_slope_deg=8.)

class ConnectivityTests(unittest.TestCase):
    def test_retained_equal_edge_repairs_without_filling_and_preserves_defaults(self):
        import l3_drainage_integrity_v16 as old
        import l3_drainage_integrity_v17 as new
        z=np.full((5,9),40.,float);z[2,:]=[20.,19.,18.,17.,17.,16.,15.,14.,13.]
        fixed=np.ones(z.shape,bool);fixed[2,1:8]=False
        outlet=np.zeros(z.shape,bool);outlet[2,8]=True
        barriers=fixed.ravel()&~outlet.ravel();geo=np.array([1.,0,0,1,.05,.05,0,0,0,0,0])
        def run(module,adapt):
            field=z.copy();stats=module.hybrid_flood(field.ravel(),z.ravel(),outlet.ravel().astype(np.uint8),
                fixed.ravel().astype(np.uint8),(z-5).ravel(),*z.shape,geo,.005,5.,0.,2000.,
                np.empty(z.size,np.int32),np.empty(z.size,float),None,True,barriers,adapt,1e-6)
            return field.astype(np.float32),stats
        a,_=run(old,True);b,stats=run(new,True)
        self.assertEqual(a[2,3],a[2,4]);self.assertTrue(np.all(np.diff(b[2,:])<0))
        self.assertTrue(np.all(b<=z));np.testing.assert_array_equal(b[fixed],z[fixed])
        a,ra=run(old,False);b,rb=run(new,False)
        np.testing.assert_array_equal(a,b);self.assertEqual(ra,rb)

    def test_local_receiving_bound_is_local_and_preserves_positive_relief(self):
        import l3_plains_stage_v135 as local
        desired=np.array([-10.,-1.,0.,4.,-1000.]);room=np.array([10.,100.,2.,2.,1.])
        result=local.local_receiving_perturbation(desired,room)
        self.assertAlmostEqual(result[0],-6.321205588285577)
        self.assertTrue(np.all(result>=desired));self.assertTrue(np.all(result>=-room))
        np.testing.assert_array_equal(result[2:4],desired[2:4])
        changed=room.copy();changed[0]=.1
        second=local.local_receiving_perturbation(desired,changed)
        np.testing.assert_array_equal(second[1:],result[1:])
        self.assertGreater(second[0],result[0])
        with self.assertRaises(ValueError):local.local_receiving_perturbation(desired,room*0)

    def test_local_constructor_retains_positive_seed_relief_and_fixed_cells(self):
        import l3_plains_stage_v135 as local
        from world_model.tests.test_district_carver import fixture
        z,a,c,o=fixture(256)
        targets=dict(slope_p50_deg=2.312702573080104,slope_p90_deg=5.355552371153604,
            relief_1km_mw_m=30.131328581968866,structure_hurst=.5545592000666999)
        _,original,_=P.carve_reference_district(z,a,c,o,targets,taper_m=1000.,seed=20261112,enabled=True)
        _,stages,report=local.carve_reference_district_feasible(z,a,c,o,targets,taper_m=1000.,seed=20261112,enabled=True)
        positive=original['initial_m']>=z
        np.testing.assert_array_equal(stages['initial_m'][positive],original['initial_m'][positive])
        for key in ('initial_m','carved_m'):
            np.testing.assert_array_equal(stages[key][a|c],z[a|c])
            self.assertTrue(np.all(stages[key]>=stages['feasibility_floor_m']))
        self.assertEqual(report['amplitude_feasibility_scale'],1.)
        self.assertGreater(report['maximum_initial_upward_adjustment_m'],0.)
        self.assertGreater(report['retained_perturbation_rms_ratio'],.17548488526062916)
        old=ast.parse(Path(local.__file__).with_name('l3_plains_stage_v134.py').read_text(encoding='utf-8'))
        new=ast.parse(Path(local.__file__).read_text(encoding='utf-8'))
        before={n.name:ast.dump(n) for n in old.body if isinstance(n,ast.FunctionDef)}
        after={n.name:ast.dump(n) for n in new.body if isinstance(n,ast.FunctionDef)}
        self.assertTrue(all(after[k]==v for k,v in before.items() if k!='carve_reference_district_feasible'))

    def test_initialization_and_incisions_stay_above_receiving_envelope(self):
        import l3_plains_stage_v133 as feasible
        from world_model.tests.test_district_carver import fixture,TARGETS
        z,a,c,o=fixture(81)
        with self.assertRaisesRegex(ValueError,'headroom'):
            feasible.carve_reference_district_feasible(z,a,c,o,dict(TARGETS,relief_1km_mw_m=70.),taper_m=1000.,seed=4,enabled=True)
        z,a,c,o=fixture(256)
        targets=dict(slope_p50_deg=2.312702573080104,slope_p90_deg=5.355552371153604,
            relief_1km_mw_m=30.131328581968866,structure_hurst=.5545592000666999)
        old,old_stages,_=P.carve_reference_district(z,a,c,o,targets,taper_m=1000.,seed=20261112,enabled=True)
        _,stages,r=feasible.carve_reference_district_feasible(z,a,c,o,targets,taper_m=1000.,seed=20261112,enabled=True)
        self.assertLess(float(old_stages['carved_m'].min()),float(z[o].min()))
        self.assertLess(r['amplitude_feasibility_scale'],1.)
        for key in ('initial_m','carved_m'):
            self.assertTrue(np.all(stages[key]>=stages['feasibility_floor_m']))
            np.testing.assert_array_equal(stages[key][a|c],z[a|c])
        null,_,_=feasible.carve_reference_district_feasible(z)
        np.testing.assert_array_equal(null,z)

    def test_endpoint_grade_and_alternate_fixed_port_regression(self):
        import l3_plains_stage_v132 as repaired
        y,x=np.mgrid[:41,:41]
        z=(100.+.25*(40-y)+.1*np.abs(x-20)).astype(np.float32)
        z[20,12]=103.5
        f=np.zeros(z.shape,bool);f[[0,-1],:]=True;f[:,[0,-1]]=True;f[:,20]=True
        o=np.zeros(z.shape,bool);o[-1,:]=True
        params=dict(enabled=True,max_cut_m=20.,max_breach_m=2000.,minimum_grade=.005,valley_slope_deg=8.)
        before,_,old=P.repair_district_connectivity(z,f,o,**params)
        result,stages,new=repaired.repair_district_connectivity(z,f,o,**params)
        self.assertGreater(old['raw_interior_terminals'],0)
        self.assertEqual(new['raw_interior_terminals'],0)
        self.assertTrue(np.all(result<=z));np.testing.assert_array_equal(result[f],z[f])
        self.assertTrue(new['endpoint_adaptive_grade']);self.assertFalse(new['scientific_acceptance'])

    def test_hybrid_default_unchanged_and_barrier_never_modified(self):
        import l3_drainage_integrity_v14 as old
        import l3_drainage_integrity_v15 as new
        z,f,o=barrier();a=z.astype(float);b=a.copy();geo=np.array([1.,0,0,1,.05,.05,0,0,0,0,0])
        def args(field):return (field.ravel(),z.astype(float).ravel(),o.ravel().astype(np.uint8),f.ravel().astype(np.uint8),
            (z.astype(float)-20).ravel(),*z.shape,geo,.002,20.,0.,2000.,np.empty(z.size,np.int32),np.empty(z.size,float),None,True)
        ra=old.hybrid_flood(*args(a));rb=new.hybrid_flood(*args(b))
        np.testing.assert_array_equal(a,b);self.assertEqual(ra,rb)
        barriers=f.ravel()&~o.ravel();c=z.astype(float)
        new.hybrid_flood(*args(c),barriers,True,1e-5)
        np.testing.assert_array_equal(c.ravel()[barriers],z.ravel()[barriers])

    def test_shallow_editable_endpoint_does_not_hide_lower_continuation(self):
        import l3_drainage_integrity_v15 as old
        import l3_drainage_integrity_v16 as new
        z=np.full((5,41),30.,float)
        z[2,1:11]=np.arange(19.,9.,-1)
        z[2,11]=12.;z[2,12]=9.99999;z[2,13:]=np.linspace(9.,0.,28)
        fixed=np.ones(z.shape,bool);fixed[2,1:40]=False
        outlet=np.zeros(z.shape,bool);outlet[2,40]=True
        barriers=fixed.ravel()&~outlet.ravel()
        geo=np.array([1.,0,0,1,.05,.05,0,0,0,0,0])
        def run(module,adapt):
            field=z.copy()
            stats=module.hybrid_flood(field.ravel(),z.ravel(),outlet.ravel().astype(np.uint8),
                fixed.ravel().astype(np.uint8),(z-20).ravel(),*z.shape,geo,.005,20.,0.,2000.,
                np.empty(z.size,np.int32),np.empty(z.size,float),None,True,barriers,adapt,1e-6)
            return field,stats
        failed,_=run(old,True);corrected,stats=run(new,True)
        self.assertGreater(failed[2,11],failed[2,10])
        self.assertTrue(np.all(np.diff(corrected[2,1:])<0))
        self.assertEqual(stats[3],0);self.assertTrue(np.all(corrected<=z))
        np.testing.assert_array_equal(corrected[fixed],z[fixed])
        a,ra=run(old,False);b,rb=run(new,False)
        np.testing.assert_array_equal(a,b);self.assertEqual(ra,rb)

    def test_bound_adapter_repair_and_resume(self):
        from world_model.district_carver import CONNECTIVITY_CODE_PATHS,execute
        from world_model.tests.test_district_carver import fixture,report
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
            for rel in CONNECTIVITY_CODE_PATHS:
                f=root/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_text('fixture identity')
            z,a,c,o=fixture();np.savez(root/'terrain.npz',height_m=z,authored_fixed=a,context_fixed=c,outlets=o)
            item=lambda name:dict(path=name,sha256=sha(root/name))
            m=report();m.update(code=[],manifest=item(CONNECTIVITY_CODE_PATHS[0]),profile=item(CONNECTIVITY_CODE_PATHS[1]))
            (root/'measure.json').write_text(json.dumps(m))
            (root/'verify.json').write_text(json.dumps(dict(passed=True,report_sha256=sha(root/'measure.json'))))
            p=dict(schema='district-carver-component-v2',generation_id='fixture-repair',world_id='fixture',
                inputs=dict(terrain=item('terrain.npz'),measurements=item('measure.json'),verification=item('verify.json')),
                code={rel:sha(root/rel) for rel in CONNECTIVITY_CODE_PATHS},spacing_m=50.,height_datum='fixture',
                control_role='manufactured_component_fixture',seed=5,context_taper_m=250.,required_connections=[[40,80*81+40]],
                connectivity=dict(method='bounded_breach',max_cut_m=50.,max_breach_m=4000.,minimum_grade=.005,valley_slope_deg=2.))
            f=root/'profile.json';f.write_text(json.dumps(p));state=execute(f,root,root/'out')
            self.assertEqual(state,execute(f,root,root/'out',resume=True))
            self.assertTrue(state['generation']['connectivity_repair']['zero_fill_fallback'])
            self.assertEqual(state['generation']['maximum_conditioning_raise_m'],0.)
            self.assertIn('legacy_conditioning',state['generation']);self.assertFalse(state['scientific_acceptance'])

    def test_null_and_prior_functions_exact(self):
        src=np.array([[np.nan,-0.]],np.float32)
        result,stages,report=P.repair_district_connectivity(src)
        self.assertEqual(result.tobytes(),src.tobytes());self.assertFalse(stages)
        old=Path(P.__file__).with_name('l3_plains_stage_v130.py').read_text(encoding='utf-8')
        new=ast.parse(Path(P.__file__).read_text(encoding='utf-8'))
        self.assertEqual(ast.dump(ast.parse(old)),ast.dump(ast.Module(body=new.body[:-1],type_ignores=[])))
        import l3_plains_stage_v132 as endpoint
        null,_,_=endpoint.repair_district_connectivity(src)
        self.assertEqual(null.tobytes(),src.tobytes())
        successor=ast.parse(Path(endpoint.__file__).read_text(encoding='utf-8'))
        self.assertEqual(ast.dump(ast.Module(body=new.body[:-1],type_ignores=[])),
            ast.dump(ast.Module(body=successor.body[:-1],type_ignores=[])))

    def test_barrier_repaired_without_filling_or_moving_fixed_cells(self):
        z,f,o=barrier();original=z.copy();result,stages,r=run(z,f,o)
        np.testing.assert_array_equal(z,original);np.testing.assert_array_equal(result[f],z[f])
        self.assertTrue(np.all(result<=z));self.assertGreater(float(np.max(z-result)),0)
        self.assertLessEqual(float(np.max(z-result)),20.)
        rec=stages['receiver'].ravel();height=result.ravel();linked=rec>=0
        self.assertTrue(np.all(height[linked]>height[rec[linked]]))
        self.assertEqual(int(np.count_nonzero((rec<0)&~o.ravel())),0)
        # Every raw edge strictly descends; all terminals are declared outlets.
        self.assertTrue(r['component_drainage_pass']);self.assertFalse(r['scientific_acceptance'])
        np.testing.assert_array_equal(stages['conditioning_delta_m'],result.astype(float)-z)

    def test_locked_closed_pit_stays_a_failure(self):
        z,f,o=barrier();z[15,20]=50.;f[15,20]=True
        result,stages,r=run(z,f,o)
        self.assertEqual(result[15,20],50.);self.assertFalse(r['component_drainage_pass'])
        self.assertGreater(r['raw_interior_terminals'],0)
        self.assertTrue(np.all(result<=z));np.testing.assert_array_equal(result[f],z[f])

    def test_small_cut_budget_is_not_replaced_by_filling(self):
        z,f,o=barrier();result,_,r=run(z,f,o,max_cut_m=.1)
        self.assertTrue(np.all(result<=z));self.assertLessEqual(float(np.max(z-result)),.1)
        self.assertGreater(r['raw_interior_terminals'],0);self.assertFalse(r['component_drainage_pass'])

    def test_already_draining_plane_unchanged_and_reproducible(self):
        z,f,o=barrier();z[28,3:38]-=8
        a,_,_=run(z,f,o);b,_,_=run(z,f,o)
        np.testing.assert_array_equal(a,z);np.testing.assert_array_equal(a,b)

    def test_missing_controls_or_unrepresentable_grade_refused(self):
        z,f,o=barrier()
        for args in (dict(max_cut_m=None,minimum_grade=.002),dict(max_cut_m=20.,minimum_grade=1e-12)):
            with self.assertRaises(ValueError):
                P.repair_district_connectivity(z,f,o,enabled=True,max_breach_m=2000.,valley_slope_deg=8.,**args)

if __name__=='__main__':unittest.main()
