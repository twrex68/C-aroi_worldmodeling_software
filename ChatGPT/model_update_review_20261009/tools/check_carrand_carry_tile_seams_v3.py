"""Check registered datum, physical terrain, and land-priority tile seams."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_registered_datum_v1 import RegionalDatum
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain
from carrand_native_land_priority_v2 import NativeLandPriority


BOX = (2240, 2304, 3488, 3552)
HALVES = ((2240, 2272, 3488, 3552), (2272, 2304, 3488, 3552))


def exact(a, b):
    return (a.shape == b.shape and a.dtype == b.dtype and
            np.ascontiguousarray(a).tobytes() == np.ascontiguousarray(b).tobytes())


def physical_query(reader, box):
    y, x = np.mgrid[box[0]:box[1], box[2]:box[3]]
    parts = [reader.sample_native(y.ravel()[i:i+1024], x.ravel()[i:i+1024])
             for i in range(0, y.size, 1024)]
    return {key: np.concatenate([part[key] for part in parts]).reshape(y.shape)
            for key in parts[0]}


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    datum = RegionalDatum(read(cfg['inputs']['datum_binding']))
    terrain = SaralSystemTerrain(ROOT/cfg['inputs']['terrain']['path'])
    bank = arrays(read(cfg['inputs']['native_bank_control'])['payload'])
    valley = arrays(read(cfg['inputs']['native_valley_control'])['payload'])
    land = NativeLandPriority(bank, valley)
    whole_datum = datum.rectangle(BOX)
    half_datum = [datum.rectangle(box) for box in HALVES]
    whole_physical = physical_query(terrain, BOX)
    half_physical = [physical_query(terrain, box) for box in HALVES]
    whole_land = land.rectangle(BOX)
    half_land = [land.rectangle(box) for box in HALVES]
    checks = {}
    for name, whole, halves in (('datum', whole_datum, half_datum),
                                ('physical', whole_physical, half_physical)):
        checks[name] = {key: exact(value, np.concatenate([p[key] for p in halves], axis=0))
                        for key, value in whole.items()}
    checks['native_land'] = {str(i): exact(value, np.concatenate([p[i] for p in half_land], axis=0))
                             for i, value in enumerate(whole_land)}
    assert all(all(items.values()) for items in checks.values()), checks
    control = report.parent / 'CARRAND_CARRY_TILE_SEAMS_v3.json'
    write_new_json(control, dict(passed=True, inputs=cfg['inputs'], box=BOX,
                                 halves=HALVES, field_byte_equal=checks,
                                 datum_blend_cells=int(np.count_nonzero(whole_datum['blend_weight'])),
                                 physical_kind_counts={str(int(k)): int(v) for k, v in zip(*np.unique(
                                     whole_physical['kind'], return_counts=True))},
                                 native_bank_cells=int(np.count_nonzero(whole_land[1])),
                                 native_valley_cells=int(np.count_nonzero(whole_land[2])),
                                 complete_full_sheet_state=False,
                                 scope='One 64x64 native carry seam; no complete-sheet or post-fit claim.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=control.relative_to(ROOT).as_posix(),
                                             **file_identity(control))))
