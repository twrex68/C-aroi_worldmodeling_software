"""Verify every sparse island-support value against independent native strips."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members


def worker(report, profile):
    cfg=load_json(profile)
    for key,ref in cfg['inputs'].items():assert file_identity(ROOT/ref['path'])['sha256']==ref['sha256'],key
    doc=read(cfg['inputs']['candidate']);data=arrays(doc['payload'])
    d={k:read(cfg['inputs'][k]) for k in ('land','eligibility','recipes','groups','lone_support')}
    bm=arrays(d['land']['payloads']['nonmain_land'])['provisional_to_final']
    lm=arrays(d['eligibility']['payloads']['remap'])['provisional_to_final'];recipes=arrays(d['recipes']['payload'])
    spec={k:(ROOT/cfg['inputs']['partition']['path'],k) for k in ('cls','lake_id')}
    spec.update(protect=(ROOT/cfg['inputs']['aux']['path'],'protect'),body=(ROOT/d['land']['payloads']['provisional_labels']['path'],'provisional_land_component'),
        legacy=(ROOT/d['eligibility']['payloads']['provisional_legacy']['path'],'provisional_legacy_land_component'),
        final_type=(ROOT/d['groups']['payloads']['type']['path'],'upl_type'),final_group=(ROOT/d['groups']['payloads']['group']['path'],'upl_group'))
    source=Members(spec);h,w=source.shape;cursor=0;checks={k+'_every_value_exact':True for k in data if k!='prior_lone_group'}
    for y in range(0,h,31):
        v=source.rows(min(31,h-y));body=bm[v['body']];legacy=lm[v['legacy']]
        sel=recipes['contract_body'][body] | recipes['build_legacy_component'][legacy];yy,xx=np.nonzero(sel);n=len(yy);sl=slice(cursor,cursor+n)
        held=(v['protect'] & 191)!=0
        held|=(v['cls']<=3)|(v['lake_id']!=0)
        free=~held&((v['cls']==6)|(v['cls']==8)|(v['cls']==9)|(v['cls']==11)|(v['cls']==12))
        expected=dict(native_index=(yy+y)*w+xx,inventory_body=body[yy,xx],legacy_component=legacy[yy,xx],cls=v['cls'][yy,xx],source_protect=held[yy,xx],source_free=free[yy,xx],final_type=v['final_type'][yy,xx],final_group=v['final_group'][yy,xx])
        for key,value in expected.items():checks[key+'_every_value_exact'] &= np.array_equal(data[key][sl],value)
        cursor+=n
    source.close();checks['no_omitted_or_extra_cells']=cursor==len(data['native_index'])==doc['cells']
    lone=arrays(d['lone_support']['payload']);idx=data['native_index'];pos=np.searchsorted(idx,lone['native_index']);take=np.flatnonzero(pos<len(idx));take=take[idx[pos[take]]==lone['native_index'][take]]
    expected=np.zeros(len(idx),np.uint16);expected[pos[take]]=10000+lone['candidate_component'][take]
    checks['prior_lone_group_every_value_exact']=np.array_equal(expected,data['prior_lone_group'])
    for kind,key,countkey in (('legacy_components','legacy_component','cells'),('contract_bodies','inventory_body','px')):
        for r in doc[kind]:
            rows,cols=np.divmod(idx[data[key]==r['label']],w)
            assert len(rows)==r[countkey] and [int(rows.min()),int(rows.max())+1,int(cols.min()),int(cols.max())+1]==r['bbox']
    checks['every_complete_body_count_and_bbox_exact']=True
    assert all(checks.values()),checks
    out=report.parent/'CARRAND_ISLAND_NUMERIC_SUPPORT_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,cells=cursor,legacy_components=len(doc['legacy_components']),contract_bodies=len(doc['contract_bodies']),scope='Independent 31-row raw-input scan, alternate source predicate formulation, reverse sparse lone join and complete body geometry. Numerical island fields remain separate.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
