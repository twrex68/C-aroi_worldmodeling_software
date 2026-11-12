"""Independent saved-cell oracle for complete 50 m control support.

Does not call the producer's planner, support reader or SciPy interpolation.
Uses the established geometry transform and direct bilinear arithmetic.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import time

import numpy as np
import cearoi_s12_sheet_geom_v3 as G
import cearoi_metric_v1 as M

R = Path(__file__).resolve().parents[4]
B = R / 'ChatGPT/world_model/evidence/LP_R04_20261025'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True, type=Path)
    args = ap.parse_args()
    args.out.mkdir()
    started = time.perf_counter()
    source = B / 'unit1_50m_support_20261111/out'
    q = read(source / 'READBACK.json')
    prior = read(B / 'production_single_support_20261103/READBACK.json')
    native_path = B / 'tributary_inventory_20261031_v3/native_support.npz'
    receipt = read(native_path.with_name('TRIBUTARY.json'))
    assert sha(native_path) == q['parent_native_payload_sha256'] == receipt['payload_sha256']
    assert sha(source / 'read_support.npz') == q['payload_sha256']
    assert sha(R / 'v3_new_world/modeling/scripts/l3_source_support_v26.py') == q['source_producer_sha256']
    assert sha(Path(G.__file__)) == q['geometry_producer_sha256']
    with np.load(native_path, allow_pickle=False) as f:
        native = {k: f[k] for k in f.files}
    with np.load(source / 'read_support.npz', allow_pickle=False) as f:
        saved = {k: f[k] for k in f.files}
    expected = {'baseline_m': np.dtype('float32'), 'minimum_m': np.dtype('float32'),
                'valid': np.dtype('bool'), 'native_basin_locator': np.dtype('bool'),
                'authored_protected': np.dtype('bool'), 'water': np.dtype('bool')}
    frame = q['frame']
    h, w = frame['H'], frame['W']
    assert set(saved) == set(expected)
    assert all(a.shape == (h, w) and a.dtype == expected[k] for k, a in saved.items())
    assert sum(a.nbytes for a in saved.values()) == q['saved_uncompressed_bytes'] == h*w*12
    assert not q['held_or_editable_mask_published'] and not q['terrain_admitted']
    assert frame['source_bounds_yxyx'] == prior['frame']['source_bounds_yxyx']
    fine, coarse = G.sheet_geom('lp', frame=frame), G.sheet_geom('lp')
    ay, ax = frame['anchor_yx']
    lat, lon = fine.latlon(ay, ax)
    assert max(abs(float(lat)-prior['anchor_latlon'][0]), abs(float(lon)-prior['anchor_latlon'][1])) < 1e-11
    assert float(saved['baseline_m'][ay, ax]) == prior['retained_physical_anchor_height_m']
    y0, y1, x0, x1 = frame['source_bounds_yxyx']
    la, lo = coarse.latlon(np.array([y0-.5, y0-.5, y1-.5, y1-.5]),
                          np.array([x0-.5, x1-.5, x0-.5, x1-.5]))
    yy, xx = fine.inverse(la, lo)
    assert yy.min() >= -.5-1e-7 and yy.max() <= h-.5+1e-7
    assert xx.min() >= -.5-1e-7 and xx.max() <= w-.5+1e-7
    north_m = frame['dlat_deg']*M.KM_PER_DEG*1000
    row_lat, _ = fine.latlon(np.arange(h), 0)
    east_m = frame['dlon_deg']*M.KM_PER_DEG*1000*np.cos(np.radians(row_lat))
    assert 0 < min(north_m, float(east_m.min())) <= max(north_m, float(east_m.max())) <= 50
    oy, ox = map(int, native['origin_yx'])
    nh, nw = native['height'].shape
    represented = np.zeros((nh, nw), bool)
    max_error = 0.
    exact_cells = 0
    for row in range(0, h, 37):
        rows = np.arange(row, min(row+37, h))[:, None]
        cols = np.arange(w)[None, :]
        sl = np.s_[row:row+len(rows), :]
        la, lo = fine.latlon(rows, cols)
        sy, sx = coarse.inverse(la, lo)
        sy, sx = sy-oy, sx-ox
        iy, ix = np.floor(sy).astype(int), np.floor(sx).astype(int)
        assert iy.min() >= 0 and ix.min() >= 0 and iy.max()+1 < nh and ix.max()+1 < nw
        fy, fx = sy-iy, sx-ix
        z = native['height'].astype(np.float64)
        oracle = ((1-fy)*((1-fx)*z[iy, ix]+fx*z[iy, ix+1]) +
                  fy*((1-fx)*z[iy+1, ix]+fx*z[iy+1, ix+1])).astype(np.float32)
        actual = saved['baseline_m'][sl]
        error = np.abs(actual.astype(float)-oracle.astype(float))
        assert np.all(error <= np.abs(np.spacing(oracle)))
        max_error = max(max_error, float(error.max()))
        exact_cells += int(np.count_nonzero(actual == oracle))
        corners = []
        for dy, dx in ((-.5, -.5), (-.5, .5), (.5, -.5), (.5, .5)):
            ca, co = fine.latlon(rows+dy, cols+dx)
            cy, cx = coarse.inverse(ca, co)
            corners.append((cy-oy, cx-ox))
        ymin = np.minimum.reduce([c[0] for c in corners])
        ymax = np.maximum.reduce([c[0] for c in corners])
        xmin = np.minimum.reduce([c[1] for c in corners])
        xmax = np.maximum.reduce([c[1] for c in corners])
        valid = (ymin >= 0) & (ymax <= nh-1) & (xmin >= 0) & (xmax <= nw-1)
        assert valid.all() and np.array_equal(saved['valid'][sl], valid)
        low_y, high_y = np.floor(ymin+.5).astype(int), np.floor(ymax+.5).astype(int)
        low_x, high_x = np.floor(xmin+.5).astype(int), np.floor(xmax+.5).astype(int)
        assert (high_y-low_y <= 1).all() and (high_x-low_x <= 1).all()
        touch = np.zeros(valid.shape, bool)
        protect, water = touch.copy(), touch.copy()
        floor = np.full(valid.shape, -np.inf)
        for cy, cx in ((low_y, low_x), (low_y, high_x), (high_y, low_x), (high_y, high_x)):
            hit = native['basin'][cy, cx]
            touch |= hit
            protect |= native['held'][cy, cx]
            water |= native['water'][cy, cx]
            floor = np.maximum(floor, native['minimum'][cy, cx])
            represented[cy[hit], cx[hit]] = True
        assert np.array_equal(saved['native_basin_locator'][sl], touch)
        assert np.array_equal(saved['authored_protected'][sl], protect)
        assert np.array_equal(saved['water'][sl], water)
        assert np.array_equal(saved['minimum_m'][sl], floor.astype(np.float32))
        assert (actual >= saved['minimum_m'][sl]).all()
    assert np.array_equal(represented, native['basin']) and int(represented.sum()) == 1978
    locator = saved['native_basin_locator']
    assert not locator[[0, -1], :].any() and not locator[:, [0, -1]].any()
    ledger = read(B / 'repair25_approved_cycle_20261101.json')
    accepted = ledger['profile_repair_review']
    assert sha(R / accepted['surface']) == q['accepted_pilot_sha256'] == accepted['surface_sha256']
    assert sha(native_path) == q['parent_native_payload_sha256']
    report = dict(passed=True, cells_verified=h*w, shape=[h, w],
                  native_basin_cells_verified=int(represented.sum()),
                  full_native_footprint_covered=True, exact_physical_anchor=True,
                  maximum_cardinal_spacing_m=max(north_m, float(east_m.max())),
                  minimum_cardinal_spacing_m=min(north_m, float(east_m.min())),
                  independently_exact_baseline_cells=exact_cells,
                  maximum_baseline_error_m=max_error, allowed_baseline_error='at most one float32 ULP',
                  controls_exact=True, source_inputs_unchanged=True,
                  payload_sha256=q['payload_sha256'], source_report_sha256=sha(source/'READBACK.json'),
                  terrain_admitted=False, layouts=0, terrain_attempts=0,
                  worker_elapsed_seconds=time.perf_counter()-started)
    with (args.out/'REPORT.json').open('x', encoding='utf-8', newline='\n') as f:
        json.dump(report, f, indent=2)
        f.write('\n')
        f.flush()
        os.fsync(f.fileno())
    print(json.dumps(report))


if __name__ == '__main__':
    main()
