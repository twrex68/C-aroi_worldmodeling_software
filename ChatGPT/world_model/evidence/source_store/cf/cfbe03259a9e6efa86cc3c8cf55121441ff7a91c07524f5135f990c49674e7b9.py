"""Add full-native seeded variation to Carrand's fresh Stage C initial stamps."""
from pathlib import Path
import time
import numpy as np
import carrand_source_noise_v1 as noise
import cearoi_noise_v1 as reference_noise
import cearoi_seeds_v1 as seeds
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE = PKG/'profiles/carrand_seeded_starts_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    for key,row in cfg['inputs'].items():
        if file_identity(ROOT/row['path'])['sha256'] != row['sha256']:
            raise ValueError('Changed input: '+key)
    checks=[]
    def check(name,value,**measure):checks.append(dict(check=name,passed=bool(value),**measure))
    fixture_shape=(97,113); fixture_box=[0,97,0,113]
    for scale,octaves in ((2.,1),(3.,2),(6.4,3),(27.2,2)):
        expected = reference_noise.value_noise(fixture_shape,scale,'lp','uplift_field_v2','seed',octaves=octaves)
        actual,stats = noise.value_windows(fixture_shape,scale,('lp','uplift_field_v2','seed'),[fixture_box],octaves=octaves,block_rows=7)
        error = float(np.max(np.abs(actual[0]-expected)))
        check('whole_legacy_noise_'+str(scale),error<=2e-6,max_abs_error=error)
    if not all(c['passed'] for c in checks):
        write_new_json(report,dict(passed=False,checks=checks));return
    context=load_json(ROOT/cfg['inputs']['context']['path'])
    initial=load_json(ROOT/cfg['inputs']['initial']['path'])
    if not all(c['passed'] for c in initial['checks']):raise ValueError('Initial stamp check failed')
    boxes=[w['bbox'] for w in initial['windows']]
    start=time.perf_counter()
    values,stats=noise.value_windows(context['native_shape'],3.,('lp','uplift_field_v2','seed'),boxes,octaves=2)
    stats['seconds']=time.perf_counter()-start
    rows=[]
    for win,seed in zip(initial['windows'],values):
        path=ROOT/win['payload']['path']
        if file_identity(path)['sha256']!=win['payload']['sha256']:raise ValueError('Changed stamp prefix')
        with np.load(path,allow_pickle=False) as f:a={k:f[k] for k in f.files}
        z=a['z_start_before_noise'].copy();mask=np.isin(a['cls'],(5,6)) & ~a['source_protect']
        z[mask]+=5.0*seed[mask]
        check(win['id']+'_protected_unchanged',np.array_equal(z[a['source_protect']],a['z_start_before_noise'][a['source_protect']]))
        check(win['id']+'_nonstamps_unchanged',np.array_equal(z[~mask],a['z_start_before_noise'][~mask]))
        check(win['id']+'_finite_start',np.isfinite(z).all())
        path=report.with_name(win['id']+'_seeded_start.npz')
        with path.open('xb') as f:np.savez_compressed(f,**a,seed_noise=seed,z_start_before_uplands=z)
        rows.append(dict(id=win['id'],bbox=win['bbox'],payload=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))))
    check('full_native_normalization',stats['global_cells']==context['native_shape'][0]*context['native_shape'][1])
    for key,row in cfg['inputs'].items():check('unchanged_'+key,file_identity(ROOT/row['path'])['sha256']==row['sha256'])
    out=report.with_name('CARRAND_SEEDED_STARTS_v1.json')
    write_new_json(out,dict(inputs=cfg['inputs'],windows=rows,noise=stats,checks=checks,
        runnable_uplift_field=False,fresh_stage_c_complete=False,
        scope='Fresh stamp start through the legacy low-start/seed-noise equation. Complete Stage C regional/family/fabric/upland and source-support passes are still required. Noise uses full native seed lattice and normalization; arithmetic differs within verified numerical tolerance.'))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,
        seeded_starts=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),fresh_stage_c_complete=False))


if __name__=='__main__':
    raise SystemExit(bounded.run(__file__,PROFILE,worker,
        extra_sources=(Path(noise.__file__),Path(reference_noise.__file__),Path(seeds.__file__))))
