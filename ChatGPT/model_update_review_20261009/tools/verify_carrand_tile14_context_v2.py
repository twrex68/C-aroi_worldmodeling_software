"""Independently recreate the complete tile through the source/carry readers."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from check_carrand_combined_carry_seams_v1 import Carry, exact


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    saved = load_json(bound(cfg['inputs']['tile_context']))
    assert saved['passed'] and saved['tile_id'] == 14
    box = saved['native_bbox']
    assert box == [977, 1543, 7382, 8090]
    checks = {}
    counts = []
    reader = Carry(cfg)
    with np.load(bound(saved['payload']), allow_pickle=False) as archive:
        keys = set(archive.files)-{'native_bbox', 'final_domain'}
        final = archive['final_domain']
        checks['saved_final_mask_shape_and_count'] = (
            final.shape == (566,708) and final.dtype == bool and int(final.sum()) == 196474)
        checks['same_sixty_source_fields'] = len(keys) == 60
        checks['all_growth_type3'] = True
        checks['fixed_water_terrain_excluded_from_growth'] = True
        for start,stop in ((977,1260),(1260,1543)):
            current,half_counts=reader.query([start,stop,7382,8090])
            counts.append(half_counts)
            checks['same_sixty_source_fields'] &= len(current)==60 and keys==set(current)
            local=np.s_[start-box[0]:stop-box[0],:]
            for key in sorted(keys):
                checks[key]=checks.get(key,True) and exact(archive[key][local],current[key])
            mask=final[local]
            checks['all_growth_type3'] &= bool((current['upl_type'][mask] == 3).all())
            checks['fixed_water_terrain_excluded_from_growth'] &= not (
                mask & (current['driver_protect'] | current['saral_design_fixed'])).any()
    assert all(checks.values()), {key: value for key, value in checks.items() if not value}
    control = report.parent / 'CARRAND_TILE14_CONTEXT_VERIFIED_v2.json'
    write_new_json(control, dict(passed=True, inputs=cfg['inputs'], native_bbox=box,
                                 source_fields_exact=len(keys), checks=checks,
                                 current_carry_counts_by_half=counts,
                                 numerical_preparation_complete=False,
                                 raw_growth_complete=False,
                                 scope='Independent current-carry source equality for all sixty saved fields; no erosion or terrain fit.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=control.relative_to(ROOT).as_posix(),
                                             **file_identity(control))))


