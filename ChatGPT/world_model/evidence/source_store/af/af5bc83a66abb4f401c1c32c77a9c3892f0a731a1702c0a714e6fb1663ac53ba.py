"""Whole-native normalized start roughness for the pilot enclosed gaps."""
from pathlib import Path
import numpy as np
import carrand_source_noise_v3 as noise
import carrand_source_noise_v1 as base
import cearoi_noise_v1 as legacy
import cearoi_seeds_v1 as seeds
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_gap_noise_v1.json'


def worker(report):
    cfg = load_json(PROFILE); paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input '+k)
    ctx = load_json(paths['gap_context']); raw = load_json(paths['context'])
    wins = [w for w in raw['windows'] if w['id'] in {p['window'] for p in ctx['points']}]
    scale = 6./((ctx['dy_km']+ctx['dx_km'])/2.); keys = ('lp', 'uplift_field_v7', 'margin_start')
    checks = []
    for shape in [(113, 127), (171, 203)]:
        expected = legacy.value_noise(shape, scale, *keys, octaves=2).astype(np.float32)
        expected = np.clip((expected-expected.mean())/max(float(expected.std()), 1e-9), -2., 2.)
        actual, _ = noise.unit_windows(shape, scale, keys, [[0, shape[0], 0, shape[1]]], octaves=2, block_rows=4)
        err = float(np.max(np.abs(expected-np.clip(actual[0], -2., 2.))))
        checks.append(dict(check='whole_source_'+str(shape), passed=err <= 2e-6, max_abs_noise_units=err))
    if not all(c['passed'] for c in checks):
        raise ValueError('Original noise comparison failed')
    values, stats = noise.unit_windows(ctx['native_shape'], scale, keys, [w['bbox'] for w in wins], octaves=2, block_rows=4)
    records = []
    for win, value in zip(wins, values):
        dest = report.with_name(win['id']+'_gap_start_noise.npz')
        with dest.open('xb') as f:
            np.savez_compressed(f, margin_start_clipped_2=np.clip(value, -2., 2.), native_bbox=np.array(win['bbox'], np.int32))
        records.append(dict(id=win['id'], bbox=win['bbox'], payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
    for k, p in paths.items():
        checks.append(dict(check='unchanged_'+k, passed=file_identity(p)['sha256'] == cfg['inputs'][k]['sha256']))
    out = report.with_name('CARRAND_GAP_NOISE_v1.json')
    write_new_json(out, dict(inputs=cfg['inputs'], windows=records, noise=stats, checks=checks,
        scope='Start roughness only, using the full native lattice and global normalization.'))
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks,
        noise=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker,
        extra_sources=(Path(noise.__file__), Path(base.__file__), Path(legacy.__file__), Path(seeds.__file__))))
