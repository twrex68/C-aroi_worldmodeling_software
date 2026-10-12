"""Exact native-point assembly using preserved, independently verified pass starts.

This consumes preserved numerical prefixes in original C29 order. It does not
regenerate terrain, crop connected components, infer new outlets, or apply the
later family blend, stamp-base rise, or current Carrand datum carry.
"""
import numpy as np
from carrand_bounded_job_v1 import ROOT, file_identity
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members
from carrand_regional_sparse_v1 import parameters



FLOAT_FIELDS = ('u_shape', 'k_mult', 'z_start', 'ceiling', 'acc_crit_km2', 'd_mult',
                'fjord_intensity', 'upl_mean', 'upl_peak', 'lone_target', 'canyon_base', 'canyon_h', 'region_m')
BOOL_FIELDS = ('protect', 'outlets', 'glacial', 'lem_extra', 'pass_col', 'canyon_trunk', 'hole_enclosed')
PASS_FIELDS = ('u_shape', 'k_mult', 'acc_crit_km2', 'd_mult', 'family', 'upl_type', 'upl_group', 'upl_mean', 'upl_peak', 'ceiling')


def positions(query, saved):
    assert np.all(np.diff(saved.astype(np.int64)) > 0)
    pos = np.searchsorted(saved, query)
    q = np.flatnonzero(pos < len(saved))
    q = q[saved[pos[q]] == query[q]]
    return q, pos[q]


