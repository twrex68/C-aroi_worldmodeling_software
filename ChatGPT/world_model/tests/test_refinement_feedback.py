"""Physical response, dependency custody and recovery of the opt-in 50 m step."""
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np
import cearoi_erosion_v7 as prior
import cearoi_erosion_v8 as erosion
import cearoi_hydro_v3 as hydro
from world_model import refinement_feedback as feedback
from world_model.contracts import ContractError
from world_model.safe_io import file_identity
from world_model.gedi_calibration import shot_membership

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / 'v3_new_world/modeling/scripts'


def build_case(folder):
    folder = Path(folder)
    y, x = np.indices((7, 9))
    z = (200.-2*y-.2*x).astype(np.float32)
    protect = np.zeros(z.shape, bool); protect[[0, -1], :] = True; protect[:, [0, -1]] = True
    outlets = np.zeros(z.shape, bool); outlets[-1, :] = True; outlets[:, -1] = True
    np.savez(folder/'terrain.npz', height_m=z, authored_fixed=protect, outlets=outlets)
    p = np.full((z.size, 16), 200.); t = np.full_like(p, 15.); ra = np.full_like(p, 250.)
    annual = p.sum(axis=1)*360/620
    np.savez(folder/'climate.npz', precip_mm_phase=p, temperature_c=t, toa_w_m2=ra, precip_mm_360d=annual)
    hp = dict(n_years=12, phase_d=38.75, tau_gl_d=620., alpha=1.26)
    runoff = hydro.bucket(p, t, ra, annual, z.ravel().astype(float), np.zeros(z.size, bool), **hp)[0]
    np.savez(folder/'hydrology.npz', runoff_mm_phase=runoff)
    inputs = {k:dict(path=(folder/(k+'.npz')).relative_to(ROOT).as_posix(), **file_identity(folder/(k+'.npz')))
              for k in ('terrain', 'climate', 'hydrology')}
    ep = dict(erosion.DEFAULT_PARAMS); ep.update(K=.001, dt=1000., n_steps=2, D=0., Kc=0., dep_frac=0.)
    profile = dict(schema='terrain-feedback-slice-v1', world_id='fixture', generation_id='g1', parent_generation_id='g0',
        production_authorized=False, inputs=inputs, code={p:file_identity(ROOT/p)['sha256'] for p in feedback.CODE_PATHS},
        grid=dict(spacing_m=50, shape=list(z.shape), crs='LOCAL_METRIC_FIXTURE', origin_xy=[0., 350.],
                  height_datum='manufactured metres', climate_effective_spacing_m=10000),
        lineage=dict(climate_terrain_sha256=inputs['terrain']['sha256'], hydrology_terrain_sha256=inputs['terrain']['sha256'],
            hydrology_climate_sha256=inputs['climate']['sha256'], authored_controls_sha256=feedback.control_identity(protect, outlets, [])),
        hydrology_parameters=hp, erosion_parameters=ep, reference_runoff_mm=1000., required_connections=[], seed=0)
    path = folder/'profile.json'; path.write_text(json.dumps(profile), encoding='utf-8')
    return path, profile, z, protect, outlets


