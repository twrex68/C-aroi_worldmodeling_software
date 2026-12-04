"""Shared functions for the registry of authored obligations (LP sheet, version 1). Read-only.

Used by check_region.py (the check), lookup_place.py (what has the author said about this place)
and obligations_gate.py (the launcher gate).
"""
import hashlib
import io
import json
import os
import re

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SHAPE = (7572, 8192)  # LP native sheet
SHEETS = ('lp', 'alturasia', 'arisca_ulthwain', 'ela_tarem', 'farhold_group', 'kal_torith', 'kal_ushar', 'karas_guran', 'kethara',
          'maris', 'polnaria', 'sironia', 'world')  # sheet names as the registry rows spell them
RF1 = 'v3_new_world/modeling/intermediates/rf1/'
UNCARRIED = {'NOT_CARRIED', 'STAGED_CONTROL', 'DESIGN_PAYLOAD', 'RULING_ONLY', 'HYDROLOGY_LAYER'}
RULES = {'STANDING_RULE'}
LAT0, DLAT, LON0, DLON = 81.6445, 0.012243, 17.2889, 0.012311  # LP sheet registration (control file, R138 note)


def read_json(path, encoding='utf-8'):
    with open(path, encoding=encoding) as f:
        return json.load(f)


class Registry:
    def __init__(self, root, registry_path=None):
        self.root = root
        self.rows = read_json(registry_path or os.path.join(HERE, 'REGISTRY.json'))['obligations']
        self._cache = {}
        self._packed_masks = {}

    # ---- file access ----
    def load(self, path):
        p = os.path.join(self.root, path)
        if p not in self._cache:
            self._cache[p] = np.load(p)
        return self._cache[p]

    def _label_field(self, path, field):
        # np.load caches the NPZ handle only. Multiple basins and classes share each field.
        key = (path, field)
        if key not in self._cache:
            self._cache[key] = self.load(path)[field]
        return self._cache[key]

    def districts(self):
        if 'dj' not in self._cache:
            d = RF1 + 'districts_20260920_v9/'
            self._cache['dj'] = read_json(os.path.join(self.root, d + 'lp_districts.json'), 'utf-8-sig')
            self._cache['inst'] = self.load(d + 'lp_districts.npz')['instance']
        return self._cache['dj'], self._cache['inst']

    # ---- masks ----
    @staticmethod
    def stamp(points, r):
        m = np.zeros(SHAPE, bool)
        p = np.unique(np.round(np.asarray(points)).astype(int), axis=0)
        for y, x in p:
            if 0 <= y < SHAPE[0] and 0 <= x < SHAPE[1]:
                m[max(y - r, 0):y + r + 1, max(x - r, 0):x + r + 1] = True
        return m

    def instance_mask(self, names):
        dj, inst = self.districts()
        bp = int(dj['block_px'])
        m = np.zeros(SHAPE, bool)
        for name in names:
            k = next((i for i, r in enumerate(dj['instances'], 1) if r['district_instance_id'] == name), None)
            if k is None:
                raise KeyError('unknown instance ' + name)
            for yb, xb in zip(*np.nonzero(inst == k)):
                m[yb * bp:(yb + 1) * bp, xb * bp:(xb + 1) * bp] = True
        return m

    def _place_sparse_cells(self, loc, mask):
        """Place row/column pairs from a native sheet or a registered local crop."""
        if ('origin_yx' in loc) != ('shape' in loc):
            raise ValueError('sparse crop needs both origin_yx and shape')
        origin = loc.get('origin_yx', (0, 0))
        shape = loc.get('shape', SHAPE)
        for pair in (origin, shape):
            if not isinstance(pair, (list, tuple)) or len(pair) != 2 or any(type(v) is not int for v in pair):
                raise ValueError('sparse crop origin and shape must be integer pairs')
        for start, size, limit in zip(origin, shape, SHAPE):
            if start < 0 or size <= 0 or start + size > limit:
                raise ValueError('sparse crop outside LP sheet')

        if 'sha256' in loc:
            with open(os.path.join(self.root, loc['path']), 'rb') as f:
                data = f.read()
            if hashlib.sha256(data).hexdigest() != loc['sha256']:
                raise ValueError('sparse cell payload hash mismatch: ' + loc['path'])
            with np.load(io.BytesIO(data), allow_pickle=False) as z:
                y, x = z['cell_y'], z['cell_x']
        else:
            z = self.load(loc['path'])
            y, x = z['cell_y'], z['cell_x']
        if y.ndim != 1 or x.shape != y.shape:
            raise ValueError('sparse cell coordinates must be equal-length vectors')
        for axis, limit in zip((y, x), shape):
            if axis.dtype.kind not in 'iu' or (axis.size and (axis.min() < 0 or axis.max() >= limit)):
                raise ValueError('sparse cell coordinates must be integers inside the crop')
        y0, x0 = origin
        window = mask[y0:y0 + shape[0], x0:x0 + shape[1]]
        window[y, x] = True
        if np.count_nonzero(window) != y.size:
            raise ValueError('sparse cell payload contains duplicate coordinates')

    def locator_mask(self, loc):
        return np.unpackbits(self._packed_locator(loc), axis=1, count=SHAPE[1]).view(np.bool_)

    def _place_islands(self, loc, mask):
        """Recover inventory v3's 8-connected dry components within their native bounds."""
        from scipy import ndimage

        classes = self._label_field(loc['path'], 'cls')
        lakes = self._label_field(loc['path'], 'lake_id')
        for island in loc['islands']:
            y0, x0, y1, x1 = island['bbox']
            # A halo distinguishes the inventoried island from a larger body crossing the box.
            top, left = max(0, y0 - 1), max(0, x0 - 1)
            window = np.s_[top:y1 + 1, left:x1 + 1]
            dry = ~np.isin(classes[window], (0, 1, 2, 3)) & (lakes[window] == 0)
            labels, _ = ndimage.label(dry, structure=np.ones((3, 3), bool))
            bounds = (slice(y0 - top, y1 - top), slice(x0 - left, x1 - left))
            hits = [i for i, box in enumerate(ndimage.find_objects(labels), 1)
                    if box == bounds and np.count_nonzero(labels[box] == i) == island['pixels']]
            if len(hits) != 1:
                raise ValueError('island geometry differs from native inventory: ' + island['id'])
            mask[y0:y1, x0:x1] |= labels[bounds] == hits[0]

    def _packed_locator(self, loc):
        # A native mask is 62 million cells. Cache one bit per cell, including for unions.
        key = json.dumps(loc, sort_keys=True)
        if key in self._packed_masks:
            return self._packed_masks[key]
        if loc['type'] == 'any_of':
            members = loc['locators']
            if not isinstance(members, list) or not members:
                raise ValueError('any_of needs a nonempty list of locators')
            packed = self._packed_locator(members[0]).copy()
            for member in members[1:]:
                packed |= self._packed_locator(member)
        else:
            packed = np.packbits(self._render_locator(loc), axis=1)
        self._packed_masks[key] = packed
        return packed

    def _render_locator(self, loc):
        t = loc['type']
        m = np.zeros(SHAPE, bool)
        if t == 'bbox':
            y0, x0, y1, x1 = loc['yxyx']
            m[y0:y1, x0:x1] = True
        elif t == 'bboxes':
            for y0, x0, y1, x1 in loc['yxyx_list']:
                m[y0:y1, x0:x1] = True
        elif t == 'npz_mask':
            m = self.load(loc['path'])[loc['key']] > 0
        elif t == 'npy_crop':
            a = self.load(loc['path'])
            y0, x0 = loc['origin_yx']
            m[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a
        elif t == 'partition_class':
            m = np.isin(self._label_field(loc['path'], 'cls'), loc['classes'])
        elif t == 'partition_lake':
            m = np.isin(self._label_field(loc['path'], 'lake_id'), loc['lake_ids'])
        elif t == 'npz_label':
            labels = self._label_field(loc['path'], loc['key'])
            values = loc['values']
            m = labels == values[0] if len(values) == 1 else np.isin(labels, values)
        elif t == 'label_boundary':
            a = self.load(loc['path'])
            e = np.zeros(SHAPE, bool)
            e[:, 1:] |= (a[:, 1:] != a[:, :-1]) & (a[:, 1:] > 0) & (a[:, :-1] > 0)
            e[1:, :] |= (a[1:, :] != a[:-1, :]) & (a[1:, :] > 0) & (a[:-1, :] > 0)
            m = self.stamp(np.argwhere(e), loc['buffer_px'])
        elif t == 'instance':
            m = self.instance_mask(loc['ids'])
        elif t == 'cold_district_blocks':
            blocks = self.load(loc['path'])
            eligible = np.isin(blocks['instance'], loc['values']) & (np.abs(blocks['lat_blk']) > loc['abs_lat_gt'])
            size = loc['block_px']
            for by, bx in zip(*np.nonzero(eligible)):
                m[by * size:(by + 1) * size, bx * size:(bx + 1) * size] = True
        elif t == 'island_footprints':
            self._place_islands(loc, m)
        elif t == 'courses_json':
            d = read_json(os.path.join(self.root, loc['path']))
            pts = np.concatenate([np.asarray(f['course_native_yx'], float) for f in d['features'] if f.get('course_native_yx')])
            m = self.stamp(pts, loc['buffer_px'])
        elif t == 'points_npz':
            m = self.stamp(np.asarray(self.load(loc['path'])[loc['key']], float), loc['buffer_px'])
        elif t == 'cells_npz':
            self._place_sparse_cells(loc, m)
        else:
            raise ValueError('unknown locator type ' + t)
        return m

    # ---- regions ----
    def region_mask(self, spec):
        """spec: {'bbox': [y0, x0, y1, x1]} or {'instance': 'LP-E024'} or {'locator': {...}} on sheet lp."""
        if 'bbox' in spec:
            y0, x0, y1, x1 = [int(v) for v in spec['bbox']]
            m = np.zeros(SHAPE, bool)
            m[y0:y1, x0:x1] = True
            return m, 'bbox %d,%d to %d,%d' % (y0, x0, y1, x1)
        if 'instance' in spec:
            return self.instance_mask([spec['instance']]), 'instance ' + spec['instance']
        if 'locator' in spec:
            return self.locator_mask(spec['locator']), spec.get('label', 'locator')
        raise ValueError('region needs bbox, instance or locator')

    def check(self, spec, accept=()):
        """Return a result dict. 'passed' is False when the region overlaps an uncarried current obligation."""
        region, label = self.region_mask(spec)
        n = int(np.count_nonzero(region))
        region_bits = np.packbits(region, axis=1)
        del region
        rows = np.flatnonzero(region_bits.any(axis=1))
        cols = np.flatnonzero(region_bits.any(axis=0))
        window = (slice(rows[0], rows[-1] + 1), slice(cols[0], cols[-1] + 1)) if n else (slice(0, 0), slice(0, 0))
        region_bits = region_bits[window]
        accept = set(accept)
        hits, untested, unresolved_routes = [], [], []
        for o in self.rows:
            if o['status'] != 'CURRENT' or 'lp' not in o['sheets']:
                continue
            if o.get('routing', {}).get('corridor_status') == 'unresolved':
                unresolved_routes.append(o['obligation_id'])
            if not o['locator']:
                untested.append(o['obligation_id'])
                continue
            shared_bits = self._packed_locator(o['locator'])[window] & region_bits
            c = int(np.bitwise_count(shared_bits).sum())
            if c:
                hits.append((o, c))
        out = []
        for o, c in hits:
            if o['obligation_id'] in accept:
                flag = 'ACCEPTED'
            elif o['carrier'] in UNCARRIED:
                flag = 'BLOCK'
            elif o['carrier'] in RULES:
                flag = 'rule'
            elif o['carrier'] == 'VERIFIED_PARTLY':
                flag = 'part'
            else:
                flag = 'ok'
            out.append(dict(flag=flag, obligation_id=o['obligation_id'], source_id=o['source_id'], date=o['date'],
                            carrier=o['carrier'], share_of_region=round(c / max(n, 1), 4), decision=o['decision'],
                            values=o['values'], author_verbatim=o['author_verbatim'], carrier_evidence=o['carrier_evidence'],
                            source_file=o['source_file'], source_line=o['source_line'],
                            author_quote_sources=o.get('author_quote_sources', [])))
        out.sort(key=lambda h: ({'BLOCK': 0, 'ACCEPTED': 1, 'part': 2, 'rule': 3, 'ok': 4}[h['flag']], h['date']))
        blocking = [h['obligation_id'] for h in out if h['flag'] == 'BLOCK']
        # Method rulings have no footprint. Report their text alongside located
        # constraints without manufacturing geographic coverage or clearance.
        unlocated_rules = [dict(obligation_id=o['obligation_id'], decision=o['decision'],
                                author_verbatim=o['author_verbatim'], date=o['date'],
                                source_file=o['source_file'], source_line=o['source_line'])
                           for o in self.rows if o['obligation_id'] in untested and o['carrier'] in RULES]
        return dict(sheet='lp', region=label, cells=n, overlapping=len(out), blocking=blocking, accepted=sorted(accept),
                    unlocated_standing_rules=unlocated_rules,
                    untested_without_locator=len(untested), untested_ids=untested,
                    unresolved_route_corridors=unresolved_routes, passed=not blocking, hits=out)


def native_from_latlon(lat, lon):
    return (LAT0 - lat) / DLAT, (lon - LON0) / DLON


def parse_place(reg, text):
    """Resolve a place name or coordinate to a region spec. Returns (spec, how)."""
    cw = read_json(os.path.join(HERE, 'CROSSWALK.json'))['names']
    t = text.strip()
    key = re.sub(r'[\s_]+', ' ', t).upper()
    if key in cw:
        e = cw[key]
        return dict(locator=e['locator'], label=e['canonical']), 'name: ' + e['canonical'] + ' (' + e['kind'] + ')'
    block = re.fullmatch(r'(?:LP\s*)?(\d+)\s*/\s*(\d+)', t, re.I)
    if block:
        row, column = map(int, block.groups())
        top, left = row * 96, column * 96
        if top >= SHAPE[0] or left >= SHAPE[1]:
            raise KeyError('that block is outside the LP sheet')
        return dict(bbox=[top, left, min(top + 96, SHAPE[0]), min(left + 96, SHAPE[1])]), \
            'native review block %d/%d (up to 96 by 96 cells)' % (row, column)
    m = re.fullmatch(r'\s*(-?\d+(?:\.\d+)?)\s*([NS])?\s*[, ]\s*(-?\d+(?:\.\d+)?)\s*([EW])?\s*', t, re.I)
    if m:
        a, ns, b, ew = float(m.group(1)), m.group(2), float(m.group(3)), m.group(4)
        if ns or ew or (abs(a) <= 90 and abs(b) <= 360 and '.' in t):
            lat = -a if (ns or '').upper() == 'S' else a
            lon = -b if (ew or '').upper() == 'W' else b
            y, x = native_from_latlon(lat, lon)
            how = 'latitude %.3f, longitude %.3f' % (lat, lon)
        else:
            y, x = a, b
            how = 'native pixel y %d, x %d' % (a, b)
        y, x = int(round(y)), int(round(x))
        if not (0 <= y < SHAPE[0] and 0 <= x < SHAPE[1]):
            raise KeyError('that point is outside the LP sheet')
        return dict(bbox=[max(y - 2, 0), max(x - 2, 0), y + 3, x + 3]), how + ' (5 by 5 cell box)'
    raise KeyError('no place named "%s" in the crosswalk; try an instance (LP-E024), range (LP-R05), region (LP-7), '
                   'basin (P4), lake name, island (LP-ISL-010), review block (16/25), or coordinates' % text)
