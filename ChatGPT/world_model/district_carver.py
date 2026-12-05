"""Identity-bound component route through the installed plains producer.

REUSE CHECK: plains v130 owns generation; district_descriptors owns measurement;
refinement_feedback's writer lock and CheckpointStore own durable publication.
This adapter binds scalar source summaries and controls, not a second runner.
The existing medium chain dispatches it only under an explicit option.
"""
from pathlib import Path
import hashlib
import io
import json
import math
from numbers import Real

import numpy as np
from scipy import ndimage
import cearoi_seeds_v1 as seeds
import l3_plains_stage_v130 as plains

from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .contracts import ContractError, exact_keys
from .district_descriptors import FrameMeasure, summarize_frames, hypsometric_comparison
from .reference_use import validate_use_contract
from .refinement_feedback import _writer_lock
from .safe_io import load_json, resolve_asset, write_new_json, file_identity

METRICS = ('slope_p50_deg','slope_p90_deg','relief_1km_mw_m','structure_hurst')
LEVEL_PLAIN_FORM = 'plains_level_interior_v1'
LEVEL_PLAIN_PROFILE = 'ChatGPT/world_model/profiles/level_plain_registered_ranges_v2.json'
LEVEL_PLAIN_PROFILE_SHA256 = 'b2a0b4c68b676707243840ac13b87d25b26a6eff38dffd7d187744a2bfa1e9bf'
CODE_PATHS = tuple('v3_new_world/modeling/scripts/'+p+'.py' for p in (
    'l3_plains_stage_v130','c1_s12_medium_chain_v64','cearoi_noise_v1','cearoi_seeds_v1',
    'cearoi_erosion_v4','cearoi_erosion_v6')) + tuple('ChatGPT/world_model/'+p+'.py' for p in (
    'district_carver','district_descriptors','reference_use','refinement_feedback',
    'checkpoint','completion','contracts','safe_io'))
CONNECTIVITY_CODE_PATHS = CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v131.py',
    'v3_new_world/modeling/scripts/l3_drainage_integrity_v14.py')
ENDPOINT_CODE_PATHS = CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v132.py',
    'v3_new_world/modeling/scripts/l3_drainage_integrity_v15.py')
FEASIBLE_CODE_PATHS = CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v133.py',
    'v3_new_world/modeling/scripts/l3_drainage_integrity_v15.py')
REPRESENTABLE_CODE_PATHS = CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v134.py',
    'v3_new_world/modeling/scripts/l3_drainage_integrity_v16.py')
LOCAL_CODE_PATHS = CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v135.py',
    'v3_new_world/modeling/scripts/l3_drainage_integrity_v16.py')
PRECISION_CODE_PATHS = CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v136.py',
    'v3_new_world/modeling/scripts/l3_drainage_integrity_v17.py')
METRIC_CODE_PATHS = PRECISION_CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v139.py',
    'v3_new_world/modeling/scripts/l3_plains_stage_v140.py',
    'v3_new_world/modeling/scripts/cearoi_route_v3.py',
    'v3_new_world/modeling/scripts/cearoi_s12_sheet_geom_v3.py',
    'v3_new_world/modeling/scripts/cearoi_metric_v1.py',
    'ChatGPT/world_model/checkpoint_v2.py',
    'ChatGPT/world_model/district_descriptors_v4.py')
REAL_CODE_PATHS = METRIC_CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v141.py',
    'ChatGPT/world_model/district_descriptors_v5.py',
    'ChatGPT/world_model/drainage_contracts.py')
BOUNDED_CODE_PATHS = METRIC_CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v143.py',
    'ChatGPT/world_model/drainage_contracts.py')
REAL_BOUNDED_CODE_PATHS = METRIC_CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v141.py',
    'v3_new_world/modeling/scripts/l3_plains_stage_v144.py',
    'ChatGPT/world_model/district_descriptors_v5.py',
    'ChatGPT/world_model/drainage_contracts.py')

L2_BOUNDED_CODE_PATHS = METRIC_CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v141.py',
    'v3_new_world/modeling/scripts/l3_plains_stage_v145.py',
    'ChatGPT/world_model/drainage_contracts.py')
REAL_L2_BOUNDED_CODE_PATHS = L2_BOUNDED_CODE_PATHS + (
    'ChatGPT/world_model/district_descriptors_v5.py',)
GUIDED_CODE_PATHS = L2_BOUNDED_CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v146.py',)
CEILING_GUIDED_CODE_PATHS = GUIDED_CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v147.py',)
# Network-first component route (author 2026-11-15 D-5, D-8, D-9). No projector, so no drainage_contracts.
NETWORK_FIRST_CODE_PATHS = METRIC_CODE_PATHS + (
    # Preserve the original unnamed route's distinct recipe identity.
    'v3_new_world/modeling/scripts/l3_plains_stage_v148.py',
    'v3_new_world/modeling/scripts/l3_plains_stage_v153.py',
    'ChatGPT/world_model/network_first.py')
# Named plains forms of the same route (author 2026-11-15 D-21, D-22, D-23).
NETWORK_FORM_CODE_PATHS = METRIC_CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v153.py',
    'ChatGPT/world_model/network_first.py')
NATIVE_NETWORK_CODE_PATHS = METRIC_CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v154.py',
    'ChatGPT/world_model/network_first_v2.py',
    'ChatGPT/world_model/pit_drainage.py')
# The floors-follow plains form on the one approved inland scope (author 2026-11-16 D-26).
REAL_NETWORK_FORM_CODE_PATHS = NETWORK_FORM_CODE_PATHS + (
    'v3_new_world/modeling/scripts/l3_plains_stage_v141.py',
    'ChatGPT/world_model/district_descriptors_v5.py')
