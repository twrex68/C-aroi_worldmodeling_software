"""Prove the corrected group label changed no pre-growth numerical input."""
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():bound(reference)
    old=load_json(bound(cfg['inputs']['old_pre_growth']))
    new=load_json(bound(cfg['inputs']['new_pre_growth']))
    pilot=load_json(bound(cfg['inputs']['completed_pilot']))
    groups=load_json(bound(cfg['inputs']['global_groups']))
    assert all(r['passed'] for r in (old,new,pilot,groups))
    assert old['tile_id']==new['tile_id']==pilot['tile']==25
    assert old['upland_group']=='3' and new['upland_group']==25128
    assert old['original_block_sha256']==new['original_block_sha256']
    assert old['payload']['sha256']==new['payload']['sha256']
    assert pilot['inputs']['pre_growth']['sha256']==file_identity(bound(cfg['inputs']['old_pre_growth']))['sha256']
    group=next(g for g in groups['groups'] if g['group']==25128)
    assert group['upl_type']==3 and group['cells']==52975
    with np.load(bound(old['payload']),allow_pickle=False) as a, \
         np.load(bound(new['payload']),allow_pickle=False) as b:
        assert a.files==b.files
        checks={key:bool(np.array_equal(a[key],b[key])) for key in a.files}
        assert all(checks.values())
    control=report.parent/'CARRAND_TYPE3_OWNER25_LABEL_FIX_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],
                                old_label=old['upland_group'],corrected_group=new['upland_group'],
                                original_pilot_uses_identical_payload=True,
                                payload_sha256=new['payload']['sha256'],
                                original_block_sha256=new['original_block_sha256'],
                                array_equality=checks,
                                numerical_rerun_required=False,
                                scope='Only a provenance label changed; the retained original solver used byte-identical pre-growth arrays.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
