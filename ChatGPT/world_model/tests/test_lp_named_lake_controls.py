"""D-109 named-lake controls on sparse manufactured footprints."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from world_model.contracts import ContractError
from world_model.lp_district_window import native_controls
from world_model.lp_named_lake_controls import LAKE_IDS, named_lake_window


class NamedLakeTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.stages = {name:{'design_surface_m':1000. + code*.3125} for name,code in LAKE_IDS.items()}
        self.beds = {}
        for name,code in LAKE_IDS.items():
            path = self.root / (name + '.npz')
            np.savez(path, cell_y=np.array([1,3]), cell_x=np.array([0,2]), depth_m=np.array([2.0625, 1500.03125]))
            self.beds[name] = (path, dict(origin_yx=[10,10+4*code],shape=[4,3],cells=2))

    def test_native_intersections_retain_stage_and_depth_and_allow_negative_absolute_beds(self):
        box = [11,14,14,29]
        land = np.ones((3,15),bool)
        land[0,::4] = False
        land[2,2::4] = False
        land[1,0] = False  # Other water carries no named-lake bed.
        result = named_lake_window(box, land, self.beds, self.stages)
        wet = result['named_lake_id'] > 0
        self.assertEqual(wet.sum(),8)
        self.assertFalse((wet & land).any())
        for code in LAKE_IDS.values():
            cells = result['named_lake_id'] == code
            self.assertEqual(cells.sum(),2)
            stage = 1000. + code*.3125
            np.testing.assert_array_equal(result['design_depth_m'][cells], [2.0625,1500.03125])
            np.testing.assert_array_equal(result['design_stage_m'][cells], [stage,stage])
            np.testing.assert_array_equal(result['design_bed_m'][cells], [stage-2.0625,stage-1500.03125])
        for name in ('design_stage_m','design_bed_m','design_depth_m'):
            self.assertTrue(np.isnan(result[name][~wet]).all())
        inner = named_lake_window([12,15,14,17], land[1:,1:3], self.beds, self.stages)
        for key in inner:
            np.testing.assert_array_equal(inner[key],result[key][1:,1:3])

    def test_invalid_positive_depth_shape_duplicate_and_out_of_crop_coordinates(self):
        box = [11,14,14,17]
        land = np.zeros((3,3),bool)
        path = self.beds['carrand'][0]
        for y,x,d in [([0,1],[0,5],[1.,2.]), ([1,1],[0,0],[1.,2.]), ([1,2],[0],[1.,2.]),
                      ([1,2],[0,2],[-1.,12.]), ([1,2],[0,2],[np.nan,12.])]:
            with self.subTest(y=y,x=x,d=d):
                np.savez(path, cell_y=y, cell_x=x, depth_m=d)
                with self.assertRaises(ContractError):
                    named_lake_window(box,land,self.beds,self.stages)

    def test_native_land_competing_lakes_missing_stage_and_wrong_mask_rejected(self):
        box = [11,14,14,17]
        land = np.zeros((3,3),bool)
        with self.assertRaises(ContractError):
            named_lake_window(box,~land,self.beds,self.stages)
        with self.assertRaises(ContractError):
            named_lake_window(box,land,dict(self.beds,wuran=self.beds['carrand']),self.stages)
        with self.assertRaises(ContractError):
            named_lake_window(box,land,self.beds,{'carrand': self.stages['carrand']})
        with self.assertRaises(ContractError):
            named_lake_window(box,land[1:,:],self.beds,self.stages)

    def test_matching_lake_name_with_another_bed_payload_is_rejected_before_sampling(self):
        partition = ('p.npz','sha-partition')
        payload = dict(path='approved.npz', sha256='a')
        proof = dict(source_records={'partition':{'sha256':partition[1]},
            'carrand':dict(payload,older_partition_nonlake_cells=0)})
        approval = dict(accepted_lakes=[dict(lake='carrand',payload=payload)])
        different = {'carrand':dict(design_surface_m=914.4,bed_payload=dict(path='wrong.npz',sha256='b'))}
        with patch('world_model.lp_district_window.INPUTS',{'partition':partition}), \
             patch('world_model.lp_district_window.resolve_asset',side_effect=lambda root,rel:root/rel), \
             patch('world_model.lp_district_window.checked_sha',side_effect=lambda path,sha:sha), \
             patch('world_model.lp_district_window.load_json',side_effect=[proof,approval]):
            with self.assertRaisesRegex(ContractError,'different signed bed'):
                native_controls(self.root, [0,0,2,2], different)
