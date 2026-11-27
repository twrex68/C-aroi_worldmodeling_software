import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from world_model.contracts import ContractError
from world_model.lp_coastal_dispatch import (
    BLOCK, SHAPE, TYPE, CoastDispatch, HISTORIC_ISLAND, INVENTORIED_ISLAND,
    OFF_FOOTPRINT, RECORDED_DISTRICT, UNRESOLVED, primary_roles,
    NO_DISTRICT, STORED_DISTRICT, TIED_CONTACT, CoastalDistricts,
)
from world_model.safe_io import file_identity


class TestCoastalDispatch(unittest.TestCase):
    def archive(self, blocks):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        target = Path(folder.name) / 'FACES.npz'
        np.savez_compressed(target, **{f'b{y}_{x}': a for (y, x), a in blocks.items()})
        index = target.with_name('INDEX.json')
        index.write_text(json.dumps({
            'schema': 'lp-dry-coast-dispatch-v1',
            'face_sha256': file_identity(target)['sha256'],
            'windows': [{'block_yx': list(key)} for key in blocks],
        }), encoding='utf-8')
        return CoastDispatch(index)

    def test_multiple_exact_routes_across_boundary(self):
        left = np.zeros((BLOCK, BLOCK), TYPE)
        right = left.copy()
        left['native_class'][0, -3:] = 5
        left['component'][0, -2:] = (10, 11)
        left['district'][0, -1] = 8
        right[0, 0] = (8, 23, 19, 42, 1, 7, 2, 1)
        dispatch = self.archive({(0, 0): left, (0, 1): right})
        boundary = dispatch.window((0, BLOCK-3, 1, BLOCK+2))
        self.assertEqual(primary_roles(boundary).tolist(), [[
            UNRESOLVED, HISTORIC_ISLAND, RECORDED_DISTRICT, INVENTORIED_ISLAND, OFF_FOOTPRINT,
        ]])
        self.assertEqual(boundary[0, 3].tolist(), right[0, 0].tolist())
        self.assertEqual(int(dispatch.window((BLOCK, 0, BLOCK+1, 1))['native_class'][0, 0]), 0)

    def test_partial_edge_and_invalid_extent(self):
        y, x = (value//BLOCK for value in SHAPE)
        part = np.zeros((SHAPE[0]%BLOCK, SHAPE[1]%BLOCK), TYPE)
        part['native_class'][-1, -1] = 7
        dispatch = self.archive({(y, x): part})
        self.assertEqual(int(dispatch.window((SHAPE[0]-1, SHAPE[1]-1, *SHAPE))['native_class'][0, 0]), 7)
        with self.assertRaises(ContractError):
            dispatch.window((0, 0, SHAPE[0]+1, 10))
        with self.assertRaises(ContractError):
            dispatch.window((2, 2, 1, 3))

    def test_corrupt_mask_and_incomplete_block(self):
        dispatch = self.archive({(0, 0): np.zeros((1, 1), TYPE)})
        with self.assertRaises(ContractError):
            dispatch.window((0, 0, 1, 1))
        with dispatch.path.open('ab') as stream:
            stream.write(b'x')
        with self.assertRaises(ContractError):
            CoastDispatch(dispatch.path.with_name('INDEX.json'))

    def test_modern_contact_keeps_original_district_and_surface_provenance(self):
        left = np.zeros((BLOCK, BLOCK), TYPE)
        left['native_class'][1, :2] = 12
        left['district'][1, 0] = 41
        left['geology'][1, 1] = 8
        coast = self.archive({(0, 0): left})
        path = coast.path.with_name('CONTACTS.npz')
        np.savez_compressed(path, native_y_x_district_method=np.array([[1, 1, 20, TIED_CONTACT]], np.uint16))
        index = path.with_name('CONTACTS.json')
        index.write_text(json.dumps({'schema': 'lp-current-district-contact-v1',
            'contact_sha256': file_identity(path)['sha256'], 'face_sha256': coast.index['face_sha256']}))
        current = CoastalDistricts(coast, index)
        fields, district, source = current.window((1, 0, 2, 3))
        self.assertEqual(district.tolist(), [[41, 20, 0]])
        self.assertEqual(source.tolist(), [[STORED_DISTRICT, TIED_CONTACT, NO_DISTRICT]])
        self.assertEqual(fields['district'].tolist(), [[41, 0, 0]])
        self.assertEqual(fields['geology'].tolist(), [[0, 8, 0]])
