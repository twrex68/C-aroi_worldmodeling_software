"""Construct bounded 50 m Saral–Carrand cross sections on the signed course.

The row coordinate measures distance along the spherical centreline and columns
measure signed great-circle distance across the section. The resulting samples
carry native LP coordinates. Areas and vessel sweeps require a geographic mesh.
"""
from dataclasses import dataclass
import hashlib
import io
import math
from pathlib import Path

import numpy as np

from .cell_area import degree_cell_frame_from_world_pixels
from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .contracts import ContractError, GridSpec, WorldSpec, exact_keys
from .lp_named_lake_controls import LAKE_IDS
from .lp_terrain_bindings import LPGeologyMap, MODEL, NATIVE_SHAPE, checked_sha
from .obligations import declared
from .refinement_feedback import _writer_lock
from .registration import NativeRegistrationChain
from .safe_io import file_identity, load_json, resolve_asset


SCHEMA = 'district-carver-lp-waterway-v1'
SPACING_M = 50
MAX_ROWS = 512
TRIAL_WATER_DEPTH_M = 5.
PROFILE = 'ChatGPT/world_model/profiles/'
WIDTH_APPROVAL = dict(path=PROFILE+'saral_width_amendment_approval_v1.json',
                      sha256='b7bab5bf54e0bc202f2c975fde576586eef7131b772baff49a9bff6ba9fb114f')
WORLD = dict(path=PROFILE+'cearoi_v1.json',
             sha256='e1c2d97eab83dc6381d937c1d769e9d7ed4547d4ec0c2183629c718ee1a843a4')
REGISTRATION = dict(path=PROFILE+'cearoi_registration_reference_v1.json',
                    sha256='14ba974cf7a703079b3a21aa1a6635b51c387c2b8168c7a171631a01b2eb7a52')


def require(test, message):
    if not test:
        raise ContractError(message)


def unit(vectors):
    lengths = np.linalg.norm(vectors, axis=-1, keepdims=True)
    require(np.isfinite(lengths).all() and (lengths > 1.e-13).all(),
            'Coincident or reversing spherical course does not define a section')
    return vectors / lengths


@dataclass
class Course:
    native_yx: np.ndarray
    chainage_m: np.ndarray
    width_m: np.ndarray
    centre_depth_m: np.ndarray
    mean_depth_m: np.ndarray
    old_stage_m: np.ndarray
    flat_fraction: float
    radius_m: float
    affine: tuple
    stages: dict
    cargo: dict
    width_floor_m: float
    lakes: dict
    sources: dict


def registered_frame(document, path, root):
    world = WorldSpec.from_dict(document(WORLD))
    registration = document(REGISTRATION)
    lp = registration['references']['lp']
    original = load_json(path(lp['original'],root))
    require(original == lp['metadata'], 'LP native registration differs from the signed frame')
    grid = GridSpec('native-lp', world.world_id, tuple(lp['shape']), 'geographic_degrees',
                    lp['registration_asset_id'], 'center')
    bounds = registration['world_bounds_deg']
    frame = degree_cell_frame_from_world_pixels(NativeRegistrationChain.from_dict(original).world_pixels(grid),
        world_shape=tuple(original['world_shape']), north_deg=bounds['north'], south_deg=bounds['south'],
        west_deg=bounds['west'], east_deg=bounds['east'])
    return world.planet.radius_m, frame.transform


