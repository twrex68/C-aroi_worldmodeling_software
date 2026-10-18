"""Fresh-process source reconstruction and pass-mask verification."""
import sys
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from build_carrand_final_growth_domain_v1 import SHAPE, original_pass_function


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    full = load_json(bound(cfg['inputs']['full_native_control']))
    candidate = load_json(bound(cfg['inputs']['candidate_control']))
    raw = load_json(bound(cfg['inputs']['raw_control']))
    assert full['passed'] and candidate['passed'] and raw['passed']
    cls = np.empty(SHAPE, np.uint8)
    protect = np.empty(SHAPE, bool)
    pcol = np.empty(SHAPE, bool)
    z_rec = np.empty(SHAPE, np.float32)
    zs = np.empty(SHAPE, np.float32)
    u = np.empty(SHAPE, np.float32)
    extra = np.empty(SHAPE, bool)
    upl = np.empty(SHAPE, np.uint8)
    fixed = np.empty(SHAPE, bool)
    source_protect_exact = true_fixed = True
    tiles = 0
    for group in full['groups']:
        control = load_json(bound(group['producer_control']))
        for tile in control['tiles']:
            y0, y1, x0, x1 = tile['bbox']
            sl = np.s_[y0:y1, x0:x1]
            with np.load(bound(tile['payload']), allow_pickle=False) as d:
                assert [int(v) for v in d['native_bbox']] == tile['bbox']
                source_protect_exact &= bool(np.array_equal(d['driver_protect'],
                                                             d['protect'] | d['saral_design_fixed']))
                true_fixed &= bool(np.array_equal(d['saral_design_fixed'],
                                                  d['carrand_selected_water'] | d['saral_fixed_bank']))
                cls[sl] = d['legacy_cls']
                protect[sl] = d['protect'] | d['saral_design_fixed']
                pcol[sl] = d['pass_col']
                z_rec[sl] = d['carrand_reference_m'].astype(np.float32)
                zs[sl] = d['z_start'].astype(np.float32)
                u[sl] = d['u_shape']
                extra[sl] = d['lem_extra']
                upl[sl] = d['upl_type']
                fixed[sl] = d['saral_design_fixed']
            tiles += 1
    assert tiles == 1920 and source_protect_exact and true_fixed
    initial = ~protect & (u > 0) & (np.isin(cls, (4, 5, 6, 11)) | extra)
    sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    fn = original_pass_function(bound(cfg['inputs']['driver_source']).read_text(encoding='utf-8'))
    rows = fn(cls, protect, pcol, z_rec, zs, SGEO.sheet_geom('lp', *SHAPE), 0, 0)
    assert len(rows) == len(candidate['passes']) == 22
    released = np.zeros(SHAPE, bool)
    crest = np.zeros(SHAPE, bool)
    spur_rim = np.zeros(SHAPE, bool)
    for row, saved in zip(rows, candidate['passes']):
        assert [int(row['id']), row['bbox'], int(row['px']), row['skip'], row['mode']] == [
            saved['id'], saved['bbox'], saved['px'], saved['skip'], saved['mode']]
        if row['skip']:
            continue
        bs = row['bs']
        rel = row['cx'] & ~row['crest']
        released[bs] |= rel
        crest[bs] |= row['crest']
        sp = row['spur'] & initial[bs] & ~spur_rim[bs] & ~released[bs]
        spur_rim[bs] |= sp
        rm = row['rim'] & initial[bs] & ~spur_rim[bs] & ~released[bs] & ~crest[bs]
        rm &= upl[bs] == 0
        spur_rim[bs] |= rm
        assert [int(rel.sum()), int(row['crest'].sum()), int(sp.sum()), int(rm.sum())] == [
            saved['released_cells'], saved['crest_cells'], saved['spur_cells'], saved['rim_cells']]
    final = (initial | released) & ~crest & ~spur_rim & ~fixed
    with np.load(bound(candidate['payload']), allow_pickle=False) as d:
        masks = dict(initial_domain=initial, final_domain=final,
                     pass_released=released, pass_crest=crest,
                     pass_held_spur_rim=spur_rim, saral_fixed=fixed)
        checks = {name: bool(np.array_equal(d[name], value)) for name, value in masks.items()}
        checks['payload_keys_exact'] = set(d.files) == set(masks)
    assert all(checks.values())
    with np.load(bound(raw['payload']), allow_pickle=False) as d:
        index = d['native_index']
    inside = int(final.ravel()[index].sum())
    outside = int(final.sum()) - inside
    assert inside == candidate['counts']['final_inside_support']
    assert outside == candidate['counts']['final_outside_support']
    dest = report.parent / 'CARRAND_FINAL_GROWTH_DOMAIN_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
                              checks=dict(checks, source_protect_exact=source_protect_exact,
                                          fixed_controls_exact=true_fixed,
                                          original_pass_rows_reexecuted=True,
                                          per_pass_counts_exact=True,
                                          final_support_partition_exact=True),
                              tiles=tiles, pass_complexes=len(rows),
                              final_domain_cells=int(final.sum()),
                              final_outside_support_cells=outside,
                              final_domain_independently_verified=True,
                              raw_complement_complete=False, whole_fits_complete=False,
                              scope='Fresh full-sheet v48 pass/domain reproduction; no raw growth, fitted terrain or hydrology.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
