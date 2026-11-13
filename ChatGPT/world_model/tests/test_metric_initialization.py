"""Independent physical-support oracles and legacy-route custody."""
import ast
from pathlib import Path
import math
import unittest
import tempfile,json,hashlib
import numpy as np
import cearoi_metric_v1 as M
import l3_plains_stage_v138 as old
import l3_plains_stage_v139 as new
from world_model.district_descriptors_v4 import generated_metric_summary
from world_model.tests.test_metric_carver import frame
from world_model.tests.test_district_carver import fixture


class MetricInitializationTests(unittest.TestCase):
    def test_metric_adapter_checkpoint_and_real_control_refusal(self):
        from world_model.district_carver import METRIC_CODE_PATHS,execute
        from world_model.tests.test_district_carver import report as reference_report
        from world_model.contracts import ContractError
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
            for rel in METRIC_CODE_PATHS:
                p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('fixture identity')
            z,a,c,o=fixture(121)
            np.savez(root/'terrain.npz',height_m=z,authored_fixed=a,context_fixed=c,outlets=o)
            item=lambda rel:dict(path=rel,sha256=sha(root/rel))
            measurements=reference_report()
            for source in measurements['sources'].values():
                source['conditioning_ranges']['relief_1km_mw_m']['observed_range']=[4.,5.]
            measurements.update(code=[],manifest=item(METRIC_CODE_PATHS[0]),profile=item(METRIC_CODE_PATHS[1]))
            (root/'measure.json').write_text(json.dumps(measurements))
            (root/'verify.json').write_text(json.dumps(dict(passed=True,report_sha256=sha(root/'measure.json'))))
            profile=dict(schema='district-carver-component-v3',generation_id='metric-fixture',world_id='fixture',
                inputs=dict(terrain=item('terrain.npz'),measurements=item('measure.json'),verification=item('verify.json')),
                code={rel:sha(root/rel) for rel in METRIC_CODE_PATHS},spacing_m=50.,height_datum='fixture',
                metric_frame=frame(z.shape),control_role='manufactured_component_fixture',seed=9,context_taper_m=250.,required_connections=[],
                connectivity=dict(method='retained_precision_breach',max_cut_m=20.,max_breach_m=2000.,minimum_grade=.002,valley_slope_deg=8.))
            p=root/'profile.json';p.write_text(json.dumps(profile));out=root/'out'
            state=execute(p,root,out)
            self.assertEqual(state,execute(p,root,out,resume=True))
            self.assertIn('physical_measurement_support',state)
            self.assertFalse(state['real_unit_generated']);self.assertFalse(state['scientific_acceptance'])
            profile['control_role']='qualified_real_unit_controls';p.write_text(json.dumps(profile))
            with self.assertRaisesRegex(ContractError,'Real-unit'):execute(p,root,root/'refused')
            self.assertFalse((root/'refused').exists())

    def test_inherited_functions_and_scalar_arrays_remain_exact(self):
        funcs=lambda module:{n.name:ast.dump(n) for n in ast.parse(Path(module.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
        before,after=funcs(old),funcs(new)
        self.assertTrue(all(after[k]==v for k,v in before.items() if k!='carve_reference_district_feasible'))
        z,a,c,o=fixture(81);targets=dict(slope_p50_deg=2.,slope_p90_deg=5.,relief_1km_mw_m=5.,structure_hurst=.6)
        result,stages,report=old.carve_reference_district_feasible(z,a,c,o,targets,seed=7,enabled=True)
        actual,other,summary=new.carve_reference_district_feasible(z,a,c,o,targets,seed=7,enabled=True)
        np.testing.assert_array_equal(result,actual);self.assertEqual(report,summary)
        for key in stages:np.testing.assert_array_equal(stages[key],other[key])
        null=np.array([[np.nan,-0.]],np.float32)
        self.assertEqual(new.carve_reference_district_feasible(null,metric_frame={})[0].tobytes(),null.tobytes())

    def test_physical_window_relief_on_plane_and_complete_support(self):
        f=frame((81,101));y,x=np.mgrid[:81,:101]
        z=10.+.02*y*49.;mask=np.ones(z.shape,bool)
        values,centres=new.district_metric_relief(z,mask,f)
        np.testing.assert_allclose(values,20.,atol=1e-12)
        mask[40,50]=False
        values,centres=new.district_metric_relief(z,mask,f)
        for cy,cx in centres:
            lat=f['lat_n']-(cy+.5)*f['dlat_deg'];dx=M.KM_PER_DEG*1000*f['dlon_deg']*math.cos(math.radians(lat))
            covers=(math.floor(cy-500/49)<=40<=math.ceil(cy+500/49)
                and math.floor(cx-500/dx)<=50<=math.ceil(cx+500/dx))
            self.assertFalse(covers)
        contaminated=z.copy();contaminated[~mask]=1e12
        other,other_centres=new.district_metric_relief(contaminated,mask,f)
        np.testing.assert_array_equal(values,other);np.testing.assert_array_equal(centres,other_centres)

    def test_chart_distortion_matches_spherical_distances_and_noise_is_deterministic(self):
        f=frame((81,101));east,north,report=new.district_metric_chart(f)
        g,_=new.district_latlon_geometry(f,(81,101))
        for a,b in (((0,0),(80,100)),((40,50),(40,100)),((20,30),(60,70))):
            la,lo=g.latlon(*a);lb,ln=g.latlon(*b)
            arc=float(M.gc_km(la,lo,lb,ln))*1000
            projected=math.hypot(east[a]-east[b],north[a]-north[b])
            self.assertGreaterEqual(projected/arc,report['minimum_radial_scale']-1e-9)
            self.assertLessEqual(projected/arc,1.+1e-9)
        one,r=new.district_metric_noise(f,8,.6);two,_=new.district_metric_noise(f,8,.6)
        np.testing.assert_array_equal(one,two);self.assertAlmostEqual(float(one.std()),1.)
        self.assertEqual(r['nominal_largest_lattice_m'],4000.)
        with self.assertRaisesRegex(ValueError,'cap'):
            new.district_metric_noise(dict(f,H=1000,W=1000),8,.6)

    def test_fast_context_distance_matches_brute_force(self):
        f=frame((41,41));a=np.zeros((41,41),bool);a[20,20]=True
        c=np.ones_like(a);c[3:-3,3:-3]=False
        result=new.district_control_distance(a,c,f);g,_=new.district_latlon_geometry(f,a.shape)
        yy,xx=np.nonzero(a|c);lat,lon=g.latlon(yy,xx)
        for y,x in ((4,4),(20,21),(10,15),(30,30)):
            la,lo=g.latlon(y,x)
            self.assertAlmostEqual(result[y,x],float(np.min(M.gc_km(la,lo,lat,lon)))*1000,delta=1e-7)
        self.assertTrue(np.all(result[a|c]<1e-7))

    def test_generated_metric_summary_has_exact_plane_slope_and_ignores_excluded_cells(self):
        f=frame((81,101));y,x=np.mgrid[:81,:101];z=10.+.02*y*49.;mask=np.ones(z.shape,bool)
        report=generated_metric_summary(z,mask,f);v=report['metrics']
        # The installed geometry stores vectors as float32. Bound its rounding
        # against the analytical real-valued plane, rather than demand float64.
        self.assertAlmostEqual(v['slope_p50_deg'],math.degrees(math.atan(.02)),delta=1e-6)
        self.assertAlmostEqual(v['relief_1km_mw_m'],20.,delta=2e-6)
        mask[40,50]=False
        z=5*np.sin(x/8.)+3*np.cos(y/9.)+.02*y*49.
        a=generated_metric_summary(z,mask,f);z[~mask]=np.nan
        b=generated_metric_summary(z,mask,f);self.assertEqual(a,b)
        self.assertFalse(a['scientific_acceptance']);self.assertFalse(a['source_qualification'])

    def test_metric_constructor_keeps_controls_and_local_receiving_floor(self):
        targets=dict(slope_p50_deg=2.,slope_p90_deg=5.,relief_1km_mw_m=5.,structure_hurst=.6)
        z,a,c,o=fixture(81);f=frame(z.shape)
        # The protected centre line splits this 25 m east-west grid into
        # less than 1 km of free support on either side. Refusal is required.
        with self.assertRaisesRegex(ValueError,'complete physical 1 km'):
            new.carve_reference_district_feasible(z,a,c,o,targets,seed=9,enabled=True,metric_frame=f)
        z,a,c,o=fixture(121);f=frame(z.shape)
        result,stages,report=new.carve_reference_district_feasible(z,a,c,o,targets,seed=9,enabled=True,metric_frame=f)
        for key in ('initial_m','carved_m'):
            np.testing.assert_array_equal(stages[key][a|c],z[a|c])
            self.assertTrue(np.all(stages[key]>=stages['feasibility_floor_m']))
        np.testing.assert_array_equal(result[a|c],z[a|c])
        self.assertFalse(report['scientific_acceptance']);self.assertEqual(report['physical_erosion_steps'],0)
        self.assertEqual(report['channel_width_units'],'metres')
        self.assertGreater(report['complete_relief_centres'],2)
        # Exercise the actual metric constructor -> cut-only repair -> existing
        # descriptor framework, without a saved candidate or profile release.
        final,repair_stages,repair=new.repair_district_connectivity(stages['carved_m'],a|c,o,
            enabled=True,metric_frame=f,floor_m=stages['feasibility_floor_m'],max_cut_m=20.,
            max_breach_m=2000.,minimum_grade=.002,valley_slope_deg=8.)
        np.testing.assert_array_equal(final[a|c],z[a|c])
        self.assertTrue(np.all(final<=stages['carved_m']))
        measure=new.district_control_distance(a,c,f)>=500.
        measured=generated_metric_summary(final,measure,f)
        self.assertGreater(measured['slope_cells'],0)
        self.assertFalse(measured['scientific_acceptance'])
        with self.assertRaises(ValueError):
            new.carve_reference_district_feasible(z,a,c,o,dict(targets,relief_1km_mw_m=1000.),seed=9,enabled=True,metric_frame=f)