# The second form lets large channels run on the coarse surface (author 2026-11-16 D-31).
REAL_NETWORK_FORMS = ('plains_feathered_graded_follow_v1', 'plains_feathered_graded_follow_level_v1')
NETWORK_FIELD_DTYPES = {
    **{k:'float32' for k in ('height_m','baseline_m','root_level_m','channel_rise_m','hillslope_travel_m','upper_m','lower_m')},
    **{k:'bool' for k in ('authored_fixed','context_fixed','outlets','measurement_mask','channel','root','hillslope_cells','capped')},
    **{k:'int32' for k in ('receiver','forest_receiver')},
    'drainage_area_m2':'float64',
}

NATIVE_NETWORK_FIELD_DTYPES = dict(NETWORK_FIELD_DTYPES, pit_repair_parent_m='float64',
                                   height_m='float64', lower_m='float64', upper_m='float64')


def network_entry(method):
    """Resolve the same named component method for profile and in-memory dispatch."""
    if method == 'network_first_native':
        import l3_plains_stage_v154 as producer
        return producer.carve_reference_district_network_first_native
    import l3_plains_stage_v153 as producer
    return {'network_first': producer.carve_reference_district_network_first,
            'network_first_form': producer.carve_reference_district_network_first_form}[method]


# Exact retained schema of requested-path construction. No compression ratio
# is used for a real-unit budget. 64 KiB covers NPY/ZIP/ZIP64 member headers
# for these 22 short names and two-dimensional arrays at the inland limit.
BOUNDED_FIELD_DTYPES = {
    **{k:'float32' for k in ('height_m','baseline_m','initial_m','carved_m',
        'feasibility_floor_m','requested_carved_m','initial_lower_m','initial_upper_m','cut_upper_m')},
    **{k:'bool' for k in ('authored_fixed','context_fixed','outlets','measurement_mask')},
    **{k:'int32' for k in ('receiver','witness_receiver','initial_witness_receiver')},
    **{k:'float64' for k in ('conditioning_delta_m','requested_initial_delta_m',
        'initial_bound_adjustment_m','cut_bound_adjustment_m','witness_drop_m','initial_witness_drop_m')},
}


def network_stage_budget(shape):
    """Storage arithmetic for the network-first retained fields; allocates and releases nothing."""
    require(isinstance(shape,(tuple,list)) and len(shape)==2
        and all(type(v) is int and v>=3 for v in shape), 'Registered stage shape required')
    cells=shape[0]*shape[1]
    require(cells<=11864181, 'Retained stage shape exceeds inland scope')
    raw=cells*sum(np.dtype(v).itemsize for v in NETWORK_FIELD_DTYPES.values())
    return dict(raw_stage_bytes=raw,journal_blob_cap_bytes=raw+65536)


def bounded_stage_budget(shape):
    """Storage arithmetic only; this neither allocates terrain nor releases it."""
    require(isinstance(shape,(tuple,list)) and len(shape)==2
        and all(type(v) is int and v>=3 for v in shape), 'Registered stage shape required')
    cells=shape[0]*shape[1]
    require(cells<=11864181, 'Retained stage shape exceeds inland scope')
    raw=cells*sum(np.dtype(v).itemsize for v in BOUNDED_FIELD_DTYPES.values())
    return dict(raw_stage_bytes=raw,journal_blob_cap_bytes=raw+65536)


def require(test,message):
    if not test:
        raise ContractError(message)


def assess_generated_morphology(metrics, ranges, *, complete_support):
    """Judge existing measurements without widening ranges or accepting terrain.

    Invalid reference bounds are a contract error. Missing or unsupported
    measurements hold a computed result so its stages remain available.
    This scalar-only check allocates no terrain-sized arrays.
    """
    def finite_number(value):
        return (isinstance(value, Real) and not isinstance(value, (bool, np.bool_))
                and math.isfinite(value))

    comparisons = {}
    for key in METRICS:
        bounds = ranges.get(key)
        require(isinstance(bounds, (list, tuple)) and len(bounds) == 2
                and all(finite_number(v) for v in bounds) and bounds[0] <= bounds[1],
                'Invalid morphology comparison range: ' + key)
        value = metrics.get(key)
        available = finite_number(value)
        in_range = available and bounds[0] <= value <= bounds[1]
        reason = ('missing_or_nonfinite_measurement' if not available else
                  'incomplete_support' if complete_support is not True else
                  'outside_reference_range' if not in_range else None)
        comparisons[key] = dict(value=float(value) if available else None,
                                bounds=[float(v) for v in bounds],
                                inside=reason is None, reason=reason)
    passed = all(row['inside'] for row in comparisons.values())
    return dict(schema='generated-morphology-gate-v1', passed=passed,
                status='RANGES_MET_UNREVIEWED' if passed else 'HELD_MORPHOLOGY',
                complete_support=complete_support is True, comparisons=comparisons,
                scientific_acceptance=False, novelty_qualified=False)


def condition_targets(report, seed):
    require(report.get('schema')=='qualified-district-descriptor-report-v3'
        and report.get('measurement_use')=='relative_landform_comparison'
        and report.get('all_contributing_cells_eligible') is True
        and report.get('role_boundaries_excluded') is True, 'Qualified descriptor report required')
    examples = sorted((key,row) for key,row in report['sources'].items() if row['core_role'])
    # This helper can mix any nonempty set of use-qualified measurements.
    # Library counts do not qualify a carver; independent comparison and
    # terrain behavior are separate requirements. Registered ranges below
    # retain their specific authored site roster and confidence weights.
    require(bool(examples), 'Use-qualified core measurements required')
    rng=seeds.rng(seed,'district-target-mixture-v1')
    weights=rng.dirichlet(np.ones(len(examples)))
    targets={key:0. for key in METRICS}; draws={}; limits={key:[] for key in METRICS}
    for weight,(name,example) in zip(weights,examples):
        validate_use_contract(example['consumer_contract'])
        values={}
        for key in METRICS:
            row=example['conditioning_ranges'][key]
            bounds=row['observed_range']
            require(row['complete_split_support'] is True and not row['missing_parts']
                and isinstance(bounds,list) and len(bounds)==2 and np.isfinite(bounds).all()
                and bounds[0]<=bounds[1], 'Missing qualified conditioning range: '+name+'/'+key)
            values[key]=float(rng.uniform(*bounds))
            targets[key]+=float(weight)*values[key]
            limits[key].extend(bounds)
        draws[name]=dict(mixture_weight=float(weight),draw=values)
    return targets,dict(examples=draws,source_geometry_consumed=False,
        uncertainty_weighting=False,mixture_method='seeded simplex weights over per-example ranges',
        comparison_ranges={key:[min(v),max(v)] for key,v in limits.items()})


