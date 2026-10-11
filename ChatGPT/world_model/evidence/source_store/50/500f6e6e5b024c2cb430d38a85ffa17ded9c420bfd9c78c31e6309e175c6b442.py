"""Original whole-native fjord texture fields sampled in active pilot windows."""
from pathlib import Path
import numpy as np
import carrand_source_noise_v3 as noise
import carrand_source_noise_v1 as base
import cearoi_noise_v1 as legacy
import cearoi_seeds_v1 as seeds
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_fjord_noise_v1.json'


def worker(report):
    cfg = load_json(PROFILE); paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']: raise ValueError('Changed input '+k)
    support = load_json(paths['support']); geom = load_json(paths['provinces']); px = (geom['dy_km']+geom['dx_km'])/2.
    wins = [r for r in support['windows'] if r['fjord_stage_pending']]; fields = {r['id']:{} for r in wins}; stats = {}; checks=[]
    for key, km in [('fjord', 25.), ('fjord_k', 20.)]:
        scale=max(2., km/px); keys=('lp','uplift_field_v9',key); shape=(139,173)
        expected=legacy.value_noise(shape,scale,*keys,octaves=3).astype(np.float32)
        expected=np.clip((expected-expected.mean())/max(float(expected.std()),1e-9),-2.5,2.5)
        actual,_=noise.unit_windows(shape,scale,keys,[[0,shape[0],0,shape[1]]],block_rows=17)
        error=float(np.max(np.abs(expected-actual[0])))
        checks.append(dict(check=key+'_original_complete_noise',passed=error<=2e-6,max_abs_noise_units=error))
        if error>2e-6:raise ValueError('Noise oracle failed')
        values,stats[key]=noise.unit_windows(support['native_shape'],scale,keys,[r['bbox'] for r in wins],block_rows=8)
        for r,value in zip(wins,values):fields[r['id']][key]=value
    records=[]
    for r in wins:
        dest=report.with_name(r['id']+'_fjord_noise.npz')
        with dest.open('xb') as f:np.savez_compressed(f,**fields[r['id']],native_bbox=np.array(r['bbox'],np.int32))
        records.append(dict(id=r['id'],bbox=r['bbox'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
    for k,p in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(p)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_FJORD_NOISE_v1.json')
    write_new_json(out,dict(inputs=cfg['inputs'],windows=records,noise=stats,checks=checks,scope='Whole-native fjord texture at original 25 and 20 km scales and seed keys.'))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,noise=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(noise.__file__),Path(base.__file__),Path(legacy.__file__),Path(seeds.__file__))))
