"""Expand only the upland ceilings needed by the final stamp-base rise.

Island-contract bodies are marked unknown, then distance-certified irrelevant
to the queried stamp neighbourhoods. No island height is invented or flattened.
"""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator
import carrand_source_context_v1 as context
import carrand_lone_membership_v1 as membership
import carrand_fjord_source_v1 as fjord
import build_carrand_families_v1 as families
import inspect_carrand_source_support_v1 as reader
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_stamp_support_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    docs={k:load_json(paths[k]) for k in ('context','fields','provinces','support','geometry','membership','inventory')};checks=[];g=docs['provinces'];dy,dx=g['dy_km'],g['dx_km'];px=(dy+dx)/2;h,w=docs['context']['native_shape']
    wins=[r for r in docs['fields']['windows'] if r['id'] in ('wuran_shore','osul_shore')];boxes=[[r['bbox'][0]-64,r['bbox'][1]+64,r['bbox'][2]-64,r['bbox'][3]+64] for r in wins]
    stream=context.Members({'cls':(paths['partition'],'cls'),'lake_id':(paths['partition'],'lake_id'),'protect':(paths['aux'],'protect'),'district':(paths['districts'],'lp')})
    stat,mem,clabels,accepted=membership.scan(stream,boxes,px,rows=128)
    checks.append(dict(check='complete_cluster_memberships_preserved',passed=stat['components']==docs['membership']['components']))
    halo=96;large=[[b[0]-halo,b[1]+halo,b[2]-halo,b[3]+halo] for b in boxes]
    lb=context.Components(w,large);ib=context.Components(w,boxes);ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)
    stream=context.Members({'cls':(paths['partition'],'cls'),'lake_id':(paths['partition'],'lake_id')})
    classes=[np.empty((b[1]-b[0],b[3]-b[2]),np.uint8) for b in large];lakes=[np.empty_like(a,np.int16) for a in classes]
    for y in range(0,h,96):
        n=min(96,h-y);a=stream.rows(n);c=a['cls'];lk=a['lake_id'];rr=ref[y:y+n];lb.add(c==5,y,rr,rr);ib.add(~np.isin(c,(0,1,2,3))&(lk==0),y,rr,rr)
        for box,cl,la in zip(large,classes,lakes):
            lo,hi=max(y,box[0]),min(y+n,box[1])
            if lo<hi:cl[lo-box[0]:hi-box[0]]=c[lo-y:hi-y,box[2]:box[3]];la[lo-box[0]:hi-box[0]]=lk[lo-y:hi-y,box[2]:box[3]]
    stream.close();ls,llabs=lb.finish([0,h,0,w]);ist,ilabs=ib.finish([0,h,0,w]);del lb,ib
    peaks=np.zeros(ls['n_components']+1,np.float32)
    for r in ls['records']:peaks[r['label']]=r['reference_max']
    main=max(ist['records'],key=lambda r:r['px'])
    checks.append(dict(check='dominant_land_identity_unchanged',passed=main['label']==8 and main['px']>ist['pixels']/2))
    tiny=[r['label'] for r in ist['records'] if r['px']<3]
    districts=reader.member_crops(paths['districts'],'lp',large);bits=reader.member_crops(paths['aux'],'protect',boxes)
    gy,gx=fjord.metric_rows(paths['transform'],paths['erosion_metric'],(h,w));axis=docs['geometry']['axis'];pp=PchipInterpolator([0.,1/3,1.],[2500.,2000.,1000.]);records=[]
    for win,box,big,cls,lake,lab,iland,dist,aux,m,ac in zip(wins,boxes,large,classes,lakes,llabs,ilabs,districts,bits,mem,accepted):
        inner=(slice(halo,-halo),slice(halo,-halo));c=cls[inner];lk=lake[inner];water=np.isin(cls,(0,1,2))|(lake>0);free=~np.isin(c,(0,1,2,3,4,5))&(lk==0)&((aux&np.uint8(0xBF))==0)
        unknown=(iland>0)&~np.isin(iland,[8]+tiny);valid=~unknown
        for b in docs['support']['all_region_bounds']:
            bb=b['native_bbox'];over=box[0]<bb[1] and box[1]>bb[0] and box[2]<bb[3] and box[3]>bb[2]
            if over:raise ValueError('Expanded stamp support touches an unhandled region '+b['id'])
        nonreg=~water&(dist==0);taper=ndi.distance_transform_edt(~nonreg,sampling=(dy,dx))[inner] if nonreg.any() else np.full(c.shape,150.)
        checks.append(dict(check=win['id']+'_fjord_taper_support',passed=halo*min(dy,dx)>150.))
        taper=np.clip(taper/150.,0,1);taper=taper*taper*(3-2*taper);reg=(dist[inner]>0)&~water[inner];taper=np.where(reg,taper,0.).astype(np.float32)
        t=np.where(reg,fjord.coordinate_t(axis,gy,gx,box),0.).astype(np.float32);peak_profile=pp(abs(t)).astype(np.float32)
        reference=ref[box[0]:box[1],box[2]:box[3]];fj=reg&free&valid
        top=np.where(cls==5,peaks[lab],0.).astype(np.float32);size=max(3,int(round(60/px))|1);envelope=ndi.gaussian_filter(ndi.maximum_filter(top,size=size),20/px)[inner]
        minimum=size//2+int(4*20/px+.5);checks.append(dict(check=win['id']+'_lone_envelope_support',passed=halo>=minimum))
        lc=ac&free&valid&~fj;weight=np.clip((m-.06)/(.20-.06),0,1);weight=weight*weight*(3-2*weight)
        rel=np.maximum(envelope-reference,0.);ceiling=np.zeros(c.shape,np.float32);kind=np.zeros(c.shape,np.uint8)
        ceiling[fj]=np.maximum(taper*peak_profile+(1-taper)*(reference+100),reference+50)[fj];kind[fj]=1
        ceiling[lc]=np.maximum(reference+weight*.45*rel,reference+30)[lc];kind[lc]=2
        out=dict(upland_source=kind>0,upl_type=kind,ceiling=ceiling,reference_m=reference,unknown_source=unknown,native_bbox=np.asarray(box,np.int32))
        old=families.payload(win);small=(slice(64,-64),slice(64,-64));old_active=old['upl_type_before_final_blend']>0
        checks.append(dict(check=win['id']+'_original_upland_ownership_replay',passed=np.array_equal(kind[small],old['upl_type_before_final_blend'])))
        checks.append(dict(check=win['id']+'_original_upland_ceiling_replay',passed=np.array_equal(ceiling[small][old_active],old['ceiling_before_final_blend'][old_active])))
        path=report.with_name(win['id']+'_stamp_support.npz')
        with path.open('xb') as f:np.savez_compressed(f,**out)
        records.append(dict(id=win['id'],bbox=box,input_bbox=win['bbox'],unknown_island_cells=int(unknown.sum()),fjord_cells=int(fj.sum()),lone_cluster_cells=int(lc.sum()),payload=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))))
    del ref
    for k,p in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(p)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_STAMP_SUPPORT_v1.json');write_new_json(out,dict(inputs=cfg['inputs'],windows=records,checks=checks,
        scope='Expanded known upland ceilings for nearest-source certification only. Island-contract cells are unknown and must be distance-excluded at every query. No final terrain surface.',fresh_stage_c_complete=False))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,support=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(context.__file__),Path(membership.__file__),Path(fjord.__file__),Path(families.__file__),Path(reader.__file__),Path(fjord.geometry.__file__),Path(fjord.metric.__file__))))
