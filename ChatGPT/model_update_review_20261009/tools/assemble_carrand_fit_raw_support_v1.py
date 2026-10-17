"""Merge verified owned and unowned raw cells for the original whole-fit support.

Requires the four terminal native returns and independently verified owned
assembly. This is a sparse raw input, not a whole-sheet fit or finished terrain.
"""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    owned = load_json(bound(cfg['inputs']['owned_raw']))
    owned_proof = load_json(bound(cfg['inputs']['owned_raw_verified']))
    unowned = load_json(bound(cfg['inputs']['unowned_raw']))
    unowned_proof = load_json(bound(cfg['inputs']['unowned_raw_verified']))
    inventory = load_json(bound(cfg['inputs']['postfit_context']))
    assert all(x['passed'] for x in (owned, owned_proof, unowned, unowned_proof, inventory))
    assert owned['raw_owned_assembly_complete'] and owned_proof['raw_owned_assembly_verified']
    assert owned_proof['inputs']['candidate'] == cfg['inputs']['owned_raw']
    assert unowned['unowned_raw_complete'] and unowned_proof['unowned_raw_complete']
    assert unowned_proof['inputs']['candidate'] == cfg['inputs']['unowned_raw']
    assert not owned['whole_fits_complete'] and not unowned['whole_fits_complete']
    with np.load(bound(owned['payload']), allow_pickle=False) as archive:
        oi = archive['native_index']
        ov = archive['raw_native_m']
        og = archive['initial_growth_region']
    with np.load(bound(unowned['payload']), allow_pickle=False) as archive:
        ui = archive['native_index']
        uv = archive['raw_height_m']
        uc = archive['source_category']
    assert len(oi) == 7098556 and len(ui) == 5280702
    assert oi.dtype == ui.dtype == np.int64 and ov.dtype == uv.dtype == np.float32
    assert og.dtype == np.int16 and uc.dtype == np.uint8
    assert np.all(np.diff(oi) > 0) and np.all(np.diff(ui) > 0)
    assert np.isfinite(ov).all() and np.isfinite(uv).all()
    with np.load(bound(inventory['payload']), allow_pickle=False) as archive:
        owner_grid = archive['owners']
        original_owned = np.flatnonzero(owner_grid)
        assert np.array_equal(original_owned, oi)
        assert not np.any(owner_grid.ravel()[ui])
        assert np.array_equal(owner_grid.ravel()[oi], og)
    count = len(oi) + len(ui)
    assert count == 12379258 and count*15 < 210*1048576
    index = np.concatenate((oi, ui))
    values = np.concatenate((ov, uv))
    region = np.concatenate((og, np.zeros(len(ui), np.int16)))
    source = np.concatenate((np.zeros(len(oi), np.uint8), uc))
    order = np.argsort(index, kind='stable')
    index, values, region, source = (array[order] for array in (index, values, region, source))
    checks = dict(all_owned_exact_original_locations=True,
        all_unowned_outside_original_owners=True,
        exact_disjoint_union=bool(np.all(np.diff(index) > 0)),
        exact_owner_region=bool(np.count_nonzero(region) == len(oi)),
        exact_source_category=bool(np.array_equal(np.bincount(source, minlength=4),
                                                  [len(oi), 4271834, 504803, 504065])),
        finite_float32_values=bool(values.dtype == np.float32 and np.isfinite(values).all()))
    assert all(checks.values()), checks
    payload = report.parent / 'CARRAND_FIT_RAW_SUPPORT_v1.npz'
    with payload.open('xb') as output:
        np.savez_compressed(output, native_index=index, raw_height_m=values,
                            initial_growth_region=region, source_category=source)
    assert payload.stat().st_size < 220*1048576
    dest = report.parent / 'CARRAND_FIT_RAW_SUPPORT_v1.json'
    write_new_json(dest, dict(passed=True, checks=checks, inputs=cfg['inputs'],
        native_shape=inventory['native_shape'], owned_cells=len(oi),
        unowned_cells=len(ui), support_cells=count,
        payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
        independently_verified=False, complete_sparse_raw_fit_support=True,
        complete_full_sheet_state=False, whole_fits_complete=False,
        scope='Verified-source sparse raw fit support only. Global source fields, exact ordered whole fit, final terrain and hydrology remain separate.'))
    write_new_json(report, dict(passed=True,
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
