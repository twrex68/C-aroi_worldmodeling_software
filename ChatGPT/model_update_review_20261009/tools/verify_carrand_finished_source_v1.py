"""Verify final source cores with larger context and separable filters."""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_prefix_reader_v1 import PrefixReader


def gaussian(field, sigma):
    return ndi.gaussian_filter1d(ndi.gaussian_filter1d(field, sigma, axis=0), sigma, axis=1)


def worker(report, profile):
    cfg = load_json(profile)
    for key, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    doc = read(cfg['inputs']['candidate']); reader = PrefixReader(read(cfg['inputs']['binding']))
    h, w = reader.shape; dy, dx = cfg['dy_km'], cfg['dx_km']; px = (dy+dx)/2
    checks = {}; records = []
    for row in doc['windows']:
        got = arrays(row['payload']); b = row['bbox']; halo = row['halo_native_cells']+13
        c = [max(0, b[0]-halo), min(h, b[1]+halo), max(0, b[2]-halo), min(w, b[3]+halo)]
        yy, xx = np.mgrid[c[0]:c[1], c[2]:c[3]]; shape = yy.shape
        f = {k: v.reshape(shape) for k, v in reader.query((yy*w+xx).ravel()).items()}
        core = (slice(b[0]-c[0], b[1]-c[0]), slice(b[2]-c[2], b[3]-c[2]))
        cls = f['cls']; use = ~f['protect'] & (cls != 4) & (cls != 5) & (cls != 6) & (f['upl_type'] == 0)
        for key in ('acc_crit_km2', 'd_mult', 'k_mult', 'z_start'):
            before = f[key].copy(); smooth = gaussian(before.astype(np.float64), 12./px)
            f[key][use] = smooth[use]
            assert np.array_equal(f[key][~use], before[~use])
        stamp = (cls == 4) | (cls == 5)
        source = (f['upl_type'] > 0) & ~stamp & (f['lake_id'] == 0) & (cls > 2)
        selected = np.zeros(shape, bool); selected[core] = stamp[core]
        nominal = np.zeros(shape, np.float64); applied = np.zeros(shape, np.float64)
        needed = np.zeros(shape, bool); clearance = None
        if source.any() and selected.any():
            distance, donors = ndi.distance_transform_edt(np.logical_not(source), sampling=[dy, dx], return_indices=True)
            near = selected & (distance <= 10)
            needed = ndi.binary_dilation(near, structure=np.ones((21, 21), bool))
            omitted = np.full(shape, np.inf)
            for candidate in ((yy-c[0]+1)*dy if c[0] else omitted, (c[1]-yy)*dy if c[1] < h else omitted,
                              (xx-c[2]+1)*dx if c[2] else omitted, (c[3]-xx)*dx if c[3] < w else omitted):
                omitted = np.minimum(omitted, candidate)
            if needed.any():
                clearance = float((omitted[needed]-distance[needed]).min()); assert clearance > 0
            value = np.maximum(f['ceiling'][tuple(donors)].astype(np.float64)-f['reference'][tuple(donors)].astype(np.float64), 0.)
            smoothed = gaussian(value, 5./px); nominal[near] = np.maximum(smoothed[near], 0.)
        old = f['ceiling'][selected].astype(np.float64)
        new = old.copy(); below = old < 8424.; new[below] = np.minimum(old[below]+nominal[selected][below], 8424.)
        applied[selected] = new-old; f['ceiling'][selected] = new
        f['z_start'][selected] = np.minimum(f['z_start'][selected].astype(np.float64)+applied[selected], 8424.)
        f['lone_target'][selected & (cls == 5)] = f['ceiling'][selected & (cls == 5)]
        f['stamp_base_nominal_rise_m'] = nominal.astype(np.float32); f['stamp_base_applied_rise_m'] = applied.astype(np.float32)
        errors = {}
        for key, actual in got.items():
            if key == 'native_bbox':
                continue
            expected = f[key][core]; match = np.array_equal(actual, expected)
            checks[row['id']+'_'+key] = bool(match)
            if not match:
                changed = actual != expected
                errors[key] = float(np.max(np.abs(actual[changed].astype(np.float64)-expected[changed].astype(np.float64))))
        # The source outlet rule uses real native sheet edges, never query edges.
        raw = f['cls'][core]; protected = f['protect'][core]; gy, gx = np.mgrid[b[0]:b[1], b[2]:b[3]]
        wet = np.isin(raw, (0, 1, 2)); real_edge = (gy == 0) | (gy == h-1) | (gx == 0) | (gx == w-1)
        expected_outlets = (wet | real_edge) & ~(protected & ~wet) & ~f['pass_col'][core]
        checks[row['id']+'_no_crop_created_outlets'] = np.array_equal(got['outlets'], expected_outlets)
        records.append(dict(id=row['id'], bbox=b, independent_context_bbox=c,
            minimum_omitted_donor_clearance_km=clearance, needed_nearest_cells=int(needed.sum()), differences=errors))
    passed = all(checks.values()); out = report.parent/'CARRAND_FINISHED_SOURCE_VERIFIED_v1.json'
    write_new_json(out, dict(passed=passed, inputs=cfg['inputs'], checks=checks, windows=records,
        cells=sum((r['bbox'][1]-r['bbox'][0])*(r['bbox'][3]-r['bbox'][2]) for r in records),
        scope='Larger independent context, separable float64 filters and independently written stamp rise/cap equations reproduce every saved final source field. Prefix reader reused only as independently verified pre-blend input access. Original historical-core comparisons also remain in the producer receipt. Current datum carry and actual driver growth remain.'))
    write_new_json(report, dict(passed=passed, checks=checks, control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
