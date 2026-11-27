"""Sparse native landform assignments for the eight D-111 LP review patches."""
import numpy as np

from .contracts import ContractError
from .lp_terrain_bindings import NATIVE_SHAPE, checked_sha, source_mask
from .safe_io import load_json, resolve_asset


FORM_NAMES = {
    '1': 'lone mountain',
    '2': 'lone mountain/hill country',
    '3': 'hill country',
    '4': 'southern edge of Riftlands turning to plains',
}
BLOCK_WIDTH = 96


class RuledTerrainPatches:
    def __init__(self, document):
        if (document.get('schema') != 'lp-ruled-terrain-patches-v1'
                or document.get('authority') != 'D-111' or document.get('codes') != FORM_NAMES
                or document.get('native_shape') != list(NATIVE_SHAPE) or document.get('block_width') != BLOCK_WIDTH):
            raise ContractError('Unrecognized LP terrain patch controls')
        self.blocks = {}
        total = 0
        for block in document['blocks']:
            by, bx = block['block_y'], block['block_x']
            code = block['form_code']
            if (type(by) is not int or type(bx) is not int or min(by,bx) < 0 or (by,bx) in self.blocks
                    or type(code) is not int or str(code) not in FORM_NAMES):
                raise ContractError('Invalid terrain patch address or form')
            top, left = by*BLOCK_WIDTH, bx*BLOCK_WIDTH
            h, w = min(BLOCK_WIDTH,NATIVE_SHAPE[0]-top), min(BLOCK_WIDTH,NATIVE_SHAPE[1]-left)
            if min(h,w) <= 0:
                raise ContractError('Terrain patch outside native LP')
            mask = source_mask(block['rows'],(h,w))
            count = int(mask.sum())
            if count == 0 or count != block['cells']:
                raise ContractError('Terrain patch span count disagrees with control')
            self.blocks[by,bx] = (code,mask)
            total += count
        if total != document['native_cells']:
            raise ContractError('Terrain patch total disagrees with control')

    @classmethod
    def load(cls, root, reference):
        path = resolve_asset(root,reference['path'])
        checked_sha(path,reference['sha256'])
        return cls(load_json(path))

    def intersect(self, box):
        y0,x0,y1,x1 = box
        for (by,bx),(code,mask) in self.blocks.items():
            top,left = by*BLOCK_WIDTH,bx*BLOCK_WIDTH
            y,x = max(y0,top),max(x0,left)
            end_y,end_x = min(y1,top+mask.shape[0]),min(x1,left+mask.shape[1])
            if y < end_y and x < end_x:
                part = mask[y-top:end_y-top, x-left:end_x-left]
                if part.any():
                    yield code, np.s_[y-y0:end_y-y0, x-x0:end_x-x0], part

    def window(self, box, land, bound_bits, plain_blends):
        y0,x0,y1,x1 = box
        forms = np.zeros((y1-y0,x1-x0),np.uint8)
        if (any(a.shape != forms.shape for a in (land,bound_bits,plain_blends))
                or land.dtype != bool or plain_blends.dtype != bool):
            raise ContractError('Terrain patch and existing control windows must agree')
        for code,region,mask in self.intersect(box):
            forms[region][mask] = code
        if np.any((forms != 0) & (~land | (bound_bits != 0) | plain_blends)):
            raise ContractError('D-111 terrain patch conflicts with water, ruled geology or a plain transition')
        return forms
