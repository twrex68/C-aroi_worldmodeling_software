"""Independent saved-warp witnesses for the streamed background lookup."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members


def worker(report, profile):
    cfg = load_json(profile)
    for key, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    doc = read(cfg['inputs']['background']); h, w = doc['native_shape']
    wy, wx = (read(cfg['inputs']['warp_'+a]) for a in ('y', 'x'))
    y, x = arrays(wy['payload']), arrays(wx['payload']); idx = y['native_index']
    assert np.array_equal(idx, x['native_index'])
    with np.load(ROOT/cfg['inputs']['district_data']['path'], allow_pickle=False) as f:
        blocks = f['district']
    iy, ix = np.divmod(idx.astype(np.int64), w)
    iy = np.rint(iy+y['values']/doc['dy_km']).astype(np.int64).clip(0, h-1)
    ix = np.rint(ix+x['values']/doc['dx_km']).astype(np.int64).clip(0, w-1)
    expected = blocks[(iy//96).clip(max=blocks.shape[0]-1), (ix//96).clip(max=blocks.shape[1]-1)]
    before = read(wy['inputs']['prior']); other = read(wx['inputs']['prior'])
    witness = []
    for row, xr in zip(before['windows'], other['windows'], strict=True):
        assert row['bbox'] == xr['bbox'] and row['id'] == xr['id']
        b = row['bbox']; yy, xx = np.mgrid[b[0]:b[1], b[2]:b[3]]
        qidx = (yy*w+xx).ravel()
        yy = np.rint(yy+arrays(row['payload'])['displacement_km']/doc['dy_km']).astype(np.int64).clip(0, h-1)
        xx = np.rint(xx+arrays(xr['payload'])['displacement_km']/doc['dx_km']).astype(np.int64).clip(0, w-1)
        witness.append((row['id'], qidx, blocks[(yy//96).clip(max=blocks.shape[0]-1), (xx//96).clip(max=blocks.shape[1]-1)].ravel(), np.empty(len(qidx), np.uint8)))
    got = np.empty(len(idx), np.uint8); counts = np.zeros(256, np.int64)
    assert file_identity(ROOT/doc['payload']['path'])['sha256'] == doc['payload']['sha256']
    stream = Members(dict(family=(ROOT/doc['payload']['path'], 'district_family_warped')))
    assert stream.shape == (h, w)
    for start in range(0, h, 37):
        stop = min(h, start+37); field = stream.rows(stop-start)['family'].ravel()
        counts += np.bincount(field, minlength=256)
        i, j = np.searchsorted(idx, [start*w, stop*w]); got[i:j] = field[idx[i:j]-start*w]
        for name, qi, qe, qg in witness:
            lo, hi = np.searchsorted(qi, [start*w, stop*w]); qg[lo:hi] = field[qi[lo:hi]-start*w]
    stream.close()
    checks = dict(all_698576_independent_margin_lookups=np.array_equal(got, expected),
        whole_native_histogram={str(i): int(n) for i, n in enumerate(counts) if n} == doc['family_counts'],
        failed_attempt_array_unchanged=file_identity(ROOT/cfg['inputs']['first_payload']['path'])['sha256'] == doc['payload']['sha256'])
    checks.update({name+'_saved_native_window': np.array_equal(qe, qg) for name, qi, qe, qg in witness})
    assert all(checks.values()), checks
    out = report.parent/'CARRAND_BACKGROUND_FAMILY_VERIFIED_v1.json'
    write_new_json(out, dict(passed=True, inputs=cfg['inputs'], checks=checks,
        margin_witness_cells=len(idx), window_witness_cells=sum(len(row[1]) for row in witness),
        full_native_cells=int(counts.sum()), scope='Independent block-index formulas from earlier saved X/Y warps, five complete windows, and a differently segmented whole-native payload scan. Original warp-generation primitive is not re-executed by this verifier.'))
    write_new_json(report, dict(passed=True, checks=checks, control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
