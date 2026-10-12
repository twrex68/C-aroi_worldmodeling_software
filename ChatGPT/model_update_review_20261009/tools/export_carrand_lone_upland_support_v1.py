"""Retain all original lone-upland eligible cells and their global cluster IDs."""
import faulthandler
faulthandler.enable(all_threads=True)
import io
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_source_context_v1 import Members
PROFILE=PKG/'profiles/carrand_lone_upland_support_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    doc=read(cfg['inputs']['membership']);a=arrays(doc['payloads']['accepted_membership']);mapping=a['provisional_to_final'];accepted=a['accepted_final_id'];h,w=doc['native_shape']
    source=Members(dict(cls=(paths['partition'],'cls'),lake_id=(paths['partition'],'lake_id'),protect=(paths['aux'],'protect'),district=(paths['districts'],'lp'),labels=(ROOT/doc['payloads']['provisional_labels']['path'],'provisional_candidate_component')))
    ids=[];groups=[];classes={};counts=np.zeros(len(accepted),np.int64);total=0
    for y in range(0,h,96):
        n=min(96,h-y);raw=source.rows(n);lab=mapping[raw['labels']];ok=accepted[lab]
        assert np.array_equal(ok,np.unpackbits(a['packed_accepted_cluster'][y:y+n],axis=1,bitorder='little'))
        cl=raw['cls'];prot=((raw['protect']&np.uint8(0xbf))>0)|np.isin(cl,(0,1,2,3))|(raw['lake_id']>0)
        eligible=ok & ~prot & np.isin(cl,(6,8,9,12)) & (raw['district']==0)
        idx=np.flatnonzero(eligible).astype(np.int32)+y*w;group=lab[eligible].astype(np.int32);ids.append(idx);groups.append(group)
        counts+=np.bincount(group,minlength=len(counts));total+=int(ok.sum())
        cc,nn=np.unique(cl[eligible],return_counts=True)
        for c,t in zip(cc,nn):classes[str(c)]=classes.get(str(c),0)+int(t)
    source.close();index=np.concatenate(ids);group=np.concatenate(groups);del ids,groups,a
    contacts=read(cfg['inputs']['contacts']);checks=dict(all_accepted_membership_replayed=total==doc['accepted_cells'],all_sorted_unique=bool((np.diff(index)>0).all()),all_cluster_ids_accepted=bool(accepted[group].all()))
    for r in contacts['domains']:
        old=arrays(r['payload']);b=r['bbox'];yy,xx=np.divmod(index,w);sel=(yy>=b[0])&(yy<b[1])&(xx>=b[2])&(xx<b[3]);mask=np.zeros((b[1]-b[0],b[3]-b[2]),bool);mask[yy[sel]-b[0],xx[sel]-b[2]]=True
        checks[r['id']+'_full_eligibility_exact']=np.array_equal(mask,old['eligible_lone_upland'])
        checks[r['id']+'_global_cluster_ids_exact']=np.array_equal(group[sel],old['candidate_component'][yy[sel]-b[0],xx[sel]-b[2]])
    assert all(checks.values()),checks
    buf=io.BytesIO();np.savez_compressed(buf,native_index=index,candidate_component=group);assert buf.tell()<7*1024*1024
    dest=report.parent/'CARRAND_LONE_UPLAND_SUPPORT_v1.npz';dest.write_bytes(buf.getvalue());out=report.parent/'CARRAND_LONE_UPLAND_SUPPORT_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,native_shape=[h,w],cells=len(index),eligible_classes=classes,accepted_cluster_cells=total,eligible_component_counts=[dict(id=i,cells=int(v)) for i,v in enumerate(counts) if v],
        eligible_membership_global_max=doc['eligible_membership_global_max'],source_sigma_km=doc['source_sigma_km'],source_px_km=doc['source_px_km'],
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),source_complete=False,scope='Every original lone-upland eligible cell and original complete global candidate ID before later region/island overrides. No new membership or local normalization. Numeric fields follow separately.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    cfg=load_json(PROFILE);r=cfg['inputs']['provenance_dependencies'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];extra=[]
    for row in load_json(ROOT/r['path'])['sources']:
        p=ROOT/row['path'];assert file_identity(p)['sha256']==row['sha256'];extra.append(p)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(extra)))
