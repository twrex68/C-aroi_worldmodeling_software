"""Diagnose exact overlap of current carry with retained Region 121 source."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from check_carrand_combined_carry_seams_v1 import Carry


BOX = (2176, 2240, 2576, 2640)
FIELDS = dict(z_start='z_start', ceiling='ceiling',
              carrand_reference_m='carrand_reference_m',
              driver_outlets='driver_outlets', driver_protect='driver_protect',
              u_shape='u_shape', k_mult='k_mult', d_mult='d_mult',
              acc_crit_km2='acc_crit_km2',
              saral_native_bank_active='saral_native_bank_active',
              saral_native_inner_bank='saral_native_inner_bank',
              saral_native_valley_active='saral_native_valley_active',
              saral_native_land_target_m='saral_native_land_target_m',
              carrand_effective_water='effective_water')


def compare(current, saved):
    assert current.shape == saved.shape
    if current.dtype != saved.dtype:
        return dict(dtype_current=str(current.dtype), dtype_saved=str(saved.dtype),
                    bit_equal=False, differing_cells=None, dtype_mismatch=True)
    a = np.ascontiguousarray(current)
    b = np.ascontiguousarray(saved)
    difference = a.view(f'V{a.dtype.itemsize}') != b.view(f'V{b.dtype.itemsize}')
    return dict(dtype_current=str(a.dtype), dtype_saved=str(b.dtype),
                bit_equal=not bool(difference.any()),
                differing_cells=int(difference.sum()), dtype_mismatch=False)


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    current, counts = Carry(cfg).query(BOX)
    rows = {}
    with np.load(ROOT/cfg['inputs']['saved_source']['path'], allow_pickle=False) as f:
        b = [int(v) for v in f['native_bbox']]
        assert b[0] <= BOX[0] and b[1] >= BOX[1] and b[2] <= BOX[2] and b[3] >= BOX[3]
        sl = np.s_[BOX[0]-b[0]:BOX[1]-b[0], BOX[2]-b[2]:BOX[3]-b[2]]
        own = f['saved_own'][sl]
        for current_name, saved_name in FIELDS.items():
            rows[current_name] = compare(current[current_name], f[saved_name][sl])
    dest = report.parent / 'CARRAND_SAVED_SOURCE_OVERLAP_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], box=BOX,
                              source_bbox=b, owned_cells=int(own.sum()),
                              counts=counts, fields=rows,
                              exact_all=all(row['bit_equal'] for row in rows.values()),
                              complete_full_sheet_state=False,
                              scope='One 64x64 current-carry diagnostic against retained Region 121 source; differences are not repaired here.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
