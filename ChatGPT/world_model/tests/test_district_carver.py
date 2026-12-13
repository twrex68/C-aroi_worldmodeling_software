"""Manufactured controls and independent invariants for the opt-in carver.
REUSE CHECK: existing contract fixtures and checkpoint test patterns; extend
their coverage to the current producer rather than add a test framework.
"""
import ast
import hashlib
import json
import tempfile
from pathlib import Path
import unittest
import subprocess
import sys
from unittest.mock import patch

import numpy as np
import l3_plains_stage_v130 as plains
from world_model.district_carver import CODE_PATHS, condition_targets, execute, reaches
from world_model.contracts import ContractError
from world_model.tests.test_reference_use import contract


def fixture(n=81):
    y,x=np.mgrid[:n,:n]
    z=(100.+.005*(n-1-y)*50.+.02*np.abs(x-n//2)*50.).astype(np.float32)
    authored=np.zeros(z.shape,bool); authored[:,n//2]=True
    context=np.zeros(z.shape,bool); context[[0,-1],:]=True; context[:,[0,-1]]=True
    outlets=np.zeros(z.shape,bool); outlets[-1,:]=True
    return z,authored,context,outlets


TARGETS=dict(slope_p50_deg=2.,slope_p90_deg=6.,relief_1km_mw_m=25.,structure_hurst=.65)


def report():
    return dict(schema='qualified-district-descriptor-report-v3',
        measurement_use='relative_landform_comparison',all_contributing_cells_eligible=True,
        role_boundaries_excluded=True,sources={str(i):dict(core_role='core',consumer_contract=contract(),
        conditioning_ranges={key:dict(observed_range=[v*.9,v*1.1],complete_split_support=True,
            missing_parts=[]) for key,v in TARGETS.items()}) for i in range(7)})


class CarverTests(unittest.TestCase):
    def test_adapter_real_kernel_checkpoint_resume_and_input_mutation(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder); sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
            # Dummy code identities isolate contract checking; the installed kernel runs below.
            for rel in CODE_PATHS:
                p=root/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_text('fixture identity')
            z,a,c,o=fixture()
            np.savez(root/'terrain.npz',height_m=z,authored_fixed=a,context_fixed=c,outlets=o)
            item=lambda name:dict(path=name,sha256=sha(root/name))
            m=report();m.update(code=[],manifest=item(CODE_PATHS[0]),profile=item(CODE_PATHS[1]))
            (root/'measure.json').write_text(json.dumps(m))
            (root/'verify.json').write_text(json.dumps(dict(passed=True,report_sha256=sha(root/'measure.json'))))
            p=dict(schema='district-carver-component-v1',generation_id='unit-fixture',world_id='fixture',
                inputs=dict(terrain=item('terrain.npz'),measurements=item('measure.json'),verification=item('verify.json')),
                code={rel:sha(root/rel) for rel in CODE_PATHS},spacing_m=50.,height_datum='fixture',
                control_role='manufactured_component_fixture',seed=5,context_taper_m=250.,
                required_connections=[[40,80*81+40]])
            profile=root/'profile.json';profile.write_text(json.dumps(p)); out=root/'out'
            state=execute(profile,root,out)
            blobs=list((out/'journal/blobs').glob('*'));self.assertEqual(len(blobs),1)
            before=sha(blobs[0]);self.assertEqual(execute(profile,root,out,resume=True),state)
            self.assertEqual(sha(blobs[0]),before);self.assertFalse(state['scientific_acceptance'])
            with self.assertRaises(ContractError):execute(profile,root,out)
            with (root/'terrain.npz').open('ab') as f:f.write(b'changed')
            with self.assertRaises(ContractError):execute(profile,root,out,resume=True)
            p['control_role']='qualified_real_unit_controls';profile.write_text(json.dumps(p))
            with self.assertRaisesRegex(ContractError,'Real-unit'):execute(profile,root,out,resume=True)

    def test_actual_chain_default_hold_and_component_dispatch(self):
        chain=Path(plains.__file__).with_name('c1_s12_medium_chain_v64.py')
        held=subprocess.run([sys.executable,'-B',str(chain)],capture_output=True,text=True)
        self.assertNotEqual(held.returncode,0); self.assertIn('EARTH_WORKFLOW_HOLD',held.stderr)
        probe=subprocess.run([sys.executable,'-B',str(chain),'--district-carver','fixture.json','--help'],capture_output=True,text=True)
        self.assertEqual(probe.returncode,0,probe.stderr); self.assertIn('--district-carver',probe.stdout)

    def test_default_is_exact_and_does_not_initialize(self):
        z=np.array([[np.nan,-0.]],dtype=np.float32)
        with patch.object(plains.NZ,'value_noise',side_effect=AssertionError('Unexpected RNG')):
            result,stages,state=plains.carve_reference_district(z)
        self.assertEqual(result.tobytes(),z.tobytes())
        self.assertIsNot(result,z); self.assertFalse(stages); self.assertFalse(state['terrain_changed'])

    def test_old_producer_and_chain_functions_unchanged(self):
        scripts=Path(plains.__file__).parent
        old=ast.parse((scripts/'l3_plains_stage_v129.py').read_text(encoding='utf-8'))
        new=ast.parse(Path(plains.__file__).read_text(encoding='utf-8'))
        self.assertEqual(ast.dump(old),ast.dump(ast.Module(body=new.body[:-1],type_ignores=[])))
        funcs=lambda name:{x.name:ast.dump(x) for x in ast.parse((scripts/name).read_text(encoding='utf-8')).body
            if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
        a,b=funcs('c1_s12_medium_chain_v63.py'),funcs('c1_s12_medium_chain_v64.py')
        self.assertEqual(a,{k:b[k] for k in a}); self.assertIn('_district_carver',b)

    def test_seed_preservation_and_relief_scaling(self):
        args=fixture(); original=args[0].copy(); fixed=args[1]|args[2]
        def run(seed,relief):
            return plains.carve_reference_district(*args,dict(TARGETS,relief_1km_mw_m=relief),
                seed=seed,taper_m=250.,enabled=True)
        a,sa,_=run(9,25.); b,sb,_=run(9,25.); c,sc,_=run(10,25.); d,sd,_=run(9,50.)
        self.assertEqual(a.tobytes(),b.tobytes()); self.assertFalse(np.array_equal(a,c))
        for v in (a,b,c,d,sa['initial_m'],sa['carved_m']):
            np.testing.assert_array_equal(v[fixed],original[fixed])
        np.testing.assert_array_equal(args[0],original)
        np.testing.assert_allclose(sd['initial_m']-original,2*(sa['initial_m']-original),atol=4e-5)

    def test_raw_graph_oracle_and_conditioning_are_visible(self):
        z,auth,context,outlets=fixture()
        result,stages,r=plains.carve_reference_district(z,auth,context,outlets,TARGETS,taper_m=250.,enabled=True)
        receiver=stages['receiver'].ravel(); linked=receiver>=0; heights=result.ravel()
        self.assertTrue(np.all(receiver[linked]<z.size))
        self.assertTrue(np.all(heights[linked]>heights[receiver[linked]]))
        self.assertEqual(r['raw_interior_terminals'],int(np.count_nonzero((receiver<0)&~outlets.ravel())))
        delta=result.astype(float)-stages['carved_m']
        np.testing.assert_array_equal(delta,stages['conditioning_delta_m'])
        self.assertAlmostEqual(r['conditioning_volume_m3'],delta.sum()*2500.)
        self.assertFalse(r['scientific_acceptance']); self.assertFalse(r['novelty_qualified'])
        # The separate graph checker does not infer connection from a filled-height pass.
        self.assertTrue(reaches(np.array([1,2,-1]),0,2))
        self.assertFalse(reaches(np.array([1,0,-1]),0,2))

    def test_fixed_conflict_refuses_conditioning(self):
        z,auth,context,outlets=fixture(); z[40,40]=0.  # Authored inland depression.
        result,stages,r=plains.carve_reference_district(z,auth,context,outlets,TARGETS,taper_m=250.,enabled=True)
        self.assertFalse(r['conditioning_applied']); self.assertGreater(r['conditioning_fixed_conflicts'],0)
        self.assertFalse(r['component_drainage_pass'])
        np.testing.assert_array_equal(result,stages['carved_m'])
        self.assertEqual(result[40,40],0.)

    def test_unbound_controls_and_array_targets_refused(self):
        z,auth,context,outlets=fixture()
        for kwargs in ({'spacing_m':75.},{'seed':True},{'taper_m':0.}):
            with self.assertRaises(ValueError):
                plains.carve_reference_district(z,auth,context,outlets,TARGETS,enabled=True,**kwargs)
        for bad in (dict(TARGETS,earth_patch=z),dict(TARGETS,structure_hurst=np.array([.5]))):
            with self.assertRaises(ValueError):
                plains.carve_reference_district(z,auth,context,outlets,bad,enabled=True)
        with self.assertRaises(ValueError):
            plains.carve_reference_district(z,auth,np.zeros(z.shape,bool),outlets,TARGETS,enabled=True)

    def test_mixture_is_reproducible_bounded_and_not_confidence(self):
        r=report(); a,m=condition_targets(r,91); b,n=condition_targets(r,91)
        self.assertEqual((a,m),(b,n)); self.assertNotEqual(a,condition_targets(r,92)[0])
        self.assertAlmostEqual(sum(x['mixture_weight'] for x in m['examples'].values()),1.)
        for key,v in a.items(): self.assertTrue(TARGETS[key]*.9<=v<=TARGETS[key]*1.1)
        self.assertFalse(m['source_geometry_consumed']); self.assertFalse(m['uncertainty_weighting'])

    def test_small_use_qualified_set_can_mix_without_changing_observed_bounds(self):
        r=report(); r['sources']={key:r['sources'][key] for key in ('0','1')}
        values,evidence=condition_targets(r,2)
        self.assertEqual(set(evidence['examples']),{'0','1'})
        self.assertAlmostEqual(sum(x['mixture_weight'] for x in evidence['examples'].values()),1.)
        for key,value in values.items():
            self.assertTrue(TARGETS[key]*.9<=value<=TARGETS[key]*1.1)

    def test_empty_measurements_or_incomplete_support_refused(self):
        r=report(); r['sources']={}
        with self.assertRaises(ContractError): condition_targets(r,2)
        r=report(); r['sources']['0']['conditioning_ranges']['structure_hurst']['complete_split_support']=False
        with self.assertRaises(ContractError): condition_targets(r,2)
        r=report(); r['role_boundaries_excluded']=False
        with self.assertRaises(ContractError): condition_targets(r,2)


if __name__=='__main__': unittest.main()
