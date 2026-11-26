"""Shared functions for the registry of authored obligations (LP sheet, version 1). Read-only.

Used by check_region.py (the check), lookup_place.py (what has the author said about this place)
and obligations_gate.py (the launcher gate).
"""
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
        self._masks = {}

    # ---- file access ----
    def load(self, path):
        p = os.path.join(self.root, path)
        if p not in self._cache:
            self._cache[p] = np.load(p)
        return self._cache[p]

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

    def locator_mask(self, loc):
        key = json.dumps(loc, sort_keys=True)
        if key in self._masks:
            return self._masks[key]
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
            m = np.isin(self.load(loc['path'])['cls'], loc['classes'])
        elif t == 'partition_lake':
            m = np.isin(self.load(loc['path'])['lake_id'], loc['lake_ids'])
        elif t == 'npz_label':
            m = np.isin(self.load(loc['path'])[loc['key']], loc['values'])
        elif t == 'label_boundary':
            a = self.load(loc['path'])
            e = np.zeros(SHAPE, bool)
            e[:, 1:] |= (a[:, 1:] != a[:, :-1]) & (a[:, 1:] > 0) & (a[:, :-1] > 0)
            e[1:, :] |= (a[1:, :] != a[:-1, :]) & (a[1:, :] > 0) & (a[:-1, :] > 0)
            m = self.stamp(np.argwhere(e), loc['buffer_px'])
        elif t == 'instance':
            m = self.instance_mask(loc['ids'])
        elif t == 'courses_json':
            d = read_json(os.path.join(self.root, loc['path']))
            pts = np.concatenate([np.asarray(f['course_native_yx'], float) for f in d['features'] if f.get('course_native_yx')])
            m = self.stamp(pts, loc['buffer_px'])
        elif t == 'points_npz':
            m = self.stamp(np.asarray(self.load(loc['path'])[loc['key']], float), loc['buffer_px'])
        elif t == 'cells_npz':
            z = self.load(loc['path'])
            m[z['cell_y'], z['cell_x']] = True
        else:
            raise ValueError('unknown locator type ' + t)
        self._masks[key] = m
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
        n = int(region.sum())
        accept = set(accept)
        hits, untested = [], []
        for o in self.rows:
            if o['status'] != 'CURRENT' or 'lp' not in o['sheets']:
                continue
            if not o['locator']:
                untested.append(o['obligation_id'])
                continue
            c = int((self.locator_mask(o['locator']) & region).sum())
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
                            source_file=o['source_file'], source_line=o['source_line']))
        out.sort(key=lambda h: ({'BLOCK': 0, 'ACCEPTED': 1, 'part': 2, 'rule': 3, 'ok': 4}[h['flag']], h['date']))
        blocking = [h['obligation_id'] for h in out if h['flag'] == 'BLOCK']
        return dict(sheet='lp', region=label, cells=n, overlapping=len(out), blocking=blocking, accepted=sorted(accept),
                    untested_without_locator=len(untested), untested_ids=untested, passed=not blocking, hits=out)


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
                   'basin (P4), lake name, island (LP-ISL-010), or coordinates' % text)
