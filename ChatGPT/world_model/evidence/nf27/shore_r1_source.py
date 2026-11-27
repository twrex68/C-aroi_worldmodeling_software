"""Independently measure the northern cargo tracks, their junctions and lake entrances."""
import argparse
from collections import deque
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from world_model.obligations import declared

HERE = Path(__file__).resolve().parent
WY = HERE.parent / 'wy27'
sys.path.insert(0, str(HERE.parent / 'mr27'))
from current_inputs import BOX, verify_inputs
sys.path.insert(0, str(HERE.parent / 'xp27'))
from navigation import Sources, read_north

RADIUS_M = 10512070.
LAKE_IDS = {'carrand': 1, 'wuran': 2, 'osul': 3}
TRIAL_M = 5.


def read(path):
    return json.loads(path.read_bytes())


def checked(path, expected):
    assert sha256(path.read_bytes()).hexdigest() == expected, str(path)
    return path


def xyz(transform, y, x):
    lat, lon = np.deg2rad(transform.latlon(y, x))
    return np.stack((np.cos(lat)*np.cos(lon), np.cos(lat)*np.sin(lon), np.sin(lat)), axis=-1)


def distance(a, b):
    return 2*RADIUS_M*np.arcsin(np.minimum(1., .5*np.linalg.norm(a-b, axis=-1)))


def signed_inputs(data):
    src = Sources(data)
    routes, water, depth, origin, transform = read_north(src)
    stages = src.document(dict(path='ChatGPT/world_model/profiles/lp_d109_water_and_high_plains_v1.json',
                               sha256='d746cad388c089fbbcb448c5cd7ac59537ce2dad6a765065950eb780f39a14a8'))
    nav = src.document(dict(path='ChatGPT/world_model/profiles/lp_d111_inland_navigation_v1.json',
                            sha256='ccdfa6a517738e0671da74b9eec0f6465c0b543dd829bdfc5c65f57b05c93e25'))
    loads = nav['cargo_passing']
    assert loads['minimum_simultaneous_vessels'] == 2
    beam = loads['maximum_beam_ft'] * .3048
    length = loads['maximum_length_ft'] * .3048
    assert np.allclose([beam, length], [loads['maximum_beam_m'], loads['maximum_length_m']])
    passing = 2*np.hypot(beam, length) + 3*beam
    approved = src.document(stages['approved_relative_beds'])
    lakes = {}
    for row in approved['accepted_lakes']:
        name = row['lake']
        if name not in LAKE_IDS:
            continue
        reference = stages['lakes'][name]
        assert row['payload'] == reference['bed_payload']
        meta = src.document(row['control'])
        with src.archive(row['payload']) as a:
            z = np.full(meta['shape'], np.nan)
            z[a['cell_y'], a['cell_x']] = a['depth_m']
        deep = z >= TRIAL_M
        regions, count = ndimage.label(deep)
        assert count > 0
        largest = int(np.bincount(regions[deep]).argmax())
        lakes[name] = (np.array(meta['origin_native_yx']), z, regions, largest, reference['design_surface_m'])
    earlier = read(checked(WY/'northcheck_r1/out/NORTHERN_READBACK.json',
                           '137d20d9ec0c0bde21729ebafba34c82a7c137343201d108b3a9a6a27985c3c8'))
    south = read(checked(WY/'verify_r1/out/WATERWAY_CHECK.json',
                         'ebb6d7f76495cfc15b03a78bfe498bbda861dd8ffdfb770a9c76e451eb22dfd5'))
    with np.load(checked(WY/'north_r1/out/NORTHERN_SPINE.npz', earlier['payload_sha256']),
                 allow_pickle=False) as f:
        spine = {k:f[k] for k in ('reach_id','stage_m','bed_m','chainage_km','native_yx')}
    return routes, water, depth, origin, transform, lakes, passing, earlier, spine, south


def aligned_values(array, origin, row, col, default):
    y, x = row-origin[0], col-origin[1]
    valid = (y>=0) & (x>=0) & (y<array.shape[0]) & (x<array.shape[1])
    out = np.full(row.shape, default, dtype=array.dtype)
    out[valid] = array[y[valid], x[valid]]
    return out


def sample_lakes(y, x, lakes):
    row, col = np.floor(y+.5).astype(int), np.floor(x+.5).astype(int)
    ids = np.zeros(y.shape, np.uint8)
    depths = np.full(y.shape, np.nan)
    stages = np.full(y.shape, np.nan)
    for name, (origin, z, _, _, stage) in lakes.items():
        local = aligned_values(z, origin, row, col, np.nan)
        ok = np.isfinite(local)
        assert not np.any(ids[ok])
        ids[ok], depths[ok], stages[ok] = LAKE_IDS[name], local[ok], stage
    return ids, depths, stages


