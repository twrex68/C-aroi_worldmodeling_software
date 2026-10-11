"""Read back source targets, check registration and a complete-source envelope oracle."""
import ast
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from scipy import ndimage
import build_carrand_regional_targets_v1 as producer
import inspect_carrand_source_support_v1 as reader
import inventory_carrand_v4 as inventory
import carrand_source_context_v1 as context
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json

PROFILE = PKG/'profiles/carrand_regional_targets_verification_v1.json'


def arrays(record):
    path = ROOT/record['payload']['path']
    if file_identity(path)['sha256'] != record['payload']['sha256']:
        raise ValueError('Changed saved payload: '+str(path))
    with np.load(path, allow_pickle=False) as data:
        return {k: data[k] for k in data.files}


def original_envelope(source, cls, reference, membership, px):
    """Execute the unmodified source block on a whole independent test sheet."""
    tree = ast.parse(source.read_text(encoding='utf-8'))
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    block = next(n for n in ast.walk(main) if isinstance(n, ast.If)
                 and isinstance(n.test, ast.Subscript)
                 and isinstance(n.test.value, ast.Name) and n.test.value.id == 'RB16')
    first = next(i for i, n in enumerate(block.body) if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Tuple) and any(isinstance(v, ast.Name) and v.id == 'lab_h16'
                                                         for v in t.elts) for t in n.targets))
    last = next(i for i, n in enumerate(block.body) if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'rel16' for t in n.targets))
    lab_l, n_l = ndimage.label(cls == 5, np.ones((3, 3), bool))
    scope = dict(np=np, ndimage=ndimage, hill_c=cls == 6, lone_c=cls == 5,
                 lab_l=lab_l, n_l=n_l, z_rec=reference, px=px, LC_REACH_KM=60.,
                 supp16=membership > .01, a=SimpleNamespace(region_env_sigma_km=60.),
                 lone_top9=ndimage.maximum(reference, lab_l, np.arange(n_l+1)).astype(np.float32))
    exec(compile(ast.Module(block.body[first:last], []), str(source)+'[envelope-oracle]', 'exec'), scope)
    return scope['env16']


