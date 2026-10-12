"""Verify whole movable-source coverage and every retained relative field hash."""
import hashlib
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays


def worker(report, profile):
    cfg = load_json(profile)
    for k, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], k
    plan = read(cfg['inputs']['plan']); group = read(plan['inputs']['group']); saved_group = arrays(group['payload']); b = group['native_bbox']
    expected = np.unpackbits(saved_group['packed_target_growth_domain'], axis=1, bitorder='little')[:, :b[3]-b[2]].astype(bool)
    fixed_index = saved_group['fixed_native_index']; del saved_group
    seen = np.zeros_like(expected); checks = {}; rows = []; cells = plain = shifted = floors = 0; bytes_saved = 0; tile_ids = []
    max_peak = 0; total_seconds = 0.
    for pair in cfg['parts']:
        receipt = read(pair['receipt']); doc = read(pair['control'])
        assert receipt['passed'] and receipt['accounting']['active_processes'] == 0 and doc['passed']
        max_peak = max(max_peak, receipt['accounting']['reported_peak_job_memory_bytes']); total_seconds += receipt['seconds']
        requested = next(p for p in plan['parts'] if p['part'] == doc['part'])
        assert [t['id'] for t in doc['tiles']] == [t['id'] for t in requested['tiles']]
        for tile in doc['tiles']:
            a = arrays(tile['payload']); ids = a.pop('native_index'); y, x = ids//8192-b[0], ids%8192-b[2]
            box = tile['bbox']; shape = (box[1]-box[0], box[3]-box[2]); mask = expected[box[0]-b[0]:box[1]-b[0], box[2]-b[2]:box[3]-b[2]]
            yy, xx = np.nonzero(mask); exact_ids = (yy+box[0])*8192+xx+box[2]
            prefix = tile['id']+'_'; same_ids = np.array_equal(ids, exact_ids)
            checks[prefix+'exact_native_membership'] = same_ids
            checks[prefix+'no_duplicate_ownership'] = not bool(seen[y,x].any()); seen[y,x] = True
            checks[prefix+'all_fields_registered'] = all(v.shape == ids.shape for v in a.values())
            checks[prefix+'finite_heights'] = bool(np.isfinite(a['z_start']).all() and np.isfinite(a['carrand_reference_m']).all())
            checks[prefix+'current_source_positive'] = bool(np.all(a['u_shape'] > 0))
            checks[prefix+'no_fixed_water_in_growth_source'] = not a['carrand_selected_water'].any()
            checks[prefix+'saved_dry_floors_met'] = bool(np.all(a['z_start'] >= a['carrand_minimum_land_height_m']-.002))
            digest = hashlib.sha256()
            for key in tile['relative_field_names']:
                value = np.ascontiguousarray(a[key]); digest.update(key.encode()); digest.update(value.dtype.str.encode()); digest.update(value.tobytes())
            checks[prefix+'every_relative_field_hash_exact'] = digest.hexdigest() == tile['original_relative_sha256']
            checks[prefix+'plains_exclude_features'] = not bool((a['carrand_plain_active'] & ((a['upl_type'] > 0) | a['lem_extra'] | np.isin(a['cls'], (4,5,6)))).any())
            cells += len(ids); plain += int(a['carrand_plain_active'].sum()); shifted += int((a['carrand_feature_shift_m'] > 0).sum())
            floors += int(np.isfinite(a['carrand_minimum_land_height_m']).sum()); bytes_saved += tile['payload']['bytes']; tile_ids.append(tile['id'])
            rows.append(dict(id=tile['id'], bbox=box, cells=len(ids), payload=tile['payload']))
    checks['every_complete_group_source_cell_saved_once'] = bool(np.array_equal(seen, expected)) and cells == group['target_growth_cells'] == plan['cells']
    checks['all_scheduled_tiles_once'] = sorted(tile_ids) == sorted(t['id'] for t in plan['tiles'])
    checks['all_current_fixed_water_excluded'] = not bool(seen[fixed_index//8192-b[0], fixed_index%8192-b[2]].any())
    fixed_doc = read(cfg['inputs']['fixed_fields']); f = arrays(fixed_doc['payload']); wb = fixed_doc['native_bbox']
    yy, xx = np.mgrid[wb[0]:wb[1], wb[2]:wb[3]]; checks['all_fixed_intersections_separately_saved'] = np.array_equal((yy*8192+xx).ravel(), fixed_index)
    checks['fixed_driver_ownership_and_u_zero'] = not f['driver_own'].any() and not f['driver_u'].any()
    checks['fixed_current_surface_at_source_precision'] = np.array_equal(f['z_start'], f['carrand_water_surface_m'].astype(np.float32))
    checks['fixed_bed_below_surface'] = bool(np.all(f['carrand_water_bed_m'] < f['carrand_water_surface_m']))
    checks['fixed_flowing_identity_retained'] = not f['carrand_lake_id'].any() and bool(np.all(f['carrand_water_body_code'] == 2014))
    assert all(checks.values()), {k:v for k,v in checks.items() if not v}
    out = report.parent/'CARRAND_NORTHERN_SOURCE_MANIFEST_v1.json'
    write_new_json(out, dict(passed=True, inputs=cfg['inputs'], checks=checks, parts=cfg['parts'], tiles=rows, native_bbox=b,
        complete_movable_source_cells=cells, separate_fixed_water_cells=len(fixed_index), saved_source_bytes=bytes_saved,
        owned_plain_cells=plain, datum_shifted_feature_cells=shifted, finite_shore_floor_cells=floors,
        source_export_seconds=total_seconds, maximum_export_peak_memory_mib=max_peak/1048576.,
        whole_source_coverage_sha256=hashlib.sha256(np.packbits(seen, axis=1, bitorder='little').tobytes()).hexdigest(),
        complete_movable_source_serialized=True, full_driver_background_serialized=False, full_driver_prepared=False,
        whole_fits_complete=False, terrain_grown=False, terrain_adopted=False,
        scope='Every movable source cell of the complete northern group is saved exactly once, plus every fixed wet intersection separately. All relative terrain fields retain their pre-carry byte hashes. Full driver background/boundary fields, 51 whole fitting groups, physical growth/carving and hydrology remain.'))
    write_new_json(report, dict(passed=True, control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
