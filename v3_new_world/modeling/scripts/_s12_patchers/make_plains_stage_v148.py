"""Add the opt-in network-first component route; every v147 function is left byte-identical.

Author 2026-11-15: D-5 (Claude primary code writer, fix and repair), D-8 (authored river level
holds, relief is built upward from it), D-9 (raise limit twice the 1 km relief target).
The new function is appended; nothing existing calls it. Record:
ChatGPT/world_model/NETWORK_FIRST_CONSTRUCTOR_2026-11-15.md.
"""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
raw=(R/'l3_plains_stage_v147.py').read_bytes()
assert raw.endswith(b'\n') and b'\r' not in raw and b'carve_reference_district_network_first' not in raw
added=b'''

def carve_reference_district_network_first(base_m, authored_fixed=None, context_fixed=None,
                            outlets=None, targets=None, *, spacing_m=50., seed=0,
                            taper_m=1000., enabled=False, metric_frame=None, execution_scope=None, construction=None):
    """Network-first bounded component (v148), not scientific terrain acceptance.

    REUSE CHECK: world_model.network_first.construct owns the construction. This wrapper reuses the
    registered noise, control distance, metric geometry, execution limits and raw steepest-descent
    check of carve_reference_district_feasible. No projector is called and no error reference exists.
    ALL districts still require 7-15 qualified varied Earth landscapes and before/after morphology,
    topology and novelty review. Inputs are scalar targets, never Earth patches.
    Author 2026-11-15 D-8: authored water levels hold and relief is built upward from them.
    D-9: the raise limit is raise_relief_factor times the 1 km relief target (2 as approved) and the
    channel layout is designed for the relief target itself.
    KNOWN LIMIT: channel levels are inherited from fixed roots, so the coarse base must be near
    level across the component. A base with real fall across it is refused by the registered limits.
    """
    base = np.asarray(base_m)
    if not enabled:
        return base.copy(), {}, dict(enabled=False, terrain_changed=False)
    if metric_frame is None:
        raise ValueError('Network-first construction requires a registered metric frame')
    if base.ndim != 2 or base.dtype != np.float32 or not np.isfinite(base).all() or base.size > district_execution_limits(base.shape,metric_frame,execution_scope)[0] or min(base.shape) < 41:
        raise ValueError('Finite bounded float32 terrain with 1 km support required')
    if (not isinstance(construction, dict) or set(construction) != {'raise_relief_factor', 'max_lower_m'}
            or any(type(v) not in (int, float) or not np.isfinite(v) or v <= 0 for v in construction.values())
            or construction['raise_relief_factor'] < 1):
        raise ValueError('Explicit network-first construction required')
    metric_geometry, metric = district_latlon_geometry(metric_frame, base.shape)
    spacing_m=float(min(np.min(np.hypot(metric['gyy'],metric['gxy'])),np.min(np.hypot(metric['gyx'],metric['gxx']))))*1000.
    if type(seed) is not int or not np.isfinite(taper_m) or taper_m < spacing_m:
        raise ValueError('Explicit seed and physical context taper required')
    masks = [np.asarray(a) for a in (authored_fixed, context_fixed, outlets)]
    if any(m.shape != base.shape or m.dtype != bool for m in masks):
        raise ValueError('Registered boolean control masks required')
    authored, context, receiving = masks
    fixed = authored | context
    boundary = np.zeros(base.shape, bool); boundary[[0,-1],:] = True; boundary[:,[0,-1]] = True
    if not receiving.any() or not fixed[receiving].all() or (receiving & ~boundary).any() or not fixed[boundary].all():
        raise ValueError('Explicit fixed context boundary and receiving outlets required')
    keys = {'slope_p50_deg','slope_p90_deg','relief_1km_mw_m','structure_hurst'}
    if not isinstance(targets,dict) or set(targets) != keys or any(type(v) not in (int,float) or not np.isfinite(v) for v in targets.values()):
        raise ValueError('Only finite scalar conditioning targets accepted')
    if not (0 < targets['slope_p50_deg'] <= targets['slope_p90_deg'] < 90 and targets['relief_1km_mw_m'] > 0 and 0 < targets['structure_hurst'] < 1):
        raise ValueError('Unsupported slope, relief or roughness target')
    if fixed.all():
        raise ValueError('No editable component support')
    from world_model import network_first
    noise, noise_geometry = district_metric_noise(metric_frame, seed, targets['structure_hurst'],execution_scope=execution_scope)
    distance = district_control_distance(authored,context,metric_frame)
    design = float(targets['relief_1km_mw_m'])
    limit = float(construction['raise_relief_factor'])*design
    # A cell in both masks is fixed either way; the constructor wants the two roles disjoint.
    result, built, constructor = network_first.construct(base, authored & ~context, context, receiving, metric, noise, distance,
        targets=targets, max_raise_m=limit, max_lower_m=float(construction['max_lower_m']), taper_m=float(taper_m),
        design_relief_m=design)
    g = [metric[k].astype(np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
    raw_receiver, lengths = E5.steepest_receivers(result.astype(float).ravel(),receiving.ravel(),*g,*base.shape,False)
    raw_receiver = np.asarray(raw_receiver).reshape(base.shape).astype(np.int32, copy=False)
    linked = raw_receiver.ravel() >= 0
    raw_downhill = bool(np.all(result.ravel()[linked] > result.ravel()[raw_receiver.ravel()[linked]]))
    terminals = (raw_receiver < 0) & ~receiving
    if not np.array_equal(result[fixed],base[fixed]):
        raise ValueError('Fixed control custody failed')
    rise = result.astype(float)-base
    stages = dict(receiver=raw_receiver, forest_receiver=built['receiver'], drainage_area_m2=built['drainage_area_m2'],
        channel=built['channel'], root=built['root'], root_level_m=built['root_level_m'], channel_rise_m=built['channel_rise_m'],
        hillslope_cells=built['hillslope_cells'], hillslope_travel_m=built['hillslope_travel_m'],
        upper_m=built['upper_m'], lower_m=built['lower_m'], capped=built['capped'])
    report = dict(enabled=True,terrain_changed=not np.array_equal(result,base),
        method='network_first_trunks_forest_channels_hillslopes',
        source_patch_inputs=False,seed=seed,seed_schema=SS.SEED_SCHEMA,
        realized_seed=SS.feature_seed(NZ.PROJECT_SEED,'noise-v1',seed,'district-initialization',0),
        targets=targets,spacing_m=spacing_m,context_taper_m=taper_m,construction=dict(construction),
        raise_limit_m=limit,design_relief_m=design,constructor=constructor,
        metric_kind='registered_latlon',metric_frame=metric_frame,noise_geometry=noise_geometry,
        noise_role='routing cost and hillslope gradient factor; never a height',
        mean_rise_editable_m=float(rise[~fixed].mean()),maximum_rise_m=float(rise.max()),maximum_lowering_m=float(-rise.min()),
        conditioning_applied=False,final_conditioning_raises=0,projection_applied=False,error_reference=None,
        raw_interior_terminals=int(terminals.sum()),raw_edges_downhill=raw_downhill,
        fixed_cells=int(fixed.sum()),authored_fixed_cells=int(authored.sum()),
        context_boundary_is_authored_geography=False,physical_erosion_steps=0,
        component_drainage_pass=bool(constructor['drains_by_construction']) and not terminals.any() and raw_downhill,
        author_decisions=['2026-11-15 D-8 authored river level holds','2026-11-15 D-9 raise limit twice the relief target'],
        production_authorized=False,scientific_acceptance=False,novelty_qualified=False,
        required_recomputation=['hydrology','climate','refinement','joins','morphology','gis_export'])
    return result,stages,report
'''
assert b'\r' not in added and b'\xe2\x80\x94' not in added
out=R/'l3_plains_stage_v148.py'
assert not out.exists()
out.write_bytes(raw+added)
