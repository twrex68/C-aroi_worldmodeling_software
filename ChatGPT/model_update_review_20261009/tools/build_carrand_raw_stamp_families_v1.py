"""Original 400 km mountain-family inheritance over every raw lone/hill cell."""
import faulthandler
faulthandler.enable(all_threads=True)
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import build_carrand_families_v1 as families
PROFILE=PKG/'profiles/carrand_raw_stamp_families_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    raw=read(cfg['inputs']['stamps']);assert read(cfg['inputs']['verified'])['passed']
    parts=[arrays(raw['stamps'][key]['payload']) for key in ('lone','hill')]
    index=np.concatenate([a['native_index'] for a in parts]);order=np.argsort(index);index=index[order]
    fields=dict(native_index=index,stamp_label=np.concatenate([a['stamp_label'] for a in parts])[order],
        source_protect=np.concatenate([a['source_protect'] for a in parts])[order],
        cls=np.concatenate([np.full(len(a['native_index']),code,np.uint8) for a,code in zip(parts,(5,6))])[order])
    del parts,order
    support=read(cfg['inputs']['support']);a=arrays(support['payload']);edge=a['range_boundary_native_index'].copy();del a
    h,w=raw['native_shape'];dy,dx=support['dy_km'],support['dx_km'];ey,ex=np.divmod(edge,w);yy,xx=np.divmod(index,w)
    api=families.source_api(paths['source']);reach=api['LONE_REACH_KM'];assert reach==400.
    edge_family=np.zeros(len(edge),np.uint8);assigned=np.zeros(len(edge),np.uint8)
    for i in range(1,7):
        for r in read(cfg['inputs'][f'prefix_{i}'])['ranges']:
            a=arrays(r['payload']);ix=a['native_index'];pos=np.searchsorted(ix,edge);valid=pos<len(ix)
            valid[valid]&=ix[pos[valid]]==edge[valid];assigned[valid]+=1;edge_family[valid]=a['family'][pos[valid]];del a
    checks=dict(all_range_boundary_families_assigned_once=bool((assigned==1).all() and (edge_family>0).all()))
    tree=cKDTree(np.column_stack((ey*dy,ex*dx)));donor=np.full(len(index),-1,np.int32)
    dist=np.full(len(index),np.inf);ambiguous=np.zeros(len(index),bool)
    for start in range(0,len(index),100000):
        end=min(len(index),start+100000);d,near=tree.query(np.column_stack((yy[start:end]*dy,xx[start:end]*dx)),k=2,workers=1)
        sy,sx=np.divmod(edge[near[:,0]],w);exact=np.sqrt(((yy[start:end]-sy)*dy)**2+((xx[start:end]-sx)*dx)**2)
        take=exact<=reach;donor[start:end][take]=edge[near[:,0]][take];dist[start:end][take]=exact[take]
        ambiguous[start:end]=take&(d[:,1]-d[:,0]<=1e-8)
    columns=(w+127)//128;tile=(yy//128)*columns+xx//128;proofs=[];hy=int(np.ceil(reach/dy))+2;hx=int(np.ceil(reach/dx))+2
    for t in np.unique(tile[ambiguous]):
        sel=np.flatnonzero((tile==t)&ambiguous);ty,tx=divmod(int(t),columns)
        b=[max(0,ty*128-hy),min(h,(ty+1)*128+hy),max(0,tx*128-hx),min(w,(tx+1)*128+hx)]
        mask=np.ones((b[1]-b[0],b[3]-b[2]),bool);take=(ey>=b[0])&(ey<b[1])&(ex>=b[2])&(ex<b[3]);mask[ey[take]-b[0],ex[take]-b[2]]=False
        d,(iy,ix)=ndi.distance_transform_edt(mask,sampling=(dy,dx),return_indices=True);ly,lx=yy[sel]-b[0],xx[sel]-b[2]
        donor[sel]=(iy[ly,lx]+b[0])*w+ix[ly,lx]+b[2];dist[sel]=d[ly,lx]
        assert (dist[sel]<=reach).all()
        proofs.append(dict(tile=int(t),cells=len(sel),complete_edt_bbox=b))
    within=donor>=0;pos=np.searchsorted(edge,donor[within]);assert np.array_equal(edge[pos],donor[within])
    dl=families.districts.load_districts('lp',purpose='terrain')
    frozen={k.replace('\\','/'):v for rows in load_json(paths['freeze'])['files'].values() for k,v in rows.items()}
    for k in ('district_data','district_report'):assert frozen[paths[k].relative_to(ROOT).as_posix()]==cfg['inputs'][k]['sha256']
    with np.load(paths['district_data'],allow_pickle=False) as f:checks['frozen_terrain_district_gate']=np.array_equal(dl['district'],f['district']) and np.array_equal(dl['glacial'],f['glacial'])
    df=families.block_lookup(dl['district'],yy,xx,api['BLOCK']).astype(np.uint8)
    family=np.where(np.isin(df,api['MOUNTAIN_FAMILY_CODES']),df,1).astype(np.uint8);family[within]=edge_family[pos]
    with np.load(paths['structure'],allow_pickle=False) as f:coherence=np.clip(families.block_lookup(f['coherence'].astype(np.float32),yy,xx),0,1)
    fields.update(family=family,district_family_raw=df,coherence=coherence,donor_native_index=donor,range_distance_km=dist,ambiguous_nearest=ambiguous)
    for r in read(cfg['inputs']['prior_families'])['domains']:
        b=r['bbox'];sel=(yy>=b[0])&(yy<b[1])&(xx>=b[2])&(xx<b[3]);prior=arrays(r['payload'])
        for key in ('family','district_family_raw','coherence'):
            checks[r['id']+'_'+key+'_exact']=np.array_equal(fields[key][sel],prior[key][yy[sel]-b[0],xx[sel]-b[2]])
    checks['all_raw_stamps_present_once']=bool((np.diff(index)>0).all() and len(index)==sum(r['components']['pixels'] for r in raw['stamps'].values()))
    checks['all_family_codes_positive']=bool((family>0).all())
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_RAW_STAMP_FAMILIES_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**fields)
    assert dest.stat().st_size<7*1024*1024
    out=report.parent/'CARRAND_RAW_STAMP_FAMILIES_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_shape=[h,w],dy_km=dy,dx_km=dx,cells=len(index),
        near_range_cells=int(within.sum()),fallback_cells=int((~within).sum()),ambiguous_cells=int(ambiguous.sum()),edt_proofs=proofs,
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),
        scope='Whole raw lone/hill family inheritance, original EDT order for near ties; unwarped frozen district fallback and native block coherence. Original source boundary catalogue is complete.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    seen.add(Path(families.districts.__file__))
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
