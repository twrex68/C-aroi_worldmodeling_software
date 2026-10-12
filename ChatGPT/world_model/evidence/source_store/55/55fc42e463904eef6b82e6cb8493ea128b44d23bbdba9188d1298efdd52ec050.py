"""Raw full-native mask replay, original EDT and exhaustive remote donor proof."""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_source_context_v1 import Members
from inspect_carrand_source_support_v1 import member_crops
PROFILE=PKG/'profiles/carrand_margin_donors_verified_v1.json'

def worker(report):
    cfg=load_json(PROFILE)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    support=read(cfg['inputs']['support']);donors=read(cfg['inputs']['donors']);holes=read(cfg['inputs']['holes'])
    a=arrays(support['payload']);d=arrays(donors['payload']);h,w=support['native_shape'];dy,dx=support['dy_km'],support['dx_km']
    hr=holes['payloads']['membership'];assert file_identity(ROOT/hr['path'])['sha256']==hr['sha256']
    src=Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'],'cls'),lake=(ROOT/cfg['inputs']['partition']['path'],'lake_id'),bits=(ROOT/cfg['inputs']['aux']['path'],'protect')))
    packed=Members(dict(hole=(ROOT/hr['path'],'packed_hole_enclosed')))
    buf=None;consumed=origin=0;all_masks=all_edges=True;count=edges=0
    idx=a['margin_native_index'];edge=a['range_boundary_native_index']
    for y in range(0,h,47):
        stop=min(h,y+47);lo=max(0,y-1);hi=min(h,stop+1)
        if buf is not None:buf={k:v[lo-origin:].copy() for k,v in buf.items()}
        more=src.rows(hi-consumed);more['hole']=np.unpackbits(packed.rows(hi-consumed)['hole'],axis=1,count=w,bitorder='little').astype(bool)
        buf=more if buf is None else {k:np.concatenate((buf[k],more[k])) for k in buf};origin=lo;consumed=hi
        sl=slice(y-lo,stop-lo);cls=buf['cls'][sl];held=((buf['bits'][sl]&0xbf)>0)|np.isin(cls,(0,1,2,3))|(buf['lake'][sl]>0)
        m=((cls==11)&~held)|buf['hole'][sl];yy,xx=np.nonzero(m);got=(yy+y)*w+xx
        i,j=np.searchsorted(idx,[y*w,stop*w]);all_masks &= bool(np.array_equal(got,idx[i:j]) and np.array_equal(buf['hole'][sl][m],a['hole_enclosed'][i:j]))
        outer=ndi.maximum_filter((buf['cls']!=4).astype(np.uint8),size=3,mode='constant',cval=1)>0
        yy,xx=np.nonzero(((buf['cls']==4)&outer)[sl]);got=(yy+y)*w+xx
        i,j=np.searchsorted(edge,[y*w,stop*w]);all_edges &= bool(np.array_equal(got,edge[i:j]));count+=int(m.sum());edges+=len(got)
    src.close();packed.close();del buf,more
    checks=dict(every_original_margin_and_hole_bit=all_masks and count==len(idx),every_original_range_boundary_bit=all_edges and edges==len(edge),
        all_donor_rows_registered=np.array_equal(idx,d['margin_native_index']) and np.array_equal(a['hole_enclosed'],d['hole_enclosed']),
        unique_donor_table_exact=np.array_equal(d['source_native_index'][d['source_table_row']],d['donor_native_index']))
    gy,gx=np.divmod(idx,w);tile=(gy//128)*((w+127)//128)+gx//128
    near=[r for r in support['tiles'] if r['complete_edt_rectangle_cells']<=250000]
    boxes=[r['complete_edt_bbox'] for r in near];classes=member_crops(ROOT/cfg['inputs']['partition']['path'],'cls',boxes)
    local_exact=True;dist_exact=True;local_count=0;clearance=float('inf')
    for rec,b,cls in zip(near,boxes,classes):
        sel=np.flatnonzero(tile==rec['tile']);yy,xx=gy[sel]-b[0],gx[sel]-b[2]
        distance,(iy,ix)=ndi.distance_transform_edt(cls!=4,sampling=(dy,dx),return_indices=True)
        got=(iy[yy,xx]+b[0])*w+ix[yy,xx]+b[2]
        local_exact &= np.array_equal(got,d['donor_native_index'][sel]);dist_exact &= np.array_equal(distance[yy,xx],d['range_distance_km'][sel]);local_count+=len(sel)
        sides=[]
        if b[0]>0:sides.append((yy+1)*dy)
        if b[1]<h:sides.append((b[1]-b[0]-yy)*dy)
        if b[2]>0:sides.append((xx+1)*dx)
        if b[3]<w:sides.append((b[3]-b[2]-xx)*dx)
        clearance=min(clearance,float(np.min(np.minimum.reduce(sides)-distance[yy,xx])))
    checks['all_local_donors_equal_original_full_range_EDT']=bool(local_exact and clearance>0)
    checks['all_local_distances_exact']=bool(dist_exact)
    del classes
    far_tiles=[r['tile'] for r in support['tiles'] if r['complete_edt_rectangle_cells']>250000]
    far=np.flatnonzero(np.isin(tile,far_tiles));ey,ex=np.divmod(edge,w);brute_exact=True;unique=True;max_error=0.
    for start in range(0,len(far),16):
        chosen=far[start:start+16]
        squared=((gy[chosen,None]-ey[None,:])*dy)**2+((gx[chosen,None]-ex[None,:])*dx)**2
        best=np.argmin(squared,axis=1);value=squared[np.arange(len(chosen)),best]
        brute_exact &= np.array_equal(edge[best],d['donor_native_index'][chosen])
        unique &= bool(((squared==value[:,None]).sum(axis=1)==1).all())
        max_error=max(max_error,float(np.max(np.abs(np.sqrt(value)-d['range_distance_km'][chosen]))))
    checks['all_remote_donors_exhaustive_global_boundary_minima']=bool(brute_exact and unique and max_error==0)
    checks['every_donor_verified_once']=local_count+len(far)==len(idx)
    checks['all_ambiguous_donors_in_original_EDT_proof']=not bool(d['ambiguous_nearest'][far].any())
    assigned=np.zeros(len(d['source_native_index']),np.uint8);source_exact=True
    for i in range(1,7):
        doc=read(cfg['inputs'][f'prefix_{i}'])
        for row in doc['ranges']:
            p=arrays(row['payload']);pos=np.searchsorted(p['native_index'],d['source_native_index']);valid=pos<len(p['native_index'])
            valid[valid]&=p['native_index'][pos[valid]]==d['source_native_index'][valid];assigned[valid]+=1
            source_exact &= bool((d['source_owner'][valid]==row['range_id']).all())
            for key in ('family','ceiling','u_shape','k_mult','acc_crit_km2','d_mult'):source_exact &= np.array_equal(d['source_'+key][valid],p[key][pos[valid]])
    checks['all_source_donor_fields_exactly_inherited_once']=bool(source_exact and (assigned==1).all())
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_MARGIN_DONORS_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,local_edt_cells=local_count,remote_exhaustive_cells=len(far),
        ambiguous_cells=int(d['ambiguous_nearest'].sum()),minimum_local_omitted_clearance_km=clearance,
        scope='Every raw margin/boundary bit, all local original EDT donors, exhaustive remote nearest donors and every inherited source-table field. Numerical margin textures and smoothing remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))

if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
