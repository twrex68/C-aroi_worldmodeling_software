"""Independent reverse-write reconstruction of the saved source assembly.

The producer's reader, joins and field constants are not imported. Each output
field is resolved from its last original assignment, then source-pass donors are
applied and independently sampled global noise supplies the local pass starts.
"""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members
from verify_carrand_fjord_numeric_v1 import direct_noise


def worker(report, profile):
    cfg = load_json(profile)
    for k, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], k
    doc = read(cfg['inputs']['candidate']); binding = read(cfg['inputs']['binding'])
    actual = arrays(doc['payload']); index = actual.pop('native_index'); h, w = binding['native_shape']; n = len(index)
    donor = arrays(read(binding['inputs']['donors'])['payloads']['donors'])
    p = np.searchsorted(index, donor['native_index']); d = np.searchsorted(index, donor['donor_native_index'])
    assert np.array_equal(index[p], donor['native_index']) and np.array_equal(index[d], donor['donor_native_index'])
    # Different interpolation entry point from the producer's affine strips.
    seeded = np.float32(5.)*direct_noise((h, w), donor['native_index'], read(binding['inputs']['seed'])['noise'], False)
    refs = binding['inputs']; background = read(refs['background'])
    raw = {}
    streams = Members(dict(cls=(ROOT/refs['partition']['path'], 'cls'), lake_id=(ROOT/refs['partition']['path'], 'lake_id'),
                           raw_protect=(ROOT/refs['aux']['path'], 'protect'), family=(ROOT/background['payload']['path'], 'district_family_warped')))
    for y in range(0, h, 31):
        stop = min(h, y+31); rows = streams.rows(stop-y); lo, hi = np.searchsorted(index, [y*w, stop*w])
        for key, row in rows.items():
            if key not in raw:
                raw[key] = np.empty(n, row.dtype)
            raw[key][lo:hi] = row.ravel()[index[lo:hi]-y*w]
    streams.close()
    reference = np.load(ROOT/refs['reference']['path'], mmap_mode='r', allow_pickle=False)
    raw['reference'] = np.asarray(reference.ravel()[index], np.float32)
    expected = {key: np.zeros_like(value) for key, value in actual.items()}
    expected.update(raw)
    cls = raw['cls']; wet = np.isin(cls, [0, 1, 2]); yy, xx = np.divmod(index, w)
    expected['protect'] = (raw['raw_protect'] & 191).astype(bool) | wet | (cls == 3) | (raw['lake_id'] != 0)
    expected['outlets'] = wet | (((yy == 0) | (yy+1 == h) | (xx == 0) | (xx+1 == w)) & ~expected['protect'])
    expected['k_mult'].fill(1); expected['d_mult'].fill(1); expected['ceiling'].fill(np.inf); expected['z_start'][:] = raw['reference']
    with np.load(ROOT/refs['district_data']['path'], allow_pickle=False) as f:
        block = f['glacial']; expected['glacial'][:] = block[np.minimum(yy//96, len(block)-1), np.minimum(xx//96, block.shape[1]-1)].astype(bool)
    layers = []
    for layer in binding['layers']:
        control = read(layer['control'])
        payload = control['ranges'][layer['range_position']]['payload'] if 'range_position' in layer else control['payload']
        assert file_identity(ROOT/payload['path'])['sha256'] == payload['sha256']
        layers.append((layer['kind'], control, payload))
        if layer['kind'] == 'raw_stamps':
            with np.load(ROOT/payload['path'], allow_pickle=False) as f:
                idx = f['native_index']; positions = np.searchsorted(index, idx)
                take = np.flatnonzero(positions < n); take = take[index[positions[take]] == idx[take]]
                q = positions[take]; labels = f['stamp_label'][take]
                expected['lone_stamp_label'][q] = np.where(cls[q] == 5, labels, 0)
    order = ['ranges']*11+['raw_stamps']*4+['margins']*2+['holes']+['fjords']*12+['fjord_targets']+['lone_uplands']*3+['legacy_islands']+['regions']*10+['regional_targets']+['contract_islands']*4
    assert [v[0] for v in layers] == order
    assigned = {k: np.zeros(n, bool) for k in expected}
    # Resolve each field backwards: only its first encountered final writer wins.
    def write(key, q, value):
        keep = ~assigned[key][q]; own = q[keep]
        expected[key][own] = value if np.ndim(value) == 0 else value[keep]
        assigned[key][own] = True
    for kind, control, payload in reversed(layers):
        with np.load(ROOT/payload['path'], allow_pickle=False) as f:
            if kind in ('fjord_targets', 'regional_targets'):
                q = np.flatnonzero(cls == 5); labels = expected['lone_stamp_label'][q]
                ids = f['component_id']; values = f['target_m' if kind == 'regional_targets' else 'target_peak_m']; pos = np.searchsorted(ids, labels)
                assert np.array_equal(ids[pos], labels)
                for key in ('ceiling', 'lone_target'):
                    write(key, q, values[pos])
                continue
            index_keys = ('range_native_index', 'hole_native_index') if kind == 'holes' else ('native_index',)
            for ikey in index_keys:
                idx = f[ikey]; at = np.searchsorted(index, idx); take = np.flatnonzero(at < n); take = take[index[at[take]] == idx[take]]; q = at[take]
                if not len(q):
                    continue
                if kind == 'holes':
                    pre = ikey.replace('native_index', ''); mapping = {k[len(pre):]: k for k in f.files if k.startswith(pre) and k != ikey}
                else:
                    mapping = {k: k for k in f.files if k in expected and k not in ('cls', 'lake_id', 'reference', 'lone_stamp_label', 'region_id', 'region_m')}
                    if 'source_protect' in f.files:
                        mapping['protect'] = 'source_protect'
                for key, member in mapping.items():
                    write(key, q, f[member][take])
                constants = {}
                if kind == 'fjords':
                    constants = dict(family=8, upl_type=1, acc_crit_km2=10., d_mult=1., protect=False)
                elif kind in ('lone_uplands', 'regions'):
                    constants = dict(acc_crit_km2=12., d_mult=1., upl_type=2, protect=False)
                elif kind == 'legacy_islands':
                    constants = dict(k_mult=1., acc_crit_km2=10., d_mult=1., family=1, upl_type=3)
                elif kind == 'contract_islands':
                    constants = dict(family=1, upl_type=3)
                for key, value in constants.items():
                    write(key, q, value)
                if kind in ('fjords', 'lone_uplands', 'legacy_islands', 'regions', 'contract_islands'):
                    write('ceiling', q, f['upl_peak'][take])
    # The full regional m/id control applies beyond the eligible source cells.
    region = read(refs['regions'])
    for record in region['regions']:
        b = record['bbox']; field = arrays(read(record['source'])['payload'])['m']
        q = np.flatnonzero((yy >= b[0]) & (yy < b[1]) & (xx >= b[2]) & (xx < b[3]))
        values = field[yy[q]-b[0], xx[q]-b[2]]; take = values > expected['region_m'][q]
        expected['region_m'][q[take]] = values[take]; expected['region_id'][q[take]] = record['source_index']
    pass_fields = ('u_shape', 'k_mult', 'acc_crit_km2', 'd_mult', 'family', 'upl_type', 'upl_group', 'upl_mean', 'upl_peak', 'ceiling')
    donor_fields = {k: expected[k][d].copy() for k in pass_fields}
    for k, values in donor_fields.items():
        expected[k][p] = values
    expected['z_start'][p] = raw['reference'][p]+seeded
    expected['protect'][p] = False; expected['outlets'][p] = False; expected['pass_col'][p] = True
    upland = expected['upl_type'] > 0
    expected['u_shape'][upland] = np.maximum(expected['u_shape'][upland], np.float32(1e-4))
    expected['lem_extra'] = upland | (expected['hole_enclosed'] & (cls == 12))
    errors = {}
    checks = {}
    for key, value in actual.items():
        match = np.array_equal(value, expected[key]); checks['independent_'+key] = bool(match)
        if not match:
            different = value != expected[key]
            errors[key] = dict(cells=int(different.sum()), maximum_difference=float(np.max(np.abs(value[different].astype(np.float64)-expected[key][different].astype(np.float64)))))
    checks['all_47_pass_components'] = len(np.unique(donor['pass_component'])) == 47
    checks['all_10029_pass_cells'] = len(p) == 10029
    checks['pass_type_and_group_match_global_membership'] = np.array_equal(expected['upl_type'][p], donor['upl_type']) and np.array_equal(expected['upl_group'][p], donor['upl_group'])
    checks['source_order_pinned'] = True
    checks['legacy_mean_never_reset'] = not any('upl_mean' in control.get('constants', {}) for kind, control, payload in layers if kind == 'legacy_islands')
    dest = report.parent/'CARRAND_PASS_SOURCE_FIELDS_v1.npz'
    with dest.open('xb') as f:
        np.savez_compressed(f, native_index=index[p], donor_native_index=donor['donor_native_index'], pass_component=donor['pass_component'],
                            **{key: actual[key][p] for key in actual})
    out = report.parent/'CARRAND_SOURCE_PREFIX_VERIFIED_v1.json'; passed = all(checks.values())
    write_new_json(out, dict(passed=passed, inputs=cfg['inputs'], checks=checks, differences=errors, cells=n,
        pass_cells=len(p), pass_components=47,
        pass_start_above_copied_ceiling_cells=int((actual['z_start'][p] > actual['ceiling'][p]).sum()),
        payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest)),
        scope='Independent reverse writer resolution and raw-native sampling for every saved query; all exact pass donors, independently interpolated source starts and source order verified. No producer reader/query join reused. Later final blending/base rise/current datum/driver reconciliation remain.'))
    write_new_json(report, dict(passed=passed, checks=checks, control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
