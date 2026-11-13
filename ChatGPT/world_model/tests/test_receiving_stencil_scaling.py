"""Incoming-stencil counterexample and identical compiled-root semantics.

REUSE CHECK: extend metric-carver fixtures and the existing routing kernels.
No source acquisition, persistent terrain candidate or new test framework.
"""
import ast
from pathlib import Path
import unittest
import numpy as np
import l3_plains_stage_v139 as old
import l3_plains_stage_v140 as new
from world_model.district_carver import prepare_metric_control_interface
from world_model.tests.test_metric_carver import frame,repair
from world_model.tests.test_district_connectivity import barrier


class ReceivingStencilScalingTests(unittest.TestCase):
    def test_outward_neighbor_changes_clipped_incoming_edge(self):
        yy,xx=np.mgrid[-2:43,-2:43]
        halo=(200.-2*yy-.3*xx).astype(np.float32)
        halo[1,22]=100.;halo[2,22]=90.;halo[0,22]=0.
        z=halo[2:-2,2:-2].copy();authored=np.zeros_like(z,bool)
        a,ra=prepare_metric_control_interface(z,halo[1:-1,1:-1],frame(),authored,context_width_m=100.)
        b,rb=prepare_metric_control_interface(z,halo,frame(),authored,context_width_m=100.,halo_radius=2)
        self.assertIn((-1,20,0,20),set(map(tuple,a['incoming_yxyx'])))
        self.assertNotIn((-1,20,0,20),set(map(tuple,b['incoming_yxyx'])))
        np.testing.assert_array_equal(a['outgoing_yxyx'],b['outgoing_yxyx'])
        self.assertFalse(ra['incoming_stencil_complete']);self.assertFalse(ra['raw_interface_complete'])
        self.assertTrue(rb['incoming_stencil_complete'])

    def test_fixed_dependency_collar_preserves_crossings_under_interior_edits(self):
        yy,xx=np.mgrid[-2:43,-2:43];halo=(200.-2*yy-.3*xx).astype(np.float32)
        z=halo[2:-2,2:-2].copy();authored=np.zeros_like(z,bool)
        masks,report=prepare_metric_control_interface(z,halo,frame(),authored,context_width_m=100.,halo_radius=2)
        self.assertTrue(report['raw_interface_complete'])
        self.assertTrue(report['boundary_receiver_dependencies_fixed'])
        edited=z.copy();edited[masks['editable_proposal']]+=1000
        witness=halo.copy();witness[2:-2,2:-2]=edited
        other,_=prepare_metric_control_interface(edited,witness,frame(),authored,context_width_m=100.,halo_radius=2)
        for key in ('incoming_yxyx','outgoing_yxyx','outgoing_drop_m','outgoing_length_m'):
            np.testing.assert_array_equal(masks[key],other[key])
        with self.assertRaises(ValueError):
            prepare_metric_control_interface(z,halo,frame(),authored,context_width_m=100.,halo_radius=True)

    def test_compiled_roots_keep_unaccounted_terminals_and_reject_cycles(self):
        receiver=np.array([1,2,-1,4,-1],np.int32);ports=np.array([0,0,1,0,0],bool)
        np.testing.assert_array_equal(new.district_receiving_roots(receiver,ports),[2,2,2,-1,-1])
        with self.assertRaisesRegex(ValueError,'cycle'):
            new.district_receiving_roots(np.array([1,0,-1],np.int32),np.array([0,0,1],bool))
        with self.assertRaises(ValueError):new.district_receiving_roots(np.array([9],np.int32),np.array([False]))
        with self.assertRaises(ValueError):new.district_receiving_roots(receiver,np.ones(5,bool))

    def test_repair_arrays_reports_and_other_functions_remain_identical(self):
        z,f,o=barrier()
        for metric in ({},{'metric_frame':frame()}):
            a,sa,ra=repair(old,z,f,o,**metric);b,sb,rb=repair(new,z,f,o,**metric)
            np.testing.assert_array_equal(a,b);self.assertEqual(ra,rb)
            for key in sa:np.testing.assert_array_equal(sa[key],sb[key])
        functions=lambda m:{n.name:ast.dump(n) for n in ast.parse(Path(m.__file__).read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef)}
        before,after=functions(old),functions(new)
        self.assertTrue(all(after[k]==v for k,v in before.items() if k!='repair_district_connectivity'))
        z=np.array([[np.nan,-0.]],np.float32)
        self.assertEqual(new.repair_district_connectivity(z)[0].tobytes(),z.tobytes())
