"""Grade the P9 eastward outlet within the ruled LP-4 fin-and-valley country."""
import hashlib
import io
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.sparse.csgraph import dijkstra
from cearoi_metric_v1 import gc_km
from cearoi_native_geom_v1 import NativeTransform

from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .contracts import exact_keys
from .lake_divergence import steepest_receivers
from .lp_basin_corridor import COMPASS, RANGES, ROUGH, graph, require, solve
from .lp_district_window import INPUTS, grid_window
from .lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from .lp_rough_valley import RULE, RULE_SHA, TABLE, TABLE_SHA, construct
from .lp_terrain_bindings import MODEL, checked_sha
from .obligations import declared
from .refinement_feedback import _writer_lock
from .safe_io import file_identity, load_json, resolve_asset

SCHEMA = 'district-carver-lp-isthmus-valley-v1'
GUIDE = 'ChatGPT/world_model/evidence/bc27/build_r1/out/1f/journal/commit-000001.json'
GUIDE_SHA = '736ed30801a5a86c1270183f165d0d9ef94df28fcd6c1737d12dfa37f25e9658'
BOX = [6433, 3263, 6714, 3550]


def fin_rise(phase, mean, peak):
    """Raised valley bottoms and narrow fin crests, with the stated cycle mean and peak."""
    wave = ((1. + np.cos(phase)) * .5) ** 2
    # The mean of cos(theta/2)^4 over a complete period is 3/8.
    bottom = (mean - .375 * peak) / .625
    require(np.all(bottom >= 0.) and np.all(peak >= mean), 'Invalid regional fin relief')
    return bottom + (peak - bottom) * wave


def extend_source(fields, source, allowed, rise, width_km, origin, distance):
    """Join every reachable eligible source cell to the built valley at its existing height."""
    surface, background = fields['surface_m'], fields['background_m']
    base, lateral = fields['plain_datum_m'], fields['distance_to_channel_m']
    known = np.isfinite(surface) & allowed
    extra = source & allowed & ~known
    if not extra.any():
        return
    network, ids, nodes = graph(allowed, distance, origin, np.ones(allowed.shape))
    # A narrow spur materializes only its chosen path. A diagonal on the larger
    # eligibility grid is impassable if neither supporting face is materialized.
    edges = network.tocoo()
    faces = np.abs(nodes[edges.row]-nodes[edges.col]).sum(axis=1) == 1
    edges.data[~faces] = 0.
    network = edges.tocsr()
    network.eliminate_zeros()
    path_length, parent, _ = dijkstra(network, indices=ids[known], min_only=True, return_predecessors=True)
    targets = ids[extra]
    require(np.isfinite(path_length[targets]).all(), 'P9 has an eligible source component separated from its outlet')
    selected = set()
    for cell in targets:
        while path_length[cell] > 0. and cell not in selected:
            selected.add(cell)
            cell = parent[cell]
            require(cell >= 0, 'Broken P9 hillside connection')
    for cell in sorted(selected, key=lambda k:(path_length[k], k)):
        prev = parent[cell]
        here, downstream = tuple(nodes[cell]), tuple(nodes[prev])
        step = path_length[cell] - path_length[prev]
        require(step > 0., 'Flat connection length on P9')
        increment = .00005 * step
        base[here] = base[downstream] + increment
        lateral[here] = lateral[downstream] + step
        background[here] = max(base[here] + rise[here], background[downstream] + increment)
        share = min(1., lateral[here]/(1000.*width_km))
        blend = share**2*(3.-2.*share)
        if share == 1.:
            surface[here] = background[here]
            fields['rough_outside_valley'][here] = fields['membership'][here] > 0.
        else:
            target = base[here] + blend*(background[here]-base[here])
            surface[here] = max(target, surface[downstream]+increment)


