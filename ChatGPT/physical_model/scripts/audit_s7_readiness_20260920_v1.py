"""Read-only S7 readiness audit. Writes only an exclusive audit output directory.

No terrain generators, parameter sweeps, installs, or production edits. Uses existing
CPython 3.12 project packages. Run with --out pointing to a NEW directory.
Authorities: current manifest, R14-R24, S6 plan, S7 handoff, physical master.
"""
from pathlib import Path
import argparse
import ast
import contextlib
import datetime
import hashlib
import importlib
import io
import json
import os
import shutil
import subprocess
import sys
import time

PROJECT = Path(__file__).resolve().parents[3]
PACKAGES = PROJECT / 'ChatGPT/.python-packages'
sys.path.insert(0, str(PACKAGES))
sys.path.insert(0, str(PROJECT / 'v3_new_world/modeling/scripts'))
import numpy as np
import scipy
from scipy import ndimage as ndi

RF = PROJECT / 'v3_new_world/modeling/intermediates/rf1'
SCRIPT = PROJECT / 'v3_new_world/modeling/scripts'
HEIGHTS = RF / 'heights_v12_20260919_v4'
PART = RF / 'partition_20260919_v2'
RANGES = RF / 'ranges_20260918_v3'
S8 = np.ones((3, 3), bool)


