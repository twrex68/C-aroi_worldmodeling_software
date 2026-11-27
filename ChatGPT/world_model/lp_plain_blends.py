"""Read the signed D-110 per-cell admixture of adjoining plain forms."""
from pathlib import Path

import numpy as np

from .contracts import ContractError
from .lp_terrain_bindings import NATIVE_SHAPE
from .safe_io import file_identity, load_json, resolve_asset


EXPECTED_CODES = {
    '1':'A1 rolling', '2':'A2 lowland', '3':'level interior', '4':'A4 wet coastal',
    '5':'A5 mountain plain', '6':'adjoining plain (subtype unconfirmed)',
}
BLOCK_SIZE = 96
WEIGHT_TOTAL = 10_000


class PlainBlends:
    def __init__(self, document):
        if (document.get('schema') != 'lp-adjoining-plain-blends-v1' or document.get('authority') != 'D-110'
                or document.get('codes') != EXPECTED_CODES or document.get('block_width') != BLOCK_SIZE
                or document.get('weight_scale') != WEIGHT_TOTAL or document.get('native_shape') != list(NATIVE_SHAPE)):
            raise ContractError('Unrecognized LP adjoining-plain controls or form codes')
        self.blocks = {}
        total = 0
        for block in document['blocks']:
            by, bx = block['block_y'], block['block_x']
            spans = block['spans']
            if (type(by) is not int or type(bx) is not int or min(by,bx)<0 or (by,bx) in self.blocks
                    or not spans or type(block['cells']) is not int):
                raise ContractError('Invalid or repeated LP adjoining-plain block')
            weights = np.asarray(block['weights'])
            if (weights.shape != (block['cells'], len(EXPECTED_CODES)) or weights.dtype.kind not in 'iu'
                    or (weights < 0).any() or (weights > WEIGHT_TOTAL).any()
                    or not (weights.sum(axis=1) == WEIGHT_TOTAL).all()):
                raise ContractError('Invalid adjoining-plain weights')
            weights = weights.astype(np.uint16)
            count = 0
            runs = []
            last_y, last_end = -1, -1
            for y, x0, x1 in spans:
                if (not all(type(i) is int for i in (y,x0,x1)) or y//BLOCK_SIZE != by
                        or y >= NATIVE_SHAPE[0] or not bx*BLOCK_SIZE <= x0 < x1 <= min((bx+1)*BLOCK_SIZE,NATIVE_SHAPE[1])
                        or y < last_y or (y == last_y and x0 < last_end)):
                    raise ContractError('Invalid or overlapping adjoining-plain cell spans')
                end = count + x1-x0
                runs.append((y,x0,x1,weights[count:end]))
                count, last_y, last_end = end, y, x1
            if count != len(weights):
                raise ContractError('Adjoining-plain spans and weights cover different cell counts')
            self.blocks[by,bx] = runs
            total += count
        if total != document.get('native_cells'):
            raise ContractError('Adjoining-plain native cell total differs from its spans')

    @classmethod
    def load(cls, root, reference):
        path = resolve_asset(Path(root),reference['path'])
        if file_identity(path)['sha256'] != reference['sha256']:
            raise ContractError('Changed D-110 adjoining-plain controls')
        return cls(load_json(path))

    def intersect(self, box):
        top, left, bottom, right = box
        for (by,bx), runs in self.blocks.items():
            if (by+1)*BLOCK_SIZE <= top or by*BLOCK_SIZE >= bottom:
                continue
            if (bx+1)*BLOCK_SIZE <= left or bx*BLOCK_SIZE >= right:
                continue
            for y, x0, x1, weights in runs:
                first,last = max(x0,left),min(x1,right)
                if top <= y < bottom and first < last:
                    yield y-top, slice(first-left,last-left), weights[first-x0:last-x0]

    def window(self, box, land, bound_bits):
        if (land.shape != (box[2]-box[0],box[3]-box[1]) or land.dtype != np.bool_
                or bound_bits.shape != land.shape or bound_bits.dtype.kind not in 'iu'):
            raise ContractError('Adjoining plain requires matching land and geology windows')
        weights = np.zeros((*land.shape,len(EXPECTED_CODES)),np.uint16)
        selected = np.zeros(land.shape,bool)
        for y, extent, segment in self.intersect(box):
            if not land[y,extent].all() or bound_bits[y,extent].any():
                raise ContractError('D-110 adjoining-plain pixels conflict with water or ruled geology')
            weights[y,extent] = segment
            selected[y,extent] = True
        return dict(adjoining_plain_blend=selected, adjoining_plain_weights=weights)
