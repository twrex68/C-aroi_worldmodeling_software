"""Assemble pre-fit starts and ceilings at every required unowned index."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    observed = load_json(bound(cfg['inputs']['unowned_heights']))
    observed_proof = load_json(bound(cfg['inputs']['unowned_heights_verified']))
    uncovered = load_json(bound(cfg['inputs']['uncovered_postsaddle']))
    uncovered_proof = load_json(bound(cfg['inputs']['uncovered_postsaddle_verified']))
    raw = load_json(bound(cfg['inputs']['unowned_raw']))
    raw_proof = load_json(bound(cfg['inputs']['unowned_raw_verified']))
    assert all(x['passed'] for x in
               (observed, observed_proof, uncovered, uncovered_proof, raw, raw_proof))
    assert observed['counts']['any_start_conflict_cells'] == 0
    assert observed['counts']['any_ceiling_conflict_cells'] == 0
    assert observed['counts']['required_unowned_cells'] == 5280702
    assert uncovered['counts']['source_coordinates'] == 923611
    assert raw['unowned_raw_complete'] and raw_proof['unowned_raw_complete']
    with np.load(bound(observed['payload']), allow_pickle=False) as archive:
        index = archive['native_index']
        count = archive['observation_count']
        start = archive['observed_start_m']
        ceiling = archive['observed_ceiling_m']
    with np.load(bound(raw['payload']), allow_pickle=False) as archive:
        raw_index = archive['native_index']
    assert np.array_equal(index, raw_index) and len(index) == 5280702
    assert start.dtype == np.float32 and ceiling.dtype == np.float64
    assert int(np.count_nonzero(count)) == 4357091
    missing = count == 0
    assert int(np.count_nonzero(missing)) == 923611
    with np.load(bound(uncovered['payload']), allow_pickle=False) as archive:
        source_index = archive['native_index']
        source_start = archive['z_start']
        source_ceiling = archive['ceiling']
    assert source_index.dtype == np.int64
    assert source_start.dtype == np.float32 and source_ceiling.dtype == np.float64
    assert np.array_equal(index[missing], source_index)
    start[missing] = source_start
    ceiling[missing] = source_ceiling
    assert np.isfinite(start).all()
    provider = np.where(missing, 2, 1).astype(np.uint8)
    payload = report.parent / 'CARRAND_UNOWNED_PREFIT_ZS_CEIL_v1.npz'
    with payload.open('xb') as output:
        np.savez_compressed(output, native_index=index,
                            prepared_start_m=start, prepared_ceiling_m=ceiling,
                            provider_class=provider)
    assert payload.stat().st_size < 190*1048576
    dest = report.parent / 'CARRAND_UNOWNED_PREFIT_ZS_CEIL_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
        unowned_cells=len(index), observed_cells=int(np.count_nonzero(~missing)),
        uncovered_source_cells=int(np.count_nonzero(missing)),
        finite_start_cells=int(np.isfinite(start).sum()),
        finite_ceiling_cells=int(np.isfinite(ceiling).sum()),
        payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
        unowned_sparse_prefit_values_assembled=True,
        independently_verified=False, complete_full_sheet_state=False,
        whole_fits_complete=False,
        scope='Observed or original post-saddle source start/ceiling values at required unowned fit-support indices only.'))
    write_new_json(report, dict(passed=True,
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
