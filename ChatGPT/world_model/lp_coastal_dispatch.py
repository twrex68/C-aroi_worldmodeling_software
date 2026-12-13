"""Read exact LP district and island dispatch fields outside the original district blocks."""
from pathlib import Path

import numpy as np

from .contracts import ContractError
from .safe_io import file_identity, load_json


BLOCK = 96
SHAPE = (7572, 8192)
TYPE = np.dtype([
    ('native_class', 'u1'), ('component', '<u2'), ('district', 'u1'),
    ('island', '<u2'), ('range_id', '<u2'), ('rough_id', '<u2'),
    ('geology', 'u1'), ('sea_face', 'u1'),
])
OFF_FOOTPRINT, INVENTORIED_ISLAND, RECORDED_DISTRICT, HISTORIC_ISLAND, UNRESOLVED = range(5)
# Effective district provenance. Physical native and authored masks always remain available.
NO_DISTRICT, STORED_DISTRICT, MATCHED_CONTACT, CURRENT_CONTACT, TIED_CONTACT = range(5)


def primary_roles(fields):
    """Choose the most specific documented dispatch scope while retaining all overlay fields."""
    role = np.zeros(fields.shape, dtype=np.uint8)
    role[fields['native_class'] >= 4] = UNRESOLVED
    role[fields['component'] > 0] = HISTORIC_ISLAND
    role[fields['district'] > 0] = RECORDED_DISTRICT
    role[fields['island'] > 0] = INVENTORIED_ISLAND
    return role


class CoastDispatch:
    """One lookup for multi-district coast and island windows. Off-footprint zeros carry no owner."""

    def __init__(self, index_path):
        self.index = load_json(Path(index_path))
        if self.index['schema'] != 'lp-dry-coast-dispatch-v1':
            raise ContractError('Unexpected LP coastal dispatch geometry')
        self.path = Path(index_path).with_name('FACES.npz')
        if file_identity(self.path)['sha256'] != self.index['face_sha256']:
            raise ContractError('LP coastline/district dispatch masks changed')
        self.keys = {tuple(row['block_yx']) for row in self.index['windows']}

    def window(self, box):
        a, b, c, d = box
        if not (0 <= a < c <= SHAPE[0] and 0 <= b < d <= SHAPE[1]):
            raise ContractError('LP native half-open bounds required')
        result = np.zeros((c-a, d-b), dtype=TYPE)
        with np.load(self.path, allow_pickle=False) as archive:
            for y in range(a//BLOCK, (c-1)//BLOCK+1):
                for x in range(b//BLOCK, (d-1)//BLOCK+1):
                    if (y, x) not in self.keys:
                        continue
                    block = archive[f'b{y}_{x}']
                    top, left = y*BLOCK, x*BLOCK
                    size = (min(BLOCK, SHAPE[0]-top), min(BLOCK, SHAPE[1]-left))
                    if block.dtype != TYPE or block.shape != size:
                        raise ContractError('Unexpected coastal dispatch block shape or fields')
                    y0, x0 = max(a, top), max(b, left)
                    y1, x1 = min(c, top+size[0]), min(d, left+size[1])
                    result[y0-a:y1-a, x0-b:x1-b] = block[y0-top:y1-top, x0-left:x1-left]
        return result


class CoastalDistricts:
    """Transfer the current dry-contact decisions and original per-cell controls as one runtime lookup."""

    def __init__(self, coast, rule_index):
        self.coast = coast
        metadata = load_json(Path(rule_index))
        if (metadata['schema'] != 'lp-current-district-contact-v1' or
                metadata['face_sha256'] != coast.index['face_sha256']):
            raise ContractError('LP current contacts belong to different source faces')
        path = Path(rule_index).with_name('CONTACTS.npz')
        if file_identity(path)['sha256'] != metadata['contact_sha256']:
            raise ContractError('LP current district contacts changed')
        with np.load(path, allow_pickle=False) as payload:
            self.contacts = payload['native_y_x_district_method']
        if self.contacts.dtype != np.uint16 or self.contacts.ndim != 2 or self.contacts.shape[1] != 4:
            raise ContractError('Unexpected current LP district contacts')

    def window(self, box):
        fields = self.coast.window(box)
        district = fields['district'].copy()
        source = np.where(district != 0, STORED_DISTRICT, NO_DISTRICT).astype(np.uint8)
        a, b, c, d = box
        yy, xx, owners, methods = self.contacts.T
        use = (yy >= a) & (yy < c) & (xx >= b) & (xx < d)
        iy, ix = yy[use]-a, xx[use]-b
        if (np.any(primary_roles(fields)[iy, ix] != UNRESOLVED) or
                np.any(owners[use] == 0) or np.any(owners[use] > 255) or
                not np.all(np.isin(methods[use], (MATCHED_CONTACT, CURRENT_CONTACT, TIED_CONTACT)))):
            raise ContractError('Current LP district contacts conflict with the stored ownership fields')
        district[iy, ix] = owners[use]
        source[iy, ix] = methods[use]
        return fields, district, source
