"""Crop the six original full-LP seeded pre-growth noise fields to one owner box."""
import hashlib
import sys

import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound

SHAPE=(7572,8192)
NAMES=('start12','start6','start3','rim6','upland12','upland4')
SCALES=dict(start12=12,start6=6,start3=3,rim6=6,upland12=12,upland4=4)


def digest(array):
    return hashlib.sha256(memoryview(np.ascontiguousarray(array)).cast('B')).hexdigest()


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():bound(reference)
    context=load_json(bound(cfg['inputs']['tile_context']))
    verified=load_json(bound(cfg['inputs']['tile_verified']))
    assert context['passed'] and verified['passed']
    ti=int(cfg['selection']['tile_id'])
    box=context['native_bbox']
    assert context['tile_id']==ti==cfg['selection']['tile_id']
    assert verified['counts']['owned_growth']==context['counts']['owned_growth']
    assert verified['counts']['owner_type2']>0 and context['counts']['buffered_pass_released']>0
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_noise_v1 as noise
    import cearoi_s12_sheet_geom_v2 as geometry
    step=float(np.mean(geometry.sheet_geom('lp',*SHAPE).mean_step_km()))
    saved={};records=[]
    for name in NAMES:
        prior=load_json(bound(cfg['inputs']['noise_'+name]))
        spec=prior['spec']
        assert prior['passed'] and spec['id']==name
        assert spec['octaves']==2 and spec['scale_km']==SCALES[name]
        if name.startswith('start'):
            assert spec['keys']==['lp','lem_v19','pass_start',spec['scale_km']]
            driver_dtype=np.float32
        elif name=='rim6':
            assert spec['keys']==['lp','lem_v20','pass_rim',6]
            driver_dtype=np.float64
        else:
            assert spec['keys']==['lp','lem_v12','upland_rough',spec['scale_km']]
            driver_dtype=np.float32
        field=noise.value_noise(SHAPE,max(2.,spec['scale_km']/step),
                                *spec['keys'],octaves=spec['octaves'])
        assert field.dtype==np.float32 and field.shape==SHAPE
        whole_hash=digest(field)
        assert whole_hash==prior['global_float32_sha256']
        operand=field.astype(driver_dtype,copy=False)
        mean=float(operand.mean());std=max(float(operand.std()),1e-9)
        assert mean==prior['driver_mean'] and std==prior['driver_std']
        crop=field[box[0]:box[1],box[2]:box[3]].copy()
        assert crop.shape==(box[1]-box[0],box[3]-box[2])
        saved[name]=crop
        records.append(dict(name=name,spec=spec,global_sha256=whole_hash,
                            driver_mean=mean,driver_std=std,
                            driver_dtype=str(np.dtype(driver_dtype)),
                            crop_sha256=digest(crop)))
        del field,operand,crop
    payload=report.parent/f'CARRAND_GENERAL_OWNER_{ti:04d}_NOISE_v1.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream,native_bbox=np.asarray(box,np.int32),**saved)
    control=report.parent/f'CARRAND_GENERAL_OWNER_{ti:04d}_NOISE_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],selection=cfg['selection'],
                                native_bbox=box,fields=records,
                                original_full_sheet_generator_used=True,
                                all_six_global_hashes_and_moments_match=True,
                                payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
                                independent_noise_check_pending=True,
                                numerical_preparation_complete=False,raw_growth_complete=False,
                                scope='Six original seeded noise crops and full-sheet moments for one general original driver owner; no pre-growth or erosion.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