class FeedbackTests(unittest.TestCase):
    def setUp(self):
        (ROOT/'ChatGPT/world_model/evidence').mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=ROOT/'ChatGPT/world_model/evidence')
        self.folder = Path(self.temp.name)
        self.path, self.profile, self.z, self.protect, self.outlets = build_case(self.folder)
        self.geom = {k:np.full(self.z.shape,v) for k,v in dict(gyy=.05,gxy=0.,gyx=0.,gxx=.05,area_km2=.0025).items()}

    def tearDown(self):
        self.temp.cleanup()

    def evolve(self, module=erosion, **kw):
        return module.erode(self.z, geom=self.geom, protect=self.protect, outlets=self.outlets,
            params=self.profile['erosion_parameters'], routing='dinf', **kw)

    def test_absent_and_uniform_forcing_reproduce_prior_terrain_exactly(self):
        old, _ = self.evolve(prior)
        absent, _ = self.evolve()
        uniform, report = self.evolve(runoff_mm=np.full(self.z.shape, 1000.), reference_runoff_mm=1000.)
        np.testing.assert_array_equal(old, absent)
        np.testing.assert_array_equal(old, uniform)
        self.assertTrue(all(abs(s['balance_err']) <= .001 for s in report['steps']))

    def test_wet_dry_response_protection_and_real_area_volume(self):
        # Make the independently measured volume large relative to v7's
        # inherited 0.001 m km2 reporting precision. Fixture coefficient only.
        self.profile['erosion_parameters']['K'] = 1.
        dry, _ = self.evolve(runoff_mm=np.zeros(self.z.shape), reference_runoff_mm=1000.)
        wet, report = self.evolve(runoff_mm=np.full(self.z.shape, 4000.), reference_runoff_mm=1000.)
        normal, _ = self.evolve(runoff_mm=np.full(self.z.shape, 1000.), reference_runoff_mm=1000.)
        np.testing.assert_array_equal(dry, self.z)
        np.testing.assert_array_equal(wet[self.protect], self.z[self.protect])
        self.assertGreater(float((self.z-wet).sum()), float((self.z-normal).sum()))
        true_volume = float((self.z.astype(float)-wet).sum())*.0025
        self.assertGreater(true_volume, .01)
        self.assertAlmostEqual(true_volume, sum(s['eroded_m_km2'] for s in report['steps']), delta=.0011)

    def test_invalid_runoff_and_changed_threshold_semantics_refused(self):
        for field, ref, kw in [(np.full(self.z.shape,np.nan),1.,{}),(-np.ones(self.z.shape),1.,{}),
                              (np.ones(self.z.shape),0.,{}),(np.ones((2,2)),1.,{}),
                              (np.ones(self.z.shape),1.,dict(acc_crit_km2=.01))]:
            with self.subTest(ref=ref,kw=kw), self.assertRaises(ValueError):
                self.evolve(runoff_mm=field,reference_runoff_mm=ref,**kw)

    def test_full_step_retains_parent_and_invalidates_dependent_products(self):
        before = file_identity(self.folder/'terrain.npz')
        result = feedback.execute(self.path, ROOT, self.folder/'out')
        self.assertEqual(before,file_identity(self.folder/'terrain.npz'))
        self.assertTrue(result['state']['terrain_changed'])
        self.assertFalse(result['state']['climate_current'])
        self.assertFalse(result['state']['hydrology_current'])
        self.assertFalse(result['state']['cycle_complete'])
        self.assertEqual(result['state']['required_recomputation'],['climate','hydrology','joins','district_morphology','gis_export'])
        with np.load(self.folder/'out/journal'/result['blob']['path']) as saved:
            np.testing.assert_array_equal(saved['height_m'][self.protect], self.z[self.protect])
            for key in ('receiver1','receiver2'):
                r=saved[key].ravel(); active=r>=0
                self.assertTrue(np.all(saved['height_m'].ravel()[active]>saved['height_m'].ravel()[r[active]]))
        self.assertEqual(result,feedback.execute(self.path,ROOT,self.folder/'out',resume=True))
        with self.assertRaises(ContractError):feedback.execute(self.path,ROOT,self.folder/'out')

    def test_stale_inputs_controls_code_and_runoff_refused(self):
        for mutation in ('lineage','controls','code','runoff'):
            p=copy.deepcopy(self.profile)
            if mutation=='lineage':p['lineage']['hydrology_terrain_sha256']='0'*64
            if mutation=='controls':p['lineage']['authored_controls_sha256']='0'*64
            if mutation=='code':p['code'][feedback.CODE_PATHS[0]]='0'*64
            if mutation=='runoff':
                np.savez(self.folder/'bad_water.npz',runoff_mm_phase=np.zeros((self.z.size,16)))
                p['inputs']['hydrology']=dict(path=(self.folder/'bad_water.npz').relative_to(ROOT).as_posix(),**file_identity(self.folder/'bad_water.npz'))
            self.path.write_text(json.dumps(p),encoding='utf-8')
            with self.subTest(mutation=mutation),self.assertRaises(ContractError):feedback.execute(self.path,ROOT,self.folder/'out')

    def test_interrupted_publication_resumes_and_live_writer_is_refused(self):
        code = ('import os,sys; from world_model.refinement_feedback import execute; '
                'execute(sys.argv[1],sys.argv[2],sys.argv[3], '
                'on_phase=lambda phase: os._exit(71) if phase=="blob_published" else None)')
        stopped = subprocess.run([sys.executable, '-B', '-c', code, str(self.path), str(ROOT),
                                  str(self.folder/'out')], capture_output=True, text=True, timeout=90)
        self.assertEqual(stopped.returncode,71,stopped.stderr)
        with self.assertRaises(ContractError):feedback.execute(self.path,ROOT,self.folder/'out')
        recovered=feedback.execute(self.path,ROOT,self.folder/'out',resume=True)
        fresh=feedback.execute(self.path,ROOT,self.folder/'fresh')
        self.assertEqual(recovered,fresh)
        with feedback._writer_lock(self.folder/'out/feedback.lock'):
            with self.assertRaises(OSError):feedback.execute(self.path,ROOT,self.folder/'out',resume=True)

    def test_spacing_scope_and_output_overlap_are_refused(self):
        for spacing in (0,51,True):
            p=copy.deepcopy(self.profile);p['grid']['spacing_m']=spacing
            self.path.write_text(json.dumps(p),encoding='utf-8')
            with self.assertRaises(ContractError):feedback.execute(self.path,ROOT,self.folder/'out')
        self.path.write_text(json.dumps(self.profile),encoding='utf-8')
        with self.assertRaises(ContractError):feedback.execute(self.path,ROOT,self.folder)

    def test_runner_route_matches_direct_and_old_functions_are_unchanged(self):
        old=ast.parse((SCRIPTS/'c1_s12_medium_chain_v62.py').read_text(encoding='utf-8'))
        new=ast.parse((SCRIPTS/'c1_s12_medium_chain_v63.py').read_text(encoding='utf-8'))
        fn=lambda tree:{n.name:ast.dump(n) for n in tree.body if isinstance(n,ast.FunctionDef)}
        a,b=fn(old),fn(new)
        self.assertTrue(all(b[k]==v for k,v in a.items()))
        direct=feedback.execute(self.path,ROOT,self.folder/'direct')
        cmd=[sys.executable,'-B',str(SCRIPTS/'c1_s12_medium_chain_v63.py')]
        result=subprocess.run(cmd+['--refinement-feedback',str(self.path),'--out',str(self.folder/'chain')],capture_output=True,text=True,timeout=90)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        chained=json.loads((self.folder/'chain/journal/commit-000001.json').read_text(encoding='utf-8'))
        self.assertEqual(chained,direct)
        held=subprocess.run(cmd+['lp','tag','work'],capture_output=True,text=True,timeout=60)
        self.assertNotEqual(held.returncode,0)
        self.assertIn('EARTH_WORKFLOW_HOLD',held.stdout+held.stderr)


class ShotIdentityTests(unittest.TestCase):
    def test_high_integer_ids_do_not_alias_through_float_promotion(self):
        base=171190500100157524
        ids=np.array([base,base+1,base+2,base+32,2**63+1],dtype=np.uint64)
        selected=[base+1,2**63+1]
        expected=np.array([int(v) in set(selected) for v in ids])
        np.testing.assert_array_equal(shot_membership(ids,selected),expected)
        np.testing.assert_array_equal(shot_membership(ids,[]),np.zeros(len(ids),bool))
        for bad in ([float(base)],[-1],[True],[2**64]):
            with self.assertRaises(ValueError):shot_membership(ids,bad)