def readj(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def info(p):
    s = p.stat()
    return dict(path=str(p.relative_to(PROJECT)), bytes=s.st_size, mtime_ns=s.st_mtime_ns)


def save(out, name, data):
    with (out / (name + '.json')).open('x', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(name, 'saved', flush=True)


def inventory(out):
    snap = out / 'source_snapshot'
    snap.mkdir()
    names = ['cearoi_erosion_v1.py', 'test_cearoi_erosion_v1.py',
             'cearoi_metric_v1.py', 'test_cearoi_metric_v1.py',
             'l3_heights_v12_v1.py', 'l3_partition_v1.py',
             'c1_polnaria_to_world_v2.py', 'c1_world_only_land_v1.py',
             'l3_render_v12_v1.py', 'l3_erode_rf1.py', 'l3_fluvial_rf1.py',
             'l4_acc.py', 'l6_precip.py', 'l7_koppen.py']
    paths = [SCRIPT / n for n in names]
    paths += [PROJECT / n for n in ['CEAROI_CURRENT_STATE_MANIFEST.md',
              'CEAROI_S7_HANDOFF_2026-09-19.md', 'CEAROI_S6_PLAN_2026-09-19.md',
              'AUTHOR_DECISION_QUEUE.md', 'CEAROI_EROSION_PROPOSAL_2026-09-19.md']]
    paths += [RF / 'authored_lone_classes_v1.json', RF / 'lone_tier_thresholds_v1.json']
    records = []
    for p in paths:
        content = p.read_bytes()
        (snap / p.name).write_bytes(content)
        records.append({**info(p), 'sha256': hashlib.sha256(content).hexdigest()})
    rows = []
    for p in sorted(HEIGHTS.glob('*_elev_v12.json')):
        r = readj(p)
        slug = r['slug']
        hp = HEIGHTS / f'{slug}_elev_v12.npy'
        h = np.load(hp, mmap_mode='r')
        pr = readj(PART / f'{slug}_partition.json')
        with np.load(PART / f'{slug}_partition.npz') as z:
            keys = z.files
        rows.append(dict(slug=slug, shape=list(h.shape), dtype=str(h.dtype),
                         height_info=info(hp), height_report=r,
                         partition_report=pr, partition_keys=keys,
                         complete_triplet=all((HEIGHTS / f'{slug}_elev_v12{s}').exists()
                                              for s in ['.npy', '.json', '_aux.npz'])))
    save(out, 'inventory', dict(sources=records, sheets=rows))


def small_checks(out):
    import cearoi_erosion_v1 as E
    import l3_heights_v12_v1 as H
    fixture_results = []
    for module in ['test_cearoi_metric_v1', 'test_cearoi_erosion_v1']:
        m = importlib.import_module(module)
        for name in sorted(vars(m)):
            if name.startswith('t0') and callable(getattr(m, name)):
                try:
                    getattr(m, name)()
                    fixture_results.append(dict(test=module + '.' + name, passed=True))
                except Exception as exc:
                    fixture_results.append(dict(test=module + '.' + name,
                                                passed=False, error=repr(exc)))
    code = ('import sys,json; sys.path.insert(0,sys.argv[1]); '
            'sys.path.insert(0,sys.argv[2]); import l3_heights_v12_v1 as H; '
            'print(json.dumps({"jitter":H.jit("lp","env",6),'
            '"plateau_seed":abs(hash((H.SEED,"lp","plateau")))%(2**32),'
            '"cliff_seed":abs(hash((H.SEED,"lp","cliffs")))%(2**32)}))')
    seeds = []
    for value in ['1', '2', '1']:
        env = os.environ.copy()
        env['PYTHONHASHSEED'] = value
        run = subprocess.run([sys.executable, '-B', '-c', code, str(PACKAGES), str(SCRIPT)],
                             env=env, check=True, capture_output=True, text=True)
        seeds.append(dict(pythonhashseed=value, **json.loads(run.stdout)))
    land = np.ones((7, 7), bool)
    crop = np.full((7, 7), 10.)
    crop[2:5, 2:5] = 1.
    filled = E.fill_depressions(crop, land)
    all_land = dict(changed_px=int(np.count_nonzero(filled != crop)),
                    unrouted=int(E.unrouted_interior(E.d8_receivers(filled, land), land)))
    h = np.zeros((7, 7)); h[1:6, 1:6] = 8424.; h[2:5, 2:5] = 1.
    land = h > 0
    hf = E.fill_depressions(h, land)
    precision = dict(float64_unrouted=E.unrouted_interior(E.d8_receivers(hf, land), land),
                     float32_unrouted=E.unrouted_interior(E.d8_receivers(hf.astype(np.float32), land), land),
                     ulp_float32_8424=float(np.spacing(np.float32(8424.))), epsilon_m=E.EPS)
    # A one-pixel target missed by decimation disproves the documented <=q-pixel bound.
    mask = np.ones((21, 21), bool); mask[11, 11] = False
    exact = ndi.distance_transform_edt(mask)
    coarse = H.edt_km_coarse(mask, 1., 1., q=2)
    alias = dict(exact_distance_at_target=float(exact[11, 11]),
                 coarse_distance_at_target=float(coarse[11, 11]),
                 max_absolute_error_px=float(np.abs(exact - coarse).max()))
    tree = ast.parse((SCRIPT / 'cearoi_erosion_v1.py').read_text(encoding='utf-8'))
    functions = [dict(name=n.name, decorators=[ast.unparse(d) for d in n.decorator_list])
                 for n in tree.body if isinstance(n, ast.FunctionDef)]
    save(out, 'small_checks', dict(fixtures=fixture_results, numba_available=E.HAVE_NUMBA,
         jit_signatures={n['name']:getattr(getattr(E, n['name']), 'signatures', None)
                         for n in functions}, functions=functions,
         process_seeds=seeds, all_land_crop=all_land, float_precision=precision,
         coarse_distance_counterexample=alias))


def polar(out):
    p = PART / 'polnaria_partition.npz'
    before = info(p)
    land = np.load(p)['land_final']
    fit = readj(RF / 'polnaria_20260918_v4/fit2/polnaria_fit.json')['fitted']
    cx, cy = fit['center_xy']; ppd = fit['px_per_deg_colat']
    count = off = 0
    area = offarea = oldw = oldoffw = 0.
    for y0 in range(0, land.shape[0], 256):
        ys, xs = np.nonzero(land[y0:y0 + 256]); ys += y0
        colat = np.hypot(xs - cx, ys - cy) / ppd
        c = np.radians(colat)
        w = np.sinc(c / np.pi)  # sin(c)/c: spherical/planar area Jacobian of azeq
        outside = colat < 5.625
        count += len(ys); off += int(outside.sum())
        area += float(w.sum()); offarea += float(w[outside].sum())
        oldw += float(colat.sum()); oldoffw += float(colat[outside].sum())
    pixel_area = (10509.0 * np.pi / (180. * ppd)) ** 2
    rmeta = readj(RANGES / 'polnaria_ranges.json')
    save(out, 'polar', dict(inputs_unchanged=before == info(p), native_land_px=count,
         off_grid_px=off, off_grid_pixel_fraction=off/count,
         correct_spherical_area_fraction=offarea/area, correct_off_grid_km2=offarea*pixel_area,
         production_colat_weight_fraction=oldoffw/oldw,
         saved_handoff=readj(RF / 'polnaria_world_20260919_v2/report.json'),
         polar_x_scale_ratio_in_heights=float(np.cos(np.radians(-75.))),
         ranges_px_per_deg=rmeta.get('native_px_per_deg')))


def channel_and_masks(out):
    pp = PART / 'lp_partition.npz'; hp = HEIGHTS / 'lp_elev_v12.npy'
    before = [info(pp), info(hp)]
    with np.load(pp) as p:
        cls = p['cls']
        lake_id = p['lake_id']
    h = np.load(hp, mmap_mode='r')
    chan = cls == 3
    ys, xs = np.nonzero(chan)
    adj_equal = adj_down = adj_up = 0
    lower = np.zeros(len(ys), bool)
    contacts = {}
    for dy, dx in [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]:
        yy, xx = ys + dy, xs + dx
        valid = (yy >= 0) & (yy < cls.shape[0]) & (xx >= 0) & (xx < cls.shape[1])
        cy, cx = ys[valid], xs[valid]; yy, xx = yy[valid], xx[valid]
        delta = h[yy, xx] - h[cy, cx]
        ncls = cls[yy, xx]
        lower[valid] |= ((ncls <= 3) & (delta < -1e-5))
        m = ncls == 3
        adj_equal += int((delta[m] == 0).sum())
        adj_down += int((delta[m] < 0).sum()); adj_up += int((delta[m] > 0).sum())
        for k in np.unique(lake_id[yy[ncls == 2], xx[ncls == 2]]):
            km = (ncls == 2) & (lake_id[yy, xx] == k)
            contacts.setdefault(int(k), []).extend((h[cy[km], cx[km]] - h[yy[km], xx[km]]).tolist())
    values, counts = np.unique(h[chan], return_counts=True)
    top = np.argsort(-counts)[:5]
    # Fractal rift replacement can extend beyond the canonical class; protection needs actual extent.
    neg_by_class = {}
    for y0 in range(0, h.shape[0], 256):
        hs = h[y0:y0+256]; cs = cls[y0:y0+256]
        for k, n in zip(*np.unique(cs[hs < 0], return_counts=True)):
            neg_by_class[int(k)] = neg_by_class.get(int(k), 0) + int(n)
    save(out, 'lp_water', dict(inputs_unchanged=before == [info(pp), info(hp)],
         channel_px=len(ys), unique_channel_heights=len(values),
         channel_min_m=float(values.min()), channel_max_m=float(values.max()),
         most_common_heights=[dict(height_m=float(values[i]), pixels=int(counts[i])) for i in top],
         directed_channel_neighbor_pairs=dict(equal=adj_equal, lower=adj_down, higher=adj_up),
         cells_without_strictly_lower_water_neighbor=int((~lower).sum()),
         lake_contact_channel_minus_lake_m={k:dict(pairs=len(v), minimum=min(v), maximum=max(v))
                                            for k,v in contacts.items()},
         negative_height_pixels_by_partition_class=neg_by_class))


def lone_groups(out):
    ac = readj(RF / 'authored_lone_classes_v1.json')
    results = []
    for slug in ['lp', 'arisca_ulthwain', 'ela_tarem', 'karas_guran']:
        p = RANGES / f'{slug}_ranges.npz'
        with np.load(p) as z:
            raw = z['lone_mnt'] | z['amb_mnt']
        lab, _ = ndi.label(raw, S8)
        objs = ndi.find_objects(lab)
        for key, cl in ac[slug].items():
            if cl['type'] != 'lones':
                continue
            i = int(key); k = len(cl['tiers'])
            box = objs[i-1]
            sub = lab[box] == i
            er = sub.copy()
            for _ in range(60):
                l2, n2 = ndi.label(er, S8)
                if n2 >= k or not er.any():
                    break
                er = ndi.binary_erosion(er, S8)
            l2, n2 = ndi.label(er if er.any() else sub, S8)
            a2 = np.bincount(l2.ravel(), minlength=n2+1); a2[0] = 0
            cores = np.argsort(-a2)[:k]
            results.append(dict(slug=slug, component=i, requested_peaks=k,
                                available_cores=n2, selected_core_ids=cores.tolist(),
                                selects_background=bool(0 in cores)))
        del lab, raw
    save(out, 'lone_groups', results)


def native_transform(out):
    import l3_heights_v12_v1 as H
    slug = 'kal_torith'
    t = readj(RF / f'c1/refit_drymatched_20260918/{slug}/candidate_transform.json')
    source = np.array(t['source_shape']); reduced = np.array(t['reduced_shape'])
    angle = np.radians(t['rotation_deg']); c, s = np.cos(angle), np.sin(angle)
    matrix = np.array([[c,s],[-s,c]])
    hh, ww = reduced
    bounds = matrix @ np.array([[0,0,hh,hh],[0,ww,0,ww]])
    rotated_shape = (np.ptp(bounds,axis=1)+.5).astype(int)
    offset = (reduced-1)/2 - matrix @ ((rotated_shape-1)/2)
    y0,y1,x0,x1 = t['crop_yxyx']
    scale = np.array(t['scaled_shape']) / np.array([y1-y0,x1-x0])
    def latlon(yx):
        reduced_yx = (yx+.5)*reduced/source-.5
        if t['reflect']:
            reduced_yx[1] = reduced[1]-1-reduced_yx[1]
        rot = matrix.T @ (reduced_yx-offset)
        world = (rot-np.array([y0,x0])+.5)*scale-.5 + np.array(t['offset_yx'])
        return [84.375-(world[0]+.5)*168.75/t['world_shape'][0],
                ((world[1]+.5)*360/t['world_shape'][1])%360]
    pts = [np.array([source[0]/2, x]) for x in [source[1]*.2,source[1]*.8]]
    ll = [latlon(p) for p in pts]
    reported = H.native_lat_rows(slug, tuple(source))
    save(out, 'native_transform', dict(slug=slug, transform=t,
         method='continuous pixel-center counterpart of Transform.apply; not a refit',
         samples=[dict(native_yx=p.tolist(), derived_lat_lon=q,
                       heights_lat=float(reported[int(p[0])])) for p,q in zip(pts,ll)],
         true_latitude_difference_same_row=abs(ll[0][0]-ll[1][0])))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True)
    args = ap.parse_args(); out = Path(args.out).resolve()
    if not out.is_relative_to(PROJECT / 'ChatGPT'):
        raise ValueError('Audit outputs must stay under ChatGPT')
    out.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    save(out, 'environment', dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
         python=sys.version, executable=sys.executable, numpy=np.__version__, scipy=scipy.__version__,
         audit_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
         scope='read-only source review, original fixtures, bounded synthetic and native-field checks'))
    for fn in [inventory, small_checks, polar, channel_and_masks, lone_groups, native_transform]:
        fn(out)
    save(out, 'completion', dict(elapsed_seconds=time.perf_counter()-started, completed=True))


if __name__ == '__main__':
    main()
