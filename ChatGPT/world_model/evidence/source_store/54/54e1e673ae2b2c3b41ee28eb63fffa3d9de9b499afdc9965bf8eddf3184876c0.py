"""Independent full-tile verification of large-region native return.

Uses explicit Gaussian/linear arithmetic and direct saved-source reads; does
not call the producer's return adapter or its source assembly helper.
"""
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for value in cfg['inputs'].values():
        bound(value)
    candidate = load_json(bound(cfg['inputs']['candidate']))
    assert candidate['passed'] and candidate['purpose'] == cfg['purpose']
    assert len(candidate['regions']) == 1
    row = candidate['regions'][0]
    native = load_json(bound(row['control']))
    growth = load_json(bound(native['inputs']['growth']))
    prep = load_json(bound(native['inputs']['preparation']))
    source = load_json(bound(native['inputs']['source']))
    region = native['initial_region']
    terminal = cfg['purpose'] == 'terminal_return'
    assert cfg['purpose'] in ('terminal_return', 'checkpoint_return_qualification')
    assert growth['passed'] and all(growth['checks'].values()) and native['passed'] and all(native['checks'].values())
    assert native['raw_native_return_complete'] == candidate['raw_native_return_complete'] == terminal
    done, total = growth['completed_steps'], growth['inherited_total_steps']
    if terminal:
        assert done == total and growth['raw_growth_complete']
    else:
        assert 0 < done < total and not growth['raw_growth_complete']
    b = prep['native_bbox']
    shape = tuple(prep['native_shape'])
    bank_schema = 'northern_tiled_fixed_controls' if region == 4 else 'explicit_inner_bank_fields'
    absence_tiles = 0
    if region == 4:
        assert b == source['native_bbox'] and list(shape) == source['native_shape']
        movable = load_json(bound(source['inputs']['movable_source']))
        target = np.empty(shape, np.float64)
        floor = np.empty(shape, np.float64)
        water, island, fixed, seen = [np.zeros(shape, bool) for _ in range(4)]
        for is_movable, tiles in ((True, movable['tiles']), (False, source['background_tiles'])):
            for tile in tiles:
                with np.load(bound(tile['payload']), allow_pickle=False) as f:
                    original_ids = f['native_index']
                    y, x = original_ids//8192-b[0], original_ids%8192-b[2]
                    assert (y >= 0).all() and (y < shape[0]).all() and (x >= 0).all() and (x < shape[1]).all()
                    assert not seen[y, x].any()
                    seen[y, x] = True
                    target[y, x] = f['z_start']
                    floor[y, x] = f['carrand_minimum_land_height_m']
                    if not is_movable:
                        water[y, x] = f['carrand_selected_water']
                        island[y, x] = f['carrand_island_active']
                        fixed[y, x] = f['saral_design_fixed']
        assert seen.all() and not (water & island).any()
        banks = fixed & ~water & ~island
        fixed |= water | island
        bank_targets = target
    else:
        sb = source['native_bbox']
        sl = (slice(b[0]-sb[0], b[1]-sb[0]), slice(b[2]-sb[2], b[3]-sb[2]))
        assert sb[0] <= b[0] < b[1] <= sb[1] and sb[2] <= b[2] < b[3] <= sb[3]
        with np.load(bound(source['payload']), allow_pickle=False) as f:
            target = f['z_start'][sl]
            floor = f['carrand_minimum_land_height_m'][sl]
            water, island = f['wet'][sl], f['island'][sl]
            if 'saral_native_inner_bank' in f.files:
                banks = f['saral_native_inner_bank'][sl]
                bank_targets = f['saral_native_land_target_m'][sl]
            else:
                assert region in (12, 143) and 'saral_native_land_target_m' not in f.files
                assert source['passed'] and source['checks']['complete_source_buffer_covered'] and source['checks']['all_scheduled_tiles_once']
                assert source['source_tiles'] and all(source['checks'][r['id']+'_no_unintegrated_land_controls'] for r in source['source_tiles'])
                assert np.array_equal(f['fixed'][sl], water | island)
                banks = np.zeros_like(water)
                bank_targets = target
                bank_schema = 'legacy_absence_proven_by_every_physical_source_tile'
                absence_tiles = len(source['source_tiles'])
        fixed = water | island | banks
    target = target.astype(np.float32)
    with np.load(bound(prep['payloads']['primary']), allow_pickle=False) as f:
        start = f['zs']
    with np.load(bound(prep['payloads']['secondary']), allow_pickle=False) as f:
        own, protected, outlets = f['owned'], f['driver_protect'], f['driver_outlets']
    with np.load(bound(native['inputs']['final_checkpoint']), allow_pickle=False) as f:
        state = f['z64']
        assert int(f['done']) == done and int(f['stopped']) == -1 and state.dtype == np.float64
    h, w = shape
    hm, wm = state.shape
    assert wm == w
    fy = hm/h
    coords = (np.arange(h, dtype=np.float64)+.5)*fy-.5
    lo = np.clip(np.floor(coords).astype(np.int64), 0, hm-1)
    hi = np.minimum(lo+1, hm-1)
    fraction = np.clip(coords-lo, 0, 1)
    delivered = state.astype(np.float32).astype(np.float64)
    del state
    smooth = ndimage.gaussian_filter1d(delivered, .5*fy, axis=0, mode='nearest')
    expected = (smooth[lo]*(1-fraction[:, None])+smooth[hi]*fraction[:, None]).astype(np.float32)
    del smooth
    expected_restored = np.where(fixed, target, expected).astype(np.float32)
    expected_assembled = np.where(own, expected_restored, start).astype(np.float32)
    with np.load(bound(row['payload']), allow_pickle=False) as f:
        saved_filter, saved_tile, saved_raw = f['filtered_native_m'], f['tile_native_m'], f['assembled_native_m']
        saved_own = np.unpackbits(f['packed_owned'], axis=1, count=w, bitorder='little').astype(bool)
        saved_ids, saved_box = f['native_owned_index'], f['native_bbox']
        floor_ids, floor_m = f['native_floor_index'], f['native_floor_m']
    y, x = np.nonzero(own)
    ids = (y+b[0])*8192+x+b[2]
    member = load_json(bound(cfg['inputs']['prepared_membership']))
    with np.load(bound(member['native_membership']), allow_pickle=False) as f:
        fit_ids = f['native_index'][f['initial_growth_region'] == region]
    constrained = own & np.isfinite(floor)
    margin = saved_raw[constrained].astype(np.float64)-floor[constrained]
    samples = np.unique(np.concatenate((np.linspace(0, h*w-1, min(256, h*w), dtype=np.int64), np.flatnonzero(constrained))))
    sy, sx = samples//w, samples%w
    sigma = .5*fy
    offsets = np.arange(-int(4*sigma+.5), int(4*sigma+.5)+1)
    weights = np.exp(-.5/(sigma*sigma)*offsets**2)
    weights /= weights.sum()
    direct = np.zeros(len(samples), np.float64)
    for offset, weight in zip(offsets, weights):
        direct += weight*(delivered[np.clip(lo[sy]+offset, 0, hm-1), sx]*(1-fraction[sy])+
            delivered[np.clip(hi[sy]+offset, 0, hm-1), sx]*fraction[sy])
    error = np.abs(direct-saved_filter.ravel()[samples].astype(np.float64))
    tolerance = .5*np.abs(np.spacing(saved_filter.ravel()[samples])).astype(np.float64)+1e-8
    checks = dict(full_original_native_return_exact=np.array_equal(saved_filter, expected),
        full_original_restoration_exact=np.array_equal(saved_tile, expected_restored),
        full_original_ownership_merge_exact=np.array_equal(saved_raw, expected_assembled),
        all_three_arrays_float32=saved_filter.dtype == saved_tile.dtype == saved_raw.dtype == np.float32,
        full_source_and_native_registration=np.array_equal(saved_box, b) and saved_raw.shape == own.shape == shape,
        all_owned_indices_exact=np.array_equal(saved_ids, ids) and np.array_equal(saved_own, own),
        original_owned_count=len(ids) == prep['owned_cells'] == native['native_owned_cells'],
        original_fit_membership=np.array_equal(np.intersect1d(ids, fit_ids, assume_unique=True), fit_ids),
        fixed_water_islands_banks_exact=np.array_equal(saved_raw[fixed], target[fixed]),
        no_fixed_or_protected_cell_owned=not bool((own & (fixed | protected)).any()),
        dry_banks_protected_nonoutlets=bool(protected[banks].all()) and not bool(outlets[banks].any()),
        approved_bank_heights_exact=np.array_equal(saved_raw[banks], bank_targets[banks].astype(np.float32)),
        every_unowned_buffer_value_exact=np.array_equal(saved_raw[~own], start[~own]),
        exact_native_floor_support=np.array_equal(floor_ids, np.flatnonzero(constrained)) and np.array_equal(floor_m, floor[constrained]),
        every_present_native_floor_preserved=bool((margin >= 0).all()),
        independent_positive_stencil_matches_rounding=bool((error <= tolerance).all()),
        purpose_and_completion_flags_exact=(done == total) == terminal)
    record = dict(initial_region=region, passed=all(checks.values()), checks=checks,
        control=row['control'], payload=row['payload'], owned_cells=len(ids), fit_cells=len(fit_ids),
        physical_water_cells=int(water.sum()), island_cells=int(island.sum()), inner_bank_cells=int(banks.sum()),
        native_floor_cells=int(constrained.sum()), native_floor_margin_min_m=float(margin.min()) if margin.size else None,
        stencil_samples=len(samples), maximum_stencil_rounding_error_m=float(error.max()),
        bank_source_schema=bank_schema, bank_absence_physical_source_tiles=absence_tiles,
        completed_steps=done, inherited_total_steps=total)
    dest = report.parent/'CARRAND_LARGE_NATIVE_RETURN_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=record['passed'], checks={k:bool(v) for k,v in checks.items()}, inputs=cfg['inputs'],
        purpose=cfg['purpose'], regions=[record], native_owned_cells=len(ids), native_fit_cells=len(fit_ids),
        independent_regional_checks=len(checks), raw_native_returns_verified=terminal and record['passed'],
        checkpoint_native_return_verified=record['passed'], whole_native_assembly_complete=False, whole_fits_complete=False,
        terrain_complete=False,
        scope='Independent complete-array and direct-stencil comparison against saved source/preparation and the original dtype/filter/return order. Qualification outputs remain explicitly incomplete and inadmissible to the completed terrain assembly.'))
    write_new_json(report, dict(passed=record['passed'], control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
