"""Evaluate the actual full-native Stage C regional seed fields for the pilot."""
from pathlib import Path
import numpy as np
import carrand_source_noise_v2 as noise
import carrand_source_noise_v1 as noise_base
import cearoi_noise_v1 as legacy
import cearoi_seeds_v1 as seeds
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_regional_noise_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for r in cfg['inputs'].values():
        if file_identity(ROOT/r['path'])['sha256']!=r['sha256']:raise ValueError('Input identity')
    context=load_json(ROOT/cfg['inputs']['context']['path']);prov=load_json(ROOT/cfg['inputs']['provinces']['path'])
    windows=context['windows'];boxes=[w['bbox'] for w in windows];px=(prov['dy_km']+prov['dx_km'])/2
    fields=[dict() for _ in windows];records=[];checks=[]
    for name,km in (('region_lobes',60.),('region_k',18.),('region_sector',60.)):
        keys=('lp','uplift_field_v9',name);scale=max(2.,km/px)
        sample_shape=(93,117)
        reference=legacy.value_noise(sample_shape,scale,*keys,octaves=3)
        reference=np.clip((reference-reference.mean())/max(float(reference.std()),1e-9),-2.5,2.5)
        sample,_=noise.unit_windows(sample_shape,scale,keys,[[0,93,0,117]])
        error=float(np.max(np.abs(sample[0]-reference)))
        checks.append(dict(check=name+'_complete_legacy_reference',passed=error<=2e-6,max_abs_error=error))
        if error>2e-6:raise ValueError('Stage C normalization mismatch')
        values,stats=noise.unit_windows(context['native_shape'],scale,keys,boxes)
        records.append(dict(name=name,wavelength_km=km,**stats))
        for result,v in zip(fields,values):result[name]=v
    rows=[]
    for win,data in zip(windows,fields):
        p=report.with_name(win['id']+'_regional_noise.npz')
        with p.open('xb') as f:np.savez_compressed(f,**data,native_bbox=np.array(win['bbox'],np.int32))
        rows.append(dict(id=win['id'],bbox=win['bbox'],payload=dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p))))
    for k,r in cfg['inputs'].items():
        checks.append(dict(check='unchanged_'+k,passed=file_identity(ROOT/r['path'])['sha256']==r['sha256']))
    out=report.with_name('CARRAND_REGIONAL_NOISE_v1.json')
    write_new_json(out,dict(inputs=cfg['inputs'],windows=rows,fields=records,checks=checks,
        scope='Original Stage C regional noise keys and full native normalization; float32 reduction order agrees numerically, not guaranteed byte-identically.'))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,
        noise=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),fresh_stage_c_complete=False))


if __name__=='__main__':
    raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(noise.__file__),Path(noise_base.__file__),Path(legacy.__file__),Path(seeds.__file__))))
