"""All-point independent direct-coordinate source texture verification."""
import faulthandler
faulthandler.enable(all_threads=True)
import argparse
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import carrand_source_noise_v1 as noise


def worker(report,profile):
    cfg=load_json(profile)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    doc=read(cfg['inputs']['texture']);support=read(cfg['inputs']['support']);actual=arrays(doc['payload'])
    idx=actual['native_index'];h,w=support['native_shape'];stats=doc['stats'];persistence=stats.get('persistence',.5)
    expected=np.zeros(len(idx),np.float64)
    for octave in range(stats['octaves']):
        coeff,step,pad=noise.coefficients([h,w],stats['scale_px'],stats['seed_keys'],octave)
        # Independent direct-coordinate interpolation; chunks bound temporary memory.
        for start in range(0,len(idx),65536):
            stop=min(start+65536,len(idx));yy,xx=np.divmod(idx[start:stop],w)
            coords=np.vstack(((yy+.5)*step[0]-.5+pad,(xx+.5)*step[1]-.5+pad))
            expected[start:stop]+=persistence**octave*ndi.map_coordinates(coeff,coords,order=3,mode='nearest',prefilter=False)
        del coeff,coords
    expected/=sum(persistence**k for k in range(stats['octaves']))
    if cfg['normalization']=='value':expected=((expected-stats['raw_mean'])/stats['raw_std']).astype(np.float32)
    else:
        expected=((expected-stats['first_mean'])/stats['first_std']).astype(np.float32)
        expected=np.clip((expected-np.float32(stats['stagec_mean']))/np.float32(stats['stagec_std']),-2,2)
    error=float(np.max(np.abs(expected-actual['values'])))
    binding=support['payload'];assert file_identity(ROOT/binding['path'])['sha256']==binding['sha256']
    with np.load(ROOT/binding['path'],allow_pickle=False) as f:source_index=f['native_index']
    checks=dict(all_1349448_direct_coordinate_samples_match=error<=2e-6 and len(idx)==1349448,
        exact_full_raw_membership=np.array_equal(idx,source_index),all_values_finite=bool(np.isfinite(actual['values']).all()))
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_RAW_STAMP_TEXTURE_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,name=doc['name'],cells=len(idx),maximum_error=error,
        scope='Every source texture point independently evaluated using map_coordinates rather than full-width affine row sampling. Original global moments and seed implementation retained.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args()
    stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');assert stem.startswith('carrand_raw_stamp_texture_verified_') and profile.exists()
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    seen.add(Path(noise.seeds.__file__))
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(sorted(seen))))
