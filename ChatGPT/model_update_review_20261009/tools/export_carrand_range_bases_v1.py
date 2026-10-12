"""Retain exact whole-class-4 component bases for every owned range cell."""
import ast
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members, Components

PROFILE=PKG/'profiles/carrand_range_bases_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    registry=read(cfg['inputs']['registry']);prior=read(cfg['inputs']['context'])
    rows=registry['ranges'];boxes=[r['bbox'] for r in rows];h,w=registry['native_shape']
    z=np.load(ROOT/cfg['inputs']['z13']['path'],mmap_mode='r',allow_pickle=False)
    ref=np.load(ROOT/cfg['inputs']['reference']['path'],mmap_mode='r',allow_pickle=False)
    stream=Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'],'cls')))
    builder=Components(w,boxes)
    for y in range(0,h,64):
        n=min(64,h-y);a=stream.rows(n)
        builder.add(a['cls']==4,y,z[y:y+n],ref[y:y+n])
    stream.close();summary,labels=builder.finish([0,h,0,w])
    old=prior['components']['range_stamp']
    checks=dict(all_whole_range_stamp_records_exact=summary==old)
    assert all(checks.values()),checks
    lo=np.zeros(summary['n_components']+1,np.float32)
    for r in summary['records']:lo[r['label']]=r['z13_min']
    geometries={r['range_id']:r for i in range(1,7) for r in read(cfg['inputs'][f'part_{i}'])['ranges']}
    result=[]
    for r,b,lab in zip(rows,boxes,labels):
        idx=arrays(geometries[r['range_id']]['payload'])['native_index'];yy,xx=np.divmod(idx,w)
        ids=lab[yy-b[0],xx-b[2]];assert (ids>0).all()
        dest=report.parent/f'RANGE_{r["range_id"]:02d}_BASE_v1.npz'
        with dest.open('xb') as f:np.savez_compressed(f,native_index=idx,range_stamp_label=ids,stamp_base_m=lo[ids])
        result.append(dict(range_id=r['range_id'],cells=len(idx),component_ids=np.unique(ids).tolist(),
            payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
    dest=report.parent/'CARRAND_RANGE_BASES_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,components=summary,ranges=result,
        scope='Original class-4 component bases, distinguished from range ownership IDs. No crop minima or range-ID minima substitute for component bases.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
