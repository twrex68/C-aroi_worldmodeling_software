"""Direct installed Landlab wall operators; manufactured benchmark only."""
import numpy as np


def connected_failure(bed, soil, fixed, external, *, critical_node, phi=.3):
    """Use the installed component and retain material stopped at controls.

    Fixed internal controls are absorbing for Landlab runout. They are NOT
    world exports: returned custody distinguishes those deposits-in-waiting
    from actual exterior exits. No input arrays are mutated by this wrapper.
    """
    from landlab import RasterModelGrid
    from landlab.components import BedrockLandslider
    from world_model.terrain_history import _route

    bed, soil = np.asarray(bed, float), np.asarray(soil, float)
    fixed, external = np.asarray(fixed, bool), np.asarray(external, bool)
    if (bed.shape != soil.shape or fixed.shape != bed.shape or external.shape != bed.shape
            or np.any(external & ~fixed) or fixed.ravel()[critical_node]):
        raise ValueError('Matched fields and an editable critical sliding node required')
    pitch = 50.
    grid = RasterModelGrid(bed.shape, xy_spacing=pitch)
    grid.status_at_node[fixed.ravel()] = grid.BC_NODE_IS_FIXED_VALUE
    bed_out = grid.add_field('bedrock__elevation', bed.ravel().copy(), at='node')
    soil_out = grid.add_field('soil__depth', soil.ravel().copy(), at='node')
    z = grid.add_field('topographic__elevation', bed_out+soil_out, at='node')
    # This manufactured scarp has no supplied or stored water. The installed
    # component requires this input even when the critical node is prescribed.
    grid.add_zeros('flood_status_code', at='node', dtype=int)
    boundary = grid.status_at_node.reshape(bed.shape) != grid.BC_NODE_IS_CORE
    receivers, fractions, distances, order, _, _ = _route(
        z.reshape(bed.shape), boundary, pitch, np.zeros(bed.shape))
    ids = np.arange(bed.size)
    valid = receivers >= 0
    safe = np.where(valid, receivers, ids[:, None]).astype(np.int64)
    slopes = np.maximum(0., (z[:, None]-z[safe])/distances)
    primary = safe[ids, fractions.argmax(axis=1)]
    for name, values in (
        ('flow__receiver_node', primary), ('flow__upstream_node_order', order.astype(np.int64)),
        ('topographic__steepest_slope', slopes.max(axis=1)),
        ('hill_flow__receiver_node', safe), ('hill_flow__receiver_proportions', fractions),
        ('hill_topographic__steepest_slope', slopes)):
        grid.add_field(name, values, at='node')
    rng_state = np.random.get_state()
    try:
        operator = BedrockLandslider(grid, cohesion_eff=1.e4, angle_int_frict=1.,
            rho_r=2700., grav=9.81, phi=phi, fraction_fines_LS=0.,
            landslides_on_boundary_nodes=False, critical_sliding_nodes=[int(critical_node)],
            seed=2021)
        suspended, leaving = operator.run_one_step(1.)
    finally:
        np.random.set_state(rng_state)
    # Recover where sediment stopped from the component's actual outgoing
    # flux and the same receiver fractions. No source node is fixed here.
    core = grid.status_at_node == grid.BC_NODE_IS_CORE
    flux = grid.at_node['LS_sediment__flux']
    remaining = np.where(core, flux*np.maximum(0., 1.-fractions.sum(axis=1)), 0.)
    donors, branches = np.nonzero(core[:, None] & valid & (fractions > 0.))
    targets = safe[donors, branches]
    blocked = ~core[targets]
    np.add.at(remaining, targets[blocked],
              flux[donors[blocked]]*fractions[donors[blocked], branches[blocked]])
    scale = max(1., abs(float(leaving)))
    if abs(remaining.sum()-leaving) > scale*2.e-10:
        raise AssertionError('Cannot locate component runout custody')
    pending = remaining.reshape(bed.shape).copy()
    exported = float(pending[external].sum())
    pending[external] = 0.
    return dict(bed=bed_out.reshape(bed.shape).copy(), soil=soil_out.reshape(bed.shape).copy(),
                pending_solid_m3=pending, exported_solid_m3=exported,
                component_leaving_solid_m3=float(leaving), suspended=float(suspended),
                erosion=grid.at_node['landslide__erosion'].reshape(bed.shape).copy(),
                events=len(operator.landslides_volume))


def adaptive_uc_check():
    """Published small plane example, adaptive UC; strictly a local SFD oracle."""
    from landlab import RasterModelGrid
    from landlab.components import FlowAccumulator, LateralEroder

    grid = RasterModelGrid((5, 4), xy_spacing=10.)
    grid.set_status_at_node_on_edges(right=grid.BC_NODE_IS_CLOSED,
        top=grid.BC_NODE_IS_CLOSED, left=grid.BC_NODE_IS_CLOSED,
        bottom=grid.BC_NODE_IS_CLOSED)
    grid.status_at_node[1] = grid.BC_NODE_IS_FIXED_VALUE
    perturbation = np.array([
        .00436992,.03225985,.03107455,.00461312,
        .03771756,.02491226,.09613959,.07792969,
        .08707156,.03080568,.01242658,.08827382,
        .04475065,.07391732,.08221057,.02909259,
        .03499337,.09423741,.01883171,.09967794])
    z = grid.add_field('topographic__elevation', grid.node_y/10.+grid.node_x/10.+perturbation, at='node')
    boundary = grid.status_at_node != grid.BC_NODE_IS_CORE
    saved = z[boundary].copy()
    accumulator = FlowAccumulator(grid, flow_director='FlowDirectorD8')
    accumulator.run_one_step()
    operator = LateralEroder(grid, latero_mech='UC', Kv=.001, Kl_ratio=1.5,
                            solver='adaptive', flow_accumulator=accumulator)
    rng_state = np.random.get_state()
    event = False
    try:
        np.random.seed(2010)
        for steps in range(1, 33):
            accumulator.run_one_step()
            _, dz = operator.run_one_step(100.)
            np.testing.assert_array_equal(z[boundary], saved)
            assert np.isfinite(z).all()
            if np.any(dz < 0.):
                event = True
                break
            z[grid.core_nodes] += .1  # Published U=0.001 m/yr, dt=100 yr.
    finally:
        np.random.set_state(rng_state)
    assert event, 'Adaptive UC did not demonstrate a lateral event within 32 prescribed steps'
    return dict(steps=steps, event=True, fixed_boundaries_exact=True,
                minimum_lateral_increment_m=float(dz.min()), global_mfd_replacement=False)
