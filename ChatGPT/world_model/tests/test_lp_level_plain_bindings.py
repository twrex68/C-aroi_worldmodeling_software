"""An accepted native footprint can cross tile edges, overlap specific controls, or be empty."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from world_model.contracts import ContractError
from world_model.lp_level_plain_bindings import AcceptedPlains, require_compatible


class AcceptedPlainWindowTests(unittest.TestCase):
    def test_crop_straddles_two_different_treatments(self):
        rules = AcceptedPlains.__new__(AcceptedPlains)
        rules.blocks = {}
        for col in (0, 1):
            rules.blocks[0, col] = dict(id=f'0/{col}', row=0, col=col, district='fixture',
                                        bbox_yx=[0,col*96,96,(col+1)*96],
                                        accepted_text='fixed fixture ' + str(col), neighbours=[])
        flags = np.zeros((2,96,96), np.uint32)
        flags[0,5,93:] = [1,3,0]
        flags[1,5,:3] = [7,1,1]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'cells.npz'
            np.savez(path, cells=flags, block_yx=[[0,0],[0,1]])
            with patch('world_model.lp_level_plain_bindings.checked', return_value=path):
                fields, source = rules.window([5,93,6,99])
                np.testing.assert_array_equal(fields['accepted_level_plain'],[[1,0,0,0,1,1]])
                np.testing.assert_array_equal(fields['reserved_level_plain'],[[0,1,0,1,0,0]])
                self.assertEqual([r['eligible_cells'] for r in source['treatments']], [1,2])
                self.assertEqual([r['accepted_text'] for r in source['treatments']], ['fixed fixture 0','fixed fixture 1'])
                outside, empty = rules.window([5,220,6,221])
                self.assertFalse(outside['accepted_level_plain'].any())
                self.assertEqual(empty['treatments'],[])

    def test_water_and_drawn_features_cannot_be_displaced(self):
        land = np.ones((2,2),bool)
        fields = dict(land=land, named_lake_id=land*0, bound_bits=land*0, mega_river_guide=~land,
                      adjoining_plain_blend=~land, ruled_terrain_form=land*0)
        require_compatible(land, fields)
        for name in fields:
            with self.subTest(name=name):
                protected = dict(fields)
                protected[name] = ~land if name == 'land' else land
                with self.assertRaisesRegex(ContractError,'overlaps'):
                    require_compatible(land, protected)
