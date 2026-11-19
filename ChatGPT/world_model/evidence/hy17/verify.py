"""Independent direct-window/count/statistics verification of hy17 reports.

No import of the new comparator, integral-mask producer or hypsometry helper.
The established source loader/support and spherical geometry are shared inputs.
"""
import argparse
import hashlib
import json
from pathlib import Path
import time
import traceback

import numpy as np
from scipy.ndimage import map_coordinates
from world_model.reference_use import _comparison_support
from world_model.tools.qualify_reference_use import read_frame


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def verify(z, mask, dy, dx, saved):
    dx = np.broadcast_to(dx, (z.shape[0],))
    cases = {}
    for scale in (500, 1000, 2000):
        for origin in (0, 500):
            accepted, sample_rows = 0, []
            offsets = np.arange(-scale/2., scale/2.+1., 50.)
            rows = sorted(set(round(y/dy) for y in np.arange(origin, (z.shape[0]-1)*dy+1e-8, 1000.)))
            for row in rows:
                yp = row+offsets/dy
                yp = np.where(abs(yp-np.rint(yp)) < 1e-10, np.rint(yp), yp)
                top, bottom = int(np.floor(yp.min())), int(np.ceil(yp.max()))
                if top < 0 or bottom >= z.shape[0]:
                    continue
                for col in sorted(set(round(x/dx[row]) for x in np.arange(origin, (z.shape[1]-1)*dx[row]+1e-8, 1000.))):
                    xp = col+offsets/dx[row]
                    xp = np.where(abs(xp-np.rint(xp)) < 1e-10, np.rint(xp), xp)
                    left, right = int(np.floor(xp.min())), int(np.ceil(xp.max()))
                    if left < 0 or right >= z.shape[1] or not mask[top:bottom+1, left:right+1].all():
                        continue
                    accepted += 1
                    if scale == 1000:
                        gy, gx = np.meshgrid(yp, xp, indexing='ij')
                        sample_rows.append(map_coordinates(z.astype(float, copy=False), [gy, gx], order=1,
                                                           prefilter=False, mode='constant', cval=np.nan).ravel())
            key = str(scale)+'_'+str(origin)
            assert saved['series'][key]['complete_windows'] == accepted, (key, accepted)
            case = dict(complete_windows=accepted, direct_mask_count_matches=True)
            if scale == 1000:
                values = np.asarray(sample_rows)
                assert np.isfinite(values).all() and len(values) == accepted
                y, x = np.meshgrid(offsets, offsets, indexing='ij')
                design = np.column_stack((np.ones(x.size), x.ravel(), y.ravel()))
                # General least squares, independent of the producer's centred-axis formula.
                coef = np.linalg.lstsq(design, values.T, rcond=None)[0]
                residual = values-(design@coef).T
                tol = 64*np.finfo(float).eps*np.maximum(1., np.abs(values).max(axis=1))
                errors = {}
                for mode, v in (('raw', values), ('plane_removed', residual)):
                    low = v.min(axis=1); relief = v.max(axis=1)-low
                    valid = relief > tol
                    u = (v[valid]-low[valid, None])/relief[valid, None]
                    hi = np.mean(u, axis=1)
                    expected = saved['series'][key]['summaries'][mode]['all']
                    assert expected['nonflat_windows'] == int(valid.sum())
                    error = float(np.max(np.abs(np.quantile(hi, [.1, .5, .9])-expected['hi_p10_p50_p90'])))
                    assert error < 1e-10, (mode, error)
                    assert np.max(abs(np.quantile(relief, [.1, .5, .9])-expected['relief_p10_p50_p90_m'])) < 1e-9
                    # CDF steps are discontinuous: an observation within numerical
                    # roundoff of a threshold may legitimately be on either side.
                    bounds = []
                    for i, t in enumerate(np.linspace(0., 1., 21)):
                        lo = float(np.mean(u >= t+1e-10)); hi_bound = float(np.mean(u >= t-1e-10))
                        actual = expected['mean_fraction_at_or_above'][i]
                        assert lo-1e-12 <= actual <= hi_bound+1e-12
                        bounds.append(hi_bound-lo)
                    errors[mode] = dict(max_hi_quantile_error=error, max_curve_roundoff_band=max(bounds))
                case['independent_primary_statistics'] = errors
            cases[key] = case
    return cases


def main():
    p = argparse.ArgumentParser()
    for k in ('root', 'work', 'out'):
        p.add_argument('--'+k, type=Path, required=True)
    a = p.parse_args(); a.work.mkdir(); a.out.mkdir()
    d = Path(__file__).resolve().parent; root = a.root.resolve()
    read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
    start = time.perf_counter()
    try:
        identities = read(d/'probe_r1/out/INPUTS.json')['files']
        assert all(sha(root/k) == v['sha256'] for k, v in identities.items())
        def bound(item):
            path = root/item['path']; assert sha(path) == item['sha256']; return path
        config = read(d/'CONFIG.json'); bank = read(root/config['bank']); profile = read(bound(bank['profile']))
        reports = {}
        for name in config['sources']:
            source = bank['sources'][name]; frame = source['frames'][0]['frame']
            z, mask, roles, uncertain, _ = read_frame(frame, profile['sources'][name], bound)
            h, masks, _ = _comparison_support(z, mask, float(frame['transform'][0]), source['consumer_contract'],
                                               roles=roles, role_boundary_uncertain=uncertain)
            role = 'role_'+str(frame['core_role']) if roles is not None else 'landscape_context'
            reports[name] = verify(h, masks[role], 50., 50., read(d/'probe_r1/out'/f'{name}.json'))
            print(name+' verified', flush=True)
            del z, mask, roles, uncertain, h, masks
        c = root/config['candidate']; state = read(c/'REPORT.json'); entry = read(c/'journal/commit-000001.json')
        with np.load(c/'journal'/entry['blob']['path'], allow_pickle=False) as f:
            z = f['height_m'].astype(float); mask = f['measurement_mask'] & (f['baseline_m'] < 340.)
        import l3_plains_stage_v141 as plains
        _, metric = plains.district_latlon_geometry(state['profile']['metric_frame'], z.shape)
        dy = float(np.hypot(metric['gyy'][0, 0], metric['gxy'][0, 0]))*1000.
        dx = np.hypot(metric['gyx'][:, 0], metric['gxx'][:, 0])*1000.
        del metric
        reports['attempt22_plain'] = verify(z, mask, dy, dx, read(d/'probe_r1/out/attempt22_plain.json'))
        assert all(sha(root/k) == v['sha256'] for k, v in identities.items())
        result = dict(passed=True, seconds=time.perf_counter()-start, inputs_unchanged=True,
            datasets=reports, verifier_sha256=sha(Path(__file__)),
            all_36_support_counts_verified=True, all_12_primary_raw_and_detrended_summaries_verified=True)
        (a.out/'VERIFY.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
        print('all direct checks verified', flush=True)
    except BaseException:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8'); raise


if __name__ == '__main__':
    main()
