"""Fresh-process full-grid regeneration of saved tile-24 family-noise crops."""
import hashlib
import sys
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound

SHAPE=(7572,8192)


def sha(a):
    return hashlib.sha256(memoryview(np.ascontiguousarray(a)).cast('B')).hexdigest()


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    prior=load_json(bound(cfg['inputs']['family_noise']))
    inventory=load_json(bound(cfg['inputs']['branch_inventory']))
    assert prior['passed'] and inventory['passed']
    active=next(item for item in inventory['owners'] if item['tile_id']==24)
    assert active['active_rough_families']=={'5':1345}
    box=prior['native_bbox']
    assert box==active['native_bbox']
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_noise_v1 as generator
    import cearoi_s12_sheet_geom_v2 as geometry
    step=float(np.mean(geometry.sheet_geom('lp',*SHAPE).mean_step_km()))
    checks=[]
    with np.load(bound(prior['payload']),allow_pickle=False) as retained:
        assert retained['native_bbox'].tolist()==box
        assert set(retained.files)=={'native_bbox','family12','family6','family3'}
        for scale in (12,6,3):
            name=f'family{scale}'
            row=next(entry for entry in prior['fields'] if entry['name']==name)
            source=load_json(bound(cfg['inputs'][name]))
            spec=source['spec']
            assert row['spec']==spec and source['passed']
            full=generator.value_noise(SHAPE,max(2.,scale/step),*spec['keys'],octaves=spec['octaves'])
            expected=full[box[0]:box[1],box[2]:box[3]]
            assert full.dtype==np.float32 and sha(full)==source['global_float32_sha256']==row['global_sha256']
            assert float(full.mean())==source['driver_mean']==row['driver_mean']
            assert max(float(full.std()),1e-9)==source['driver_std']==row['driver_std']
            assert np.array_equal(retained[name],expected)
            assert sha(retained[name])==row['crop_sha256']
            checks.append(dict(name=name,cells=int(expected.size),exact=True))
            del full,expected
    control=report.parent/'CARRAND_OWNER24_FAMILY_NOISE_VERIFIED_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],tile_id=24,
                                independently_regenerated_full_grid=True,fields=checks,
                                exact_saved_crops=True,pre_growth_complete=False,
                                raw_growth_complete=False))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
