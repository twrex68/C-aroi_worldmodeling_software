"""D-115 level-plain assignments on the signed native geographic footprint."""
from pathlib import Path

import numpy as np

from .contracts import ContractError
from .district_carver import LEVEL_PLAIN_FORM, LEVEL_PLAIN_PROFILE, LEVEL_PLAIN_PROFILE_SHA256
from .lp_plain_blends import BLOCK_SIZE
from .safe_io import file_identity, load_json


MODEL = Path(__file__).resolve().parent
MANIFEST = ('evidence/pa27/accept_r1/out/ACCEPTED.json',
            '69c4b3ec280b398c213b1947f9a9d0671ea527b57b886133caac287b251327cd')
MASKS = ('evidence/bi27/blocks_r2/out/BLOCK_MASKS.npz',
         '5d100ef4698c47b74c7ab53045b2bf23bdf2ca1286c11a1985fbe09b22b5762d')


def checked(source):
    path = MODEL / source[0]
    if file_identity(path)['sha256'] != source[1]:
        raise ContractError('Changed accepted LP level-plain input: ' + source[0])
    return path


class AcceptedPlains:
    def __init__(self):
        self.manifest = load_json(checked(MANIFEST))
        if (self.manifest['decision'] != 'D-115' or self.manifest['summary']['accepted'] != 225
                or self.manifest['source_mask_sha256'] != MASKS[1]):
            raise ContractError('Unrecognized LP level-plain acceptance and masks')
        self.blocks = {(r['row'], r['col']): r for r in self.manifest['blocks']}

    def intersect(self, box):
        top, left, bottom, right = box
        for by in range(top // BLOCK_SIZE, (bottom - 1) // BLOCK_SIZE + 1):
            for bx in range(left // BLOCK_SIZE, (right - 1) // BLOCK_SIZE + 1):
                row = self.blocks.get((by, bx))
                if row is not None:
                    yield row

    def window(self, box):
        """Return separate native footprints for ordinary and specifically governed plain."""
        top, left, bottom, right = box
        eligible = np.zeros((bottom-top, right-left), dtype=bool)
        reserved = np.zeros_like(eligible)
        treatments = []
        rows = list(self.intersect(box))
        if rows:
            with np.load(checked(MASKS), allow_pickle=False) as archive:
                keys = {tuple(key): i for i, key in enumerate(archive['block_yx'])}
                flags = archive['cells']
            if set(keys) != set(self.blocks) or flags.shape != (len(keys), BLOCK_SIZE, BLOCK_SIZE):
                raise ContractError('Accepted level-plain blocks differ from their native masks')
            for row in rows:
                y, x, y1, x1 = row['bbox_yx']
                y0, x0 = max(top, y), max(left, x)
                y1, x1 = min(bottom, y1), min(right, x1)
                dest = np.s_[y0-top:y1-top, x0-left:x1-left]
                cells = flags[keys[row['row'], row['col']], y0-y:y1-y, x0-x:x1-x]
                eligible[dest] = cells == 1
                reserved[dest] = cells > 1
                treatments.append(dict(id=row['id'], district=row['district'], bbox_yx=row['bbox_yx'],
                                       accepted_text=row['accepted_text'], neighbours=row['neighbours'],
                                       eligible_cells=int(eligible[dest].sum()), reserved_plain_cells=int(reserved[dest].sum())))
        provenance = dict(authority='D-115', manifest_sha256=MANIFEST[1], mask_sha256=MASKS[1],
                          form=LEVEL_PLAIN_FORM, scalar_profile=LEVEL_PLAIN_PROFILE,
                          scalar_profile_sha256=LEVEL_PLAIN_PROFILE_SHA256, treatments=treatments)
        return dict(accepted_level_plain=eligible, reserved_level_plain=reserved), provenance

def require_compatible(eligible, fields):
    protected = (~fields['land'] | (fields['named_lake_id'] != 0) | (fields['bound_bits'] != 0)
                 | fields['adjoining_plain_blend'] | (fields['ruled_terrain_form'] != 0))
    if 'mega_river_guide' in fields:
        protected |= fields['mega_river_guide'] != 0
    if np.any(eligible & protected):
        raise ContractError('An accepted level-plain cell overlaps existing terrain or water controls')
