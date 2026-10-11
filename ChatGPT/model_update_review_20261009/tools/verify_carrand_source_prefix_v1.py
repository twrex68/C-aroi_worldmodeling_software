"""Independent source oracles and saved readback for family, gaps and fabric."""
import ast
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from scipy import ndimage as ndi
import carrand_family_warp_v1 as warp
import build_carrand_families_v1 as families
import build_carrand_enclosed_holes_v1 as holes
import carrand_source_context_v1 as context
import inventory_carrand_v4 as inventory
import inspect_carrand_source_support_v1 as reader
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_source_prefix_verification_v1.json'


class ArrayRows:
    def __init__(self, arrays):
        self.arrays = arrays; self.shape = arrays['cls'].shape; self.y = 0
    def rows(self, count):
        out = {k: a[self.y:self.y+count] for k, a in self.arrays.items()}; self.y += count
        return out
    def close(self):
        if self.y != self.shape[0]:
            raise ValueError('Fixture rows not fully consumed')


def source_blocks(path):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    def has_assign(n, name):
        return isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)
    start = next(i for i, n in enumerate(main.body) if has_assign(n, 'HOLE_MAX_KM2'))
    end = next(i for i, n in enumerate(main.body) if has_assign(n, 'z13c'))
    gap_nodes = [n for n in main.body[start:end] if not isinstance(n, ast.Delete)]
    start = next(i for i, n in enumerate(main.body) if has_assign(n, 'fallback'))
    family_nodes = main.body[start:start+3]
    block_func = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'blocks_to_px')
    return (compile(ast.Module(gap_nodes, []), str(path)+'[gap-oracle]', 'exec'),
            compile(ast.Module(family_nodes, []), str(path)+'[family-oracle]', 'exec'),
            compile(ast.Module([block_func], []), str(path)+'[block-oracle]', 'exec'))


