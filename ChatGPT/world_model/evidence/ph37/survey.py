"""Bind the exact paired D-111 patches, stamp 133 and an unoccupied coast approach."""

import csv
import os
from pathlib import Path
import tempfile

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from cearoi_metric_v1 import plains_height_m
from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.hd35.survey import course, leaves
from world_model.evidence.hm33.survey import global_coast
from world_model.evidence.ro28.region import RANGES, ROUGH, km, sphere, stable
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_district_window import INPUTS, RF, rift_window
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_mega_rivers import REFERENCE, native_window
from world_model.lp_production_store import publish
from world_model.lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from world_model.lp_ruled_terrain import RuledTerrainPatches
from world_model.lp_terrain_bindings import LPGeologyMap, checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent
BOX = np.array([1080, 4880, 2200, 6550])
CATALOG = 'restart/whole-LP/catalog-c83b7fb8984c/BUILD.json'
PATCHES = EVIDENCE / 'xp27/patches_r1/out/PATCHES.json'
STAMP_BOX = [1864, 5617, 1935, 5711]


def mark(mask, box, value=True):
    a, b = np.maximum(box[:2], BOX[:2]) - BOX[:2]
    c, d = np.minimum(box[2:], BOX[2:]) - BOX[:2]
    if a < c and b < d:
        mask[a:c, b:d] = value


def protected(root, shape, sub):
    result = np.zeros(shape, bool)
    groups = {}
    registry = load_json(EVIDENCE.parent / 'obligations/REGISTRY.json')
    for row in registry['obligations']:
        if row['status'] != 'CURRENT' or not row['obligation_id'].startswith(('OBL-R127-1-P', 'OBL-R127-1-L', 'OBL-R128-1-L')):
            continue
        for identity in leaves(row['locator']):
            if identity['type'] == 'bbox':
                mark(result, identity['yxyx'])
            if identity['type'] == 'npz_label':
                groups.setdefault((identity['path'], identity['key']), set()).update(identity['values'])
    for (name, key), values in groups.items():
        with np.load(root / name) as packet:
            result |= np.isin(packet[key][sub], list(values))
    river = native_window(HERE.parents[3], REFERENCE, BOX.tolist())[0]['mega_river_guide'].astype(bool)
    return result | nd.binary_dilation(river, iterations=6)


def occupied_blocks(store, build, shape):
    occupied = np.zeros(shape, bool)
    with (store / build['land_coverage_table']).open(encoding='utf8', newline='') as source:
        for row in csv.DictReader(source):
            if not int(row['distinct_50m_dry_samples']):
                continue
            by, bx = map(int, row['block'].split('/'))
            mark(occupied, [by * 96, bx * 96, (by + 1) * 96, (bx + 1) * 96])
    for group in ('cj30/survey_r2', 'nj30/survey_r1', 'la33/survey_r1', 'ln33/survey_r1'):
        for row in load_json(EVIDENCE / group / 'out/CONTACTS.json')['contacts']:
            mark(occupied, row.get('owner_box', row.get('owner')))
    return occupied


