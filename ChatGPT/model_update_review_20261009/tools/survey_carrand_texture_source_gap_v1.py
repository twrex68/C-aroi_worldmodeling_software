"""Classify the 63,236 source-only cells needed by original texture support.

Reads original source columns and saved whole-native support. No heights are
prepared, substituted, fitted, or changed by this survey.
"""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    context = load_json(bound(cfg['inputs']['postfit_context']))
    source = load_json(bound(cfg['inputs']['source_columns']))
    overlap = load_json(bound(cfg['inputs']['overlap']))
    assert context['passed'] and source['passed'] and overlap['passed']
    assert all(context['checks'].values()) and all(source['checks'].values())
    assert context['texture']['uncovered_source_cells'] == 63236
    assert source['source_coverage_complete'] and source['counts']['source_coordinates'] == 923611
    assert overlap['retained_raw_in_texture_support'] == 0
    with np.load(bound(context['payload']), allow_pickle=False) as archive:
        needed = archive['texture_uncovered_index'].astype(np.int64, copy=False)
    assert len(needed) == 63236 and np.all(np.diff(needed) > 0)
    with np.load(bound(source['payload']), allow_pickle=False) as archive:
        source_index = archive['native_index'].astype(np.int64, copy=False)
        where = np.searchsorted(source_index, needed)
        assert np.all(where < len(source_index))
        assert np.array_equal(source_index[where], needed)
        fields = ('raw_pre_saddle_domain', 'protect', 'driver_protect',
                  'inside_held_pass_padded_context', 'carrand_effective_water',
                  'carrand_island_active', 'saral_design_fixed',
                  'carrand_support_active', 'cls', 'upl_type', 'upl_group',
                  'lake_id', 'z_start', 'ceiling')
        selected = {name: archive[name][where] for name in fields}
    raw_domain = selected['raw_pre_saddle_domain'].astype(bool)
    protected = selected['driver_protect'].astype(bool)
    z_start = selected['z_start']
    ceiling = selected['ceiling']
    def counts(array):
        values, frequency = np.unique(array, return_counts=True)
        return {str(int(value)): int(count) for value, count in zip(values, frequency)}
    width = context['native_shape'][1]
    record = dict(schema='carrand-texture-source-gap-v1', passed=True,
        inputs=cfg['inputs'], cells=len(needed),
        raw_pre_saddle_domain_cells=int(raw_domain.sum()),
        outside_raw_pre_saddle_domain_cells=int((~raw_domain).sum()),
        driver_protected_cells=int(protected.sum()),
        protected_source_cells=int(selected['protect'].sum()),
        held_pass_padded_context_cells=int(selected['inside_held_pass_padded_context'].sum()),
        effective_water_cells=int(selected['carrand_effective_water'].sum()),
        island_cells=int(selected['carrand_island_active'].sum()),
        saral_design_fixed_cells=int(selected['saral_design_fixed'].sum()),
        carrand_support_active_cells=int(selected['carrand_support_active'].sum()),
        finite_source_start_cells=int(np.isfinite(z_start).sum()),
        finite_source_ceiling_cells=int(np.isfinite(ceiling).sum()),
        class_counts=counts(selected['cls']),
        upland_type_counts=counts(selected['upl_type']),
        upland_group_counts=counts(selected['upl_group']),
        lake_id_counts=counts(selected['lake_id']),
        bbox_native_rows=[int((needed // width).min()), int((needed // width).max())],
        bbox_native_columns=[int((needed % width).min()), int((needed % width).max())],
        checks=dict(exact_saved_texture_uncovered_index=True,
                    every_needed_coordinate_has_original_source=True,
                    all_source_starts_finite=bool(np.isfinite(z_start).all()),
                    categories_account_for_all_cells=len(needed) == int(raw_domain.sum()) + int((~raw_domain).sum()),
                    no_raw_return_in_texture_support=overlap['retained_raw_in_texture_support'] == 0),
        actual_prepared_start_exported=False, actual_raw_context_complete=False,
        whole_fits_complete=False,
        scope='Source/domain classification only. Raw pre-saddle domain and source start are not completed original preparation or evolved/fitted heights.')
    record['passed'] = all(record['checks'].values())
    dest = report.parent / 'CARRAND_TEXTURE_SOURCE_GAP_v1.json'
    write_new_json(dest, record)
    write_new_json(report, dict(passed=record['passed'],
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