def registered_level_targets(profile):
    """Apply D-113 site confidence to typical scalars, comparing to the full observed ranges."""
    require(profile['schema'] == 'level-plain-registered-ranges-v2'
            and profile['decision_id'] == 'D-113' and profile['district_class'] == 'level_interior_plain',
            'Registered level-interior scalar measurements required')
    sites = profile['examples']
    kinds = [site['source_kind'] for site in sites.values()]
    require(len(sites) == 7 and kinds.count('DTM') == 4 and kinds.count('DSM') == 3,
            'D-113 requires four bare-earth and three tree-screened sites')
    weights = {name: site['weight'] for name, site in sites.items()}
    require(all(weights[name] == (1.0 if site['source_kind'] == 'DTM' else 0.5)
                for name, site in sites.items()), 'Incorrect D-113 site confidence weights')
    total = math.fsum(weights.values())
    observed = profile['typical_values']
    ranges = profile['referee_ranges']
    exact_keys(observed, set(METRICS), 'registered typical level-plain measurements')
    exact_keys(ranges, set(METRICS), 'registered level-plain comparison ranges')
    for key in METRICS:
        weighted = math.fsum(weights[name] * site['measurements'][key] for name, site in sites.items()) / total
        require(math.isclose(weighted, observed[key], rel_tol=1e-12, abs_tol=1e-14)
                and ranges[key][0] <= observed[key] <= ranges[key][1],
                'Typical level-plain target disagrees with its sites or limits: ' + key)
    provenance = dict(decision_id=profile['decision_id'], district_class=profile['district_class'],
                      profile_sha256=LEVEL_PLAIN_PROFILE_SHA256, site_weights=weights,
                      mixture_method='confidence-weighted mean of seven full-frame scalar measurements',
                      source_geometry_consumed=False, comparison_ranges=ranges)
    return dict(observed), provenance


def reaches(receiver, source, target):
    r=np.asarray(receiver).ravel(); seen=set(); c=int(source)
    while c>=0 and c not in seen:
        if c==target: return True
        seen.add(c); c=int(r[c])
    return False


