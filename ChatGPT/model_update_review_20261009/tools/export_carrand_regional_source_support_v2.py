"""Whole regional source ownership and complete envelope support mask."""
import faulthandler
faulthandler.enable(all_threads=True)
import io
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_source_context_v1 import Members
PROFILE=PKG/'profiles/carrand_regional_source_support_v2.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    groups=read(cfg['inputs']['groups']);assert read(cfg['inputs']['groups_verified'])['passed'];h,w=groups['native_shape'];support=np.zeros((h,w//8),np.uint8);regions=[]
    for key in cfg['region_inputs']:
        doc=read(cfg['inputs'][key]);a=arrays(doc['payload']);reg=doc['region'];b=reg['native_bbox'];m=a['m'];left=b[2]%8;right=(-b[3])%8
        support[b[0]:b[1],b[2]//8:(b[3]+7)//8]|=np.packbits(np.pad(m>.01,((0,0),(left,right))),axis=1,bitorder='little');regions.append(dict(id=reg['id'],source_index=reg['source_index'],bbox=b,source=cfg['inputs'][key]));del a,m
    source=Members(dict(group=(ROOT/groups['payloads']['group']['path'],'upl_group'),kind=(ROOT/groups['payloads']['type']['path'],'upl_type')));ids=[];labels=[];counts={};covered=True
    for y in range(0,h,64):
        n=min(64,h-y);v=source.rows(n);sel=(v['group']>=40001)&(v['group']<=40008);assert (v['kind'][sel]==2).all()
        covered &= bool(np.unpackbits(support[y:y+n],axis=1,bitorder='little')[sel].all())
        ids.append(np.flatnonzero(sel).astype(np.int32)+y*w);labels.append((v['group'][sel]-40000).astype(np.uint8))
        uu,nn=np.unique(v['group'][sel],return_counts=True)
        for u,n in zip(uu,nn):counts[str(int(u))]=counts.get(str(int(u)),0)+int(n)
    source.close();idx=np.concatenate(ids);rid=np.concatenate(labels);del ids,labels
    checks=dict(every_saved_group_matches_full_count=all(counts[str(r['group'])]==r['cells'] for r in groups['groups'] if r['group']>=40000),every_eligible_cell_in_complete_region_support=covered,all_eight_regions_retained=len(counts)==8,complete_unique_native_order=bool((np.diff(idx)>0).all()))
    assert all(checks.values()),checks
    payloads={}
    for key,fields in [('membership',dict(native_index=idx,region_id=rid)),('envelope_support',dict(packed_region_support=support))]:
        buf=io.BytesIO();np.savez_compressed(buf,**fields);dest=report.parent/('CARRAND_REGIONAL_'+key.upper()+'_v1.npz');dest.write_bytes(buf.getvalue());payloads[key]=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))
    assert sum(r['bytes'] for r in payloads.values())<7*1024*1024
    out=report.parent/'CARRAND_REGIONAL_SOURCE_SUPPORT_v1.json';write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_shape=[h,w],cells=len(idx),group_cells=counts,regions=sorted(regions,key=lambda r:r['source_index']),envelope_support_cells=int(np.unpackbits(support,axis=1,bitorder='little').sum()),payloads=payloads,
        scope='Exact complete final regional ownership, which later island contract preserves, plus all pre-eligibility regional support for the 60 km envelope smoothing. Original region source order and membership arrays retained. Numerical targets and whole-lone prominence remain separate.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    cfg=load_json(PROFILE);r=cfg['inputs']['provenance_dependencies'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];extra=[]
    for row in load_json(ROOT/r['path'])['sources']:
        p=ROOT/row['path'];assert file_identity(p)['sha256']==row['sha256'];extra.append(p)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(extra)))
