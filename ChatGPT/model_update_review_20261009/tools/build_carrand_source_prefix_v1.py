"""Assemble all source passes and distributed native source witnesses."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_prefix_reader_v1 import PrefixReader


def difference(a, b):
    if np.array_equal(a, b):
        return 0.
    if a.dtype.kind in 'biu':
        return int(np.count_nonzero(a != b))
    same_inf = np.isinf(a) & (a == b)
    return float(np.max(np.abs(a[~same_inf].astype(np.float64)-b[~same_inf].astype(np.float64))))


def worker(report, profile):
    cfg = load_json(profile)
    for k, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], k
    binding = read(cfg['inputs']['binding']); reader = PrefixReader(binding); h, w = reader.shape
    indices = [reader.donors['native_index'], reader.donors['donor_native_index'], np.arange(0, h*w, 10007, dtype=np.int64)]
    for layer, control, payload in reader.layers:
        if layer['kind'] in ('fjord_targets', 'regional_targets'):
            continue
        with np.load(ROOT/payload['path'], allow_pickle=False) as f:
            for key in f.files:
                if key.endswith('native_index'):
                    idx = f[key]; indices.append(idx[np.linspace(0, len(idx)-1, min(128, len(idx)), dtype=np.int64)])
    witnesses = []
    for source, limit in (('windows', None), ('contacts', 4096)):
        doc = read(cfg['inputs'][source])
        for row in doc.get('windows', doc.get('domains')):
            b = row['bbox']; yy, xx = np.mgrid[b[0]:b[1], b[2]:b[3]]; whole = (yy*w+xx).ravel()
            chosen = np.arange(len(whole)) if limit is None else np.linspace(0, len(whole)-1, min(limit, len(whole)), dtype=np.int64)
            idx = whole[chosen]; indices.append(idx); witnesses.append((row, chosen, idx))
    # Native boundaries include both corners and dry/held edge cases.
    indices.extend((np.arange(w), np.arange((h-1)*w, h*w), np.arange(0, h*w, w), np.arange(w-1, h*w, w)))
    index = np.unique(np.concatenate(indices)).astype(np.int64)
    actual = reader.query(index)
    checks = dict(all_released_passes_present=int(actual['pass_col'].sum()) == 10029,
                  finite_starts=bool(np.isfinite(actual['z_start']).all()),
                  held_starts_original=np.array_equal(actual['z_start'][actual['protect']], actual['reference'][actual['protect']]),
                  upland_u_positive=bool(np.all(actual['u_shape'][actual['upl_type'] > 0] >= 1e-4)))
    records = []
    for row, chosen, idx in witnesses:
        before = arrays(row['payload']); q = np.searchsorted(index, idx); errors = {}
        for key, value in before.items():
            name = key.replace('_before_final_blend', '')
            name = dict(u='u_shape', k='k_mult', source_protect='protect').get(name, name)
            if name not in actual or value.ndim != 2:
                continue
            errors[name] = difference(actual[name][q], value.ravel()[chosen])
        passed = all(v <= (1e-6 if actual[k].dtype.kind == 'f' else 0) for k, v in errors.items())
        checks[row['id']+'_prior_numerical_fields'] = passed
        records.append(dict(id=row['id'], cells=len(idx), compared_fields=len(errors), differences=errors))
    dest = report.parent/'CARRAND_SOURCE_PREFIX_v1.npz'
    with dest.open('xb') as f:
        np.savez_compressed(f, native_index=index, **actual)
    out = report.parent/'CARRAND_SOURCE_PREFIX_v1.json'
    passed = all(checks.values())
    write_new_json(out, dict(passed=passed, inputs=cfg['inputs'], checks=checks, native_shape=list(reader.shape),
        cells=len(index), pass_cells=int(actual['pass_col'].sum()), witnesses=records,
        payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest)),
        source_complete=False, driver_ready=False,
        scope='Point reader assembly through original pass inheritance and uplift clamp. All 47 released passes and their exact donors included; five complete original windows, distributed layer/contact/boundary samples retained. Final family blend, stamp-base rise and current datum carry remain.'))
    write_new_json(report, dict(passed=passed, checks=checks, control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
