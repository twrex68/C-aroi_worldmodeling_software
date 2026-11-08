"""Independently reread the native pilot and compare its saved-source overlap."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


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


def exact(a, b):
    return (a.shape == b.shape and a.dtype == b.dtype and
            np.ascontiguousarray(a).tobytes() == np.ascontiguousarray(b).tobytes())


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    control = load_json(bound(cfg['inputs']['tile_control']))
    box = control['bbox']
    assert box == [2176, 2432, 2560, 2688]
    with np.load(bound(control['payload']), allow_pickle=False) as tile:
        names = [name for name in tile.files if name != 'native_bbox']
        assert len(names) == control['field_count'] == 60
        assert np.array_equal(tile['native_bbox'], box)
        assert all(tile[name].shape == (256, 128) and tile[name].dtype != object
                   for name in names)
        assert sum(tile[name].nbytes for name in names) == control['raw_array_bytes']
        with np.load(bound(cfg['inputs']['saved_source']), allow_pickle=False) as saved:
            b = [int(v) for v in saved['native_bbox']]
            assert b[0] <= box[0] and b[1] >= box[1] and b[2] <= box[2] and b[3] >= box[3]
            sl = np.s_[box[0]-b[0]:box[1]-b[0], box[2]-b[2]:box[3]-b[2]]
            checks = {current: exact(tile[current], saved[old][sl])
                      for current, old in FIELDS.items()}
            owned = int(saved['saved_own'][sl].sum())
        assert all(checks.values()), checks
        water = tile['carrand_water_feature_id'] > 0
        assert np.array_equal(tile['carrand_effective_water'][water],
                              np.ones(int(water.sum()), bool))
        assert np.array_equal(tile['z_start'][water],
                              tile['carrand_water_surface_m'][water].astype(np.float32).astype(tile['z_start'].dtype))
        assert np.isfinite(tile['z_start']).all()
        counts = dict(water=int(water.sum()),
                      bank=int(tile['saral_native_bank_active'].sum()),
                      valley=int(tile['saral_native_valley_active'].sum()))
    dest = report.parent / 'CARRAND_FULL_NATIVE_TILE_PILOT_VERIFIED_v2.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], box=box,
                              owned_cells=owned, saved_source_field_byte_equal=checks,
                              counts=counts, full_sheet_complete=False,
                              scope='Independent full pilot-array read and Region121 saved-source overlap; one tile only.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
