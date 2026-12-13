"""Conservation and recovery tests, not morphology qualification."""
import unittest
import numpy as np
from world_model.evidence.qr91.structural import Frame, evolve, flood_receivers, erode
from world_model.evidence.qr91.structural_mesh import mesh, routing, step_surface, distance_envelope_1d


class StructuralSpecimenTests(unittest.TestCase):
    def test_analytical_receiver_area_reaches_explicit_fixture_boundary(self):
        y,x=np.mgrid[:37,:41]
        z=100.+.02*y+.03*x+3.*np.sin(y*.7)*np.sin(x*.5)
        receiver,length,area,order=flood_receivers(z,50.)
        self.assertEqual(len(set(order)),z.size)
        self.assertAlmostEqual(float(area[receiver<0].sum()),z.size*2500.)
        position=np.empty(z.size,int);position[order]=np.arange(z.size)
        inside=receiver>=0
        self.assertTrue(np.all(position[receiver[inside]]<position[np.flatnonzero(inside)]))
        out=erode(z,receiver,length,area,order,np.full_like(z,.001),np.zeros_like(z),500.)
        self.assertTrue(np.all(out<=z))
        self.assertTrue(np.array_equal(out.ravel()[receiver<0],z.ravel()[receiver<0]))

    def test_restart_is_exact_for_each_distinct_form(self):
        frame=Frame(41,origin_x_m=-1000.,origin_y_m=-1000.)
        for family in ('canyon_mesa','sharp_alpine','hill_plain'):
            with self.subTest(family=family):
                clean=evolve(family,frame,13,steps=8)
                first=evolve(family,frame,13,steps=3)
                resumed=evolve(family,frame,13,steps=8,checkpoint=first['checkpoint'])
                np.testing.assert_array_equal(clean['height'],resumed['height'])
                np.testing.assert_array_equal(clean['area_m2'],resumed['area_m2'])
                with self.assertRaises(ValueError):
                    evolve(family,frame,14,steps=8,checkpoint=first['checkpoint'])

    def test_restart_cannot_launder_rejected_parent(self):
        frame=Frame(17)
        first=evolve('canyon_mesa',frame,11,steps=1)
        first['checkpoint']['quality']['origins'][0]['parents']=[dict(run_id='lv87')]
        with self.assertRaisesRegex(ValueError,'rejected'):
            evolve('canyon_mesa',frame,11,steps=2,checkpoint=first['checkpoint'])

    def test_unimplemented_family_or_coarse_surface_not_native_detail(self):
        with self.assertRaises(ValueError):evolve('generic-district',Frame(17),1,steps=1)
        with self.assertRaises(ValueError):evolve('hill_plain',Frame(17,spacing_m=250.),1,steps=1)

    def test_mesh_routing_has_no_privileged_map_bearing_and_conserves_area(self):
        frame=Frame(23,origin_x_m=-550.,origin_y_m=-550.)
        points,tri,indptr,indices,cell_area,boundary=mesh(frame,12)
        z=100.+.03*points[:,0]+.02*points[:,1]+3.*np.sin(points[:,0]/130.)
        angle=.37
        matrix=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
        original=routing(points,indptr,indices,cell_area,boundary,z)
        rotated=routing(points@matrix.T,indptr,indices,cell_area,boundary,z)
        self.assertAlmostEqual(float(original[-1][boundary].sum()),1100.**2,places=6)
        self.assertAlmostEqual(float(cell_area.sum()),1100.**2,places=6)
        for before,after in zip(original,rotated):
            np.testing.assert_allclose(before,after,rtol=2e-13,atol=1e-9)
        order,weights,lengths,area=original
        out=step_surface(z,indptr,indices,order,weights,lengths,area,np.full_like(z,.001),np.zeros_like(z),350.)
        self.assertTrue(np.all(out<=z))
        np.testing.assert_array_equal(out[boundary],z[boundary])

    def test_trough_envelope_has_continuous_stage_instead_of_nearest_point_jumps(self):
        seeds=np.array([1e12,13.,1e12,1e12,2.,1e12,1e12])
        coefficient=1.7
        # Independent exhaustive reference, including unequal channel stages.
        expected=np.array([min(seeds[j]+coefficient*(i-j)**2 for j in range(len(seeds)))
                           for i in range(len(seeds))])
        np.testing.assert_allclose(distance_envelope_1d(seeds,coefficient),expected,rtol=0.,atol=1e-12)
