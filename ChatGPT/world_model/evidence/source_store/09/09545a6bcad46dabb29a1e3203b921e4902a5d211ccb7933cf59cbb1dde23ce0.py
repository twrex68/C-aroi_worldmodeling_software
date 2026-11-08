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
    current, counts = Carry(cfg).query(box)
    checks = {}
    with np.load(bound(saved['payload']), allow_pickle=False) as archive:
        keys = set(archive.files)-{'native_bbox', 'final_domain'}
        checks['same_sixty_source_fields'] = len(keys) == len(current) == 60 and keys == set(current)
        for key in sorted(keys):
            checks[key] = exact(archive[key], current[key])
        final = archive['final_domain']
        checks['saved_final_mask_shape_and_count'] = (
            final.shape == current['cls'].shape and final.dtype == bool and int(final.sum()) == 196474)
        checks['all_growth_type3'] = bool((current['upl_type'][final] == 3).all())
        checks['fixed_water_terrain_excluded_from_growth'] = not (
            final & (current['driver_protect'] | current['saral_design_fixed'])).any()
    assert all(checks.values()), {key: value for key, value in checks.items() if not value}
    control = report.parent / 'CARRAND_TILE14_CONTEXT_VERIFIED_v1.json'
    write_new_json(control, dict(passed=True, inputs=cfg['inputs'], native_bbox=box,
                                 source_fields_exact=len(keys), checks=checks,
                                 current_carry_counts=counts,
                                 numerical_preparation_complete=False,
                                 raw_growth_complete=False,
                                 scope='Independent current-carry source equality for all sixty saved fields; no erosion or terrain fit.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=control.relative_to(ROOT).as_posix(),
                                             **file_identity(control))))

