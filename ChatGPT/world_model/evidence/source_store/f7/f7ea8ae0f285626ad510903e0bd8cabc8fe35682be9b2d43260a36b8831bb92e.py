"""Independent exact value and membership proof for sparse whole-fit raw support."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    candidate = load_json(bound(cfg['inputs']['candidate']))
    owned = load_json(bound(cfg['inputs']['owned_raw']))
    unowned = load_json(bound(cfg['inputs']['unowned_raw']))
    inventory = load_json(bound(cfg['inputs']['postfit_context']))
    assert candidate['passed'] and candidate['complete_sparse_raw_fit_support']
    assert candidate['inputs']['owned_raw'] == cfg['inputs']['owned_raw']
    assert candidate['inputs']['unowned_raw'] == cfg['inputs']['unowned_raw']
    assert candidate['inputs']['postfit_context'] == cfg['inputs']['postfit_context']
    with np.load(bound(candidate['payload']), allow_pickle=False) as archive:
        index = archive['native_index']
        height = archive['raw_height_m']
        region = archive['initial_growth_region']
        category = archive['source_category']
    with np.load(bound(owned['payload']), allow_pickle=False) as archive:
        oi = archive['native_index']
        ov = archive['raw_native_m']
        og = archive['initial_growth_region']
    with np.load(bound(unowned['payload']), allow_pickle=False) as archive:
        ui = archive['native_index']
        uv = archive['raw_height_m']
        uc = archive['source_category']
    assert len(index) == len(height) == len(region) == len(category) == 12379258
    assert np.all(np.diff(index) > 0) and np.isfinite(height).all()
    op = np.searchsorted(index, oi)
    up = np.searchsorted(index, ui)
    assert np.all(op < len(index)) and np.all(up < len(index))
    with np.load(bound(inventory['payload']), allow_pickle=False) as archive:
        owners = archive['owners']
        original_owned = np.flatnonzero(owners)
    checks = dict(exact_original_owner_index=bool(np.array_equal(original_owned, oi)),
        all_owned_present=bool(np.array_equal(index[op], oi)),
        all_unowned_present=bool(np.array_equal(index[up], ui)),
        no_extra_sparse_cells=len(index) == len(oi) + len(ui),
        owned_raw_bits=bool(np.array_equal(height[op].view(np.uint32), ov.view(np.uint32))),
        unowned_raw_bits=bool(np.array_equal(height[up].view(np.uint32), uv.view(np.uint32))),
        owned_region_exact=bool(np.array_equal(region[op], og)
            and np.array_equal(region[op], owners.ravel()[oi])),
        unowned_region_zero=bool(np.count_nonzero(region[up]) == 0),
        source_categories_exact=bool(np.count_nonzero(category[op]) == 0
            and np.array_equal(category[up], uc)),
        all_values_finite_float32=bool(height.dtype == np.float32
            and np.isfinite(height).all()))
    dest = report.parent / 'CARRAND_FIT_RAW_SUPPORT_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks=checks,
        inputs=cfg['inputs'], support_cells=len(index), owned_cells=len(oi),
        unowned_cells=len(ui), complete_sparse_raw_fit_support=all(checks.values()),
        complete_full_sheet_state=False, whole_fits_complete=False,
        scope='Independent exact native-index, owner, category and float32-bit check of sparse raw fit support. No whole-sheet fitting or terrain adoption.'))
    write_new_json(report, dict(passed=all(checks.values()),
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
