"""Full-native normalized 18 km lone-cluster seed field."""
from pathlib import Path
import numpy as np
import carrand_source_noise_v3 as noise
import carrand_source_noise_v1 as base
import cearoi_noise_v1 as legacy
import cearoi_seeds_v1 as seeds
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_lone_noise_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    ctx=load_json(paths['context']);active=load_json(paths['lone_context']);g=load_json(paths['provinces']);scale=18./((g['dy_km']+g['dx_km'])/2.);keys=('lp','uplift_field_v9','lonecluster')
    shape=(139,173);ref=legacy.value_noise(shape,scale,*keys,octaves=3).astype(np.float32);ref=np.clip((ref-ref.mean())/max(float(ref.std()),1e-9),-2.5,2.5)
    test,_=noise.unit_windows(shape,scale,keys,[[0,shape[0],0,shape[1]]]);err=float(np.max(np.abs(test[0]-ref)));checks=[dict(check='complete_original_noise',passed=err<=2e-6,max_abs_noise_units=err)]
    if err>2e-6:raise ValueError('Original noise oracle failed')
    values,stats=noise.unit_windows(ctx['native_shape'],scale,keys,[r['bbox'] for r in active['windows']]);records=[]
    for r,value in zip(active['windows'],values):
        dest=report.with_name(r['id']+'_lone_noise.npz')
        with dest.open('xb') as f:np.savez_compressed(f,lonecluster=value,native_bbox=np.array(r['bbox'],np.int32))
        records.append(dict(id=r['id'],bbox=r['bbox'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
    for k,p in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(p)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_LONE_NOISE_v1.json');write_new_json(out,dict(inputs=cfg['inputs'],windows=records,noise=stats,checks=checks))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,noise=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(noise.__file__),Path(base.__file__),Path(legacy.__file__),Path(seeds.__file__))))
