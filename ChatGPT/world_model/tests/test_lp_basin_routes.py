"""LP routing controls from R127/R128 and their independently checked receiver lookup."""
import json
from pathlib import Path
import unittest

from world_model.contracts import ContractError
from world_model.lp_basin_routes import resolve_basin_routes


REGISTRY = Path(__file__).resolve().parents[1] / 'obligations/REGISTRY.json'


class LPBasinRoutes(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(REGISTRY.read_bytes())['obligations']
        self.routes = {r['routing']['basin']: r['routing'] for r in self.rows if r.get('routing')}

    def test_every_basin_reaches_its_authored_receiver_or_disposition(self):
        # The terminal-side coordinates were checked on native water in
        # terrain_registry_review_20261125/ROUTING_SOURCES.md. The upstream
        # schematic rays for L2 and L6 do not prescribe additional mouths.
        west = ('W', 'shore', (2199, 1529))
        saral = ('NE', 'lake', (2463, 2195))
        expected = {
            'L1': [('NW', 'shore', (2342, 1516))], 'L2': [west], 'L3': [west],
            'L4': [('S', 'sea', (4714, 2732)), ('W', 'shore', (4023, 1868))],
            'L5': [('SW', 'sea', (4736, 3058))], 'L6': [saral], 'L7': [saral],
            'P1': [('E', 'lake', (4151, 4062))], 'P4': [('N', 'carrand', (3095, 4145))],
            'P6': [('E', 'shore', (2990, 6442))], 'P7': [('SE', 'bay', (3968, 5457))],
            'P9': [('E', 'shore', (6549, 3453))], 'P11': [('NE', 'lake', (2166, 6341))],
            'P12': [('E', 'shore', (3344, 6332))], 'P14': [('NE', 'shore', (3085, 6423))],
        }
        graph = resolve_basin_routes(self.rows)
        exempt = {'P3', 'P5', 'P8', 'P10', 'P13'}
        self.assertEqual(set(graph), set(expected) | exempt | {'P2'})
        self.assertEqual(16, sum(len(node['legs']) for node in graph.values()))
        for basin, ends in expected.items():
            with self.subTest(basin=basin):
                node = graph[basin]
                self.assertEqual(node['corridor_status'], 'unresolved')
                self.assertCountEqual([(e['direction'], e['kind'], tuple(e['ledger_point_yx']))
                                       for e in node['terminals']], ends)
        self.assertEqual(graph['L6']['terminals'][0]['basin_chain'], ['L6', 'L7'])
        self.assertEqual(graph['L2']['terminals'][0]['basin_chain'], ['L2', 'L3'])
        self.assertEqual(graph['L6']['terminals'][0]['named_water_body'], 'saral')
        self.assertEqual(graph['L2']['terminals'][0]['selection'], 'closest western shore')
        self.assertEqual(graph['P1']['terminals'][0]['partition_lake_id'], 4)
        self.assertEqual(graph['P11']['terminals'][0]['partition_lake_id'], 2)
        self.assertEqual(graph['P4']['terminals'][0]['named_water_body'], 'carrand')
        self.assertEqual(graph['P7']['terminals'][0]['bind_method'], 'ray_to_sea_as_bay_proxy')
        self.assertEqual(graph['P2']['terminals'], [])
        self.assertEqual(graph['P2']['status'], 'unconstrained')
        for basin in exempt:
            self.assertEqual(graph[basin]['terminals'], [])
            self.assertEqual(graph[basin]['status'], 'exempt_riftlands')

    def test_closed_history_and_unconstrained_receiver(self):
        self.routes['L2']['legs'] = [{'receiver_basin':'P2','receiver_label':5693}]
        with self.assertRaisesRegex(ContractError, 'unconstrained basin'):
            resolve_basin_routes(self.rows)
        self.routes['P2']['ledger_status'] = 'endorheic'
        graph = resolve_basin_routes(self.rows)
        self.assertEqual(graph['P2']['terminals'], [{'kind':'closed', 'basin_chain':['P2']}])
        self.assertEqual(graph['L2']['terminals'][0]['kind'], 'closed')

    def test_missing_unreferenced_source_basin_is_detected(self):
        rows = [r for r in self.rows if r.get('routing', {}).get('basin') != 'L5']
        with self.assertRaisesRegex(ContractError, 'Incomplete L'):
            resolve_basin_routes(rows)

    def test_receiver_native_label_must_match_name(self):
        leg = self.routes['L2']['legs'][0]
        for invalid in ('L4', 'L42', None):
            leg['receiver_basin'] = invalid
            with self.subTest(receiver=invalid), self.assertRaisesRegex(ContractError, 'receiver name and native label'):
                resolve_basin_routes(self.rows)

    def test_cycle_does_not_produce_a_destination(self):
        self.routes['L3']['legs'] = [{'receiver_basin':'L2', 'receiver_label':228}]
        with self.assertRaisesRegex(ContractError, 'Cycle in basin routing'):
            resolve_basin_routes(self.rows)

    def test_duplicate_split_outlet_does_not_satisfy_both_sides(self):
        legs = self.routes['L4']['legs']
        legs[1] = legs[0].copy()
        with self.assertRaisesRegex(ContractError, 'distinct terminal outlets'):
            resolve_basin_routes(self.rows)

    def test_closed_basin_and_rift_exemption_are_not_interchangeable(self):
        self.routes['L2']['legs'] = [{'receiver_basin':'P10', 'receiver_label':1398}]
        with self.assertRaisesRegex(ContractError, 'exempt basin'):
            resolve_basin_routes(self.rows)
