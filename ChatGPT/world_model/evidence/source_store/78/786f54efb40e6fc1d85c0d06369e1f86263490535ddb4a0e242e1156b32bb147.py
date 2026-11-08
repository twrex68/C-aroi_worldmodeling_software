"""Independently derive the texture-source gap from saved packed masks."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def histogram(values):
    names, counts = np.unique(values, return_counts=True)
    return {str(int(name)): int(count) for name, count in zip(names, counts)}


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    candidate = load_json(bound(cfg['inputs']['candidate']))
    context = load_json(bound(cfg['inputs']['postfit_context']))
    source = load_json(bound(cfg['inputs']['source_columns']))
    assert candidate['passed'] and all(candidate['checks'].values())
    assert candidate['inputs']['postfit_context'] == cfg['inputs']['postfit_context']
    assert candidate['inputs']['source_columns'] == cfg['inputs']['source_columns']
    with np.load(bound(context['payload']), allow_pickle=False) as archive:
        width = context['native_shape'][1]
        support = np.unpackbits(archive['packed_texture_support'], axis=1,
                                count=width, bitorder='little').astype(bool)
        covered = np.unpackbits(archive['packed_source_covered'], axis=1,
                                count=width, bitorder='little').astype(bool)
        owners = archive['owners']
        saved = archive['texture_uncovered_index']
    assert support.shape == covered.shape == owners.shape == tuple(context['native_shape'])
    needed = np.flatnonzero(support & ~covered)
    assert np.array_equal(needed, saved) and len(needed) == candidate['cells']
    assert not np.any(owners.ravel()[needed])
    with np.load(bound(source['payload']), allow_pickle=False) as archive:
        source_index = archive['native_index']
        overlap, source_positions, needed_positions = np.intersect1d(
            source_index, needed, assume_unique=True, return_indices=True)
        assert np.array_equal(overlap, needed) and np.array_equal(needed_positions, np.arange(len(needed)))
        def values(key):
            return archive[key][source_positions]
        raw_domain = values('raw_pre_saddle_domain')
        comparisons = dict(
            raw_pre_saddle_domain_cells=int(raw_domain.sum()),
            outside_raw_pre_saddle_domain_cells=int((~raw_domain).sum()),
            driver_protected_cells=int(values('driver_protect').sum()),
            protected_source_cells=int(values('protect').sum()),
            held_pass_padded_context_cells=int(values('inside_held_pass_padded_context').sum()),
            effective_water_cells=int(values('carrand_effective_water').sum()),
            island_cells=int(values('carrand_island_active').sum()),
            saral_design_fixed_cells=int(values('saral_design_fixed').sum()),
            carrand_support_active_cells=int(values('carrand_support_active').sum()),
            finite_source_start_cells=int(np.isfinite(values('z_start')).sum()),
            finite_source_ceiling_cells=int(np.isfinite(values('ceiling')).sum()),
            class_counts=histogram(values('cls')),
            upland_type_counts=histogram(values('upl_type')),
            upland_group_counts=histogram(values('upl_group')),
            lake_id_counts=histogram(values('lake_id')))
    checks = dict(original_packed_support_rederived=True,
                  exact_saved_missing_index=True,
                  no_original_target_ownership=True,
                  all_missing_coordinates_in_source=True,
                  every_classification_exact=all(candidate[key] == value for key, value in comparisons.items()),
                  no_prepared_or_raw_height_claim=not candidate['actual_prepared_start_exported']
                     and not candidate['actual_raw_context_complete'])
    dest = report.parent / 'CARRAND_TEXTURE_SOURCE_GAP_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks=checks,
        inputs=cfg['inputs'], candidate=cfg['inputs']['candidate'],
        cells=len(needed), raw_domain_cells=comparisons['raw_pre_saddle_domain_cells'],
        actual_prepared_start_exported=False, actual_raw_context_complete=False,
        whole_fits_complete=False,
        scope='Independent packed-mask and set-intersection check of saved original source classifications; no terrain values prepared or fitted.'))
    write_new_json(report, dict(passed=all(checks.values()),
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
