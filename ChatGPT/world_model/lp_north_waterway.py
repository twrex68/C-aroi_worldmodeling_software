"""Construct vessel-scale wet-bed strips along the five northern LP lake-system reaches."""
from dataclasses import dataclass, replace
import hashlib
import io
import math
from pathlib import Path

import numpy as np

from . import lp_channel_spine
from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .contracts import exact_keys
from .lp_named_lake_controls import LAKE_IDS
from .lp_north_confluence import BLEND_END_M, LEVEL_RADIUS_M, NorthernStage
from .lp_terrain_bindings import LPGeologyMap, MODEL, NATIVE_SHAPE, checked_sha
from .lp_waterway import (MAX_ROWS, SCHEMA, SPACING_M, apply_lake_contacts, registered_frame,
                          require, save_sections, section_locations, sectional_clearance)
from .obligations import declared
from .refinement_feedback import _writer_lock
from .safe_io import file_identity, load_json, resolve_asset


SELECTION = dict(path='ChatGPT/world_model/profiles/carrand_channel_bed_selection_v1.json',
                 sha256='e407054c82554085582cc5e1014308233970391aa115628fe815cc2edbe1b3be')
REACHES = (('carrand', 'carrand_main_confluence'), ('carrand_main_confluence', 'falls_head'),
           ('osul', 'wuran_osul_confluence'), ('wuran', 'wuran_osul_confluence'),
           ('wuran_osul_confluence', 'carrand_main_confluence'))
# A measurement window. Where water reaches its edge the measured width is a lower bound.
HALF_WINDOW_M = 4000
SHORE = dict(path='ChatGPT/world_model/evidence/nf27/shore_r1/out/SHORE.json',
             sha256='66c97f36954d45169e447fae47a38d9ee10de80e6038318903281d6f359e3f21')


@dataclass
class NorthernCourse:
    name: tuple
    native_yx: np.ndarray
    chainage_m: np.ndarray
    stages_m: np.ndarray
    origin: np.ndarray
    source_wet: np.ndarray
    depth_m: np.ndarray
    radius_m: float
    affine: tuple
    stages: dict
    lakes: dict
    cargo: dict
    width_floor_m: float
    sources: dict
    common_stage: object = None


def load_north(root):
    """Check each input against its approved parent before using the arrays."""
    declared.require_inside('lp',[0,0,*NATIVE_SHAPE],root=root)
    atlas = LPGeologyMap.load()
    source = {'active_rulings': atlas.provenance}
    controls_root = MODEL.parents[1]

    def path(ref, base):
        asset = resolve_asset(base, ref['path'])
        source[ref['path']] = checked_sha(asset, ref['sha256'])
        return asset

    def document(ref):
        return load_json(path(ref, controls_root))

    selection = document(SELECTION)
    require(selection['approved'] and selection['selected_family']=='middle','Expected the selected northern middle bed')
    family = document(selection['bed_families'])
    study = document(family['inputs']['study'])
    with np.load(path(family['payload'],root),allow_pickle=False) as grid:
        depth, origin = grid['middle_depth_m'], grid['native_origin_yx']
    with np.load(path(family['inputs']['patch'],root),allow_pickle=False) as grid:
        wet = grid['wet_after'].astype(bool)
    support = np.isfinite(depth)
    require(wet.shape == depth.shape and wet[support].all() and (depth[support]>0).all(),
            'Invalid northern channel bed coverage')
    guide = document(dict(path=lp_channel_spine.CONTROL_PATH,sha256=lp_channel_spine.CONTROL_SHA256))
    require(guide['datum']=='planet_mean_sea_level','Invalid northern guide datum')
    by_point = {(y,x):(z,b) for y,x,z,b in guide['rows']}
    lakes_ref = atlas.controls['named_lakes']
    hydro = document(dict(path=lakes_ref['profile'],sha256=lakes_ref['sha256']))
    stages = {name:hydro['lakes'][name]['design_surface_m'] for name in ('wuran','osul','carrand')}
    lakes = {}
    for row in document(hydro['approved_relative_beds'])['accepted_lakes']:
        name = row['lake']
        if name in stages:
            geometry = document(row['control'])
            require(geometry['code']==LAKE_IDS[name] and row['payload']==hydro['lakes'][name]['bed_payload'],
                    'Northern mouth bed differs from signed lake: '+name)
            lakes[name] = (tuple(geometry['origin_native_yx']),tuple(geometry['shape']),path(row['payload'],root))
    require(set(lakes)==set(stages), 'A northern named lake is missing')
    radius, affine = registered_frame(document,path,root)
    nav = atlas.controls['navigation']
    courses = []
    for i, reach in enumerate(study['reaches']):
        name = (reach['source'],reach['destination'])
        require(i<len(REACHES) and name==REACHES[i], 'Unexpected northern guide topology')
        p = np.asarray(reach['course_native_yx'], dtype=int)
        s = np.asarray(reach['chainage_km'])*1000.
        control = np.array([by_point[tuple(point)] for point in p])
        signed_depth = depth[tuple((p-origin).T)]
        require(np.allclose(control[:,0]-control[:,1],signed_depth,atol=1.e-8,rtol=0)
                and (np.diff(s)>0).all() and s[0]==0 and np.max(np.diff(control[:,0]))<=1.e-9
                and (name[0] not in stages or control[0,0]==stages[name[0]]),
                'Reach disagrees with the signed northern stages or soundings')
        courses.append(NorthernCourse(name,p,s,control[:,0],origin,wet,depth,radius,affine,stages,lakes,
                     nav['cargo_passing'],nav['connector_hierarchy']['strict_water_width_lower_bound_m'],source))
    require(len(courses)==len(REACHES),'Incomplete northern network')
    shores = {c.name[0]:lake_approach(c) for c in courses if c.name[0] in lakes}
    field = NorthernStage(courses,shores)
    source[SHORE['path']] = SHORE['sha256']
    for course in courses:
        course.common_stage = field
    return courses


