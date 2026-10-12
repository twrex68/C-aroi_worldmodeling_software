"""Check every family against original full range cells and bounded exact EDTs."""
import faulthandler
faulthandler.enable(all_threads=True)
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_source_context_v1 import Members
import build_carrand_families_v1 as families
PROFILE=PKG/'profiles/carrand_raw_stamp_families_verified_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    doc=read(cfg['inputs']['candidate']);a=arrays(doc['payload']);h,w=doc['native_shape'];dy,dx=doc['dy_km'],doc['dx_km']
    source=Members(dict(cls=(paths['partition'],'cls'),owner=(paths['ranges'],'owner')))
    ruled={r['range_id']:r['family_code'] for r in read(cfg['inputs']['ruled'])['ranges'] if r['sheet']=='lp'}
    mapping=np.zeros(max(ruled)+1,np.uint8)
    for rid,fam in ruled.items():mapping[rid]=fam
    native=np.zeros((h,w),np.uint8)
    for y in range(0,h,64):
        n=min(64,h-y);v=source.rows(n);mask=v['cls']==4;assert int(v['owner'][mask].max(initial=0))<len(mapping)
        block=native[y:y+n];block[mask]=mapping[v['owner'][mask]];assert (block[mask]>0).all()
    source.close();api=families.source_api(paths['source']);reach=api['LONE_REACH_KM'];hy=int(np.ceil(reach/dy))+2;hx=int(np.ceil(reach/dx))+2
    idx=a['native_index'];yy,xx=np.divmod(idx,w);columns=(w+127)//128;tile=(yy//128)*columns+xx//128;compared=0;minimum=np.inf;maxerr=0.
    with np.load(paths['district_data'],allow_pickle=False) as f:district=f['district']
    df=families.block_lookup(district,yy,xx,api['BLOCK']);expected=np.where(np.isin(df,api['MOUNTAIN_FAMILY_CODES']),df,1).astype(np.uint8)
    for t in np.unique(tile):
        sel=np.flatnonzero(tile==t);ty,tx=divmod(int(t),columns)
        b=[max(0,ty*128-hy),min(h,(ty+1)*128+hy),max(0,tx*128-hx),min(w,(tx+1)*128+hx)]
        raw=native[b[0]:b[1],b[2]:b[3]];ly,lx=yy[sel]-b[0],xx[sel]-b[2];donor=np.full(len(sel),-1,np.int32);distance=np.full(len(sel),np.inf)
        sides=[]
        if b[0]>0:sides.append((ly+1)*dy)
        if b[1]<h:sides.append((b[1]-b[0]-ly)*dy)
        if b[2]>0:sides.append((lx+1)*dx)
        if b[3]<w:sides.append((b[3]-b[2]-lx)*dx)
        if sides:minimum=min(minimum,float(np.min(np.minimum.reduce(sides)-reach)))
        if raw.any():
            d,(iy,ix)=ndi.distance_transform_edt(raw==0,sampling=(dy,dx),return_indices=True);near=d[ly,lx]<=reach
            distance[near]=d[ly[near],lx[near]];donor[near]=(iy[ly[near],lx[near]]+b[0])*w+ix[ly[near],lx[near]]+b[2]
            expected[sel[near]]=raw[iy[ly[near],lx[near]],ix[ly[near],lx[near]]]
        assert np.array_equal(donor,a['donor_native_index'][sel]),('donor',int(t))
        assert np.array_equal(np.isfinite(distance),np.isfinite(a['range_distance_km'][sel]))
        finite=np.isfinite(distance)
        if finite.any():maxerr=max(maxerr,float(np.max(np.abs(distance[finite]-a['range_distance_km'][sel][finite]))))
        compared+=len(sel)
    checks=dict(all_1349448_original_EDT_donors_exact=compared==len(idx)==1349448,
        complete_400km_context_at_every_point=minimum>0,all_original_distances_exact=maxerr==0,
        all_range_inheritance_and_unwarped_fallback_families_exact=np.array_equal(expected,a['family']),
        unwarped_frozen_district_lookup_exact=np.array_equal(df,a['district_family_raw']))
    with np.load(paths['structure'],allow_pickle=False) as f:coh=np.clip(families.block_lookup(f['coherence'].astype(np.float32),yy,xx),0,1)
    checks['all_original_coherence_values_exact']=np.array_equal(coh,a['coherence'])
    raw=read(cfg['inputs']['stamps']);parts=[arrays(raw['stamps'][k]['payload']) for k in ('lone','hill')]
    combined=np.concatenate([p['native_index'] for p in parts]);order=np.argsort(combined)
    checks['raw_membership_and_labels_exact']=np.array_equal(idx,combined[order]) and np.array_equal(a['stamp_label'],np.concatenate([p['stamp_label'] for p in parts])[order])
    checks['raw_class_and_protection_exact']=np.array_equal(a['source_protect'],np.concatenate([p['source_protect'] for p in parts])[order]) and np.array_equal(a['cls'],np.concatenate([np.full(len(p['native_index']),code,np.uint8) for p,code in zip(parts,(5,6))])[order])
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_RAW_STAMP_FAMILIES_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,cells=compared,proof_tiles=len(np.unique(tile)),minimum_omitted_distance_clearance_km=minimum,maximum_distance_error_km=maxerr,
        scope='Independent original EDT over all raw class-4 cells, with complete 400 km source context, certifies every saved donor including ties and fallback cases.'))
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
