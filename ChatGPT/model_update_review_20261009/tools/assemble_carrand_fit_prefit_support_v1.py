"""Merge verified owned/unowned pre-fit starts and ceilings on raw support."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    owned = load_json(bound(cfg['inputs']['owned_prefit']))
    owned_proof = load_json(bound(cfg['inputs']['owned_prefit_verified']))
    unowned = load_json(bound(cfg['inputs']['unowned_prefit']))
    unowned_proof = load_json(bound(cfg['inputs']['unowned_prefit_verified']))
    raw = load_json(bound(cfg['inputs']['raw_support']))
    raw_proof = load_json(bound(cfg['inputs']['raw_support_verified']))
    assert all(x['passed'] for x in
               (owned, owned_proof, unowned, unowned_proof, raw, raw_proof))
    assert owned_proof['owner_prefit_zs_ceil_verified']
    assert unowned_proof['unowned_sparse_prefit_values_verified']
    assert raw['complete_sparse_raw_fit_support']
    with np.load(bound(owned['payload']), allow_pickle=False) as archive:
        oi = archive['native_index']
        os = archive['prepared_start_m']
        oc = archive['prepared_ceiling_m']
    with np.load(bound(unowned['payload']), allow_pickle=False) as archive:
        ui = archive['native_index']
        us = archive['prepared_start_m']
        uc = archive['prepared_ceiling_m']
    with np.load(bound(raw['payload']), allow_pickle=False) as archive:
        ri = archive['native_index']
        rv = archive['raw_height_m']
        rr = archive['initial_growth_region']
    assert len(oi) == 7098556 and len(ui) == 5280702
    assert oi.dtype == ui.dtype == ri.dtype == np.int64
    assert os.dtype == us.dtype == rv.dtype == np.float32
    assert oc.dtype == uc.dtype == np.float64
    index = np.concatenate((oi, ui))
    start = np.concatenate((os, us))
    ceiling = np.concatenate((oc, uc))
    order = np.argsort(index, kind='stable')
    index, start, ceiling = index[order], start[order], ceiling[order]
    assert np.array_equal(index, ri) and len(index) == 12379258
    assert np.isfinite(start).all()
    assert int(np.count_nonzero(rr)) == len(oi)
    same_raw_start = int(np.count_nonzero(rv.view(np.uint32) == start.view(np.uint32)))
    payload = report.parent / 'CARRAND_FIT_PREFIT_SUPPORT_v1.npz'
    with payload.open('xb') as output:
        np.savez_compressed(output, native_index=index,
                            prepared_start_m=start, prepared_ceiling_m=ceiling)
    assert payload.stat().st_size < 220*1048576
    dest = report.parent / 'CARRAND_FIT_PREFIT_SUPPORT_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
        support_cells=len(index), owned_cells=len(oi), unowned_cells=len(ui),
        finite_start_cells=int(np.isfinite(start).sum()),
        finite_ceiling_cells=int(np.isfinite(ceiling).sum()),
        raw_start_same_bits_cells=same_raw_start,
        raw_start_different_bits_cells=len(index)-same_raw_start,
        payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
        complete_sparse_prefit_support=True, independently_verified=False,
        complete_full_sheet_state=False, whole_fits_complete=False,
        scope='Merged source start/ceiling on sparse raw fit support only. Differences between raw growth and start are expected; full-sheet fields and whole fits remain open.'))
    write_new_json(report, dict(passed=True,
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
