"""Read a verified multi-part receiving control pack without merging arrays.

Each part and feature key has one explicit identity. The legacy NPZ/JSON pair
remains supported. Out-of-window points are refused for the complete-pack path
until terrain-context support exists; they must never become clipped edge cuts.
"""
import json
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, file_identity


def checked(ref):
    path = ROOT / ref['path']
    actual = file_identity(path)
    if actual['sha256'] != ref['sha256'] or ('bytes' in ref and actual['bytes'] != ref['bytes']):
        raise ValueError('Control-pack dependency differs: ' + ref['path'])
    return path


class ControlPack:
    def __init__(self, manifest):
        if manifest['schema'] != 'carrand-receiving-control-pack-v1' or not manifest['passed']:
            raise ValueError('Unverified receiving control pack')
        self._keys = {}; self._current_path = None; self._archive = None
        features = []
        for part in manifest['parts']:
            path = checked(part['payload'])
            data = json.loads(checked(part['control']).read_text(encoding='utf-8'))
            expected = []
            for feat in data['features']:
                for suffix in ('centre_y', 'centre_x', 'centre_frac'):
                    key = feat['id'] + '__' + suffix
                    if key in self._keys:
                        raise ValueError('Duplicate receiving feature key: ' + key)
                    expected.append(key); self._keys[key] = path
            with np.load(path, allow_pickle=False) as archive:
                if set(archive.files) != set(expected):
                    raise ValueError('Unexpected or missing receiving array keys')
            features.extend(data['features'])
        if len(features) != manifest['feature_count']:
            raise ValueError('Incomplete receiving control pack')
        self.files = tuple(self._keys)
        self.design = dict(schema_version=2, features=features, width_convention='full_width')

    def __getitem__(self, key):
        path = self._keys[key]
        if self._current_path != path:
            self.close()
            self._archive = np.load(path, allow_pickle=False)
            self._current_path = path
        return self._archive[key]

    def close(self):
        if self._archive is not None:
            self._archive.close()
        self._archive = None; self._current_path = None


def open_control(path):
    path = Path(path)
    if path.suffix.lower() == '.npz':
        return np.load(path, allow_pickle=False), json.loads(path.with_suffix('.json').read_text(encoding='utf-8')), False
    record = json.loads(path.read_text(encoding='utf-8'))
    pack = ControlPack(record)
    return pack, pack.design, True


def require_supported_centres(cy, cx, shape, feature_id):
    """Refuse incomplete feature terrain context instead of edge clamping.

The consumer's capping and monotonicity operations need the full feature's
terrain. Filtering centres alone would lose that upstream context. This guard
does not pretend to implement a tiled equivalent of those global operations.
"""
    h, w = shape
    if not (np.isfinite(cy).all() and np.isfinite(cx).all()):
        raise ValueError('Nonfinite receiving control centres: ' + feature_id)
    iy, ix = np.round(cy), np.round(cx)
    if np.any((iy < 0) | (iy >= h) | (ix < 0) | (ix >= w)):
        raise ValueError('Receiving feature lacks complete terrain context; edge clamping forbidden: ' + feature_id)
