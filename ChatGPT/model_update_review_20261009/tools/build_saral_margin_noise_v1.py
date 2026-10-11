"""Full-native margin noise and exact registered sampling of prior seed fields."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_source_noise_v3 as noise
import carrand_source_noise_v1 as base
import carrand_gap_source_v1 as random_access
import build_carrand_families_v1 as families
import cearoi_noise_v1 as legacy
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
PROFILE=PKG/'profiles/saral_margin_noise_v1.json'

def seed_windows(stats,boxes):
    shape=stats['shape'];values=[np.zeros((b[1]-b[0],b[3]-b[2])) for b in boxes]
    for k in range(stats['octaves']):
        coeff,step,pad=base.coefficients(shape,stats['scale_px'],stats['seed_keys'],k)
        for b,v in zip(boxes,values):
            v+=stats['persistence']**k*ndi.affine_transform(coeff,np.diag(step),offset=[(b[0]+.5)*step[0]-.5+pad,(b[2]+.5)*step[1]-.5+pad],output_shape=v.shape,order=3,mode='nearest',prefilter=False)
        del coeff
    total=sum(stats['persistence']**k for k in range(stats['octaves']))
    return [((v/total-stats['raw_mean'])/stats['raw_std']).astype(np.float32) for v in values]

def worker(report):
    cfg=load_json(PROFILE);docs={}
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];docs[k]=load_json(ROOT/r['path'])
    ctx=docs['context'];assert ctx['passed'];b=ctx['native_bbox'];scale=12/((ctx['dy_km']+ctx['dx_km'])/2);keys=('lp','uplift_field_v7','margin');checks={}
    for shape in [(113,127),(171,203)]:
        expected=legacy.value_noise(shape,scale,*keys,octaves=3).astype(np.float32);expected=np.clip((expected-expected.mean())/max(float(expected.std()),1e-9),-2,2)
        actual,_=noise.unit_windows(shape,scale,keys,[[0,shape[0],0,shape[1]]],octaves=3,block_rows=4);checks['whole_legacy_'+str(shape)]=bool(np.allclose(np.clip(actual[0],-2,2),expected,atol=2e-6,rtol=0))
    v,stats=noise.unit_windows(ctx['native_shape'],scale,keys,[b],octaves=3,block_rows=4);margin=np.clip(v[0],-2,2);del v
    witness=docs['start']['windows'][0];start=random_access.sample_normalized(docs['start']['noise'],[b,witness['bbox']]);checks['start_random_access_replay']=bool(np.allclose(start[1],families.payload(witness)['margin_start_clipped_2'],atol=2e-6,rtol=0))
    witness=docs['seed']['windows'][0];seed=seed_windows(docs['seed']['noise'],[b,witness['bbox']]);checks['seed_random_access_replay']=bool(np.allclose(seed[1],families.payload(witness)['seed_noise'],atol=2e-6,rtol=0))
    dest=report.parent/'SARAL_MARGIN_NOISE_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,margin_clipped_2=margin,margin_start_clipped_2=start[0],seed_noise=seed[0],native_bbox=np.array(b))
    rec=report.parent/'SARAL_MARGIN_NOISE_v1.json'
    write_new_json(rec,dict(inputs=cfg['inputs'],checks=checks,passed=all(checks.values()),native_bbox=b,noise=stats,payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),scope='Original native seeds, lattices and global normalization. No local renormalization or rescaled crop noise.'))
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,noise=dict(path=rec.relative_to(ROOT).as_posix(),**file_identity(rec))))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [noise,base,random_access,families,legacy]]))
