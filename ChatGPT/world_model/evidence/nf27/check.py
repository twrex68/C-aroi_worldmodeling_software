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
    left_part, right_part = ~passable[:,center::-1], ~passable[:,center:]
    left = np.where(left_part.any(axis=1),left_part.argmax(axis=1),left_part.shape[1])
    right = np.where(right_part.any(axis=1),right_part.argmax(axis=1),right_part.shape[1])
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


def source_fields(inputs, y, x, regional, value, support):
    _, water, depth, origin, _, lakes, *_ = inputs
    row, col = np.floor(y+.5).astype(int), np.floor(x+.5).astype(int)
    source_water = aligned_values(water, origin, row, col, False)
    native_z = aligned_values(depth, origin, row, col, np.nan)
    coords = [y-origin[0],x-origin[1]]
    numerator = ndimage.map_coordinates(value, coords, order=1, mode='grid-constant',cval=0.,prefilter=False)
    denominator = ndimage.map_coordinates(support, coords, order=1, mode='grid-constant',cval=0.,prefilter=False)
    interp = np.full(y.shape,np.nan)
    np.divide(numerator,denominator,out=interp,where=source_water & np.isfinite(native_z) & (denominator>0))
    ids, signed, level = sample_lakes(y,x,lakes)
    d = np.where(ids>0,signed,interp)
    return np.isfinite(d), d, np.where(ids>0,level,np.where(np.isfinite(d),regional,np.nan)), ids


