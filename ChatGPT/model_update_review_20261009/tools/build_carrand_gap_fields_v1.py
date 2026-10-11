"""Complete the native pilot margin/gap pass with certified distant sources."""
from pathlib import Path
import numpy as np
import build_carrand_families_v1 as families
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_gap_fields_v1.json'


def distant_gap_values(source, reference, seed_noise, margin_start):
    """Specialization certified by the 40-pixel no-range support witness.

    Both Gaussian range supports are zero. The funnel pass cannot raise the
    gap: its fallback target is 0.85 times its current uplift. Preliminary
    margin uplift/noise is overwritten by the enclosed-gap assignments.
    """
    if not np.isfinite(source['ceiling_m']):
        raise ValueError('Finite source ceiling required')
    return dict(u=np.float32(.85*np.float32(source['u_after_fabric'])),
        k=np.float32(source['k_mult']), acc_crit_km2=np.float32(source['acc_crit_km2']),
        d_mult=np.float32(source['d_mult']), family=np.uint8(source['family']),
        ceiling=np.float32(source['ceiling_m']),
        z_start=np.asarray(np.asarray(reference, np.float64)+5.*np.asarray(seed_noise, np.float32)
                           +15.*np.clip(np.asarray(margin_start, np.float32), -2., 2.), np.float32))


def worker(report):
    cfg = load_json(PROFILE); paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input '+k)
    docs = {k: load_json(v) for k, v in paths.items() if k != 'source'}
    for key in ('prefix', 'gap_context', 'source_range', 'gap_noise', 'starts'):
        if not all(c['passed'] for c in docs[key]['checks']):
            raise ValueError('Unverified prerequisite '+key)
    by_point = {(r['y'], r['x']): r for r in docs['source_range']['samples']}
    records = []; checks = []; total = 0
    for win in docs['prefix']['windows']:
        before = families.payload(win); raw = families.payload(next(r for r in docs['context']['windows'] if r['id'] == win['id']))
        if np.any(np.isin(raw['cls'], (4, 11))):
            raise ValueError('This scope requires no range or ordinary margin cells')
        result = {k.replace('_before_margins', '_before_uplands'): v.copy() for k, v in before.items()}
        gap = before['hole_enclosed']; result['lem_extra_before_uplands'] = gap & (raw['cls'] == 12)
        points = [r for r in docs['gap_context']['points'] if r['window'] == win['id']]
        if len(points) != int(gap.sum()):
            raise ValueError('Missing gap source mapping')
        if points:
            nz = families.payload(next(r for r in docs['gap_noise']['windows'] if r['id'] == win['id']))['margin_start_clipped_2']
            seed = families.payload(next(r for r in docs['starts']['windows'] if r['id'] == win['id']))['seed_noise']
            for p in points:
                y, x = p['y']-win['bbox'][0], p['x']-win['bbox'][2]
                if not gap[y, x] or before['source_protect'][y, x] or not p['no_range_within_gaussian_support_40px']:
                    raise ValueError('Unsupported gap domain or smoothing support')
                source = by_point[p['nearest_y'], p['nearest_x']]
                values = distant_gap_values(source, raw['reference'][y, x], seed[y, x], nz[y, x])
                for key, value in values.items():
                    result[key+'_before_uplands'][y, x] = value
        checks.append(dict(check=win['id']+'_outside_gaps_exact', passed=all(
            np.array_equal(value[~gap], result[key.replace('_before_margins', '_before_uplands')][~gap])
            for key, value in before.items() if key != 'native_bbox')))
        checks.append(dict(check=win['id']+'_finite_start', passed=bool(np.isfinite(result['z_start_before_uplands']).all())))
        dest = report.with_name(win['id']+'_before_uplands.npz')
        with dest.open('xb') as f:
            np.savez_compressed(f, **result)
        records.append(dict(id=win['id'], bbox=win['bbox'], completed_gap_cells=int(gap.sum()),
            gap_start_min_max_m=[float(result['z_start_before_uplands'][gap].min()), float(result['z_start_before_uplands'][gap].max())] if gap.any() else None,
            gap_ceiling_m=np.unique(result['ceiling_before_uplands'][gap]).tolist(),
            payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
        total += int(gap.sum())
    for k, p in paths.items():
        checks.append(dict(check='unchanged_'+k, passed=file_identity(p)['sha256'] == cfg['inputs'][k]['sha256']))
    out = report.with_name('CARRAND_BEFORE_UPLANDS_v1.json')
    write_new_json(out, dict(inputs=cfg['inputs'], windows=records, checks=checks, completed_gap_cells=total,
        scope='Fresh source prefix through the margin/gap pass in five windows. No ordinary margins or range cells occur in these windows. Upland integration, final blending, stamp-base rise and individual source carry remain.',
        distant_range_ceiling_interpretation='Inherited pre-upland cap, not a surface elevation, height target or terrain approval.',
        margin_gap_pass_complete_for_windows=True, fresh_stage_c_complete=False, runnable_uplift_field=False, terrain_adopted=False))
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks,
        before_uplands=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker, extra_sources=(Path(families.__file__),)))
