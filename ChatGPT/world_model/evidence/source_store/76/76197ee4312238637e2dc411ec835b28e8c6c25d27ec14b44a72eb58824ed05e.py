"""Retain original full-sheet-seeded family noise on final driver tile32."""
import hashlib
import sys
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound


BOX=(5728,5918,1954,2269)
NAMES=('family12','family6','family3','familyk16','familyk8','familyk4')


def digest(a):
    return hashlib.sha256(memoryview(np.ascontiguousarray(a)).cast('B')).hexdigest()


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():bound(reference)
    classification=load_json(bound(cfg['inputs']['classification']))
    row=next(r for r in classification['tiles'] if r['tile_id']==32)
    assert classification['passed'] and row['bbox']==list(BOX)
    assert row['transient_upland_cells']==row['fixed_saral_cells']==row['pass_edit_cells']==0
    assert not row['overlapping_active_pass_ids'] and row['family_rough_cells']==27121
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_noise_v1 as noise
    import cearoi_s12_sheet_geom_v2 as geometry
    shape=(7572,8192)
    step=float(np.mean(geometry.sheet_geom('lp',*shape).mean_step_km()))
    saved={};records=[]
    for name in NAMES:
        prior=load_json(bound(cfg['inputs'][name]))
        spec=prior['spec']
        assert prior['passed'] and prior['native_shape']==list(shape)
        assert spec['id'].startswith('family')
        field=noise.value_noise(shape,max(2.,spec['scale_km']/step),
                                *spec['keys'],octaves=spec['octaves']).astype(np.float32)
        mean=field.mean();std=max(float(field.std()),1e-9)
        global_hash=digest(field)
        assert global_hash==prior['global_float32_sha256']
        assert float(mean)==prior['driver_mean'] and std==prior['driver_std']
        selection=field[BOX[0]:BOX[1],BOX[2]:BOX[3]].copy()
        assert selection.shape==(190,315)
        saved[name]=selection
        records.append(dict(name=name,spec=spec,global_sha256=global_hash,
                            driver_mean=float(mean),driver_std=std,
                            crop_sha256=digest(selection)))
        del field
    payload=report.parent/'CARRAND_TILE32_FAMILY_NOISE_v1.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream,native_bbox=np.array(BOX,np.int32),**saved)
    assert payload.stat().st_size<256*1048576
    control=report.parent/'CARRAND_TILE32_FAMILY_NOISE_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],native_bbox=list(BOX),
                                fields=records,original_noise_generator_used=True,
                                all_full_sheet_hashes_and_moments_match=True,
                                payload=dict(path=payload.relative_to(ROOT).as_posix(),
                                             **file_identity(payload)),
                                pre_growth_complete=False,raw_growth_complete=False,
                                scope='Six original seeded full-sheet noise fields cropped to one family-roughness driver tile.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
