"""Measure original whole-LP type-3 group maxima needed by tile24 pre-growth."""
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound

GROUPS=(25125,25129,25130,25136)
SHAPE=(7572,8192)


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    inventory=load_json(bound(cfg['inputs']['branch_inventory']))
    owner=load_json(bound(cfg['inputs']['tile24_context']))
    full=load_json(bound(cfg['inputs']['full_native_control']))
    domain=load_json(bound(cfg['inputs']['final_domain_control']))
    assert all(doc['passed'] for doc in (inventory,owner,full,domain))
    row=next(x for x in inventory['owners'] if x['tile_id']==24)
    assert tuple(sorted(int(x) for x in row['active_island_groups']))==GROUPS
    with np.load(bound(domain['payload']),allow_pickle=False) as d:
        final=d['final_domain'].copy()
        released=d['pass_released'].copy()
    assert final.shape==released.shape==SHAPE
    measures={group:dict(cells=0,released_cells=0,max_u=0.0,
                         max_native_index=None) for group in GROUPS}
    seen=np.zeros(SHAPE,bool)
    for batch in full['groups']:
        listing=load_json(bound(batch['producer_control']))
        for tile in listing['tiles']:
            y0,y1,x0,x1=tile['bbox'];sl=np.s_[y0:y1,x0:x1]
            assert not seen[sl].any()
            with np.load(bound(tile['payload']),allow_pickle=False) as source:
                assert source['native_bbox'].tolist()==tile['bbox']
                group=source['upl_group'];upl=source['upl_type'];u=source['u_shape']
                for code in GROUPS:
                    mask=final[sl] & (upl==3) & (group==code)
                    n=int(mask.sum())
                    if not n:continue
                    record=measures[code]
                    record['cells']+=n
                    rel=mask & released[sl]
                    record['released_cells']+=int(rel.sum())
                    values=np.where(rel,np.float32(1e-6),u)
                    local=np.where(mask,values,-np.inf)
                    flat=int(np.argmax(local))
                    high=float(local.ravel()[flat])
                    if high>record['max_u']:
                        yy,xx=np.unravel_index(flat,local.shape)
                        record['max_u']=high
                        record['max_native_index']=int((y0+yy)*SHAPE[1]+x0+xx)
            seen[sl]=True
    assert seen.all()
    with np.load(bound(owner['payload']),allow_pickle=False) as d:
        local={}
        for code in GROUPS:
            mask=d['final_domain'] & (d['upl_type']==3) & (d['upl_group']==code)
            assert int(mask.sum())==row['active_island_groups'][str(code)]
            values=np.where(d['pass_released'],np.float32(1e-6),d['u_shape'])
            local[code]=dict(cells=int(mask.sum()),max_u=float(values[mask].max()))
    records=[]
    for code in GROUPS:
        global_=measures[code];part=local[code]
        assert global_['cells']>=part['cells'] and global_['max_u']>=part['max_u']>0
        records.append(dict(group=code,global_cells=global_['cells'],
                            global_max_u=global_['max_u'],global_max_native_index=global_['max_native_index'],
                            global_released_cells=global_['released_cells'],
                            tile24_cells=part['cells'],tile24_max_u=part['max_u'],
                            tile24_covers_whole_group=part['cells']==global_['cells'],
                            tile24_max_matches_global=part['max_u']==global_['max_u']))
    control=report.parent/'CARRAND_OWNER24_GLOBAL_ISLAND_U_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],groups=records,
                                original_island_pre_raise_denominators_measured=True,
                                pre_growth_complete=False,raw_growth_complete=False))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
