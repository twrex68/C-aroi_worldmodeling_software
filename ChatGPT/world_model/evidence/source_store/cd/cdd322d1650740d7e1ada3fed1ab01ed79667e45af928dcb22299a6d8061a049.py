"""Independently recreate a selected type-3 owner through current carry readers."""
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from check_carrand_combined_carry_seams_v1 import Carry,exact


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():bound(reference)
    saved=load_json(bound(cfg['inputs']['tile_context']))
    assert saved['passed'] and saved['tile_id']==int(cfg['selection']['tile_id'])
    box=saved['native_bbox'];height=box[1]-box[0];width=box[3]-box[2]
    assert saved['counts']['final_domain']>0
    reader=Carry(cfg)
    checks=dict(source_fields_exact=True,final_domain_shape_and_count=True,
                owned_growth_all_type3=True,protected_growth_absent=True)
    calls=[]
    with np.load(bound(saved['payload']),allow_pickle=False) as archive:
        keys=set(archive.files)-{'native_bbox','final_domain'}
        final=archive['final_domain']
        checks['source_fields_exact']=len(keys)==60
        checks['final_domain_shape_and_count']=(final.shape==(height,width) and
            final.dtype==bool and int(final.sum())==saved['counts']['final_domain'])
        rows=max(1, min(height, 300000//width))
        for start in range(box[0],box[1],rows):
            stop=min(start+rows,box[1])
            current,counts=reader.query([start,stop,box[2],box[3]])
            calls.append(counts)
            checks['source_fields_exact'] &= len(current)==60 and keys==set(current)
            local=np.s_[start-box[0]:stop-box[0],:]
            for key in sorted(keys):
                checks[key]=checks.get(key,True) and exact(archive[key][local],current[key])
            mask=final[local]
            checks['owned_growth_all_type3'] &= bool((current['upl_type'][mask]==3).all())
            checks['protected_growth_absent'] &= not (mask & (
                current['driver_protect']|current['saral_design_fixed'])).any()
    assert all(checks.values()),{key:value for key,value in checks.items() if not value}
    ti=saved['tile_id']
    control=report.parent/f'CARRAND_TYPE3_OWNER_{ti:04d}_VERIFIED_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],selection=cfg['selection'],
                                native_bbox=box,source_fields_exact=len(keys),checks=checks,
                                current_carry_calls=calls,raw_growth_complete=False,
                                scope='Independent equality of all current source fields for one exact original owner.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
