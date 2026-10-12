"""Fresh current-source family fields over both contact domains."""
import ast
import io
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import build_carrand_families_v1 as family
import carrand_family_warp_v1 as warp
import inspect_carrand_source_support_v1 as crops

PROFILE=PKG/'profiles/carrand_contact_families_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    support=read(cfg['inputs']['support']);g=read(cfg['inputs']['provinces'])
    h,w=support['native_shape'];dy,dx=g['dy_km'],g['dx_km'];wins=support['domains'];checks={};warps={};stats={}
    for axis in ('y','x'):
        old=read(cfg['inputs']['warp_'+axis]);assert all(c['passed'] for c in old['checks'])
        vals,stats[axis]=warp.warp_axis((h,w),dy,dx,25.,120.,'lp',axis,[r['bbox'] for r in wins+old['windows']])
        checks[axis+'_global_warp_statistics_exact']=stats[axis]==old['stats']
        checks[axis+'_all_saved_warp_windows_exact']=all(np.array_equal(v,arrays(r['payload'])['displacement_km']) for
            v,r in zip(vals[len(wins):],old['windows']))
        warps[axis]=vals[:len(wins)]
    api=family.source_api(paths['source']);reach=api['LONE_REACH_KM'];block=api['BLOCK']
    dl=family.districts.load_districts('lp',purpose='terrain')
    frozen={k.replace('\\','/'):v for rows in load_json(paths['freeze'])['files'].values() for k,v in rows.items()}
    for k in ('district_data','district_report'):
        assert frozen[paths[k].relative_to(ROOT).as_posix()]==cfg['inputs'][k]['sha256']
    with np.load(paths['district_data'],allow_pickle=False) as f:
        checks['frozen_terrain_district_gate']=np.array_equal(dl['district'],f['district']) and np.array_equal(dl['glacial'],f['glacial'])
    with np.load(paths['structure'],allow_pickle=False) as f:coherence=f['coherence'].astype(np.float32)
    ruled={r['range_id']:r['family_code'] for r in read(cfg['inputs']['ruled'])['ranges'] if r['sheet']=='lp'}
    py=int(np.ceil(reach/dy))+2;px=int(np.ceil(reach/dx))+2
    boxes=[[max(0,r['bbox'][0]-py),min(h,r['bbox'][1]+py),max(0,r['bbox'][2]-px),min(w,r['bbox'][3]+px)] for r in wins]
    classes=crops.member_crops(paths['partition'],'cls',boxes);owners=crops.member_crops(paths['ranges'],'owner',boxes)
    outputs=[];records=[]
    for i,(win,box,cls,owner) in enumerate(zip(wins,boxes,classes,owners)):
        b=win['bbox'];sl=(slice(b[0]-box[0],b[1]-box[0]),slice(b[2]-box[2],b[3]-box[2]))
        raw=arrays(win['payload']);near={k:v[sl].copy() for k,v in family.within_reach(cls,owner,ruled,dy,dx,reach).items()}
        checks[win['id']+'_exact_original_classes']=np.array_equal(raw['cls'],cls[sl])
        omitted=min((b[0]-box[0]+1)*dy,(box[1]-b[1]+1)*dy,(b[2]-box[2]+1)*dx,(box[3]-b[3]+1)*dx)
        checks[win['id']+'_complete_ruled_range_reach']=omitted>reach
        yy,xx=np.mgrid[b[0]:b[1],b[2]:b[3]]
        ly=np.clip(np.rint(yy+warps['y'][i]/dy),0,h-1).astype(np.intp)
        lx=np.clip(np.rint(xx+warps['x'][i]/dx),0,w-1).astype(np.intp)
        df=family.block_lookup(dl['district'],yy,xx,block).astype(np.uint8)
        bg=family.block_lookup(dl['district'],ly,lx,block).astype(np.uint8)
        fallback=np.where(np.isin(df,api['MOUNTAIN_FAMILY_CODES']),df,1).astype(np.uint8)
        cc=raw['cls'];ranges=cc==4;mountains=np.isin(cc,(4,5,6))
        fam=np.where(ranges,near['ruled_range_family'],np.where(mountains&near['within_range_reach'],near['nearest_family'],np.where(mountains,fallback,bg))).astype(np.uint8)
        fam[ranges&(near['ruled_range_family']==0)]=fallback[ranges&(near['ruled_range_family']==0)]
        out=dict(near,family=fam,district_family_raw=df,district_family_warped=bg,
                 glacial=family.block_lookup(dl['glacial'],yy,xx,block).astype(bool),
                 coherence=np.clip(family.block_lookup(coherence,yy,xx,block),0,1),
                 warp_y_km=warps['y'][i],warp_x_km=warps['x'][i],native_bbox=np.asarray(b,np.int32))
        outputs.append(out);records.append(dict(id=win['id'],bbox=b,range_context_bbox=box,
            omitted_range_distance_lower_bound_km=float(omitted),within_range_reach_cells=int(near['within_range_reach'].sum()),
            family_counts={str(int(k)):int(v) for k,v in zip(*np.unique(fam,return_counts=True))}))
    assert all(checks.values()),checks
    encoded=[]
    for out in outputs:
        buf=io.BytesIO();np.savez_compressed(buf,**out);encoded.append(buf.getvalue())
    assert sum(map(len,encoded))<7*1024*1024,'Family source output exceeds bounded allowance'
    for rec,data in zip(records,encoded):
        dest=report.parent/(rec['id']+'_families_v1.npz')
        with dest.open('xb') as f:f.write(data)
        rec['payload']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))
    out=report.parent/'CARRAND_CONTACT_FAMILIES_v1.json'
    write_new_json(out,dict(passed=True,checks=checks,inputs=cfg['inputs'],warp_statistics=stats,domains=records,
        scope='Fresh whole-native warped background, unwarped mountain family, glacial and coherence fields with complete 400 km ruled range support. Later upland overrides remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    seen.add(Path(family.districts.__file__))
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
