"""Execute original v48 pass-domain edits on the complete current source.

This stops before any numerical growth. The source arrays, initial/final masks,
and pass deltas are retained for an independent whole-sheet check.
"""
import ast
import sys
import numpy as np
from scipy import ndimage

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


SHAPE = (7572, 8192)


def original_pass_function(source):
    tree = ast.parse(source)
    names = {'_smooth01', '_grid_graph', '_geodesic', 'pass_geometry'}
    chosen = [n for n in tree.body if
              (isinstance(n, ast.FunctionDef) and n.name in names) or
              (isinstance(n, ast.Assign) and (283 <= n.lineno <= 325 or n.lineno == 1395))]
    assert {n.name for n in chosen if isinstance(n, ast.FunctionDef)} == names
    assert next(n for n in chosen if isinstance(n, ast.FunctionDef) and n.name == 'pass_geometry').lineno == 1469
    assert any(isinstance(n, ast.Assign) and n.lineno == 1395 for n in chosen)
    ns = dict(np=np, ndimage=ndimage)
    exec(compile(ast.Module(body=chosen, type_ignores=[]), '<bound v48 pass geometry>', 'exec'), ns)
    assert tuple(ns['PASS_CLS']) == (7, 9) and ns['PASS_PAD_PX'] == 36
    return ns['pass_geometry']


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    full = load_json(bound(cfg['inputs']['full_native_control']))
    prior = load_json(bound(cfg['inputs']['initial_domain_control']))
    support_control = load_json(bound(cfg['inputs']['raw_control']))
    held = load_json(bound(cfg['inputs']['held_pass_control']))
    args = load_json(bound(cfg['inputs']['driver_args']))['sheets']['lp']['driver']['args']
    assert all(x['passed'] for x in (full, prior, support_control, held))
    assert '--pass-saddles' in args and held['held_components'] == 22
    cls = np.empty(SHAPE, np.uint8)
    protect = np.empty(SHAPE, bool)
    pcol = np.empty(SHAPE, bool)
    z_rec = np.empty(SHAPE, np.float32)
    zs = np.empty(SHAPE, np.float32)
    u = np.empty(SHAPE, np.float32)
    extra = np.empty(SHAPE, bool)
    upl = np.empty(SHAPE, np.uint8)
    fixed = np.empty(SHAPE, bool)
    for group in full['groups']:
        control = load_json(bound(group['producer_control']))
        for tile in control['tiles']:
            y0, y1, x0, x1 = tile['bbox']
            sl = np.s_[y0:y1, x0:x1]
            with np.load(bound(tile['payload']), allow_pickle=False) as d:
                assert [int(v) for v in d['native_bbox']] == tile['bbox']
                cls[sl] = d['legacy_cls']
                protect[sl] = d['driver_protect']
                pcol[sl] = d['pass_col']
                z_rec[sl] = d['carrand_reference_m'].astype(np.float32)
                zs[sl] = d['z_start'].astype(np.float32)
                u[sl] = d['u_shape']
                extra[sl] = d['lem_extra']
                upl[sl] = d['upl_type']
                fixed[sl] = d['saral_design_fixed']
    initial = ~protect & (u > 0) & (np.isin(cls, (4, 5, 6, 11)) | extra)
    assert int(initial.sum()) == prior['counts']['initial_domain'] == 10996231
    assert not np.any(initial & fixed)
    sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    nt = SGEO.sheet_geom('lp', *SHAPE)
    pass_geometry = original_pass_function(bound(cfg['inputs']['driver_source']).read_text(encoding='utf-8'))
    rows = pass_geometry(cls, protect, pcol, z_rec, zs, nt, 0, 0)
    assert len(rows) == held['held_components'] == 22
    ps_rel = np.zeros(SHAPE, bool)
    ps_crest = np.zeros(SHAPE, bool)
    ps_spur = np.zeros(SHAPE, bool)
    record = []
    for row in rows:
        item = dict(id=int(row['id']), bbox=row['bbox'], px=int(row['px']),
                    skip=row['skip'], mode=row['mode'])
        if row['skip']:
            record.append(item)
            continue
        bs = row['bs']
        cx, cr = row['cx'], row['crest']
        rel = cx & ~cr
        ps_rel[bs] |= rel
        ps_crest[bs] |= cr
        sp = row['spur'] & initial[bs] & ~ps_spur[bs] & ~ps_rel[bs]
        ps_spur[bs] |= sp
        rm = row['rim'] & initial[bs] & ~ps_spur[bs] & ~ps_rel[bs] & ~ps_crest[bs]
        rm &= upl[bs] == 0
        ps_spur[bs] |= rm
        item.update(released_cells=int(rel.sum()), crest_cells=int(cr.sum()),
                    spur_cells=int(sp.sum()), rim_cells=int(rm.sum()))
        record.append(item)
    final = (initial | ps_rel) & ~ps_crest & ~ps_spur
    final &= ~fixed
    with np.load(bound(support_control['payload']), allow_pickle=False) as d:
        index = d['native_index']
    support = np.zeros(final.size, bool)
    support[index] = True
    support = support.reshape(SHAPE)
    counts = dict(initial=int(initial.sum()), final=int(final.sum()),
                  released=int(ps_rel.sum()), crest=int(ps_crest.sum()),
                  held_spur_and_rim=int(ps_spur.sum()), fixed=int(fixed.sum()),
                  final_inside_support=int(np.count_nonzero(final & support)),
                  final_outside_support=int(np.count_nonzero(final & ~support)))
    payload = report.parent / 'CARRAND_FINAL_GROWTH_DOMAIN_v1.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream, initial_domain=initial, final_domain=final,
                            pass_released=ps_rel, pass_crest=ps_crest,
                            pass_held_spur_rim=ps_spur, saral_fixed=fixed)
    assert payload.stat().st_size < 256*1048576
    dest = report.parent / 'CARRAND_FINAL_GROWTH_DOMAIN_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
                              native_shape=list(SHAPE), passes=record, counts=counts,
                              payload=dict(path=payload.relative_to(ROOT).as_posix(),
                                           **file_identity(payload)),
                              original_pass_geometry_executed=True,
                              original_domain_order_applied=True,
                              independently_verified=False,
                              raw_complement_complete=False, whole_fits_complete=False,
                              scope='Original v48 pass-domain and fixed-Saral mask only; no numerical growth or terrain fit.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
