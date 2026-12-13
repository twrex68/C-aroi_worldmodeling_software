"""Independent geometry and clipping checks for the southern LP Riftlands margin."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from world_model.contracts import ContractError
from world_model import lp_rift_edge as edge
from world_model.safe_io import file_identity


class RiftEdgeTests(unittest.TestCase):
    def test_straight_isolated_strip_reaches_quarter_halfcell_faces(self):
        # Cell centres at 0.5, 1.5, 2.5, 3.5 km between surveyed banks at 0 and 4 km.
        mask = np.zeros((5,6),bool)
        mask[1:4,1:5] = True
        rift,plain = np.zeros_like(mask),np.zeros_like(mask)
        rift[1:4,0] = True
        plain[1:4,5] = True
        expected = np.tile([1250,3750,6250,8750],3)
        np.testing.assert_array_equal(edge.harmonic_plain_share(mask,rift,plain,3.,1.),expected)

    def test_face_length_and_centre_spacing_change_the_corner_weight(self):
        # North rift face is 2 km long and 0.5 km away. East plain face is
        # 1 km long and 1 km away. Relative conductances are 4:1.
        square = np.zeros((3,3),bool)
        square[1,1] = True
        rift,plain = np.zeros_like(square),np.zeros_like(square)
        rift[0,1] = True
        plain[1,2] = True
        self.assertEqual(edge.harmonic_plain_share(square,rift,plain,1.,2.).tolist(),[2000])
        self.assertEqual(edge.harmonic_plain_share(square,rift,plain,2.,1.).tolist(),[8000])

    def test_reject_unanchored_components_without_leaking_across_gaps(self):
        mask = np.zeros((3,7),bool)
        mask[1,[1,5]] = True
        rift,plain = np.zeros_like(mask),np.zeros_like(mask)
        rift[1,[0,4]] = True
        plain[1,2] = True
        with self.assertRaisesRegex(ContractError,'both rift and plain'):
            edge.harmonic_plain_share(mask,rift,plain,1.,1.)
        plain[1,6] = True
        np.testing.assert_array_equal(edge.harmonic_plain_share(mask,rift,plain,1.,1.),[5000,5000])

    def test_nested_control_crops_match_with_nodata_for_every_unaffected_form(self):
        y,x = (n*96 for n in edge.BLOCK)
        patch = np.zeros((96,96),bool)
        patch[0,2:5] = True
        box = [y-1,x+1,y+1,x+6]
        forms = np.array([[1,0,2,0,0],[0,4,4,4,3]],np.uint8)
        doc = dict(schema='lp-rift-edge-plain-share-v1',authority='D-111',block=list(edge.BLOCK),
                   rows=[[0,[[2,5]]]],weight_scale=10000,plain_share=[1000,5000,9000])
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            control = root/'control.json'
            control.write_text(json.dumps(doc))
            ref = dict(path=control.name,sha256=file_identity(control)['sha256'])
            outer = edge.window(root,ref,(4,patch),box,forms)
            np.testing.assert_array_equal(outer[0],[edge.OUTSIDE]*5)
            np.testing.assert_array_equal(outer[1],[edge.OUTSIDE,1000,5000,9000,edge.OUTSIDE])
            inner = edge.window(root,ref,(4,patch),[y,x+3,y+1,x+5],forms[1:,2:4])
            np.testing.assert_array_equal(inner,outer[1:,2:4],strict=True)
            forms[1,1] = 0
            with self.assertRaisesRegex(ContractError,'exactly the approved'):
                edge.window(root,ref,(4,patch),box,forms)


if __name__ == '__main__':
    unittest.main()
