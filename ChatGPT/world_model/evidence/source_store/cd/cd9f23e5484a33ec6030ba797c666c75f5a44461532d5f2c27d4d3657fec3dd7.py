"""Retain the exact current source and final mask around type-2 tile28."""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound

BOX = (3300, 3664, 4385, 4855)
CORE = (3380, 3584, 4465, 4775)


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    full = load_json(bound(cfg['inputs']['full_native_control']))
    domain = load_json(bound(cfg['inputs']['final_domain_control']))
    tile = load_json(bound(cfg['inputs']['tile_context']))
    assert full['passed'] and domain['passed'] and tile['passed']
    assert tile['tile_id'] == 28 and tile['native_bbox'] == list(CORE)
    height, width = BOX[1]-BOX[0], BOX[3]-BOX[2]
    filled = np.zeros((height, width), bool)
    fields = None
    contributors = []
    for batch in full['groups']:
        control = load_json(bound(batch['producer_control']))
        for source_tile in control['tiles']:
            y0, y1, x0, x1 = source_tile['bbox']
            iy0, iy1 = max(y0, BOX[0]), min(y1, BOX[1])
            ix0, ix1 = max(x0, BOX[2]), min(x1, BOX[3])
            if iy0 >= iy1 or ix0 >= ix1:
                continue
            dest = np.s_[iy0-BOX[0]:iy1-BOX[0], ix0-BOX[2]:ix1-BOX[2]]
            source = np.s_[iy0-y0:iy1-y0, ix0-x0:ix1-x0]
            assert not filled[dest].any()
            with np.load(bound(source_tile['payload']), allow_pickle=False) as saved:
                assert saved['native_bbox'].tolist() == source_tile['bbox']
                if fields is None:
                    fields = {key: np.empty((height, width), saved[key].dtype)
                              for key in saved.files if key != 'native_bbox'}
                assert set(fields) == set(saved.files)-{'native_bbox'}
                for key in fields:
                    fields[key][dest] = saved[key][source]
            filled[dest] = True
            contributors.append(source_tile['payload'])
    assert fields is not None and len(fields) == 60 and filled.all()
    with np.load(bound(domain['payload']), allow_pickle=False) as saved:
        final = saved['final_domain'][BOX[0]:BOX[1], BOX[2]:BOX[3]].copy()
        edits = {key: saved[key][BOX[0]:BOX[1], BOX[2]:BOX[3]].copy()
                 for key in ('pass_released', 'pass_crest', 'pass_held_spur_rim', 'saral_fixed')}
    assert not edits['saral_fixed'].any()
    assert not any((fields['upl_type'] > 0)[mask].any() for mask in edits.values())
    inherited_held_in_domain = final & fields['driver_protect'] & ~edits['pass_released']
    assert not inherited_held_in_domain.any()
    assert np.array_equal(fields['driver_protect'], fields['protect'] | fields['saral_design_fixed'])
    payload = report.parent / 'CARRAND_TILE28_HALO_v2.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream, **fields, final_domain=final,
                            native_bbox=np.array(BOX, np.int32),
                            **edits)
    assert payload.stat().st_size < 256*1048576
    control = report.parent / 'CARRAND_TILE28_HALO_v2.json'
    write_new_json(control, dict(passed=True, inputs=cfg['inputs'], native_bbox=list(BOX),
                                 core_bbox=list(CORE), source_fields=len(fields),
                                 source_tiles=len(contributors), contributors=contributors,
                                 final_domain_cells=int(final.sum()),
                                 type2_cells=int((final & (fields['upl_type'] == 2)).sum()),
                                 pass_edits={key:int(value.sum()) for key,value in edits.items()},
                                 inherited_held_in_domain=0,
                                 pass_edits_disjoint_from_transient_upland=True,
                                 payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
                                 numerical_preparation_complete=False,
                                 scope='Verified native source and final mask within an 80-cell halo around tile28; no erosion or fit.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=control.relative_to(ROOT).as_posix(),
                                             **file_identity(control))))

