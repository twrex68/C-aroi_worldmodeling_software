"""Exercise the assembled final source reader against preserved source cores."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_final_source_reader_v1 import FinalSourceReader


def worker(report, profile):
    cfg = load_json(profile)
    for k, r in cfg['inputs'].items():
        assert file_identity(ROOT/r['path'])['sha256'] == r['sha256'], k
    reader = FinalSourceReader(read(cfg['inputs']['binding']), cfg['dy_km'], cfg['dx_km'])
    records = []; checks = {}
    for row in cfg['windows']:
        fields, stats = reader.rectangle(row['bbox'])
        original = arrays(row['witness']); b, pb = row['bbox'], row['witness_bbox']
        cut = (slice(b[0]-pb[0], b[1]-pb[0]), slice(b[2]-pb[2], b[3]-pb[2])); differences = {}; compared = 0
        for key, old in original.items():
            name = dict(legacy_lake_id='lake_id', reference_m='reference').get(key, key)
            if name not in fields or old.ndim != 2:
                continue
            value = old[cut]; actual = fields[name]; compared += 1
            if not np.array_equal(value, actual):
                changed = value != actual
                differences[name] = dict(cells=int(changed.sum()), maximum_difference=float(np.max(np.abs(value[changed].astype(np.float64)-actual[changed].astype(np.float64)))))
        checks[row['id']+'_prior_complete_source_core'] = not differences
        checks[row['id']+'_finite_start'] = bool(np.isfinite(fields['z_start']).all())
        dest = report.parent/(row['id']+'_finished_source_v1.npz')
        with dest.open('xb') as f:
            np.savez_compressed(f, native_bbox=np.array(row['bbox'], np.int32), **fields)
        records.append(dict(id=row['id'], **stats, compared_fields=compared, differences=differences,
            witness=row['witness'], witness_bbox=row['witness_bbox'], payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
    passed = all(checks.values()); out = report.parent/'CARRAND_FINISHED_SOURCE_v1.json'
    write_new_json(out, dict(passed=passed, inputs=cfg['inputs'], checks=checks, windows=records,
        individual_datum_carry_complete=False, driver_ready=False, terrain_adopted=False,
        scope='Reusable exact-context source reader through original final family blend and stamp-base rise; saved seven source cores only. Current individual water carry, full fitting groups and actual driver terrain remain.'))
    write_new_json(report, dict(passed=passed, checks=checks, control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