def load_course(root):
    """Gate all source geography, including the two complete signed lake beds."""
    declared.require_inside('lp',[0,0,*NATIVE_SHAPE],root=root)
    atlas = LPGeologyMap.load()
    sources = {'active_rulings': atlas.provenance}
    nav = atlas.controls['navigation']
    stages = atlas.controls['named_lakes']['lakes']
    controls_root = MODEL.parents[1]

    def path(ref, base):
        target = resolve_asset(base, ref['path'])
        sources[ref['path']] = checked_sha(target, ref['sha256'])
        return target

    def document(ref):
        return load_json(path(ref, controls_root))

    approval = document(WIDTH_APPROVAL)
    hierarchy = nav['connector_hierarchy']
    require(approval['approved'] and approval['direction'] == hierarchy['saral_specific_control']
            and hierarchy['narrowest_connector'] == ['saral', 'carrand'],
            'D-111 must bind the signed Saral width amendment')
    design = document(approval['amended_control'])
    basis = design['basis_inputs']
    plan_approval = document(basis['approval'])
    require(plan_approval['approved'] and plan_approval['control'] == basis['route'],
            'Accepted Saral course and lake attachments required')
    route = document(basis['route'])['features'][0]
    require(route['id'] == 'saral.main', 'Saral main course required')
    with np.load(path(design['payload'], root), allow_pickle=False) as data:
        points, chain, width, centre, mean, old_stage = (data[k] for k in
            ('native_yx','chainage_km','width_km','depth_m','mean_depth_m','water_m'))
        f = design['central_flat_halfwidth_fraction']
        require(np.allclose(centre*(f+(1-f)/(1+data['flank_exponent'])), mean, rtol=1.e-12),
                'Section coefficients must reproduce the approved mean depth')
    require(np.array_equal(points, route['course_native_yx']) and chain[0] == 0
            and np.isclose(chain[-1],route['length_km'],rtol=1.e-10)
            and np.isfinite(points).all() and (np.diff(chain) > 0).all(),
            'Section bundle must use the exact accepted course and chainage')
    require(0 < f < 1 and np.isfinite(old_stage).all() and old_stage[0] > old_stage[-1]
            and (np.diff(old_stage) <= 0).all() and np.isfinite(centre).all()
            and (centre*f < mean).all() and (mean < centre).all()
            and [width.min(),width.max()] == hierarchy['saral_carrand_design_width_range_km'],
            'Invalid signed water levels, width or central/mean depth relationship')

    radius_m, affine = registered_frame(document, path, root)

    # Keep sparse signed native cells. Their exact values take precedence at the
    # mouths, including lake cells lying outside the main-channel section width.
    lakes = {}
    for name in ('saral', 'carrand'):
        record = document(basis[name])
        require(record['payload'] == stages[name]['bed_payload'] and record['code'] == LAKE_IDS[name],
                'Mouth must bind the same bed as the D-109 lake: '+name)
        lakes[name] = (tuple(record['origin_native_yx']), tuple(record['shape']), path(record['payload'],root))
    return Course(points, chain*1000, width*1000, centre, mean, old_stage, f,
                  radius_m, affine,
                  {name:stages[name]['design_surface_m'] for name in lakes}, nav['cargo_passing'],
                  hierarchy['strict_water_width_lower_bound_m'], lakes, sources)


def section_locations(course, index, fraction, offset):
    """Follow each accepted great-circle arc with continuous left-positive section bearings."""
    t = course.affine
    y, x = course.native_yx.T
    lat = np.radians(t[3]+t[4]*x+t[5]*y)
    lon = np.radians(t[0]+t[1]*x+t[2]*y)
    vertex = np.stack((np.cos(lat)*np.cos(lon), np.cos(lat)*np.sin(lon), np.sin(lat)), axis=1)
    cross = np.cross(vertex[:-1], vertex[1:])
    normals = unit(cross)
    arc = np.arctan2(np.linalg.norm(cross,axis=1), np.sum(vertex[:-1]*vertex[1:],axis=1))
    require(np.allclose(arc*course.radius_m,np.diff(course.chainage_m),rtol=2.e-6,atol=.002),
            'Accepted chainage disagrees with the registered planetary metric')
    vertex_normal = np.vstack((normals[0], unit(normals[:-1]+normals[1:]), normals[-1]))
    position = arc[index]*fraction
    start = vertex[index]
    tangent = np.cross(normals[index], start)
    centre = np.cos(position)[:,None]*start + np.sin(position)[:,None]*tangent
    normal = (1-fraction[:,None])*vertex_normal[index] + fraction[:,None]*vertex_normal[index+1]
    normal = unit(normal - np.sum(normal*centre,axis=1)[:,None]*centre)
    angle = offset/course.radius_m
    points = centre[:,None,:]*np.cos(angle)[None,:,None] + normal[:,None,:]*np.sin(angle)[None,:,None]
    lat = np.degrees(np.arctan2(points[:,:,2], np.hypot(points[:,:,0],points[:,:,1])))
    lon = np.degrees(np.arctan2(points[:,:,1], points[:,:,0]))
    # Unwrap against the segment start rather than the signed-degree meridian.
    anchor = (t[0]+t[1]*x[index]+t[2]*y[index])[:,None]
    lon = anchor + (lon-anchor+180.)%360. - 180.
    # Spell out the affine inverse to keep every shared sample bit-identical
    # when requested with a different number of neighboring rows.
    det = t[1]*t[5]-t[2]*t[4]
    native_x = (t[5]*(lon-t[0])-t[2]*(lat-t[3]))/det
    native_y = (t[1]*(lat-t[3])-t[4]*(lon-t[0]))/det
    return native_y, native_x


