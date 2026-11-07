"""Add an exact discrete drainage-transfer check to the existing support line.

REUSE CHECK (31 October): searched code_inventory.csv and scripts for transfer,
boundary, destinations, multiresolution and source-conditioned support. Reuse
source_support_v17 masks/geometry, E4 metric receivers and route-v3 Kahn order
and destination kernels. The parent has no before/after boundary transfer test;
route-v3 supplies graph mechanics, not evidence of unchanged external forcing.
This extends the same producer. It is NOT a mixed-grid hydraulic solver, an
endorheic ruling, erosion, or permission to call an unknown terminal water.
Derivation: modeling/derivations/fine_routing_transfer_v1.md.
"""
from pathlib import Path
import ast
import hashlib

HERE = Path(__file__).resolve().parents[1]
parent = (HERE / 'l3_source_support_v17.py').read_bytes()
assert hashlib.sha256(parent).hexdigest() == '1d1f462a8615413cb2a8da68765ffb3bc4cea0aaffce649382a6b44f6d7805b6'
addition = r'''


_TRANSFER_KERNELS = None


def raw_drainage_transfer(height, valid, metric):
    """Return every cell's raw D8 terminal, without filling or outlet invention.

    Heights are metres and geometry vectors are kilometres, as in E4. Terminal
    indices are local sample identities, NOT receiving-water identities. The
    full valid frame is analysed, including immutable context and every possible
    boundary inflow sample. This is a discrete topological diagnostic only.
    """
    global _TRANSFER_KERNELS
    from scipy.ndimage import binary_erosion
    if _TRANSFER_KERNELS is None:
        from numba import njit
        import cearoi_erosion_v4 as erosion
        import cearoi_route_v3 as route
        _TRANSFER_KERNELS = tuple(njit(cache=False)(f.py_func) for f in
                                 (erosion.steepest_receivers, route.kahn_order, route.destinations))
    z = np.asarray(height)
    domain = np.asarray(valid)
    if z.ndim != 2 or domain.shape != z.shape or domain.dtype.kind != 'b' or not domain.any():
        raise ValueError('Transfer registration/domain')
    if not np.isfinite(z[domain]).all():
        raise ValueError('Transfer requires finite valid heights')
    vectors = []
    for name in ('gyy', 'gxy', 'gyx', 'gxx'):
        a = np.asarray(metric[name])
        if a.shape != z.shape or not np.isfinite(a[domain]).all():
            raise ValueError('Transfer metric registration: ' + name)
        vectors.append(np.ascontiguousarray(a, dtype=np.float32).ravel())
    determinant = vectors[0] * vectors[3] - vectors[1] * vectors[2]
    if np.any(determinant[domain.ravel()] == 0):
        raise ValueError('Degenerate transfer geometry')
    h, w = z.shape
    receivers, _ = _TRANSFER_KERNELS[0](
        np.where(domain, z, np.inf).astype(np.float64).ravel(),
        (~domain).ravel(), *vectors, h, w, False)
    links = domain.ravel() & (receivers >= 0)
    if not domain.ravel()[receivers[links]].all():
        raise ValueError('Raw path leaves valid support through an unknown sample')
    order, acyclic = _TRANSFER_KERNELS[1](receivers, domain.ravel())
    if not acyclic or len(order) != int(domain.sum()):
        raise ValueError('Cyclic or incomplete transfer graph')
    terminals = _TRANSFER_KERNELS[2](order, receivers, (~domain).ravel())
    if np.any(terminals[domain.ravel()] < 0):
        raise ValueError('Unresolved discrete terminal')
    edge = domain & ~binary_erosion(domain, np.ones((3, 3), bool), border_value=0)
    return dict(receivers=receivers.reshape(z.shape), terminals=terminals.reshape(z.shape), edge=edge)


def prepare_transfer_guard(height, valid, editable, metric, retained_terminal):
    """Freeze other terminal domains and one receiver stencil around them.

    The original complete domain remains present. No unknown terminal becomes
    water and no exterior flux is estimated. Only edits with an independently
    qualified continuation at retained_terminal can use the returned mask.
    """
    from scipy.ndimage import binary_dilation
    if np.asarray(editable).dtype.kind != 'b' or editable.shape != height.shape:
        raise ValueError('Editable mask registration/type')
    if np.any(editable & ~valid):
        raise ValueError('Editable cells outside source support')
    if isinstance(retained_terminal, bool) or not isinstance(retained_terminal, (int, np.integer)):
        raise ValueError('Explicit terminal sample index required')
    if not 0 <= retained_terminal < height.size or not valid.ravel()[retained_terminal]:
        raise ValueError('Terminal outside valid source')
    before = raw_drainage_transfer(height, valid, metric)
    if before['receivers'].ravel()[retained_terminal] >= 0:
        raise ValueError('Requested sample is not a terminal')
    if not before['edge'].ravel()[retained_terminal]:
        raise ValueError('Retained continuation must start at a censored boundary, not an internal pit')
    other = valid & (before['terminals'] != retained_terminal)
    # One Chebyshev-neighbour stencil protects slopes/receivers at an immutable
    # boundary. This is the actual D8 stencil, not a guessed kilometre halo.
    guard = binary_dilation(other | before['edge'], np.ones((3, 3), bool))
    allowed = editable & ~guard & (before['terminals'] == retained_terminal)
    return allowed, before, dict(
        status='DISCRETE_TRANSFER_GUARD_NOT_EXTERNAL_COUPLING',
        original_editable_cells=int(editable.sum()), allowed_cells=int(allowed.sum()),
        held_other_terminal_cells=int((editable & other).sum()),
        held_stencil_cells=int((editable & ~other & guard).sum()),
        full_valid_cells=int(valid.sum()), boundary_samples=int(before['edge'].sum()),
        retained_terminal=int(retained_terminal), stencil_radius_cells=1,
        limitations=['No water identity assigned to any terminal.',
                     'External continuation and shaping support require independent evidence.',
                     'Does not provide upstream area for an erosion or sediment solver.'])


def verify_drainage_transfer(before_height, after_height, valid, allowed, metric):
    """Require exact per-cell terminal transfer and immutable context.

    Equality of every source-to-terminal indicator preserves terminal discharge
    for arbitrary unchanged local runoff AND arbitrary boundary inflows, by
    linearity of accumulation. It does not preserve travel time, sediment,
    internal channel discharge, D-infinity flow, or real hydraulic behaviour.
    ALL terrain families still require 6-12 varied fine GIS references and
    actual pre/post fidelity review; a passing transfer check is not acceptance.
    """
    from scipy.ndimage import binary_dilation
    if before_height.shape != after_height.shape or allowed.shape != valid.shape:
        raise ValueError('Transfer comparison registration')
    if allowed.dtype.kind != 'b' or np.any(allowed & ~valid):
        raise ValueError('Transfer edit ownership')
    if not np.array_equal(before_height[~allowed], after_height[~allowed], equal_nan=True):
        raise ValueError('Changed immutable source or context')
    before = raw_drainage_transfer(before_height, valid, metric)
    guard = binary_dilation(before['edge'], np.ones((3, 3), bool))
    if np.any(allowed & guard):
        raise ValueError('Editable cells touch the boundary receiver stencil')
    after = raw_drainage_transfer(after_height, valid, metric)
    differences = valid & (before['terminals'] != after['terminals'])
    if differences.any():
        raise ValueError('Changed terminal transfer for %d samples' % int(differences.sum()))
    if not np.array_equal(before['receivers'][guard], after['receivers'][guard]):
        raise ValueError('Changed boundary receiver stencil')
    return dict(status='EXACT_DISCRETE_TRANSFER_PRESERVED', valid_cells=int(valid.sum()),
                compared_terminal_indicators=int(valid.sum()),
                boundary_inflow_samples=int(before['edge'].sum()),
                changed_height_cells=int(np.sum(valid & (before_height != after_height))),
                changed_internal_receivers=int(np.sum(valid & (before['receivers'] != after['receivers']))),
                terminal_changes=0, boundary_receiver_changes=0,
                scope='D8 terminal discharge for arbitrary unchanged local runoff and boundary forcing',
                exclusions=['external hydraulic coupling', 'travel time', 'sediment transport',
                            'internal discharge equality', 'receiving-water approval', 'terrain fidelity'])
'''
body = parent.decode('utf-8') + addition
old = {n.name: ast.dump(n) for n in ast.parse(parent).body if isinstance(n, ast.FunctionDef)}
new = {n.name: ast.dump(n) for n in ast.parse(body).body if isinstance(n, ast.FunctionDef)}
assert all(new[k] == v for k, v in old.items())
target = HERE / 'l3_source_support_v18.py'
data = body.encode('utf-8')
if target.exists():
    assert target.read_bytes() == data, 'Preserve an existing generation'
else:
    target.write_bytes(data)
print(target.name, hashlib.sha256(data).hexdigest())
