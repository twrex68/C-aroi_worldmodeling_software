"""Locate missing original base-rise context without accepting truncated fields."""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays

PROFILE=PKG/'profiles/carrand_contact_base_support_diagnosis_v1.json'


def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    docs={k:read(cfg['inputs'][k]) for k in ('support','fields','provinces')}
    dy=docs['provinces']['dy_km'];dx=docs['provinces']['dx_km'];radius=int(4*5/((dy+dx)/2)+.5)
    wins=docs['fields']['domains'];box=[min(r['bbox'][0] for r in wins),max(r['bbox'][1] for r in wins),min(r['bbox'][2] for r in wins),max(r['bbox'][3] for r in wins)]
    shape=(box[1]-box[0],box[3]-box[2]);src=np.zeros(shape,bool);known=np.zeros(shape,bool);lone=np.zeros(shape,np.int32)
    for win in wins:
        raw=arrays(next(r for r in docs['support']['domains'] if r['id']==win['id'])['payload']);f=arrays(win['payload']);b=win['bbox']
        sl=(slice(b[0]-box[0],b[1]-box[0]),slice(b[2]-box[2],b[3]-box[2]))
        v=(f['upl_type']>0)&~np.isin(raw['cls'],(0,1,2,4,5))&(raw['lake_id']==0)
        assert np.array_equal(src[sl][known[sl]],v[known[sl]])
        src[sl]=v;known[sl]=True;lone[sl]=raw['lone_stamp_label']
    distance,(yy,xx)=ndi.distance_transform_edt(~src,sampling=(dy,dx),return_indices=True)
    gy,gx=np.indices(shape);edge=np.minimum.reduce(((gy+1)*dy,(shape[0]-gy)*dy,(gx+1)*dx,(shape[1]-gx)*dx))
    omitted=np.minimum(edge,ndi.distance_transform_edt(known,sampling=(dy,dx))) if (~known).any() else edge
    rows=[]
    for win in wins:
        b=win['bbox'];core=np.zeros(shape,bool);core[b[0]-box[0]+23:b[1]-box[0]-23,b[2]-box[2]+23:b[3]-box[2]-23]=True
        targets=core&(lone>0)&(distance<=10.)
        need=ndi.maximum_filter(targets.astype(np.uint8),size=2*radius+1)>0;bad=need&(distance>=omitted)
        y,x=np.nonzero(bad);failed_targets=targets&(ndi.maximum_filter(bad.astype(np.uint8),size=2*radius+1)>0)
        count=[]
        for j in np.unique(lone[failed_targets]):count.append(dict(component=int(j),target_cells=int((failed_targets&(lone==j)).sum())))
        rows.append(dict(id=win['id'],needed_cells=int(need.sum()),uncertified_cells=int(bad.sum()),affected_lones=count,
            uncertified_bbox=[int(y.min()+box[0]),int(y.max()+box[0]+1),int(x.min()+box[2]),int(x.max()+box[2]+1)] if len(y) else None,
            examples=[dict(y=int(a+box[0]),x=int(bx+box[2]),nearest_y=int(yy[a,bx]+box[0]),nearest_x=int(xx[a,bx]+box[2]),
                known_distance_km=float(distance[a,bx]),omitted_lower_bound_km=float(omitted[a,bx])) for a,bx in zip(y[:12],x[:12])],
            union_context_sufficient=not bool(bad.any())))
    out=report.parent/'CARRAND_CONTACT_BASE_SUPPORT_DIAGNOSIS_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],domains=rows,union_bbox=box,
        scope='Diagnostic of required base-rise support using both saved domains; does not waive any failed context cell, crop output further or certify terrain.'))
    write_new_json(report,dict(passed=True,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
