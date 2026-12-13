"""Independent numerical readback of published manufactured terrain arrays."""
import hashlib
import itertools
import json
import os
from pathlib import Path

import numpy as np
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared


def drainage(z):
    ny, nx = z.shape
    padded = np.pad(z, 1, constant_values=np.inf)
    slopes = []
    for dy, dx in itertools.product((-1, 0, 1), repeat=2):
        if dy or dx:
            neighbor = padded[1+dy:1+dy+ny, 1+dx:1+dx+nx]
            slopes.append((z-neighbor)/np.hypot(dy, dx))
    return np.stack(slopes)


def audit(data, record):
    z = data['height_m']
    axis = data['axis_m']
    rec = data['receiver'].ravel()
    roots = np.flatnonzero(data['roots'])
    fixed = data['fixed']
    summits = data['summits']
    pitch = float(record['native_spacing_m'])
    ny, nx = z.shape
    flat = z.ravel()
    points = np.arange(z.size)
    row, col = np.unravel_index(points, z.shape)
    active = rec >= 0
    acc = np.ones(z.size, np.int64)
    affiliation = np.full(z.size, -1, np.int64)
    order = np.argsort(flat, kind='stable')
    assert z.shape == (axis.size, axis.size) and np.isfinite(z).all()
    assert np.all(np.diff(axis) == pitch)
    assert np.array_equal(points[~active], roots) and np.all(rec[~active] == -1)
    assert np.all(rec[active] < z.size) and np.all(flat[rec[active]] < flat[active])
    assert np.array_equal(fixed, data['roots'] | summits)
    assert np.array_equal(z[fixed], data['fixed_height_m'][fixed])
    move_y = row[rec[active]]-row[active]
    move_x = col[rec[active]]-col[active]
    assert np.max(np.abs(move_y)) <= 1 and np.max(np.abs(move_x)) <= 1
    observed_drop = (flat[active]-flat[rec[active]])/np.hypot(move_y, move_x)
    best_drop = drainage(z).max(axis=0).ravel()
    assert np.array_equal(observed_drop, best_drop[active]) and np.all(best_drop[~active] <= 0)
    for point in order[::-1]:
        if active[point]:
            acc[rec[point]] += acc[point]
    for point in order:
        affiliation[point] = affiliation[rec[point]] if active[point] else point
    assert np.array_equal(np.unique(affiliation), roots)
    assert acc[roots].sum() == z.size

    area = acc*pitch**2
    saved_area = data['area_m2'].ravel()
    initial_cut = data['initial_m']-data['pre_erosion_m']
    gy, gx = np.gradient(z, pitch)
    edge = (row == 0) | (row == ny-1) | (col == 0) | (col == nx-1)
    core = abs(axis) <= float(record['core_half_m'])
    core_rows = np.flatnonzero(core)
    expected_roots = np.array([110.,113.,116.])
    roots_z = flat[roots]
    result = dict(
        file=record['file'], family=record['family'], shape=list(z.shape),
        core_half_m=record['core_half_m'], height_range_m=[float(z.min()), float(z.max())],
        d8_strict_terminals=len(roots), cells=int(z.size),
        receiver_drop_mm_percentiles=(1000*np.percentile(flat[active]-flat[rec[active]], [0,1,5,50,95,100])).tolist(),
        mm_drop_share=float(np.mean((flat[active]-flat[rec[active]]) <= .002000001)),
        root_xyz=[[float(axis[col[p]]), float(axis[row[p]]), float(flat[p])] for p in roots],
        roots_match_raw=bool(np.array_equal(roots_z, data['initial_m'].ravel()[roots])),
        raw_roots_match_declared=bool(np.array_equal(data['initial_m'].ravel()[roots], expected_roots)),
        summit_stage_delta_m=z[summits].tolist(), summit_initial_m=data['pre_erosion_m'][summits].tolist(),
        summit_to_pre_material_max_change_m=float(np.max(np.abs(data['pre_material_m'][summits]-data['pre_erosion_m'][summits]))),
        saved_area_mismatch_cells=int(np.count_nonzero(saved_area!=area)),
        root_final_d8_area_km2=(area[roots]/1e6).tolist(),
        root_exported_area_km2=(saved_area[roots]/1e6).tolist(),
        affiliation_counts=[int(np.count_nonzero(affiliation==p)) for p in roots],
        initial_grade_cut_cells_gt_1m=int(np.count_nonzero(initial_cut > 1.)),
        initial_grade_cut_cells_gt_20m=int(np.count_nonzero(initial_cut > 20.)),
        initial_grade_cut_cells_gt_100m=int(np.count_nonzero(initial_cut > 100.)),
        grade_max_m=float(initial_cut.max()),
        cut_footprint_final_d8_area_gt_1km2=float(np.mean(area[initial_cut.ravel()>1] > 1.e6)) if (initial_cut>1).any() else 0.,
        boundary_d8_steps_on_boundary=int(np.count_nonzero(edge[active] & edge[rec[active]])),
        plain_slope_deg=np.percentile(np.degrees(np.arctan(np.hypot(gx[:, axis>=4000],gy[:,axis>=4000]))), [50,90,99]).tolist(),
        core_breaches=breaches(initial_cut, axis, core_rows),
        profiles=profiles(z, axis, roots, acc, rec, float(record['core_half_m'])),
    )
    return result, z, affiliation.reshape(z.shape)