def sample_wet_depth(depth, water, y, x):
    """Bilinear relative depth on supported wet cells. Keep unmapped wet samples distinct."""
    rows, cols = depth.shape
    iy, ix = np.floor(y+.5).astype(int), np.floor(x+.5).astype(int)
    inside = (iy>=0)&(ix>=0)&(iy<rows)&(ix<cols)
    iy, ix = np.clip(iy,0,rows-1), np.clip(ix,0,cols-1)
    wet = inside & water[iy,ix]
    known = wet & np.isfinite(depth[iy,ix])
    y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
    fy, fx = y-y0, x-x0
    weight = np.zeros(y.shape)
    weighted_depth = np.zeros(y.shape)
    for dy, wy in ((0,1-fy),(1,fy)):
        for dx, wx in ((0,1-fx),(1,fx)):
            yy, xx = y0+dy, x0+dx
            values = depth[np.clip(yy,0,rows-1),np.clip(xx,0,cols-1)]
            valid = (yy>=0)&(xx>=0)&(yy<rows)&(xx<cols)&np.isfinite(values)
            coeff = np.where(valid,wx*wy,0.)
            weight += coeff
            weighted_depth += np.where(valid,values,0.) * coeff
    interpolated = np.full(y.shape,np.nan)
    np.divide(weighted_depth,weight,out=interpolated,where=known & (weight>0))
    return wet, interpolated


def north_sections(course, first, stop, *, outer_flanks=False):
    """Sample the central strip or its contiguous 4 to 7 km outer flanks.

    Each flank includes the original 4 km face for a measured handoff. The
    intervening 8 km between those faces belongs to the original strip.
    """
    chain = course.chainage_m
    require(0<=first<stop<=math.ceil(chain[-1]/SPACING_M)+1 and stop-first<=MAX_ROWS,
            'Invalid northern waterway station range')
    index = np.arange(first,stop,dtype=np.int32)
    distance = np.minimum(index.astype(float)*SPACING_M,chain[-1])
    segment = np.clip(np.searchsorted(chain,distance,side='right')-1,0,len(chain)-2)
    fraction = (distance-chain[segment])/(chain[segment+1]-chain[segment])
    if outer_flanks:
        flank = np.arange(HALF_WINDOW_M, 7000 + 1, SPACING_M, dtype=float)
        offset = np.concatenate((-flank[::-1], flank))
    else:
        offset = np.arange(-HALF_WINDOW_M,HALF_WINDOW_M+1,SPACING_M,dtype=float)
    y, x = section_locations(course,segment,fraction,offset)
    mask, depth = sample_wet_depth(course.depth_m,course.source_wet,y-course.origin[0],x-course.origin[1])
    wet = np.isfinite(depth)
    stage = (np.interp(distance,chain,course.stages_m)[:,None] if course.common_stage is None
             else course.common_stage.evaluate(y,x))
    fields = dict(station_index=index,chainage_m=distance,offset_m=offset,native_y=y,native_x=x,
                  source_water=mask,wet=wet,stage_m=np.where(wet,stage,np.nan),bed_m=stage-depth)
    apply_lake_contacts(course,fields)
    return fields


def lake_approach(course):
    """Continue from a verified guide port through a shared cell face into the lake."""
    lake = course.name[0]
    require(lake in course.lakes, 'Lake approaches exist only on the Carrand, Wuran and Osul legs')
    path = resolve_asset(MODEL.parents[1],SHORE['path'])
    sources = dict(course.sources)
    sources[SHORE['path']] = checked_sha(path,SHORE['sha256'])
    control = load_json(path)['northern_native_approaches'][lake]
    points = np.array(control['path_native_yx'],dtype=int)
    require(points.shape==(2,2) and np.array_equal(points[0],course.native_yx[0])
            and np.abs(np.diff(points,axis=0)).sum()==1 and control['path_in_qualified_native_water']
            and control['minimum_native_depth_m']>=control['required_depth_m']>=5.,
            'Shore approach must connect an approved guide port to adjacent passable lake water')
    (top,left),_,asset = course.lakes[lake]
    with np.load(asset,allow_pickle=False) as bed:
        dest = (bed['cell_y']==points[1,0]-top)&(bed['cell_x']==points[1,1]-left)
        require(dest.sum()==1 and bed['depth_m'][dest][0]>=5.,'Shore receiver lacks a signed passable bed')
    require(course.stages[lake]==course.stages_m[0],'Lake approach needs a shared water level')
    return replace(course,name=(lake+'_guide_port',lake),native_yx=points,
                   chainage_m=np.array([0.,control['length_between_cell_centres_m']]),
                   stages_m=np.full(2,course.stages[lake]),sources=sources)


