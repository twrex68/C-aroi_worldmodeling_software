"""Bounds, fixed-anchor continuation, metric units and adapter retention.

REUSE CHECK: extend the existing district fixture, metric frame and adapter
checkpoint patterns. The raw oracle walks D8 neighbors directly; it does not
call the producer's router, interval closure or selection implementation.
"""
import ast
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
import l3_plains_stage_v141 as old
import l3_plains_stage_v142 as new
from world_model.contracts import ContractError
from world_model.drainage_contracts import baseline_witness, project_witness
from world_model.district_carver import BOUNDED_CODE_PATHS, execute
from world_model.tests.test_district_carver import fixture, report
from world_model.tests.test_metric_carver import frame

TARGETS = dict(slope_p50_deg=2., slope_p90_deg=5., relief_1km_mw_m=5., structure_hurst=.6)
CONSTRUCTION = dict(max_initial_adjustment_m=8., max_cut_m=3., minimum_grade=.005)


def raw_oracle(z, ports):
    """Every strictly descending path must reach a declared port."""
    h, w = z.shape
    receiver = np.full(z.size, -1, int)
    for y in range(h):
        for x in range(w):
            if ports[y, x]:
                continue
            candidates = [(float(z[yy, xx]), yy*w+xx)
                for yy in range(max(0,y-1), min(h,y+2))
                for xx in range(max(0,x-1), min(w,x+2)) if z[yy,xx] < z[y,x]]
            if not candidates:
                raise AssertionError(('interior sink', y, x))
            receiver[y*w+x] = min(candidates)[1]
    # Ascending heights are an independent dependency order for reachability.
    reached = ports.ravel().copy()
    for node in np.argsort(z.ravel()):
        if receiver[node] >= 0:
            reached[node] = reached[receiver[node]]
    if not reached.all():
        raise AssertionError('Unaccounted path')
    return int(reached.sum())