def downstream_contacts(store, build, valid, owners, reserve, site, step, base_limit, args):
    """Read immutable downstream grades, looking for shared ordinary-ground faces."""
    report = []
    chosen = None
    areas = {}
    with (store / build['land_coverage_table']).open(encoding='utf8', newline='') as source:
        areas = {row['block']: int(row['distinct_50m_dry_samples']) for row in csv.DictReader(source)}
    for label, release_path, pack in [
        ('22/53 to fjord', 'ht35/export_r1/out/PUBLISHED.json', 'restart/hill-country/22-53-f27349b0d473/terrain-and-drainage.npz'),
        ('19/63 to coast', 'hh35/export_r7/out/PUBLISHED.json', 'restart/hill-country/19-63-v11/terrain-and-drainage.npz'),
    ]:
        saved = load_json(EVIDENCE / release_path)
        receipt = saved['release']
        assert file_identity(store / receipt['manifest'])['sha256'] == receipt['sha256']
        identity = saved.get('restart_identity') or load_json(store / receipt['manifest'])['files'][pack]
        assert file_identity(store / pack) == identity
        with np.load(store / pack) as packet:
            c = packet['coords']
            heights = packet['height']
            codes = packet['codes']
            h, w = map(int, packet['subdivision'])
            frame = [float(packet[name]) for name in ('lat', 'lon', 'dy', 'dx')]
        local = (c >= BOX[:2] + 1).all(axis=1) & (c < BOX[2:] - 1).all(axis=1)
        native_owner = np.zeros(valid.shape, bool)
        native_owner[tuple((c[local] - BOX[:2]).T)] = True
        public_areas = saved['physical_blocks']
        own = owners.copy()
        base_eligible = valid | site
        for name, control in public_areas.items():
            if areas.get(name, 0) != control['samples']:
                continue
            by, bx = map(int, name.split('/'))
            mark(own, [by * 96, bx * 96, (by + 1) * 96, (bx + 1) * 96], False)
        for group in ('cj30/survey_r2', 'nj30/survey_r1', 'la33/survey_r1', 'ln33/survey_r1'):
            for row in load_json(EVIDENCE / group / 'out/CONTACTS.json')['contacts']:
                mark(own, row.get('owner_box', row.get('owner')))
        assert not np.any(base_eligible & reserve)
        allowed = base_eligible & ~(own | native_owner)
        groups, _ = nd.label(allowed)
        start = np.unique(groups[site])
        if len(start) != 1 or not start[0]:
            report.append(dict(name=label, contact_faces=0, reason='Protected ground separates source components'))
            continue
        connected = groups == start[0]
        points = np.argwhere(site)
        tree = cKDTree(points * step)
        candidates = []
        qualifying = []
        for i in np.flatnonzero(local):
            p = c[i] - BOX[:2]
            for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if not connected[p[0] + a, p[1] + b]:
                    continue
                r = slice(None) if not a else (0 if a < 0 else -1)
                j = slice(None) if not b else (0 if b < 0 else -1)
                face_height = heights[i, r, j]
                face_codes = codes[i, r, j]
                finite = (face_codes > 0) & np.isfinite(face_height)
                if not finite.any():
                    continue
                index = int(np.argmin(np.where(finite, face_height, np.inf)))
                height = float(face_height[index]); distance = float(tree.query((p + [a, b]) * step)[0])
                row = dict(native_yx=c[i].tolist(), dry_new_neighbor=(c[i] + [a, b]).tolist(),
                           fine_rc=[index if not a else (0 if a < 0 else h-1), index if not b else (0 if b < 0 else w-1)],
                           terminal_ground_m=height, direct_distance_km=distance)
                candidates.append(row)
                if height < base_limit:
                    qualifying.append(row)
        report.append(dict(name=label, contact_faces=len(candidates), contact_faces_below_signed_base_minus_25=len(qualifying),
                           current_release=receipt, inherited_restart=pack, native_subdivision=[h,w],
                           closest_eligible=sorted(qualifying,key=lambda r:r['direct_distance_km'])[:10],
                           lowest_faces=sorted(candidates,key=lambda r:r['terminal_ground_m'])[:10]))
        if label == '22/53 to fjord' and qualifying:
            nearest = min(row['direct_distance_km'] for row in qualifying)
            inner = [row for row in qualifying if row['direct_distance_km'] <= nearest + 3.
                     and (2 < row['fine_rc'][0] < h - 3 or 2 < row['fine_rc'][1] < w - 3)]
            selected = min(inner, key=lambda row: row['direct_distance_km'])
            chosen = selected | dict(current_release=receipt, inherited_restart=pack, native_subdivision=[h,w], chart=frame)
            chosen = allowed, chosen
    write(args.out / 'DOWNSTREAM.json', dict(base_limit_m=base_limit, downstream=report))
    return chosen