def apply_lake_contacts(course, fields):
    y = np.floor(fields['native_y']+.5).astype(np.intp)
    x = np.floor(fields['native_x']+.5).astype(np.intp)
    require(((y >= 0) & (y < NATIVE_SHAPE[0]) & (x >= 0) & (x < NATIVE_SHAPE[1])).all(),
            'Waterway samples outside the declared native sheet')
    owner = np.zeros(y.shape, np.uint8)
    for name, ((top,left), (height,width), path) in course.lakes.items():
        inside = (y >= top) & (y < top+height) & (x >= left) & (x < left+width)
        if not inside.any():
            continue
        with np.load(path,allow_pickle=False) as data:
            yy, xx, depth = (data[k] for k in ('cell_y','cell_x','depth_m'))
        require(yy.shape == xx.shape == depth.shape and (depth > 0).all() and np.isfinite(depth).all()
                and ((yy >= 0) & (yy < height) & (xx >= 0) & (xx < width)).all(),
                'Invalid signed lake cells at '+name)
        # Only materialize the part of the native lake grid hit by this bounded request.
        row = y[inside]
        col = x[inside]
        first_y, last_y = row.min(), row.max()
        first_x, last_x = col.min(), col.max()
        native_depth = np.full((last_y-first_y+1,last_x-first_x+1), np.nan)
        yy = yy.astype(np.intp)+top
        xx = xx.astype(np.intp)+left
        use = (yy>=first_y) & (yy<=last_y) & (xx>=first_x) & (xx<=last_x)
        native_depth[yy[use]-first_y,xx[use]-first_x] = depth[use]
        hits = np.full(y.shape,np.nan)
        hits[inside] = native_depth[row-first_y,col-first_x]
        owned = np.isfinite(hits)
        require(not owner[owned].any(), 'Two signed lakes claim the same cell')
        owner[owned] = LAKE_IDS[name]
        fields['wet'][owned] = True
        fields['stage_m'][owned] = course.stages[name]
        fields['bed_m'][owned] = course.stages[name]-hits[owned]
    fields['named_lake_id'] = owner