class PrefixReader:
    def __init__(self, binding):
        self.binding = binding; self.shape = tuple(binding['native_shape'])
        self._checked = set()
        for ref in binding['inputs'].values():
            self.check(ref)
        self.background = read(binding['inputs']['background'])
        self.regions = read(binding['inputs']['regions'])
        self.donors = arrays(read(binding['inputs']['donors'])['payloads']['donors'])
        pass_control = read(binding['inputs']['source_pass_fields'])
        assert pass_control['passed'] and pass_control['pass_cells'] == 10029
        self.saved_pass = arrays(pass_control['payload'])
        assert np.array_equal(self.saved_pass['native_index'], self.donors['native_index'])
        self.layers = []
        for layer in binding['layers']:
            self.check(layer['control']); control = read(layer['control'])
            payload = control['ranges'][layer['range_position']]['payload'] if 'range_position' in layer else control['payload']
            self.check(payload)
            self.layers.append((layer, control, payload))
        args = read(binding['inputs']['args'])['sheets']['lp']['stageC']['args']
        assert '--canyons' not in args and '--fjord-zone' not in args

    def check(self, ref):
        token = (ref['path'], ref['sha256'])
        if token not in self._checked:
            assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], ref['path']
            self._checked.add(token)

    def raw(self, index):
        h, w = self.shape; refs = self.binding['inputs']; self.check(self.background['payload'])
        stream = Members(dict(cls=(ROOT/refs['partition']['path'], 'cls'), lake_id=(ROOT/refs['partition']['path'], 'lake_id'),
                              raw_protect=(ROOT/refs['aux']['path'], 'protect'), family=(ROOT/self.background['payload']['path'], 'district_family_warped')))
        assert stream.shape == self.shape
        out = {}
        for y in range(0, h, 64):
            stop = min(h, y+64); rows = stream.rows(stop-y); i, j = np.searchsorted(index, [y*w, stop*w])
            for key, a in rows.items():
                if key not in out:
                    out[key] = np.empty(len(index), a.dtype)
                out[key][i:j] = a.ravel()[index[i:j]-y*w]
        stream.close()
        ref = np.load(ROOT/refs['reference']['path'], mmap_mode='r', allow_pickle=False)
        out['reference'] = np.asarray(ref.ravel()[index], np.float32)
        return out

    def query(self, index, include_passes=True):
        index = np.asarray(index, np.int64)
        assert index.ndim == 1 and len(index) and len(index) <= 300000
        assert index[0] >= 0 and index[-1] < np.prod(self.shape) and np.all(np.diff(index) > 0)
        # A pass donor is always a prepass upland. Include exact recorded donor
        # points in this same assembly; no query-boundary nearest search occurs.
        pquery, psaved = positions(index, self.donors['native_index'])
        donor_index = self.donors['donor_native_index'][psaved] if include_passes else np.empty(0, np.int64)
        joined = np.union1d(index, donor_index); h, w = self.shape
        pass_start = None
        if include_passes and len(pquery):
            pass_start = self.saved_pass['z_start'][psaved]
        out = self.raw(joined); n = len(joined); cls = out['cls']; yy, xx = np.divmod(joined, w)
        for key in FLOAT_FIELDS:
            out[key] = np.zeros(n, np.float32)
        for key in BOOL_FIELDS:
            out[key] = np.zeros(n, bool)
        out['k_mult'].fill(1); out['d_mult'].fill(1); out['ceiling'].fill(np.inf)
        out['z_start'][:] = out['reference']
        for key, dtype in (('upl_type', np.uint8), ('upl_group', np.int32), ('region_id', np.int32), ('lone_stamp_label', np.int32)):
            out[key] = np.zeros(n, dtype)
        out['protect'] = ((out['raw_protect'] & np.uint8(0xbf)) > 0) | np.isin(cls, (0, 1, 2, 3)) | (out['lake_id'] > 0)
        out['outlets'] = (np.isin(cls, (0, 1, 2)) | (yy == 0) | (yy == h-1) | (xx == 0) | (xx == w-1)) & ~(out['protect'] & ~np.isin(cls, (0, 1, 2)))
        with np.load(ROOT/self.binding['inputs']['district_data']['path'], allow_pickle=False) as f:
            block = f['glacial']; out['glacial'] = block[np.minimum(yy//96, block.shape[0]-1), np.minimum(xx//96, block.shape[1]-1)].astype(bool)
        for layer, control, payload in self.layers:
            kind = layer['kind']
            with np.load(ROOT/payload['path'], allow_pickle=False) as archive:
                if kind in ('fjord_targets', 'regional_targets'):
                    ids = archive['component_id']; target = archive['target_peak_m' if kind == 'fjord_targets' else 'target_m']
                    lookup = np.zeros(int(ids.max())+1, np.float32); lookup[ids] = target
                    take = cls == 5
                    assert np.all(out['lone_stamp_label'][take] > 0)
                    out['ceiling'][take] = lookup[out['lone_stamp_label'][take]]
                    out['lone_target'][take] = out['ceiling'][take]
                    continue
                sublayers = [('range_', {'u_shape': 'range_u_shape'}), ('hole_', {k: 'hole_'+k for k in ('u_shape', 'k_mult', 'acc_crit_km2', 'd_mult', 'ceiling')})] if kind == 'holes' else [('', {})]
                for prefix, mapping in sublayers:
                    saved = archive[prefix+'native_index']; q, p = positions(joined, saved)
                    if not len(q):
                        continue
                    if kind != 'holes':
                        mapping = {key: key for key in archive.files if key in out and key not in ('cls', 'reference', 'lake_id', 'raw_protect')}
                        if 'source_protect' in archive.files:
                            mapping['protect'] = 'source_protect'
                    for key, member in mapping.items():
                        out[key][q] = archive[member][p]
                    if kind == 'raw_stamps':
                        labels = archive['stamp_label'][p]; out['lone_stamp_label'][q] = np.where(cls[q] == 5, labels, 0)
                        lone = q[cls[q] == 5]; out['lone_target'][lone] = out['ceiling'][lone]
                    for key, value in control.get('constants', {}).items():
                        name = 'protect' if key == 'source_protect' else key
                        out[name][q] = value
                    for key, source in control.get('aliases', {}).items():
                        out[key][q] = out[source][q]
        r = parameters(self.regions, joined)
        out['region_m'][:] = r['m']; out['region_id'][:] = r['id']; del r
        if include_passes and len(pquery):
            q = np.searchsorted(joined, index[pquery]); d = np.searchsorted(joined, donor_index)
            assert np.array_equal(joined[d], donor_index) and np.all(out['upl_type'][d] > 0)
            for key in PASS_FIELDS:
                out[key][q] = out[key][d]
            assert np.array_equal(out['upl_type'][q], self.donors['upl_type'][psaved])
            assert np.array_equal(out['upl_group'][q], self.donors['upl_group'][psaved])
            out['z_start'][q] = pass_start
            out['protect'][q] = False; out['outlets'][q] = False; out['pass_col'][q] = True
        upland = out['upl_type'] > 0
        out['lem_extra'] = (out['hole_enclosed'] & (cls == 12)) | upland
        out['u_shape'][upland] = np.clip(out['u_shape'][upland], 1e-4, None)
        selection = np.searchsorted(joined, index)
        return {key: value[selection].copy() for key, value in out.items()}
