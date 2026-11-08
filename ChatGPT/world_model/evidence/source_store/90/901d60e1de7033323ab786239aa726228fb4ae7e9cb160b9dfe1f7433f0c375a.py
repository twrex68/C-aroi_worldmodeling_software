"""Independently recreate the complete tile through the source/carry readers."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from check_carrand_combined_carry_seams_v1 import Carry, exact
from map_carrand_initial_driver_tiles_v1 import original_make_tiles


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    saved = load_json(bound(cfg['inputs']['tile_context']))
    assert saved['passed'] and saved['tile_id'] == 28
    box = saved['native_bbox']
    assert box == [3380, 3584, 4465, 4775]
    current, counts = Carry(cfg).query(box)
    checks = {}
    with np.load(bound(saved['payload']), allow_pickle=False) as archive:
        keys = set(archive.files)-{'native_bbox', 'final_domain', 'owner_mask'}
        checks['same_sixty_source_fields'] = len(keys) == len(current) == 60 and keys == set(current)
        for key in sorted(keys):
            checks[key] = exact(archive[key], current[key])
        final = archive['final_domain']
        checks['saved_final_mask_shape_and_count'] = (
            final.shape == current['cls'].shape and final.dtype == bool and int(final.sum()) == 28484)
        checks['fixed_water_terrain_excluded_from_growth'] = not (
            final & (current['driver_protect'] | current['saral_design_fixed'])).any()
        own = archive['owner_mask']
        checks['saved_owner_count_and_subset'] = (own.dtype == bool and own.shape == final.shape
                                                  and int(own.sum()) == 22182 and not (own & ~final).any())
        domain = load_json(bound(cfg['inputs']['final_domain_control']))
        assert domain['passed']
        with np.load(bound(domain['payload']), allow_pickle=False) as complete:
            full = complete['final_domain']
            checks['saved_final_domain_exact'] = np.array_equal(
                final, full[box[0]:box[1], box[2]:box[3]])
        make_tiles = original_make_tiles(bound(cfg['inputs']['driver_source']).read_text(encoding='utf-8'))
        labels, owner_of_group, tiles = make_tiles(full, *full.shape)
        checks['original_tile_box_and_groups'] = (tiles[28]['bbox'] == box and
                                                   set(tiles[28]['groups']) == {240})
        local = labels[box[0]:box[1], box[2]:box[3]]
        independent = (local > 0) & (owner_of_group[local] == 28)
        checks['owner_mask_exact'] = np.array_equal(own, independent)
        checks['owned_type2_present'] = bool((current['upl_type'][own] == 2).any())
    assert all(checks.values()), {key: value for key, value in checks.items() if not value}
    control = report.parent / 'CARRAND_TILE28_CONTEXT_VERIFIED_v1.json'
    write_new_json(control, dict(passed=True, inputs=cfg['inputs'], native_bbox=box,
                                 source_fields_exact=len(keys), checks=checks,
                                 current_carry_counts=counts,
                                 numerical_preparation_complete=False,
                                 raw_growth_complete=False,
                                 scope='Independent current-carry source equality for all sixty saved fields; no erosion or terrain fit.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=control.relative_to(ROOT).as_posix(),
                                             **file_identity(control))))


