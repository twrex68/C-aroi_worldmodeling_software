"""Retain the three original full-sheet family-roughness fields for tile 24."""
import hashlib
import sys
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound

SHAPE=(7572,8192)
SCALES=(12,6,3)


def digest(a):
    return hashlib.sha256(memoryview(np.ascontiguousarray(a)).cast('B')).hexdigest()


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    inventory=load_json(bound(cfg['inputs']['branch_inventory']))
    context=load_json(bound(cfg['inputs']['tile24_context']))
    row=next(item for item in inventory['owners'] if item['tile_id']==24)
    assert inventory['passed'] and context['passed']
    assert row['counts']['family_rough']==1345 and row['active_rough_families']=={'5':1345}
    assert row['native_bbox']==context['native_bbox']
    box=context['native_bbox']
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_noise_v1 as noise
    import cearoi_s12_sheet_geom_v2 as geometry
    step=float(np.mean(geometry.sheet_geom('lp',*SHAPE).mean_step_km()))
    saved={};rows=[]
    for scale in SCALES:
        name=f'family{scale}'
        prior=load_json(bound(cfg['inputs'][name]))
        spec=prior['spec']
        assert prior['passed'] and spec==dict(id=name,scale_km=scale,
            keys=['lp','lem_v12','family_rough',scale],octaves=2)
        assert prior['native_shape']==list(SHAPE)
        full=noise.value_noise(SHAPE,max(2.,scale/step),*spec['keys'],octaves=2)
        assert full.dtype==np.float32 and digest(full)==prior['global_float32_sha256']
        mean=float(full.mean());std=max(float(full.std()),1e-9)
        assert mean==prior['driver_mean'] and std==prior['driver_std']
        crop=full[box[0]:box[1],box[2]:box[3]].copy()
        saved[name]=crop
        rows.append(dict(name=name,global_sha256=digest(full),driver_mean=mean,
                         driver_std=std,crop_sha256=digest(crop),spec=spec))
        del full,crop
    payload=report.parent/'CARRAND_OWNER24_FAMILY_NOISE_v1.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream,native_bbox=np.asarray(box,np.int32),**saved)
    assert payload.stat().st_size<256*1048576
    control=report.parent/'CARRAND_OWNER24_FAMILY_NOISE_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],tile_id=24,native_bbox=box,
                                fields=rows,original_full_sheet_generator_used=True,
                                original_full_sheet_hashes_and_moments_match=True,
                                payload=dict(path=payload.relative_to(ROOT).as_posix(),
                                             **file_identity(payload)),
                                independent_check_pending=True,pre_growth_complete=False,
                                raw_growth_complete=False,
                                scope='Three global family-roughness inputs for tile24 buffer; no pre-growth heights or erosion.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
