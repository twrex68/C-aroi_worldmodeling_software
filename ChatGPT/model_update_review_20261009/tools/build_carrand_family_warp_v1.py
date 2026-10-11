"""Shared bounded worker for independently profiled native Y and X warp fields."""
import numpy as np
import carrand_family_warp_v1 as warp
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json


def worker(report, profile):
    cfg = load_json(profile)
    paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input '+k)
    context = load_json(paths['context']); geometry = load_json(paths['provinces'])
    dy, dx = geometry['dy_km'], geometry['dx_km']
    checks = []
    for shape, rows in [((141, 159), 29), ((213, 227), 67)]:
        expected = warp.original(paths['source'])(*shape, dy, dx, 25., 120., 'lp')[int(cfg['axis'] == 'x')]
        boxes = [[0, shape[0], 0, shape[1]], [1, 50, 3, 67]]
        actual, _ = warp.warp_axis(shape, dy, dx, 25., 120., 'lp', cfg['axis'], boxes, rows)
        err = float(np.max(np.abs(expected-actual[0])))
        checks.append(dict(check='whole_source_'+str(shape), passed=err <= 1e-5, max_abs_km=err))
        checks.append(dict(check='overlap_'+str(shape), passed=np.array_equal(actual[0][1:50, 3:67], actual[1])))
    if not all(c['passed'] for c in checks):
        raise ValueError('Whole-source warp reference failed: '+str(checks))
    wins = context['windows']; boxes = [w['bbox'] for w in wins]
    values, stats = warp.warp_axis(context['native_shape'], dy, dx, 25., 120., 'lp', cfg['axis'], boxes)
    records = []
    for w, field in zip(wins, values):
        p = report.with_name(w['id']+'_warp_'+cfg['axis']+'.npz')
        with p.open('xb') as f:
            np.savez_compressed(f, displacement_km=field, native_bbox=np.array(w['bbox'], np.int32))
        records.append(dict(id=w['id'], bbox=w['bbox'], payload=dict(path=p.relative_to(ROOT).as_posix(), **file_identity(p))))
    for k, p in paths.items():
        checks.append(dict(check='unchanged_'+k, passed=file_identity(p)['sha256'] == cfg['inputs'][k]['sha256']))
    out = report.with_name('CARRAND_FAMILY_WARP_'+cfg['axis'].upper()+'_v1.json')
    write_new_json(out, dict(inputs=cfg['inputs'], stats=stats, windows=records, checks=checks,
        scope='Fresh source district-lookup displacement only; no terrain or final ownership.'))
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks,
        warp=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