def peak_control(data, transform, stamp, coast_tree):
    source_ranges = data / (RF + 'ranges_20260918_v3/lp_ranges.json')
    source_tiers = data / (RF + 'lone_tier_thresholds_v1.json')
    source_overrides = data / (RF + 'authored_lone_classes_v1.json')
    width = load_json(source_ranges)['characteristic_stamp_px']
    tiers = load_json(source_tiers)
    overrides = load_json(source_overrides)
    norm = int(stamp.sum()) / width
    assert '133' not in overrides['lp'] and tiers['q85'] <= norm < tiers['q95']
    weights = nd.distance_transform_edt(stamp, sampling=transform.mean_step_km(64.))
    summit = np.asarray(np.unravel_index(weights.argmax(), stamp.shape)) + BOX[:2]
    lat, lon = transform.latlon(*summit)
    coast_distance = km(coast_tree.query(sphere(transform, *summit))[0])
    local_base = float(plains_height_m(coast_distance))
    source_summit = []
    for block in ('19-58', '19-59'):
        packet = EVIDENCE / 'hm33/survey_r1/out' / (block + '.npz')
        with np.load(packet) as saved:
            source_summit.append(float(np.nanmedian(saved['source_summit_m'][saved['stamp_id'] == 133])))
    cap = overrides['tiers_cap_m']['large']
    # R22 gives a cap. The existing normalized-size rule provides a reproducible target under it.
    target = cap * stable('lp', 'tier', 133, 'large') * (.88 + .12 * (norm - tiers['q85']) / (tiers['q95'] - tiers['q85']))
    return dict(stamp=133, source_cells=int(stamp.sum()), norm=norm, tier='large', cap_m=cap,
                matched_historical_support_m=source_summit, peak_target_m=min(cap, target),
                regional_base_m=local_base, peak_yx=summit.tolist(), latlon=[lat, lon],
                inputs={p.name: file_identity(p) for p in (source_ranges, source_tiers, source_overrides)})


