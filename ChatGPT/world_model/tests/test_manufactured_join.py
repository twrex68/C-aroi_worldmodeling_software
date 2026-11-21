"""Regression tests for front controls, the shared toe and checkpoint reuse."""
from pathlib import Path
import tempfile
import unittest

import numpy as np

from world_model.checkpoint import CheckpointStore
from world_model.collision_front import carve_front
from world_model.contracts import ContractError
from world_model.manufactured_join import FRONT, PLAIN, assemble, dispatch, fixture, run_join


ROOT=Path(__file__).resolve().parents[3]


class ManufacturedFrontTests(unittest.TestCase):
    def test_toe_valley_and_protected_control(self):
        x=np.array([8000.,4000.,0.])
        toe=np.broadcast_to(x,(3,3))
        valleys=np.broadcast_to(np.array([0.,8000.,0.])[:,None],toe.shape)
        base=np.full(toe.shape,300.,np.float32)
        fixed=np.zeros(toe.shape,bool)
        fixed[2,1]=True
        args=dict(width_m=8000.,wavelength_m=8000.,relief_m=110.)
        self.assertEqual(carve_front(base,toe,valleys,fixed,**args).tobytes(),base.tobytes())
        z=carve_front(base,toe,valleys,fixed,enabled=True,**args)
        np.testing.assert_array_equal(z[:,-1],base[:,-1])
        self.assertEqual(z[2,1],300.)
        self.assertAlmostEqual(z[0,0],355.)
        self.assertGreater(z[1,0],409.)
        self.assertTrue(np.all(z>=base))
        with self.assertRaises(ValueError):
            carve_front(base,-toe,valleys,fixed,enabled=True,**args)

    def test_wrong_seam_refuses_and_journal_survives(self):
        with tempfile.TemporaryDirectory() as folder:
            journal=Path(folder)/"join"
            fields,meta=run_join(ROOT,journal,193)
            self.assertEqual(meta["built"],[FRONT,PLAIN])
            f=fixture(ROOT,193)
            plain=fields["height_m"][:,192:].copy()
            plain[0,0]+=1
            with self.assertRaisesRegex(ValueError,"Shared toe"):
                assemble(f,{FRONT:fields["height_m"][:,:193],PLAIN:plain})
            cached,again=run_join(ROOT,journal,193,(PLAIN,FRONT))
            self.assertEqual(again["built"],[])
            self.assertEqual(again["outlets"],meta["outlets"])
            self.assertEqual(cached["outlet_index"].tobytes(),fields["outlet_index"].tobytes())
            with self.assertRaises(ContractError):
                run_join(ROOT,journal,257)
            store=CheckpointStore(journal,meta["signature"],max_blob_bytes=193*193*4+512,max_entries=2)
            self.assertEqual(len(store.recover()),2)

    def test_unbound_dispatch_and_sizes_refuse(self):
        with self.assertRaises(ValueError):
            fixture(ROOT,2001)
        f=fixture(ROOT,193)
        with self.assertRaises(ValueError):
            dispatch(f,"LP-E063")
        with self.assertRaises(ValueError):
            run_join(ROOT,ROOT,193,(FRONT,FRONT))