def build_sections(course, first, stop):
    chain = course.chainage_m
    last = math.ceil(chain[-1]/SPACING_M)
    require(0 <= first < stop <= last+1 and stop-first <= MAX_ROWS, 'Invalid bounded waterway stations')
    rows = np.arange(first,stop,dtype=np.int32)
    distance = np.minimum(rows.astype(float)*SPACING_M,chain[-1])
    # Use the course-wide lattice, including the two dry guard columns.
    side = math.ceil(course.width_m.max()/(2*SPACING_M))+1
    offset = np.arange(-side,side+1,dtype=float)*SPACING_M
    index = np.clip(np.searchsorted(chain,distance,side='right')-1,0,len(chain)-2)
    frac = (distance-chain[index])/(chain[index+1]-chain[index])
    def interp(values):
        return np.interp(distance,chain,values)
    y, x = section_locations(course,index,frac,offset)
    width, depth = interp(course.width_m), interp(course.centre_depth_m)
    f = course.flat_fraction
    exponent = (1-f)/(interp(course.mean_depth_m)/depth-f)-1
    old = course.old_stage_m
    # The D-109 endpoints supersede the original absolute levels. Keeping their
    # fractional drop preserves the signed pools and longitudinal grade pattern.
    fraction = (old[0]-interp(old))/(old[0]-old[-1])
    high, low = course.stages['saral'], course.stages['carrand']
    stage = np.where(fraction == 1,low,high+(low-high)*fraction)
    relative = 2*np.abs(offset)[None,:]/width[:,None]
    wet = relative < 1
    factor = np.minimum(1.,np.maximum(0.,(1-relative)/(1-f)))**exponent[:,None]
    fields = dict(station_index=rows,chainage_m=distance,offset_m=offset,native_y=y,native_x=x,
                  water_width_m=width,centre_depth_m=depth,flank_exponent=exponent,wet=wet,
                  stage_m=np.where(wet,stage[:,None],np.nan),
                  bed_m=np.where(wet,stage[:,None]-depth[:,None]*factor,np.nan))
    apply_lake_contacts(course,fields)
    return fields


def sectional_clearance(fields, cargo, width_floor):
    """Conservative bank-to-bank and trial-depth spans between saved sample centres."""
    length, beam = cargo['maximum_length_m'], cargo['maximum_beam_m']
    count = cargo['minimum_simultaneous_vessels']
    required = count*math.hypot(length,beam)+(count+1)*beam
    offsets = fields['offset_m']
    mid = len(offsets)//2
    wet, stage, bed = (fields[k] for k in ('wet','stage_m','bed_m'))
    require(np.array_equal(wet,np.isfinite(stage)) and np.array_equal(wet,np.isfinite(bed))
            and (stage[wet] >= bed[wet]).all(), 'Inconsistent saved water mask, bed or stage')
    def contiguous_span(ok):
        left = np.sum(np.logical_and.accumulate(ok[:,mid::-1],axis=1),axis=1)
        right = np.sum(np.logical_and.accumulate(ok[:,mid:],axis=1),axis=1)
        return np.maximum(left+right-2,0)*SPACING_M
    wet_span = contiguous_span(wet)
    clearance = contiguous_span(wet & (stage-bed >= TRIAL_WATER_DEPTH_M))
    # Chart coordinates can converge around bends. Inspect both triangulations
    # of each intervening quad across the entire central test corridor, including
    # the next outer section centres, before qualifying local continuity.
    strip = np.abs(offsets) <= math.ceil(required/2/SPACING_M)*SPACING_M
    y, x = fields['native_y'][:,strip], fields['native_x'][:,strip]
    def cross(ay,ax,by,bx):
        return ay*bx-ax*by
    dy, dx = np.diff(y,axis=0), np.diff(x,axis=0)
    cy, cx = np.diff(y,axis=1), np.diff(x,axis=1)
    # Native LP y increases southwards. Forward along course then left across
    # the river has positive y,x coordinate determinant.
    corners = [cross(dy[:,j],dx[:,j],cy[i],cx[i]) for i in (slice(None,-1),slice(1,None))
               for j in (slice(None,-1),slice(1,None))]
    folds = int(np.count_nonzero(np.any(np.stack(corners)<=0,axis=0)))
    return dict(case='Illustrative 5 m total water depth. Two opposing loaded hulls, one beam clearance at each bank and between vessels.',
        hull_length_m=length,hull_beam_m=beam,vessels=count,required_width_m=required,
        trial_total_depth_m=TRIAL_WATER_DEPTH_M,minimum_contiguous_width_at_trial_depth_m=float(clearance.min()),
        minimum_contiguous_wet_span_m=float(wet_span.min()),strict_water_width_floor_m=width_floor,
        stations_tested=len(clearance),insufficient_depth_or_clearance_stations=int((clearance<required).sum()),
        insufficient_water_width_stations=int((wet_span<=width_floor).sum()),folded_cargo_corridor_quads=folds,
        corridor_quads_tested=int((len(clearance)-1)*(int(strip.sum())-1)),
        sectional_pass=bool((clearance>=required).all() and (wet_span>width_floor).all()),
        cargo_detail_review='DEFERRED_UNTIL_HYDROLOGY_CARVED',
        trial_is_terrain_build_gate=False,
        terrain_geometry_pass=bool((wet_span>width_floor).all() and not folds),
        resolved_current=False,powered_round_trip_proven=False)