def worker(report):
    cfg = load_json(PROFILE); paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input '+k)
    raw = load_json(paths['context']); geom = load_json(paths['provinces']); fam = load_json(paths['families'])
    gap = load_json(paths['holes']); prefix = load_json(paths['prefix']); initial = load_json(paths['initial']); starts = load_json(paths['starts'])
    checks = []
    def check(name, value, **metrics):
        checks.append(dict(check=name, passed=bool(value), **metrics))
    for name, data in [('family', fam), ('gap', gap), ('prefix', prefix)]:
        check(name+'_producer_checks', all(c['passed'] for c in data['checks']))
    gap_code, family_code, block_code = source_blocks(paths['source'])
    api = families.source_api(paths['source']); dy, dx = geom['dy_km'], geom['dx_km']; cell_area = dy*dx
    # Original source on a whole fixture: several small enclosed gaps, an
    # oversized closed basin, a water-connected gap and diagonal seam links.
    cls = np.full((84, 96), 4, np.uint8); lid = np.zeros(cls.shape, np.int32); bits = np.zeros(cls.shape, np.uint8)
    cls[5:9, 5:9] = 12; cls[9:12, 9:12] = 11
    cls[17:20, 23:26] = 12; cls[18, 26] = 0
    cls[40:67, 45:73] = 11; cls[63:65, 10:12] = 12
    cls[75:80, 80:84] = 12; cls[80, 82] = 3; lid[80, 82] = 1
    protect = ((bits & np.uint8(0xBF)) > 0) | np.isin(cls, (0, 1, 2, 3)) | (lid > 0)
    scope = dict(np=np, ndimage=ndi, cls=cls, lake_id=lid, protect=protect, dy=dy, dx=dx,
                 a=SimpleNamespace(hole_max_margin_km2=1000.))
    exec(gap_code, scope)
    for rows in (1, 7, 13, 64):
        stats, labels, masks = holes.scan(ArrayRows(dict(cls=cls, lake_id=lid, protect=bits)), [[0, 84, 0, 96]], cell_area, 1000., rows)
        check('whole_source_gap_labels_rows_'+str(rows), np.array_equal(labels[0], scope['labh']))
        check('whole_source_gap_decisions_rows_'+str(rows), np.array_equal(masks[0], scope['hole_enc']))
    # Edge-padded block lookup and nearest-family ties against the actual
    # unmodified helper/whole-array distance transform.
    bs = dict(np=np, BLOCK=api['BLOCK']); exec(block_code, bs)
    blocks = np.arange(6, dtype=np.uint8).reshape(2, 3); yy, xx = np.indices((211, 317))
    check('block_padding_original', np.array_equal(families.block_lookup(blocks, yy, xx), bs['blocks_to_px'](blocks, 211, 317)))
    tc = np.zeros((73, 91), np.uint8); owner = np.zeros_like(tc, dtype=np.int16)
    for y, x, rid in [(30, 30, 1), (30, 40, 2), (40, 35, 3), (28, 28, 2), (18, 77, 1)]:
        tc[y, x] = 4; owner[y, x] = rid
    ruled = {1: 1, 2: 10, 3: 18}; reach = 18.
    fr = np.zeros(tc.shape, np.uint8)
    for rid, code in ruled.items():
        fr[(tc == 4) & (owner == rid)] = code
    distances, (ry, rx) = ndi.distance_transform_edt(fr == 0, sampling=(dy, dx), return_indices=True)
    whole = dict(within_range_reach=distances <= reach,
        nearest_family=np.where(distances <= reach, fr[ry, rx], 0),
        nearest_range_id=np.where(distances <= reach, owner[ry, rx], 0),
        range_distance_within_reach_km=np.where(distances <= reach, distances, np.inf))
    box = [19, 53, 17, 54]; sb = (slice(box[0], box[1]), slice(box[2], box[3]))
    actual = families.within_reach(tc[sb], owner[sb], ruled, dy, dx, reach)
    inner = (slice(11, 17), slice(13, 26)); outer = (slice(30, 36), slice(30, 43))
    for key in whole:
        check('whole_source_nearest_'+key, np.array_equal(actual[key][inner], whole[key][outer]))
    # Whole-native partition invariance for component decisions, with a
    # different strip height. The small oracle above is the independent path.
    source = context.Members({'cls': (paths['partition'], 'cls'), 'lake_id': (paths['partition'], 'lake_id'), 'protect': (paths['aux'], 'protect')})
    stats, labels, masks = holes.scan(source, [w['bbox'] for w in raw['windows']], cell_area, 1000., 113)
    check('global_gap_components_alternate_strips', stats['components'] == gap['components'] and stats['accepted_labels'] == gap['accepted_labels'])
    # Re-evaluate both full native seeded fields using different strip
    # boundaries and reversed request order. No cropped normalization.
    boxes = [w['bbox'] for w in reversed(raw['windows'])]; values = {}
    for axis in ('y', 'x'):
        native, _ = warp.warp_axis(raw['native_shape'], dy, dx, 25., 120., 'lp', axis, boxes, rows=97)
        values[axis] = dict(zip([w['id'] for w in reversed(raw['windows'])], native))
    with np.load(paths['district_data'], allow_pickle=False) as f:
        district = f['district']
    with np.load(paths['structure'], allow_pickle=False) as f:
        coherence = f['coherence'].astype(np.float32)
    summaries = []
    for win, lab, mask in zip(raw['windows'], labels, masks):
        name = win['id']; r = families.payload(win)
        ff = families.payload(next(w for w in fam['windows'] if w['id'] == name))
        gg = families.payload(next(w for w in gap['windows'] if w['id'] == name))
        out = families.payload(next(w for w in prefix['windows'] if w['id'] == name))
        ini = families.payload(next(w for w in initial['windows'] if w['id'] == name))
        seeded = families.payload(next(w for w in starts['windows'] if w['id'] == name))
        check(name+'_registered_fields', all(np.array_equal(d['native_bbox'], win['bbox']) for d in (ff, gg, out, ini, seeded)))
        check(name+'_global_gap_readback', np.array_equal(lab, gg['source_hole_component']) and np.array_equal(mask, gg['hole_enclosed']) and np.array_equal(mask, out['hole_enclosed']))
        b = win['bbox']; yy, xx = np.mgrid[b[0]:b[1], b[2]:b[3]]
        lookup_y = np.clip(np.rint(yy+values['y'][name]/dy), 0, raw['native_shape'][0]-1).astype(np.intp)
        lookup_x = np.clip(np.rint(xx+values['x'][name]/dx), 0, raw['native_shape'][1]-1).astype(np.intp)
        check(name+'_native_warp_lookup_alternate_strips', np.array_equal(lookup_y, ff['warp_lookup_y']) and np.array_equal(lookup_x, ff['warp_lookup_x']))
        dfam = district[np.minimum(yy//96, district.shape[0]-1), np.minimum(xx//96, district.shape[1]-1)]
        bg = district[np.minimum(lookup_y//96, district.shape[0]-1), np.minimum(lookup_x//96, district.shape[1]-1)]
        cls = r['cls']; stamp = np.isin(cls, (4, 5, 6)); protected = ini['source_protect']
        fscope = dict(np=np, dfam=dfam, dfam_bg=bg, rng_c=cls == 4, mtn_all=stamp,
            MOUNTAIN_FAMILY_CODES=api['MOUNTAIN_FAMILY_CODES'], fam_rng=ff['ruled_range_family'],
            d_r=ff['range_distance_within_reach_km'], LONE_REACH_KM=400., fam_near=ff['nearest_family'])
        exec(family_code, fscope)
        check(name+'_original_family_assignments', np.array_equal(fscope['family'], ff['family']) and np.array_equal(ff['family'], out['family_before_margins']))
        coh = np.clip(coherence[np.minimum(yy//96, coherence.shape[0]-1), np.minimum(xx//96, coherence.shape[1]-1)], 0, 1)
        expected_u = np.zeros(cls.shape, float)
        for kind, code in (('lone_stamp', 5), ('hill_stamp', 6)):
            for component in raw['components'][kind]['records']:
                m = (cls == code) & (r[kind+'_label'] == component['label'])
                x = np.clip((r['z13'][m].astype(float)-component['z13_min'])/max(component['z13_max']-component['z13_min'], 1.), 0, 1)
                expected_u[m] = .15+.85*x**1.5 if code == 5 else .3*(.15+.85*x)
        fm = stamp & np.isin(ff['family'], (1, 8, 10, 11))
        expected_u[fm] *= 1.+.12*out['fabric_clipped_2'][fm].astype(float)*(.5+.5*coh[fm].astype(float))
        expected_u[protected] = 0.
        error = float(np.max(np.abs(expected_u-out['u_before_margins'])))
        check(name+'_fabric_from_raw_component_reductions', error <= 1e-6, max_abs_u=error)
        expected_acc = np.zeros(cls.shape, np.float32); expected_dm = np.ones(cls.shape, np.float32); expected_k = np.ones(cls.shape, np.float32)
        for code, row in api['CARVE'].items():
            m = (cls == 5) & (ff['family'] == code); expected_acc[m] = row[0]; expected_dm[m] = row[1]
        expected_acc[cls == 6] = 10.; expected_dm[cls == 6] = 1.3; expected_k[cls == 6] = 2.
        expected_acc[protected] = 0.; expected_dm[protected] = 1.; expected_k[protected] = 1.
        check(name+'_carving_parameters', np.array_equal(expected_acc, out['acc_crit_km2_before_margins']) and np.array_equal(expected_dm, out['d_mult_before_margins']) and np.array_equal(expected_k, out['k_before_margins']))
        check(name+'_seed_and_ceiling_preserved', np.array_equal(out['z_start_before_margins'], seeded['z_start_before_uplands']) and np.array_equal(out['ceiling_before_margins'], ini['ceiling_before_uplands']))
        summaries.append(dict(id=name, pending_gap_cells=int(mask.sum()), stamp_cells=int(stamp.sum())))
    check('incomplete_stage_explicit', not prefix['runnable_uplift_field'] and not prefix['fresh_stage_c_complete'] and not prefix['terrain_adopted'])
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks, windows=summaries, inputs=cfg['inputs'],
        scope='Original source family/gap/block oracles, whole-native alternate-strip warp and gap replay, and independent source-prefix readback. Pending margin/upland/final datum carry and terrain are excluded.'))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker, extra_sources=(Path(warp.__file__), Path(families.__file__),
        Path(holes.__file__), Path(context.__file__), Path(inventory.__file__), Path(reader.__file__))))
