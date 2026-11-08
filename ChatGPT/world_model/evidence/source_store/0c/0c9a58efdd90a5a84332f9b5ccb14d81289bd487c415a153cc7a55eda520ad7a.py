"""Retain current source and exact original ownership for a selected driver tile.

This is a context export only. In particular, source fields have not yet passed
the driver's pre-growth family/upland/pass transforms.
"""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from map_carrand_initial_driver_tiles_v1 import original_make_tiles

SHAPE = (7572, 8192)
EDIT_KEYS = ('pass_released', 'pass_crest', 'pass_held_spur_rim', 'saral_fixed')


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    full = load_json(bound(cfg['inputs']['full_native_control']))
    mapping = load_json(bound(cfg['inputs']['final_tile_map']))
    domain = load_json(bound(cfg['inputs']['final_domain_control']))
    raw = load_json(bound(cfg['inputs']['raw_control']))
    census = load_json(bound(cfg['inputs']['owner_census']))
    assert all(item['passed'] for item in (full, mapping, domain, raw, census))
    ti = int(cfg['selection']['tile_id'])
    expected_groups = [int(v) for v in cfg['selection']['group_ids']]
    mapped = next(row for row in mapping['affected_tile_boxes'] if row['tile_id'] == ti)
    counted = next(row for row in census['tiles'] if row['tile_id'] == ti)
    box = [int(v) for v in mapped['bbox']]
    assert box == counted['native_bbox'] and mapped['group_ids'] == expected_groups == counted['group_ids']
    assert int(counted['counts']['missing']) > 0
    height, width = box[1] - box[0], box[3] - box[2]
    filled = np.zeros((height, width), bool)
    fields = None
    contributors = []
    for batch in full['groups']:
        control = load_json(bound(batch['producer_control']))
        for tile in control['tiles']:
            y0, y1, x0, x1 = tile['bbox']
            iy0, iy1 = max(y0, box[0]), min(y1, box[1])
            ix0, ix1 = max(x0, box[2]), min(x1, box[3])
            if iy0 >= iy1 or ix0 >= ix1:
                continue
            dest = np.s_[iy0-box[0]:iy1-box[0], ix0-box[2]:ix1-box[2]]
            src = np.s_[iy0-y0:iy1-y0, ix0-x0:ix1-x0]
            assert not filled[dest].any()
            with np.load(bound(tile['payload']), allow_pickle=False) as saved:
                assert saved['native_bbox'].tolist() == tile['bbox']
                if fields is None:
                    fields = {key: np.empty((height, width), saved[key].dtype)
                              for key in saved.files if key != 'native_bbox'}
                assert set(fields) == set(saved.files) - {'native_bbox'}
                for key in fields:
                    fields[key][dest] = saved[key][src]
            filled[dest] = True
            contributors.append(tile['payload'])
    assert fields is not None and len(fields) == 60 and filled.all()
    with np.load(bound(domain['payload']), allow_pickle=False) as saved:
        whole_final = saved['final_domain']
        final = whole_final[box[0]:box[1], box[2]:box[3]].copy()
        edits = {key: saved[key][box[0]:box[1], box[2]:box[3]].copy()
                 for key in EDIT_KEYS}
    make_tiles = original_make_tiles(bound(cfg['inputs']['driver_source']).read_text(encoding='utf-8'))
    labels, owner_of_group, tiles = make_tiles(whole_final, *SHAPE)
    assert tuple(tiles[ti]['bbox']) == tuple(box)
    assert [int(v) for v in tiles[ti]['groups']] == expected_groups
    group_rows = [row for row in mapping['groups'] if row['tile_id'] == ti]
    assert [row['group_id'] for row in group_rows] == expected_groups
    local_labels = labels[box[0]:box[1], box[2]:box[3]]
    own = (local_labels > 0) & (owner_of_group[local_labels] == ti)
    assert np.array_equal(own, np.isin(local_labels, expected_groups))
    assert not (own & ~final).any()
    assert int(own.sum()) == int(counted['counts']['growth']) == sum(row['total_cells'] for row in group_rows)
    with np.load(bound(raw['payload']), allow_pickle=False) as saved:
        sparse = saved['native_index']
    yy, xx = np.mgrid[box[0]:box[1], box[2]:box[3]]
    indices = (yy * SHAPE[1] + xx).ravel()
    positions = np.searchsorted(sparse, indices)
    in_sparse = positions < len(sparse)
    in_sparse[in_sparse] = sparse[positions[in_sparse]] == indices[in_sparse]
    in_sparse = in_sparse.reshape((height, width))
    missing = own & ~in_sparse
    assert int(missing.sum()) == int(counted['counts']['missing']) == sum(row['outside_support_cells'] for row in group_rows)
    assert np.array_equal(fields['driver_protect'], fields['protect'] | fields['saral_design_fixed'])
    protected_owner = own & fields['driver_protect']
    assert not (protected_owner & ~edits['pass_released']).any()
    assert not (own & edits['saral_fixed']).any()
    counts = dict(native_box_cells=int(height*width), source_fields=60,
                  source_tiles=len(contributors), final_domain_in_buffer=int(final.sum()),
                  owned_growth=int(own.sum()), owned_missing=int(missing.sum()),
                  owned_inside_prior_support=int((own & in_sparse).sum()),
                  owner_type0=int((own & (fields['upl_type'] == 0)).sum()),
                  owner_type1=int((own & (fields['upl_type'] == 1)).sum()),
                  owner_type2=int((own & (fields['upl_type'] == 2)).sum()),
                  owner_type3=int((own & (fields['upl_type'] == 3)).sum()),
                  owned_protected_pass_released=int(protected_owner.sum()),
                  buffered_pass_released=int(edits['pass_released'].sum()),
                  buffered_saral_fixed=int(edits['saral_fixed'].sum()))
    payload = report.parent / f'CARRAND_GENERAL_OWNER_{ti:04d}_CONTEXT_v2.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream, **fields, final_domain=final, owner_mask=own,
                            prior_raw_support=in_sparse, native_bbox=np.array(box, np.int32), **edits)
    control = report.parent / f'CARRAND_GENERAL_OWNER_{ti:04d}_CONTEXT_v2.json'
    write_new_json(control, dict(passed=True, inputs=cfg['inputs'], selection=cfg['selection'],
                                 tile_id=ti, group_ids=expected_groups, native_bbox=box,
                                 counts=counts, contributors=contributors,
                                 full_current_source_coverage=True,
                                 original_make_tiles_owner_executed=True,
                                 protected_owned_cells_exactly_pass_released=True,
                                 pass_edits_preserved=True,
                                 prior_support_overlap_accounted=True,
                                 independent_source_check_pending=True,
                                 numerical_preparation_complete=False, raw_growth_complete=False,
                                 payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
                                 scope='Current source, original tile owner, prior-support overlap and final-domain edits; no pre-growth or erosion.'))
    write_new_json(report, dict(passed=True, control=dict(path=control.relative_to(ROOT).as_posix(),
                                                          **file_identity(control))))
