"""Check the allocation-only reader change against all preserved source witnesses."""
import gc
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_prefix_reader_v2 import PrefixReader
from carrand_final_source_reader_v2 import FinalSourceReader


def worker(report, profile):
    cfg = load_json(profile)
    for k, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], k
    binding = read(cfg['inputs']['binding']); witness = arrays(read(cfg['inputs']['prefix'])['payload'])
    ids = witness.pop('native_index'); reader = PrefixReader(binding); actual = reader.query(ids)
    checks = {'prefix_'+k: bool(np.array_equal(a, actual[k])) for k, a in witness.items()}
    prefix_cells = len(ids); del witness, actual, reader; gc.collect()
    reader = FinalSourceReader(binding, cfg['dy_km'], cfg['dx_km']); finished_cells = 0
    for row in read(cfg['inputs']['finished'])['windows']:
        a = arrays(row['payload']); actual, stats = reader.rectangle(row['bbox']); finished_cells += actual['z_start'].size
        for k, v in actual.items(): checks[row['id']+'_'+k] = bool(np.array_equal(v, a[k]))
        del a, actual
    assert all(checks.values()), checks
    out = report.parent/'CARRAND_CACHED_PASS_READER_VERIFIED_v1.json'
    write_new_json(out, dict(passed=True, inputs=cfg['inputs'], checks=checks, prefix_cells=prefix_cells, finished_cells=finished_cells,
        pass_cells=10029, differences=0, scope='Allocation-only change: v2 readers consume previously independently verified exact pass starts. Every field of all saved prefix and finished-core witnesses matches v1 exactly. No fresh terrain recipe or growth proof.'))
    write_new_json(report, dict(passed=True, control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
