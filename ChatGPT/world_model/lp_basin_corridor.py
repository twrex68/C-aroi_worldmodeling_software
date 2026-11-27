"""Construct trial physical LP basin outlets across unassigned native plain ground."""
import hashlib
import io
from pathlib import Path

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.csgraph import dijkstra
from cearoi_metric_v1 import gc_km
from cearoi_native_geom_v1 import NativeTransform

from . import lp_mega_rivers
from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .contracts import ContractError, exact_keys
from .lake_divergence import NEIGHBOURS, steepest_receivers
from .lp_basin_routes import resolve_basin_routes
from .lp_district_window import INPUTS, grid_window, native_controls, rift_window
from .lp_named_lake_controls import LAKE_IDS
from .lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from .lp_ruled_terrain import RuledTerrainPatches
from .lp_terrain_bindings import MODEL, NATIVE_SHAPE, LPGeologyMap, checked_sha
from .obligations import declared
from .refinement_feedback import _writer_lock
from .safe_io import file_identity, load_json, resolve_asset

SCHEMA = 'district-carver-lp-basin-corridor-v1'
LABELS = ('v3_new_world/modeling/intermediates/rf1/basin_inventory2_20261004_w1_lp/lp_depression_labels.npz',
          'c7373599e3f239d24d91e91962e320c3ccca7bed3df8a7036bb7018d79b81681')
ROUGH = ('v3_new_world/modeling/intermediates/rf1/uplift_field_20260927_v2_lp/lp_uplift_field.npz',
         'e056cb2f39581ef7ebf73806836558e829b36164dddd58f8bb2baaa47196cffb')
RANGES = ('v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3/lp_ranges.npz',
          'b0f9699de29fa4acbe51992a20bccb1acf743b8f7fb07ea2271bac5846a670eb')
BAY_P7 = ('ChatGPT/world_model/evidence/bc27/bay_r1/out/BAY.json',
          '51634484e4f090284e248fe59475e03eeaa5f1ea851d8d64d64a5b63bdf72fac')
COMPASS = {'N':(-1,0), 'NE':(-1,1), 'E':(0,1), 'SE':(1,1),
           'S':(1,0), 'SW':(1,-1), 'W':(0,-1), 'NW':(-1,-1)}


class CorridorUnavailable(ContractError):
    """The eligible ground cannot connect the ruled basin to its receiving water."""


def require(condition, message):
    if not condition:
        raise ContractError(message)


def graph(mask, distance, origin, resistance):
    """Traversable D8 edges. Diagonals require both intervening face cells."""
    y, x = np.nonzero(mask)
    h, w = mask.shape
    ids = np.full(mask.shape, -1, np.int32)
    ids[y, x] = np.arange(len(y))
    left, right, lengths = [], [], []
    for dy, dx in NEIGHBOURS:
        yy, xx = y+dy, x+dx
        valid = (yy>=0) & (yy<h) & (xx>=0) & (xx<w)
        a, b, c, d = y[valid], x[valid], yy[valid], xx[valid]
        valid = mask[c,d]
        if dy and dx:
            valid &= mask[a,d] & mask[c,b]
        a, b, c, d = a[valid], b[valid], c[valid], d[valid]
        step = distance(np.column_stack((a,b))+origin, np.column_stack((c,d))+origin)
        cost = step * .5*(resistance[a,b]+resistance[c,d])
        left.append(ids[a,b])
        right.append(ids[c,d])
        lengths.append(cost)
    adj = sparse.coo_matrix((np.concatenate(lengths), (np.concatenate(left),np.concatenate(right))),
                            shape=(len(y),len(y))).tocsr()
    return adj+adj.T, ids, np.column_stack((y,x))


