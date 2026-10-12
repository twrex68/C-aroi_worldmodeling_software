"""Independent complete-component oracle for regional lone-mountain targets."""
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays


def worker(report, profile):
    cfg = load_json(profile)
    for key, ref in cfg['inputs'].items():
        assert file_identity(ROOT / ref['path'])['sha256'] == ref['sha256'], key
    candidate = read(cfg['inputs']['candidate'])
    got = arrays(candidate['payload'])
    raw = read(cfg['inputs']['raw_stamps'])
    stamps = arrays(raw['stamps']['lone']['payload'])
    prior = arrays(read(cfg['inputs']['fjord_targets'])['payload'])['target_peak_m']
    reference = np.load(ROOT / cfg['inputs']['reference']['path'], mmap_mode='r', allow_pickle=False)
    h, w = raw['native_shape']
    parts = [arrays(read(cfg['inputs'][key])['payload']) for key in []]
    indices, peaks, groups = [], [], []
    for key in cfg['numeric_parts']:
        control = read(cfg['inputs'][key])
        ref = control['payload']
        assert file_identity(ROOT / ref['path'])['sha256'] == ref['sha256']
        with np.load(ROOT / ref['path'], allow_pickle=False) as saved:
            indices.append(saved['native_index'])
            peaks.append(saved['upl_peak'])
            groups.append(saved['region_id'])
    ri, rp, rg = map(np.concatenate, (indices, peaks, groups))
    del indices, peaks, groups, parts
    assert len(ri) == 1903615 and np.all(ri[1:] > ri[:-1])
    expected = dict(component_id=np.arange(1, 253, dtype=np.int32), prior_target_m=prior.copy(),
                    target_m=prior.copy(), regional_ring_cells=np.zeros(252, np.int32),
                    ring_peak_p90_m=np.full(252, np.nan), reference_edge_median_m=np.full(252, np.nan),
                    reference_relief_m=np.full(252, np.nan), dominant_region_id=np.zeros(252, np.int16))
    labels = stamps['stamp_label']
    complete_cells = 0
    raised = []
    for record in raw['stamps']['lone']['components']['records']:
        component = record['label']
        k = component - 1
        native = stamps['native_index'][labels == component]
        yy, xx = np.divmod(native, w)
        # Reconstruct the bounds from the actual complete membership, not producer bboxes.
        y0, y1 = max(0, int(yy.min())-5), min(h, int(yy.max())+6)
        x0, x1 = max(0, int(xx.min())-5), min(w, int(xx.max())+6)
        mask = np.zeros((y1-y0, x1-x0), bool)
        mask[yy-y0, xx-x0] = True
        complete_cells += int(mask.sum())
        lo, hi = np.searchsorted(ri, (y0*w, y1*w))
        qy, qx = np.divmod(ri[lo:hi], w)
        selected = (qx >= x0) & (qx < x1)
        qy, qx = qy[selected]-y0, qx[selected]-x0
        # A seven-cell square maximum filter independently constructs the three-step ring.
        ring = ndimage.maximum_filter(mask, size=7, mode='constant', cval=0) & ~mask
        on_ring = ring[qy, qx]
        n = int(on_ring.sum())
        expected['regional_ring_cells'][k] = n
        if not n:
            continue
        vals = rp[lo:hi][selected][on_ring]
        p90 = float(np.percentile(vals, 90))
        padded = np.pad(mask, 1, constant_values=False)
        interior = (padded[:-2, 1:-1] & padded[2:, 1:-1]
                    & padded[1:-1, :-2] & padded[1:-1, 2:])
        edge = mask & ~interior
        ref = reference[y0:y1, x0:x1]
        median = float(np.median(ref[edge]))
        relief = max(float(reference[yy, xx].max())-median, 0.0)
        expected['ring_peak_p90_m'][k] = p90
        expected['reference_edge_median_m'][k] = median
        expected['reference_relief_m'][k] = relief
        expected['dominant_region_id'][k] = np.bincount(rg[lo:hi][selected][on_ring]).argmax()
        if float(prior[k]) < p90+100.0:
            expected['target_m'][k] = p90+max(relief, 100.0)
            raised.append(component)
    checks = dict(all_original_component_cells_examined=complete_cells == len(labels),
                  original_prominence_constant=candidate['minimum_prominence_m'] == 100.0,
                  every_target_finite=bool(np.isfinite(got['target_m']).all()))
    errors = {}
    for key, value in expected.items():
        checks[key+'_exact'] = np.array_equal(value, got[key], equal_nan=True)
        valid = np.isfinite(value)
        errors[key] = float(np.max(np.abs(value[valid].astype(np.float64)-got[key][valid]), initial=0.0))
    checks['raised_component_list_exact'] = raised == candidate['raised_components']
    checks['raised_cell_total_exact'] = int(np.isin(labels, raised).sum()) == candidate['raised_cells']
    checks['all_contact_components_retained'] = int((expected['regional_ring_cells'] > 0).sum()) == candidate['contact_components']
    assert all(checks.values()), checks
    dest = report.parent / 'CARRAND_REGIONAL_LONE_TARGETS_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=True, checks=checks, inputs=cfg['inputs'], maximum_absolute_errors=errors,
                             components=252, examined_cells=complete_cells, raised_components=raised,
                             raised_cells=candidate['raised_cells'], contact_components=candidate['contact_components'],
                             method='Complete original membership; independent five-cell bounding context, seven-cell maximum-filter ring, explicit four-neighbour edge, original reference heights and independently written target equation. No producer target helper or AST rule reused.'))
    write_new_json(report, dict(passed=True, checks=checks, control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
