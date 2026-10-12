"""Global-moment source textures over all exact margin and hole cells."""
import argparse
import ast
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import carrand_sparse_source_v1 as sparse

def worker(report,profile):
    cfg=load_json(profile)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    support=read(cfg['inputs']['support']);a=arrays(support['payload']);index=a['margin_native_index'].copy();del a
    prior=read(cfg['inputs']['prior']);h,w=support['native_shape'];windows=prior.get('windows',[dict(bbox=prior.get('native_bbox'),payload=prior.get('payload'))])
    witness=[]
    for row in windows:
        b=row['bbox'];yy,xx=np.mgrid[b[0]:b[1],b[2]:b[3]];witness.append((yy*w+xx).ravel())
    joined=np.unique(np.concatenate([index,*witness]));checks={}
    if cfg['kind']=='noise':
        values=sparse.noise_points([h,w],joined,prior['noise'],cfg['normalization'],cfg['block_rows'])
        stats=prior['noise']
    else:
        values,stats=sparse.warp_points([h,w],support['dy_km'],support['dx_km'],25.,120.,'lp',cfg['axis'],joined)
        checks['whole_native_warp_moments_exact']=stats==prior['stats']
    errors=[]
    for row,idx in zip(windows,witness):
        expected=arrays(row['payload'])[cfg['member']].ravel();got=values[np.searchsorted(joined,idx)]
        errors.append(float(np.max(np.abs(expected-got))))
    checks['all_prior_saved_windows_replayed']=max(errors)<=2e-6
    got=values[np.searchsorted(joined,index)];checks['all_exact_margin_cells_finite']=bool(len(got)==support['margin_cells'] and np.isfinite(got).all())
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_MARGIN_TEXTURE_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,native_index=index,values=got)
    out=report.parent/'CARRAND_MARGIN_TEXTURE_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,name=cfg['name'],cells=len(index),stats=stats,
        maximum_witness_error=max(errors),witnesses=len(errors),payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='Original native source noise or family warp sampled at every margin/hole cell. Full native normalization and every prior saved window retained; no local rescaling or new seed.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))

if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args()
    stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');assert stem.startswith('carrand_margin_texture_') and profile.exists()
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    seen.add(Path(sparse.base.seeds.__file__))
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(sorted(seen))))
