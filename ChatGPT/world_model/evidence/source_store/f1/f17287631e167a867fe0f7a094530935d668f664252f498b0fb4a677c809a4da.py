"""Bit-exact seams through the complete approved Stage C Carrand carry."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_final_source_reader_v2 import FinalSourceReader
from carrand_registered_datum_v1 import RegionalDatum, registered
from carrand_source_support_v2 import rebase_stage_c
from carrand_lake_identity_v1 import migrate
from carrand_driver_water_priority_v1 import apply
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain
from carrand_native_land_priority_v2 import NativeLandPriority
from inspect_carrand_source_support_v1 import member_crops


CASES = (
    ('water', (2240, 2304, 3488, 3552),
     ((2240, 2272, 3488, 3552), (2272, 2304, 3488, 3552))),
    ('bank', (2176, 2240, 2576, 2640),
     ((2176, 2208, 2576, 2640), (2208, 2240, 2576, 2640))),
)


def exact(a, b):
    return (a.dtype == b.dtype and a.shape == b.shape and
            np.ascontiguousarray(a).tobytes() == np.ascontiguousarray(b).tobytes())


def physical_query(reader, box):
    yy, xx = np.mgrid[box[0]:box[1], box[2]:box[3]]
    pieces = [reader.sample_native(yy.ravel()[i:i+1024], xx.ravel()[i:i+1024])
              for i in range(0, yy.size, 1024)]
    keys = ('kind', 'feature_id', 'solid_m', 'water_m', 'depth_m',
            'minimum_land_m', 'bank_contributors', 'valley_grade_applied')
    return {key: np.concatenate([p[key] for p in pieces]).reshape(yy.shape)
            for key in keys}


class Carry:
    def __init__(self, cfg):
        bg = read(cfg['inputs']['background_profile'])
        self.source = FinalSourceReader(read(bg['inputs']['source_binding']),
                                        bg['dy_km'], bg['dx_km'])
        self.datum = RegionalDatum(read(bg['inputs']['datum_binding']))
        self.terrain = SaralSystemTerrain(ROOT/cfg['inputs']['terrain']['path'])
        self.land = NativeLandPriority(arrays(read(cfg['inputs']['native_bank_control'])['payload']),
                                       arrays(read(cfg['inputs']['native_valley_control'])['payload']))
        self.levels = arrays(read(bg['inputs']['northern_levels'])['payload'])
        self.north = arrays(read(bg['inputs']['northern_partition'])['payload'])
        self.ledger = read(bg['inputs']['identities'])
        with np.load(ROOT/bg['inputs']['scaffold']['path'], allow_pickle=False) as f:
            shore = f['native_shore_index']
            self.shore_floor = f['native_shore_minimum_m']
        self.sy = shore // self.datum.shape[1] + self.datum.origin[0]
        self.sx = shore % self.datum.shape[1] + self.datum.origin[1]
        self.partition = ROOT/read(bg['inputs']['source_binding'])['inputs']['partition']['path']
        self.datum_ref = bg['inputs']['datum_binding']

    def query(self, box):
        fields, _ = self.source.rectangle(box)
        shape = fields['z_start'].shape
        land = member_crops(self.partition, 'land_final', [box])[0]
        physical = physical_query(self.terrain, box)
        wet = physical['kind'] == 1
        isl = physical['kind'] == 2
        target, bank_active, valley_active, bank_core = self.land.rectangle(box)
        assert np.array_equal(bank_active, physical['bank_contributors'] > 0)
        assert np.array_equal(valley_active, physical['valley_grade_applied'])
        dry = land & ~np.isin(fields['cls'], (0, 1, 2, 3)) & (fields['lake_id'] == 0) & ~wet & ~isl
        support = self.datum.rectangle(box)
        minimum = np.full(shape, -np.inf, np.float32)
        use = ((self.sy >= box[0]) & (self.sy < box[1]) &
               (self.sx >= box[2]) & (self.sx < box[3]))
        minimum[self.sy[use]-box[0], self.sx[use]-box[2]] = self.shore_floor[use]
        nm = registered(self.levels['dry_bank_minimum_m'],
                        self.levels['native_origin_yx'], box, np.nan)
        use = np.isfinite(nm) & dry
        minimum[use] = np.maximum(minimum[use], nm[use])
        use = np.isfinite(physical['minimum_land_m']) & dry
        minimum[use] = np.maximum(minimum[use], physical['minimum_land_m'][use])
        minimum[wet | isl] = -np.inf
        support.update(eligible_land=dry & (support['blend_weight'] > 0),
                       selected_water=wet, water_surface_m=physical['water_m'],
                       minimum_land_height_m=minimum, binding=self.datum_ref)
        current, _ = rebase_stage_c(fields, fields['reference'], fields['cls'], support)
        current = self.land.apply(current, box)
        current['z_start'][isl] = physical['solid_m'][isl]
        current['carrand_reference_m'][isl] = physical['solid_m'][isl]
        current['cls'][isl] = 12
        current['protect'][isl] = True
        ids = migrate(fields['lake_id'], physical['kind'], physical['feature_id'],
                      registered(self.north['feature_code'],
                                 self.north['native_origin_yx'], box), self.ledger)
        pr = apply(current['cls'], current['protect'], current['outlets'], wet, isl)
        pr['protect'][bank_core] = True
        pr['outlets'][bank_core] = False
        pr['water'][bank_core] = False
        current.update(legacy_lake_id=fields['lake_id'], legacy_cls=fields['cls'],
                       legacy_reference_m=fields['reference'],
                       legacy_outlets=fields['outlets'], lake_id=ids['lake_id'],
                       carrand_lake_id=ids['lake_id'],
                       carrand_water_body_code=ids['water_body_code'],
                       carrand_water_surface_m=physical['water_m'],
                       carrand_water_bed_m=physical['solid_m'],
                       carrand_water_depth_m=physical['depth_m'],
                       carrand_water_feature_id=physical['feature_id'],
                       carrand_island_active=isl,
                       carrand_minimum_land_height_m=minimum,
                       saral_design_fixed=wet | isl | bank_core,
                       saral_fixed_bank=isl | bank_core,
                       saral_design_target_m=current['z_start'].copy(),
                       carrand_effective_water=pr['water'],
                       driver_protect=pr['protect'],
                       driver_outlets=pr['outlets'])
        return current, dict(water=int(wet.sum()), island=int(isl.sum()),
                             bank=int(bank_active.sum()), valley=int(valley_active.sum()),
                             blend=int(np.count_nonzero(support['blend_weight'])))


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    carry = Carry(cfg)
    cases = []
    for label, box, halves in CASES:
        whole, counts = carry.query(box)
        parts = [carry.query(half)[0] for half in halves]
        checks = {key: exact(value, np.concatenate([part[key] for part in parts], axis=0))
                  for key, value in whole.items()}
        assert all(checks.values()), (label, checks)
        cases.append(dict(label=label, box=box, halves=halves, counts=counts,
                          byte_equal=checks))
    dest = report.parent / 'CARRAND_COMBINED_CARRY_SEAMS_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], cases=cases,
                              full_sheet_complete=False, whole_fits_complete=False,
                              scope='Exact combined source/carry split-query seams in two 64x64 windows only.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
