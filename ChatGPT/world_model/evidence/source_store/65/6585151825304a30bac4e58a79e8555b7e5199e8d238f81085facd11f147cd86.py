"""Bind complete northern wet intersections to assembled source and driver input."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_final_source_reader_v1 import FinalSourceReader
from carrand_source_support_v2 import rebase_stage_c
from carrand_lake_identity_v1 import migrate
import saral_driver_controls_v1 as driver


def worker(report, profile):
    cfg = load_json(profile)
    for k, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], k
    water_doc = read(cfg['inputs']['water']); water = arrays(water_doc['payload']); box = water_doc['native_bbox']
    reader = FinalSourceReader(read(cfg['inputs']['source_binding']), cfg['dy_km'], cfg['dx_km'])
    source, stats = reader.rectangle(box); shape = source['z_start'].shape
    assert np.all(water['kind'] == 1) and source['z_start'].size == 4
    wet = np.ones(shape, bool); dry = np.zeros(shape, bool)
    support = dict(target_base_m=np.zeros(shape, np.float32), baseline_base_m=np.zeros(shape, np.float32),
        eligible_land=dry, selected_water=wet, water_surface_m=water['water_m'], binding=cfg['inputs']['water'])
    fields, summary = rebase_stage_c(source, source['reference'], source['cls'], support)
    identity = migrate(source['lake_id'], water['kind'], water['feature_id'], water['northern_code'], read(cfg['inputs']['identities']))
    fields.update(carrand_water_surface_m=water['water_m'], carrand_water_bed_m=water['solid_m'], carrand_water_depth_m=water['depth_m'],
        carrand_water_feature_id=water['feature_id'], carrand_lake_id=identity['lake_id'], carrand_water_body_code=identity['water_body_code'],
        carrand_lake_identity_active=identity['active'], saral_design_fixed=wet, saral_fixed_bank=dry,
        saral_design_active=wet.copy(), saral_design_target_m=water['water_m'],
        legacy_lake_id=source['lake_id'].copy(), legacy_reference_m=source['reference'].copy(),
        carrand_minimum_land_height_m=np.full(shape, -np.inf, np.float32), native_bbox=np.array(box, np.int32))
    control = driver.from_fields(fields, np.s_[:,:])
    job = dict(own=np.ones(shape, bool), zs=fields['z_start'], u=source['u_shape'], outl=source['outlets'], trunk=None,
               sig='complete-northern-fixed-intersections', saral_controls=control)
    prepared = driver.prepare_job(job)
    changed_relative = [k for k in ('u_shape','k_mult','d_mult','acc_crit_km2','upl_type','upl_group','canyon_h','protect','outlets','lem_extra') if not np.array_equal(source[k], fields[k])]
    expected = water['water_m'].astype(np.float32)
    checks = dict(all_four_intersections_serialized=fields['z_start'].size == 4,
        current_water_source_level_exact=np.array_equal(fields['z_start'], expected),
        current_reference_exact=np.array_equal(fields['carrand_reference_m'], expected),
        physical_double_precision_values_retained=np.array_equal(fields['carrand_water_bed_m'], water['solid_m']) and fields['carrand_water_bed_m'].dtype == np.float64,
        relative_source_fields_unchanged=not changed_relative,
        all_fixed_excluded_from_driver_ownership=not prepared['own'].any(), uplift_zero_on_fixed=not prepared['u'].any(),
        physical_water_is_outlet_and_trunk=bool(prepared['outl'].all() and prepared['trunk'].all()),
        prepared_start_exact=np.array_equal(prepared['zs'], expected),
        fixed_restore_exact=np.array_equal(driver.restore(expected+123., control), expected),
        signature_invalidates_previous_checkpoint='|saral45:' in prepared['sig'],
        flowing_water_not_flat_lake=not identity['lake_id'].any(), current_identity_active=bool(identity['active'].all()))
    assert all(checks.values()), checks
    dest = report.parent/'CARRAND_NORTHERN_FIXED_FIELDS_v1.npz'
    with dest.open('xb') as f:
        np.savez_compressed(f, **fields, driver_own=prepared['own'], driver_u=prepared['u'], driver_outlets=prepared['outl'], driver_trunk=prepared['trunk'])
    out = report.parent/'CARRAND_NORTHERN_FIXED_FIELDS_v1.json'
    write_new_json(out, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_bbox=box, source_context=stats,
        carry_summary=summary, relative_source_differences=changed_relative, prepared_signature=prepared['sig'],
        source_start_m=source['z_start'].ravel().tolist(), current_start_m=fields['z_start'].ravel().tolist(),
        physical_surface_m=water['water_m'].ravel().tolist(), physical_bed_m=water['solid_m'].ravel().tolist(),
        production_lake_id=identity['lake_id'].ravel().tolist(), water_body_code=identity['water_body_code'].ravel().tolist(),
        payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest)),
        scope='All four current fixed-water source intersections of the complete northern group, with exact assembled source and actual saral_driver_controls preparation. Sparse source/driver patch; no cropped terrain evolution, no complete D47 preparation or full group terrain claim.'))
    write_new_json(report, dict(passed=True, control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
