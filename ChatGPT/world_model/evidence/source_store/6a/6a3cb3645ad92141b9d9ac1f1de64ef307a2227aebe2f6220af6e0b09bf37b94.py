"""Attribute source/pre-fit mismatches by saved raw-provider and legacy class."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def histogram(values, mask):
    return {str(int(k)): int(v) for k, v in zip(*np.unique(values[mask], return_counts=True))}


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    full = load_json(bound(cfg['inputs']['full_native_control']))
    prefit = load_json(bound(cfg['inputs']['prefit_control']))
    raw = load_json(bound(cfg['inputs']['raw_control']))
    prior = load_json(bound(cfg['inputs']['comparison_control']))
    assert all(x['passed'] for x in (full, prefit, raw, prior))
    with np.load(bound(prefit['payload']), allow_pickle=False) as d:
        index = d['native_index']
        starts = d['prepared_start_m']
        ceilings = d['prepared_ceiling_m']
    with np.load(bound(raw['payload']), allow_pickle=False) as d:
        assert np.array_equal(index, d['native_index'])
        region = d['initial_growth_region']
        provider = d['source_category']
    assert len(index) == prior['support_cells'] == 12379258
    assert np.array_equal(region == 0, provider != 0)
    seen = np.zeros(len(index), bool)
    by_provider = {str(k): dict(cells=0, start_mismatch=0, ceiling_mismatch=0) for k in range(4)}
    start_class = {}
    ceiling_class = {}
    start_total = ceiling_total = 0
    for group in full['groups']:
        control = load_json(bound(group['producer_control']))
        for tile in control['tiles']:
            y0, y1, x0, x1 = tile['bbox']
            lo = int(np.searchsorted(index, y0*8192))
            hi = int(np.searchsorted(index, y1*8192))
            yy, xx = np.divmod(index[lo:hi], 8192)
            j = np.flatnonzero((xx >= x0) & (xx < x1)) + lo
            assert not np.any(seen[j])
            seen[j] = True
            ly, lx = yy[j-lo]-y0, xx[j-lo]-x0
            with np.load(bound(tile['payload']), allow_pickle=False) as d:
                source_start = d['z_start'][ly, lx].astype(np.float32)
                source_ceiling = d['ceiling'][ly, lx]
                classes = d['legacy_cls'][ly, lx]
            ds = np.ascontiguousarray(source_start).view('V4') != np.ascontiguousarray(starts[j]).view('V4')
            dc = np.ascontiguousarray(source_ceiling).view('V8') != np.ascontiguousarray(ceilings[j]).view('V8')
            start_total += int(ds.sum())
            ceiling_total += int(dc.sum())
            for k in range(4):
                m = provider[j] == k
                row = by_provider[str(k)]
                row['cells'] += int(m.sum())
                row['start_mismatch'] += int(np.count_nonzero(ds & m))
                row['ceiling_mismatch'] += int(np.count_nonzero(dc & m))
            for cls, count in histogram(classes, ds).items():
                start_class[cls] = start_class.get(cls, 0) + count
            for cls, count in histogram(classes, dc).items():
                ceiling_class[cls] = ceiling_class.get(cls, 0) + count
    assert np.all(seen) and start_total == prior['start_bit_mismatches']
    assert ceiling_total == prior['ceiling_bit_mismatches']
    assert sum(row['cells'] for row in by_provider.values()) == len(index)
    dest = report.parent / 'CARRAND_FULL_NATIVE_PREFIT_MISMATCH_CLASSIFICATION_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], support_cells=len(index),
                              start_mismatches=start_total, ceiling_mismatches=ceiling_total,
                              by_raw_provider=by_provider,
                              legacy_class_of_start_mismatch=start_class,
                              legacy_class_of_ceiling_mismatch=ceiling_class,
                              source_equals_prepared=False,
                              whole_fits_complete=False,
                              scope='Descriptive grouping of proven mismatches; does not attribute an operator or repair source.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
