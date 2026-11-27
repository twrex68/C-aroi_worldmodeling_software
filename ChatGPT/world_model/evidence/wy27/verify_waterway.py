"""Recover a publication and independently measure the saved Saral–Carrand strips."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import traceback

import numpy as np
from scipy.spatial import cKDTree

from build_waterway import BOX, CASES, HERE, parse_args, request, verify_inputs, write_json
from cearoi_native_geom_v1 import NativeTransform
from world_model.district_carver import execute
from world_model.lp_waterway import build_sections, load_course
from world_model.obligations import declared


TRIALS = (1.5, 3.0, 5.0)
PROFILES = 'ChatGPT/world_model/profiles/'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked(path, signature):
    assert digest(path) == signature, path
    return path


def controls(root, native):
    def document(item):
        return json.loads(checked(root / item['path'], item['sha256']).read_bytes())

    def profile(name, signature):
        return document({'path': PROFILES + name, 'sha256': signature})

    approval = profile('saral_width_amendment_approval_v1.json',
                       'b7bab5bf54e0bc202f2c975fde576586eef7131b772baff49a9bff6ba9fb114f')
    assert approval['approved']
    stages = profile('lp_d109_water_and_high_plains_v1.json',
                     'd746cad388c089fbbcb448c5cd7ac59537ce2dad6a765065950eb780f39a14a8')
    nav = profile('lp_d111_inland_navigation_v1.json',
                  'ccdfa6a517738e0671da74b9eec0f6465c0b543dd829bdfc5c65f57b05c93e25')
    assert approval['direction'] == nav['connector_hierarchy']['saral_specific_control']
    design = document(approval['amended_control'])
    direction = document(approval['direction'])
    archive = design['payload']
    with np.load(checked(native / archive['path'], archive['sha256']), allow_pickle=False) as src:
        south = {key: src[key] for key in ('chainage_km', 'native_yx', 'water_m', 'width_km',
                                           'depth_m', 'mean_depth_m', 'flank_exponent')}
    course = document(design['basis_inputs']['route'])['features'][0]
    assert course['id'] == 'saral.main'
    np.testing.assert_array_equal(south['native_yx'], course['course_native_yx'])
    np.testing.assert_allclose([south['width_km'].min(), south['width_km'].max()], direction['width_min_max_km'])
    assert len(south['water_m']) == 2600 and np.all(np.diff(south['water_m']) <= 0)
    south['flat'] = design['central_flat_halfwidth_fraction']
    south['length_m'] = south['chainage_km'][-1] * 1000
    south['stages'] = {name: stages['lakes'][name]['design_surface_m'] for name in ('saral', 'carrand')}
    assert south['stages'] == {'saral': 1280.16, 'carrand': 914.4}
    sparse = {}
    for name, code in [('saral', 4), ('carrand', 1)]:
        lake = document(design['basis_inputs'][name])
        item = lake['payload']
        assert item['sha256'] == stages['lakes'][name]['bed_payload']['sha256']
        with np.load(checked(native / item['path'], item['sha256']), allow_pickle=False) as src:
            depths = np.full(tuple(lake['shape']), np.nan)
            depths[src['cell_y'], src['cell_x']] = src['depth_m']
        sparse[code] = (lake['origin_native_yx'], depths, south['stages'][name])
    inventory = document(design['basis_inputs']['geometry'])
    transform = NativeTransform.from_json(checked(native / inventory['inputs']['registration'],
                                                  inventory['expected_sha256']['registration']))
    cargo = nav['cargo_passing']
    assert cargo['minimum_simultaneous_vessels'] == 2
    envelope = 2 * np.hypot(cargo['maximum_length_m'], cargo['maximum_beam_m']) + 3 * cargo['maximum_beam_m']
    return south, sparse, transform, float(envelope)


def journal(path, selection):
    record, = path.glob('commit-*.json')
    item = json.loads(record.read_bytes())
    assert (item['schema'], item['sequence'], item['previous']) == ('checkpoint-commit-v1', 1, None)
    state = item['state']
    assert state['request'] == selection
    encoded = json.dumps(state, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()
    assert hashlib.sha256(encoded).hexdigest() == item['signature']
    ref = item['blob']
    assert ref['path'] == 'blobs/' + ref['sha256'] + '.bin'
    payload = checked(path / ref['path'], ref['sha256'])
    assert payload.stat().st_size == ref['bytes']
    with np.load(payload, allow_pickle=False) as stream:
        fields = {name: stream[name] for name in stream.files}
    return item, fields


def units(transform, y, x):
    latitude, longitude = np.radians(transform.latlon(y, x))
    return np.stack((np.cos(latitude) * np.cos(longitude), np.cos(latitude) * np.sin(longitude),
                     np.sin(latitude)), axis=-1)


def arc_m(first, second):
    return 2 * 10512070.0 * np.arcsin(np.minimum(1.0, np.linalg.norm(first - second, axis=-1) / 2))


def check_positions(fields, transform, south, distance):
    points = units(transform, fields['native_y'], fields['native_x'])
    zero = np.flatnonzero(fields['offset_m'] == 0).item()
    centre = points[:, zero, :]
    across = arc_m(points, centre[:, None, :])
    np.testing.assert_allclose(across, np.broadcast_to(abs(fields['offset_m']), across.shape), rtol=0, atol=.001)
    knots = south['chainage_km'] * 1000
    lo = np.clip(np.searchsorted(knots, distance, side='right') - 1, 0, len(knots) - 2)
    route = units(transform, *south['native_yx'].T)
    np.testing.assert_allclose(arc_m(route[lo], centre), distance - knots[lo], rtol=0, atol=.002)
    np.testing.assert_allclose(arc_m(centre, route[lo + 1]), knots[lo + 1] - distance, rtol=0, atol=.002)
    assert (np.sum(np.cross(route[lo], route[lo + 1]) * (points[:, -1] - points[:, 0]), axis=1) > 0).all()
    return float(abs(across - abs(fields['offset_m'])).max())


def measure(fields, selection, south, sparse, transform, passing):
    indices = np.arange(*selection['station_cells'])
    distance = np.minimum(indices * 50., south['length_m'])
    offsets = np.arange(-3050., 3051., 50.)
    np.testing.assert_array_equal(fields['station_index'], indices)
    np.testing.assert_array_equal(fields['offset_m'], offsets)
    np.testing.assert_allclose(fields['chainage_m'], distance, rtol=0, atol=1e-7)
    error = check_positions(fields, transform, south, distance)
    def interpolate(key):
        return np.interp(distance, south['chainage_km'] * 1000, south[key])

    flat = south['flat']
    width = interpolate('width_km') * 1000
    depth = interpolate('depth_m')
    mean = interpolate('mean_depth_m')
    exponent = (1 - flat) / (mean / depth - flat) - 1
    for key, target in [('water_width_m', width), ('centre_depth_m', depth), ('flank_exponent', exponent)]:
        np.testing.assert_allclose(fields[key], target, rtol=1e-11, atol=1e-8)
    original = south['water_m']
    first, last = south['stages']['saral'], south['stages']['carrand']
    regional = first + (last - first) * (interpolate('water_m') - original[0]) / (original[-1] - original[0])
    ratio = abs(offsets)[None, :] * 2 / width[:, None]
    wet = ratio < 1
    stage = np.where(wet, regional[:, None], np.nan)
    expected_depth = depth[:, None] * np.clip((1 - ratio) / (1 - flat), 0, 1) ** exponent[:, None]
    expected_depth[~wet] = np.nan
    rows, cols = (np.floor(fields[key] + .5).astype(np.int64) for key in ('native_y', 'native_x'))
    ids = np.zeros(wet.shape, dtype=np.uint8)
    for code, (origin, grid, level) in sparse.items():
        y, x = rows - origin[0], cols - origin[1]
        inside = (y >= 0) & (x >= 0) & (y < grid.shape[0]) & (x < grid.shape[1])
        iy, ix = np.nonzero(inside)
        retained = np.isfinite(grid[y[inside], x[inside]])
        take = iy[retained], ix[retained]
        assert not ids[take].any()
        ids[take], stage[take], expected_depth[take] = code, level, grid[y[take], x[take]]
    wet |= ids > 0
    np.testing.assert_array_equal(fields['named_lake_id'], ids)
    np.testing.assert_array_equal(fields['wet'], wet)
    np.testing.assert_allclose(fields['stage_m'], stage, rtol=0., atol=2e-9)
    np.testing.assert_allclose(fields['bed_m'], stage - expected_depth, rtol=0., atol=2e-9)
    actual = fields['stage_m'] - fields['bed_m']
    zero = np.flatnonzero(offsets == 0).item()
    trials = {}
    for threshold in TRIALS:
        clear = wet & (actual >= threshold)
        widths = []
        for row in clear:
            left = np.flatnonzero(~row[:zero + 1][::-1])
            right = np.flatnonzero(~row[zero:])
            li = zero - left[0] + 1 if left.size else 0
            ri = zero + right[0] - 1 if right.size else len(row) - 1
            widths.append(float(max(0., offsets[ri] - offsets[li])))
        trials[str(threshold)] = {'minimum_measured_width_m': min(widths),
                                  'rows_meeting_two_hull_screen': sum(v >= passing for v in widths)}
    return {'rows': len(distance), 'chainage_km': [float(distance[0] / 1000), float(distance[-1] / 1000)],
            'published_wet_samples': int(wet.sum()), 'protected_lake_samples': int((ids > 0).sum()),
            'width_at_depth': trials, 'analytic_water_width_min_max_m': [float(width.min()), float(width.max())],
            'centre_depth_min_max_m': [float(actual[:, zero].min()), float(actual[:, zero].max())],
            'maximum_geographic_offset_error_m': error}


def continuous_section_bounds(south, passing):
    # On one control interval width, central depth and mean depth are affine.
    # mean/depth is a ratio of positive affine functions, hence monotone.
    # Its derived flank exponent also lies between its endpoint values.
    # For 0<t/D<1, the width at depth t decreases as p increases.
    def neighbour_min(values):
        return np.minimum(values[:-1], values[1:])
    centre = neighbour_min(south['depth_m'])
    width = 1000. * neighbour_min(south['width_km'])
    exponent = np.maximum(south['flank_exponent'][:-1], south['flank_exponent'][1:])
    flat = south['flat']
    np.testing.assert_allclose(south['flank_exponent'], (1 - flat) / (south['mean_depth_m'] / south['depth_m'] - flat) - 1)
    answer = {}
    for trial in TRIALS:
        bounds = np.where(centre >= trial, width * (1 - (1 - flat) * (trial / centre) ** (1 / exponent)), 0)
        index = int(bounds.argmin())
        assert (bounds >= passing).all()
        answer[str(trial)] = {'minimum_guaranteed_width_m': float(bounds[index]),
                              'limiting_interval_km': south['chainage_km'][index:index+2].tolist()}
    return {'intervals': len(width), 'length_km': float(south['length_m'] / 1000),
            'continuous_bank_to_bank_width_lower_bound_m': float(width.min()), 'bounds_by_depth_m': answer,
            'basis': 'Conservative analytic bound over every interpolated main section before applying signed lake-cell precedence. Does not certify bends, protected lake entrances, or operating hydraulics.'}


def bounded_readback(args, native, south, sparse, transform, passing):
    # Only use the latest job that actually succeeded and relinquished ownership.
    owners = sorted(HERE.glob('water_r*_owner.result.json'), key=lambda p: int(p.name.split('_')[1][1:]))
    owner, = [p for p in owners if json.loads(p.read_bytes())['exit_code'] == 0][-1:]
    result = json.loads(owner.read_bytes())
    assert result['accounting']['active_processes'] == 0 and result['state'] == 'WORKER_EXITED'
    build = HERE / owner.name.split('_owner')[0] / 'out'
    inventory = json.loads((build / 'BUILD.json').read_bytes())
    expected_order = [('forward', k) for k in CASES] + [('reverse', k) for k in reversed(CASES)]
    assert [(r['order'], r['case']) for r in inventory['records']] == expected_order
    assert [r['case'] for r in inventory['records'] if r['interrupted_after_blob']] == ['saral_end']
    original = build / 'reverse/saral_end'
    destination = args.out / 'resume'
    shutil.copytree(original, destination)
    assert not list((destination / 'journal').glob('commit-*.json'))
    orphan, = (destination / 'journal/blobs').glob('*.bin')
    original_hash = digest(orphan)
    path = args.work / 'resume.json'
    write_json(path, request(*CASES['saral_end']))
    execute(path, native, destination, resume=True)
    measured, references = {}, {}
    for name, span in CASES.items():
        selection = request(*span)
        raw, forward = journal(build / 'forward' / name / 'journal', selection)
        path = destination if name == 'saral_end' else build / 'reverse' / name
        repeat, reverse = journal(path / 'journal', selection)
        assert raw == repeat and forward.keys() == reverse.keys()
        for key in forward:
            np.testing.assert_array_equal(forward[key], reverse[key], strict=True)
        if name == 'saral_end':
            assert raw['blob']['sha256'] == original_hash
        record = measure(forward, selection, south, sparse, transform, passing)
        cargo = raw['state']['cargo']
        assert cargo['minimum_contiguous_width_at_trial_depth_m'] == record['width_at_depth']['5.0']['minimum_measured_width_m']
        if name.endswith('end'):
            assert record['protected_lake_samples'] > 0
        else:
            assert record['protected_lake_samples'] == 0
        measured[name] = dict(record, payload_sha256=raw['blob']['sha256'])
        references[name] = forward
    for reach in ('broad', 'narrow'):
        big, small = reach + '_outer', reach + '_inner'
        first = CASES[small][0] - CASES[big][0]
        stop = CASES[small][1] - CASES[big][0]
        for key, large in references[big].items():
            expected = large if key == 'offset_m' else large[first:stop]
            np.testing.assert_array_equal(expected, references[small][key], strict=True)
    return {'source_build_owner': owner.name, 'source_build_owner_sha256': digest(owner), 'windows': measured,
            'nested_windows_bit_exact': True, 'both_orders_bit_exact': True,
            'separate_worker_completed_interrupted_publication': True}, references


def centre_spans(ok, mid):
    """Measure the contiguous passable span between the two outermost sample centres."""
    # Quarter/half widths elsewhere in a row cannot bridge a dry or shallow hole.
    n = ok.shape[1]
    left = np.max(np.where(~ok[:, :mid + 1], np.arange(mid + 1), -1), axis=1) + 1
    right = np.min(np.where(~ok[:, mid:], np.arange(mid, n), n), axis=1) - 1
    return np.maximum(0, right - left) * 50


def assess_strip(points_y, points_x):
    """Native y increases south; a convex cell must turn consistently at all four corners."""
    poly = np.stack((points_y, points_x), axis=-1)
    verts = np.stack((poly[:-1, :-1], poly[1:, :-1], poly[1:, 1:], poly[:-1, 1:]), axis=-2)
    edges = np.roll(verts, -1, axis=-2) - verts
    following = np.roll(edges, -1, axis=-2)
    twice_areas = edges[..., 0] * following[..., 1] - edges[..., 1] * following[..., 0]
    return np.any(twice_areas <= 0, axis=-1)


def streamed_course(args, native, south, sparse, transform, passing, references):
    total = int(np.ceil(south['length_m'] / 50)) + 1
    course = load_course(native)
    chunks = []
    witnesses = {name: np.zeros(stop-first, bool) for name, (first, stop) in CASES.items()}
    arrays = {k: [] for k in ('station_index', 'chainage_m', 'water_width_m', 'wet_centres_width_m',
                              'clear_1p5_m', 'clear_3_m', 'clear_5_m', 'native_y', 'native_x',
                              'bed_m', 'stage_m', 'named_lake_id')}
    checked_samples = all_wet = all_lake = 0
    for first in range(0, total, 512):
        stop = min(first + 512, total)
        fields = build_sections(course, first, stop)
        proof = measure(fields, request(first, stop), south, sparse, transform, passing)
        ok = fields['wet']
        mid = ok.shape[1] // 2
        assert fields['offset_m'][mid] == 0 and mid > 1
        measured_depth = fields['stage_m'] - fields['bed_m']
        for key in ('station_index', 'chainage_m', 'water_width_m'):
            arrays[key].append(fields[key])
        for key in ('native_y', 'native_x', 'bed_m', 'stage_m', 'named_lake_id'):
            arrays[key].append(fields[key][:, mid-1:mid+2].copy())
        arrays['wet_centres_width_m'].append(centre_spans(ok, mid))
        for trial, name in zip(TRIALS, ('clear_1p5_m', 'clear_3_m', 'clear_5_m'), strict=True):
            width = centre_spans(ok & (measured_depth >= trial), mid)
            assert width.min() == proof['width_at_depth'][str(trial)]['minimum_measured_width_m']
            arrays[name].append(width)
        for name, (begin, end) in CASES.items():
            a, b = max(first, begin), min(stop, end)
            if a >= b:
                continue
            witnesses[name][a-begin:b-begin] = True
            for key, values in fields.items():
                expected = references[name][key]
                if key == 'offset_m':
                    np.testing.assert_array_equal(expected, values, strict=True)
                else:
                    np.testing.assert_array_equal(expected[a-begin:b-begin], values[a-first:b-first], strict=True)
        # Explicit metadata identifies every hashed C-order array.
        checksum = hashlib.sha256()
        for key in sorted(fields):
            values = fields[key]
            checksum.update(json.dumps([key, values.dtype.str, values.shape]).encode())
            checksum.update(values.tobytes(order='C'))
        chunks.append({'first': first, 'stop': stop, 'arrays_sha256': checksum.hexdigest()})
        checked_samples += ok.size
        all_wet += int(ok.sum())
        all_lake += proof['protected_lake_samples']
    assert all(hit.all() for hit in witnesses.values())
    arrays = {key: np.concatenate(parts) for key, parts in arrays.items()}
    arrays['lane_offset_m'] = np.array([-50., 0., 50.])
    s = arrays['chainage_m']
    np.testing.assert_array_equal(arrays['station_index'], np.arange(total))
    folds = assess_strip(arrays['native_y'], arrays['native_x'])
    points = units(transform, arrays['native_y'], arrays['native_x'])
    # Each of the centre lane's two 50 m strips participates in every interval.
    # Deploy a 100 m wide central witness, large enough for the 79.52 m case.
    assert 100 >= passing
    lateral = arc_m(points[:, 0], points[:, 2])
    np.testing.assert_allclose(lateral, 100., rtol=0, atol=.001)
    lane_depth = arrays['stage_m'] - arrays['bed_m']
    forward = np.diff(arrays['stage_m'], axis=0)
    rise = np.max(forward, axis=1)
    grade = 1000. * abs(forward) / np.diff(s)[:, None]
    failed = (arrays['clear_5_m'] < passing) | (arrays['wet_centres_width_m'] <= 1000)
    # Flag nearby non-neighbouring centreline samples. With max 50 m spacing,
    # a pair of path points within 100 m has sample witnesses within 150 m.
    pairs = cKDTree(points[:, 1]).query_pairs(2 * np.sin(150. / (2 * 10512070.0)), output_type='ndarray')
    separate = pairs[np.abs(s[pairs[:, 1]]-s[pairs[:, 0]]) > 300.]
    arrays['folded_cargo_quads'] = folds
    archive = args.out / 'CARGO_COURSE.npz'
    np.savez_compressed(archive, **arrays)
    with np.load(archive, allow_pickle=False) as reread:
        for key in arrays:
            np.testing.assert_array_equal(reread[key], arrays[key], strict=True)
    idx = int(arrays['clear_5_m'].argmin())
    g_row, g_lane = np.unravel_index(grade.argmax(), grade.shape)
    return {'station_rows': total, 'cross_columns': int(checked_samples // total), 'constructed_samples': checked_samples,
            'wet_samples': all_wet, 'protected_lake_samples': all_lake, 'length_km': float(s[-1] / 1000),
            'sample_spacing_m': 50., 'last_interval_m': float(s[-1] - s[-2]),
            'required_two_hull_width_m': passing, 'minimum_contiguous_width_between_wet_centres_m': float(arrays['wet_centres_width_m'].min()),
            'minimum_5m_depth_contiguous_width_m': float(arrays['clear_5_m'][idx]), 'first_limiting_chainage_km': float(s[idx]/1000),
            'rows_missing_width_or_depth_screen': int(failed.sum()), 'rows_with_shallow_central_100m_witness': int((~np.all(lane_depth >= 5, axis=1)).sum()),
            'minimum_depth_on_three_lane_samples_m': float(lane_depth.min()), 'central_quads_tested_including_chunk_seams': folds.size,
            'folded_central_quads': int(folds.sum()), 'net_channel_fall_m': float(arrays['stage_m'][0, 1] - arrays['stage_m'][-1, 1]),
            'forward_stage_rises_above_micrometre': int((rise > 1e-6).sum()), 'largest_forward_rise_m': float(max(0., rise.max())),
            'maximum_sampled_absolute_surface_grade_m_per_km': float(grade[g_row, g_lane]),
            'maximum_grade_start_chainage_km': float(s[g_row] / 1000), 'maximum_grade_lane_offset_m': float(arrays['lane_offset_m'][g_lane]),
            'nonlocal_centre_pairs_within_150m_separated_over_300m_along_course': len(separate),
            'section_controls': {'file': archive.name, 'bytes': archive.stat().st_size, 'sha256': digest(archive)},
            'chunk_identity_rule': 'SHA256 of sorted field names, each encoded as JSON [name,dtype.str,shape], immediately followed by its C-order bytes.',
            'chunks': chunks, 'all_published_window_samples_bit_exact': True,
            'coverage': 'Every 50 m chainage row and both mouths. All 123 bed and water samples per row independently reconstructed before releasing each chunk. The saved three lateral columns and width series span the full course. Orientation checks cover both central quadrilaterals on every intervening interval. Operating-flow hydraulics, off-grid shoals and hull dynamics remain untested.'}


def run(args):
    native = Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp', BOX, root=native)
    manifest = verify_inputs()
    south, sparse, transform, passing = controls(args.root, native)
    bounded, references = bounded_readback(args, native, south, sparse, transform, passing)
    full = streamed_course(args, native, south, sparse, transform, passing, references)
    write_json(args.out / 'WATERWAY_CHECK.json', {'registry_sha256': manifest['registry_sha256'],
               'bounded_published_strips': bounded, 'continuous_design_before_lake_precedence': continuous_section_bounds(south, passing),
               'whole_southern_course': full, 'operating_flow_and_loaded_draft_proven': False})


if __name__ == '__main__':
    args = parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    try:
        run(args)
    except Exception:
        (args.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