def route_diagnosis(args, site, signed, stamp, valid, broad, water, shore, owner, painted, fixed, rough, step):
    report = []
    variants = {
        'current': valid,
        'another_rough_front_handoff': broad & ~owner & ~painted & ~fixed,
        'exact_prior_ownership_needed': broad & ~painted & ~fixed,
        'carried_fjord_or_highland_handoff_needed': broad & ~fixed,
        'all_ordinary_ground': broad,
    }
    start = np.argwhere(site)
    blocked = dict(prior=owner, authored_geology=painted, fixed_basin_rift_or_river=fixed, rough=rough != 0)
    for name, allowed in variants.items():
        lab, _ = nd.label(allowed)
        for label, seeds in [('west', signed == 58), ('east', signed == 59), ('stamp', stamp)]:
            components = np.unique(lab[seeds])
            reached = np.isin(lab, components[components != 0])
            face = nd.binary_dilation(reached) & ~reached
            row = dict(scope=name, origin=label, components=components.tolist(), reachable_native=int(reached.sum()))
            row['adjacent_controls'] = {k: int(np.sum(face & m)) for k, m in blocked.items()}
            row['marine_contacts'] = int((face & water).sum())
            row['eligible_marine_contacts'] = int((face & shore).sum())
            row['other_source_reach'] = {k: int(np.sum(reached & m)) for k, m in [('west', signed == 58), ('east', signed == 59), ('stamp', stamp)]}
            if np.any(face & water):
                edge = np.argwhere(face & water)
                n = cKDTree(edge * step).query(np.argwhere(seeds) * step)
                index = int(n[0].argmin()); loc = edge[n[1][index]]
                row['closest_ocean'] = (loc + BOX[:2]).tolist()
                row['closest_ocean_screen'] = {k: bool(m[tuple(loc)]) for k,m in blocked.items()}
                row['direct_distance_km'] = float(n[0][index])
            report.append(row)
    write(args.out / 'ROUTE_DIAGNOSIS.json', dict(status='NO_UNCONTROLLED_COAST_ROUTE', authority='D-111 and R100/R101/R102',
          centre=np.median(start + BOX[:2], axis=0).tolist(), rows=report))


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=root)
    declared.require_inside('lp', BOX.tolist(), root=root)
    policy = load_json(POLICY)
    store = Path(policy['destination'])
    build = load_json(store / CATALOG)
    sub = np.s_[BOX[0]:BOX[2], BOX[1]:BOX[3]]
    shape = tuple(BOX[2:] - BOX[:2])
    checked_sha(root / TRANSFORM, TRANSFORM_SHA)
    tr = NativeTransform.from_json(root / TRANSFORM)
    part = root / INPUTS['partition'][0]
    checked_sha(part, INPUTS['partition'][1])
    with np.load(part) as packet:
        classes = packet['cls']
        lakes = packet['lake_id']
    labs, _ = nd.label((classes <= 1) & (lakes == 0))
    ocean = labs == np.bincount(labs.ravel())[1:].argmax() + 1
    del labs
    coast_tree = cKDTree(sphere(tr, *global_coast(ocean).T))
    water = ocean[sub].copy()
    landclass = classes[sub].copy()
    valid = (landclass == 12) & (lakes[sub] == 0)
    del ocean, classes, lakes
    with np.load(root / RANGES) as packet:
        ranges = packet['range_id'][sub].copy()
        mountains = (packet['lone_mnt'] | packet['amb_mnt'])[sub].copy()
    with np.load(root / ROUGH) as packet:
        rough = packet['region_id'][sub].copy()
    original = np.zeros(shape, bool)
    mark(original, STAMP_BOX)
    stamp = original & mountains & (landclass == 5) & (ranges == 0)
    assert int(stamp.sum()) == 4897 and nd.label(stamp, structure=np.ones((3, 3)))[1] == 1
    source = RuledTerrainPatches(load_json(PATCHES))
    signed = np.zeros(shape, np.uint8)
    for x in (58, 59):
        code, mask = source.blocks[19, x]
        assert code == 2
        start = np.array([19, x]) * 96 - BOX[:2]
        view = signed[start[0]:start[0] + 96, start[1]:start[1] + 96]
        view[mask] = x
    owners = occupied_blocks(store, build, shape)
    control = protected(root, shape, sub)
    rift = rift_window(root / INPUTS['rift_floor'][0], BOX.tolist())
    by, bx = np.ogrid[BOX[0]:BOX[2], BOX[1]:BOX[3]]
    bits = LPGeologyMap.load().sample(by, bx)
    level, _ = AcceptedPlains().window(BOX.tolist())
    hard_reserve = control | rift | (bits != 0) | level['accepted_level_plain'].astype(bool)
    site = (signed != 0) | stamp
    guard_counts = {k: int((site & v).sum()) for k, v in {'prior': owners, 'fixed': control, 'rift': rift,
        'geology': bits != 0, 'accepted_plain': level['accepted_level_plain'].astype(bool), 'rough': rough != 0}.items()}
    assert not (site & (owners | hard_reserve | (ranges != 0))).any(), guard_counts
    assert np.all(rough[stamp] == 1) and not np.any(rough[signed != 0])
    assert np.all(valid[signed != 0]) and not (stamp & (signed != 0)).any()
    shore_eligibility = water & ~owners & ~control & (bits == 0)
    step = np.asarray(tr.mean_step_km(float(tr.latlon(1870, 5670)[0])))
    stamp_clearance = nd.distance_transform_edt(~stamp, sampling=step)
    # Include a bounded LP-1 flank around the mapped mountain. The model will carry
    # its raised datum, canyons and benches. Leave the rest of LP-1 to its region.
    workable_rough = (rough == 1) & (stamp_clearance <= 52.)
    reserve = hard_reserve | ((rough != 0) & ~workable_rough)
    foothill = (valid | stamp) & ~(reserve | (ranges != 0))
    valid = foothill & ~owners
    clear = nd.distance_transform_edt(valid, sampling=step)
    price = 1. + 3. * np.exp(-clear / 7.)
    # Seek an exterior receiver from the union. Keep both patches and the entire ridge complex together.
    route_diagnosis(args, site, signed, stamp, valid, (landclass == 12) | stamp,
                    water, shore_eligibility, owners, (bits != 0) | level['accepted_level_plain'].astype(bool),
                    control | rift | (ranges != 0), rough, step)
    coast_near = km(coast_tree.query(sphere(tr, *(np.argwhere(signed > 0) + BOX[:2]).T))[0])
    downstream = downstream_contacts(store, build, foothill, owners, reserve, site, step,
                                     float(plains_height_m(coast_near).min() - 25.), args)
    if downstream is None:
        return
    valid, receiver = downstream
    terminal = np.asarray(receiver['native_yx']) - BOX[:2]
    next_dry = np.asarray(receiver['dry_new_neighbor']) - BOX[:2]
    shore_eligibility = np.zeros_like(valid)
    shore_eligibility[tuple(terminal)] = True
    for a,b in ((-1,0),(1,0),(0,-1),(0,1)):
        side = terminal + [a,b]
        if not np.array_equal(side,next_dry):
            valid[tuple(side)] = False
    assert valid[tuple(next_dry)]
    clear = nd.distance_transform_edt(valid, sampling=step)
    price = 1. + 3. * np.exp(-clear / 7.)
    paths = []
    path = np.zeros(shape, bool)
    for origin in (signed == 58, signed == 59, stamp):
        route = course(valid, shore_eligibility, origin, price, *step)
        y, x = np.unravel_index(route, shape)
        path[y[:-1], x[:-1]] = True
        paths.append(np.column_stack((y, x)) + BOX[:2])
    from_site = nd.distance_transform_edt(~site, sampling=step)
    from_path = nd.distance_transform_edt(~path, sampling=step)
    dry = valid & ((from_site <= 12.) | (from_path <= 4.4) | workable_rough)
    wet = shore_eligibility & nd.binary_dilation(dry)
    labels, _ = nd.label(dry | wet)
    main_id = labels[tuple(terminal)]
    assert main_id and np.all(labels[site] == main_id)
    dry &= labels == main_id
    wet &= labels == main_id
    assert not np.any(dry & reserve)
    active = dry | wet
    lo = np.argwhere(active).min(axis=0) - 5
    hi = np.argwhere(active).max(axis=0) + 6
    local = np.s_[lo[0]:hi[0], lo[1]:hi[1]]
    box = np.r_[lo + BOX[:2], hi + BOX[:2]]
    yy, xx = np.indices(dry[local].shape) + box[:2, None, None]
    shore = km(coast_tree.query(sphere(tr, yy, xx))[0])
    base = plains_height_m(shore) * np.minimum(1., shore / 90.)
    hill_share = np.exp(-np.square(nd.distance_transform_edt(signed == 0, sampling=step)[local] / 5.2))
    offsets = np.cumsum([0] + list(map(len, paths)))
    path = np.concatenate(paths)
    peak = peak_control(root, tr, stamp, coast_tree)
    seam_faces = int(np.sum((signed[:, 5663 - BOX[1]] == 58) & (signed[:, 5664 - BOX[1]] == 59)))
    assert seam_faces == 5
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        payload = Path(folder) / 'GEOGRAPHY.npz'
        np.savez_compressed(payload, bbox=box, signed=signed[local], stamp=stamp[local], background=base,
                            coast_km=shore, hill_share=hill_share, dry=dry[local], terminal=wet[local], course=path,
                            terminal_rc=receiver['fine_rc'], terminal_ground=receiver['terminal_ground_m'],
                            course_offsets=offsets, chart=receiver['chart'], subdivision=receiver['native_subdivision'],
                            peak_yx=peak['peak_yx'], peak_target_m=peak['peak_target_m'], step_km=step, rough=rough[local])
        ident = file_identity(payload)
        name = f'restart/hill-country/19-58-and-19-59-{ident["sha256"][:12]}/geography.npz'
        receipt = publish(store, f'lp-d111-paired-hills-geography-{ident["sha256"][:12]}', {name: (payload, ident)},
                          dict(stamp=peak, source=file_identity(PATCHES)), policy, Path(folder))
        assert ident == file_identity(store / name)
    write(args.out / 'SURVEY.json', dict(status='PASS', bbox=box.tolist(), control=peak,
          footprint=file_identity(PATCHES), catalog=file_identity(store / CATALOG), geography=ident, restart=name, release=receipt,
          dry_native=int(dry.sum()), wet_native=int(wet.sum()), signed_native=int(np.count_nonzero(signed)),
          adjoining_native=int((dry & ~site).sum()), rough_lp1_flank_native=int((dry & (rough == 1) & ~stamp).sum()),
          signed_seam_faces=seam_faces, protected_site_overlap=guard_counts,
          downstream_receiver=receiver, native_course_cells=list(map(len, paths)),
          native_course_km=[float(np.sum(np.linalg.norm(np.diff(line, axis=0) * step, axis=1))) for line in paths],
          registry=declared.record()['registry_sha256']))


if __name__ == '__main__':
    dispatch(main)
