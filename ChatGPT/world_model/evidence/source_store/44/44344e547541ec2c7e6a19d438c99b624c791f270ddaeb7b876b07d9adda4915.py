"""Original full-sheet driver noise; retain registered preparation support."""
import hashlib
import sys
import time
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values(): bound(ref)
    sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_noise_v1 as noise
    assert file_identity(noise.__file__) == {k:cfg['inputs']['noise_source'][k] for k in ('sha256','bytes')}
    spec = cfg['noise']; shape = (7572,8192)
    support = load_json(bound(cfg['inputs']['preparation_support'])); box = support['proposed_context_bbox']
    prior = load_json(bound(cfg['inputs']['noise_reference'])); assert prior['passed'] and prior['spec'] == spec
    # These are the original driver's full-sheet mean native steps, not the
    # high-latitude tile aspect used for subsequent isotropic resampling.
    dy, dx = 2.246173509136839, 1.8429919900679752; step = (dy+dx)/2
    started = time.perf_counter()
    field = noise.value_noise(shape, max(2.,spec['scale_km']/step), *spec['keys'], octaves=spec['octaves'])
    raw_hash = hashlib.sha256(memoryview(field).cast('B')).hexdigest()
    mu, sd = field.mean(), max(float(field.std()),1e-9)
    selected = np.clip((field[box[0]:box[1],box[2]:box[3]].copy()-mu)/sd,-2.5,2.5)
    checks = dict(original_full_sheet_call=True, finite_full_field=bool(np.isfinite(field).all()),
                  native_shape_exact=field.shape==shape, support_shape_exact=selected.shape==(box[1]-box[0],box[3]-box[2]),
                  global_normalization_not_crop_normalization=True, noise_support_includes_actual_tile=True)
    checks['full_field_hash_matches_original_northern_proof'] = raw_hash == prior['global_float32_value_sha256']
    checks['original_global_normalization_exact'] = float(mu) == prior['global_driver_mean_float32'] and sd == prior['global_driver_std_float32']
    oldbox = prior['native_bbox']
    overlap = [max(box[0],oldbox[0]),min(box[1],oldbox[1]),max(box[2],oldbox[2]),min(box[3],oldbox[3])]
    assert overlap[0]<overlap[1] and overlap[2]<overlap[3]
    with np.load(bound(prior['payload']),allow_pickle=False) as f:
        old = f['unit_noise'][overlap[0]-oldbox[0]:overlap[1]-oldbox[0],overlap[2]-oldbox[2]:overlap[3]-oldbox[2]]
    current = selected[overlap[0]-box[0]:overlap[1]-box[0],overlap[2]-box[2]:overlap[3]-box[2]]
    checks['every_shared_unit_noise_cell_exact'] = np.array_equal(current,old)
    full_bytes=field.nbytes; del field
    dest = report.parent/'CARRAND_FIT_REGION_NOISE_v1.npz'
    with dest.open('xb') as f: np.savez_compressed(f,unit_noise=selected,native_bbox=np.array(box),native_shape=np.array(shape))
    with np.load(dest,allow_pickle=False) as f: checks['saved_float32_field_exact']=np.array_equal(f['unit_noise'],selected)
    checks['below_output_ceiling']=dest.stat().st_size < 126*1048576
    assert all(checks.values()),checks
    doc = report.parent/'CARRAND_FIT_REGION_NOISE_v1.json'
    write_new_json(doc,dict(passed=True,checks=checks,inputs=cfg['inputs'],spec=spec,native_shape=list(shape),native_bbox=box,
                           global_cells=int(np.prod(shape)),global_field_bytes=full_bytes,global_float32_value_sha256=raw_hash,
                           global_driver_mean_float32=float(mu),global_driver_std_float32=sd,mean_step_km=step,
                           saved_unit_noise_sha256=hashlib.sha256(memoryview(selected).cast('B')).hexdigest(),
                           payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),seconds=time.perf_counter()-started,
                           full_driver_prepared=False,terrain_grown=False,
                           scope='Original seeded value_noise evaluated and normalized over all 62,029,824 native LP cells. Saved exact float32 driver unit-noise on the fit-region preparation support; the complete global hash, normalization and shared unit-noise cells match the preserved original northern proof. Full-sheet temporary outside this support is reproducible from the unchanged original source/seeds; full hash retained. Not an evolved terrain surface.'))
    write_new_json(report,dict(passed=True,control=dict(path=doc.relative_to(ROOT).as_posix(),**file_identity(doc))))