def prepare_metric_control_interface(height_m, halo_height_m, frame, authored_fixed,
                                     *, context_width_m, halo_radius=1):
    """Prepare numerical edit/context masks and witnessed boundary crossings.

    This consumes unchanged controls, never invokes initialization or carving.
    Two external cells give complete D8 stencils for first-ring incoming cells.
    The historical one-cell mode is a clipped-inflow diagnostic only. These
    edges are numerical interfaces, not authored rivers or sea-level outlets.
    Missing production stages remain explicit blockers in the returned record.
    """
    import l3_plains_stage_v138 as metric_plains
    import cearoi_route_v3 as route
    from numba import njit
    z, halo, authored = map(np.asarray, (height_m, halo_height_m, authored_fixed))
    require(z.ndim == 2 and z.dtype == np.float32 and np.isfinite(z).all()
        and min(z.shape) >= 3 and z.size <= 13_000_000, 'Bounded finite control support required')
    require(type(halo_radius) is int and halo_radius in (1,2),'One- or two-cell witness radius required')
    k=halo_radius;inner=(slice(k,-k),slice(k,-k))
    require(halo.shape == (z.shape[0]+2*k, z.shape[1]+2*k) and halo.dtype == np.float32
        and np.isfinite(halo).all() and np.array_equal(halo[inner], z),
        'Exact '+('one-cell' if k==1 else 'two-cell')+' external height witness required')
    require(authored.shape == z.shape and authored.dtype == bool, 'Registered authored mask required')
    require(type(context_width_m) in (int, float) and np.isfinite(context_width_m)
        and context_width_m >= 50, 'Explicit physical context collar required')
    geometry, metric = metric_plains.district_latlon_geometry(frame, z.shape)
    boundary = np.zeros(z.shape, bool); boundary[[0, -1], :] = True; boundary[:, [0, -1]] = True
    distance = metric_plains.district_boundary_distance(frame)
    context = distance < context_width_m
    editable = ~(context | authored)
    dependencies=ndimage.binary_dilation(boundary,structure=np.ones((3,3),bool))
    dependency_closed=bool(np.all((context|authored)[dependencies]))
    require(editable.any(), 'Context collar leaves no editable support')
    ext = dict(frame, H=frame['H']+2*k, W=frame['W']+2*k,
               lat_n=frame['lat_n']+k*frame['dlat_deg'], lon_w=frame['lon_w']-k*frame['dlon_deg'])
    # The external witness may be just over the production maximum at its
    # northern ghost row. It is checking context, not producing coarse cells.
    import cearoi_s12_sheet_geom_v3 as sheet_geometry
    hg = sheet_geometry.sheet_geom('lp', frame=ext)
    hm = hg.geom_grid(np.arange(ext['H']), np.array([0.]))
    vectors = [np.ascontiguousarray(np.broadcast_to(hm[k], halo.shape), np.float32).ravel()
               for k in ('gyy', 'gxy', 'gyx', 'gxx')]
    rec, lengths = plains.E5.steepest_receivers(halo.astype(float).ravel(), np.zeros(halo.size, bool),
        *vectors, *halo.shape, False)
    hr = rec.reshape(halo.shape); inside = hr[inner]
    ty, tx = np.divmod(np.maximum(inside, 0), halo.shape[1])
    outside = (inside >= 0) & ((ty < k) | (tx < k) | (ty >= halo.shape[0]-k) | (tx >= halo.shape[1]-k))
    require(not np.any(outside & ~boundary), 'Nonlocal boundary crossing')
    ports = outside
    require(ports.any(), 'No witnessed outflow port')
    internal = np.where((inside >= 0) & ~outside, (ty-k)*z.shape[1]+tx-k, -1).astype(np.int32)
    order, acyclic = njit(cache=False)(route.kahn_order.py_func)(internal.ravel(), np.ones(z.size, bool))
    require(acyclic, 'Control routing cycle')
    roots = njit(cache=False)(route.destinations.py_func)(order, internal.ravel(), ports.ravel())
    root_ports = (roots >= 0) & ports.ravel()[np.maximum(roots, 0)]
    exterior = np.zeros(halo.shape, bool)
    exterior[k-1:k+z.shape[0]+1,k-1:k+z.shape[1]+1]=True;exterior[inner]=False
    ey, ex = np.nonzero(exterior); eid = ey*halo.shape[1]+ex; target = rec[eid]
    iy, ix = np.divmod(np.maximum(target, 0), halo.shape[1])
    incoming = (target >= 0) & (iy >= k) & (iy < halo.shape[0]-k) & (ix >= k) & (ix < halo.shape[1]-k)
    py, px = np.nonzero(ports); dest = inside[ports]
    dy, dx = np.divmod(dest, halo.shape[1])
    exits = np.column_stack((py, px, dy-k, dx-k)).astype(np.int32)
    entries = np.column_stack((ey[incoming]-k, ex[incoming]-k, iy[incoming]-k, ix[incoming]-k)).astype(np.int32)
    exit_drop = z[ports].astype(float)-halo[dy, dx]
    require(np.all(exit_drop > 0), 'Outgoing interface must descend')
    masks = dict(authored_fixed=authored.copy(), context_fixed=context, editable_proposal=editable,
                 outlets=ports, outgoing_yxyx=exits, incoming_yxyx=entries,
                 outgoing_drop_m=exit_drop, outgoing_length_m=lengths.reshape(halo.shape)[inner][ports])
    report = dict(schema='metric-control-interface-v2', metric_frame=frame, cells=z.size,
        halo_radius_cells=k,incoming_stencil_complete=k==2,
        boundary_receiver_dependencies_fixed=dependency_closed,
        raw_interior_reachability_complete=bool(root_ports.all()),
        context_width_m=float(context_width_m), editable_cells=int(editable.sum()),
        editable_area_km2=float(metric['area_km2'][editable].sum()),
        context_cells=int(context.sum()), authored_fixed_cells=int(authored.sum()),
        outgoing_edges=len(exits), incoming_edges=len(entries),
        raw_unaccounted_terminals=int(((internal < 0) & ~ports).sum()),
        raw_cells_reaching_witnessed_ports=int(root_ports.sum()),
        raw_interface_complete=bool(root_ports.all()) and k==2 and dependency_closed,
        context_is_authored_boundary=False, ports_are_authored_outlets=False,
        receiver_is_authored_course=False, complete_receiving_shore_bound=False,
        real_unit_generated=False, execution_ready=False,
        blockers=['Metric component is verified only on bounded manufactured fixtures; no real-unit executable profile',
            'Complete real-carver memory/time bound and scale authorization are not established',
            'The halo witnesses local continuation only, not complete fine receiving banks or sea access',
            'Final authored-control coverage and proposed edit/context profile remain to be qualified'])
    if k==1:report['blockers'].append('Incoming edges have clipped outward stencils; two-cell witness required')
    if not dependency_closed:report['blockers'].append('Editable cells can alter boundary receiver decisions')
    return masks, report


def validate_real_authority(profile,root):
    """Bind the one approved inland scope before any generation/output writes."""
    p=profile;root=Path(root)
    exact_keys(p['authority'],{'request','approval'},'real authority')
    def checked(item):
        exact_keys(item,{'path','sha256'},'authority identity')
        path=resolve_asset(root,item['path'])
        require(file_identity(path)['sha256']==item['sha256'],'Changed authority/input identity')
        return path
    request=load_json(checked(p['authority']['request']));approval=load_json(checked(p['authority']['approval']))
    bounded=p.get('schema')=='district-carver-real-unit-v2'
    network_real=p.get('schema')=='district-carver-real-unit-v3'
    require(not network_real or (p.get('connectivity',{}).get('method')=='network_first_form'
        and p['connectivity'].get('form') in REAL_NETWORK_FORMS),'Real-unit v3 carries only the floors-follow plains forms')
    require(request.get('schema')==('network-form-full-run-proposal-v1' if network_real else 'bounded-full-run-proposal-v2' if bounded else 'bounded-full-run-proposal-v1')
        and approval.get('schema')=='inland-50m-author-approval-v1'
        and approval.get('execution_authorized') is True
        and approval.get('request')==p['authority']['request']
        and approval.get('added_terrain_attempts')==1,'Explicit one-attempt author authority required')
    require(p['world_id']=='cearoi' and p['control_role']=='qualified_real_unit_controls'
        and p['metric_frame']==request['metric_frame'] and p['required_connections']==[],
        'Real-unit frame, control role and numerical interfaces required')
    for name in ('seed','context_taper_m','connectivity'):
        require(p[name]==request['recipe'][name],'Changed approved recipe: '+name)
    require(p['inputs']['measurements']==request['scalar_measurements']
        and p['inputs']['verification']==request['measurement_verification'],'Changed approved reference measurements')
    interface=load_json(checked(request['profile']));verifier=load_json(checked(request['interface_verification']))
    checked(request['controls'])
    require(interface['metric_frame']==p['metric_frame'] and interface['raw_interface_complete'] is True
        and interface['boundary_receiver_dependencies_fixed'] is True
        and verifier['passed'] is True and verifier['profile_sha256']==request['profile']['sha256']
        and verifier['controls_sha256']==request['controls']['sha256'],'Complete verified real interfaces required')
    checked(interface['inputs']['support'])
    scope=dict(metric_frame=p['metric_frame'],main_shape=[p['metric_frame']['H'],p['metric_frame']['W']],chart_shape=request['chart_shape'])
    budget=(network_stage_budget(scope['main_shape']) if network_real else bounded_stage_budget(scope['main_shape']) if bounded else
        dict(journal_blob_cap_bytes=1024**3,raw_stage_bytes=68*request['main_cells']))
    require(all(type(request[k]) is int and request[k]==v for k,v in budget.items()),
        'Bounded retained-stage publication required')
    import l3_plains_stage_v141 as real_plains
    limits=real_plains.district_execution_limits(scope['main_shape'],p['metric_frame'],scope)
    require(limits==(request['main_cells'],request['chart_cells']),'Execution scope differs from approved plan')
    # Default and legacy real routes remain held. Only the explicitly approved
    # requested-path scope can exceed the component ceiling; a new hash alone
    # is not a release. The owned launcher enforces fresh complete local tests.
    component_limits=real_plains.district_execution_limits(scope['main_shape'],p['metric_frame'],None)
    if limits[0]>component_limits[0] or limits[1]>component_limits[1]:
        release=request.get('requested_guard_amendment')
        require((bounded or network_real) and isinstance(release,dict) and approval.get('scope_release')==release
            and approval.get('full_suite_required_before_constructor') is True,
            'Full-size construction held without explicit requested-path scope release')
        flags={'real_unit_v3_network_form_only' if network_real else 'real_unit_v2_only','exact_author_approved_request_required',
            'legacy_real_unit_v1_stays_held','full_lp_production_stays_held'}
        counts=dict(main_cells=limits[0],chart_cells=limits[1],
            unchanged_default_component_max_cells=component_limits[0],
            unchanged_default_chart_max_cells=component_limits[1])
        exact_keys(release,flags|set(counts),'scope release')
        require(all(release[k] is True for k in flags) and all(
            type(release[k]) is int and release[k]==v for k,v in counts.items()),
            'Invalid requested-path scope release bounds')
        require(p['inputs']['terrain']==request.get('terrain')
            and interface['inputs']['support']==request.get('support'),
            'Changed approved real terrain/support identity')
        checked(request['terrain']);checked(request['support'])
    return request,interface,scope


