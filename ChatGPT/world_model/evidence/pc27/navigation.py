"""Screen approved relative bed controls against a proposed inland boat."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path

import numpy as np
from scipy.ndimage import label

from current_inputs import BOX, HERE, ROOT, verify_inputs
from world_model.obligations import declared


PROFILES = 'ChatGPT/world_model/profiles/'
ROOTS = {
    'stages': ('lp_d109_water_and_high_plains_v1.json', 'd746cad388c089fbbcb448c5cd7ac59537ce2dad6a765065950eb780f39a14a8'),
    'north': ('carrand_channel_bed_selection_v1.json', 'e407054c82554085582cc5e1014308233970391aa115628fe815cc2edbe1b3be'),
    'south': ('saral_width_amendment_approval_v1.json', 'b7bab5bf54e0bc202f2c975fde576586eef7131b772baff49a9bff6ba9fb114f'),
}


class Sources:
    def __init__(self, data_root):
        self.data_root = data_root
        self.checked = {}

    def path(self, ref):
        rel, expected = ref['path'], ref['sha256']
        # Worktree JSONs carry the rulings. The signed numerical archives live in the main checkout.
        path = (self.data_root if rel.endswith('.npz') else ROOT) / rel
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f'Source identity changed: {rel}')
        self.checked[rel] = expected
        return path

    def json(self, ref):
        return json.loads(self.path(ref).read_bytes())

    def root(self, key):
        name, identity = ROOTS[key]
        return self.json(dict(path=PROFILES + name, sha256=identity))


def screen_northern(sources, depth_limit):
    selection = sources.root('north')
    assert selection['approved'] and selection['selected_family'] == 'middle'
    beds = sources.json(selection['bed_families'])
    study = sources.json(beds['inputs']['study'])
    with np.load(sources.path(beds['payload']), allow_pickle=False) as archive:
        depth = archive['middle_depth_m']
        origin = archive['native_origin_yx']
    components = label(np.isfinite(depth) & (depth >= depth_limit))[0]
    ports = {k: np.array(v['native_yx'], dtype=int) for k, v in study['nodes'].items()}
    branches = []
    for reach in study['reaches']:
        start, end = reach['source'], reach['destination']
        course = np.array(reach['course_native_yx'], dtype=int)
        np.testing.assert_array_equal(course[[0, -1]], [ports[start], ports[end]])
        steps = np.diff(course, axis=0)
        assert (abs(steps).max(axis=1) == 1).all()
        local = course - origin
        d = depth[tuple(local.T)]
        finite = np.isfinite(d)
        i = int(np.nanargmin(d)) if finite.any() else None
        diagonal = np.flatnonzero((steps != 0).all(axis=1))
        a, b = local[diagonal], local[diagonal + 1]
        horizontal = depth[a[:, 0], b[:, 1]]
        vertical = depth[b[:, 0], a[:, 1]]
        # A single wet intermediate pixel is sufficient for a four-neighbour detour.
        corners = np.maximum(np.where(np.isfinite(horizontal), horizontal, -np.inf),
                             np.where(np.isfinite(vertical), vertical, -np.inf))
        broken = int((corners < depth_limit).sum())
        branches.append(dict(source=start, destination=end, inland_itinerary=end != 'falls_head',
            length_km=reach['chainage_km'][-1], stations=len(course), unsupported_stations=int((~finite).sum()),
            stations_below_required_depth=int(np.sum(d < depth_limit)), shallowest_depth_m=float(d[i]) if i is not None else None,
            shallowest_native_yx=course[i].tolist() if i is not None else None, diagonal_steps=len(diagonal),
            diagonal_steps_without_wet_face_detour=broken,
            guide_depth_connected=bool(np.all(finite & (d >= depth_limit)) and not broken)))
    return branches, ports, components, origin


def screen_saral(sources, depth_limit, lane_width):
    approval = sources.root('south')
    assert approval['approved']
    design = sources.json(approval['amended_control'])
    f = design['central_flat_halfwidth_fraction']
    with np.load(sources.path(design['payload']), allow_pickle=False) as arr:
        width, d, p = arr['width_km'] * 1000, arr['depth_m'], arr['flank_exponent']
        chain, points = arr['chainage_km'], arr['native_yx']
        mean = arr['mean_depth_m']
    assert np.all(np.diff(chain) > 0) and np.all((p > 0) & (d > 0) & (width > 0)) and 0 < f < 1
    np.testing.assert_allclose(d * (f + (1 - f) / (1 + p)), mean)
    # Invert the approved symmetric section. Width is total clear width at limiting depth.
    fairway = np.where(d >= depth_limit, width * (1 - (1 - f) * (depth_limit / d) ** (1 / p)), 0)
    edge_fraction = lane_width / width
    edge_depth = np.where(edge_fraction <= f, d, d * np.maximum(0, (1 - edge_fraction) / (1 - f)) ** p)
    np.testing.assert_array_equal(fairway >= lane_width, edge_depth >= depth_limit)
    j, k = int(fairway.argmin()), int(edge_depth.argmin())
    return dict(stations=len(chain), length_km=float(chain[-1] - chain[0]), largest_station_spacing_km=float(np.diff(chain).max()),
        minimum_clear_width_at_required_depth_m=float(fairway[j]), width_witness_chainage_km=float(chain[j]),
        width_witness_native_yx=points[j].tolist(), minimum_depth_across_proposed_lane_m=float(edge_depth[k]),
        depth_witness_chainage_km=float(chain[k]), depth_witness_native_yx=points[k].tolist(),
        sections_meeting_both_limits=int(np.sum((fairway >= lane_width) & (edge_depth >= depth_limit)))), points[[0, -1]]


def component_at(labels, local):
    if np.all(local >= 0) and np.all(local < labels.shape):
        return int(labels[tuple(local)])
    return 0


def screen_lakes(sources, stages, depth_limit, ports, north_labels, north_origin, south_ends):
    approval = sources.json(stages['approved_relative_beds'])
    assert approval['approved']
    result = {}
    for lake in approval['accepted_lakes']:
        name = lake['lake']
        design = sources.json(lake['control'])
        assert lake['payload'] == design['payload'] == stages['lakes'][name]['bed_payload']
        origin = np.array(design['origin_native_yx'])
        with np.load(sources.path(lake['payload']), allow_pickle=False) as arr:
            wet = np.zeros(design['shape'], dtype=bool)
            wet[arr['cell_y'], arr['cell_x']] = arr['depth_m'] >= depth_limit
        labels = label(wet)[0]
        interior = component_at(labels, np.array(design['deepest_native_yx']) - origin)
        assert interior > 0
        row = dict(design_stage_m=stages['lakes'][name]['design_surface_m'], interior_native_yx=design['deepest_native_yx'])
        if name in ports:
            route = component_at(north_labels, ports[name] - north_origin)
            faces = [a for a in design['anchors'] if a['kind'] == 'selected_northern_interface']
            connected = []
            for face in faces:
                shore = np.array(face['cell_yx'])
                channel = np.array(face['source_native_yx'])
                assert abs(channel - (shore + origin)).sum() == 1
                if route > 0 and component_at(north_labels, channel - north_origin) == route and component_at(labels, shore) == interior:
                    connected.append(dict(lake_native_yx=(shore + origin).tolist(), channel_native_yx=channel.tolist()))
            row.update(northern_design_faces=len(faces), northern_faces_joining_guide_to_interior=len(connected),
                       first_connected_face=next(iter(connected), None))
        if name in {'carrand', 'saral'}:
            # The endpoints are fractional native centres. Assign an endpoint only if it lies in this lake's crop.
            candidates = [pt for pt in south_ends if np.all(np.rint(pt).astype(int) - origin >= 0)
                          and np.all(np.rint(pt).astype(int) - origin < labels.shape)]
            row['saral_section_endpoints_in_lake_crop'] = len(candidates)
            row['saral_endpoint_joins_interior_at_native_grain'] = False
            if len(candidates) == 1:
                point = candidates[0]
                cell = np.rint(point).astype(int)
                row.update(saral_endpoint_native_yx=point.tolist(), nearest_lake_grid_cell_yx=cell.tolist(),
                    saral_endpoint_joins_interior_at_native_grain=component_at(labels, cell - origin) == interior)
        result[name] = row
    return result


def main(out):
    data_root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', BOX, root=data_root)
    verify_inputs()
    sources = Sources(data_root)
    boat_path = HERE / 'REFERENCE_BOAT.json'
    boat = json.loads(boat_path.read_bytes())
    case = boat['proposed_operating_case']
    depth = case['loaded_design_draft_m'] + case['under_keel_clearance_m']
    width = boat['manufacturer']['beam_m'] * case['clear_width_beams']
    current = case['through_water_cruise_km_h'] - case['minimum_upstream_progress_km_h']
    assert depth > 0 and width > 0 and current > 0
    stages = sources.root('stages')
    branches, ports, labels, origin = screen_northern(sources, depth)
    sections, endpoints = screen_saral(sources, depth, width)
    lakes = screen_lakes(sources, stages, depth, ports, labels, origin, endpoints)
    result = dict(proposal_sha256=sha256(boat_path.read_bytes()).hexdigest(), reference=boat['reference'],
        minimum_depth_m=depth, minimum_single_vessel_clear_width_m=round(width, 6),
        maximum_opposing_current_km_h=current, maximum_opposing_current_m_s=current / 3.6,
        itinerary=stages['navigation']['itinerary'], both_directions=True, sole_ruled_boat_barrier='sea_facing_falls',
        northern_native_guides=branches, saral_carrand_design_sections=sections, lake_native_depth_connectivity=lakes,
        coverage='Signed relative-depth designs at D-109 nominal lake stages. Old absolute water and bed elevations omitted. Northern guide and face-connected lake cells resolve kilometre-scale samples. Saral section widths are analytic at the recorded stations.',
        remaining=['Resolve northern width, shoals and all transitions continuously at vessel scale, including intermediate pools and lake entrances.',
                   'Compute water stages and local opposing channel velocities at an operating flow in both directions. Through-water speed and upstream progress are proposed targets.'],
        hydraulics_measured=False, powered_round_trip_verified=False, terrain_changed=False, sources=sources.checked)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'NAVIGATION.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args, _ = parser.parse_known_args()
    main(args.out)