def execute_northern(profile, root, out, *, resume=False, on_phase=None):
    code = {name:file_identity(MODEL/name)['sha256'] for name in ('district_carver.py','lp_waterway.py',
            'lp_north_waterway.py','lp_north_confluence.py','lp_channel_spine.py','lp_terrain_bindings.py',
            'lp_named_lake_controls.py','cell_area.py','registration.py','contracts.py','checkpoint.py',
            'completion.py','refinement_feedback.py','safe_io.py')}
    if profile['waterway']=='northern_turn':
        return execute_turn(profile,root,out,code,resume,on_phase)
    exact_keys(profile,{'schema','waterway','reach','station_cells'},'Northern waterway request')
    leg, span = profile['reach'], profile['station_cells']
    require(profile['schema']==SCHEMA and type(leg) is int and 0<=leg<len(REACHES) and
            isinstance(span,list) and len(span)==2 and all(type(v) is int for v in span),
            'Expected a northern reach and two integer station limits')
    course = load_north(root)[leg]
    if profile['waterway']=='northern_lake_approach':
        course = lake_approach(course)
    fields = north_sections(course,*span)
    check = sectional_clearance(fields,course.cargo,course.width_floor_m)
    state = dict(schema='lp-northern-waterway-sections-v1',request=profile,sources=course.sources,
        code=code,
        reach=list(course.name),datum='planet_mean_sea_level',spacing_m=SPACING_M,cargo=check,
        status='BOUNDED_NORTHERN_SECTIONS',scientific_acceptance=False,
        stage_basis='Common geographic surface fitted to all five signed guides, with level maneuvering water at confluences and signed shore links. Named lake cells own their stages and beds.',
        footprint='Georeferenced 8 km wide sampling strip. Width is a lower bound at open strip ends. '
                  'All arms share the same georeferenced surface and wet bed. Currents depend on hydrology.',
        unsounded_wet_samples=int(np.count_nonzero(fields['source_water'] & ~fields['wet'])))
    return save_sections(fields,state,out,course.cargo,course.width_floor_m,resume,on_phase)


def execute_turn(profile,root,out,code,resume,on_phase):
    exact_keys(profile,{'schema','waterway','node','half_span_m'},'Northern maneuvering grid')
    ordinal, span = profile['node'],profile['half_span_m']
    require(profile['schema']==SCHEMA and type(ordinal) is int and 0<=ordinal<len(REACHES)
            and type(span) is int and SPACING_M<=span<=2000 and span%SPACING_M==0,'Invalid northern turn grid')
    course = load_north(root)[ordinal]
    fitter = course.common_stage
    east = np.arange(-span,span+1,SPACING_M,dtype=float)
    xx,yy = np.meshgrid(east,east)
    y,x = fitter.local_planes[ordinal].native(xx,yy)
    mask,depth = sample_wet_depth(course.depth_m,course.source_wet,y-course.origin[0],x-course.origin[1])
    wet = np.isfinite(depth)
    stage = fitter.evaluate(y,x)
    fields = dict(east_m=east,north_m=east.copy(),native_y=y,native_x=x,source_water=mask,wet=wet,
                  stage_m=np.where(wet,stage,np.nan),bed_m=stage-depth)
    apply_lake_contacts(course,fields)
    node = fitter.nodes[ordinal]
    state = dict(schema='lp-northern-maneuvering-grid-v1',request=profile,node=node.name,
        node_yx=node.native_yx.tolist(),level_m=node.level_m,spacing_m=SPACING_M,sources=course.sources,code=code,
        datum='planet_mean_sea_level',scientific_acceptance=False,level_core_radius_m=LEVEL_RADIUS_M,
        cargo_detail_review='DEFERRED_UNTIL_HYDROLOGY_CARVED',
        transition_ends_m=BLEND_END_M)
    signature = hashlib.sha256(canonical_bytes(state)).hexdigest()
    out = Path(out)
    out.mkdir(exist_ok=True,parents=True)
    with _writer_lock(out/'carver.lock'):
        journal = CheckpointStore(out/'journal',signature,max_entries=1,
                                  max_blob_bytes=sum(v.nbytes for v in fields.values())*2+65536)
        previous = journal.recover()
        if previous:
            require(resume,'An existing turning grid requires explicit resume')
            return previous[0]['state']
        with io.BytesIO() as stream:
            np.savez_compressed(stream,**fields)
            journal.commit(stream.getvalue(),state,on_phase=on_phase)
    return state