def read_journal(folder, request=None):
    record, = (folder/'journal').glob('commit-*.json')
    row = read(record)
    state = row['state']
    assert row['sequence']==1 and row['previous'] is None
    if request is not None:
        assert state['request']==request
    raw=json.dumps(state,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
    assert sha256(raw).hexdigest()==row['signature']
    blob=row['blob']
    path=checked(record.parent/blob['path'],blob['sha256'])
    assert path.stat().st_size == blob['bytes']
    with np.load(path,allow_pickle=False) as f:
        return {k:f[k] for k in f.files},state


def audit_fields(f, inputs, regional, value, support, *, composed=False):
    wet, d, stage, ids=source_fields(inputs,f['native_y'],f['native_x'],regional[:,None],value,support)
    np.testing.assert_array_equal(f['wet'],wet)
    np.testing.assert_array_equal(f['named_lake_id'],ids)
    # Reconstruct the wet extent and relative soundings, including exact lake precedence.
    np.testing.assert_allclose(f['stage_m']-f['bed_m'],d,atol=3e-8,rtol=0,equal_nan=True)
    np.testing.assert_allclose(f['stage_m'][ids>0],stage[ids>0],atol=2e-9,rtol=0)
    mid=np.flatnonzero(f['offset_m']==0.).item()
    if not composed:
        np.testing.assert_allclose(f['stage_m'][:,mid],stage[:,mid],atol=1e-5,rtol=0,equal_nan=True)
    return d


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


def carrand_interior(inputs, shore):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    transform,lakes,passing,south=inputs[4],inputs[5],inputs[6],inputs[9]
    origin,depths,regions,component,stage=lakes['carrand']
    north=np.array(shore['northern_native_approaches']['carrand']['path_native_yx'][-1])
    # Start on the final section of the already measured southern 50 m cargo lane.
    source=south['whole_southern_course']['section_controls']
    with np.load(checked(WY/'verify_r1/out'/source['file'],source['sha256']),allow_pickle=False) as track:
        assert (track['named_lake_id'][-1,:]==LAKE_IDS['carrand']).all()
        south_yx=np.array([track['native_y'][-1,1],track['native_x'][-1,1]])
        assert abs(track['stage_m'][-1,1]-stage)<1e-8
        south_native=np.rint(south_yx).astype(int)
        np.testing.assert_allclose(south_yx,south_native,atol=1e-5,rtol=0)
    valid=regions==component
    ids=np.full(valid.shape,-1,np.int32)
    ids[valid]=np.arange(valid.sum(),dtype=np.int32)
    # LP is unrotated. Follow meridians and parallels through shared cell faces.
    # Calculate lengths per actual grid row on the registered planetary sphere.
    y=np.arange(len(valid))+origin[0]
    lat,_=transform.latlon(y,np.full_like(y,origin[1]))
    dy,dx=transform.step_km(lat)
    assert not transform.reflect and transform.t['rotation_deg']==0.
    edges=[]; weights=[]
    for axis,step in [(0,np.broadcast_to(dy,len(y))),(1,np.broadcast_to(dx,len(y)))]:
        if axis==0:
            a,b=ids[:-1,:],ids[1:,:]
        else:
            a,b=ids[:,:-1],ids[:,1:]
        row,col=np.nonzero((a>=0)&(b>=0))
        edges.append((a[row,col],b[row,col]))
        weights.append(step[row])
    graph=coo_matrix((np.concatenate(weights),np.concatenate(edges,axis=1)),shape=(int(valid.sum()),)*2).tocsr()
    start=int(ids[tuple(north-origin)])
    end=int(ids[tuple(south_native-origin)])
    assert start>=0 and end>=0
    dist,parents=dijkstra(graph,directed=False,indices=start,return_predecessors=True)
    assert np.isfinite(dist[end])
    path=[end]
    while path[-1]!=start:
        predecessor=int(parents[path[-1]])
        assert predecessor>=0 and dist[predecessor]<dist[path[-1]]
        path.append(predecessor)
    flat=np.flatnonzero(valid)[path[::-1]]
    coord=np.column_stack(np.unravel_index(flat,depths.shape))+origin
    np.testing.assert_array_equal(coord[[0,-1]],np.stack((north,south_native)))
    steps=np.diff(coord,axis=0)
    assert np.all(np.sum(abs(steps),axis=1)==1)
    resolved_depth=depths.ravel()[flat]
    assert np.all(resolved_depth>=TRIAL_M)
    # Any probe within a half-cell in each coordinate of the polyline remains
    # in a used cell, or crosses its common face into the next used cell.
    # Bound the physical footprint conservatively at the most poleward row edge.
    lat_edges=transform.latlon(np.asarray([coord[:,0].min()-.5,coord[:,0].max()+.5]),
                               np.full(2,origin[1]))[0]
    meridian_km,parallel_km=transform.step_km(lat_edges)
    # Great-circle distance to an adjacent meridian is slightly shorter than its parallel arc.
    lon0=transform.latlon(y[0],origin[1])[1]
    lon1=transform.latlon(y[0],origin[1]+1)[1]
    half_dlon=np.deg2rad(abs((lon1-lon0+180)%360-180)/2)
    buffer= min(float(np.min(meridian_km))*.5*1000,
                float(RADIUS_M*np.arcsin(np.cos(np.deg2rad(abs(lat_edges).max()))*np.sin(half_dlon))))
    assert buffer > passing/2 and float(np.min(parallel_km))>0
    # Encode the native route exactly as the endpoints of straight native-cell runs.
    changes=np.flatnonzero(np.any(steps[:-1]!=steps[1:],axis=1))+1
    waypoints=coord[np.r_[0,changes,len(coord)-1]].tolist()
    return dict(north_entrance_native_yx=north.tolist(),south_entrance_native_yx=south_native.tolist(),
                water_surface_m=stage,cells=len(coord),route_length_km=float(dist[end]),
                minimum_signed_depth_m=float(resolved_depth.min()),two_ship_envelope_m=float(passing),
                minimum_qualified_corridor_halfwidth_m=buffer,
                signed_native_waypoints_yx=waypoints,
                path_definition='Shortest face-connected centreline through the main 5 m deep component of the '
                'accepted Carrand lake bed. Connect waypoints along rows or columns of native cells. The '
                'reported halfwidth bounds the swept disk to known-depth cells at each turn. The depth model '
                'assigns each signed native cell its accepted sounding. Seasonal water and currents remain open.')


def angular_join(node, windows, transform, passing):
    """Interpolate each incident section mesh inside a two-vessel turning footprint."""
    y,x = node
    lat,lon = np.deg2rad(transform.latlon(y,x))
    central = xyz(transform,y,x)
    east = np.array([-np.sin(lon),np.cos(lon),0.])
    north = np.cross(central,east)
    bearings = np.arange(0,360,5)*np.pi/180.
    offsets = np.array([0.,passing/4,passing/2])[:,None,None]*np.stack(
        (np.cos(bearings),np.sin(bearings)),axis=-1)[None,:,:]
    probes = np.unique(offsets.reshape(-1,2),axis=0)
    water_samples = np.full((len(windows),len(probes)),np.nan)
    depth_samples = np.full_like(water_samples,np.nan)
    for i,f in enumerate(windows):
        keep = abs(f['offset_m']) <= 150.
        units = xyz(transform,f['native_y'][:,keep],f['native_x'][:,keep])-central
        xy = RADIUS_M*np.stack((units@east,units@north),axis=-1)
        z = f['stage_m'][:,keep]
        d = z-f['bed_m'][:,keep]
        for di,dj in (((0,1,1),(0,0,1)),((0,1,0),(0,1,1))):
            vertices = np.stack([xy[a:a+len(xy)-1,b:b+xy.shape[1]-1] for a,b in zip(di,dj)],axis=2).reshape(-1,3,2)
            stage = np.stack([z[a:a+len(z)-1,b:b+z.shape[1]-1] for a,b in zip(di,dj)],axis=2).reshape(-1,3)
            beddepth = np.stack([d[a:a+len(d)-1,b:b+d.shape[1]-1] for a,b in zip(di,dj)],axis=2).reshape(-1,3)
            valid = np.isfinite(stage).all(axis=1) & np.isfinite(beddepth).all(axis=1)
            vertices,stage,beddepth = vertices[valid],stage[valid],beddepth[valid]
            # Compute two barycentric coordinates of each probe in every candidate triangle.
            e1, e2 = vertices[:,1]-vertices[:,0], vertices[:,2]-vertices[:,0]
            def cross(a,b):
                return a[...,0]*b[...,1]-a[...,1]*b[...,0]
            det=cross(e1,e2)
            for k,p in enumerate(probes):
                vp=p-vertices[:,0]
                v,w=cross(vp,e2)/det,cross(e1,vp)/det
                fit=np.flatnonzero((v >= -2e-7)&(w >= -2e-7)&(v+w <= 1+2e-7))
                if len(fit):
                    at=fit[0]
                    coef=np.array([1-v[at]-w[at],v[at],w[at]])
                    water_samples[i,k]=coef@stage[at]
                    depth_samples[i,k]=coef@beddepth[at]
    count=np.isfinite(water_samples).sum(axis=0)
    overlap=count>=2
    delta = (np.nanmax(water_samples[:,overlap],axis=0)-np.nanmin(water_samples[:,overlap],axis=0)) if overlap.any() else []
    dd = (np.nanmax(depth_samples[:,overlap],axis=0)-np.nanmin(depth_samples[:,overlap],axis=0)) if overlap.any() else []
    return dict(native_yx=list(map(int,node)),tested_offsets=len(probes),diameter_m=float(passing),
                offsets_covered=int((count>0).sum()),overlapping_offsets=int(overlap.sum()),
                minimum_interpolated_depth_m=float(np.nanmin(depth_samples)),
                maximum_overlap_water_stage_difference_m=float(max(delta,default=0)),
                maximum_overlap_relative_depth_difference_m=float(max(dd,default=0)),
                entirely_covered_and_deeper_than_trial=bool((count>0).all() and np.nanmin(depth_samples)>=TRIAL_M))


def chart_footprint(chart, node, level, transform, passing):
    """Inscribed-circle test on the wet eight-edge boundary enclosing the turn."""
    y,x=node
    lat,lon=np.deg2rad(transform.latlon(y,x))
    central=xyz(transform,y,x)
    east=np.array([-np.sin(lon),np.cos(lon),0.])
    north=np.cross(central,east)
    u=xyz(transform,chart['native_y'],chart['native_x'])-central
    xy=RADIUS_M*np.stack((u@east,u@north),axis=-1)
    cell=np.unravel_index(np.linalg.norm(xy,axis=2).argmin(),xy.shape[:2])
    np.testing.assert_allclose(xy[cell],np.zeros(2),atol=.001,rtol=0)
    y0,x0=cell
    local=np.s_[y0-1:y0+2,x0-1:x0+2]
    block=xy[local]
    assert block.shape==(3,3,2)
    ring=block[[0,0,0,1,2,2,2,1],[0,1,2,2,2,1,0,0]]
    end=np.roll(ring,-1,axis=0)
    edge=end-ring
    side=(edge[:,0]*(-ring[:,1])-edge[:,1]*(-ring[:,0]))/np.linalg.norm(edge,axis=1)
    assert (side>0.).all() or (side<0.).all()
    radius=float(np.min(abs(side)))
    assert radius>passing/2
    stage=chart['stage_m'][local]
    bed=chart['bed_m'][local]
    assert chart['wet'][local].all() and np.isfinite(bed).all()
    np.testing.assert_allclose(stage,level,atol=1e-8,rtol=0)
    assert np.min(stage-bed)>=TRIAL_M
    for r in (0,1):
        for c in (0,1):
            square=block[[r,r,r+1,r+1],[c,c+1,c+1,c]]
            vectors=np.roll(square,-1,axis=0)-square
            turn=vectors[:,0]*np.roll(vectors[:,1],-1)-vectors[:,1]*np.roll(vectors[:,0],-1)
            assert (turn>0).all() or (turn<0).all()
    return dict(certified_diameter_m=2*radius,required_diameter_m=float(passing),common_level_m=float(level),
                minimum_depth_on_covering_grid_m=float((stage-bed).min()),wet_grid_vertices=int(stage.size))


def audit_full_width(course, tracks, inputs, value, support):
    from world_model.lp_waterway import section_locations
    transform, passing = inputs[4], inputs[6]
    offsets=np.arange(-4000.,4001.,50.)
    s=tracks['chainage_m']
    arc_points=xyz(transform,*course.native_yx.T)
    maximum_centre_position_error=0.
    minimum_area,limiting_station=np.inf,None
    for begin in range(0,len(s),512):
        rows=slice(begin,min(begin+512,len(s)))
        dist=s[rows]
        index=np.clip(np.searchsorted(course.chainage_m,dist,side='right')-1,0,len(course.chainage_m)-2)
        f=(dist-course.chainage_m[index])/np.diff(course.chainage_m)[index]
        y,x=section_locations(course,index,f,offsets)
        centre=len(offsets)//2
        np.testing.assert_array_equal(y[:,centre-1:centre+2],tracks['native_y'][rows])
        np.testing.assert_array_equal(x[:,centre-1:centre+2],tracks['native_x'][rows])
        a,b=arc_points[index],arc_points[index+1]
        rad=distance(a,b)/RADIUS_M
        # Independently interpolate the shorter great-circle arc between the accepted vertices.
        expected=(np.sin((1-f)*rad)[:,None]*a+np.sin(f*rad)[:,None]*b)/np.sin(rad)[:,None]
        error=distance(xyz(transform,y[:,centre],x[:,centre]),expected)
        maximum_centre_position_error=max(maximum_centre_position_error,float(error.max()))
        wet,d,_,_=source_fields(inputs,y,x,np.zeros((len(dist),1)),value,support)
        width=section_width(wet,offsets)
        clear=section_width(wet & (d>=TRIAL_M),offsets)
        np.testing.assert_array_equal(width,tracks['wet_span_m'][rows])
        np.testing.assert_array_equal(clear,tracks['depth_span_m'][rows])
        # Account only the centre-connected wet section, between known sample
        # centres. Signed water can extend beyond the 4 km sampled each side.
        connected=wet.copy()
        connected[:,:centre+1]=np.logical_and.accumulate(wet[:,centre::-1],axis=1)[:,::-1]
        connected[:,centre:]=np.logical_and.accumulate(wet[:,centre:],axis=1)
        areas=np.sum(np.where(connected[:,:-1]&connected[:,1:],25.*(d[:,:-1]+d[:,1:]),0.),axis=1)
        ix=int(areas.argmin())
        if areas[ix]<minimum_area:
            minimum_area=float(areas[ix]); limiting_station=float(dist[ix])
    assert maximum_centre_position_error < .005
    return dict(independently_checked_samples=len(s)*len(offsets),maximum_centre_position_error_m=maximum_centre_position_error,
                checked_width_rows=len(s),minimum_5m_passing_width_m=float(tracks['depth_span_m'].min()),
                minimum_sampled_water_width_m=float(tracks['wet_span_m'].min()),
                minimum_sampled_wetted_section_area_m2=minimum_area,limiting_area_chainage_m=limiting_station,
                rows_failing_two_ship_trial=int(np.count_nonzero(tracks['depth_span_m']<passing)))


def completed_owner(output_name):
    candidates = []
    for receipt in HERE.glob('*_owner.result.json'):
        folder=HERE/receipt.name.split('_owner')[0]/'out'
        row=read(receipt)
        if row['exit_code']==0 and row['accounting']['active_processes']==0 and (folder/output_name).is_file():
            candidates.append((row['written_utc'],folder))
    assert candidates, output_name
    return max(candidates)[1]


def complete_readback(inputs, shore, manifest, *, composed=False):
    from world_model.lp_north_waterway import load_north
    routes, _, depth, _, transform, lakes, passing, earlier, spine, _ = inputs
    native=Path(os.environ['CEAROI_ROOT'])
    courses=load_north(native)
    build=completed_owner('BUILD.json')
    report=read(build/'BUILD.json')
    assert report['source_registry']==manifest['registry_sha256'] and len(report['reaches'])==len(routes)==5
    source_depth=np.nan_to_num(depth,nan=0.)
    source_weight=np.isfinite(depth).astype(float)
    joins={}
    tracks_by_leg={}
    metrics=[]
    for case,route,course in zip(report['reaches'],routes,courses,strict=True):
        i=case['id']
        with np.load(checked(build/case['archive'],case['sha256']),allow_pickle=False) as a:
            f={k:a[k] for k in a.files}
        s=f['chainage_m']
        mask=spine['reach_id']==i
        native_chain=spine['chainage_km'][mask]*1000.
        np.testing.assert_array_equal(spine['native_yx'][mask],route['course_native_yx'])
        expected=np.minimum(np.arange(len(s))*50.,native_chain[-1])
        np.testing.assert_allclose(s,expected,rtol=0,atol=1e-6)
        np.testing.assert_array_equal(f['station_index'],np.arange(len(s)))
        assert len(s)==int(np.ceil(native_chain[-1]/50))+1
        stage=np.interp(s,native_chain,spine['stage_m'][mask])
        d=audit_fields(f,inputs,stage,source_depth,source_weight,composed=composed)
        widths=audit_full_width(course,f,inputs,source_depth,source_weight)
        geom=geometry(f,transform,s)
        assert geom['folded_quads']==case['folded_central_quads']
        grads=np.diff(f['stage_m'],axis=0)/np.diff(s)[:,None]
        for idx,name in ((0,route['source']),(-1,route['destination'])):
            np.testing.assert_allclose([f['native_y'][idx,1],f['native_x'][idx,1]],earlier['nodes'][name][1],
                                       rtol=0,atol=2e-7)
            assert abs(f['stage_m'][idx,1]-earlier['nodes'][name][0])<1e-8
        tracks_by_leg[i]=f
        rise=np.diff(f['stage_m'],axis=0)
        loc=np.unravel_index(np.nanargmax(rise),rise.shape)
        metrics.append(dict(leg=i,source=route['source'],destination=route['destination'],stations=len(s),
            length_km=float(s[-1]/1000),minimum_three_track_depth_m=float(np.nanmin(d)),
            shallow_or_missing_track_samples=int(np.count_nonzero(~(d>=TRIAL_M))),
            downstream_center_rises=int(np.count_nonzero(np.diff(f['stage_m'][:,1])>1e-7)),
            maximum_downstream_center_rise_m=float(np.maximum(0.,np.diff(f['stage_m'][:,1])).max()),
            downstream_rises_on_port_centre_starboard_tracks=(rise>1e-7).sum(axis=0).tolist(),
            maximum_downstream_rise_on_any_track_m=float(np.maximum(0.,rise[loc])),
            largest_rise_chainage_m=float(s[loc[0]]),largest_rise_track_offset_m=float(f['offset_m'][loc[1]]),
            greatest_stage_change_from_previous_centre_fit_m=float(np.nanmax(abs(f['stage_m'][:,1]-stage))),
            greatest_downstream_surface_grade_m_per_km=float(-1000*np.nanmin(grads)),**widths,**geom))
    for row in report['strips']:
        f,state=read_journal(build/row['label'],row['request'])
        i=row['request']['reach']
        bounds=row['request']['station_cells']
        pick=slice(*bounds)
        mid=len(f['offset_m'])//2
        for k in ('native_y','native_x','wet','stage_m','bed_m','named_lake_id'):
            np.testing.assert_array_equal(f[k][:,mid-1:mid+2],tracks_by_leg[i][k][pick])
        refmask=spine['reach_id']==i
        stage=np.interp(f['chainage_m'],spine['chainage_km'][refmask]*1000.,spine['stage_m'][refmask])
        audit_fields(f,inputs,stage,source_depth,source_weight,composed=composed)
        label=row['label']
        if label.startswith(('f','t')):
            name=routes[i]['source' if label.startswith('f') else 'destination']
            joins.setdefault(name,[]).append(f)
    shore_build=completed_owner('SHORE_BUILD.json')
    approaches=read(shore_build/'SHORE_BUILD.json')
    assert approaches['source_registry']==manifest['registry_sha256']
    handoffs=[]
    for row in approaches['approaches']:
        name=row['lake']
        f,_=read_journal(shore_build/row['label'],row['request'])
        s=f['chainage_m']
        stage=lakes[name][-1]
        d=audit_fields(f,inputs,np.full(len(s),stage),source_depth,source_weight,composed=composed)
        mid=np.flatnonzero(f['offset_m']==0.).item()
        ends=shore['northern_native_approaches'][name]['path_native_yx']
        for pos,k in ((0,0),(-1,-1)):
            np.testing.assert_allclose([f['native_y'][pos,mid],f['native_x'][pos,mid]],ends[k],rtol=0,atol=1e-7)
        width=section_width(f['wet'] & (d>=TRIAL_M),f['offset_m'])
        lake_code=LAKE_IDS[name]
        np.testing.assert_array_equal(f['named_lake_id'][-1,mid-1:mid+2],np.full(3,lake_code))
        assert np.allclose(f['stage_m'][:,mid-1:mid+2],stage,atol=1e-9)
        assert np.all(d[:,mid-1:mid+2]>=TRIAL_M) and (width>=passing).all()
        fields3={k:f[k][:,mid-1:mid+2] for k in ('native_y','native_x')}
        joints=geometry(fields3,transform,s)
        joins[name].append(f)
        handoffs.append(dict(lake=name,terrain_sections=len(s),length_m=float(s[-1]),stage_m=stage,
                             minimum_resolved_passing_width_m=float(width.min()),
                             minimum_track_depth_m=float(d[:,mid-1:mid+2].min()),**joints))
    assert len(handoffs)==3
    junctions={k:angular_join(earlier['nodes'][k][1],windows,transform,passing) for k,windows in joins.items()
               if len(windows)>1}
    assert len(junctions)==5
    return dict(status='VERIFIED_MEASUREMENTS',registry_sha256=manifest['registry_sha256'], build_owner=build.parent.name,
                shore_build_owner=shore_build.parent.name, cargo_two_hull_envelope_m=float(passing), trial_depth_m=TRIAL_M,
                reach_checks=metrics,native_shore_approaches=shore,constructed_shore_handoffs=handoffs,
                across_carrand=carrand_interior(inputs,shore),
                turn_checks=junctions,geometric_note='The turn disk probes cover two hulls and the adopted lateral clearances. '
                'At common locations multiple incident sections may carry different stages. Values report interpolation '
                'on structured triangles from the independently read saved strips. Native lake component membership '
                'is checked at 5 m depth. Operating currents, vessel performance and seasonal stages remain open.')


def run(args):
    data = Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp', BOX, root=data)
    manifest = verify_inputs()
    inputs = signed_inputs(data)
    shore = shore_report(inputs)
    if args.out.parent.name.startswith('shore_'):
        result = dict(registry_sha256=manifest['registry_sha256'], **shore)
        filename = 'SHORE.json'
    elif args.out.parent.name.startswith('interior_'):
        result = dict(registry_sha256=manifest['registry_sha256'], **carrand_interior(inputs,shore))
        filename = 'CARRAND.json'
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
