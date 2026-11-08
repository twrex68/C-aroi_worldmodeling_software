"""Independent full-index proof of saved unowned start and ceiling values."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    candidate = load_json(bound(cfg['inputs']['candidate']))
    observed = load_json(bound(cfg['inputs']['unowned_heights']))
    uncovered = load_json(bound(cfg['inputs']['uncovered_postsaddle']))
    raw = load_json(bound(cfg['inputs']['unowned_raw']))
    assert all(x['passed'] for x in (candidate, observed, uncovered, raw))
    assert candidate['inputs']['unowned_heights'] == cfg['inputs']['unowned_heights']
    assert candidate['inputs']['uncovered_postsaddle'] == cfg['inputs']['uncovered_postsaddle']
    with np.load(bound(candidate['payload']), allow_pickle=False) as archive:
        index = archive['native_index']
        start = archive['prepared_start_m']
        ceiling = archive['prepared_ceiling_m']
        provider = archive['provider_class']
    with np.load(bound(raw['payload']), allow_pickle=False) as archive:
        raw_index = archive['native_index']
    with np.load(bound(observed['payload']), allow_pickle=False) as archive:
        observed_index = archive['native_index']
        count = archive['observation_count']
        observed_start = archive['observed_start_m']
        observed_ceiling = archive['observed_ceiling_m']
    with np.load(bound(uncovered['payload']), allow_pickle=False) as archive:
        source_index = archive['native_index']
        source_start = archive['z_start']
        source_ceiling = archive['ceiling']
    seen = count > 0
    not_seen = ~seen
    checks = dict(original_index_exact=bool(np.array_equal(index, raw_index)
        and np.array_equal(index, observed_index)),
        original_dtypes=bool(index.dtype == np.int64 and start.dtype == np.float32
        and ceiling.dtype == np.float64 and provider.dtype == np.uint8),
        observed_count_exact=int(np.count_nonzero(seen)) == 4357091,
        uncovered_count_exact=int(np.count_nonzero(not_seen)) == 923611,
        uncovered_index_exact=bool(np.array_equal(index[not_seen], source_index)),
        provider_classes_exact=bool(np.array_equal(provider,
            np.where(seen, 1, 2).astype(np.uint8))),
        observed_start_bits_exact=bool(np.array_equal(start[seen].view(np.uint32),
            observed_start[seen].view(np.uint32))),
        observed_ceiling_bits_exact=bool(np.array_equal(ceiling[seen].view(np.uint64),
            observed_ceiling[seen].view(np.uint64))),
        source_start_bits_exact=bool(np.array_equal(start[not_seen].view(np.uint32),
            source_start.view(np.uint32))),
        source_ceiling_bits_exact=bool(np.array_equal(ceiling[not_seen].view(np.uint64),
            source_ceiling.view(np.uint64))),
        all_starts_finite=bool(np.isfinite(start).all()),
        no_original_observation_disagreement=bool(
            observed['counts']['any_start_conflict_cells'] == 0 and
            observed['counts']['any_ceiling_conflict_cells'] == 0))
    assert len(index) == 5280702 and all(checks.values()), checks
    dest = report.parent / 'CARRAND_UNOWNED_PREFIT_ZS_CEIL_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=True, checks=checks,
        inputs=cfg['inputs'], unowned_cells=len(index),
        observed_cells=int(np.count_nonzero(seen)),
        uncovered_source_cells=int(np.count_nonzero(not_seen)),
        unowned_sparse_prefit_values_verified=True,
        complete_full_sheet_state=False, whole_fits_complete=False,
        scope='Independent bit-exact proof of sparse unowned start and ceiling values at required fit-support indices only.'))
    write_new_json(report, dict(passed=True,
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