def execute_waterway(profile, root, out, *, resume=False, on_phase=None):
    if profile.get('waterway') in ('northern','northern_lake_approach','northern_turn'):
        from .lp_north_waterway import execute_northern
        return execute_northern(profile, root, out, resume=resume, on_phase=on_phase)
    exact_keys(profile,{'schema','waterway','station_cells'},'LP waterway request')
    span = profile['station_cells']
    require(profile['schema'] == SCHEMA and profile['waterway'] == 'saral_carrand'
            and isinstance(span,list) and len(span)==2 and all(type(v) is int for v in span)
            and 0 <= span[0] < span[1] and span[1]-span[0]<=MAX_ROWS, 'Invalid bounded Saral–Carrand request')
    declared.require_inside('lp',[0,0,*NATIVE_SHAPE],root=root)
    course = load_course(root)
    fields = build_sections(course,*span)
    code = {name:file_identity(MODEL/name)['sha256'] for name in (
        'district_carver.py','lp_waterway.py','lp_terrain_bindings.py','lp_named_lake_controls.py',
        'cell_area.py','registration.py','contracts.py','checkpoint.py','completion.py','refinement_feedback.py','safe_io.py')}
    check = sectional_clearance(fields,course.cargo,course.width_floor_m)
    state = dict(schema='lp-waterway-sections-result-v1', request=profile, sources=course.sources, code=code,
                 spacing_m=SPACING_M,datum='planet_mean_sea_level',cargo=check,
                 status='CROSS_SECTIONS_BUILT' if check['terrain_geometry_pass']
                        else 'CROSS_SECTIONS_BUILT_GEOMETRY_HELD',
                 cargo_review_authority='Author 1 December 2026: retain defined depths and widths; re-analyse cargo detail after hydrology carving.',
                 footprint='Georeferenced spherical cross sections. Wet main bed and signed lake cells only. Dry banks, swept bends, tributary confluences and flow remain open.',
                 stage_basis='D-109 lake endpoints with the signed section guide fractional fall.',
                 source_course_stations=len(course.chainage_m),scientific_acceptance=False)
    return save_sections(fields, state, out, course.cargo, course.width_floor_m, resume, on_phase)


def save_sections(fields, state, out, cargo, width_floor_m, resume, on_phase):
    signature = hashlib.sha256(canonical_bytes(state)).hexdigest()
    out = Path(out)
    out.mkdir(parents=True,exist_ok=True)
    cap = sum(v.nbytes for v in fields.values())*2+65536
    with _writer_lock(out/'carver.lock'):
        journal = CheckpointStore(out/'journal',signature,max_blob_bytes=cap,max_entries=1)
        existing = journal.recover()
        if existing:
            require(resume,'Existing LP waterway requires explicit resume')
            record = existing[0]
        else:
            with io.BytesIO() as buffer:
                np.savez_compressed(buffer,**fields)
                record = journal.commit(buffer.getvalue(),state,on_phase=on_phase)
        with np.load(resolve_asset(journal.root,record['blob']['path']),allow_pickle=False) as saved:
            readback = sectional_clearance(saved,cargo,width_floor_m)
        require(readback == record['state']['cargo'], 'Saved waterway failed sectional cargo readback')
    return record['state']
