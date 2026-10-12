"""Original global seed/fabric noise over complete raw mountain/hill membership."""
import faulthandler
faulthandler.enable(all_threads=True)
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
    support=read(cfg['inputs']['support']);row=support['payload'];assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    with np.load(ROOT/row['path'],allow_pickle=False) as f:index=f['native_index']
    prior=read(cfg['inputs']['prior']);stats=prior[cfg['stats_key']];h,w=support['native_shape'];witness=[]
    for r in prior['windows']:
        b=r['bbox'];yy,xx=np.mgrid[b[0]:b[1],b[2]:b[3]];witness.append((yy*w+xx).ravel())
    joined=np.unique(np.concatenate([index,*witness]));values=sparse.noise_points([h,w],joined,stats,cfg['normalization'],cfg['block_rows'])
    errors=[]
    for r,idx in zip(prior['windows'],witness):errors.append(float(np.max(np.abs(values[np.searchsorted(joined,idx)]-arrays(r['payload'])[cfg['member']].ravel()))))
    got=values[np.searchsorted(joined,index)];checks=dict(all_prior_windows_replayed=max(errors)<=2e-6,all_raw_stamp_values_finite=bool(len(got)==1349448 and np.isfinite(got).all()))
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_RAW_STAMP_TEXTURE_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,native_index=index,values=got)
    assert dest.stat().st_size<7*1024*1024
    out=report.parent/'CARRAND_RAW_STAMP_TEXTURE_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,name=cfg['name'],cells=len(index),stats=stats,
        maximum_witness_error=max(errors),payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='Every raw mountain/hill source cell, preserving the original seed keys, native coordinates and verified whole-native moments.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args()
    stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');assert stem.startswith('carrand_raw_stamp_texture_') and profile.exists()
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    seen.add(Path(sparse.base.seeds.__file__))
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(sorted(seen))))
