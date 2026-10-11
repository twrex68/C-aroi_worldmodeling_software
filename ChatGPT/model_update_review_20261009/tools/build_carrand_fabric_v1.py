"""Apply fresh global fabric and ruled carving parameters to native stamp prefixes."""
import ast
from pathlib import Path
import numpy as np
import carrand_source_noise_v3 as noise
import carrand_source_noise_v1 as noise_base
import build_carrand_families_v1 as families
import cearoi_noise_v1 as legacy
import cearoi_seeds_v1 as seeds
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_fabric_v1.json'


def source_fabric(path):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    first = next(i for i, n in enumerate(main.body) if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'fm' for t in n.targets))
    last = next(i for i, n in enumerate(main.body[first:], first) if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'zs' for t in n.targets))
    return compile(ast.Module(main.body[first:last], []), str(path)+'[fabric-and-protection]', 'exec')


def worker(report):
    cfg = load_json(PROFILE); paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input '+k)
    ctx = load_json(paths['context']); fam = load_json(paths['families']); geom = load_json(paths['provinces'])
    initial = load_json(paths['initial']); starts = load_json(paths['starts']); holes = load_json(paths['holes'])
    if not all(c['passed'] for data in (fam, initial, starts, holes) for c in data['checks']):
        raise ValueError('Unverified source prerequisites')
    px = (geom['dy_km']+geom['dx_km'])/2.; scale = 12./px; keys = ('lp', 'uplift_field_v2', 'fabric')
    checks = []
    for shape in [(113, 127), (171, 203)]:
        f = legacy.value_noise(shape, scale, *keys, octaves=3).astype(np.float32)
        expected = np.clip((f-f.mean())/max(float(f.std()), 1e-9), -2., 2.)
        actual, _ = noise.unit_windows(shape, scale, keys, [[0, shape[0], 0, shape[1]]])
        error = float(np.max(np.abs(expected-np.clip(actual[0], -2., 2.))))
        checks.append(dict(check='whole_fabric_'+str(shape), passed=error <= 2e-6, max_abs_noise_units=error))
    if not all(c['passed'] for c in checks):
        raise ValueError('Fabric source reference failed')
    values, stats = noise.unit_windows(ctx['native_shape'], scale, keys, [w['bbox'] for w in ctx['windows']], block_rows=4)
    api = families.source_api(paths['source']); equations = source_fabric(paths['source']); records = []
    for win, fabric in zip(ctx['windows'], values):
        name = win['id']; raw = families.payload(win)
        initial_arrays = families.payload(next(r for r in initial['windows'] if r['id'] == name))
        family_arrays = families.payload(next(r for r in fam['windows'] if r['id'] == name))
        seeded = families.payload(next(r for r in starts['windows'] if r['id'] == name))
        gap = families.payload(next(r for r in holes['windows'] if r['id'] == name))
        cls = raw['cls']; lone = cls == 5; hill = cls == 6; stamps = np.isin(cls, (4, 5, 6))
        if np.any(cls == 4):
            raise ValueError('Drawn range uplift needs a separate complete context: '+name)
        u = initial_arrays['u_before_fabric'].copy(); k = np.ones(cls.shape, np.float32)
        acc = np.zeros(cls.shape, np.float32); dm = np.ones(cls.shape, np.float32)
        famcode = family_arrays['family']
        acc[lone] = np.array([api['CARVE'].get(c, api['CARVE'][1])[0] for c in range(256)], np.float32)[famcode[lone]]
        dm[lone] = np.array([api['CARVE'].get(c, api['CARVE'][1])[1] for c in range(256)], np.float32)[famcode[lone]]
        acc[hill] = 10.; dm[hill] = 1.3; k[hill] = 2.
        scope = dict(np=np, mtn_all=stamps, family=famcode, fab=fabric, coh=family_arrays['coherence'],
                     u=u, k=k, acc=acc, dm=dm, protect=initial_arrays['source_protect'])
        exec(equations, scope); u = scope['u']
        changed = stamps & ~initial_arrays['source_protect']
        after = u[changed]; before = initial_arrays['u_before_fabric'][changed]
        for suffix, value in [('nonnegative_u', np.all(u >= 0)),
                              ('protected_u_zero', not np.any(u[initial_arrays['source_protect']])),
                              ('only_stamp_u_changed', np.array_equal(u[~stamps], initial_arrays['u_before_fabric'][~stamps]))]:
            checks.append(dict(check=name+'_'+suffix, passed=bool(value)))
        dest = report.with_name(name+'_source_prefix.npz')
        with dest.open('xb') as f:
            np.savez_compressed(f, native_bbox=np.array(win['bbox'], np.int32),
                u_before_margins=u, k_before_margins=k, acc_crit_km2_before_margins=acc, d_mult_before_margins=dm,
                family_before_margins=famcode, fabric_clipped_2=np.clip(fabric, -2., 2.), hole_enclosed=gap['hole_enclosed'],
                glacial=family_arrays['glacial'], source_protect=initial_arrays['source_protect'],
                z_start_before_margins=seeded['z_start_before_uplands'], ceiling_before_margins=initial_arrays['ceiling_before_uplands'])
        records.append(dict(id=name, bbox=win['bbox'], active_stamp_cells=int(changed.sum()),
            enclosed_gap_cells_requiring_next_pass=int(gap['hole_enclosed'].sum()),
            fabric_multiplier_min_max=[float(np.min(after/before)), float(np.max(after/before))] if len(after) else None,
            payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
    for k, p in paths.items():
        checks.append(dict(check='unchanged_'+k, passed=file_identity(p)['sha256'] == cfg['inputs'][k]['sha256']))
    out = report.with_name('CARRAND_SOURCE_PREFIX_v1.json')
    write_new_json(out, dict(inputs=cfg['inputs'], windows=records, checks=checks, fabric_noise=stats,
        scope='Fresh Stage C prefix through family, seeded stamp, fabric and protection. Margin/enclosed-gap evaluation (including seven Carrand feature-shore cells), upland precedence, regional blending, family blending, stamp-base rise and individual source carry are still absent.',
        runnable_uplift_field=False, fresh_stage_c_complete=False, terrain_adopted=False))
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks,
        prefix=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker, extra_sources=(Path(noise.__file__), Path(noise_base.__file__),
        Path(families.__file__), Path(legacy.__file__), Path(seeds.__file__))))
