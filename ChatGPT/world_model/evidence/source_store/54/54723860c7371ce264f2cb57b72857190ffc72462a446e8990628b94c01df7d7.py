"""Check prepared sparse fit operands against every saved source tile.

Read-only diagnostic. Source starts take the original driver float32 cast;
ceilings remain float64. No raw or terrain array is modified.
"""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def mismatch(a, b):
    assert a.shape == b.shape and a.dtype == b.dtype
    unequal = np.ascontiguousarray(a).view(f'V{a.dtype.itemsize}') != np.ascontiguousarray(b).view(f'V{b.dtype.itemsize}')
    both = unequal & np.isfinite(a) & np.isfinite(b)
    largest = float(np.max(np.abs(a[both].astype(np.float64)-b[both].astype(np.float64)))) if np.any(both) else 0.0
    return int(unequal.sum()), largest


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    full = load_json(bound(cfg['inputs']['full_native_control']))
    prefit = load_json(bound(cfg['inputs']['prefit_control']))
    raw = load_json(bound(cfg['inputs']['raw_control']))
    assert full['passed'] and full['full_native_source_tiles_complete']
    assert prefit['passed'] and raw['passed']
    with np.load(bound(prefit['payload']), allow_pickle=False) as d:
        index = d['native_index']
        starts = d['prepared_start_m']
        ceilings = d['prepared_ceiling_m']
    with np.load(bound(raw['payload']), allow_pickle=False) as d:
        raw_index = d['native_index']
    assert np.array_equal(index, raw_index) and len(index) == 12379258
    assert index.dtype == np.int64 and starts.dtype == np.float32 and ceilings.dtype == np.float64
    assert np.all(np.diff(index) > 0)
    seen = np.zeros(len(index), bool)
    start_different = ceiling_different = count = tile_count = 0
    start_max = ceiling_max = 0.0
    differing_tiles = []
    for group in full['groups']:
        control = load_json(bound(group['producer_control']))
        assert control['passed'] and len(control['tiles']) == 8
        for tile in control['tiles']:
            y0, y1, x0, x1 = tile['bbox']
            lo = int(np.searchsorted(index, y0*8192, side='left'))
            hi = int(np.searchsorted(index, y1*8192, side='left'))
            yy, xx = np.divmod(index[lo:hi], 8192)
            jj = np.flatnonzero((xx >= x0) & (xx < x1)) + lo
            assert not np.any(seen[jj])
            seen[jj] = True
            with np.load(bound(tile['payload']), allow_pickle=False) as d:
                assert [int(v) for v in d['native_bbox']] == tile['bbox']
                z = d['z_start']
                c = d['ceiling']
                assert z.dtype == c.dtype == np.float64
                assert z.shape == c.shape == (y1-y0, x1-x0)
                sz = z[yy[jj-lo]-y0, xx[jj-lo]-x0].astype(np.float32)
                sc = c[yy[jj-lo]-y0, xx[jj-lo]-x0]
            ds, ms = mismatch(sz, starts[jj])
            dc, mc = mismatch(sc, ceilings[jj])
            count += len(jj)
            tile_count += 1
            start_different += ds
            ceiling_different += dc
            start_max = max(start_max, ms)
            ceiling_max = max(ceiling_max, mc)
            if ds or dc:
                differing_tiles.append(dict(tile_id=tile['tile_id'], support_cells=len(jj),
                                            start_different=ds, ceiling_different=dc,
                                            start_max_abs_m=ms, ceiling_max_abs_m=mc))
    assert count == len(index) and np.all(seen) and tile_count == 1920
    dest = report.parent / 'CARRAND_FULL_NATIVE_PREFIT_SUPPORT_COMPARISON_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
                              tiles=tile_count, support_cells=count,
                              start_bit_mismatches=start_different,
                              ceiling_bit_mismatches=ceiling_different,
                              start_max_abs_finite_m=start_max,
                              ceiling_max_abs_finite_m=ceiling_max,
                              differing_tiles=differing_tiles,
                              exact_sparse_source_prefit=(start_different == 0 and ceiling_different == 0),
                              grown_raw_overlaid=False, whole_fits_complete=False,
                              scope='Full-native read-only sparse source/pre-fit comparison; no terrain fit or hydrology.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
