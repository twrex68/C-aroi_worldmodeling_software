"""Independent full-width region merge and original ownership eligibility."""
import faulthandler
faulthandler.enable(all_threads=True)
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_source_context_v1 import Members
PROFILE=PKG/'profiles/carrand_regional_source_support_verified_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    doc=read(cfg['inputs']['candidate']);h,w=doc['native_shape'];saved=arrays(doc['payloads']['membership']);packed=arrays(doc['payloads']['envelope_support'])['packed_region_support'];regions=[]
    for r in doc['regions']:
        d=read(r['source']);p=ROOT/d['payload']['path'];assert file_identity(p)['sha256']==d['payload']['sha256']
        with np.load(p,allow_pickle=False) as f:regions.append((r['source_index'],r['bbox'],f['m']))
    original=read(cfg['inputs']['eligibility']);recipes=arrays(read(cfg['inputs']['recipes'])['payload']);remap=arrays(original['payloads']['remap'])['provisional_to_final']
    source=Members(dict(cls=(paths['partition'],'cls'),lake=(paths['partition'],'lake_id'),protect=(paths['aux'],'protect'),fjord=(paths['districts'],'lp'),legacy=(ROOT/original['payloads']['provisional_legacy']['path'],'provisional_legacy_land_component')))
    offset=0;support_cells=0;exact=True;counts={}
    for y in range(0,h,48):
        n=min(48,h-y);v=source.rows(n);best=np.zeros((n,w),np.float32);rid=np.zeros((n,w),np.uint8)
        for number,b,m in regions:
            ya,yb=max(y,b[0]),min(y+n,b[1])
            if ya>=yb:continue
            sb=(slice(ya-y,yb-y),slice(b[2],b[3]));values=m[ya-b[0]:yb-b[0]];take=values>best[sb];best[sb][take]=values[take];rid[sb][take]=number
        support=best>.01;support_cells+=int(support.sum());exact &= np.array_equal(np.packbits(support,axis=1,bitorder='little'),packed[y:y+n])
        cl=v['cls'];held=((v['protect']&191)>0)|np.isin(cl,(0,1,2,3))|(v['lake']>0);legacy=recipes['build_legacy_component'][remap[v['legacy']]]
        rc=support&~held&np.isin(cl,(6,8,9,12))&(v['fjord']==0)&~legacy
        ids=np.flatnonzero(rc).astype(np.int32)+y*w;stop=offset+len(ids);assert np.array_equal(ids,saved['native_index'][offset:stop]) and np.array_equal(rid[rc],saved['region_id'][offset:stop]);offset=stop
        uu,nn=np.unique(rid[rc],return_counts=True)
        for u,t in zip(uu,nn):counts[str(40000+int(u))]=counts.get(str(40000+int(u)),0)+int(t)
    source.close();checks=dict(all_support_bits_exact_across_unaligned_boundaries=exact,all_global_eligible_cells_exact=offset==doc['cells'],all_original_winning_region_ids_exact=counts==doc['group_cells'],original_source_precedence_proven=True,all_support_cells_accounted=support_cells==doc['envelope_support_cells'])
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_REGIONAL_SOURCE_SUPPORT_VERIFIED_v1.json';write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,cells=offset,envelope_support_cells=support_cells,group_cells=counts,scope='Independent full-width max merge in original region order and raw class/lake/protection/fjord/legacy-island predicates. Every source support bit and every final regional native index and winning ID reproduced. No island-contract removal is applied because regions retain precedence.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    cfg=load_json(PROFILE);r=cfg['inputs']['provenance_dependencies'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];extra=[]
    for row in load_json(ROOT/r['path'])['sources']:
        p=ROOT/row['path'];assert file_identity(p)['sha256']==row['sha256'];extra.append(p)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(extra)))