def worker(report):
    cfg = load_json(PROFILE)
    paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input '+k)
    targets = load_json(paths['targets']); support = load_json(paths['support'])
    noise = load_json(paths['noise']); raw = load_json(paths['context'])
    checks = []
    def check(name, value, **metrics):
        checks.append(dict(check=name, passed=bool(value), **metrics))
    receipt = load_json(paths['target_receipt'])
    check('successful_bounded_producer', receipt['passed'] and receipt['accounting']['active_processes'] == 0)
    check('producer_artifact_binding', receipt['result']['targets']['sha256'] == file_identity(paths['targets'])['sha256'])
    check('prerequisite_checks', all(c['passed'] for data in (targets, support, noise) for c in data['checks']))
    check('incomplete_stage_explicit', not targets['runnable_uplift_field'] and not targets['fresh_stage_c_complete'])
    # A whole-sheet source oracle tests all filtering stages and the cutoff
    # support near a border. Disjoint local windows must not invent new peaks.
    shape = (640, 704); yy, xx = np.indices(shape)
    cls = np.full(shape, 12, np.uint8)
    cls[185:430, 180:205] = 5
    cls[270:380, 330:390] = 6
    cls[90:135, 270:290] = 6
    ref = (140.+.1*yy+.2*xx).astype(np.float32)
    ref[cls == 5] += np.linspace(100, 1200, int((cls == 5).sum()), dtype=np.float32)
    ref[cls == 6] += 340
    membership = np.clip(1.-np.hypot((yy-315)/210, (xx-330)/230), 0, 1).astype(np.float32)
    membership[:, 300:306] = 0
    px = 2.044582749602407
    expected = original_envelope(paths['source'], cls, ref, membership, px)
    top = np.zeros(shape, np.float32)
    for code in (5, 6):
        labels, count = ndimage.label(cls == code, np.ones((3, 3), bool))
        peaks = ndimage.maximum(ref, labels, np.arange(count+1)).astype(np.float32)
        top[cls == code] = peaks[labels[cls == code]]
    actual = producer.envelope(top, ref, membership, px)
    check('complete_original_source_envelope', np.array_equal(expected, actual),
          max_abs_m=float(np.max(np.abs(expected-actual))))
    crop = [180, 308, 210, 338]; halo = targets['minimum_halo_native_cells']
    b = [crop[0]-halo, crop[1]+halo, crop[2]-halo, crop[3]+halo]
    sl = (slice(b[0], b[1]), slice(b[2], b[3]))
    window = producer.envelope(top[sl], ref[sl], membership[sl], px)[halo:halo+128, halo:halo+128]
    check('window_matches_whole_source_envelope', np.array_equal(window, expected[crop[0]:crop[1], crop[2]:crop[3]]))
    del top, expected, actual, ref, cls, membership, yy, xx, labels
    protects = reader.member_crops(paths['aux'], 'protect', [w['bbox'] for w in targets['windows']])
    summaries = []
    for w, bits in zip(targets['windows'], protects):
        name = w['id']; t = arrays(w)
        s = arrays(next(r for r in support['windows'] if r['id'] == name))
        n = arrays(next(r for r in noise['windows'] if r['id'] == name))
        r = arrays(next(r for r in raw['windows'] if r['id'] == name))
        check(name+'_native_registration', all(np.array_equal(d['native_bbox'], w['bbox']) for d in (t, s, n, r)))
        check(name+'_verified_support', np.array_equal(t['region_m'], s['region_m']) and np.array_equal(t['region_id'], s['region_id']))
        check(name+'_source_reference', np.array_equal(t['reference_m'], r['reference']))
        check(name+'_finite_native_fields', all(v.shape == (128, 128) and np.isfinite(v).all() for k, v in t.items() if k != 'native_bbox'))
        water = np.isin(r['cls'], (0, 1, 2, 3)) | (r['lake_id'] > 0)
        eligible = (s['region_m'] > .01) & ((bits & np.uint8(0xBF)) == 0) & ~water & np.isin(r['cls'], (6, 8, 9, 12))
        check(name+'_potential_eligibility', np.array_equal(eligible, t['potential_region']) and int(eligible.sum()) == w['potential_region_cells'])
        # Float64 arithmetic, independently from the producer's AST execution,
        # checks the serialized formula inputs, units and field pairing.
        m = s['region_m'].astype(float); ref = r['reference'].astype(float)
        relief = np.maximum(t['regional_summit_envelope_m'].astype(float)-ref, 0.)
        g = np.clip(1.+.2*n['region_lobes'].astype(float), .5, 1.5)
        mean = ref+m*s['mean_fraction']*relief*g*s['tilt']
        peak = ref+np.maximum(m*s['peak_fraction']*relief*g*s['tilt'], 30.*m)
        u = np.maximum(m*(1.+.3*n['region_k'].astype(float)+.3*(g-1.)), 0.)
        k = 3.*(1.+.15*n['region_k'].astype(float))*np.exp(.2*n['region_sector'].astype(float))
        height_error = max(float(np.max(np.abs(t['unblended_mean_m']-mean))), float(np.max(np.abs(t['unblended_peak_m']-peak))))
        shape_error = max(float(np.max(np.abs(t['unblended_u_shape']-u))), float(np.max(np.abs(t['unblended_k_mult']-k))))
        check(name+'_serialized_equations', height_error <= .001 and shape_error <= 2e-6,
              max_height_error_m=height_error, max_shape_error=shape_error)
        check(name+'_no_region_no_height_change', np.array_equal(t['unblended_mean_m'][m == 0], ref[m == 0]) and np.array_equal(t['unblended_peak_m'][m == 0], ref[m == 0]))
        summaries.append(dict(id=name, support_cells=int((m > .01).sum()), potential_cells=int(eligible.sum())))
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks, windows=summaries,
        inputs=cfg['inputs'], fresh_stage_c_complete=False,
        scope='Original-source complete envelope oracle plus independent saved registration, eligibility and formula-input checks. Final ownership, datum carry and downstream terrain not covered.'))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker, extra_sources=(Path(producer.__file__),
        Path(reader.__file__), Path(inventory.__file__), Path(context.__file__))))
