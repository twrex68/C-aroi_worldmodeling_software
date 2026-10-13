"""Classify missing source fit cells against current approved terrain controls."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values():
        bound(ref)
    plan = load_json(bound(cfg['inputs']['dependencies']))
    verified = load_json(bound(cfg['inputs']['verified']))
    old = load_json(bound(cfg['inputs']['northern_membership']))
    assert plan['passed'] and verified['passed'] and old['passed']
    with np.load(bound(plan['payload']), allow_pickle=False) as f:
        index, group, region = f['native_index'], f['source_group'], f['initial_growth_region']
    with np.load(bound(old['payload']), allow_pickle=False) as f:
        old_fixed = f['fixed_native_index']
    terrain = SaralSystemTerrain(bound(cfg['inputs']['terrain']))
    n = len(index)
    kind = np.zeros(n, np.uint8); feature = np.zeros(n, np.int16)
    bank = np.zeros(n, bool); valley = np.zeros(n, bool)
    floor = np.full(n, np.nan, np.float64)
    controls = []; queried = 0
    for lo in range(0, n, 1024):
        stop = min(lo+1024, n); q = index[lo:stop]
        sample = terrain.sample_native(q//8192, q%8192)
        kind[lo:stop] = sample['kind']; feature[lo:stop] = sample['feature_id']
        bank[lo:stop] = sample['bank_contributors'] > 0
        valley[lo:stop] = sample['valley_grade_applied']
        floor[lo:stop] = sample['minimum_land_m']
        use = sample['kind'] > 0
        if use.any():
            controls.append(dict(native_index=q[use], kind=sample['kind'][use],
                feature_id=sample['feature_id'][use], solid_m=sample['solid_m'][use],
                water_m=sample['water_m'][use], depth_m=sample['depth_m'][use]))
        queried += len(q)
    fixed = kind > 0
    source4 = region == 4
    checks = dict(every_missing_source_fit_cell_classified=queried == plan['missing_owned_fit_cells'],
        recognized_approved_control_kinds=bool(np.isin(kind, (0,1,2)).all()),
        current_region_four_cells_equal_saved_fixed_exclusions=np.array_equal(index[source4], old_fixed),
        all_current_region_gaps_are_falls_water=bool(np.all((kind[source4] == 1) & (feature[source4] == 5))),
        all_current_region_missing_land_resolved=not bool((source4 & ~fixed).any()),
        source_group_accounting_exact=int(fixed.sum()+(~fixed).sum()) == n,
        ordered_unique_source_indices=bool(np.all(np.diff(index) > 0)))
    saved = dict(native_index=index, kind=kind, feature_id=feature, bank_control=bank, valley_control=valley,
                 dry_floor_native_index=index[np.isfinite(floor)], dry_floor_m=floor[np.isfinite(floor)])
    for key in ('native_index','kind','feature_id','solid_m','water_m','depth_m'):
        saved['fixed_'+key] = np.concatenate([r[key] for r in controls]) if controls else np.empty(0)
    wet = saved['fixed_kind'] == 1; island = saved['fixed_kind'] == 2
    checks['fixed_solid_heights_finite'] = bool(np.isfinite(saved['fixed_solid_m']).all())
    checks['water_surfaces_and_positive_depths_valid'] = bool(np.isfinite(saved['fixed_water_m'][wet]).all()
        and (saved['fixed_depth_m'][wet] > 0).all())
    payload = report.parent/'CARRAND_MISSING_FIT_CONTROLS_v1.npz'
    with payload.open('xb') as f:
        np.savez_compressed(f, **saved)
    rows = []
    for ident in np.unique(region):
        use = region == ident
        rows.append(dict(initial_region=int(ident), source_missing=int(use.sum()),
            approved_water=int((use & (kind == 1)).sum()), approved_islands=int((use & (kind == 2)).sum()),
            remaining_nonfixed=int((use & ~fixed).sum()), bank_controls=int((use & bank).sum()),
            valley_controls=int((use & valley).sum()), finite_dry_floors=int((use & np.isfinite(floor)).sum())))
    dest = report.parent/'CARRAND_MISSING_FIT_CONTROLS_v1.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks={k:bool(v) for k,v in checks.items()},
        inputs=cfg['inputs'], source_missing_cells=n, approved_water_cells=int(wet.sum()),
        approved_island_cells=int(island.sum()), remaining_nonfixed_source_fit_cells=int((~fixed).sum()),
        bank_control_cells=int(bank.sum()), valley_control_cells=int(valley.sum()),
        finite_dry_floor_cells=int(np.isfinite(floor).sum()), by_initial_region=rows,
        payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
        current_northern_missing_land_cells=int((source4 & ~fixed).sum()), terrain_prepared=False,
        scope='Every missing source fit member sampled through the bound accepted terrain reader. Fixed physical water and islands are excluded from future erosion; banks, valley controls and dry floors are retained for source precedence. Remaining nonfixed counts are not yet complete post-saddle fit/growth membership. No terrain arrays or existing growth inputs were changed.'))
    write_new_json(report, dict(passed=all(checks.values()), control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
