"""All-point direct interpolation or original rectangular warp oracle."""
import argparse
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import carrand_source_noise_v1 as noise
import carrand_family_warp_v1 as warp

def worker(report,profile):
    cfg=load_json(profile)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    doc=read(cfg['inputs']['texture']);support=read(cfg['inputs']['support']);actual=arrays(doc['payload'])
    idx=actual['native_index'];h,w=support['native_shape'];yy,xx=np.divmod(idx,w)
    checks={};maximum=0.
    if cfg['kind']=='noise':
        stats=doc['stats'];persistence=stats.get('persistence',.5);expected=np.zeros(len(idx),np.float64)
        for octave in range(stats['octaves']):
            coeff,step,pad=noise.coefficients([h,w],stats['scale_px'],stats['seed_keys'],octave)
            # Independent direct coordinates instead of full-row affine sampling.
            coords=np.vstack(((yy+.5)*step[0]-.5+pad,(xx+.5)*step[1]-.5+pad))
            expected+=persistence**octave*ndi.map_coordinates(coeff,coords,order=3,mode='nearest',prefilter=False)
            del coeff,coords
        expected/=sum(persistence**k for k in range(stats['octaves']))
        if cfg['normalization']=='value':expected=((expected-stats['raw_mean'])/stats['raw_std']).astype(np.float32)
        else:
            expected=((expected-stats['first_mean'])/stats['first_std']).astype(np.float32)
            expected=np.clip((expected-np.float32(stats['stagec_mean']))/np.float32(stats['stagec_std']),-2,2)
        maximum=float(np.max(np.abs(expected-actual['values'])))
        checks['all_698576_direct_coordinate_samples_match']=maximum<=2e-6
    else:
        boxes=[r['bbox'] for r in support['tiles']]
        windows,stats=warp.warp_axis([h,w],support['dy_km'],support['dx_km'],25.,120.,'lp',cfg['axis'],boxes)
        checks['original_complete_warp_moments_exact']=stats==doc['stats']
        tile=(yy//128)*((w+127)//128)+xx//128;count=0
        for row,b,field in zip(support['tiles'],boxes,windows):
            sel=np.flatnonzero(tile==row['tile']);got=field[yy[sel]-b[0],xx[sel]-b[2]]
            maximum=max(maximum,float(np.max(np.abs(got-actual['values'][sel]))));count+=len(sel)
        checks['all_698576_original_rectangular_warp_samples_exact']=maximum==0 and count==len(idx)==698576
    checks['exact_original_membership']=np.array_equal(idx,arrays(read(cfg['inputs']['support'])['payload'])['margin_native_index'])
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_MARGIN_TEXTURE_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,name=doc['name'],cells=len(idx),maximum_error=maximum,
        scope='All saved points compared with direct map-coordinate interpolation or the original rectangular warp sampler, preserving global moments and seed order.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))

if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args()
    stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');assert stem.startswith('carrand_margin_texture_verified_') and profile.exists()
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    seen.add(Path(noise.seeds.__file__))
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(sorted(seen))))