def solve(plain, source, water, witness, direction, distance, origin, stage, grade, side_grade):
    """Return a connected dry drainage strip and its one wet boundary condition."""
    require(plain.shape == source.shape == water.shape and not (water & plain).any(),
            'Native source, water and admissible ground must be aligned')
    direction = np.asarray(direction)
    water_components, _ = ndimage.label(water)
    component = water_components[tuple(witness)]
    if not component:
        raise CorridorUnavailable('Schematic receiving point does not lie in the specified native water body')
    water = water_components == component
    # The engineering contact belongs to the same face-connected water body as the ledger
    # witness. Nearby shoreline geometry can displace the actual river mouth from the arrow.
    contacts = np.argwhere(water & ndimage.binary_dilation(plain))
    contacts = contacts[np.linalg.norm(contacts-witness, axis=1)<=24.]
    donors = np.argwhere(source & plain)
    if not (len(contacts) and len(donors)):
        raise CorridorUnavailable('No eligible dry origin or face-connected shore by the ledger witness')
    centroid = np.argwhere(source).mean(axis=0)
    # Select a shore and interior origin connected through admissible plain. Class and
    # exclusion boundaries supply the resistance without borrowing any old surface height.
    ground, _ = ndimage.label(plain)
    donor_components = np.unique(ground[tuple(donors.T)])
    nearest = np.argsort(np.square(contacts-witness).sum(axis=1), kind='stable')
    for i in nearest:
        mouth = contacts[i]
        neighbours = mouth + np.array([[1,0],[-1,0],[0,1],[0,-1]])
        within = np.all((neighbours>=0)&(neighbours<plain.shape), axis=1)
        labels = ground[tuple(neighbours[within].T)]
        eligible = np.intersect1d(labels[labels>0], donor_components)
        if len(eligible):
            break
    else:
        raise CorridorUnavailable('Source plain and the ruled shore are disconnected by protected terrain')
    candidates = donors[np.isin(ground[tuple(donors.T)], eligible)]
    delta = (mouth-candidates)*direction
    candidates = candidates[np.all(delta[:,direction!=0]>0,axis=1)]
    if not len(candidates):
        raise CorridorUnavailable('The reachable shore lies outside the ruled direction')
    valid = np.isin(ground,eligible)
    valid[tuple(mouth)] = True
    for dy,dx in ((1,1),(1,-1),(-1,1),(-1,-1)):
        neighbour = mouth + (dy,dx)
        if np.all(neighbour >= 0) and np.all(neighbour < valid.shape):
            valid[tuple(neighbour)] = False
    clearance = ndimage.distance_transform_edt(plain)
    resistance = 1. + 3./(1.+clearance)
    network, ids, locations = graph(valid, distance, origin, resistance)
    distances, parent = dijkstra(network, indices=ids[tuple(mouth)], return_predecessors=True)
    candidates = candidates[valid[tuple(candidates.T)]]
    candidates = candidates[np.isfinite(distances[ids[tuple(candidates.T)]])]
    if not len(candidates):
        raise CorridorUnavailable('An unprotected shared-face approach cannot reach the selected shore')
    start = candidates[np.argmin(np.square(candidates-centroid).sum(axis=1))]
    pos, end = ids[tuple(start)], ids[tuple(mouth)]
    path = [pos]
    while pos != end:
        pos = parent[pos]
        require(pos >= 0 and len(path) <= len(parent), 'Broken physical outlet path')
        path.append(pos)
    guide = locations[path]
    on_guide = np.zeros(plain.shape, bool)
    on_guide[tuple(guide.T)] = True
    active = (ndimage.binary_dilation(on_guide, iterations=3) & valid) | on_guide
    multiplier = np.where(on_guide, grade, side_grade)
    network, ids, locations = graph(active, distance, origin, multiplier)
    dz = dijkstra(network, indices=ids[tuple(mouth)])
    # Dilation can include plain slivers across a barrier. Only connected terrain
    # belongs to the corridor; the exterior belongs to the eventual district build.
    reached = np.isfinite(dz)
    surface = np.full(plain.shape, np.nan)
    surface[tuple(locations[reached].T)] = stage + dz[reached]
    receivers = steepest_receivers(surface, [*origin, 0, 0], distance).ravel()
    sinks = receivers.copy()
    for _ in range(sinks.size.bit_length()):
        sinks = sinks[sinks]
    end = np.ravel_multi_index(mouth, plain.shape)
    require(np.all(sinks[np.isfinite(surface.ravel())] == end), 'New sink on the trial drainage grade')
    cell = np.ravel_multi_index(start, plain.shape)
    raw_path = [cell]
    while cell != end:
        cell = receivers[cell]
        raw_path.append(cell)
    route = np.column_stack(np.unravel_index(raw_path, plain.shape))
    run = np.r_[0.,np.cumsum(distance(route[:-1]+origin,route[1:]+origin))]
    return surface, guide+origin, route+origin, run


