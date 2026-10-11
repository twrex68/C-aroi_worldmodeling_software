"""Independent saved-field checks and complete original margin-block oracles."""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import build_carrand_gap_fields_v1 as candidate
import carrand_gap_source_v1 as sample
import build_carrand_families_v1 as families
import carrand_source_context_v1 as context
import carrand_source_noise_v1 as noise_base
import cearoi_noise_v1 as legacy
import cearoi_seeds_v1 as seeds
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_gap_verified_v1.json'


def original_margin(path):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    def assignment(n, name):
        return isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)
    first = next(i for i, n in enumerate(main.body) if assignment(n, 'marg'))
    last = next(i for i, n in enumerate(main.body) if assignment(n, 'margin_rep'))
    return compile(ast.Module(main.body[first:last], []), str(path)+'[complete-margin-oracle]', 'exec')


def worker(report):
    cfg = load_json(PROFILE); paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input '+k)
    checks = []
    def check(name, value, **measure):
        checks.append(dict(check=name, passed=bool(value), **measure))
    docs = {k: load_json(paths[k]) for k in ('fields', 'prefix', 'gap_context', 'source_range', 'gap_noise', 'context', 'starts')}
    oracle = original_margin(paths['source']); smoothstep = sample.range_api(paths['source'])['smoothstep']
    for cls_gap in (11, 12):
        shape = (103, 507); rng = np.random.default_rng(731+cls_gap)
        cls = np.full(shape, 12, np.uint8); cls[25:78, 14:29] = 4
        enc = np.zeros(shape, bool); enc[49:52, 450:453] = True; cls[enc] = cls_gap
        rc = cls == 4; owner = np.where(rc, 3, 0); family = np.where(rc, 1, 7).astype(np.uint8)
        u = np.where(rc, rng.uniform(.1, .8, shape), 0.).astype(np.float32)
        k = np.where(rc, rng.uniform(.8, 1.2, shape), 1.).astype(np.float32)
        acc = np.where(rc, 10., 0.).astype(np.float32); dm = np.ones(shape, np.float32)
        ceiling = np.where(rc, 1700., np.inf).astype(np.float32)
        reference = rng.uniform(30., 160., shape).astype(np.float32)
        seed = legacy.value_noise(shape, 3., 'lp', 'uplift_field_v2', 'seed', octaves=2).astype(np.float32)
        margin = legacy.value_noise(shape, 6./2., 'lp', 'uplift_field_v7', 'margin_start', octaves=2).astype(np.float32)
        margin = (margin-margin.mean())/max(float(margin.std()), 1e-9)
        _, (ny, nx) = ndi.distance_transform_edt(~rc, sampling=(2., 2.), return_indices=True)
        expected = []
        for y, x in zip(*np.nonzero(enc)):
            iy, ix = ny[y, x], nx[y, x]
            src = dict(u_after_fabric=u[iy, ix], k_mult=k[iy, ix], acc_crit_km2=acc[iy, ix], d_mult=dm[iy, ix], family=family[iy, ix], ceiling_m=ceiling[iy, ix])
            expected.append(candidate.distant_gap_values(src, reference[y, x], seed[y, x], margin[y, x]))
        scope = dict(np=np, ndimage=ndi, cls=cls, protect=np.zeros(shape, bool), hole_enc=enc, rng_c=rc,
            owner=owner, family=family, u=u, k=k, acc=acc, dm=dm, ceiling=ceiling, z_rec=reference,
            zs=reference.copy(), dfam_bg=np.full(shape, 7, np.uint8), ruled={3:dict(family_code=1, front_bearing_deg=90.)},
            H=shape[0], W=shape[1], dy=2., dx=2., px=2., slug='lp', smoothstep=smoothstep, NZ=legacy, noise5=5.*seed)
        exec(oracle, scope)
        mapping = dict(u='u', k='k', acc_crit_km2='acc', d_mult='dm', family='family', ceiling='ceiling', z_start='zs')
        for key, target in mapping.items():
            proposed = np.array([v[key] for v in expected]); actual = scope[target][enc]
            err = float(np.max(np.abs(actual.astype(float)-proposed.astype(float))))
            check(f'original_complete_margin_class{cls_gap}_{key}', err <= (2e-5 if key == 'z_start' else 1e-7), max_abs=err)
        check(f'original_complete_margin_class{cls_gap}_lem_domain', np.array_equal(scope['lem_extra'], enc & (cls == 12)))
    # Full source scan with different native strip boundaries. All nearest
    # candidates must be unique, so no unstated EDT tie convention is needed.
    ctx = docs['gap_context']; pts = ctx['points']; h, w = ctx['native_shape']
    best = np.full(len(pts), np.inf); ties = np.zeros(len(pts), np.int64); found = [None]*len(pts)
    stream = context.Members({'cls': (paths['partition'], 'cls')})
    for y0 in range(0, h, 97):
        a = stream.rows(min(97, h-y0)); yy, xx = np.nonzero(a['cls'] == 4); yy += y0
        if not len(yy):
            continue
        for i, p in enumerate(pts):
            sq = ((yy-p['y'])*ctx['dy_km'])**2+((xx-p['x'])*ctx['dx_km'])**2
            low = float(sq.min()); at = np.flatnonzero(sq == low)
            if low < best[i]:
                best[i] = low; ties[i] = len(at); found[i] = (int(yy[at[0]]), int(xx[at[0]]))
            elif low == best[i]:
                ties[i] += len(at)
    stream.close()
    check('independent_full_native_nearest_unique', all(ties[i] == 1 and found[i] == (p['nearest_y'], p['nearest_x']) and abs(np.sqrt(best[i])-p['distance_km']) < 1e-10 for i, p in enumerate(pts)))
    # Alternative array layout for complete-range anisotropic noise; original
    # uses mgrid, this computes coordinates through broadcasting.
    src = docs['source_range']; b = src['complete_owner_bbox']; height, width = b[1]-b[0], b[3]-b[2]
    api = families.source_api(paths['source']); cv = api['CARVE'][src['family']]
    wl = 20./((ctx['dy_km']+ctx['dx_km'])/2.); pad = int(3*wl)+8
    field = ndi.gaussian_filter(seeds.rng(20260918, 'lp', 'uplift_field_v2', 'carve', 3).standard_normal((height+2*pad, width+2*pad)).astype(np.float32), max(wl/4., .8))
    angle = np.radians(src['axis_bearing_deg']+90.); ey, ex = -np.cos(angle), np.sin(angle)
    yy = np.arange(height, dtype=np.float32)[:, None]-height/2.; xx = np.arange(width, dtype=np.float32)[None, :]-width/2.
    mapped = ndi.map_coordinates(field, [-yy*ex+xx*ey+height/2.+pad, (yy*ey+xx*ex)/cv[3]+width/2.+pad], order=1, mode='reflect')
    mapped = (mapped-mapped.mean())/max(float(mapped.std()), 1e-9)
    for s in src['samples']:
        actual = float(mapped[s['y']-b[0], s['x']-b[2]])
        check('independent_complete_anisotropic_source', abs(actual-s['anisotropic_noise']) <= 2e-6, max_abs=abs(actual-s['anisotropic_noise']))
    del field, yy, xx, mapped
    boxes = [r['bbox'] for r in docs['gap_noise']['windows']]
    replay = sample.sample_normalized(docs['gap_noise']['noise'], boxes)
    for row, actual in zip(docs['gap_noise']['windows'], replay):
        expected = families.payload(row)['margin_start_clipped_2']; err = float(np.max(np.abs(expected-actual)))
        check(row['id']+'_native_start_noise_replay', err <= 2e-6, max_abs_noise_units=err)
    by_point = {(s['y'], s['x']): s for s in src['samples']}
    for row in docs['fields']['windows']:
        name = row['id']; after = families.payload(row)
        before = families.payload(next(r for r in docs['prefix']['windows'] if r['id'] == name))
        raw = families.payload(next(r for r in docs['context']['windows'] if r['id'] == name)); gap = before['hole_enclosed']
        check(name+'_all_other_cells_exact', all(np.array_equal(v[~gap], after[k.replace('_before_margins', '_before_uplands')][~gap]) for k, v in before.items() if k != 'native_bbox'))
        check(name+'_registration_exact', np.array_equal(after['native_bbox'], before['native_bbox']))
        check(name+'_lem_extra_exact', np.array_equal(after['lem_extra_before_uplands'], gap & (raw['cls'] == 12)))
        if not gap.any():
            continue
        nz = families.payload(next(r for r in docs['gap_noise']['windows'] if r['id'] == name))['margin_start_clipped_2']
        seed = families.payload(next(r for r in docs['starts']['windows'] if r['id'] == name))['seed_noise']
        expected = {k: [] for k in ('u', 'k', 'acc_crit_km2', 'd_mult', 'family', 'ceiling', 'z_start')}
        for pt in pts:
            if pt['window'] != name:
                continue
            s = by_point[pt['nearest_y'], pt['nearest_x']]; y, x = pt['y']-row['bbox'][0], pt['x']-row['bbox'][2]
            expected['u'].append(np.float32(.85*np.float32(s['u_after_fabric'])))
            for k, sk in [('k', 'k_mult'), ('acc_crit_km2', 'acc_crit_km2'), ('d_mult', 'd_mult'), ('family', 'family'), ('ceiling', 'ceiling_m')]:
                expected[k].append(s[sk])
            expected['z_start'].append(np.float32(float(raw['reference'][y, x])+np.float32(5.*seed[y, x])+np.float32(15.*nz[y, x])))
        for k, values in expected.items():
            actual = after[k+'_before_uplands'][gap]; error = float(np.max(np.abs(actual.astype(float)-np.asarray(values, float))))
            check(name+'_saved_gap_'+k, error <= (5e-5 if k == 'z_start' else 1e-7), max_abs=error)
        check(name+'_gap_not_water_or_protected', not np.any((raw['lake_id'] > 0)[gap]) and not np.any(after['source_protect'][gap]))
    check('source_prefix_complete_only_through_margins', docs['fields']['margin_gap_pass_complete_for_windows'] and not docs['fields']['fresh_stage_c_complete'] and not docs['fields']['runnable_uplift_field'] and not docs['fields']['terrain_adopted'])
    for k, p in paths.items():
        check('unchanged_'+k, file_identity(p)['sha256'] == cfg['inputs'][k]['sha256'])
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks,
        inputs=cfg['inputs'], completed_gap_cells=7, ordinary_margin_cells_in_windows=0,
        full_stage_c_verified=False, terrain_adopted=False))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker, extra_sources=(Path(candidate.__file__),
        Path(sample.__file__), Path(families.__file__), Path(context.__file__), Path(noise_base.__file__),
        Path(legacy.__file__), Path(seeds.__file__))))