class WitnessConstructionTests(unittest.TestCase):
    def test_branching_fixed_anchor_and_cut_caps(self):
        z, a, c, o = fixture(7)
        # Hold just one interior anchor, allowing its downstream neighbor to move.
        a[:] = False
        a[3,3] = True
        fixed = a|c
        geom = {k:np.full(z.shape,v) for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=.05).items()}
        r, order, drops, metadata = baseline_witness(z,fixed,o,geom,minimum_grade=.005)
        wish = z.astype(float)+2.*np.cos(np.arange(z.size).reshape(z.shape))
        wish[4,3] = z[3,3]+50.  # The old initialization could isolate this anchor.
        initial,lo,hi = project_witness(z,wish,fixed,o,r,order,drops,down_m=2.,up_m=2.)
        self.assertEqual(raw_oracle(initial,o),z.size)
        self.assertLess(initial[4,3],initial[3,3])
        np.testing.assert_array_equal(initial[fixed],z[fixed])
        self.assertTrue(np.all(abs(initial.astype(float)-z)<=2.))
        final,_,_ = project_witness(initial,initial-100.,fixed,o,r,order,drops,down_m=.3,up_m=0.)
        self.assertEqual(raw_oracle(final,o),z.size)
        self.assertTrue(np.all(final<=initial))
        self.assertTrue(np.all(initial.astype(float)-final<=.3))
        self.assertTrue(np.all((initial>=lo)&(initial<=hi)))
        self.assertEqual(metadata['metric_edge_units'],'metres')

    def test_metric_drop_units_and_local_grade(self):
        y,x=np.mgrid[:5,:5]
        z=(100.+(4-y)).astype(np.float32)
        fixed=np.ones(z.shape,bool);fixed[1:-1,1:-1]=False
        ports=np.zeros(z.shape,bool);ports[-1,:]=True
        geom={k:np.full(z.shape,v) for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=.025).items()}
        r,order,drops,meta=baseline_witness(z,fixed,ports,geom,minimum_grade=.005)
        np.testing.assert_allclose(drops[r>=0],.25,atol=1e-8)
        self.assertAlmostEqual(meta['minimum_witness_grade'],.005)
        z=(100.+(4-y)*.01).astype(np.float32)
        r,order,drops,meta=baseline_witness(z,fixed,ports,geom,minimum_grade=.005)
        self.assertEqual(meta['adaptive_edges'],20)
        np.testing.assert_array_equal(drops[r>=0],.5*(z.ravel()[r>=0].astype(float)-z.ravel()[r[r>=0]]))

    def test_invalid_forest_and_impossible_fixed_grade_refused(self):
        z,a,c,o=fixture(7);fixed=a|c
        geom={k:np.full(z.shape,v) for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=.05).items()}
        r,order,drops,_=baseline_witness(z,fixed,o,geom,minimum_grade=.005)
        for seq,d in ((np.zeros_like(order),drops),(order,np.full_like(drops,100.))):
            with self.assertRaises(ContractError):
                project_witness(z,z,fixed,o,r,seq,d,down_m=1.,up_m=1.)
        with self.assertRaisesRegex(ContractError,'budget'):
            project_witness(z,z,fixed,o,r,order,drops,down_m=-1.,up_m=0.)
        z[2,2]=-100.
        with self.assertRaisesRegex(ContractError,'forest'):
            baseline_witness(z,fixed,o,geom,minimum_grade=.005)

    def test_default_route_exact_and_new_component_hold(self):
        funcs=lambda mod:{n.name:ast.dump(n) for n in ast.parse(Path(mod.__file__).read_text()).body if isinstance(n,ast.FunctionDef)}
        before,after=funcs(old),funcs(new)
        self.assertTrue(all(after[k]==v for k,v in before.items() if k!='carve_reference_district_feasible'))
        z,a,c,o=fixture(81)
        expected,stages,report0=old.carve_reference_district_feasible(z,a,c,o,TARGETS,seed=9,enabled=True)
        actual,other,report1=new.carve_reference_district_feasible(z,a,c,o,TARGETS,seed=9,enabled=True)
        np.testing.assert_array_equal(actual,expected);self.assertEqual(report0,report1)
        for key in stages:np.testing.assert_array_equal(stages[key],other[key])
        null=np.array([[np.nan,-0.]],np.float32)
        self.assertEqual(new.carve_reference_district_feasible(null,construction={})[0].tobytes(),null.tobytes())
        with patch.object(new,'district_execution_limits',return_value=(262144,1048576)):
            with self.assertRaisesRegex(ValueError,'bounded component'):
                new.carve_reference_district_feasible(z,a,c,o,TARGETS,enabled=True,construction=CONSTRUCTION,execution_scope={})

    def test_metric_constructor_bounds_requested_stages_and_raw_drainage(self):
        z,a,c,o=fixture(121);fixed=a|c
        result,s,r=new.carve_reference_district_feasible(z,a,c,o,TARGETS,seed=9,taper_m=250.,
            enabled=True,metric_frame=frame(z.shape),construction=CONSTRUCTION)
        for field in (s['initial_m'],s['carved_m'],result):
            np.testing.assert_array_equal(field[fixed],z[fixed]);raw_oracle(field,o)
        self.assertTrue(np.all(abs(s['initial_m'].astype(float)-z)<=8.))
        self.assertTrue(np.all(result<=s['initial_m']))
        self.assertTrue(np.all(s['initial_m'].astype(float)-result<=3.))
        np.testing.assert_array_equal(result,s['carved_m'])
        np.testing.assert_array_equal(s['conditioning_delta_m'],np.zeros(z.shape))
        np.testing.assert_array_equal(s['cut_bound_adjustment_m'],result.astype(float)-s['requested_carved_m'])
        np.testing.assert_array_equal(s['initial_bound_adjustment_m'],s['initial_m'].astype(float)-z-s['requested_initial_delta_m'])
        self.assertGreater(r['retained_perturbation_rms_ratio'],0.)
        self.assertTrue(r['component_drainage_pass']);self.assertFalse(r['scientific_acceptance'])
        self.assertFalse(r['conditioning_applied']);self.assertFalse(r['witness_is_authored_geography'])

    def test_adapter_checkpoint_retains_requested_and_realized_stages(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
            item=lambda rel:dict(path=rel,sha256=sha(root/rel))
            save=lambda rel,data:(root/rel).write_text(json.dumps(data))
            for rel in BOUNDED_CODE_PATHS:
                p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('fixture identity')
            z,a,c,o=fixture(121)
            np.savez(root/'terrain.npz',height_m=z,authored_fixed=a,context_fixed=c,outlets=o)
            measurements=report()
            for source in measurements['sources'].values():source['conditioning_ranges']['relief_1km_mw_m']['observed_range']=[4.,5.]
            measurements.update(code=[],manifest=item(BOUNDED_CODE_PATHS[0]),profile=item(BOUNDED_CODE_PATHS[1]))
            save('measure.json',measurements);save('verify.json',dict(passed=True,report_sha256=sha(root/'measure.json')))
            p=dict(schema='district-carver-component-v3',generation_id='bounded-fixture',world_id='fixture',
                inputs=dict(terrain=item('terrain.npz'),measurements=item('measure.json'),verification=item('verify.json')),
                code={rel:sha(root/rel) for rel in BOUNDED_CODE_PATHS},spacing_m=50.,height_datum='fixture',
                metric_frame=frame(z.shape),control_role='manufactured_component_fixture',seed=9,context_taper_m=250.,required_connections=[],
                connectivity=dict(method='bounded_witness',**CONSTRUCTION))
            save('profile.json',p)
            # The old post-hoc repair must not run on this construction route.
            with patch.object(new,'repair_district_connectivity',side_effect=AssertionError('unexpected repair')):
                state=execute(root/'profile.json',root,root/'out')
            self.assertEqual(state,execute(root/'profile.json',root,root/'out',resume=True))
            commit=json.loads((root/'out/journal/commit-000001.json').read_text())
            with np.load(root/'out/journal'/commit['blob']['path']) as fields:
                self.assertIn('requested_carved_m',fields.files);self.assertIn('witness_drop_m',fields.files)
                self.assertIn('initial_witness_receiver',fields.files)
                self.assertIn('initial_witness_drop_m',fields.files)
                self.assertEqual(raw_oracle(fields['height_m'],o),z.size)
                np.testing.assert_array_equal(fields['height_m'][a|c],z[a|c])
            self.assertFalse(state['real_unit_generated']);self.assertFalse(state['scientific_acceptance'])
            p['control_role']='qualified_real_unit_controls';save('profile.json',p)
            with self.assertRaisesRegex(ContractError,'Real-unit'):
                execute(root/'profile.json',root,root/'refused')
            self.assertFalse((root/'refused').exists())
