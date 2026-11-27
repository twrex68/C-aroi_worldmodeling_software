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
from world_model.lp_plain_blends import EXPECTED_CODES, PlainBlends
from world_model.lp_ruled_terrain import FORM_NAMES, RuledTerrainPatches
from world_model.lp_terrain_bindings import FJORD, HIGH_PLAINS, RIFT, UPLIFT, LPGeologyMap, legacy_frame_layers


def fixture():
    paint = np.array([[UPLIFT, HIGH_PLAINS, RIFT, FJORD, UPLIFT | FJORD],
                      [0, 0, UPLIFT, RIFT, FJORD]], dtype=np.uint8)
    return LPGeologyMap(paint, np.eye(3), {'map_authority':'test'},
        {'layers':{}, 'named_lakes':{'lakes':{}}, 'adjoining_plain_blends':{'path':'fixture','sha256':'fixture'},
         'ruled_terrain_patches':{'path':'patch_fixture','sha256':'patch_fixture'}})


def plain_fixture(blocks=None):
    return PlainBlends(dict(schema='lp-adjoining-plain-blends-v1',authority='D-110',
                            codes=EXPECTED_CODES,blocks=blocks or [],block_width=96,weight_scale=10000,
                            native_shape=[7572,8192],native_cells=sum(b['cells'] for b in blocks or [])))


