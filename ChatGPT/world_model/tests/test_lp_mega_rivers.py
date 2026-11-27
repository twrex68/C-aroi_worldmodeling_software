"""The authored river guide preserves shared nodes, sparse edges and continuous window clips."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from world_model.contracts import ContractError
from world_model.lp_mega_rivers import native_window, window
from world_model.safe_io import file_identity


def network():
    points = {'W':[2.,0.],'J':[2.,4.],'E':[2.,8.],'S':[6.,4.],'N':[0.,7.]}
    return dict(schema='lp-authored-mega-rivers-v1',nodes=[dict(id=k,native_yx=v) for k,v in points.items()],
                edges=[dict(id=k,from_node=a,to_node=b,component_id='A',native_yx=[points[a],points[b]])
                       for k,a,b in [('e1','W','J'),('e2','J','E'),('e3','J','S')]])


class MegaRiverTests(unittest.TestCase):
    def test_crossing_with_both_ends_outside_and_shared_nodes(self):
        fields,meta = window(network(),[1,2,5,7])
        np.testing.assert_array_equal(fields['mega_river_guide'],
            [[0,0,0,0,0],[1,1,1,1,1],[0,0,1,0,0],[0,0,1,0,0]])
        self.assertEqual(meta['nodes_in_window'],['J'])
        self.assertEqual([e['id'] for e in meta['edges']],['e1','e2','e3'])
        np.testing.assert_array_equal(fields['mega_river_segment_yx'],
            [[[2,1.5],[2,4]],[[2,4],[2,6.5]],[[2,4],[4.5,4]]])
        np.testing.assert_array_equal(fields['mega_river_segment_fraction'],[[.375,1],[0,.625],[0,.625]])
        smaller,_ = window(network(),[1,5,4,7])
        np.testing.assert_array_equal(smaller['mega_river_guide'],fields['mega_river_guide'][:3,3:5])
        np.testing.assert_array_equal(smaller['mega_river_segment_yx'],[[[2,4.5],[2,6.5]]])
        np.testing.assert_array_equal(smaller['mega_river_segment_index'],[[1,0]])

    def test_boundary_owns_one_side_and_keeps_reentry_and_unconnected_edges(self):
        graph = network()
        graph['nodes'] = [dict(id='p',native_yx=[.5,.5]),dict(id='q',native_yx=[.5,3.5])]
        line = [[.5,.5],[3.,1.],[3.,3.],[.5,3.5]]
        graph['edges'] = [dict(id='r',from_node='p',to_node='q',component_id='A',native_yx=line),
                          dict(id='s',from_node='q',to_node='p',component_id='B',native_yx=line[::-1])]
        fields,meta = window(graph,[1,0,2,5])
        self.assertEqual([e['component_id'] for e in meta['edges']],['A','B'])
        np.testing.assert_array_equal(fields['mega_river_segment_index'],[[0,0],[0,2],[1,0],[1,2]])
        west,_ = window(graph,[0,0,1,5])
        self.assertFalse(west['mega_river_guide'].any())
        graph['edges'][0]['native_yx'] = [[.5,.4],*line[1:]]
        with self.assertRaisesRegex(ContractError,'Disconnected'):
            window(graph,[1,0,2,5])

    def test_guide_pin_and_graph_identity(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root/'graph.json'
            path.write_text(json.dumps(network()),encoding='utf-8')
            ref = dict(path=path.name,sha256=file_identity(path)['sha256'])
            fields,source = native_window(root,ref,[1,3,4,6])
            self.assertEqual(source['sha256'],ref['sha256'])
            self.assertTrue(fields['mega_river_guide'].any())
            changed = deepcopy(network())
            changed['nodes'].append(changed['nodes'][0])
            path.write_text(json.dumps(changed),encoding='utf-8')
            with self.assertRaisesRegex(ContractError,'identity changed'):
                native_window(root,ref,[1,3,4,6])
            with self.assertRaisesRegex(ContractError,'duplicate'):
                window(changed,[1,3,4,6])

    def test_isolated_source_mark_keeps_a_point_without_inventing_an_edge(self):
        fields,meta = window(network(),[0,6,1,9])
        self.assertEqual(meta['isolated_point_ids'],['N'])
        self.assertEqual(meta['nodes_in_window'],['N'])
        self.assertEqual(meta['edges'],[])
        self.assertEqual(fields['mega_river_segment_yx'].shape,(0,2,2))
        np.testing.assert_array_equal(fields['mega_river_guide'],[[0,1,0]])

    def test_two_outflows_from_one_lake_keep_both_receivers_and_prescribed_direction(self):
        graph = network()
        origin = graph['nodes'][1]
        origin.update(role='lake outlet',water_contact='Lake A',system_id='A')
        for edge in graph['edges'][:2]:
            # The first marked edge was digitised in the opposite direction to flow.
            sea = edge['from_node'] if edge['to_node']=='J' else edge['to_node']
            edge.update(system_id='A',flow=dict(upstream_node='J',downstream_node=sea,basis='lake to sea'))
        _,meta = window(graph,[1,2,4,7])
        self.assertEqual(meta['native_nodes'],[origin])
        self.assertEqual([e['flow']['downstream_node'] for e in meta['edges'][:2]],['W','E'])
        self.assertTrue(all(e['flow']['upstream_node']=='J' and e['system_id']=='A' for e in meta['edges'][:2]))