def validate_real_arrays(arrays,root,request,interface):
    """Exact baseline/mask custody; empty optional fields are not invented controls."""
    with np.load(resolve_asset(root,interface['inputs']['support']['path']),allow_pickle=False) as source:
        require(np.array_equal(arrays['height_m'],source['baseline_m']),'Changed registered baseline')
    with np.load(resolve_asset(root,request['controls']['path']),allow_pickle=False) as source:
        for key in ('authored_fixed','context_fixed','outlets'):
            require(np.array_equal(arrays[key],source[key]),'Changed registered control mask: '+key)


def execute(profile_path, root, out, *, resume=False, on_phase=None):
    root,out=Path(root).resolve(),Path(out).resolve()
    p=load_json(profile_path)
    if p.get('schema') == 'district-carver-lp-seaward-plain-v1':
        from .lp_seaward_plain import execute_seaward
        return execute_seaward(p, root, out, resume=resume, on_phase=on_phase)
    if p.get('schema') == 'district-carver-lp-isthmus-valley-v1':
        from .lp_isthmus_valley import execute_isthmus
        return execute_isthmus(p, root, out, resume=resume, on_phase=on_phase)
    if p.get('schema') == 'district-carver-lp-rough-valley-v1':
        from .lp_rough_valley import execute_rough_valley
        return execute_rough_valley(p, root, out, resume=resume, on_phase=on_phase)
    if p.get('schema') == 'district-carver-lp-basin-corridor-v1':
        from .lp_basin_corridor import execute_corridor
        return execute_corridor(p, root, out, resume=resume, on_phase=on_phase)
    if p.get('schema') == 'district-carver-lp-river-course-v1':
        from .lp_river_meanders import execute_course
        return execute_course(p, root, out, resume=resume, on_phase=on_phase)
    if p.get('schema') == 'district-carver-lake-divergence-v1':
        from .lake_divergence import execute_divergence
        return execute_divergence(p, root, out, resume=resume, on_phase=on_phase)
    if p.get('schema') == 'district-carver-lp-waterway-v1':
        from .lp_waterway import execute_waterway
        return execute_waterway(p, root, out, resume=resume, on_phase=on_phase)
    if p.get('schema') == 'district-carver-lp-bindings-v1':
        from .lp_district_window import execute_binding
        return execute_binding(p, root, out, resume=resume, on_phase=on_phase)
    real_bounded=p.get('schema')=='district-carver-real-unit-v2'
    real_network=p.get('schema')=='district-carver-real-unit-v3'
    real_route=real_bounded or real_network or p.get('schema')=='district-carver-real-unit-v1'
    ceiling_guided=p.get('connectivity',{}).get('method')=='ceiling_guided_witness'
    guided=ceiling_guided or p.get('connectivity',{}).get('method')=='request_guided_witness'
    require(not guided or (not real_route and p.get('schema')=='district-carver-component-v3'),
        'Request-guided construction remains manufactured-component only')
    native_network=p.get('connectivity',{}).get('method')=='network_first_native'
    require(not native_network or p.get('schema')=='district-carver-component-v3',
            'Native repair requires the bounded component schema')
    network_form=native_network or p.get('connectivity',{}).get('method')=='network_first_form'
    network=network_form or p.get('connectivity',{}).get('method')=='network_first'
    require(not network or (real_network and network_form) or (not real_route and p.get('schema')=='district-carver-component-v3'),
        'Network-first construction is manufactured-component only, except the named form on real-unit v3')
    require(not real_network or network_form,'Real-unit v3 requires the named network-first form')
    l2=p.get('connectivity',{}).get('method')=='bounded_l2_witness'
    bounded=(real_bounded or p.get('schema')=='district-carver-component-v3') and p.get('connectivity',{}).get('method') in ('bounded_witness','bounded_l2_witness','request_guided_witness','ceiling_guided_witness')
    metric_route=real_route or p.get('schema')=='district-carver-component-v3'
    repaired=metric_route or p.get('schema')=='district-carver-component-v2'
    keys={'schema','generation_id','world_id','inputs','code','spacing_m','height_datum',
        'control_role','seed','context_taper_m','required_connections'}
    exact_keys(p,keys|({'connectivity'} if repaired else set())|({'metric_frame'} if metric_route else set())|({'authority'} if real_route else set()),'carver profile')
    require(p['schema'] in ('district-carver-component-v1','district-carver-component-v2','district-carver-component-v3','district-carver-real-unit-v1','district-carver-real-unit-v2','district-carver-real-unit-v3'),'Carver profile schema')
    require(not real_bounded or bounded,'Real-unit v2 requires requested-path construction')
    if repaired:
        exact_keys(p['connectivity'],{'method','raise_relief_factor','max_lower_m','form'} if network_form else {'method','raise_relief_factor','max_lower_m'} if network else {'method','max_initial_adjustment_m','max_cut_m','minimum_grade'} if bounded else {'method','max_cut_m','max_breach_m','minimum_grade','valley_slope_deg'},'connectivity')
        require(p['connectivity']['method'] in ('bounded_breach','endpoint_graded_breach','feasible_endpoint_breach','feasible_representable_breach','local_feasible_breach','retained_precision_breach','bounded_witness','bounded_l2_witness','request_guided_witness','ceiling_guided_witness','network_first','network_first_form','network_first_native'),'Explicit bounded connectivity method required')
        require(p['connectivity']['method'] not in ('bounded_witness','bounded_l2_witness','request_guided_witness','ceiling_guided_witness') or bounded,'Bounded construction requires an explicit supported route')
    if metric_route:
        require(p['connectivity']['method']=='retained_precision_breach' or bounded or network,'Metric route requires retained-precision repair or bounded component construction')
    endpoint=repaired and p['connectivity']['method']=='endpoint_graded_breach'
    representable=repaired and p['connectivity']['method']=='feasible_representable_breach'
    precision=repaired and p['connectivity']['method']=='retained_precision_breach'
    local=repaired and p['connectivity']['method'] in ('local_feasible_breach','retained_precision_breach')
    feasible=repaired and p['connectivity']['method'] in ('feasible_endpoint_breach','feasible_representable_breach','local_feasible_breach','retained_precision_breach','bounded_witness','bounded_l2_witness','request_guided_witness','ceiling_guided_witness')
    require(p['control_role'] in ('manufactured_component_fixture','qualified_real_unit_controls'),
        'Explicit control authority required')
    # Real-unit entry stays closed until its course/receiving/domain contract is bound.
    scope=None
    if real_route:
        request,interface,scope=validate_real_authority(p,root)
    else:
        require(p['control_role']=='manufactured_component_fixture',
            'Real-unit course, receiving continuation and edit-domain binding remain open')
    require(type(p['seed']) is int and p['height_datum'],'Explicit seed and datum required')
    require(set(p['code'])==set(NATIVE_NETWORK_CODE_PATHS if native_network else REAL_NETWORK_FORM_CODE_PATHS if real_network else NETWORK_FORM_CODE_PATHS if network_form else NETWORK_FIRST_CODE_PATHS if network else CEILING_GUIDED_CODE_PATHS if ceiling_guided else GUIDED_CODE_PATHS if guided else REAL_L2_BOUNDED_CODE_PATHS if real_bounded and l2 else L2_BOUNDED_CODE_PATHS if bounded and l2 else REAL_BOUNDED_CODE_PATHS if real_bounded else BOUNDED_CODE_PATHS if bounded else REAL_CODE_PATHS if real_route else METRIC_CODE_PATHS if metric_route else PRECISION_CODE_PATHS if precision else LOCAL_CODE_PATHS if local else REPRESENTABLE_CODE_PATHS if representable else FEASIBLE_CODE_PATHS if feasible else ENDPOINT_CODE_PATHS if endpoint else CONNECTIVITY_CODE_PATHS if repaired else CODE_PATHS),'Complete component code bindings required')
    sha=lambda f:file_identity(f)['sha256']
    for rel,expected in p['code'].items():
        require(sha(resolve_asset(root,rel))==expected,'Changed component code: '+rel)
    level_plain = network_form and p['connectivity']['form'] == LEVEL_PLAIN_FORM
    if level_plain:
        exact_keys(p['inputs'], {'terrain', 'level_plain'}, 'level-plain inputs')
        required_profile = dict(path=LEVEL_PLAIN_PROFILE, sha256=LEVEL_PLAIN_PROFILE_SHA256)
        require(p['inputs']['level_plain'] == required_profile, 'D-113 registered scalar profile identity required')
    else:
        exact_keys(p['inputs'], {'terrain', 'measurements', 'verification'}, 'carver inputs')
    paths={}
    for name,item in p['inputs'].items():
        exact_keys(item,{'path','sha256'},'input identity')
        f=resolve_asset(root,item['path'])
        require(not f.is_relative_to(out) and sha(f)==item['sha256'],'Input identity/ownership mismatch')
        paths[name]=f
    if level_plain:
        registered = load_json(paths['level_plain'])
        for item in registered['lineage'].values():
            dependency = resolve_asset(root, item['path'])
            require(not dependency.is_relative_to(out) and sha(dependency) == item['sha256'],
                    'Changed level-plain reference dependency: ' + item['path'])
        targets, mixture = registered_level_targets(registered)
    else:
        measurements=load_json(paths['measurements']); verifier=load_json(paths['verification'])
        require(verifier.get('passed') is True and verifier.get('report_sha256')==sha(paths['measurements']),
            'Independently verified measurement identity required')
        for item in measurements['code']+[measurements['manifest'],measurements['profile']]:
            require(sha(resolve_asset(root,item['path']))==item['sha256'],'Changed reference dependency')
        targets,mixture=condition_targets(measurements,p['seed'])
    with np.load(paths['terrain'],allow_pickle=False) as f:
        terrain_keys={'height_m','authored_fixed','context_fixed','outlets'}
        if native_network:
            terrain_keys.add('pit_repair_parent_m')
        require(set(f.files)==terrain_keys,'Terrain fields')
        arrays={key:f[key] for key in f.files}
    z=arrays['height_m']; fixed=arrays['authored_fixed']|arrays['context_fixed']
    if real_route:validate_real_arrays(arrays,root,request,interface)
    if metric_route:
        if native_network:import l3_plains_stage_v154 as metric_plains
        elif network:import l3_plains_stage_v153 as metric_plains
        elif ceiling_guided:import l3_plains_stage_v147 as metric_plains
        elif guided:import l3_plains_stage_v146 as metric_plains
        elif bounded and l2:import l3_plains_stage_v145 as metric_plains
        elif real_bounded:import l3_plains_stage_v144 as metric_plains
        elif bounded:import l3_plains_stage_v143 as metric_plains
        elif real_route:import l3_plains_stage_v141 as metric_plains
        else:import l3_plains_stage_v140 as metric_plains
        metric_plains.district_latlon_geometry(p['metric_frame'],z.shape)
        require(type(p['spacing_m']) in (int,float) and np.isfinite(p['spacing_m']) and 0<p['spacing_m']<=50,
            'Nominal output spacing must remain at most 50 m; physical frame controls calculations')
    connections=p['required_connections']
    require(isinstance(connections,list) and all(isinstance(pair,list) and len(pair)==2
        and all(type(i) is int and 0<=i<z.size for i in pair) for pair in connections),'Connection identities')
    signature=hashlib.sha256(canonical_bytes(p)).hexdigest()
    out.mkdir(parents=True,exist_ok=True)
    with _writer_lock(out/'carver.lock'):
        if metric_route:
            from .checkpoint_v2 import FileCheckpointStore
        store=(FileCheckpointStore if metric_route else CheckpointStore)(out/'journal',signature,max_blob_bytes=(request['journal_blob_cap_bytes'] if real_route else 64*1024**2),max_entries=1)
        saved=store.recover()
        if saved:
            require(resume,'Existing generation requires explicit resume')
            return saved[0]['state']
        if real_route:
            from .lp_terrain_bindings import legacy_frame_layers
            mapped = legacy_frame_layers(p['metric_frame'],root)
            require(not mapped, 'Legacy plains pilot cannot generate on ruled LP ground; '
                    'use the LP terrain binding request: ' + ', '.join(mapped))
        require(not (out/'REPAIR_REFUSAL.json').exists() and not (out/'REFUSED_STAGES.npz').exists(),
            'Refused generation is retained; a new reviewed recipe and output are required')
        require(resume or not list((out/'journal').iterdir()),'Interrupted publication requires explicit resume')
        constructor=plains.carve_reference_district
        if feasible:
            if metric_route:
                connected=metric_plains
            elif precision:
                import l3_plains_stage_v136 as connected
            elif local:
                import l3_plains_stage_v135 as connected
            elif representable:
                import l3_plains_stage_v134 as connected
            else:
                import l3_plains_stage_v133 as connected
            constructor=connected.carve_reference_district_feasible
        if network:constructor=network_entry(p['connectivity']['method'])
        result,stages,generation=constructor(z,arrays['authored_fixed'],
            arrays['context_fixed'],arrays['outlets'],targets,spacing_m=p['spacing_m'],seed=p['seed'],
            taper_m=p['context_taper_m'],enabled=True,
            **({'pit_repair_parent_m':arrays['pit_repair_parent_m']} if native_network else {}),
            **({'metric_frame':p['metric_frame']} if metric_route else {}),
            **({'construction':{k:v for k,v in p['connectivity'].items() if k!='method'}} if bounded or network else {}),
            **({'execution_scope':scope} if real_route else {}))
        if real_route and not bounded and not network:
            from .drainage_contracts import repair_preflight
            preflight=repair_preflight(z,stages,fixed,arrays['outlets'],
                max_cut_m=p['connectivity']['max_cut_m'])
            # Refuse the diagnosed impossible repair before its repeated flood
            # passes. Retain the constructed stages for diagnosis, never as a
            # successful checkpoint or an automatically reusable terrain seed.
            if not preflight['passed']:
                with (out/'REFUSED_STAGES.npz').open('xb') as payload:
                    np.savez(payload,height_m=result,baseline_m=z,**{k:v for k,v in arrays.items() if k!='height_m'},**stages)
                refusal=dict(preflight,signature=signature,generation=generation,
                    retained_stages=dict(path='REFUSED_STAGES.npz',**file_identity(out/'REFUSED_STAGES.npz')))
                write_new_json(out/'REPAIR_REFUSAL.json',refusal)
                raise ContractError('Cut-only preflight failed; retained stages and diagnosis require a new reviewed recipe')
        if repaired and not bounded and not network:
            if feasible:
                if metric_route:
                    connected=metric_plains
                elif precision:
                    import l3_plains_stage_v136 as connected
                elif local:
                    import l3_plains_stage_v135 as connected
                elif representable:
                    import l3_plains_stage_v134 as connected
                else:
                    import l3_plains_stage_v133 as connected
            elif endpoint:
                import l3_plains_stage_v132 as connected
            else:
                import l3_plains_stage_v131 as connected
            legacy=result.copy();legacy_generation=generation
            result,repair_stages,repair=connected.repair_district_connectivity(stages['carved_m'],fixed,
                arrays['outlets'],spacing_m=p['spacing_m'],enabled=True,
                **({'floor_m':stages['feasibility_floor_m']} if feasible else {}),
                **({'metric_frame':p['metric_frame']} if metric_route else {}),
                **({'execution_scope':scope} if real_route else {}),
                **{key:value for key,value in p['connectivity'].items() if key!='method'})
            stages.update(repair_stages);stages['legacy_filled_m']=legacy
            generation=dict(legacy_generation,method=repair['method'],legacy_conditioning=legacy_generation,
                connectivity_repair=repair,conditioning_applied=True,conditioning_fixed_conflicts=0,
                conditioning_cells=repair['changed_cells'],maximum_conditioning_raise_m=repair['maximum_raise_m'],
                conditioning_volume_m3=-repair['cut_volume_m3'],raw_interior_terminals=repair['raw_interior_terminals'],
                raw_edges_downhill=repair['raw_edges_downhill'],component_drainage_pass=repair['component_drainage_pass'])
        checks=[dict(source=a,target=b,reaches=reaches(stages['receiver'],a,b)) for a,b in connections]
        measure_mask=((metric_plains.district_control_distance(arrays['authored_fixed'],arrays['context_fixed'],p['metric_frame'])
            if metric_route else ndimage.distance_transform_edt(~fixed)*p['spacing_m'])>=p['context_taper_m'])
        require(measure_mask.any(),'Empty interior measurement support')
        transform=[p['spacing_m'],0,0,0,-p['spacing_m'],0]
        if metric_route:
            if real_route:from .district_descriptors_v5 import generated_metric_summary
            else:from .district_descriptors_v4 import generated_metric_summary
            physical_measures={name:generated_metric_summary(field,measure_mask,p['metric_frame'],**({'execution_scope':scope} if real_route else {}))
                for name,field in ((('final',result),) if network else (('initial',stages['initial_m']),('carved',stages['carved_m']),('final',result)))}
            phases={key:value['metrics'] for key,value in physical_measures.items()}
        else:
            phases={name:summarize_frames([fm],[fm.mask]) for name,field in (
                ('initial',stages['initial_m']),('carved',stages['carved_m']),('final',result))
                for fm in [FrameMeasure(field,measure_mask,transform,spacing=p['spacing_m'])]}
        morphology=assess_generated_morphology(phases['final'],mixture['comparison_ranges'],
            complete_support=(physical_measures['final'].get('complete_contributor_support') is True
                              if metric_route else True))
        comparisons=morphology['comparisons']
        diagnostic_pass=generation['component_drainage_pass'] and all(c['reaches'] for c in checks)
        state=dict(schema='district-carver-component-result-v1',profile=p,signature=signature,
            status=('COMPUTED_FAILED_DIAGNOSTICS' if not diagnostic_pass else
                    'COMPUTED_HELD_MORPHOLOGY' if not morphology['passed'] else 'COMPUTED_UNREVIEWED'),
            generation=generation,mixture=mixture,measurements=phases,reference_comparisons=comparisons,
            prescribed_connections=checks,prescribed_connections_pass=all(c['reaches'] for c in checks),
            all_reference_ranges_met=morphology['passed'],morphology_gate=morphology,
            real_unit_generated=real_route,scientific_acceptance=False,novelty_qualified=False,
            source_array_inputs_to_generator=False,full_dependency_closure=False)
        if metric_route:
            state['physical_measurement_support']=physical_measures
        if network_form:
            # Report-only companion: never feeds targets, status, or terrain.
            # Preserve the full measurement population; application-specific
            # plain/high-block subsets belong to the saved-result review.
            _, geometry = metric_plains.district_latlon_geometry(p['metric_frame'], result.shape)
            dy = float(np.hypot(geometry['gyy'][0, 0], geometry['gxy'][0, 0]))*1000.
            dx = np.hypot(geometry['gyx'][:, 0], geometry['gxx'][:, 0])*1000.
            state['shape_comparison'] = hypsometric_comparison(result, measure_mask, (dy, dx),
                role='generated_measurement_support')
        if real_route:
            if not bounded and not network:state['repair_preflight']=preflight
            state['real_unit_scope']=dict(execution_scope=scope,local_interfaces_preserved_by_fixed_collar=True,
                complete_sea_connection=False,unavailable_author_fields=interface['unavailable_author_fields'],
                global_hydrology_climate_feedback_complete=False)
        if metric_route:
            import os,tempfile
            fields=dict(height_m=result,baseline_m=z,**{k:v for k,v in arrays.items() if k!='height_m'},
                measurement_mask=measure_mask,**stages)
            if bounded:
                require(set(fields)==set(BOUNDED_FIELD_DTYPES) and all(
                    field.shape==z.shape and field.dtype==np.dtype(BOUNDED_FIELD_DTYPES[key])
                    for key,field in fields.items()), 'Requested-path retained field schema differs from budget')
                require(sum(field.nbytes for field in fields.values())==bounded_stage_budget(list(z.shape))['raw_stage_bytes'],
                    'Requested-path retained field bytes differ from budget')
            if network:
                schema=NATIVE_NETWORK_FIELD_DTYPES if native_network else NETWORK_FIELD_DTYPES
                require(set(fields)==set(schema) and all(
                    field.shape==z.shape and field.dtype==np.dtype(schema[key])
                    for key,field in fields.items()), 'Network-first retained field schema differs from registration')
            staging=store.root/'staging';staging.mkdir(exist_ok=True)
            fd,name=tempfile.mkstemp(prefix='terrain-',suffix='.npz',dir=staging)
            with os.fdopen(fd,'wb') as payload:
                (np.savez if real_route else np.savez_compressed)(payload,**fields)
                payload.flush();os.fsync(payload.fileno())
            store.commit_file(Path(name),state,on_phase=on_phase)
        else:
            payload=io.BytesIO()
            np.savez_compressed(payload,height_m=result,baseline_m=z,**{k:v for k,v in arrays.items() if k!='height_m'},
                measurement_mask=measure_mask,**stages)
            store.commit(payload.getvalue(),state,on_phase=on_phase)
        # Readable sidecar is convenience; the checkpoint is authoritative.
        write_new_json(out/'REPORT.json',state)
        return state
