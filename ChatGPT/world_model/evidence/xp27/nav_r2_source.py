"""Compare the signed inland waterway designs at their respective native resolutions."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import traceback

import numpy as np

from cearoi_native_geom_v1 import NativeTransform
from current_inputs import BOX, verify_inputs
from world_model.lp_terrain_bindings import LPGeologyMap
from world_model.obligations import declared


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MODEL = 'ChatGPT/world_model/'
PROFILE = MODEL+'profiles/'
TRANSFORM = 'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
PREVIOUS = MODEL+'evidence/pc27/nav_r1/out/NAVIGATION.json'
# Trial water depths include whatever under-keel allowance a future operating case adopts.
DEPTH_TRIALS_M = (1.5, 3.0, 5.0)


class Sources:
    def __init__(self, data):
        self.data = data
        self.hashes = {}

    def path(self, rel, expected):
        root = self.data if rel.endswith('.npz') or rel.startswith('v3_new_world/') else ROOT
        path = root/rel
        identity = sha256(path.read_bytes()).hexdigest()
        if identity != expected:
            raise ValueError('Input identity changed: '+rel)
        self.hashes[rel] = identity
        return path

    def document(self, ref):
        return json.loads(self.path(ref['path'],ref['sha256']).read_bytes())

    def archive(self, ref):
        return np.load(self.path(ref['path'],ref['sha256']), allow_pickle=False)


def percentiles(values, weights):
    values = np.asarray(values, dtype=float)
    weights = np.asarray(weights, dtype=float)
    finite = np.isfinite(values)
    if not finite.any():
        return {'sections':0}
    order = np.argsort(values[finite])
    ordered = values[finite][order]
    weights = weights[finite][order]
    middle = np.searchsorted(np.cumsum(weights), .5*weights.sum())
    return dict(sections=int(finite.sum()), minimum=float(ordered[0]),
                length_weighted_median=float(ordered[middle]), maximum=float(ordered[-1]))


def station_weights(chain):
    intervals = np.diff(np.asarray(chain, dtype=float))
    assert len(intervals) and (intervals > 0).all()
    return .5*(np.r_[0.,intervals]+np.r_[intervals,0.])


def half_section(wet, depth, centre, native_direction):
    """Follow one straight ray to the first dry cell or to the clipped footprint boundary.

    Pixel boundaries are half-integers. Native direction is in pixels per km,
    so consecutive boundary parameters give the actual length in each crossed cell.
    """
    crossings = []
    far = np.inf
    for index, rate, size in zip(centre,native_direction,wet.shape,strict=True):
        if abs(rate) < 1.e-12:
            continue
        boundaries = np.arange(size+1)-.5
        distance = (boundaries-index)/rate
        positive = distance[distance > 0]
        far = min(far,float(positive.max()))
        crossings.append(positive)
    edges = np.sort(np.concatenate(([0.],*crossings)))
    edges = edges[edges <= far]
    edges = edges[np.r_[True,np.diff(edges) > 1.e-9]]
    mid = (edges[1:]+edges[:-1])/2.
    indices = np.floor(np.asarray(centre)[:,None] + native_direction[:,None]*mid + .5).astype(int)
    water = wet[tuple(indices)]
    dry = np.flatnonzero(~water)
    stop = int(dry[0]) if dry.size else len(mid)
    lengths = np.diff(edges)[:stop]
    depths = depth[tuple(indices[:,:stop])]
    return lengths, depths, bool(dry.size)


def north_section(wet, depth, centre, normal):
    left,dleft,land_left = half_section(wet,depth,centre,-normal)
    right,dright,land_right = half_section(wet,depth,centre,normal)
    width = float(left.sum()+right.sum())
    assert width > 0
    full = land_left and land_right
    known = bool(np.isfinite(dleft).all() and np.isfinite(dright).all())
    mean = maximum = None
    if full and known:
        mean = float((left@dleft+right@dright)/width)
        maximum = float(max(dleft.max(),dright.max()))
    fairway = {}
    for trial in DEPTH_TRIALS_M:
        width_km = 0.
        for lengths, depths in ((left,dleft),(right,dright)):
            stop = np.flatnonzero(~(depths >= trial))
            count = int(stop[0]) if stop.size else len(lengths)
            width_km += lengths[:count].sum()
        fairway[trial] = float(width_km*1000)
    return dict(width_km=width, both_banks_in_crop=full, mean_depth_m=mean, max_depth_m=maximum,
                centre_depth_m=float(depth[tuple(centre)]), known_fairway_m=fairway)


def read_north(src):
    selection = src.document(dict(path=PROFILE+'carrand_channel_bed_selection_v1.json',
        sha256='e407054c82554085582cc5e1014308233970391aa115628fe815cc2edbe1b3be'))
    assert selection['approved'] and selection['selected_family'] == 'middle'
    family = src.document(selection['bed_families'])
    study = src.document(family['inputs']['study'])
    with src.archive(family['payload']) as bed:
        depth = bed['middle_depth_m']
        origin = bed['native_origin_yx']
    with src.archive(family['inputs']['patch']) as corrected:
        wet = corrected['wet_after'].astype(bool)
    with src.archive(study['payload']) as layout:
        np.testing.assert_array_equal(layout['native_origin_yx'],origin)
        np.testing.assert_array_equal(layout['domain'],np.isfinite(depth))
    assert wet.shape == depth.shape and wet[np.isfinite(depth)].all()
    transform = NativeTransform.from_json(src.path(TRANSFORM,'c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'))
    assert not transform.reflect and transform.t['rotation_deg'] == 0
    return study['reaches'],wet,depth,origin,transform


def northern(reaches, wet, depth, origin, transform, tangent_half_window, beams_m, passing_m):
    rows = []
    for reach in reaches:
        if reach['destination'] == 'falls_head':
            continue
        course = np.asarray(reach['course_native_yx'],dtype=int)
        chain = np.asarray(reach['chainage_km'])
        weights = station_weights(chain)
        for i,point in enumerate(course):
            lo = max(0,i-tangent_half_window)
            hi = min(len(course)-1,i+tangent_half_window)
            lat,_ = transform.latlon(*point)
            scales = np.asarray(transform.step_km(lat))
            tangent = (course[hi]-course[lo])*scales
            norm = np.linalg.norm(tangent)
            if norm <= 0:
                raise ValueError('Coincident guide endpoints')
            normal = np.array([-tangent[1],tangent[0]])/(norm*scales)
            row = north_section(wet,depth,point-origin,normal)
            row.update(native_yx=point.tolist(), source=reach['source'], destination=reach['destination'],
                       chainage_km=float(chain[i]),weight_km=float(weights[i]))
            rows.append(row)
    widths = [r['width_km'] if r['both_banks_in_crop'] else None for r in rows]
    minimum = min((r for r in rows if r['both_banks_in_crop']), key=lambda r:r['width_km'])
    weights = [r['weight_km'] for r in rows]
    return dict(stations=len(rows),width_km=percentiles(widths,weights),
        widths_clipped_at_crop=sum(not r['both_banks_in_crop'] for r in rows),
        minimum_full_bank_width_witness=minimum, mean_section_depth_m=percentiles([r['mean_depth_m'] for r in rows],weights),
        maximum_section_depth_m=percentiles([r['max_depth_m'] for r in rows],weights),
        guide_depth_m=percentiles([r['centre_depth_m'] for r in rows],weights),
        illustrative_fairways=[dict(trial_water_depth_m=t,minimum_known_width_at_depth_m=min(r['known_fairway_m'][t] for r in rows),
            stations_with_width_for_two_beams=sum(r['known_fairway_m'][t]>=beams_m for r in rows),
            stations_with_width_for_trial_passing=sum(r['known_fairway_m'][t]>=passing_m for r in rows))
            for t in DEPTH_TRIALS_M])


def southern(src, nav, beams_m, passing_m):
    hierarchy = nav['connector_hierarchy']
    approval = src.document(dict(path=PROFILE+'saral_width_amendment_approval_v1.json',
        sha256='b7bab5bf54e0bc202f2c975fde576586eef7131b772baff49a9bff6ba9fb114f'))
    assert approval['approved'] and approval['direction']==hierarchy['saral_specific_control']
    direction = src.document(approval['direction'])
    design = src.document(approval['amended_control'])
    with src.archive(design['payload']) as data:
        width = data['width_km']
        centre = data['depth_m']
        mean = data['mean_depth_m']
        exponent = data['flank_exponent']
        chain = data['chainage_km']
        points = data['native_yx']
    assert np.isfinite(centre).all() and np.isfinite(width).all() and (centre>0).all() and (exponent>0).all()
    f = design['central_flat_halfwidth_fraction']
    assert 0 < f < 1
    np.testing.assert_allclose(centre*(f+(1-f)/(1+exponent)),mean)
    np.testing.assert_allclose([width.min(),width.max()],direction['width_min_max_km'])
    assert hierarchy['saral_carrand_design_width_range_km'] == direction['width_min_max_km']
    weights = station_weights(chain)
    narrow = int(width.argmin())
    trials = []
    for t in DEPTH_TRIALS_M:
        clear = np.where(centre >= t,width*1000*(1-(1-f)*(t/centre)**(1/exponent)),0.)
        trials.append(dict(trial_water_depth_m=t, minimum_known_width_at_depth_m=float(clear.min()),
            stations_with_width_for_two_beams=int(np.sum(clear>=beams_m)),
            stations_with_width_for_trial_passing=int(np.sum(clear>=passing_m))))
    return dict(stations=len(chain),width_km=percentiles(width,weights),
        meets_strict_water_width_floor=bool(1000*width.min()>hierarchy['strict_water_width_lower_bound_m']),
        minimum_width_native_yx=points[narrow].tolist(),minimum_width_chainage_km=float(chain[narrow]),
        mean_section_depth_m=percentiles(mean,weights),maximum_section_depth_m=percentiles(centre,weights),
        illustrative_fairways=trials)


def run(out):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',BOX,root=data)
    verify_inputs()
    src = Sources(data)
    atlas = LPGeologyMap.load()
    nav = atlas.controls['navigation']
    cargo = nav['cargo_passing']
    assert nav['authority'] == 'D-111' and nav['both_directions'] and nav['boat_barrier']=='sea_facing_falls'
    power = nav['propulsion_reference']['manufacturer_reference']
    assert round(1000*power['rated_engine_power_kw']/power['nominal_displacement_kg'],2) == power['rated_kw_per_nominal_metric_tonne']
    assert round(1000*power['standard_engine_power_kw']/power['nominal_displacement_kg'],2) == power['standard_kw_per_nominal_metric_tonne']
    for dimension in ('length','beam'):
        assert np.isclose(cargo['maximum_'+dimension+'_ft']*.3048,cargo['maximum_'+dimension+'_m'])
    beams = cargo['minimum_simultaneous_vessels']*cargo['maximum_beam_m']
    diagonal = float(np.hypot(cargo['maximum_length_m'],cargo['maximum_beam_m']))
    passing_width = 2*diagonal+3*cargo['maximum_beam_m']
    south = southern(src,nav,beams,passing_width)
    inputs = read_north(src)
    north = {str(n):northern(*inputs,n,beams,passing_width) for n in (2,5)}
    previous = src.document(dict(path=PREVIOUS,sha256='73aa8ce81a86fabaa500b81f9b467867dd4ed89fff1acfa22d14bfd52d567370'))
    inland = [r for r in previous['northern_native_guides'] if r['inland_itinerary']]
    for summary in north.values():
        assert summary['stations'] == sum(r['stations'] for r in inland)
        np.testing.assert_allclose(summary['guide_depth_m']['minimum'],min(r['shallowest_depth_m'] for r in inland))
    np.testing.assert_allclose(south['illustrative_fairways'][0]['minimum_known_width_at_depth_m'],
        previous['saral_carrand_design_sections']['minimum_clear_width_at_required_depth_m'])
    result = dict(profile=atlas.controls['navigation_profile'], inherited_water_controls=src.hashes, navigation=nav,
        two_beams_without_clearance_m=beams,illustrative_passing_width_m=passing_width,
        illustrative_hull_rotation_diameter_m=diagonal,illustrative_intership_gap_m=cargo['maximum_beam_m'],
        illustrative_each_bank_gap_m=cargo['maximum_beam_m'],saral_carrand=south,northern_by_tangent_half_window=north,
        southern_method='Analytic sections at all signed main-channel stations; water width measured bank to bank. Mean depth is transverse mean. Length weighting uses half the neighboring chainage intervals.',
        northern_method='Inland guides only. At each guide station intersect the normal to the local tangent with the corrected wet native raster. Local metric from the Cëaroi transform. Wet pixel edges bound each section. Means and maxima require both banks and signed northern depth in every crossed cell. Crossings into a named lake may lack channel-bed depth. Window choices of two and five stations per side test guide direction sensitivity.',
        cargo_screen='1.5, 3 and 5 m are sensitivity trials for required water depth. Two beams give a necessary width without clearance. The additional engineering trial fits a disk around each hull rectangle to accommodate any yaw at one section, with one beam between disks and one beam between each outer disk and the bank. Northern widths at depth count contiguous known-depth pixels from the guide. The illustrative margins grant no authored clearance. Turns along the route, continuous shoals, operating flow and speed through the water still require verification.',
        upstream_status='Power-to-weight equivalence is the authored propulsion requirement. Through-water performance requires hull, propulsor, loading and opposing-current data.',
        cargo_passing_verified=False,hydraulic_validation=False,terrain_changed=False)
    (out/'NAVIGATION.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    args,_=parser.parse_known_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        run(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