def breaches(cut, axis, core_rows):
    results = {}
    for lower in (1., 20., 100.):
        use = (cut > lower)
        core_hits = use[np.ix_(core_rows, core_rows)]
        local_row = int(np.argmax(core_hits.sum(axis=1)))
        results[str(lower)] = dict(top_y_m=float(axis[core_rows[local_row]]),
                                   core_row_hit_count=int(core_hits[local_row].sum()),
                                   core_hit_count=int(core_hits.sum()))
    return results


def profiles(z, axis, roots, acc, rec, core_half):
    nx = z.shape[1]
    upstream = np.full(z.size, -1, np.int64)
    for point, receiver in enumerate(rec):
        if receiver >= 0 and (upstream[receiver] < 0 or acc[point] > acc[upstream[receiver]]):
            upstream[receiver] = point
    reports = []
    for root in roots:
        path = [int(root)]
        while upstream[path[-1]] >= 0:
            path.append(int(upstream[path[-1]]))
        row, col = np.unravel_index(path, z.shape)
        dx = np.diff(axis[col])
        dy = np.diff(axis[row])
        length = float(np.hypot(dx, dy).sum())
        profiles = []
        for x in (-4000.,-2000.,0.,2000.,4000.):
            index = int(np.argmin(abs(axis[col]-x)))
            r, c = int(row[index]), int(col[index])
            if abs(axis[c]-x)>300 or abs(axis[r])>core_half:
                continue
            k = min(30, r, len(axis)-1-r)
            if k < 10:
                continue
            n, s = z[r+1:r+1+k,c], z[r-k:r,c]
            floor = z[r,c]
            profiles.append(dict(x_m=float(axis[c]), y_m=float(axis[r]), floor_m=float(floor),
                                 left_right_max_height_above_floor_m=[float(s.max()-floor),float(n.max()-floor)],
                                 left_right_bank_one_cell_rise_m=[float(s[-1]-floor),float(n[0]-floor)],
                                 width_half_lower_shoulder_m=width(n, s, floor, axis[1]-axis[0])))
        reports.append(dict(root_y_m=float(axis[root//nx]), length_m=length,
                            endpoint_xy_m=[float(axis[col[-1]]),float(axis[row[-1]])],
                            strictly_eastward_steps=int(np.count_nonzero((dx<0)&(dy==0))),
                            sample_sections=profiles))
    return reports


def width(north, south, floor, pitch):
    half = 0.5*(min(north.max(),south.max())-floor)
    if half <= 0:
        return None
    widths = []
    for side in (north, south[::-1]):
        offset = int(np.flatnonzero(side >= floor+half)[0])
        before = side[offset-1] if offset else floor
        widths.append(pitch*(offset+(floor+half-before)/(side[offset]-before)))
    return float(sum(widths))


def main(args):
    assert declared.record()['declaration']['no_world_region']
    base = Path(os.environ.get('CEAROI_VA_INPUT', 'F:/LP-terrain/ChatGPT/world_model/evidence/tf111/build_r1/out'))
    metadata = base/'TERRAIN.json'
    records = json.loads(metadata.read_bytes())['records']
    samples = []
    data = {}
    for record in records:
        path = Path(record['file']['path'])
        if path.parent != base.resolve():
            raise ValueError('Published array path must be in the selected build')
        assert hashlib.file_digest(path.open('rb'),'sha256').hexdigest() == record['file']['sha256']
        with np.load(path) as saved:
            sample, height, basin = audit(saved, record)
        samples.append(sample)
        data[(record['family'],record['core_half_m'])] = (height,basin)
        print(record['family'], sample['d8_strict_terminals'], sample['saved_area_mismatch_cells'], flush=True)
    correlations = []
    for left, right in itertools.combinations(data, 2):
        if left[1] != right[1]:
            continue
        lh, lb = data[left]
        rh, rb = data[right]
        correlations.append(dict(families=[left[0],right[0]], half_m=left[1],
                                 height_correlation=float(np.corrcoef(lh.ravel(),rh.ravel())[0,1]),
                                 basin_id_agreement=float(np.mean(lb==rb))))
    write(args.out/'AUDIT.json',dict(source=str(metadata), surfaces=samples, cross_family=correlations,
                                    visual_acceptance=False, chart_replay=False, same_size_restart=False))


if __name__ == '__main__':
    dispatch(main)
