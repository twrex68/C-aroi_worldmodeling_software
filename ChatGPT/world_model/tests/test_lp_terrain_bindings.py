"""Registered LP binding regressions with manufactured windows and native control masks."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from world_model.contracts import ContractError
from world_model.district_carver import execute
from world_model.lp_district_window import grid_window, rift_window
from world_model.lp_terrain_bindings import FJORD, HIGH_PLAINS, RIFT, UPLIFT, LPGeologyMap, legacy_frame_layers


def fixture():
    paint = np.array([[UPLIFT, HIGH_PLAINS, RIFT, FJORD, UPLIFT | FJORD],
                      [0, 0, UPLIFT, RIFT, FJORD]], dtype=np.uint8)
    return LPGeologyMap(paint, np.eye(3), {'map_authority':'test'}, {'layers':{}, 'named_lakes':{'lakes':{}}})


class LPBindingTests(unittest.TestCase):
    def test_native_centres_edges_strips_and_unpainted_ground(self):
        atlas = fixture()
        x = np.array([.49, .5, 2., 3., 4., 5.])
        np.testing.assert_array_equal(atlas.sample(0,x), [UPLIFT,HIGH_PLAINS,RIFT,FJORD,UPLIFT|FJORD,0])
        strips = atlas.sample(np.arange(2)[:,None],x[None,:])
        np.testing.assert_array_equal(strips, np.stack([atlas.sample(y,x) for y in range(2)]))
        with self.assertRaises(ContractError):
            atlas.sample(-1,0)

    def test_independent_native_water_and_finer_feature_ownership(self):
        atlas = fixture()
        x = np.arange(5)
        land = np.array([False,True,True,True,True])
        fine_fjord = np.array([False,False,False,False,True])
        bound = atlas.bind(0, x, land=land, fjord_district=fine_fjord)
        np.testing.assert_array_equal(bound['bound_bits'],[0,HIGH_PLAINS,0,0,UPLIFT|FJORD])
        np.testing.assert_array_equal(bound['held_bits'],[0,0,RIFT,FJORD,0])
        fine_fjord[-1] = False
        # Losing the fjord match leaves the same northern substrate.
        bound = atlas.bind(0,x,land=land,rift_floor=np.array([True,False,True,False,False]),
                           fjord_district=fine_fjord)
        np.testing.assert_array_equal(bound['bound_bits'],[0,HIGH_PLAINS,RIFT,0,UPLIFT])
        np.testing.assert_array_equal(bound['held_bits'],[0,0,0,FJORD,FJORD])
        with self.assertRaises(ContractError):
            atlas.bind(0,x,land=land.astype(np.uint8))

    def test_district_execute_requires_gate_and_roundtrips_cell_bindings(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            profile = root/'request.json'
            request = dict(schema='district-carver-lp-bindings-v1', operation='bind', native_bbox=[0,0,2,5])
            profile.write_text(json.dumps(request))
            out = root/'out'
            with patch('world_model.lp_district_window.declared.require_inside',side_effect=RuntimeError('outside')), \
                 patch('world_model.lp_district_window.native_controls',side_effect=AssertionError('read before gate')):
                with self.assertRaisesRegex(RuntimeError,'outside'):
                    execute(profile,root,out)
                self.assertFalse(out.exists())
            atlas = fixture()
            native = dict(land=np.ones((2,5),bool),named_lake_id=np.zeros((2,5),np.uint8),rift_floor=(atlas.artwork & RIFT)!=0,
                          fjord_district=(atlas.artwork & FJORD)!=0)
            native['land'][0,0] = False
            with patch('world_model.lp_district_window.declared.require_inside') as gate, \
                 patch('world_model.lp_district_window.LPGeologyMap.load',return_value=atlas), \
                 patch('world_model.lp_district_window.native_controls',return_value=(native,{})):
                result = execute(profile,root,out)
                gate.assert_called_once_with('lp',request['native_bbox'],root=root)
                self.assertFalse(result['real_unit_generated'])
                self.assertEqual(result['counts']['bound_bits']['fjord_uplift_overlap'],1)
                record = json.loads((out/'journal/commit-000001.json').read_bytes())
                with np.load(out/'journal'/record['blob']['path']) as fields:
                    self.assertEqual(int(fields['bound_bits'][0,-1]),UPLIFT|FJORD)
                    self.assertEqual(int(fields['source_bits'][0,0]),UPLIFT)
                    self.assertEqual(int(fields['bound_bits'][0,0]),0)
                self.assertEqual(execute(profile,root,out,resume=True), result)
                request['operation'] = 'carve'
                profile.write_text(json.dumps(request))
                with self.assertRaisesRegex(ContractError,'height dispatch held'):
                    execute(profile,root,root/'unqualified')
                self.assertFalse((root/'unqualified').exists())

    def test_native_window_and_packed_rift_floor_are_cropped_with_correct_offsets(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            shape = (6,11)
            expected = np.arange(66,dtype=np.int16).reshape(shape)
            mask = expected % 3 == 0
            np.savez_compressed(root/'classes.npz', cls=expected)
            np.save(root/'floor.npy',np.packbits(mask))
            with patch('world_model.lp_district_window.NATIVE_SHAPE',shape):
                np.testing.assert_array_equal(grid_window(root/'classes.npz','cls',[1,3,4,10]),expected[1:4,3:10])
            with patch('world_model.lp_district_window.RIFT_BOX',(2,4,8,15)):
                window = rift_window(root/'floor.npy',[1,5,7,16])
                want = np.zeros((6,11),bool)
                want[1:,:10] = mask[:5,1:]
                np.testing.assert_array_equal(window,want)

    def test_legacy_height_frame_checks_the_interior_even_if_all_four_corners_are_unmarked(self):
        from cearoi_native_geom_v1 import NativeTransform
        from world_model.lp_terrain_bindings import MODEL

        path = MODEL.parents[1]/'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
        reg = NativeTransform.from_json(path)
        north,west = reg.latlon(10.,10.)
        south,east = reg.latlon(30.,30.)
        terrain = np.zeros((50,50),np.uint8)
        terrain[20,20] = UPLIFT|FJORD
        frame = dict(H=20,W=20,lat_n=float(north),lon_w=float(west),dlat_deg=float(north-south)/20,
                     dlon_deg=float(east-west)/20)
        with patch.object(LPGeologyMap,'load',return_value=LPGeologyMap(terrain,np.eye(3),{},{})):
            self.assertEqual(legacy_frame_layers(frame),['uplifted_seabed','fjord_country'])


if __name__ == '__main__':
    unittest.main()
