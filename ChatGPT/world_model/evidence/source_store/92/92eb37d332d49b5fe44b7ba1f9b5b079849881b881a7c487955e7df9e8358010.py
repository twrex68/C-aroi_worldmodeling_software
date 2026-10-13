"""Independent full-pack targets, routing and ring source-carry equations."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity
from launch_carrand_scoped_worker_v5 import bound
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain
from carrand_final_source_reader_v2 import FinalSourceReader
from carrand_registered_datum_v1 import RegionalDatum
from carrand_source_support_v2 import rebase_stage_c
from inspect_carrand_source_support_v1 import member_crops
from inspect_carrand_driver_preparation_v3 import KEYS


def verify_land(cfg, a, box, rows):
    shape = a['z_start'].shape
    target = np.full(shape, np.nan); bank = np.zeros(shape, bool); valley = np.zeros(shape, bool)
    inner = np.zeros(shape, bool)
    for name, key, mask in (('valley', 'target_m', valley), ('bank', 'bank_target_m', bank)):
        doc = load_json(bound(cfg['inputs']['native_'+name+'_control']))
        assert doc['passed'] and doc['approved']
        with np.load(bound(doc['payload']), allow_pickle=False) as f:
            y, x = f['native_yx'].T
            use = (y >= box[0]) & (y < box[1]) & (x >= box[2]) & (x < box[3])
            yy, xx = y[use]-box[0], x[use]-box[2]
            target[yy, xx] = f[key][use]; mask[yy, xx] = True
            if name == 'bank':
                inner[yy, xx] = f['bank_core'][use] & (f['bank_contributors'][use] > 0)
    active = bank | valley
    checks = dict(all_native_bank_mask_exact=np.array_equal(bank, a['saral_native_bank_active']),
        all_native_valley_mask_exact=np.array_equal(valley, a['saral_native_valley_active']),
        all_native_inner_bank_mask_exact=np.array_equal(inner, a['saral_native_inner_bank']),
        all_native_target_values_exact=np.array_equal(target, a['saral_native_land_target_m'], equal_nan=True),
        all_native_reference_values_exact=np.array_equal(target[active], a['carrand_reference_m'][active]),
        inner_bank_working_height_exact=np.array_equal(target[inner].astype(a['z_start'].dtype), a['z_start'][inner]),
        inner_banks_held_dry=bool(a['fixed'][inner].all() and a['driver_protect'][inner].all()),
        inner_banks_never_water_or_outlets=not bool(a['wet'][inner].any() or a['effective_water'][inner].any() or a['driver_outlets'][inner].any()),
        inner_banks_excluded_from_post_saddle_domain=not bool(a['post_saddle_domain'][inner].any()),
        fixed_bank_water_and_island_mask_exact=np.array_equal(a['fixed'], a['wet'] | a['island'] | inner),
        all_working_shore_floors_met=bool((a['z_start'] >= a['carrand_minimum_land_height_m']-.002).all()))
    base = load_json(bound(cfg['inputs']['background_profile']))
    binding = load_json(bound(base['inputs']['source_binding']))
    reader = FinalSourceReader(binding, base['dy_km'], base['dx_km'])
    datum = RegionalDatum(load_json(bound(base['inputs']['datum_binding'])))
    terrain = SaralSystemTerrain(bound(cfg['inputs']['terrain']))
    ledger = load_json(bound(base['inputs']['identities']))
    partition_ref = binding['inputs']['partition']
    partition_path = ROOT/partition_ref['path']
    assert file_identity(partition_path)['sha256'] == partition_ref['sha256']
    lands = member_crops(partition_path, 'land_final', [r['bbox'] for r in rows])
    ring_bank = ring_valley = ring_inner = ring_water = 0
    for row, land in zip(rows, lands):
        b = row['bbox']; sl = (slice(b[0]-box[0], b[1]-box[0]), slice(b[2]-box[2], b[3]-box[2]))
        p = row['id']+'_'
        with np.load(bound(row['payload']), allow_pickle=False) as f:
            saved = {k: f[k] for k in f.files}
        y, x = np.mgrid[b[0]:b[1], b[2]:b[3]]
        samples = [terrain.sample_native(y.ravel()[i:i+257], x.ravel()[i:i+257]) for i in range(0, y.size, 257)]
        physical = {k: np.concatenate([v[k] for v in samples]).reshape(y.shape)
                    for k in ('kind', 'feature_id', 'water_m', 'solid_m', 'depth_m', 'bank_contributors', 'bank_core', 'valley_grade_applied')}
        wet = physical['kind'] == 1; island = physical['kind'] == 2; water_fixed = wet | island
        core = inner[sl]; local_active = active[sl]; t = target[sl]; fixed = water_fixed | core
        checks[p+'physical_land_masks_exact'] = (np.array_equal(bank[sl], physical['bank_contributors'] > 0)
            and np.array_equal(valley[sl], physical['valley_grade_applied'])
            and np.array_equal(core, physical['bank_core'] & (physical['bank_contributors'] > 0)))
        checks[p+'physical_fixed_masks_exact'] = (np.array_equal(wet, saved['carrand_selected_water'])
            and np.array_equal(island, saved['carrand_island_active']) and np.array_equal(fixed, saved['saral_design_fixed']))
        checks[p+'physical_water_values_exact'] = all(np.array_equal(saved[k][water_fixed], physical[v][water_fixed], equal_nan=True)
            for k, v in (('carrand_water_surface_m', 'water_m'), ('carrand_water_bed_m', 'solid_m'), ('carrand_water_depth_m', 'depth_m'), ('carrand_water_feature_id', 'feature_id')))
        checks[p+'saved_routing_retained'] = all(np.array_equal(a[k][sl], saved[v]) for k, v in (
            ('driver_protect', 'driver_protect'), ('driver_outlets', 'driver_outlets'), ('effective_water', 'carrand_effective_water')))
        checks[p+'all_ring_source_fields_original_driver_cast_exact'] = all(np.array_equal(a[k][sl], saved[k].astype(a[k].dtype), equal_nan=True) for k in KEYS)
        raw, _ = reader.rectangle(b); support = datum.rectangle(b)
        dry = land & ~np.isin(raw['cls'], (0, 1, 2, 3)) & (raw['lake_id'] == 0) & ~wet & ~island
        support.update(eligible_land=dry & (support['blend_weight'] > 0), selected_water=wet,
            water_surface_m=physical['water_m'], minimum_land_height_m=saved['carrand_minimum_land_height_m'], binding=base['inputs']['datum_binding'])
        before, _ = rebase_stage_c(raw, raw['reference'], raw['cls'], support)
        delta = np.zeros(y.shape); delta[local_active] = t[local_active]-before['carrand_reference_m'][local_active].astype(float)
        reference = before['carrand_reference_m'].astype(float); reference[local_active] = t[local_active]; reference[island] = physical['solid_m'][island]
        checks[p+'full_reference_exact'] = np.array_equal(reference, saved['carrand_reference_m'])
        for k, domain in (('z_start', np.ones(y.shape, bool)), ('ceiling', np.isfinite(before['ceiling'])),
                          ('upl_mean', raw['upl_type'] > 0), ('upl_peak', raw['upl_type'] > 0),
                          ('lone_target', raw['lone_target'] > 0), ('canyon_base', raw['canyon_h'] > 0)):
            expected = before[k].astype(float); use = local_active & domain; expected[use] += delta[use]
            if k == 'z_start':
                expected[core] = t[core]; expected[island] = physical['solid_m'][island]
            checks[p+k+'_absolute_carry_exact'] = np.array_equal(expected, saved[k])
        for k in ('u_shape', 'k_mult', 'd_mult', 'acc_crit_km2', 'family', 'upl_type', 'upl_group', 'lem_extra', 'outlets', 'pass_col', 'canyon_h'):
            checks[p+k+'_relative_field_exact'] = np.array_equal(raw[k], saved[k])
        checks[p+'land_shift_exact'] = np.array_equal(delta, saved['saral_native_land_shift_m'])
        lake = raw['lake_id'].astype(np.int32).copy(); lake[water_fixed] = 0
        for r in ledger['named_lakes']:
            lake[wet & (physical['feature_id'] == r['feature_code'])] = r['reserved_production_lake_id']
        for r in ledger['intermediate_basin_reservations']:
            lake[wet & (saved['carrand_water_body_code'] == r['basin_code'])] = r['reserved_production_lake_id']
        checks[p+'separate_lake_identity_exact'] = np.array_equal(lake, saved['lake_id']) and np.array_equal(lake, saved['carrand_lake_id'])
        checks[p+'inner_banks_never_lakes'] = not bool(lake[core].any())
        ring_bank += int(bank[sl].sum()); ring_valley += int(valley[sl].sum()); ring_inner += int(core.sum()); ring_water += int(wet.sum())
    counts = dict(bank_cells=int(bank.sum()), valley_cells=int(valley.sum()), inner_bank_cells=int(inner.sum()),
        ring_bank_cells=ring_bank, ring_valley_cells=ring_valley, ring_inner_bank_cells=ring_inner, ring_water_cells=ring_water,
        fixed_height_rounding_max_m=float(np.max(np.abs(a['z_start'][inner].astype(float)-target[inner]))) if inner.any() else 0.)
    return {k: bool(v) for k, v in checks.items()}, counts