def terrain_fixture(blocks):
    return RuledTerrainPatches(dict(schema='lp-ruled-terrain-patches-v1',authority='D-111',
        codes=FORM_NAMES,block_width=96,native_shape=[7572,8192],blocks=blocks,
        native_cells=sum(b['cells'] for b in blocks)))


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
        np.testing.assert_array_equal(bound['held_bits'],[0,0,RIFT,0,0])
        np.testing.assert_array_equal(bound['disagreement_bits'],[0,0,0,FJORD,0])
        fine_fjord[-1] = False
        # Losing the fjord match leaves the same northern substrate.
        bound = atlas.bind(0,x,land=land,rift_floor=np.array([True,False,True,False,False]),
                           fjord_district=fine_fjord)
        np.testing.assert_array_equal(bound['bound_bits'],[0,HIGH_PLAINS,RIFT,0,UPLIFT])
        np.testing.assert_array_equal(bound['held_bits'],0)
        np.testing.assert_array_equal(bound['disagreement_bits'],[0,0,0,FJORD,FJORD])
        with self.assertRaises(ContractError):
            atlas.bind(0,x,land=land.astype(np.uint8))

    def test_fine_outline_owns_unpainted_land_and_crosses_the_artwork_edge(self):
        atlas = fixture()
        x = np.array([2,4,5,6])
        land = np.array([True,True,True,False])
        # Retain independent raised bed on a northern disagreement. Bind the
        # authoritative rift outside the artwork. Protected water stays clear.
        assigned = atlas.bind(0,x,land=land,rift_floor=np.array([False,False,True,True]),
                              fjord_district=np.array([True,True,False,True]))
        np.testing.assert_array_equal(assigned['source_bits'],[RIFT,UPLIFT|FJORD,0,0])
        np.testing.assert_array_equal(assigned['bound_bits'],[FJORD,UPLIFT|FJORD,RIFT,0])
        np.testing.assert_array_equal(assigned['disagreement_bits'],[RIFT|FJORD,0,0,0])
        np.testing.assert_array_equal(assigned['covered'],[True,True,False,False])
        np.testing.assert_array_equal(assigned['held_bits'],0)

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
            blend = plain_fixture([dict(block_y=0,block_x=0,cells=1,spans=[[1,0,1]],weights=[[8500,1500,0,0,0,0]])])
            forms = terrain_fixture([dict(block_y=0,block_x=0,cells=1,rows=[[1,[[1,2]]]],form_code=2)])
            native['fjord_district'][0,4] = False
            with patch('world_model.lp_district_window.declared.require_inside') as gate, \
                 patch.object(PlainBlends,'load',return_value=blend), \
                 patch.object(RuledTerrainPatches,'load',return_value=forms), \
                 patch('world_model.lp_district_window.LPGeologyMap.load',return_value=atlas), \
                 patch('world_model.lp_district_window.native_controls',return_value=(native,{})):
                result = execute(profile,root,out)
                gate.assert_called_once_with('lp',request['native_bbox'],root=root)
                self.assertFalse(result['real_unit_generated'])
                self.assertEqual(result['counts']['bound_bits']['fjord_uplift_overlap'],0)
                self.assertEqual(result['fine_control_disagreement_cells'],1)
                self.assertEqual(result['adjoining_plain_cells'],1)
                self.assertEqual(result['ruled_terrain_cells']['lone mountain/hill country'],1)
                record = json.loads((out/'journal/commit-000001.json').read_bytes())
                with np.load(out/'journal'/record['blob']['path']) as fields:
                    self.assertEqual(int(fields['bound_bits'][0,-1]),UPLIFT)
                    self.assertEqual(int(fields['disagreement_bits'][0,-1]),FJORD)
                    self.assertEqual(int(fields['held_bits'][0,-1]),0)
                    self.assertEqual(int(fields['source_bits'][0,0]),UPLIFT)
                    self.assertEqual(int(fields['bound_bits'][0,0]),0)
                    np.testing.assert_array_equal(fields['adjoining_plain_weights'][1,0],[8500,1500,0,0,0,0])
                    np.testing.assert_array_equal(fields['ruled_terrain_form'],[[0]*5,[0,2,0,0,0]])
                self.assertEqual(execute(profile,root,out,resume=True), result)
                request['operation'] = 'carve'
                profile.write_text(json.dumps(request))
                with self.assertRaisesRegex(ContractError,'height dispatch held.*lone mountain/hill country'):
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
        terrain[20,20] = UPLIFT
        frame = dict(H=20,W=20,lat_n=float(north),lon_w=float(west),dlat_deg=float(north-south)/20,
                     dlon_deg=float(east-west)/20)
        def native(data,box,stages):
            a,b,c,d=box
            land=np.ones((c-a,d-b),bool)
            fjord=np.zeros_like(land)
            fjord[20-a,20-b]=True
            return dict(land=land,rift_floor=np.zeros_like(land),fjord_district=fjord),{}
        blend = plain_fixture([dict(block_y=0,block_x=0,cells=1,spans=[[25,25,26]],weights=[[10000,0,0,0,0,0]])])
        forms = terrain_fixture([dict(block_y=0,block_x=0,cells=1,rows=[[22,[[22,23]]]],form_code=4)])
        with patch.object(LPGeologyMap,'load',return_value=LPGeologyMap(terrain,np.eye(3),{},fixture().controls)), \
             patch.object(PlainBlends,'load',return_value=blend), \
             patch.object(RuledTerrainPatches,'load',return_value=forms), \
             patch('world_model.lp_terrain_bindings.legacy_box_may_have_bindings',return_value=True), \
             patch('world_model.lp_district_window.declared.require_inside') as gate, \
             patch('world_model.lp_district_window.native_controls',side_effect=native):
            self.assertEqual(legacy_frame_layers(frame),['adjoining plain blend','southern edge of Riftlands turning to plains',
                                                        'uplifted_seabed','fjord_country'])
            gate.assert_called_once()

    def test_ruled_form_crops_preserve_sparse_edges_and_protected_ground(self):
        blocks = [
            dict(block_y=0,block_x=0,cells=3,form_code=1,rows=[[20,[[92,93],[94,96]]]]),
            dict(block_y=0,block_x=1,cells=2,form_code=3,rows=[[20,[[0,2]]]])]
        forms = terrain_fixture(blocks)
        box = [19,91,21,100]
        land = np.ones((2,9),bool)
        geology = np.zeros(land.shape,np.uint8)
        blend = np.zeros_like(land)
        outer = forms.window(box,land,geology,blend)
        np.testing.assert_array_equal(outer[1],[0,1,0,1,1,3,3,0,0])
        inner = forms.window([20,93,21,98],land[1:,2:7],geology[1:,2:7],blend[1:,2:7])
        np.testing.assert_array_equal(inner,outer[1:,2:7])
        # An old water, rift or D-110 plain control must survive a conflicting patch.
        for field,value in [(land,False),(geology,RIFT),(blend,True)]:
            old = field[1,3]
            field[1,3] = value
            with self.assertRaisesRegex(ContractError,'conflicts'):
                forms.window(box,land,geology,blend)
            field[1,3] = old


if __name__ == '__main__':
    unittest.main()
