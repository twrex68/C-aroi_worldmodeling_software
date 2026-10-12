"""Explicit receiving-only treatment of verified obsolete seal cells.

The original protection field stays unchanged. Native erosion/glaciation still
holds it; only the exact bound receiving controls may use the separate mask.
"""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, file_identity
from carrand_control_pack_v1 import ControlPack

MASK = 'carrand_receiving_seal_release'
SIGNATURE = 'carrand_receiving_seal_contract_sha256'


def load(path):
    path = Path(path)
    record = json.loads(path.read_text(encoding='utf-8'))
    if record['schema'] != 'carrand-receiving-seal-contract-v1' or not record['passed']:
        raise ValueError('Unverified receiving-seal contract')
    values = np.asarray(record['release_global_native_index'], np.int64)
    h, w = record['native_shape']
    if values.ndim != 1 or not len(values) or not np.all(np.diff(values) > 0) or values[0] < 0 or values[-1] >= h * w:
        raise ValueError('Invalid receiving-seal index set')
    return record, file_identity(path)['sha256']


def index_mask(record, shape, origin):
    y0, x0 = origin; h, w = shape; full_h, full_w = record['native_shape']
    if not (0 <= y0 < y0 + h <= full_h and 0 <= x0 < x0 + w <= full_w):
        raise ValueError('Receiving-seal window outside registered native grid')
    indices = np.asarray(record['release_global_native_index'], np.int64)
    yy, xx = indices // full_w - y0, indices % full_w - x0
    selected = (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w)
    mask = np.zeros(shape, bool); mask[yy[selected], xx[selected]] = True
    return mask


def attach_source(fields, cls, raw_protect, lake_id, origin, path):
    if not path:
        return fields, None
    record, signature = load(path)
    mask = index_mask(record, cls.shape, origin)
    if not (raw_protect.shape == lake_id.shape == fields['protect'].shape == cls.shape):
        raise ValueError('Mismatched source seal fields')
    if np.any(mask & ((cls != 12) | (raw_protect != 1) | (lake_id != 0) | ~fields['protect'].astype(bool))):
        raise ValueError('Receiving release is not exclusively the original dry seal ring')
    out = dict(fields)
    out[MASK] = mask
    out[SIGNATURE] = np.asarray(signature)
    return out, dict(contract=str(path), sha256=signature, receiving_only_cells=int(mask.sum()),
                     native_protection_unchanged=True)


def from_fields(fields, window, cls, protect, lone_top, origin, path, control):
    if not path:
        return np.zeros(cls.shape, bool), None
    record, signature = load(path)
    if SIGNATURE not in fields or str(fields[SIGNATURE]) != signature or MASK not in fields:
        raise ValueError('Source field lacks the exact receiving-seal provenance')
    mask = np.asarray(fields[MASK][window], bool)
    if not np.array_equal(mask, index_mask(record, cls.shape, origin)):
        raise ValueError('Receiving-seal field differs from registered contract')
    if np.any(mask & ((cls != 12) | ~protect.astype(bool) | lone_top)):
        raise ValueError('Receiving-seal release conflicts with current protected semantics')
    supplied = Path(control)
    if 'control_manifest' in record:
        if file_identity(supplied)['sha256'] != record['control_manifest']['sha256']:
            raise ValueError('Receiving-seal contract is bound to a different full control pack')
        pack = ControlPack(json.loads(supplied.read_text(encoding='utf-8')))
        pack.close()  # Validate every immutable part before admitting any cell.
    else:
        for key, actual in [('control_npz', supplied), ('control_json', supplied.with_suffix('.json'))]:
            if file_identity(actual)['sha256'] != record[key]['sha256']:
                raise ValueError('Receiving-seal contract is bound to a different control pack')
    return mask, record


def admitted_domain(sculpt, extra, protect, lone_top, release, trunk, receiving, radius, gyy, gxx):
    # Match the actual receiving-only U-profile's nearest-trunk geometry.
    seeds = trunk & receiving & (~protect | release) & ~lone_top
    covered = np.zeros(trunk.shape, bool)
    if seeds.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~seeds, sampling=(float(np.median(gyy)), float(np.median(gxx))), return_indices=True)
        yy, xx = np.indices(trunk.shape)
        distance = np.hypot((yy-iy)*gyy, (xx-ix)*gxx)
        covered = (distance < radius[iy, ix]) | seeds
    if np.any(release & (~covered | lone_top)):
        raise ValueError('Receiving profile does not cover every proposed seal cell')
    return sculpt | ((extra | release) & ~(protect & ~release) & ~lone_top)