def execute_corridor(profile, root, out, *, resume=False, on_phase=None):
    keys = {'schema','basin','native_bbox','receiver_stage_m','grade_m_per_km','side_grade_m_per_km'}
    if 'leg_index' in profile:
        keys.add('leg_index')
    if 'reach' in profile:
        keys.add('reach')
    if 'tile_plan' in profile:
        keys.add('tile_plan')
        exact_keys(profile['tile_plan'], {'span_km','halo_cells'}, 'trunk-rooted native tiles')
        require(profile['native_bbox'] is None, 'Trunk ownership requires the whole drainage strip')
    exact_keys(profile, keys, 'LP basin corridor')
    basin = profile['basin']
    require(profile['schema']==SCHEMA and isinstance(basin,str), 'Unsupported physical basin outlet')
    for k in ('receiver_stage_m','grade_m_per_km','side_grade_m_per_km'):
        require(type(profile[k]) in (int,float) and np.isfinite(profile[k]), 'Invalid physical trial '+k)
    stage, grade, side = (profile[k] for k in ('receiver_stage_m','grade_m_per_km','side_grade_m_per_km'))
    require(stage>=0 and 0<grade<side, 'Invalid trial elevations or grades')
    declared.require_inside('lp', [0,0,*NATIVE_SHAPE], root=root)
    reg_path = MODEL/'obligations/REGISTRY.json'
    registry = load_json(reg_path)
    registry_sha = checked_sha(reg_path, declared.record()['registry_sha256'])
    routes = resolve_basin_routes(registry['obligations'])
    require(basin in routes, 'Unknown LP basin')
    entry = routes[basin]
    i = profile.get('leg_index', 0)
    require(type(i) is int and 0<=i<len(entry['legs']) and (len(entry['legs'])==1 or 'leg_index' in profile),
            'Specify a single physical leg of a routed basin')
    leg = entry['legs'][i]
    require(leg.get('receiver_kind') in ('lake','shore','sea','carrand','bay') and leg['direction'] in COMPASS,
            'Physical corridor needs one directed lake or shore leg')
    marine = leg['receiver_kind'] in ('shore','sea','bay')
    require(stage==0 if marine else stage>0, 'Marine stage is fixed at zero; the lake needs its stage')
    sources = {'registry_sha256': registry_sha}
    approach=profile.get('reach','full_basin')=='coastal_approach'
    require(profile.get('reach','full_basin') in ('full_basin','coastal_approach') and
            (not approach or (basin=='P7' and leg['receiver_kind']=='bay')),'Unsupported basin reach')
    if leg['receiver_kind']=='bay':
        require(basin=='P7','Unverified receiving bay')
        proof=resolve_asset(MODEL.parents[1],BAY_P7[0])
        sources['regional_bay']={'path':BAY_P7[0],'sha256':checked_sha(proof,BAY_P7[1])}
        bay=load_json(proof)
        require(bay['status']=='CONFIRMED_REGIONAL_BAY' and bay['ruling_status']=='author_confirmed_R128' and
                bay['nearest_native_ocean_yx']==leg['ledger_point_yx'] and bay['verified_connected_to_south'],
                'Bay was not confirmed on the original routing plate')
    def asset(key, record):
        rel, expected = record
        file = resolve_asset(root, rel)
        sources[key] = dict(path=rel, sha256=checked_sha(file,expected))
        return file
    labels_path = asset('basin_labels', LABELS)
    with np.load(labels_path,allow_pickle=False) as data:
        all_labels = data['labels']
    require(all_labels.shape==NATIVE_SHAPE, 'Native basin label dimensions differ')
    yy, xx = np.nonzero(all_labels==entry['native_label'])
    require(len(yy)>0, 'Missing registered source basin')
    witness = np.array(leg['ledger_point_yx'])
    origin = np.maximum(0,np.minimum([yy.min(),xx.min()],witness)-96)
    limit = np.minimum(NATIVE_SHAPE,np.maximum([yy.max(),xx.max()],witness)+97)
    box = [*map(int,origin),*map(int,limit)]
    require(np.prod(limit-origin)<=2_000_000, 'Physical basin context exceeds bounded trial')
    a,b,c,d = box
    labels = all_labels[a:c,b:d].copy()
    del all_labels
    partition = asset('partition', INPUTS['partition'])
    classes, lake = (grid_window(partition, key, box) for key in ('cls','lake_id'))
    source = labels==entry['native_label']
    other = np.isin(labels, [r['native_label'] for k,r in routes.items() if k!=basin])
    plain = (classes==12)&(lake==0)&~other
    rough = grid_window(asset('rough_regions',ROUGH),'region_id',box)
    ranges = grid_window(asset('ranges',RANGES),'range_id',box)
    plain &= (rough==0)&(ranges==0)
    plain &= ~rift_window(asset('rift_floor',INPUTS['rift_floor']), box)
    plain &= grid_window(asset('fjord_district',INPUTS['fjord_district']), 'lp', box)==0
    geology = LPGeologyMap.load()
    plain &= geology.sample(np.arange(a,c)[:,None],np.arange(b,d)[None,:])==0
    if marine:
        water = (classes==0)&(lake==0)
    elif leg.get('named_water_body'):
        named = leg['named_water_body']
        stages = geology.controls['named_lakes']['lakes']
        require(stage==stages[named]['design_surface_m'], 'Named lake must keep its signed water level')
        native, sources['named_water'] = native_controls(root,box,stages)
        water = native['named_lake_id']==LAKE_IDS[named]
    else:
        water = (classes==2)&(lake==leg['partition_lake_id'])
    controls = load_json(MODEL/'profiles/lp_geology_controls_v1.json')
    patches = RuledTerrainPatches.load(MODEL.parents[1], controls['ruled_terrain_patches'])
    for _, region, mask in patches.intersect(box):
        plain[region] &= ~mask
    sources['geology'] = geology.provenance
    sources['ruled_terrain_patches'] = controls['ruled_terrain_patches']
    ref = lp_mega_rivers.REFERENCE
    marked = resolve_asset(MODEL.parents[1],ref['path'])
    checked_sha(marked,ref['sha256'])
    sources['marked_rivers'] = ref
    marked_fields, _ = lp_mega_rivers.window(load_json(marked),box)
    plain &= ~ndimage.binary_dilation(marked_fields['mega_river_guide'],iterations=1)
    transform = NativeTransform.from_json(asset('transform',(TRANSFORM,TRANSFORM_SHA)))
    def distance(p,q):
        return 1000.*gc_km(*transform.latlon(*p.T),*transform.latlon(*q.T))
    route_source=source
    if approach:
        # This coastal reach supports only the framed bay contact. It does not assert
        # a route from an isolated upland source to the unbuilt end of the lower reach.
        cells=np.argwhere(plain)
        global_yx=cells+origin
        west_north=np.all(global_yx<witness,axis=1)
        km=distance(global_yx,np.broadcast_to(witness,global_yx.shape))/1000.
        ix=cells[west_north&(km>=35.)&(km<=50.)]
        route_source=np.zeros_like(source)
        route_source[tuple(ix.T)]=True
        if not route_source.any():
            raise CorridorUnavailable('No eligible upper approach lies 35 to 50 km inland northwest of the bay')
    elif not (source&plain).any():
        raise CorridorUnavailable('No unassigned plain inside the source. Of '+str(len(yy))+
            ' source cells, '+str(np.count_nonzero(source&(classes==12)))+' are partition plain, '+
            str(np.count_nonzero(source&(rough!=0)))+' carry a rough-country region and '+
            str(np.count_nonzero(source&(ranges!=0)))+' carry a mapped range.')
    surface, guide, route, run = solve(plain,route_source,water,witness-origin,COMPASS[leg['direction']],
                                       distance,origin,stage,grade/1000.,side/1000.)
    if leg['receiver_kind']=='bay':
        require(route[-1].tolist()==bay['nearest_native_ocean_yx'],'P7 route left its confirmed bay contact')
    elevations = surface[tuple((route-origin).T)]
    require(np.all(np.diff(elevations)<0) and elevations[-1]==stage, 'Lake/sea grade mismatch')
    cut = profile['native_bbox'] if profile['native_bbox'] is not None else box
    require(type(cut) is list and len(cut)==4 and all(type(i) is int for i in cut)
            and a<=cut[0]<cut[2]<=c and b<=cut[1]<cut[3]<=d, 'Invalid physical corridor readback window')
    window = np.s_[cut[0]-a:cut[2]-a,cut[1]-b:cut[3]-b]
    fields = dict(drainage_elevation_m=surface[window], admissible_plain=plain[window],
                  source_basin=source[window], receiving_water=water[window], guide_yx=guide,
                  raw_route_yx=route, route_elevation_m=elevations, chainage_m=run)
    state = dict(schema='lp-native-basin-corridor-result-v1',status='BOUNDED_ENGINEERING_TRIAL',
                 request=profile, source_obligation=entry['source_obligation'],native_label=entry['native_label'],
                 ruled_leg=leg,leg_index=i,source_split_requires_internal_divide=len(entry['legs'])>1,
                 reach='coastal_approach' if approach else 'full_basin',
                 starts_in_ruled_basin=bool(source[tuple(route[0]-origin)]),
                 system_bbox=box,native_bbox=cut,source_cells=int(source.sum()),
                 eligible_source_cells=int((source&plain).sum()), sources=sources,
                 code={name:file_identity(MODEL/name)['sha256'] for name in
                       ('lp_basin_corridor.py','district_carver.py','lake_divergence.py','lp_basin_routes.py')},
                 source_yx=route[0].tolist(), shore_yx=route[-1].tolist(), length_km=float(run[-1]/1000),
                 finite_cells=int(np.isfinite(surface).sum()), source_stage_m=float(elevations[0]),
                 wet_contacts=int(np.count_nonzero(water&np.isfinite(surface))), unintended_sinks=0,
                 terrain_scope='Candidate native drainage surface on unassigned plain, with one wet boundary '
                 'cell at receiving-water level. Channel bathymetry, whole-basin grading and terrain outside '
                 'the corridor require the district build.', production_height_application=False)
    require(state['wet_contacts']==1, 'Trial changed the receiving water footprint')
    if 'tile_plan' in profile:
        from .trunk_tiles import plan_trunk_tiles
        raw = steepest_receivers(surface, box, distance)
        owners, stations, tiles = plan_trunk_tiles(surface, raw, route-origin, run, **profile['tile_plan'])
        fields.update(tile_owner=owners, first_trunk_station=stations)
        state['trunk_tiles'] = tiles
        state['code']['trunk_tiles.py'] = file_identity(MODEL/'trunk_tiles.py')['sha256']
    signature = hashlib.sha256(canonical_bytes(state)).hexdigest()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with _writer_lock(out/'carver.lock'):
        store = CheckpointStore(out/'journal', signature, max_entries=1,
                                max_blob_bytes=2*sum(f.nbytes for f in fields.values())+65536)
        prior = store.recover()
        if prior:
            require(resume, 'Existing basin corridor needs explicit resume')
            return prior[0]['state']
        with io.BytesIO() as stream:
            np.savez_compressed(stream, **fields)
            store.commit(stream.getvalue(), state, on_phase=on_phase)
    return state
