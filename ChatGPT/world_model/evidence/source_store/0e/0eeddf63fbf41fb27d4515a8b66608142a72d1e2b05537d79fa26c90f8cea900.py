"""Retain original pass-noise values and exact full-sheet driver moments."""
import hashlib
import sys
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound


def digest(a):
    return hashlib.sha256(memoryview(np.ascontiguousarray(a)).cast('B')).hexdigest()


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values(): bound(ref)
    source = load_json(bound(cfg['inputs']['regional_source']))
    assert source['passed'] and source['initial_region'] == cfg['initial_region']
    box = source['native_bbox']; spec = cfg['noise']; shape = (7572, 8192)
    sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_noise_v1 as noise
    import cearoi_s12_sheet_geom_v2 as geometry
    assert file_identity(noise.__file__) == {k:cfg['inputs']['noise_source'][k] for k in ('sha256', 'bytes')}
    step = float(np.mean(geometry.sheet_geom('lp', *shape).mean_step_km()))
    allowed = {f'start{s}':dict(id=f'start{s}', scale_km=s, keys=['lp','lem_v19','pass_start',s], octaves=2, driver_dtype='<f4') for s in (12,6,3)}
    allowed['rim6'] = dict(id='rim6', scale_km=6, keys=['lp','lem_v20','pass_rim',6], octaves=2, driver_dtype='<f8')
    assert spec == allowed[spec['id']]
    field = noise.value_noise(shape, max(2., spec['scale_km']/step), *spec['keys'], octaves=spec['octaves'])
    raw_hash = digest(field)
    selected = field[box[0]:box[1],box[2]:box[3]].copy()
    # D47 casts before taking moments: float32 for starts, float64 for the rim.
    operand = field.astype(np.dtype(spec['driver_dtype']))
    mu, sd = operand.mean(), max(float(operand.std()), 1e-9)
    part = operand[box[0]:box[1],box[2]:box[3]]
    unit = np.clip((part-mu)/sd,-2.5,2.5) if spec['id'] != 'rim6' else np.clip(.5+.25*(part-mu)/sd,0.,1.)
    checks = dict(original_full_sheet_noise=True, exact_driver_cast_before_moments=True,
                  finite_full_field=bool(np.isfinite(field).all()), source_support_shape_exact=selected.shape==tuple(source['native_shape']),
                  raw_float32_retained=selected.dtype == np.float32,
                  finite_original_normalized_operand=bool(np.isfinite(unit).all()))
    dest = report.parent/'CARRAND_HELD_NOISE_v1.npz'
    with dest.open('xb') as f: np.savez_compressed(f, raw_noise=selected, driver_normalized_noise=unit, native_bbox=np.asarray(box))
    fields = {k:dict(shape=list(v.shape),dtype=v.dtype.str,sha256=digest(v)) for k,v in dict(raw_noise=selected,driver_normalized_noise=unit).items()}
    with np.load(dest,allow_pickle=False) as f:
        checks['retained_raw_and_normalized_values_exact'] = all(digest(f[k])==v['sha256'] for k,v in fields.items())
    checks['below_output_budget'] = dest.stat().st_size < 126*1048576
    assert all(checks.values()),checks
    doc = report.parent/'CARRAND_HELD_NOISE_v1.json'
    write_new_json(doc,dict(passed=True,inputs=cfg['inputs'],spec=spec,checks=checks,native_bbox=box,native_shape=list(shape),
        global_cells=field.size,global_float32_sha256=raw_hash,driver_moment_dtype=spec['driver_dtype'],
        driver_mean=float(mu),driver_std=sd,mean_step_km=step,fields=fields,
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),saddle_heights_applied=False,
        scope='Exact original full-LP seeded noise and driver normalization. Both raw float32 support and cast-correct normalized support retained. Full temporary field hash and moments retained; all outside-support values remain reproducible from pinned original seeds/code. No terrain changed.'))
    write_new_json(report,dict(passed=True,control=dict(path=doc.relative_to(ROOT).as_posix(),**file_identity(doc))))
