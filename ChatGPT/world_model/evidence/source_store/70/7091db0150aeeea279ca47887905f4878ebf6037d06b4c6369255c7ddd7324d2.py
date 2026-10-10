"""Build the whole-sheet component context needed by bounded Carrand Stage C."""
from pathlib import Path
import time
import numpy as np
import carrand_source_context_v1 as context
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_source_context_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    paths = {}
    for key, row in cfg['inputs'].items():
        paths[key] = ROOT/row['path']
        if file_identity(paths[key])['sha256'] != row['sha256']:
            raise ValueError('Changed source: '+key)
    windows = cfg['windows']
    start = time.perf_counter()
    summary, arrays = context.scan(paths['partition'], paths['z13'], paths['reference'],
        [w['bbox'] for w in windows], cfg['context_bbox'], cfg['block_rows'])
    summary['seconds_scan'] = time.perf_counter()-start
    summary['inputs'] = cfg['inputs']
    summary['windows'] = []
    for win, data in zip(windows, arrays):
        dest = report.with_name(win['id']+'.npz')
        with dest.open('xb') as stream:
            np.savez_compressed(stream, **data, native_bbox=np.array(win['bbox'], np.int32))
        summary['windows'].append(dict(win, payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest)),
            component_labels={k: np.unique(data[k+'_label'])[1:].tolist() if np.any(data[k+'_label']==0)
                              else np.unique(data[k+'_label']).tolist() for k in summary['components']}))
    summary['scope'] = 'Fresh raw-input global connected-component context. No historical uplift field is consumed. No complete Stage C field or terrain is generated.'
    summary['remaining'] = ['Range-owner and nearest-family context', 'Enclosed-hole classification',
        'Province membership and global support normalization', 'Whole-grid seeded noise normalization',
        'Fresh complete Stage C, source-support calibration and downstream stages']
    out = report.with_name('CARRAND_SOURCE_CONTEXT_v1.json')
    write_new_json(out, summary)
    for key, row in cfg['inputs'].items():
        if file_identity(paths[key])['sha256'] != row['sha256']:
            raise ValueError('Source changed during scan: '+key)
    write_new_json(report, dict(passed=True, context=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out)),
        source_context_only=True, fresh_stage_c_complete=False))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker, extra_sources=(Path(context.__file__),)))
