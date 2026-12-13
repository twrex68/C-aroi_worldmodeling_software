"""Reconstruct the two frozen comparison inputs from the signed LP controls."""
import hashlib
import json
from pathlib import Path

import numpy as np

from . import lp_fitted_river_courses as fitted
from . import lp_mega_rivers
from .completion import canonical_bytes
from .contracts import ContractError
from .lp_basin_corridor import RANGES
from .lp_district_window import grid_window
from .lp_terrain_bindings import LPGeologyMap, MODEL, checked_sha
from .obligations.registry_lib import Registry
from .safe_io import file_identity, load_json


REPO = MODEL.parents[1]
EVIDENCE = Path('ChatGPT/world_model/evidence')
RF = Path('v3_new_world/modeling/intermediates/rf1')
PACKAGE = Path('ChatGPT/world_model')
CONSUMER = PACKAGE / 'frozen_replay.py'
EXECUTION_HOLD = 'Frozen replay terrain execution is held before reservation and launch'
CASES = {'small': [1710, 2110, 540, 780], 'large': [1500, 2150, 380, 780]}
POSITIVE = [4003, 3722, 4010, 3729]
ENVELOPE = [4016, 3760, 4157, 3852]
PROXY = 'OBL-R43-1'
RIVER = 'OBL-D112-LP-MEGA-RIVERS'
IDENTITIES = {
    'small': 'db5fd4b9f404e666dca75ca7746e7ab6f7ec96c2d63f60bcb5a32fd77a78a574',
    'large': '2fc66ed748080bccd26dc890d1fc99a8bdd883e6388b0293cb12a1ae829b5a65',
}


def require(condition, message):
    if not condition:
        raise ContractError(message)


def profile_path(size):
    return PACKAGE / 'profiles' / f'frozen_replay_{size}_v1.json'


