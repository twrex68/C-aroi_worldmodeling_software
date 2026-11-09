"""Reusable production-kernel regressions; synthetic inputs are not GIS acceptance.

Independent oracles, null regressions, boundary partitions and interface tests
exercise the installed producers directly. No Earth arrays or external download.
"""
import io
from pathlib import Path
import tempfile
import unittest

import numpy as np
from scipy.optimize import brentq
import l3_plains_stage_v125 as previous
import l3_plains_stage_v126 as terrain
import l3_source_support_v26 as support
import cearoi_route_v4 as water
from world_model.checkpoint import CheckpointStore


class TerrainProductionTests(unittest.TestCase):
    def setUp(self):
        self.y, self.x = np.indices((7, 9))
        self.truth = 100. - 2.*self.y + .08*(self.x-4)**2 + .15*np.sin(self.y)
        self.base = self.truth + .3*np.sin(self.x*self.y)
        self.valid = np.ones(self.truth.shape, bool)
        self.held = np.zeros(self.truth.shape, bool); self.held[0, 0] = True

    def fit(self, base=None, **options):
        return terrain.join_earth_gradients(self.base if base is None else base, self.valid, self.held,
            np.diff(self.truth, axis=1), np.diff(self.truth, axis=0),
            np.ones((7,8)), np.ones((6,9)), **options)

    def test_null_and_absent_observation_behavior_are_bit_exact(self):
        old, old_report = previous.join_earth_gradients(self.base, self.valid, self.held,
            np.diff(self.truth, axis=1), np.diff(self.truth, axis=0), np.ones((7,8)), np.ones((6,9)))
        new, report = self.fit()
        zero, zero_report = self.fit(profile_guide_m=np.full((7,9), np.nan), profile_weight=np.zeros((7,9)))
        np.testing.assert_array_equal(new, old); np.testing.assert_array_equal(zero, old)
        self.assertEqual(report, old_report); self.assertEqual(zero_report, old_report)

    def test_soft_profile_matches_independent_dense_residual_problem(self):
        guide = self.truth + .2*np.cos(self.y); weights = np.zeros((7,9)); weights[:,4] = .7
        guide[0,0] += 12.; weights[0,0] = 1.
        result, _ = self.fit(profile_guide_m=guide, profile_weight=weights)
        ids = np.arange(63).reshape(7,9); rows, targets = [], []
        for a,b,g in ((ids[:,:-1],ids[:,1:],np.diff(self.truth,axis=1)), (ids[:-1],ids[1:],np.diff(self.truth,axis=0))):
            for p,q,value in zip(a.ravel(),b.ravel(),g.ravel()):
                row=np.zeros(63);row[p]=-1;row[q]=1;rows.append(row);targets.append(value)
        for p in np.flatnonzero(weights):
            row=np.zeros(63);row[p]=np.sqrt(weights.ravel()[p]);rows.append(row);targets.append(row[p]*guide.ravel()[p])
        matrix=np.array(rows);free=~self.held.ravel()
        rhs=np.array(targets)-matrix[:,~free]@self.base[self.held]
        exact=np.linalg.lstsq(matrix[:,free],rhs,rcond=None)[0]
        np.testing.assert_allclose(result.ravel()[free],exact,atol=1e-7,rtol=0)
        self.assertEqual(result[0,0],self.base[0,0])
        self.assertGreater(abs(result[3,4]-guide[3,4]),1e-6)

    def test_constant_datum_shift_preserves_relief(self):
        a,_=self.fit()
        self.truth+=137.;self.base+=137.
        b,_=self.fit()
        np.testing.assert_allclose(b-a,137.,atol=2e-7,rtol=0)

    def test_unknown_positive_weights_negative_weights_and_fast_bypass_refused(self):
        cases=[dict(profile_guide_m=self.truth),dict(profile_guide_m=self.truth,profile_weight=-np.ones((7,9))),
               dict(profile_guide_m=np.full((7,9),np.nan),profile_weight=np.ones((7,9))),
               dict(profile_guide_m=self.truth,profile_weight=np.ones((7,9)),rectangular_direct=True)]
        for options in cases:
            with self.subTest(options=list(options)),self.assertRaises(ValueError):self.fit(**options)
        self.valid[-1,-1]=False
        with self.assertRaises(ValueError):self.fit(profile_guide_m=self.truth,profile_weight=np.ones((7,9)))

    def test_fit_routing_and_checkpoint_readback_integration(self):
        # A manufactured25m slope goes through the real fitter, routing and
        # checkpoint reader. It proves their interface, not regional realism.
        self.truth=200.-self.y-.2*self.x;self.base=self.truth.copy()
        z,_=self.fit(profile_guide_m=self.truth,profile_weight=np.ones((7,9)))
        metric={k:np.full(z.shape,v) for k,v in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()}
        route=support.raw_drainage_transfer(z,self.valid,metric)
        r=route['receivers'].ravel();linked=np.flatnonzero(r>=0)
        self.assertTrue(np.all(z.ravel()[linked]>z.ravel()[r[linked]]))
        self.assertFalse(np.any(self.valid&~route['edge']&(route['receivers']<0)))
        payload=io.BytesIO();np.savez(payload,height_m=z,receivers=route['receivers'])
        with tempfile.TemporaryDirectory() as folder:
            store=CheckpointStore(Path(folder),'a'*64,max_blob_bytes=100000,max_entries=2)
            rec=store.commit(payload.getvalue(),{'spacing_m':25,'fixture':'manufactured_slope'})
            self.assertEqual(store.recover(),[rec])
            with np.load(Path(folder)/rec['blob']['path'],allow_pickle=False) as saved:
                np.testing.assert_array_equal(saved['height_m'],z)
                np.testing.assert_array_equal(saved['receivers'],route['receivers'])

    def test_shared_boundary_matches_whole_slope_fit(self):
        truth=100.-self.y-.3*self.x
        outputs=[]
        for sl in (slice(0,5),slice(4,9)):
            tile=truth[:,sl];held=np.zeros(tile.shape,bool);held[0,0]=True
            fitted,_=terrain.join_earth_gradients(tile,np.ones(tile.shape,bool),held,np.diff(tile,axis=1),np.diff(tile,axis=0),np.ones((7,4)),np.ones((6,5)))
            outputs.append(fitted)
        np.testing.assert_array_equal(outputs[0][:,-1],outputs[1][:,0])

    def test_nonintegrable_context_join_cannot_be_preserved_by_a_converged_fit(self):
        # Audit D1: incompatible edge targets force a compromise. Numerical
        # convergence cannot certify preservation of the source landforms.
        gx = np.diff(self.truth, axis=1); gy = np.diff(self.truth, axis=0)
        gx[2, 3] += 2.0
        circulation = gx[:-1] + gy[:, 1:] - gx[1:] - gy[:, :-1]
        self.assertAlmostEqual(np.max(abs(circulation)), 2.0)
        fitted, _ = terrain.join_earth_gradients(self.base, self.valid, self.held,
            gx, gy, np.ones(gx.shape), np.ones(gy.shape))
        fx, fy = np.diff(fitted, axis=1), np.diff(fitted, axis=0)
        np.testing.assert_allclose(fx[:-1] + fy[:, 1:] - fx[1:] - fy[:, :-1], 0., atol=1e-12)
        self.assertGreater(np.linalg.norm(fx-gx) + np.linalg.norm(fy-gy), .1)
        np.testing.assert_array_equal(fitted[self.held], self.base[self.held])

    def test_held_height_and_downhill_edge_do_not_preserve_terminal(self):
        # Audit D2: an editable receiver stays downhill, but loses to a steeper
        # fixed competitor. Exercise the real raw routing, not a graph mock.
        before = np.zeros((3, 3)); before[1] = [0., 10., 1.]
        valid = np.zeros((3, 3), bool); valid[1] = True
        after = before.copy(); after[1, 0] = 9.
        metric = {k: np.full(before.shape, v) for k, v in
                  dict(gyy=.025, gxy=0., gyx=0., gxx=.025).items()}
        old = support.raw_drainage_transfer(before, valid, metric)
        new = support.raw_drainage_transfer(after, valid, metric)
        self.assertEqual(after[1, 1], before[1, 1])
        self.assertGreater(after[1, 1], after[1, 0])
        self.assertEqual(old['terminals'][1, 1], 3)
        self.assertEqual(new['terminals'][1, 1], 5)

    def test_water_mass_and_independent_implicit_root(self):
        levels=np.array([0.,1.,2.,4.]);volumes=levels*1000
        values,_=water.qualify_transient_level_pool(levels,volumes,np.array([1800.]),np.array([1000.]),
            sill_m=1.,outlet_width_m=1.,coefficient_m05_per_s=1.7,initial_storage_m3=0.,substeps=1,connected_pool_verified=True)
        exact=brentq(lambda v:v+1000*1.7*max(v/1000-1,0)**1.5-1800,0,1800)
        self.assertAlmostEqual(values['storage_m3'][-1],exact,places=7)
        self.assertAlmostEqual(values['storage_m3'][-1]+values['outflow_m3'].sum(),1800,places=7)

    def test_unverified_pool_and_geometry_overrun_refused(self):
        kwargs=dict(sill_m=1.,outlet_width_m=1.,coefficient_m05_per_s=1.7,initial_storage_m3=0.,substeps=1)
        for verified,inflow in ((False,1.),(True,1e9)):
            with self.subTest(verified=verified),self.assertRaises(ValueError):
                water.qualify_transient_level_pool(np.array([0.,1.,2.]),np.array([0.,1000.,2000.]),np.array([inflow]),np.array([1.]),connected_pool_verified=verified,**kwargs)
