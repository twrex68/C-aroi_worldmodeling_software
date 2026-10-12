"""Stream the original full-native family warp into a compact lookup raster.

Normalization is the previously verified whole-native normalization. No query
window changes random order, Gaussian context, normalization or block ownership.
"""
from contextlib import ExitStack
import zipfile
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
import build_carrand_families_v1 as families


def axis_strips(stats, rows):
    h, w = stats['native_shape']; ph, pw = stats['full_padded_shape']
    pad = stats['random_padding_px']; radius = stats['gaussian_radius_px']
    sigma = stats['sigma_px']; rng = np.random.default_rng(stats['seed'])
    if stats['axis'] == 'x':
        for start in range(0, ph, rows):
            discarded = rng.standard_normal((min(rows, ph-start), pw))
        del discarded
    keep = np.empty((0, pw), np.float64); generated = keep_start = 0
    for start in range(0, ph, rows):
        end = min(ph, start+rows)
        lo, hi = max(0, start-radius), min(ph, end+radius)
        extra = rng.standard_normal((hi-generated, pw))
        raw = np.concatenate((keep[lo-keep_start:], extra))
        del extra, keep
        filtered = ndi.gaussian_filter1d(raw, sigma, axis=0)
        ya, yb = max(start, pad), min(end, pad+h)
        if ya < yb:
            core = ndi.gaussian_filter1d(filtered[ya-lo:yb-lo], sigma, axis=1)[:, pad:pad+w].copy()
        del filtered
        next_start = max(0, end-radius)
        keep = raw[next_start-lo:].copy(); keep_start = next_start; generated = hi
        del raw
        if ya < yb:
            yield ya-pad, core
            del core


def worker(report, profile):
    cfg = load_json(profile)
    for key, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    wy, wx = (read(cfg['inputs']['warp_'+axis]) for axis in ('y', 'x'))
    shape = tuple(wy['stats']['native_shape']); h, w = shape
    assert shape == tuple(wx['stats']['native_shape'])
    dl = families.districts.load_districts('lp', purpose='terrain')
    frozen = {k.replace('\\', '/'): v for rows in read(cfg['inputs']['freeze'])['files'].values() for k, v in rows.items()}
    for key in ('district_data', 'district_report'):
        assert frozen[cfg['inputs'][key]['path']] == cfg['inputs'][key]['sha256']
    with np.load(ROOT/cfg['inputs']['district_data']['path'], allow_pickle=False) as f:
        assert np.array_equal(dl['district'], f['district']) and np.array_equal(dl['glacial'], f['glacial'])
    # Whole-native saved margin samples are independent witnesses to both axes.
    ay, ax = arrays(wy['payload']), arrays(wx['payload'])
    index = ay['native_index']; assert np.array_equal(index, ax['native_index'])
    assert np.all(np.diff(index.astype(np.int64)) > 0)
    moments = np.zeros((2, 3), np.float64); max_error = [0., 0.]
    counts = np.zeros(256, np.int64); seen = witnesses = 0
    dest = report.parent/'CARRAND_BACKGROUND_FAMILY_v1.npz'
    with ExitStack() as stack:
        archive = stack.enter_context(zipfile.ZipFile(dest, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6))
        stream = stack.enter_context(archive.open('district_family_warped.npy', 'w', force_zip64=True))
        np.lib.format.write_array_header_1_0(stream, dict(descr='|u1', fortran_order=False, shape=shape))
        ystream, xstream = (axis_strips(a['stats'], cfg['rows']) for a in (wy, wx))
        for (start, fy), (xstart, fx) in zip(ystream, xstream, strict=True):
            assert start == xstart == seen and fy.shape == fx.shape
            n = len(fy); yy = np.arange(start, start+n)[:, None]; xx = np.arange(w)[None, :]
            i, j = np.searchsorted(index, [start*w, (start+n)*w])
            qy, qx = np.divmod(index[i:j].astype(np.int64)-start*w, w)
            lookups = []
            for axis, (field, old, coord, spacing, extent) in enumerate(zip((fy, fx), (wy, wx), (yy, xx), (cfg['dy_km'], cfg['dx_km']), shape)):
                moments[axis] += (float(field.sum()), float(np.einsum('ij,ij->', field, field)), field.size)
                disp = ((field-old['stats']['mean'])/old['stats']['std']*old['stats']['amplitude_km']).astype(np.float32)
                expected = (ay if axis == 0 else ax)['values'][i:j]
                if j > i:
                    max_error[axis] = max(max_error[axis], float(np.max(np.abs(disp[qy, qx]-expected))))
                lookups.append(np.clip(np.rint(coord+disp/spacing), 0, extent-1).astype(np.int32))
                del disp
            result = families.block_lookup(dl['district'], *lookups).astype(np.uint8)
            stream.write(result.tobytes()); counts += np.bincount(result.ravel(), minlength=256)
            del lookups, result, fy, fx
            seen += n; witnesses += j-i
    stats = []
    for row, prior in zip(moments, (wy, wx)):
        mean = row[0]/row[2]; std = float(np.sqrt(row[1]/row[2]-mean*mean))
        stats.append(dict(mean=float(mean), std=std, cells=int(row[2]),
                          mean_error=abs(float(mean)-prior['stats']['mean']), std_error=abs(std-prior['stats']['std'])))
    checks = dict(all_native_rows=seen == h, all_native_cells=int(counts.sum()) == h*w,
                  every_margin_witness=witnesses == len(index), both_axis_witnesses_exact=max(max_error) == 0.,
                  whole_native_moments_retained=all(r['cells'] == h*w and max(r['mean_error'], r['std_error']) < 2e-15 for r in stats),
                  district_terrain_and_freeze_gates=True)
    checks = {k: bool(v) for k, v in checks.items()}
    assert all(checks.values()), checks
    control = report.parent/'CARRAND_BACKGROUND_FAMILY_v1.json'
    write_new_json(control, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_shape=list(shape),
        rows=cfg['rows'], dy_km=cfg['dy_km'], dx_km=cfg['dx_km'], block=96, moments=stats,
        axis_witness_max_error=max_error, witness_cells=int(witnesses),
        family_counts={str(i): int(n) for i, n in enumerate(counts) if n},
        payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest)),
        scope='Whole-native warped background district lookup only; mountain and upland overrides remain in saved source prefixes. Glacial blocks remain unwarped. No terrain elevation or approved geography changed.'))
    write_new_json(report, dict(passed=True, checks=checks, control=dict(path=control.relative_to(ROOT).as_posix(), **file_identity(control))))
