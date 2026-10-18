"""Retain a type-2 growth box with the exact original multi-group owner."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from map_carrand_initial_driver_tiles_v1 import original_make_tiles

BOX = (3380, 3584, 4465, 4775)
TILE_ID = 28
GROUP_IDS = (240,)
SHAPE = (7572, 8192)


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    full = load_json(bound(cfg['inputs']['full_native_control']))
    mapping = load_json(bound(cfg['inputs']['final_tile_map']))
    domain = load_json(bound(cfg['inputs']['final_domain_control']))
    raw = load_json(bound(cfg['inputs']['raw_control']))
    assert all(d['passed'] for d in (full, mapping, domain, raw))
    row = next(t for t in mapping['affected_tile_boxes'] if t['tile_id'] == TILE_ID)
    groups=[g for g in mapping['groups'] if g['tile_id']==TILE_ID]
    assert row['bbox'] == list(BOX) and row['group_ids'] == list(GROUP_IDS)
    assert {g['group_id'] for g in groups}==set(GROUP_IDS)
    assert sum(g['total_cells'] for g in groups)==sum(g['outside_support_cells'] for g in groups)==22182
    height, width = BOX[1]-BOX[0], BOX[3]-BOX[2]
    filled = np.zeros((height, width), bool)
    fields = None
    contributors = []
    for batch in full['groups']:
        control = load_json(bound(batch['producer_control']))
        for tile in control['tiles']:
            y0, y1, x0, x1 = tile['bbox']
            iy0, iy1 = max(y0, BOX[0]), min(y1, BOX[1])
            ix0, ix1 = max(x0, BOX[2]), min(x1, BOX[3])
            if iy0 >= iy1 or ix0 >= ix1:
                continue
            dest = np.s_[iy0-BOX[0]:iy1-BOX[0], ix0-BOX[2]:ix1-BOX[2]]
            source = np.s_[iy0-y0:iy1-y0, ix0-x0:ix1-x0]
            assert not filled[dest].any()
            with np.load(bound(tile['payload']), allow_pickle=False) as saved:
                assert saved['native_bbox'].tolist() == tile['bbox']
                if fields is None:
                    fields = {key: np.empty((height, width), saved[key].dtype)
                              for key in saved.files if key != 'native_bbox'}
                assert set(fields) == set(saved.files)-{'native_bbox'}
                for key in fields:
                    fields[key][dest] = saved[key][source]
            filled[dest] = True
            contributors.append(tile['payload'])
    assert fields is not None and len(fields) == 60 and filled.all()
    with np.load(bound(domain['payload']), allow_pickle=False) as saved:
        complete_final=saved['final_domain']
        final = complete_final[BOX[0]:BOX[1], BOX[2]:BOX[3]].copy()
        edits = {key: saved[key][BOX[0]:BOX[1], BOX[2]:BOX[3]]
                 for key in ('pass_released', 'pass_crest', 'pass_held_spur_rim', 'saral_fixed')}
    assert not any(mask.any() for key, mask in edits.items() if key != 'saral_fixed')
    assert int(final.sum())==28484
    make_tiles=original_make_tiles(bound(cfg['inputs']['driver_source']).read_text(encoding='utf-8'))
    labels,owner_of_group,tiles=make_tiles(complete_final,*SHAPE)
    assert tuple(tiles[TILE_ID]['bbox'])==BOX and set(tiles[TILE_ID]['groups'])==set(GROUP_IDS)
    local=labels[BOX[0]:BOX[1],BOX[2]:BOX[3]]
    own=(owner_of_group[local]==TILE_ID)&(local>0)
    assert int(own.sum())==22182 and np.array_equal(own,np.isin(local,GROUP_IDS))
    with np.load(bound(raw['payload']), allow_pickle=False) as saved:
        sparse = saved['native_index']
    yy, xx = np.mgrid[BOX[0]:BOX[1], BOX[2]:BOX[3]]
    idx = (yy*SHAPE[1]+xx).ravel()
    pos = np.searchsorted(sparse, idx)
    found = pos < len(sparse)
    found[found] = sparse[pos[found]] == idx[found]
    assert not found.reshape(final.shape)[own].any()
    assert (fields['upl_type'][own] == 2).any()
    assert np.array_equal(fields['driver_protect'],
                          fields['protect'] | fields['saral_design_fixed'])
    assert not (final & fields['driver_protect']).any()
    payload = report.parent / 'CARRAND_TILE28_CONTEXT_v1.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream, **fields, final_domain=final,owner_mask=own,
                            native_bbox=np.array(BOX, np.int32))
    assert payload.stat().st_size < 256*1048576
    counts = dict(final_domain_in_buffer=int(final.sum()),owned_growth=int(own.sum()),source_fields=len(fields),
                  source_tiles=len(contributors), outside_sparse_support_owned=int((own & ~found.reshape(final.shape)).sum()),
                  upland_cells=int((final & (fields['upl_type'] > 0)).sum()),
                  owned_type2_cells=int((own & (fields['upl_type'] == 2)).sum()),
                  stamped_cells=int((final & np.isin(fields['legacy_cls'], (5, 6))).sum()),
                  fixed_cells=int(edits['saral_fixed'].sum()),
                  land_cells=int((final & np.isin(fields['legacy_cls'], (4, 5, 6, 11))).sum()))
    control = report.parent / 'CARRAND_TILE28_CONTEXT_v1.json'
    write_new_json(control, dict(passed=True, inputs=cfg['inputs'], tile_id=TILE_ID,
                                 group_ids=list(GROUP_IDS), native_bbox=list(BOX), counts=counts,
                                 contributors=contributors, full_source_coverage=True,
                                 pass_edits_absent=True, original_group_complete=True,
                                 original_make_tiles_owner_executed=True,
                                 independent_source_check_pending=True,
                                 numerical_preparation_complete=False, raw_growth_complete=False,
                                 payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
                                 scope='Immutable current native source and final-domain tile only; no erosion or terrain fit.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=control.relative_to(ROOT).as_posix(),
                                             **file_identity(control))))