def execute_isthmus(profile, root, out, *, resume=False, on_phase=None):
    exact_keys(profile, {'schema', 'summit_relief_trial_m', 'valley_half_width_km', 'native_bbox'}, 'P9 valley')
    relief = profile['summit_relief_trial_m']
    width = profile['valley_half_width_km']
    require(profile['schema'] == SCHEMA and type(relief) in (float, int) and np.isfinite(relief) and relief > 0
            and type(width) in (float, int) and 0 < width < 36, 'Invalid P9 relief or valley width')
    a, b, c, d = BOX
    cut = BOX if profile['native_bbox'] is None else profile['native_bbox']
    require(type(cut) is list and len(cut) == 4 and all(type(i) is int for i in cut)
            and a <= cut[0] < cut[2] <= c and b <= cut[1] < cut[3] <= d, 'Outside P9 terrain window')
    declared.require_inside('lp', BOX, root=root)
    origin = np.array([a, b])
    sources = {}

    def asset(path, digest, data=root):
        file = resolve_asset(data, path)
        sources[path] = checked_sha(file, digest)
        return file

    guide_file = asset(GUIDE, GUIDE_SHA, MODEL.parents[1])
    guide = load_json(guide_file)
    original = guide['state']
    leg = original['ruled_leg']
    require(original['source_obligation'] == 'OBL-R127-1-P9' and original['system_bbox'] == BOX
            and leg['direction'] == 'E' and leg['receiver_kind'] == 'shore', 'Lost the ruled P9 outlet')
    witness = np.asarray(leg['ledger_point_yx']) - origin
    blob = resolve_asset(guide_file.parent, guide['blob']['path'])
    sources['initial_eligibility_blob'] = checked_sha(blob, guide['blob']['sha256'])
    with np.load(blob, allow_pickle=False) as data:
        candidate_land = data['admissible_plain']
        source = data['source_basin']
    asset(RULE, RULE_SHA, MODEL.parents[1])
    settings = load_json(asset(TABLE, TABLE_SHA))['uplands_v9']['regions_v16']
    region, = [region for region in settings['regions'] if region['region'] == 'LP-4']
    fractions = settings['kinds_used'][region['kind']]
    require(region['index'] == 3 and region['kind'] == 'hill and valley' and fractions == [.18, .35]
            and settings['env_sigma_km'] == 60., 'Lost the LP-4 relief fractions or regional scale')
    transform = NativeTransform.from_json(asset(TRANSFORM, TRANSFORM_SHA))
    latitude, _ = transform.latlon((a+c-1)/2, (b+d-1)/2)
    spacing = np.asarray(transform.mean_step_km(latitude))

    def distance(first, second):
        return 1000. * gc_km(*transform.latlon(*first.T), *transform.latlon(*second.T))

    # Include four Gaussian radii of actual summit support outside the outlet strip.
    pad = np.ceil(240. / spacing).astype(int) + 1
    wide_box = [a-int(pad[0]), b-int(pad[1]), c+int(pad[0]), d+int(pad[1])]
    declared.require_inside('lp', wide_box, root=root)
    partition = asset(*INPUTS['partition'])
    classes = grid_window(partition, 'cls', wide_box)
    roi = np.s_[a-wide_box[0]:c-wide_box[0], b-wide_box[1]:d-wide_box[1]]
    water = (classes[roi] == 0) & (grid_window(partition, 'lake_id', BOX) == 0)
    summit = np.isin(classes, [5, 6])
    support = ndimage.gaussian_filter(summit.astype(float), 60./spacing, mode='constant')[roi]
    weighted = np.where(classes == 5, relief, np.where(classes == 6, .65*relief, 0.))
    weighted = ndimage.gaussian_filter(weighted, 60./spacing, mode='constant')[roi]
    envelope = np.divide(weighted, support, out=np.zeros_like(support), where=support > 0)
    rough_file = asset(*ROUGH)
    rough = grid_window(rough_file, 'region_id', BOX)
    with np.load(rough_file, allow_pickle=False) as data:
        membership = np.where(rough == 3, data['region_m'][a:c, b:d], 0.).astype(float)
    require(np.isfinite(membership).all() and np.all((membership >= 0) & (membership <= 1)), 'Invalid hill support')
    ranges = grid_window(asset(*RANGES), 'range_id', BOX)
    mountain = np.isin(classes, [4, 5]).astype(float)
    radii = {max(1, round(30./s)) for s in (*spacing, np.sqrt(spacing.prod()))}
    interior = np.logical_or.reduce([ndimage.uniform_filter(mountain, 2*r+1, mode='nearest')[roi] >= .35
                                     for r in sorted(radii)])
    allowed = candidate_land & (classes[roi] == 12) & np.isin(rough, [0, 3]) & (ranges == 0) & ~interior
    # Use the signed source and shore after all exclusions. The older plain trial is
    # a geographic eligibility mask, never a fixed grade or a compulsory valley line.
    trial, _, candidate, _ = solve(allowed, source, water, witness, COMPASS['E'], distance, origin, 0., .0001, .0015)
    floor = trial[tuple((candidate-origin).T)]
    # R101 names LP-R11. Nearby LP-R13 stays protected and supplies no orientation.
    range_yx = np.argwhere(ranges == 11) * spacing
    require(len(range_yx) > 2, 'Missing LP-R11 mountain-range trend')
    _, vectors = np.linalg.eigh(np.cov(range_yx.T))
    axis = vectors[:, -1]
    if axis[0] < 0:
        axis = -axis
    cross = np.array([-axis[1], axis[0]])
    y, x = np.indices(rough.shape)
    north, east = (y+a)*spacing[0], (x+b)*spacing[1]
    along = north*axis[0] + east*axis[1]
    across = north*cross[0] + east*cross[1]
    phase = 2*np.pi*(across/45. + .26*np.sin(along/42.))
    mean, peak = (membership*envelope*f for f in fractions)
    rise = fin_rise(phase, mean, peak)
    # Equal local rise inputs apply the precomputed fin shape through the shared
    # downhill forest and incision without superimposing P11's second ridge form.
    fields, route = construct(allowed, candidate, floor, origin, spacing, distance, rise, rise, membership, width)
    fields.update(mean_rise_target_m=mean, peak_rise_target_m=peak, fin_rise_m=rise)
    extend_source(fields, source, allowed, rise, width, origin, distance)
    z = fields['surface_m']
    finite = np.isfinite(z)
    coords = tuple((route-origin).T)
    receiver = steepest_receivers(z,BOX,distance).ravel()
    route_ids = np.ravel_multi_index(coords,z.shape)
    terminal = receiver.copy()
    for _ in range(terminal.size.bit_length()):
        terminal = terminal[terminal]
    require((terminal[finite.ravel()] == route_ids[-1]).all() and np.array_equal(receiver[route_ids[:-1]],route_ids[1:]),
            'Extended P9 source lost its single sea outlet or river course')
    require(source[coords][0] and route[-1,1] > route[0,1] and np.all(np.diff(z[coords]) < 0)
            and z[coords][-1] == 0. and np.abs(route[-1]-route[-2]).sum() == 1, 'Lost the east coastal grade')
    require((finite & water).sum() == 1 and np.all(z[finite & ~water] > 0.)
            and not (finite & ~(allowed | water)).any(), 'Changed the isthmus coastline or protected ground')
    outside = fields['rough_outside_valley']
    fields.update(r124_interior=interior, range_mask=ranges != 0, source_basin=source, original_ocean=water)
    clip = np.s_[cut[0]-a:cut[2]-a, cut[1]-b:cut[3]-b]
    payload = {k: v[clip] for k, v in fields.items()}
    payload.update(raw_route_yx=route, raw_route_height_m=z[coords])
    state = dict(schema='lp-isthmus-valley-result-v1', basin='P9', request=profile,
                 source_obligation=original['source_obligation'], ruled_leg=leg, region='LP-4',
                 status='BOUNDED_ENGINEERING_TRIAL', production_height_application=False,
                 sources=sources, code={n:file_identity(MODEL/n)['sha256'] for n in
                     ('lp_isthmus_valley.py','lp_rough_valley.py','lp_basin_corridor.py','district_carver.py')},
                 system_bbox=BOX, native_bbox=cut, summit_support_bbox=wide_box, mean_peak_fractions=fractions,
                 summit_support_km=60., range_axis_yx=axis.tolist(), source_yx=route[0].tolist(),
                 shore_yx=route[-1].tolist(), length_km=float(distance(route[:-1],route[1:]).sum()/1000.),
                 source_height_m=float(z[coords][0]), finite_cells=int(finite.sum()), raw_stations=len(route),
                 exterior_hill_cells=int(outside.sum()), source_cells=int(source.sum()),
                 source_cells_in_trial=int((finite & source).sum()), graded_ocean_cells=int((finite & water).sum()),
                 rough_route_cells=int((membership[coords] > 0.).sum()), r124_radius_px=sorted(radii))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    signature = hashlib.sha256(canonical_bytes(state)).hexdigest()
    with _writer_lock(out/'carver.lock'):
        store = CheckpointStore(out/'journal', signature, max_entries=1,
                                max_blob_bytes=2*sum(array.nbytes for array in payload.values())+65536)
        prior = store.recover()
        if prior:
            require(resume, 'Existing P9 valley requires explicit resume')
            return prior[0]['state']
        with io.BytesIO() as buf:
            np.savez_compressed(buf, **payload)
            store.commit(buf.getvalue(), state, on_phase=on_phase)
    return state
