"""Sparse bed footprints retain their native crop registration when used by the place lookup."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from world_model.obligations import registry_lib


class LakeBedLocators(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.registry_file = self.root / 'registry.json'
        self.registry_file.write_text(json.dumps({'obligations': []}), encoding='utf-8')
        sheet = patch.object(registry_lib, 'SHAPE', (7, 11))
        sheet.start()
        self.addCleanup(sheet.stop)

    def locator(self, y=(0, 2), x=(1, 3)):
        path = self.root / 'bed.npz'
        np.savez(path, cell_y=y, cell_x=x)
        return dict(type='cells_npz', path=path.name, origin_yx=[4, 7], shape=[3, 4],
                    sha256=hashlib.sha256(path.read_bytes()).hexdigest())

    def mask(self, loc):
        return registry_lib.Registry(self.root, self.registry_file).locator_mask(loc)

    def test_cropped_cells_at_sheet_edge_are_exact(self):
        ys, xs = np.nonzero(self.mask(self.locator()))
        self.assertEqual(list(zip(ys, xs)), [(4, 8), (6, 10)])

    def test_partial_final_byte_and_overlapping_members_match_dense_masks(self):
        # The 11-column fixture pads the final packed byte of each row.
        first = dict(type='bbox', yxyx=[3, 7, 7, 11])
        second = dict(type='bbox', yxyx=[1, 5, 6, 10])
        reg = registry_lib.Registry(self.root, self.registry_file)
        dense = np.zeros((7, 11), dtype=bool)
        dense[3:7, 7:11] = True
        dense[1:6, 5:10] = True
        actual = reg.locator_mask(dict(type='any_of', locators=[first, second]))
        np.testing.assert_array_equal(actual, dense)

    def test_existing_native_coordinates_need_no_offset(self):
        loc = self.locator()
        del loc['origin_yx'], loc['shape']
        self.assertEqual(np.argwhere(self.mask(loc)).tolist(), [[0, 1], [2, 3]])

    def test_crop_registration_must_fit_the_sheet(self):
        loc = self.locator()
        for changes in ({'origin_yx': [5, 7]}, {'origin_yx': [-1, 7]}, {'shape': [3, 5]},
                        {'shape': [0, 4]}, {'origin_yx': [4.5, 7]}, {'shape': [3]}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.mask(dict(loc, **changes))
        del loc['origin_yx']
        with self.assertRaises(ValueError):
            self.mask(loc)

    def test_sparse_coordinates_must_be_complete_integer_pairs_inside_crop(self):
        for ys, xs in (((0, -1), (0, 2)), ((0, 2), (0, 4)), ((0, 3), (1, 2)),
                       ((0, 1), (1,)), ((0, 1.5), (1, 2)), (((0, 2),), ((1, 3),)), ((0, 0), (1, 1))):
            with self.subTest(ys=ys, xs=xs), self.assertRaises(ValueError):
                self.mask(self.locator(ys, xs))

    def test_shortened_sparse_file_fails_even_when_coordinate_lengths_match(self):
        loc = self.locator()
        self.locator(y=(0,), x=(1,))
        with self.assertRaisesRegex(ValueError, 'payload hash mismatch'):
            self.mask(loc)

    def test_route_footprint_checks_origin_and_receiver_without_filling_between(self):
        source = dict(type='bbox', yxyx=[0, 0, 1, 1])
        receiver = self.locator()
        endpoint = dict(type='bbox', yxyx=[4, 8, 5, 9])
        route = dict(type='any_of', locators=[source, receiver, endpoint])
        row = dict(obligation_id='route', source_id='route', date='2026-11-25', status='CURRENT',
                   sheets=['lp'], locator=route, carrier='STAGED_CONTROL', decision='fixture route',
                   values=[], author_verbatim='', carrier_evidence='', source_file='fixture', source_line=1,
                   routing={'corridor_status': 'unresolved'})
        self.registry_file.write_text(json.dumps({'obligations': [row]}), encoding='utf-8')
        reg = registry_lib.Registry(self.root, self.registry_file)
        self.assertEqual(reg.check({'locator': route})['cells'], 3)
        for region in (source, receiver, endpoint):
            self.assertEqual(reg.check({'locator': region})['blocking'], ['route'])
        between = reg.check({'bbox': [2, 4, 3, 5]})
        self.assertTrue(between['passed'])
        self.assertEqual(between['unresolved_route_corridors'], ['route'])
        self.assertEqual(np.count_nonzero(reg.locator_mask(source)), 1)
        with self.assertRaises(ValueError):
            reg.locator_mask(dict(type='any_of', locators=[]))

    def test_place_aliases_keep_individual_and_combined_footprints_distinct(self):
        def locator(name):
            return registry_lib.parse_place(None, name)[0]['locator']

        named = []
        for alias, full_name in (('Carrand', 'Carrand Sea'), ('Wuran', 'Wuran Lake'),
                                 ('Osul', 'Osul Lake'), ('Saral', 'Lake Saral')):
            self.assertEqual(locator(alias), locator(full_name))
            self.assertEqual(locator(alias)['type'], 'cells_npz')
            named.append(locator(alias)['path'])
        self.assertEqual(len(set(named)), 4)
        for alias in ('Carrand system', 'Carrand Wuran Osul', 'LP-LAKE-01'):
            self.assertEqual(locator(alias)['lake_ids'], [1])
        self.assertEqual(locator('LP-LAKE-03')['lake_ids'], [3])
        for alias in ('four lakes', 'four-lake system'):
            self.assertEqual(locator(alias)['lake_ids'], [1, 3])