def native_approach(point, lake_name, water, depth, origin, lakes, transform):
    """Find a short, face-connected wet route from a guide end into the named lake's open water."""
    center = np.asarray(point, dtype=int)
    radius = 128
    yy, xx = np.mgrid[-radius:radius+1, -radius:radius+1]
    yy, xx = yy + center[0], xx + center[1]
    wet = aligned_values(water, origin, yy, xx, False)
    d = aligned_values(depth, origin, yy, xx, np.nan)
    ids, named, _ = sample_lakes(yy, xx, lakes)
    target_id = LAKE_IDS[lake_name]
    d = np.where(ids != 0, named, d)
    passable = (d >= TRIAL_M) & ((ids == target_id) | (wet & (ids == 0)))
    lake_origin, _, regions, largest, _ = lakes[lake_name]
    goal = aligned_values(regions, lake_origin, yy, xx, 0) == largest
    report = dict(start_native_yx=center.tolist(), search_radius_native_cells=radius,
                  path_in_qualified_native_water=False, required_depth_m=TRIAL_M)
    if not passable[radius,radius] or not goal.any():
        return report
    size = passable.shape[1]
    prev = np.full(passable.size,-1,np.int32)
    start = radius*size+radius
    prev[start] = start
    queue = deque([start])
    while queue:
        flat = queue.popleft()
        y,x = divmod(flat,size)
        if goal[y,x]:
            route = [flat]
            while route[-1] != start:
                route.append(int(prev[route[-1]]))
            ij = np.unravel_index(np.asarray(route[::-1]),passable.shape)
            xy = np.column_stack((yy[ij],xx[ij]))
            units = xyz(transform,*xy.T)
            return dict(report, path_in_qualified_native_water=True,
                        path_native_yx=xy.tolist(), length_between_cell_centres_m=float(distance(units[:-1],units[1:]).sum()),
                        minimum_native_depth_m=float(d[ij].min()), open_lake_component_id=largest,
                        joins_lake_on_initial_cell=bool(goal[radius,radius]))
        for dy,dx in ((-1,0),(0,-1),(0,1),(1,0)):
            a,b = y+dy,x+dx
            if 0<=a<size and 0<=b<size and passable[a,b] and prev[a*size+b]<0:
                prev[a*size+b]=flat
                queue.append(a*size+b)
    return report


def section_width(passable, offsets):
    center = np.flatnonzero(offsets == 0.).item()
    left = np.cumprod(passable[:,center::-1], axis=1).sum(axis=1)
    right = np.cumprod(passable[:,center:], axis=1).sum(axis=1)
    return np.where(passable[:,center], offsets[center+np.maximum(right-1,0)] -
                    offsets[center-np.maximum(left-1,0)], 0.)


def geometry(fields, transform, chain):
    points = xyz(transform, fields['native_y'], fields['native_x'])
    spans = distance(points[:,0], points[:,-1])
    np.testing.assert_allclose(spans,100.,atol=.002,rtol=0)
    # Test each corner's orientation, including the closure corners across file chunks.
    rows = np.stack((fields['native_x'], fields['native_y']),axis=-1)
    corners = np.stack((rows[:-1,:-1],rows[1:,:-1],rows[1:,1:],rows[:-1,1:]),axis=2)
    edges = np.roll(corners,-1,axis=2)-corners
    following = np.roll(edges,-1,axis=2)
    turns = edges[...,0]*following[...,1] - edges[...,1]*following[...,0]
    typical = np.sign(np.median(turns))
    bad = np.any(turns*typical <= 0.,axis=2)
    pairs = cKDTree(points[:,1]).query_pairs(2*np.sin(150./(2*RADIUS_M)), output_type='ndarray')
    count = np.count_nonzero(chain[pairs[:,1]]-chain[pairs[:,0]]>300.)
    return dict(central_quads=int(bad.size), folded_quads=int(bad.sum()), nonlocal_150m_approaches=int(count),
                minimum_centre_step_m=float(distance(points[:-1,1], points[1:,1]).min()),
                maximum_centre_step_m=float(distance(points[:-1,1], points[1:,1]).max()))


def shore_report(inputs):
    routes, water, depth, origin, transform, lakes, _, earlier, _, south = inputs
    approaches = {}
    for route in routes:
        for end, side in ((route['source'],0),(route['destination'],-1)):
            if end in lakes:
                point = np.asarray(route['course_native_yx'][side])
                np.testing.assert_array_equal(point, earlier['nodes'][end][1])
                approaches[end] = native_approach(point, end, water, depth, origin, lakes, transform)
    assert set(approaches) == set(lakes)
    source = south['whole_southern_course']['section_controls']
    path = checked(WY/'verify_r1/out'/source['file'], source['sha256'])
    with np.load(path, allow_pickle=False) as archive:
        inside = archive['named_lake_id'][:,1] == LAKE_IDS['carrand']
        deep = (archive['stage_m'][:,1]-archive['bed_m'][:,1]) >= TRIAL_M
        rows = np.flatnonzero(inside & deep)
        assert rows.size
        y = np.floor(archive['native_y'][rows,1]+.5).astype(int)
        x = np.floor(archive['native_x'][rows,1]+.5).astype(int)
        lake_origin, _, regions, largest, _ = lakes['carrand']
        label = aligned_values(regions, lake_origin, y, x, 0)
        assert (label > 0).all()
        south_contact = dict(number_of_deep_lake_rows=len(rows), reaches_main_deep_component=bool((label==largest).any()),
                             first_deep_lake_native_yx=[int(y[0]),int(x[0])], last_deep_lake_native_yx=[int(y[-1]),int(x[-1])],
                             southern_track_sha256=source['sha256'])
    return dict(northern_native_approaches=approaches, southern_carrand_entrance=south_contact,
                same_deep_carrand_component=bool(approaches['carrand']['path_in_qualified_native_water']
                                                and south_contact['reaches_main_deep_component']),
                interpretation='The native routes give face-sharing wet cells with an approved depth of at least '
                               '5 m to the main deep body. Distances measure cell centres. A resolved 50 m '
                               'channel-to-lake fairway needs continuous stages, depths and two-ship width along the handoff.')


def run(args):
    data = Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp', BOX, root=data)
    manifest = verify_inputs()
    inputs = signed_inputs(data)
    shore = shore_report(inputs)
    if args.out.parent.name.startswith('shore_'):
        result = dict(registry_sha256=manifest['registry_sha256'], **shore)
        filename = 'SHORE.json'
    else:
        result = complete_readback(inputs, shore, manifest)
        filename = 'CHECK.json'
    (args.out/filename).write_text(json.dumps(result, indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key, type=Path, required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
