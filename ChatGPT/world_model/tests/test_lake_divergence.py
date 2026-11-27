"""Two wet ports from one lake sustain separate raw-terrain coastal catchments."""
import unittest
import numpy as np
from world_model.contracts import ContractError
from world_model.lake_divergence import branches, drainage, grade_terrain, shore_routes


def metric(a,b):
    return np.linalg.norm((a-b)*[1200.,900.],axis=1)


class DivergenceTests(unittest.TestCase):
    def setUp(self):
        self.lines=[np.array([[4,5],[10,5],[20,2],[33,4]]),
                    np.array([[4,35],[17,37],[26,33],[33,35]])]
        self.land=np.ones((38,41),bool)
        self.land[12:17,16:20]=False
        self.box=[0,0,38,41]

    def test_both_valleys_and_both_faces_of_divide_drain_on_raw_heights(self):
        fields=grade_terrain(self.lines,self.land,self.box,metric,80.,2.,.025,.008)
        ids,crest,proof=drainage(fields,self.box,metric)
        self.assertEqual(proof['verified_outlet_mouths'],2)
        self.assertEqual(proof['unintended_sinks'],0)
        for k in (1,2):
            path=fields[f'outlet_{k}']
            np.testing.assert_array_equal(path[[0,-1],3],[80.,0.])
            self.assertTrue((np.diff(path[:,4])<0).all())
            self.assertTrue(np.all(ids[tuple(path[:,:2].astype(int).T)]==k))
            self.assertGreater(np.count_nonzero(crest&(ids==k)),0)
        self.assertTrue(np.isnan(fields['surface_m'][12:17,16:20]).all())
        self.assertTrue((fields['surface_m'][crest]>78.).all())
        self.assertGreater(proof['maximum_divide_above_lake_floor_m'],0.)

    def test_geometry_uses_physical_distance_and_rejects_impossible_land_grades(self):
        fields=grade_terrain(self.lines,self.land,self.box,metric,40.,1.,.01,.005)
        path=fields['outlet_1']
        self.assertAlmostEqual(path[1,2],1200.)
        flat_grade=40./path[-1,2]
        np.testing.assert_allclose(-np.diff(path[:,3])/np.diff(path[:,2]),flat_grade)
        with self.assertRaises(ContractError):
            grade_terrain(self.lines,self.land,self.box,metric,400.,1.,.000001,.000001)
        with self.assertRaises(ContractError):
            grade_terrain([self.lines[0],self.lines[0]],self.land,self.box,metric,40.,1.,.01,.005)

    def test_signed_lake_and_coast_attachments_follow_flow_against_draw_order(self):
        line=dict(id='e',from_node='sea',to_node='lake',native_yx=[[0,4],[0,1]],
                  flow=dict(upstream_node='lake',downstream_node='sea'))
        branch=dict(edge_ids=['e'],lake_node='lake',sea_node='sea',
                    lake_port_native_yx=[0,0],sea_port_native_yx=[0,5])
        # Connectivity is independently checked for every branch.
        other=dict(branch,edge_ids=['f'],sea_node='sea2')
        second=dict(line,id='f',from_node='sea2',flow=dict(line['flow'],downstream_node='sea2'))
        graph=dict(edges=[line,second],divergent_lakes=[dict(water_body='lake',outlets=[branch,other])])
        paths=branches(graph,'lake')
        np.testing.assert_array_equal(paths[0],[[0,0],[0,1],[0,4],[0,5]])
        second['flow']['upstream_node']='wrong'
        with self.assertRaises(ContractError):
            branches(graph,'lake')

    def test_submerged_witnesses_preserve_entire_water_until_nearest_bank(self):
        wet_land=np.ones((5,22),bool)
        wet_land[:,:6]=False
        wet_land[:,17:]=False
        line=np.array([[2,1],[2,7],[2,20]])
        paths,contacts=shore_routes([line],wet_land,[0,0,5,22])
        np.testing.assert_array_equal(paths[0][[0,-1]],[[2,5],[2,17]])
        self.assertEqual(contacts[0]['lake_approach_wet_steps'],4)
        self.assertEqual(contacts[0]['sea_approach_wet_steps'],3)
        wet_land[2,11]=False
        with self.assertRaisesRegex(ContractError,'additional water'):
            shore_routes([line],wet_land,[0,0,5,22])

    def test_corner_only_wet_ports_use_a_face_of_the_actual_dry_bank(self):
        land=np.ones((12,12),bool)
        land[:3,:3]=False
        land[-3:,-3:]=False
        for y,x in ((2,3),(3,2),(8,9),(9,8)):
            land[y,x]=False
        line=np.array([[1,1],[10,10]])
        routes,contacts=shore_routes([line],land,[0,0,12,12])
        route=routes[0]
        np.testing.assert_array_equal(route[1:-1],np.arange(3,9)[:,None]*np.ones((1,2)))
        self.assertEqual(np.abs(route[1]-route[0]).sum(),1)
        self.assertEqual(np.abs(route[-1]-route[-2]).sum(),1)
        self.assertFalse(land[tuple(route[0])])
        self.assertFalse(land[tuple(route[-1])])
        self.assertEqual(contacts[0]['sea_witness_yx'],[10,10])
