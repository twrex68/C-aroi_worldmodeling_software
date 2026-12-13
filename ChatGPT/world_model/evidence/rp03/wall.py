"""Manufactured benchmark bridge to installed BedrockLandslider, not LP material.

Reuses ri02's tested grid/field mapping and solid-custody reconstruction.
Adds actual episode duration, stochastic initiation, wet status, and explicit
NativeLandscape material accounting plus the tested hydraulic refresh.
The rp03 variant uses only the approved local two-hook component and its
actual remaining-solid field; the historical fn02 bridge is unchanged.
"""
import numpy as np


def apply(model, duration_years, *, seed, critical_nodes=None, allow_interior_toes=True):
    from landlab import RasterModelGrid
    from world_model.evidence.rp03.component import component
    BedrockLandslider = component()
    from world_model.terrain_history import _route

    model.check()
    if model.spacing_m != 50. or not np.isfinite(duration_years) or duration_years <= 0.:
        raise ValueError('This benchmark bridge requires 50 m and a positive duration')
    if critical_nodes is not None and any(model.fixed.ravel()[n] for n in critical_nodes):
        raise ValueError('Prescribed critical nodes must be editable')
    before = model.solid_volume_m3()
    pitch, solid = model.spacing_m, model.solid_fraction
    grid = RasterModelGrid(model.shape, xy_spacing=pitch)
    grid.status_at_node[model.fixed.ravel()] = grid.BC_NODE_IS_FIXED_VALUE
    bed = grid.add_field('bedrock__elevation', model.bedrock_m.ravel().copy(), at='node')
    soil = grid.add_field('soil__depth', model.cover_m.ravel().copy(), at='node')
    z = grid.add_field('topographic__elevation', bed+soil, at='node')
    # Installed Landlab 2.11 FloodStatus: dry=0, flooded=3. Carry actual wet
    # cells from the refreshed finite-water state; do not label every pit wet.
    grid.add_field('flood_status_code', np.where(np.isfinite(model.water_stage_m.ravel()), 3, 0), at='node')
    grid.add_field('cearoi__interior_fixed_toe', (model.fixed & ~model.outlets).ravel() & allow_interior_toes, at='node')
    grid.add_zeros('cearoi__retained_landslide_solid', at='node')
    boundary = grid.status_at_node.reshape(model.shape) != grid.BC_NODE_IS_CORE
    receivers, fractions, distances, order, _, _ = _route(
        z.reshape(model.shape), boundary, pitch, np.zeros(model.shape))
    ids = np.arange(z.size)
    valid = receivers >= 0
    safe = np.where(valid, receivers, ids[:, None]).astype(np.int64)
    slopes = np.maximum(0., (z[:, None]-z[safe])/distances)
    for name, values in (
        ('flow__receiver_node', safe[ids, fractions.argmax(axis=1)]),
        ('flow__upstream_node_order', order.astype(np.int64)),
        ('topographic__steepest_slope', slopes.max(axis=1)),
        ('hill_flow__receiver_node', safe), ('hill_flow__receiver_proportions', fractions),
        ('hill_topographic__steepest_slope', slopes)):
        grid.add_field(name, values, at='node')
    rng_state = np.random.get_state()
    try:
        operator = BedrockLandslider(grid, cohesion_eff=1.e4, angle_int_frict=1.,
            rho_r=2700., grav=9.81, phi=model.porosity, fraction_fines_LS=0.,
            landslides_on_boundary_nodes=False, critical_sliding_nodes=critical_nodes,
            seed=int(seed))
        suspended, leaving = operator.run_one_step(float(duration_years))
    finally:
        np.random.set_state(rng_state)
    remaining = grid.at_node['cearoi__retained_landslide_solid'].copy()
    if abs(remaining.sum()-leaving) > max(1.e-5, abs(float(leaving))*2.e-10):
        raise AssertionError('Cannot locate runout custody; no model mutation applied')
    pending = remaining.reshape(model.shape).copy()
    exported = float(pending[model.outlets].sum())
    pending[model.outlets] = 0.
    np.testing.assert_array_equal(z[model.fixed.ravel()], model.fixed_surface_m)
    assert np.isfinite(z).all() and soil.min() >= 0. and suspended == 0.
    proposed = float(np.sum(bed+solid*soil)*pitch**2
                     +model.pending_solid_m3.sum()+pending.sum())
    residual = proposed+exported-before
    assert abs(residual) <= max(1.e-5, abs(before)*2.e-10), ('Wall solid balance', residual)
    # Validate on detached arrays first. Then commit material custody and
    # refresh actual finite storage, with no new rain or restored control cells.
    model.bedrock_m[:] = bed.reshape(model.shape)
    model.cover_m[:] = soil.reshape(model.shape)
    model.pending_solid_m3 += pending
    model.ledger.export_m3 += exported
    released = float(np.sum(operator.landslides_volume))
    model.ledger.failed_m3 += released
    model.refresh_water()
    return dict(events=len(operator.landslides_volume), released_solid_m3=released,
        pending_solid_m3=float(pending.sum()), exported_solid_m3=exported,
        material_residual_m3=residual, hydraulic_refresh=True,
        forced=critical_nodes is not None, seed=int(seed))
