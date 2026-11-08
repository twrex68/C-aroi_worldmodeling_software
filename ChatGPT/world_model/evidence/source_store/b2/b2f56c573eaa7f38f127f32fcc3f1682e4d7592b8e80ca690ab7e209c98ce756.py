"""Prove bounded Stage C source query seams against one larger query."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from adopt_saral_feature_cuts_v2 import read
from carrand_final_source_reader_v2 import FinalSourceReader


BOX = (6000, 6256, 6000, 6128)
HALVES = ((6000, 6128, 6000, 6128), (6128, 6256, 6000, 6128))


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    background = load_json(bound(cfg['inputs']['background_profile']))
    reader = FinalSourceReader(read(background['inputs']['source_binding']),
                               background['dy_km'], background['dx_km'])
    whole, whole_context = reader.rectangle(BOX)
    parts = [reader.rectangle(box) for box in HALVES]
    checks = {}
    for key, value in whole.items():
        joined = np.concatenate([pair[0][key] for pair in parts], axis=0)
        checks[key] = dict(equal=bool(np.array_equal(value, joined, equal_nan=True)),
                           dtype=str(value.dtype), shape=list(value.shape))
    assert all(row['equal'] for row in checks.values()), checks
    result = report.parent / 'CARRAND_SOURCE_TILE_SEAMS_v1.json'
    write_new_json(result, dict(passed=True, inputs=cfg['inputs'], box=BOX,
                                half_boxes=HALVES, fields=checks,
                                whole_context=whole_context,
                                half_contexts=[pair[1] for pair in parts],
                                complete_full_sheet_state=False,
                                scope='One remote 256x128 native rectangle; exact split-query seam, not full-sheet coverage.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=result.relative_to(ROOT).as_posix(),
                                             **file_identity(result))))
