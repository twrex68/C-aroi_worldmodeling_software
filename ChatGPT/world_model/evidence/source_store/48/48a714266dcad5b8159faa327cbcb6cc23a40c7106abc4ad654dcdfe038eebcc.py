"""Measure current source departures from original field beyond sparse fit support.

Diagnostic only. Coverage outside saved source exports remains unqualified.
"""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def unequal(a, b):
    assert a.dtype == b.dtype and a.shape == b.shape
    return np.ascontiguousarray(a).view(f'V{a.dtype.itemsize}') != \
           np.ascontiguousarray(b).view(f'V{b.dtype.itemsize}')


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    inventory = load_json(bound(cfg['inputs']['payload_inventory']))
    sparse = load_json(bound(cfg['inputs']['sparse_prefit']))
    sparse_proof = load_json(bound(cfg['inputs']['sparse_prefit_verified']))
    overlap = load_json(bound(cfg['inputs']['overlaps_v4']))
    northern = load_json(bound(cfg['inputs']['northern_source']))
    prior = load_json(bound(cfg['inputs']['prior_census']))
    assert all(x['passed'] for x in
               (inventory, sparse, sparse_proof, overlap, northern, prior))
    assert sparse_proof['complete_sparse_prefit_support_verified']
    assert overlap['mismatch_owner_classes']['zs']['unowned'] == 0
    assert overlap['mismatch_owner_classes']['ceil']['unowned'] == 0
    with np.load(bound(cfg['inputs']['original_field']), allow_pickle=False) as archive:
        base_start = archive['z_start']
        base_ceiling = archive['ceiling'].astype(np.float64)
    shape = tuple(inventory['native_shape'])
    assert base_start.shape == base_ceiling.shape == shape
    assert base_start.dtype == np.float32 and base_ceiling.dtype == np.float64
    with np.load(bound(sparse['payload']), allow_pickle=False) as archive:
        sparse_index = archive['native_index']
    support = np.zeros(shape, bool)
    support.ravel()[sparse_index] = True
    assert int(support.sum()) == 12379258
    covered = np.zeros(shape, bool)
    preparation = dict(covered=0, changed_start=0, changed_ceiling=0,
                       exact_overlap_required=True)
    for record in inventory['regions']:
        matches = [x for x in record['preparation_arrays']
                   if 'zs' in x['members'] and 'ceil' in x['members']]
        assert len(matches) == 1
        with np.load(bound(matches[0]['reference']), allow_pickle=False) as archive:
            box = tuple(int(v) for v in archive['native_bbox'])
            zs, ceil = archive['zs'], archive['ceil']
        sl = np.s_[box[0]:box[1], box[2]:box[3]]
        select = ~support[sl] & ~covered[sl]
        assert select.shape == zs.shape == ceil.shape
        if select.any():
            preparation['covered'] += int(select.sum())
            preparation['changed_start'] += int(np.count_nonzero(
                unequal(zs[select], base_start[sl][select])))
            preparation['changed_ceiling'] += int(np.count_nonzero(
                unequal(ceil[select], base_ceiling[sl][select])))
            covered[sl] |= select
    assert preparation == prior['preparation']
    source_halo = dict(covered=0, changed_start=0, changed_ceiling=0,
                       source_archives=0)
    for record in inventory['regions']:
        source_arrays = [entry for entry in record['source_arrays']
                         if 'z_start' in entry['members'] and
                         'ceiling' in entry['members']]
        if not source_arrays:
            continue
        assert len(source_arrays) == 1
        with np.load(bound(source_arrays[0]['reference']), allow_pickle=False) as archive:
            box = tuple(int(v) for v in archive['native_bbox'])
            source_start = archive['z_start']
            assert source_start.dtype in (np.dtype('float32'), np.dtype('float64'))
            zs = source_start.astype(np.float32)
            ceil = archive['ceiling'].astype(np.float64)
        sl = np.s_[box[0]:box[1], box[2]:box[3]]
        assert zs.shape == ceil.shape == support[sl].shape
        select = ~support[sl] & ~covered[sl]
        source_halo['source_archives'] += 1
        if select.any():
            source_halo['covered'] += int(select.sum())
            source_halo['changed_start'] += int(np.count_nonzero(
                unequal(zs[select], base_start[sl][select])))
            source_halo['changed_ceiling'] += int(np.count_nonzero(
                unequal(ceil[select], base_ceiling[sl][select])))
            covered[sl] |= select
    background = dict(covered=0, changed_start=0, changed_ceiling=0, tiles=0)
    for tile in northern['background_tiles']:
        with np.load(bound(tile['payload']), allow_pickle=False) as archive:
            index = archive['native_index']
            zs = archive['z_start']
            ceil = archive['ceiling'].astype(np.float64)
        assert len(index) == len(zs) == len(ceil) == tile['cells']
        assert index.dtype == np.int64 and zs.dtype == np.float32
        tile_box = tuple(tile['bbox'])
        ty, tx = np.divmod(index, shape[1])
        assert np.all((ty >= tile_box[0]) & (ty < tile_box[1]) &
                      (tx >= tile_box[2]) & (tx < tile_box[3]))
        choose = ~support.ravel()[index] & ~covered.ravel()[index]
        selected = index[choose]
        background['covered'] += len(selected)
        background['tiles'] += 1
        if len(selected):
            background['changed_start'] += int(np.count_nonzero(
                unequal(zs[choose], base_start.ravel()[selected])))
            background['changed_ceiling'] += int(np.count_nonzero(
                unequal(ceil[choose], base_ceiling.ravel()[selected])))
            covered.ravel()[selected] = True
    crop = tuple(northern['native_bbox'])
    crop_slice = np.s_[crop[0]:crop[1], crop[2]:crop[3]]
    unknown_in_crop = int(np.count_nonzero(~support[crop_slice] & ~covered[crop_slice]))
    outside_sparse = int((~support).sum())
    still_uncovered = outside_sparse - int(covered.sum())
    assert preparation['covered'] + source_halo['covered'] + background['covered'] == int(covered.sum())
    dest = report.parent / 'CARRAND_OUTSIDE_SPARSE_SOURCE_v4.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
        native_shape=shape, sparse_support_cells=int(support.sum()),
        outside_sparse_cells=outside_sparse,
        preparation=preparation, source_halo=source_halo,
        northern_background=background,
        outside_sparse_uncovered_cells=still_uncovered,
        outside_sparse_uncovered_within_northern_crop=unknown_in_crop,
        complete_full_sheet_state=False, whole_fits_complete=False,
        scope='Numeric census of saved preparation/background coverage and differences from original uplift field outside sparse fit support; no adoption of unexported cells.'))
    write_new_json(report, dict(passed=True,
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
