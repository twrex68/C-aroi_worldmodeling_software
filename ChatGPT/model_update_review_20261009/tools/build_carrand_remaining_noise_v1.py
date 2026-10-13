"""Retain original full-sheet noise operands separately for every source region."""
import hashlib
import sys
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def ref(path):
    return dict(path=path.relative_to(ROOT).as_posix(), **file_identity(path))


def digest(a):
    return hashlib.sha256(memoryview(np.ascontiguousarray(a)).cast('B')).hexdigest()


def worker(report, profile):
    cfg = load_json(profile)
    for r in cfg['inputs'].values():
        bound(r)
    schedule = load_json(bound(cfg['inputs']['context_schedule']))
    survey = load_json(bound(cfg['inputs']['context_survey']))
    prior = load_json(bound(cfg['inputs']['noise_reference']))
    assert schedule['passed'] and survey['passed'] and prior['passed']
    assert survey['inputs']['context_schedule'] == cfg['inputs']['context_schedule']
    assert [r['initial_region'] for r in survey['regions']] == [r['initial_region'] for r in schedule['regions']]
    spec = cfg['noise']; shape = (7572, 8192)
    assert prior['spec'] == spec and prior['native_shape'] == list(shape)
    sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_noise_v1 as noise
    import cearoi_s12_sheet_geom_v2 as geometry
    assert file_identity(noise.__file__) == {k: cfg['inputs']['noise_source'][k] for k in ('sha256', 'bytes')}
    step = float(np.mean(geometry.sheet_geom('lp', *shape).mean_step_km()))
    field = noise.value_noise(shape, max(2., spec['scale_km']/step), *spec['keys'], octaves=spec['octaves']).astype(np.float32)
    mean = field.mean(); std = max(float(field.std()), 1e-9); full_hash = digest(field)
    checks = dict(original_full_sheet_shape=field.shape == shape,
        original_full_sheet_values_exact=full_hash == prior['global_float32_sha256'],
        original_float32_global_moments_exact=float(mean) == prior['driver_mean'] and std == prior['driver_std'],
        finite_full_field=bool(np.isfinite(field).all()), mean_step_exact=step == prior['mean_step_km'])
    assert all(checks.values()), checks
    with np.load(bound(prior['payload']), allow_pickle=False) as f:
        previous_raw = f['raw_noise']; previous_unit = f['driver_normalized_noise']
    prior_box = prior['native_bbox']; rows = []; output_bytes = 0
    is_k = spec['keys'][2] == 'family_k'
    for entry in schedule['regions']:
        label = entry['initial_region']; box = entry['context_bbox']
        raw = field[box[0]:box[1], box[2]:box[3]].copy()
        unit = (raw-mean)/std
        if not is_k:
            unit = np.clip(unit, -2.5, 2.5)
        local = dict(full_context_shape=raw.shape == (box[1]-box[0], box[3]-box[2]),
            raw_float32_preserved=raw.dtype == np.float32,
            family_k_not_individually_clipped=not is_k or np.array_equal(unit, (raw-mean)/std))
        overlap = [max(box[0], prior_box[0]), min(box[1], prior_box[1]), max(box[2], prior_box[2]), min(box[3], prior_box[3])]
        overlap_cells = 0
        if overlap[0] < overlap[1] and overlap[2] < overlap[3]:
            current_sl = (slice(overlap[0]-box[0], overlap[1]-box[0]), slice(overlap[2]-box[2], overlap[3]-box[2]))
            prior_sl = (slice(overlap[0]-prior_box[0], overlap[1]-prior_box[0]), slice(overlap[2]-prior_box[2], overlap[3]-prior_box[2]))
            local['every_raw_overlap_exact'] = np.array_equal(raw[current_sl], previous_raw[prior_sl])
            local['every_normalized_overlap_exact'] = np.array_equal(unit[current_sl], previous_unit[prior_sl])
            overlap_cells = raw[current_sl].size
        folder = report.parent/('region_%03d' % label); folder.mkdir(exist_ok=False)
        payload = folder/'CARRAND_FIT_REGION_NOISE_v3.npz'
        with payload.open('xb') as f:
            np.savez_compressed(f, raw_noise=raw, driver_normalized_noise=unit, native_bbox=np.array(box))
        hashes = {k: dict(dtype=v.dtype.str, shape=list(v.shape), sha256=digest(v))
                  for k, v in dict(raw_noise=raw, driver_normalized_noise=unit).items()}
        with np.load(payload, allow_pickle=False) as f:
            local['saved_operands_exact'] = all(digest(f[k]) == r['sha256'] for k, r in hashes.items())
        local['bounded_payload'] = payload.stat().st_size < 126*1048576
        output_bytes += payload.stat().st_size
        assert output_bytes < 220*1048576, output_bytes
        local = {k: bool(v) for k, v in local.items()}
        dest = folder/'CARRAND_FIT_REGION_NOISE_v3.json'
        write_new_json(dest, dict(passed=all(local.values()) and all(checks.values()), checks=local,
            inputs=cfg['inputs'], spec=spec, initial_region=label, native_bbox=box, native_shape=list(shape),
            global_cells=field.size, global_float32_sha256=full_hash, driver_moment_dtype='<f4',
            driver_mean=float(mean), driver_std=std, mean_step_km=step,
            reference_overlap_cells=overlap_cells, fields=hashes, payload=ref(payload),
            full_driver_prepared=False,
            scope='Original full-sheet raw noise and float32 moments, retained per region. Family-K operands stay unclipped before their original weighted sum. Context closure and actual preparation are separate gates.'))
        rows.append(dict(initial_region=label, control=ref(dest), payload=ref(payload),
            cells=raw.size, overlap_cells=overlap_cells, passed=all(local.values())))
    checks['all_separate_regions_saved'] = len(rows) == len(schedule['regions']) == 63
    checks['every_regional_check_passed'] = all(r['passed'] for r in rows)
    checks['bounded_total_array_bytes'] = output_bytes < 220*1048576
    dest = report.parent/'CARRAND_REMAINING_NOISE_v1.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks={k: bool(v) for k,v in checks.items()},
        inputs=cfg['inputs'], spec=spec, regions=rows, raw_context_cells=sum(r['cells'] for r in rows),
        output_array_bytes=output_bytes, global_float32_sha256=full_hash,
        driver_mean=float(mean), driver_std=std, full_driver_prepared=False, terrain_grown=False))
    write_new_json(report, dict(passed=all(checks.values()), control=ref(dest)))
