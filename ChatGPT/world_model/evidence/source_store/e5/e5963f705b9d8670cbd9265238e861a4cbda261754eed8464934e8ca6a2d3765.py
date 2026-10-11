"""Complete lone summit envelope and nearest-lone family for active pilot cells."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_source_context_v1 as context
import build_carrand_families_v1 as families
import inspect_carrand_source_support_v1 as reader
import inventory_carrand_v4 as inventory
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_lone_context_v1.json'


def eligible(raw,fields,membership):
    return membership['accepted_cluster'] & (raw['lake_id']==0) & ~fields['source_protect'] & np.isin(raw['cls'],(6,8,9,12)) & (fields['upl_type_before_lone_clusters']==0)


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    ctx=load_json(paths['context']);membership=load_json(paths['membership']);before=load_json(paths['fields']);geom=load_json(paths['provinces'])
    dy,dx=geom['dy_km'],geom['dx_km'];px=(dy+dx)/2.;h,w=ctx['native_shape'];active=[];checks=[]
    for row in ctx['windows']:
        raw=families.payload(row);fields=families.payload(next(r for r in before['windows'] if r['id']==row['id']));m=families.payload(next(r for r in membership['windows'] if r['id']==row['id']))
        lc=eligible(raw,fields,m)
        if lc.any():active.append(dict(row,lc=lc))
    if [r['id'] for r in active]!=['wuran_shore']:raise ValueError('Unexpected active lone-cluster scope')
    halo=144;boxes=[[r['bbox'][0]-halo,r['bbox'][1]+halo,r['bbox'][2]-halo,r['bbox'][3]+halo] for r in active]
    if any(b[0]<0 or b[2]<0 or b[1]>h or b[3]>w for b in boxes):raise ValueError('Context crosses native edge')
    builder=context.Components(w,boxes);ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)
    source=context.Members({'cls':(paths['partition'],'cls')});classes=[np.empty((b[1]-b[0],b[3]-b[2]),np.uint8) for b in boxes]
    for y in range(0,h,96):
        n=min(96,h-y);cls=source.rows(n)['cls'];rr=ref[y:y+n]
        builder.add(cls==5,y,rr,rr)
        for b,out in zip(boxes,classes):
            ya,yb=max(y,b[0]),min(y+n,b[1])
            if ya<yb:out[ya-b[0]:yb-b[0]]=cls[ya-y:yb-y,b[2]:b[3]]
    source.close();stats,labels=builder.finish([0,h,0,w]);del ref,builder
    peaks=np.zeros(stats['n_components']+1,np.float32)
    for r in stats['records']:peaks[r['label']]=r['reference_max']
    ruled={r['range_id']:r['family_code'] for r in load_json(paths['ruled'])['ranges'] if r['sheet']=='lp'}
    with np.load(paths['district_data'],allow_pickle=False) as f:district=f['district']
    api=families.source_api(paths['source']);records=[]
    for win,b,cls,lab in zip(active,boxes,classes,labels):
        lone=cls==5;top=np.where(lone,peaks[lab],0.).astype(np.float32);size=max(3,int(round(60./px))|1)
        env=ndi.gaussian_filter(ndi.maximum_filter(top,size=size),20./px)
        inner=(slice(halo,halo+128),slice(halo,halo+128));minimum_halo=size//2+int(4*(20./px)+.5)
        small=top[halo-minimum_halo:halo+128+minimum_halo,halo-minimum_halo:halo+128+minimum_halo]
        test=ndi.gaussian_filter(ndi.maximum_filter(small,size=size),20./px)[minimum_halo:minimum_halo+128,minimum_halo:minimum_halo+128]
        checks.append(dict(check=win['id']+'_complete_envelope_halo',passed=np.array_equal(env[inner],test)))
        dist,(ny,nx)=ndi.distance_transform_edt(~lone,return_indices=True);ny=ny[inner]+b[0];nx=nx[inner]+b[2]
        checks.append(dict(check=win['id']+'_complete_nearest_lone',passed=float(dist[inner][win['lc']].max())<halo+1,
            max_active_distance_px=float(dist[inner][win['lc']].max()),omitted_lower_bound_px=halo+1))
        # Every queried lone family uses the original, unwarped mountain branch.
        py,pxx=int(np.ceil(400./dy))+2,int(np.ceil(400./dx))+2
        qb=[max(0,int(ny.min())-py),min(h,int(ny.max())+py+1),max(0,int(nx.min())-pxx),min(w,int(nx.max())+pxx+1)]
        cc=reader.member_crops(paths['partition'],'cls',[qb])[0];owner=reader.member_crops(paths['ranges'],'owner',[qb])[0]
        near=families.within_reach(cc,owner,ruled,dy,dx,400.)
        ly,lx=ny-qb[0],nx-qb[2];df=families.block_lookup(district,ny,nx);fallback=np.where(np.isin(df,api['MOUNTAIN_FAMILY_CODES']),df,1)
        fam=np.where(near['within_range_reach'][ly,lx],near['nearest_family'][ly,lx],fallback).astype(np.uint8)
        checks.append(dict(check=win['id']+'_family_reach_support',passed=min(py*dy,pxx*dx)>400.))
        out=report.with_name(win['id']+'_lone_context.npz')
        with out.open('xb') as f:np.savez_compressed(f,lone_summit_envelope_m=env[inner],eligible_lone_cluster=win['lc'],nearest_lone_family=fam,
            nearest_lone_y=ny,nearest_lone_x=nx,nearest_lone_component=lab[ny-b[0],nx-b[2]],native_bbox=np.array(win['bbox'],np.int32))
        records.append(dict(id=win['id'],bbox=win['bbox'],active_cells=int(win['lc'].sum()),context_bbox=b,
            source_lone_ids=np.unique(lab[ny-b[0],nx-b[2]][win['lc']]).tolist(),payload=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
    for k,p in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(p)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_LONE_CONTEXT_v1.json')
    write_new_json(out,dict(inputs=cfg['inputs'],windows=records,checks=checks,complete_lone_components=stats['n_components'],
        scope='Full-component reference summits, finite envelope support, unrestricted nearest lone and certified mountain-family lookup for active lone-cluster cells.',fresh_stage_c_complete=False))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,context=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(context.__file__),Path(families.__file__),Path(reader.__file__),Path(inventory.__file__))))