def registration(size):
    y0, y1, x0, x1 = CASES[size]
    def region(chart, halo):
        top, left, bottom, right = chart
        return dict(chart_yxyx=chart, halo_subcells=halo, native_bbox=[
            4048 + (top-halo)//45, 3734 + (left-halo)//39,
            4048 + (bottom+halo+44)//45, 3734 + (right+halo+38)//39])
    return dict(sheet='lp', native_origin_yx=[4048, 3734], subcells_yx=[45, 39],
                split_col=390, case='east_'+size, plain_local_bounds=CASES[size],
                front=region([y0, 312, y1, 390], 0),
                plain=region([y0, 390+x0, y1, 390+x1], 1))


def declaration(size):
    frame = registration(size)
    return dict(case=frame['case'], bounds=CASES[size],
                regions=[dict(sheet='lp', bbox=frame[k]['native_bbox']) for k in ('front', 'plain')],
                replay_control=profile_path(size).as_posix())


def river_clip(atlas, box):
    guide, meta = lp_mega_rivers.native_window(REPO, atlas.controls['mega_rivers'], box)
    course, fine = fitted.window(box)
    mask = guide.pop('mega_river_guide')
    segments = len(guide['mega_river_segment_index'])
    require(mask.dtype == bool and mask.shape == (box[2]-box[0], box[3]-box[1])
            and guide['mega_river_segment_index'].shape == (segments, 2)
            and guide['mega_river_segment_fraction'].shape == (segments, 2)
            and guide['mega_river_segment_yx'].shape == (segments, 2, 2),
            'Authored river window has inconsistent registration or segment geometry')
    points = len(course['fitted_river_chainage_m'])
    parts = len(fine['pieces'])
    offsets = course['fitted_river_offsets']
    require(course['fitted_river_native_yx'].shape == (points, 2)
            and course['fitted_river_chainage_m'].shape == (points,)
            and course['fitted_river_part'].shape == (parts,) and offsets.shape == (parts+1,)
            and offsets[0] == 0 and offsets[-1] == points and np.all(np.diff(offsets) >= 2),
            'Fitted river window has inconsistent parts, coordinates or chainage')
    return dict(native_bbox=box, guide_yx=(np.argwhere(mask) + box[:2]).tolist(),
                authored={k: v.tolist() for k, v in guide.items()}, edges=meta['edges'],
                nodes=meta['native_nodes'], fitted={k: v.tolist() for k, v in course.items()},
                pieces=fine['pieces'])


def collision(root, sources):
    table = RF/'range_types_ruled_20260925_v4/range_types_ruled.json'
    marine = RF/'l2_marine_registry_v2.json'
    crosswalk = PACKAGE/'obligations/CROSSWALK.json'
    for base, path in ((root, table), (root, marine), (REPO, crosswalk)):
        sources[path.as_posix()] = file_identity(base/path)['sha256']
    cb, = [r for r in load_json(root/marine)['convergent_boundaries'] if r['id'] == 'CB-01']
    ranges = {r['atlas_id']: r for r in load_json(root/table)['ranges']}
    linked = {}
    for link in load_json(REPO/crosswalk)['links']:
        if link['source'] == 'R89-1':
            row = ranges[link['a']]
            require(row['sheet'] == 'lp' and row['family_code'] == 10 and row['front_bearing_deg'] == 270,
                    'Incorrect signed collision range or front bearing')
            linked[link['a']] = dict(district=link['b'], range_id=row['range_id'], front_bearing_deg=270)
    require({k: v['district'] for k, v in linked.items()} == {'LP-R04': 'LP-E052', 'LP-R05': 'LP-E008'},
            'Incorrect signed range/district linkage')
    # R89-1 supersedes the polarity in v2. Only its R43 collision attributes survive.
    return dict(boundary=cb['id'], mechanism=cb['authored_reading'], volcanism=cb['volcanism'],
                trench=cb['trench'], arc='dead', trapped_basin='Carrand', descending_plate='Lishan',
                overriding_plate='Palantine', dip='east', ranges=linked,
                contact=dict(district='LP-E008', neighbor='LP-E024', flank='east',
                             role='hinterland', apply_collision_front=False))


def historical_inputs(root, size, frame, sources):
    case = frame['case']
    evidence = root/EVIDENCE
    preflight = load_json(evidence/'jn21/PREFLIGHT.json')
    binding = load_json(evidence/'rc21/bind_r1/out/C2.json')
    require(binding['window'] == [4048, 4113, 3734, 3764] and binding['subdivisions'] == frame['subcells_yx']
            and preflight['plain_first_col'] == frame['split_col'], 'Frozen chart registration changed')
    fixtures = load_json(evidence/'pr21/baseline_r1/out/FIXTURES.json')
    crop, = [c for c in fixtures['cases'] if c['name'] == case]
    require(crop['bounds'] == CASES[size], 'Frozen plain crop changed')
    fixture = EVIDENCE/'pr21/baseline_r1/out'/crop['input']
    sources[fixture.as_posix()] = checked_sha(root/fixture, crop['input_sha256'])
    expected = preflight['bounded_native_dispatch'][case]['reproduced_npy_sha256']
    for order in ('forward', 'reverse', 'restart'):
        checked_sha(evidence/'jn21/preflight_r1/w'/f'{case}_{order}/PLAIN.npy', expected)
    checked_sha(evidence/'pr21/repair_r2/out'/f'REPAIR_{case}_HEIGHT.npy', expected)
    audit = load_json(MODEL/'evidence/av26/read_r1/out/RULINGS.json')
    row, = [r for r in audit['results'] if r['obligation_id'] == 'OBL-R89-1']
    witness, = row['ranges']
    require(witness['range_id'] == 'LP-R05' and witness['front_placement'] == dict(
        status='fail', observed_bearing_deg=90, toe_col=389, edited_cells=804756)
        and witness['physical_asymmetry']['status'] == 'untested', 'Wrong-side historical witness changed')
    front = EVIDENCE/'ja21/candidate_r1/out/FRONT.npy'
    sources[front.as_posix()] = checked_sha(root/front, audit['front_sha256'])
    return dict(plain_npy_sha256=expected, archived_front=witness, comparison='detached frozen panels')


def build_input(project, size):
    """Read source bytes and run the registered clips. This does not run a terrain operator."""
    root = Path(project)
    frame = registration(size)
    sources = {}
    for path in ('AUTHOR_RULINGS_2026-09-21_R43.md', 'AUTHOR_RULINGS_2026-09-24_R89.md',
                 PACKAGE/'obligations/records/AUTHOR_ANSWERS_2026-11-23.md',
                 PACKAGE/'obligations/records/lp_mega_rivers_20261127/RULING.md',
                 PACKAGE/'obligations/records/lp_mega_rivers_20261127/author_map.png',
                 EVIDENCE/'mg27/trace_r3/out/TRACE.json', EVIDENCE/'ms27/register_r3/out/REGISTRATION.json',
                 EVIDENCE/'mr27/bindings_r3/out/RIVER_BINDINGS.json', EVIDENCE/'av26/read_r1/out/RULINGS.json'):
        sources[Path(path).as_posix()] = file_identity(REPO/path)['sha256']
    for path in (EVIDENCE/'jn21/PREFLIGHT.json', EVIDENCE/'rc21/bind_r1/out/C2.json',
                 EVIDENCE/'pr21/baseline_r1/out/FIXTURES.json', RF/'districts_20260920_v9/lp_districts.json',
                 RF/'districts_20260920_v9/lp_districts.npz'):
        sources[path.as_posix()] = file_identity(root/path)['sha256']
    range_path, range_sha = RANGES
    sources[range_path] = checked_sha(root/range_path, range_sha)
    geology = collision(root, sources)
    historical = historical_inputs(root, size, frame, sources)
    atlas = LPGeologyMap.load()
    ref = atlas.controls['mega_rivers']
    graph = load_json(REPO/ref['path'])
    sources[ref['path']] = checked_sha(REPO/ref['path'], ref['sha256'])
    require(graph['source_sha256'] == sources[graph['source']]
            and graph['registration_sha256'] == sources[(EVIDENCE/'ms27/register_r3/out/REGISTRATION.json').as_posix()]
            and graph['trace_sha256'] == sources[(EVIDENCE/'mg27/trace_r3/out/TRACE.json').as_posix()],
            'Signed river map, registration or trace differs')
    release = load_json(Path(load_json(fitted.POLICY)['destination'])/fitted.RELEASE)
    require(release['whole_lp_complete'] is False, 'Unexpected fitted course scope')
    # Keep the locator hit separate from the actual signed and fitted geometry.
    upstream = river_clip(atlas, POSITIVE)
    reference = load_json(MODEL/'evidence/mr27/bindings_r3/out/RIVER_BINDINGS.json')
    oracle, = [w for w in reference['windows'] if w['bbox'] == POSITIVE]
    require(len(upstream['guide_yx']) == oracle['guide_cells'] and
            len(upstream['authored']['mega_river_segment_index']) == oracle['segments'] and
            [edge['id'] for edge in upstream['edges']] == oracle['edges'] and
            [node['id'] for node in upstream['nodes']] == [oracle['node']], 'Same-branch river reference failed')
    edge, = [e for e in graph['edges'] if e['id'] == 'ink-07-e01']
    points = np.array(edge['native_yx'][8:17])
    margin = graph['map_registration']['locator_margin_native_px']
    envelope = np.r_[np.floor(points.min(0)-margin), np.ceil(points.max(0)+margin+1)].astype(int)
    require(envelope.tolist() == ENVELOPE, 'Signed branch locator differs')
    receiver, = [n for n in graph['nodes'] if n['id'] == edge['flow']['downstream_node']]
    table, instances = Registry(str(root)).districts()
    names = [''] + [r['district_instance_id'] for r in table['instances']]
    windows = {}
    for panel in ('front', 'plain'):
        box = frame[panel]['native_bbox']
        top, left, bottom, right = box
        block = table['block_px']
        owners = instances[np.arange(top, bottom)[:, None]//block, np.arange(left, right)//block]
        labels = grid_window(root/range_path, 'range_id', box)
        clip = river_clip(atlas, box)
        shared = max(0, min(bottom, ENVELOPE[2])-max(top, ENVELOPE[0])) * max(
            0, min(right, ENVELOPE[3])-max(left, ENVELOPE[1]))
        windows[panel] = dict(district_cells={names[i]: int((owners == i).sum()) for i in np.unique(owners)},
                              r89_range_cells=int(np.isin(labels, [4, 5]).sum()), envelope_cells=shared,
                              geology_source_bits=atlas.sample(np.arange(top, bottom)[:, None],
                                                             np.arange(left, right)).tolist(),
                              rivers=clip)
    return dict(schema='lp-frozen-replay-controls-v1', consumer=CONSUMER.as_posix(), registration=frame,
                sources=sources, collision=geology, geology_map=atlas.provenance, windows=windows,
                envelope=dict(bbox=ENVELOPE, edge=edge['id'], system=edge['system_id'],
                              flow=edge['flow'], receiver=receiver['water_contact']['water_body']),
                positive=upstream, fitted_release=dict(path=fitted.RELEASE, sha256=fitted.RELEASE_SHA256,
                    files=release['files'], whole_lp_complete=False), historical=historical)


def read_control(project, size, request):
    """Verify the installed companion and independently reproduce it from the live source chain."""
    require(size in CASES and canonical_bytes(request) == canonical_bytes(declaration(size)),
            'Exact frozen replay case, bounds, regions and companion required')
    path = profile_path(size)
    with (REPO/path).open('rb') as stream:
        raw = stream.read(65537)
    digest = hashlib.sha256(raw).hexdigest()
    require(digest == IDENTITIES[size], 'Frozen replay companion identity differs')
    control = json.loads(raw)
    require(canonical_bytes(build_input(project, size)) == canonical_bytes(control),
            'Live replay source or control differs')
    return control, dict(schema='lp-frozen-replay-input-receipt-v1', case=request['case'],
                         consumer=CONSUMER.as_posix(), path=path.as_posix(), control_sha256=digest,
                         consumer_sha256=file_identity(REPO/CONSUMER)['sha256'],
                         reader_sha256=file_identity(Path(__file__))['sha256'],
                         registration=control['registration'], collision=control['collision'],
                         plain_river_envelope_cells=control['windows']['plain']['envelope_cells'],
                         plain_authored_segments=len(control['windows']['plain']['rivers']['authored']['mega_river_segment_index']),
                         plain_fitted_parts=len(control['windows']['plain']['rivers']['pieces']),
                         archived_front=control['historical']['archived_front'],
                         plain_npy_sha256=control['historical']['plain_npy_sha256'])


def bind_registry_hit(registry, region, result, control):
    """Qualify just the signed hit on this exact comparison region."""
    bbox = region['bbox']
    front = bbox == control['registration']['front']['native_bbox']
    oid = PROXY if front else RIVER
    if front:
        cells = control['windows']['front']['district_cells']['LP-E008']
    else:
        locator, = [r['locator'] for r in registry.rows if r['obligation_id'] == oid and r['status'] == 'CURRENT']
        require(locator['type'] == 'bboxes', 'D-112 no longer has the signed envelope locator')
        intersections = [b for b in locator['yxyx_list'] if
                         b[0] < bbox[2] and b[1] < bbox[3] and bbox[0] < b[2] and bbox[1] < b[3]]
        require(intersections == [control['envelope']['bbox']], 'D-112 envelope placement differs')
        cells = control['windows']['plain']['envelope_cells']
    hit = next((h for h in result['hits'] if h['obligation_id'] == oid), None)
    require(hit and result['cells'] and hit['share_of_region'] == round(cells/result['cells'], 4),
            'Current ruling footprint differs from the signed replay input for '+oid)
    if hit['flag'] == 'BLOCK':
        hit['flag'] = 'FROZEN_INPUT'
        result['blocking'].remove(oid)
        result['passed'] = not result['blocking']
