"""Diagnostic v2: apply the driver's source casts before sparse comparison."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from diagnose_carrand_native_prefit_overlay_v1 import comparison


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
    with np.load(bound(cfg['inputs']['tile']), allow_pickle=False) as data:
        box = [int(x) for x in data['native_bbox']]
        source_start = data['z_start'].copy()
        source_ceiling = data['ceiling'].copy()
    assert box == [2048, 2304, 2560, 2688]
    assert source_start.shape == source_ceiling.shape == (256, 128)
    with np.load(bound(raw_control['payload']), allow_pickle=False) as data:
        raw_index = data['native_index']
        raw_values = data['raw_height_m']
    with np.load(bound(prefit_control['payload']), allow_pickle=False) as data:
        prefit_index = data['native_index']
        prepared_start = data['prepared_start_m']
        prepared_ceiling = data['prepared_ceiling_m']
    assert np.array_equal(raw_index, prefit_index)
    assert raw_values.dtype == prepared_start.dtype == np.float32
    assert prepared_ceiling.dtype == np.float64
    y, x = np.divmod(raw_index, 8192)
    j = np.flatnonzero((y >= box[0]) & (y < box[1]) & (x >= box[2]) & (x < box[3]))
    yy, xx = y[j]-box[0], x[j]-box[2]
    assert len(j) > 0
    rows = dict(source_start_cast_float32_vs_prepared_start=
                    comparison(source_start[yy, xx].astype(np.float32), prepared_start[j]),
                source_ceiling_cast_float64_vs_prepared_ceiling=
                    comparison(source_ceiling[yy, xx].astype(np.float64), prepared_ceiling[j]),
                prepared_start_vs_grown_raw=comparison(prepared_start[j], raw_values[j]))
    dest = report.parent / 'CARRAND_NATIVE_PREFIT_OVERLAY_DIAGNOSTIC_v2.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], tile_bbox=box,
                              tile_cells=source_start.size, sparse_support_cells=len(j),
                              native_source_dtypes=dict(start=str(source_start.dtype),
                                                        ceiling=str(source_ceiling.dtype)),
                              driver_load_casts=dict(start='float32', ceiling='float64'),
                              comparisons=rows, full_native_source_tiles_complete=True,
                              grown_raw_overlaid=False, whole_fits_complete=False,
                              scope='One cast-aware current-carry tile against sparse prepared and grown operands; diagnostic only.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
