"""Compare one saved native source tile with exact sparse pre-fit/raw operands.

Diagnostic only: these operands belong to distinct moments of the original
driver, so differences are reported and never automatically reconciled.
"""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def comparison(a, b):
    assert a.shape == b.shape and a.dtype == b.dtype
    aa = np.ascontiguousarray(a)
    bb = np.ascontiguousarray(b)
    neq = aa.view(f'V{aa.dtype.itemsize}') != bb.view(f'V{bb.dtype.itemsize}')
    finite = np.isfinite(aa) & np.isfinite(bb)
    return dict(dtype=str(aa.dtype), cells=len(aa), differing_bits=int(neq.sum()),
                finite_pairs=int(finite.sum()),
                max_abs_finite_difference_m=(float(np.max(np.abs(aa[finite].astype(np.float64) -
                                                        bb[finite].astype(np.float64))))
                                             if np.any(finite) else None))


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    raw_control = load_json(bound(cfg['inputs']['raw_control']))
    prefit_control = load_json(bound(cfg['inputs']['prefit_control']))
    full_control = load_json(bound(cfg['inputs']['full_native_control']))
    assert all(x['passed'] for x in (raw_control, prefit_control, full_control))
    assert full_control['full_native_source_tiles_complete']
    assert raw_control['support_cells'] == prefit_control['support_cells'] == 12379258
    tile = bound(cfg['inputs']['tile'])
    with np.load(tile, allow_pickle=False) as data:
        box = [int(x) for x in data['native_bbox']]
        source_start = data['z_start'].copy()
        source_ceiling = data['ceiling'].copy()
    assert box == [2048, 2304, 2560, 2688]
    h, w = source_start.shape
    assert (h, w) == (256, 128)
    with np.load(bound(raw_control['payload']), allow_pickle=False) as data:
        raw_index = data['native_index']
        raw_values = data['raw_height_m']
    with np.load(bound(prefit_control['payload']), allow_pickle=False) as data:
        prefit_index = data['native_index']
        prepared_start = data['prepared_start_m']
        prepared_ceiling = data['prepared_ceiling_m']
    assert np.array_equal(raw_index, prefit_index)
    assert raw_values.dtype == prepared_start.dtype == source_start.dtype == np.float32
    assert prepared_ceiling.dtype == source_ceiling.dtype == np.float64
    y, x = np.divmod(raw_index, 8192)
    member = (y >= box[0]) & (y < box[1]) & (x >= box[2]) & (x < box[3])
    j = np.flatnonzero(member)
    yy, xx = y[j]-box[0], x[j]-box[2]
    assert len(j) > 0 and np.all((yy >= 0) & (yy < h) & (xx >= 0) & (xx < w))
    rows = dict(source_start_vs_prepared_start=comparison(source_start[yy, xx], prepared_start[j]),
                source_ceiling_vs_prepared_ceiling=comparison(source_ceiling[yy, xx], prepared_ceiling[j]),
                prepared_start_vs_grown_raw=comparison(prepared_start[j], raw_values[j]))
    dest = report.parent / 'CARRAND_NATIVE_PREFIT_OVERLAY_DIAGNOSTIC_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], tile_bbox=box,
                              tile_cells=h*w, sparse_support_cells=len(j), comparisons=rows,
                              full_native_source_tiles_complete=True,
                              grown_raw_overlaid=False, whole_fits_complete=False,
                              scope='One current-carry tile against sparse prepared and grown operands; diagnostic only.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
