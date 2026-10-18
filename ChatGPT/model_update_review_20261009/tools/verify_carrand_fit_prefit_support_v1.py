"""Independently prove the sparse pre-fit merge against both saved sources."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    candidate = load_json(bound(cfg['inputs']['candidate']))
    owned = load_json(bound(cfg['inputs']['owned_prefit']))
    unowned = load_json(bound(cfg['inputs']['unowned_prefit']))
    raw = load_json(bound(cfg['inputs']['raw_support']))
    assert all(x['passed'] for x in (candidate, owned, unowned, raw))
    assert candidate['inputs']['owned_prefit'] == cfg['inputs']['owned_prefit']
    assert candidate['inputs']['unowned_prefit'] == cfg['inputs']['unowned_prefit']
    with np.load(bound(candidate['payload']), allow_pickle=False) as archive:
        index = archive['native_index']
        start = archive['prepared_start_m']
        ceiling = archive['prepared_ceiling_m']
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
        region = archive['initial_growth_region']
    op, up = np.searchsorted(index, oi), np.searchsorted(index, ui)
    assert len(index) == 12379258 and len(oi) == 7098556 and len(ui) == 5280702
    checks = dict(raw_index_exact=bool(np.array_equal(index, ri)),
        sorted_unique=bool(np.all(np.diff(index) > 0)),
        owned_positions_exact=bool(np.all(op < len(index)) and
            np.array_equal(index[op], oi) and np.all(region[op] != 0)),
        unowned_positions_exact=bool(np.all(up < len(index)) and
            np.array_equal(index[up], ui) and np.all(region[up] == 0)),
        disjoint_complete_union=bool(len(index) == len(oi) + len(ui)),
        source_dtypes_exact=bool(index.dtype == np.int64 and start.dtype == np.float32
            and ceiling.dtype == np.float64),
        owned_starts_bits_exact=bool(np.array_equal(start[op].view(np.uint32),
            os.view(np.uint32))),
        owned_ceilings_bits_exact=bool(np.array_equal(ceiling[op].view(np.uint64),
            oc.view(np.uint64))),
        unowned_starts_bits_exact=bool(np.array_equal(start[up].view(np.uint32),
            us.view(np.uint32))),
        unowned_ceilings_bits_exact=bool(np.array_equal(ceiling[up].view(np.uint64),
            uc.view(np.uint64))),
        all_starts_finite=bool(np.isfinite(start).all()))
    assert all(checks.values()), checks
    dest = report.parent / 'CARRAND_FIT_PREFIT_SUPPORT_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
        checks=checks, support_cells=len(index), owned_cells=len(oi),
        unowned_cells=len(ui), complete_sparse_prefit_support_verified=True,
        complete_full_sheet_state=False, whole_fits_complete=False,
        scope='Independent exact union and bit-level value proof on sparse fit support; no full native field or fitting admission.'))
    write_new_json(report, dict(passed=True,
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
