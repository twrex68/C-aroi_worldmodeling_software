"""Complete original summit envelope and nearest-lone family for contact uplands."""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import carrand_source_context_v1 as context
import build_carrand_families_v1 as family
import inspect_carrand_source_support_v1 as crops

PROFILE=PKG/'profiles/carrand_contact_lone_context_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    support=read(cfg['inputs']['support']);membership=read(cfg['inputs']['membership']);prior=read(cfg['inputs']['previous_context'])
    g=read(cfg['inputs']['provinces']);dy,dx=g['dy_km'],g['dx_km'];px=(dy+dx)/2;h,w=support['native_shape'];halo=144
    active=[r for r in membership['domains'] if r['eligible_lone_upland_cells']]
    assert [r['id'] for r in active]==['contact_domain_1']
    wins=active+prior['windows'];boxes=[[r['bbox'][0]-halo,r['bbox'][1]+halo,r['bbox'][2]-halo,r['bbox'][3]+halo] for r in wins]
    assert all(0<=b[0]<b[1]<=h and 0<=b[2]<b[3]<=w for b in boxes)
    builder=context.Components(w,boxes);ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)
    z13=np.load(paths['z13'],mmap_mode='r',allow_pickle=False);source=context.Members({'cls':(paths['partition'],'cls')})
    classes=[np.empty((b[1]-b[0],b[3]-b[2]),np.uint8) for b in boxes]
    for y in range(0,h,96):
        n=min(96,h-y);cls=source.rows(n)['cls'];builder.add(cls==5,y,z13[y:y+n],ref[y:y+n])
        for b,out in zip(boxes,classes):
            ya,yb=max(y,b[0]),min(y+n,b[1])
            if ya<yb:out[ya-b[0]:yb-b[0]]=cls[ya-y:yb-y,b[2]:b[3]]
    source.close();stats,labels=builder.finish([0,h,0,w]);del ref,z13,builder
    checks={'all_global_lone_component_statistics_exact':stats==support['components']['lone_stamp']}
    peaks=np.zeros(stats['n_components']+1,np.float32)
    for r in stats['records']:peaks[r['label']]=r['reference_max']
    with np.load(paths['district_data'],allow_pickle=False) as f:district=f['district']
    api=family.source_api(paths['source']);ruled={r['range_id']:r['family_code'] for r in read(cfg['inputs']['ruled'])['ranges'] if r['sheet']=='lp'}
    output=[];records=[]
    for win,b,cls,lab in zip(wins,boxes,classes,labels):
        old=win['id']=='wuran_shore';saved=arrays(win['payload'])
        eligible=saved['eligible_lone_cluster'] if old else saved['eligible_lone_upland']
        wh,ww=eligible.shape;inner=(slice(halo,halo+wh),slice(halo,halo+ww))
        lone=cls==5;top=np.where(lone,peaks[lab],0.).astype(np.float32);size=max(3,int(round(60./px))|1)
        env=ndi.gaussian_filter(ndi.maximum_filter(top,size=size),20./px)
        required=size//2+int(4*(20./px)+.5)
        small=top[halo-required:halo+wh+required,halo-required:halo+ww+required]
        oracle=ndi.gaussian_filter(ndi.maximum_filter(small,size=size),20./px)[required:required+wh,required:required+ww]
        checks[win['id']+'_complete_envelope_halo']=np.array_equal(env[inner],oracle)
        dist,(ny,nx)=ndi.distance_transform_edt(~lone,return_indices=True);ny=ny[inner]+b[0];nx=nx[inner]+b[2]
        maxdist=float(dist[inner][eligible].max())
        checks[win['id']+'_complete_nearest_lone']=maxdist<halo+1
        py,pxx=int(np.ceil(400./dy))+2,int(np.ceil(400./dx))+2
        qb=[max(0,int(ny.min())-py),min(h,int(ny.max())+py+1),max(0,int(nx.min())-pxx),min(w,int(nx.max())+pxx+1)]
        cc=crops.member_crops(paths['partition'],'cls',[qb])[0];owner=crops.member_crops(paths['ranges'],'owner',[qb])[0]
        near=family.within_reach(cc,owner,ruled,dy,dx,400.);ly,lx=ny-qb[0],nx-qb[2]
        df=family.block_lookup(district,ny,nx);fallback=np.where(np.isin(df,api['MOUNTAIN_FAMILY_CODES']),df,1)
        fam=np.where(near['within_range_reach'][ly,lx],near['nearest_family'][ly,lx],fallback).astype(np.uint8)
        checks[win['id']+'_complete_family_reach']=min(py*dy,pxx*dx)>400.
        out=dict(lone_summit_envelope_m=env[inner].copy(),eligible_lone_cluster=eligible,nearest_lone_family=fam,
            nearest_lone_y=ny,nearest_lone_x=nx,nearest_lone_component=lab[ny-b[0],nx-b[2]],native_bbox=np.asarray(win['bbox'],np.int32))
        if old:
            checks['earlier_wuran_lone_context_exact']=all(np.array_equal(v,saved[k]) for k,v in out.items())
        else:
            out.update(source_context_cls=cls,source_context_lone_label=lab,source_context_bbox=np.asarray(b,np.int32))
            output.append(out);records.append(dict(id=win['id'],bbox=win['bbox'],active_cells=int(eligible.sum()),
                envelope_halo_required=required,context_bbox=b,maximum_active_lone_distance_px=maxdist,
                nearest_possible_omitted_lone_distance_px=halo+1,source_lone_ids=np.unique(out['nearest_lone_component'][eligible]).tolist()))
        del dist,ny,nx,near,cc,owner,top,env,oracle,small
    assert all(checks.values()),checks
    for rec,out in zip(records,output):
        dest=report.parent/(rec['id']+'_lone_context_v1.npz')
        with dest.open('xb') as f:np.savez_compressed(f,**out)
        rec['payload']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))
    out=report.parent/'CARRAND_CONTACT_LONE_CONTEXT_v1.json'
    write_new_json(out,dict(passed=True,checks=checks,inputs=cfg['inputs'],domains=records,
        scope='Full original component summit envelope, certified nearest-lone support and unwarped source family for all eligible contact-domain lone uplands. Earlier Wuran context replayed exactly. No current elevation carry or terrain growth yet.'))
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
