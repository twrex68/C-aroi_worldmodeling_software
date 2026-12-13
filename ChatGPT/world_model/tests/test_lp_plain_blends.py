"""D-110 spatial weights survive crop boundaries and cannot overwrite fixed geography."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from world_model.contracts import ContractError
from world_model.lp_plain_blends import EXPECTED_CODES, PlainBlends


def controls():
    return dict(schema='lp-adjoining-plain-blends-v1',authority='D-110',codes=EXPECTED_CODES,
        native_cells=5,block_width=96,native_shape=[7572,8192],weight_scale=10000,
        blocks=[dict(instance='first',block_y=0,block_x=0,cells=3,spans=[[18,93,96]],
                     weights=[[9000,1000,0,0,0,0],[7500,2500,0,0,0,0],[6000,4000,0,0,0,0]]),
                dict(instance='second',block_y=0,block_x=1,cells=2,spans=[[18,96,98]],
                     weights=[[3000,7000,0,0,0,0],[0,10000,0,0,0,0]])])


class LPPlainBlendTests(unittest.TestCase):
    def test_wide_and_nested_crops_recover_the_same_individual_weights(self):
        blends=PlainBlends(controls())
        larger=blends.window([17,91,20,100],np.ones((3,9),bool),np.zeros((3,9),np.uint8))
        sub=blends.window([18,94,19,98],np.ones((1,4),bool),np.zeros((1,4),np.uint8))
        for key in larger:
            np.testing.assert_array_equal(sub[key],larger[key][1:2,3:7])
        np.testing.assert_array_equal(sub['adjoining_plain_weights'][0,:,0],[7500,6000,3000,0])
        self.assertTrue(larger['adjoining_plain_blend'][1,2:7].all())
        self.assertEqual(larger['adjoining_plain_blend'].sum(),5)
        self.assertTrue((larger['adjoining_plain_weights'][~larger['adjoining_plain_blend']]==0).all())

    def test_rejects_overlap_and_malformed_weight_vectors(self):
        box=[18,94,19,95]
        blend=PlainBlends(controls())
        for wet_or_bound in ((False,0),(True,4)):
            with self.assertRaisesRegex(ContractError,'conflict'):
                blend.window(box,np.full((1,1),wet_or_bound[0]),np.full((1,1),wet_or_bound[1]))
        for replacement in ([10000]*6,[-1,10001,0,0,0,0],[10000,0]):
            data=controls()
            data['blocks'][0]['weights']=[replacement]*3
            with self.assertRaisesRegex(ContractError,'weights'):
                PlainBlends(data)
        data=controls()
        data['blocks'][0]['spans']=[[18,93,95],[18,94,95]]
        with self.assertRaisesRegex(ContractError,'spans'):
            PlainBlends(data)

    def test_changed_selector_refused_even_for_a_well_formed_file(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)
            source=root/'control.json'
            source.write_text(json.dumps(controls()))
            ref=dict(path=source.name,sha256=hashlib.sha256(source.read_bytes()).hexdigest())
            PlainBlends.load(root,ref)
            source.write_text(source.read_text()+'\n')
            with self.assertRaisesRegex(ContractError,'Changed'):
                PlainBlends.load(root,ref)
