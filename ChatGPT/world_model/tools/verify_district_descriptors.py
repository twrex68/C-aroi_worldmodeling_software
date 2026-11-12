"""Independent saved-source stencil and descriptor readback.

REUSE CHECK: reference-use verifier's four-slice means, direct intersections
and disk dilation. No measurement-producer imports. Sparse explicit windows,
central differences and centred normal equations check the new statistics.
Routing is deliberately a diagnostic, not a verified catchment target.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.ndimage import binary_dilation


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project', required=True, type=Path)
    ap.add_argument('--report', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    args = ap.parse_args()
    root = args.project.resolve()
    read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    report = read(args.report)
    assert report['schema'] == 'qualified-district-descriptor-report-v3'
    assert not report['carver_ready'] and not report['raw_source_patch_exported']
    assert not report['complete_catchment_claim'] and not report['historical_envelope_qualified']
    checked = {}

    def bound(item):
        p = (root / item['path']).resolve()
        assert p.is_relative_to(root)
        if item['path'] not in checked:
            checked[item['path']] = sha(p)
        assert checked[item['path']] == item['sha256'], item['path']
        return p

    def array(item, key):
        with np.load(bound(item), allow_pickle=False) as f:
            return f[key]

    def close(actual, expected, atol=1e-8):
        if expected is None:
            assert actual is None
        else:
            np.testing.assert_allclose(actual, expected, rtol=1e-10, atol=atol)

    for item in report['inputs'] + report['code']:
        bound(item)
    profile = read(bound(report['profile']))
    manifest = read(bound(report['manifest']))
    bank = next(b for b in manifest['reference_banks'] if b['id'] == profile['bank_id'])
    examples = {e['id']: e['representative_sample'] for e in bank['examples']}
    frame_count = role_count = window_count = span_count = 0
    for name, saved in report['sources'].items():
        assert [f['frame'] for f in saved['frames']] == examples[name]['frames']
        assert saved['consumer_contract'] == examples[name]['consumer_contract']
        for frame in saved['frames']:
            f = frame['frame']
            z, m = array(f['source'], f['height_key']), array(f['mask'], f['mask_key'])
            assert f['transform'][0] == 25 and f['transform'][4] == -25
            h, w = (v // 2 for v in z.shape)
            slices = [(slice(i, 2*h, 2), slice(j, 2*w, 2)) for i in range(2) for j in range(2)]
            mean, valid = np.zeros((h, w)), np.ones((h, w), bool)
            for ix in slices:
                valid &= m[ix]
                mean += np.where(m[ix], z[ix], 0).astype(float) / 4
            masks = {'landscape_context': valid}
            if 'roles' in f:
                roles = array(f['roles'], f['role_key'])
                with np.load(bound(f['roles']), allow_pickle=False) as src:
                    if 'role_boundary_uncertain' in src:
                        uncertain = src['role_boundary_uncertain']
                    else:
                        edge = np.zeros(m.shape, bool)
                        edge[1:] |= (roles[1:] != roles[:-1]) & (roles[1:] > 0) & (roles[:-1] > 0)
                        edge[:, 1:] |= (roles[:, 1:] != roles[:, :-1]) & (roles[:, 1:] > 0) & (roles[:, :-1] > 0)
                        radius = int(profile['sources'][name]['role_boundary_radius_m'] / 25)
                        y, x = np.mgrid[-radius:radius+1, -radius:radius+1]
                        uncertain = binary_dilation(edge, structure=x*x + y*y <= radius*radius)
                for code in np.unique(roles[m]):
                    pure = valid.copy()
                    for ix in slices:
                        pure &= (roles[ix] == code) & ~uncertain[ix]
                    if pure.any():
                        masks['role_' + str(code)] = pure
            assert set(masks) == set(frame['summaries'])
            for role, mask in masks.items():
                d = frame['summaries'][role]
                close(d['area_km2'], mask.sum() / 400)
                centre = np.ones((h-2, w-2), bool)
                for dy in range(3):
                    for dx in range(3):
                        centre &= mask[dy:dy+h-2, dx:dx+w-2]
                sx = (mean[1:-1, 2:] - mean[1:-1, :-2]) / 100
                sy = (mean[2:, 1:-1] - mean[:-2, 1:-1]) / 100
                slope = np.degrees(np.arctan(np.sqrt(sx*sx + sy*sy)))[centre]
                assert d['slope_cells'] == slope.size
                close(d['slope_p50_deg'], float(np.median(slope)) if slope.size else None)
                close(d['slope_p90_deg'], float(np.quantile(slope, .9)) if slope.size else None)
                for metres, radius, step in ((1000, 10, 5), (4000, 40, 20)):
                    relief, hypsometry = [], []
                    for iy in range(0, h, step):
                        for ix in range(0, w, step):
                            if not (radius <= iy < h-radius and radius <= ix < w-radius):
                                continue
                            tile = (slice(iy-radius, iy+radius+1), slice(ix-radius, ix+radius+1))
                            if not mask[tile].all():
                                continue
                            vals = mean[tile]
                            lo, hi = vals.min(), vals.max()
                            relief.append(hi-lo)
                            if hi > lo:
                                hypsometry.append((vals.mean()-lo)/(hi-lo))
                    key = 'relief_' + str(metres // 1000) + 'km_mw_m'
                    assert d[key + '_centres'] == len(relief)
                    close(d[key], float(np.median(relief)) if len(relief) >= 3 else None)
                    if metres == 4000:
                        close(d['hypsometric_4km_mw'], float(np.median(hypsometry)) if len(hypsometry) >= 3 else None)
                    window_count += len(relief)
                yy, xx = np.indices(mean.shape)
                y, x = yy[mask].astype(float), xx[mask].astype(float)
                y -= y.mean(); x -= x.mean()
                zz = mean[mask] - mean[mask].mean()
                matrix = np.array([[y @ y, y @ x], [y @ x, x @ x]])
                cy, cx = np.linalg.solve(matrix, np.array([y @ zz, x @ zz]))
                detrended = mean - cy * yy - cx * xx
                for lag, record in d['structure_increments'].items():
                    step = int(float(lag) / 50)
                    values = []
                    for axis in (0, 1):
                        shape = list(mask.shape); shape[axis] -= step
                        selected = np.ones(shape, bool)
                        for shift in range(step + 1):
                            ix = [slice(None), slice(None)]
                            ix[axis] = slice(shift, shift+shape[axis])
                            selected &= mask[tuple(ix)]
                        a, b = [slice(None), slice(None)], [slice(None), slice(None)]
                        a[axis], b[axis] = slice(None, -step), slice(step, None)
                        values.append((detrended[tuple(b)] - detrended[tuple(a)])[selected] ** 2)
                    values = np.concatenate(values)
                    assert record['pairs'] == values.size
                    close(record['mean_square_m2'], float(values.mean()) if values.size else None)
                    span_count += values.size
                role_count += 1
            frame_count += 1
        if saved['core_role']:
            rep = saved['roles'][saved['core_role']]
            assert not rep['complete_catchment_claim'] and not rep['carver_ready']
            for key, row in saved['conditioning_ranges'].items():
                assert key not in rep['excluded_routing_targets']
                parts = {'full': rep['full'], **rep['halves']}
                values = {p: v[key] for p, v in parts.items()}
                assert row['parts'] == values
                known = [v for v in values.values() if v is not None]
                assert row['observed_range'] == ([min(known), max(known)] if known else None)
                assert row['missing_parts'] == [p for p, v in values.items() if v is None]
        else:
            assert saved['conditioning_ranges'] is None
    assert frame_count == report['verified_source_use_frames'] == 9
    args.out.mkdir()
    result = dict(passed=True, report_sha256=sha(args.report), frames=frame_count, role_frames=role_count,
        complete_windows=window_count, eligible_segment_pairs=span_count, checked_hashes=len(checked),
        routing_independently_qualified=False, carver_ready=False)
    (args.out / 'REPORT.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
