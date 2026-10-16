"""Verify full paired source exports and independent physical/source equations."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from verify_carrand_context_land_v2 import verify_land


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    plan=load_json(bound(cfg['inputs']['plan']));doc=load_json(bound(cfg['inputs']['candidate']))
    part=next(p for p in plan['parts'] if p['part']==cfg['part'])
    assert plan['passed'] and doc['passed'] and all(doc['checks'].values()) and doc['inputs']['plan']==cfg['inputs']['plan']
    assert [(r['id'],r['bbox']) for r in doc['tiles']]==[(r['id'],r['bbox']) for r in part['tiles']]
    checks={};rows=[]
    for outer,inner in zip(doc['tiles'][::2],doc['tiles'][1::2]):
        assert outer['pair']==inner['pair'] and outer['role']=='outer' and inner['role']=='inner'
        b=outer['bbox'];ib=inner['bbox'];sl=(slice(ib[0]-b[0],ib[1]-b[0]),slice(ib[2]-b[2],ib[3]-b[2]))
        with np.load(bound(outer['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
        with np.load(bound(inner['payload']),allow_pickle=False) as f:other={k:f[k] for k in f.files}
        assert a.keys()==other.keys() and a['native_bbox'].tolist()==b and other['native_bbox'].tolist()==ib
        for k,v in a.items():
            if k=='native_bbox':continue
            checks[outer['id']+'_'+k+'_enclosing_frames_exact']=v.dtype==other[k].dtype and np.array_equal(v[sl],other[k],equal_nan=True)
        a.update(fixed=a['saral_design_fixed'],wet=a['carrand_selected_water'],island=a['carrand_island_active'],effective_water=a['carrand_effective_water'])
        a['post_saddle_domain']=~a['driver_protect']&(a['u_shape']>0)&(np.isin(a['cls'],(4,5,6,11))|a['lem_extra'])
        physical,counts=verify_land(cfg,a,b,[outer]);checks.update({outer['id']+'_'+k:v for k,v in physical.items()})
        rows.append(dict(pair=outer['pair'],outer=outer,inner=inner,physical_counts=counts,source_fields=len(other)))
        assert all(checks.values()),[k for k,v in checks.items() if not v]
    dest=report.parent/'CARRAND_UNCOVERED_SOURCE_PART_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],part=cfg['part'],pairs=rows,
        source_context_only=True,new_erosion_admitted=False,full_driver_prepared=False,whole_fits_complete=False,
        scope='Every source field agrees between distinct enclosing exports. Independent physical land/water equations, retained original source fields and separate lake identities checked. These are pre-saddle/pre-transient source inputs only.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
