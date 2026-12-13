"""Continuous support and explicit rejection of artificial stage minima."""
import unittest
import numpy as np
from world_model.raised_support_mesh import StageMesh


class RaisedSupportMeshTests(unittest.TestCase):
    def data(self):
        return dict(coords=np.array([[0, 0]]), step=np.ones(2),
                    pos=np.array([[-.25, -.25], [-.25, .25], [.25, -.25], [.25, .25]]),
                    channel=np.array([10., 10., 20., 20.]),
                    terminal=np.array([True, True, False, False]))

    def test_exact_nodes_affine_interior_and_continuous_hull_extension(self):
        data=self.data(); mesh=StageMesh(data)
        np.testing.assert_array_equal(mesh(data['pos']),data['channel'])
        np.testing.assert_allclose(mesh(np.array([[0., 0.], [.1, -.1]])),[15., 17.],atol=1e-12)
        # The extrapolation rises away from the actual hull, rather than
        # inserting low vertices at coarse cell corners throughout the field.
        values=mesh(np.array([[-.25, 0.], [-.250000001, 0.], [-.49, 0.]]))
        np.testing.assert_allclose(values,[10., 10.+3.2e-9, 10.+3.2*.24],atol=1e-12)

    def test_actual_outlet_and_partition_invariance(self):
        port=np.array([[-.4, 0.]])
        mesh=StageMesh(self.data(),(port,np.array([8.])))
        self.assertEqual(mesh(port)[0],8.)
        y,x=np.mgrid[-.49:.5:.07,-.49:.5:.07]; points=np.column_stack((y.ravel(),x.ravel()))
        whole=mesh(points)
        np.testing.assert_array_equal(np.concatenate([mesh(p) for p in np.array_split(points,11)]),whole)
        np.testing.assert_array_equal(StageMesh(self.data(),(port,np.array([8.])))(points),whole)
        with self.assertRaisesRegex(ValueError,'outside'):mesh(np.array([[1.,0.]]))

    def test_unintended_minimum_and_conflicting_stage_are_rejected(self):
        data=self.data(); data['terminal'][:]=False; data['terminal'][-1]=True
        with self.assertRaisesRegex(ValueError,'unintended local minimum'):StageMesh(data)
        with self.assertRaisesRegex(ValueError,'Conflicting'):
            StageMesh(self.data(),(np.array([[-.25,-.25]]),np.array([9.])))
