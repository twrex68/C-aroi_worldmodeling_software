"""Bit-exact whole-versus-split checks in blend and stamp source areas."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from adopt_saral_feature_cuts_v2 import read
from carrand_final_source_reader_v2 import FinalSourceReader


CASES = (
    ('blend', (6000, 6256, 6000, 6128),
     ((6000, 6128, 6000, 6128), (6128, 6256, 6000, 6128))),
    ('stamp', (160, 416, 3320, 3448),
     ((160, 288, 3320, 3448), (288, 416, 3320, 3448))),
)


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    background = load_json(bound(cfg['inputs']['background_profile']))
    reader = FinalSourceReader(read(background['inputs']['source_binding']),
                               background['dy_km'], background['dx_km'])
    cases = []
    for label, box, halves in CASES:
        whole, context = reader.rectangle(box)
        pieces = [reader.rectangle(half) for half in halves]
        checks = {}
        for key, value in whole.items():
            joined = np.concatenate([piece[0][key] for piece in pieces], axis=0)
            same = (value.dtype == joined.dtype and value.shape == joined.shape
                    and np.ascontiguousarray(value).tobytes() ==
                    np.ascontiguousarray(joined).tobytes())
            checks[key] = bool(same)
        assert all(checks.values()), (label, checks)
        cases.append(dict(label=label, box=box, halves=halves, field_byte_equal=checks,
                          whole_context=context,
                          half_contexts=[piece[1] for piece in pieces]))
    result = report.parent / 'CARRAND_SOURCE_TILE_SEAMS_v3.json'
    write_new_json(result, dict(passed=True, inputs=cfg['inputs'], cases=cases,
                                complete_full_sheet_state=False,
                                scope='Two 256x128 source rectangles; raw-byte split-query proof only.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=result.relative_to(ROOT).as_posix(),
                                             **file_identity(result))))
