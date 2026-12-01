"""Whole-body inherited landforms before live landscape-history episodes.

This reduced equilibrium initializer represents a mature landscape inherited
from earlier denudation. It is not an erosion simulation or an LP placement.
Principal geographic corridors organize complete floors, walls and divides;
all incidental tributaries subsequently come from current-terrain mechanics.
No corridor is fixed by this module after initialization.
"""
from math import gcd

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

from .terrain_structure import construct as structural_body


# Two independent principal courses per scenario, in physical local metres.
# They stand in for authored major rivers. They are not a reusable dendritic
# graph: no incidental branch layout or downstream receiver tree is supplied.
COURSES = {
    'canyon_mesa': (
        ((0, 7200), (4800, 7600), (10800, 10100), (16700, 11900),
         (23100, 15400), (28700, 15800), (32900, 18100)),
        ((0, 27000), (6900, 25000), (12800, 23700), (19100, 21500),
         (24700, 20800), (28700, 22500), (32900, 23700))),
    'sharp_alpine': (
        ((0, 7500), (7600, 9200), (14700, 14900), (21800, 16300),
         (27400, 21600), (32800, 24700)),
        ((0, 25000), (5900, 21400), (12500, 19200), (20000, 21600),
         (27100, 30100), (32600, 32600))),
    'hill_plain': (
        ((0, 10000), (5900, 11300), (10200, 15000), (16700, 14000),
         (23600, 17900), (32600, 17000)),
        ((0, 26700), (6200, 24100), (13200, 24900), (19200, 27300),
         (25400, 24900), (32700, 27800)))
}


def _sample_course(points):
    points = np.asarray(points, float)
    chain = np.r_[0., np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    samples = np.unique(np.r_[np.arange(0., chain[-1], 20.), chain])
    curve = PchipInterpolator(chain, points, axis=0)(samples)
    real_chain = np.r_[0., np.cumsum(np.linalg.norm(np.diff(curve, axis=0), axis=1))]
    # Continue the downstream reach through the physical halo. Its visible
    # mouth is not a dam at the edge of the requested review crop.
    tangent = curve[1]-curve[0]
    tangent /= np.linalg.norm(tangent)
    tail = np.arange(-12000., 0., 20.)
    curve = np.vstack((curve[0]+tail[:, None]*tangent, curve))
    real_chain = np.r_[tail, real_chain]
    return curve, real_chain


def _arrival(x, y, strength, family):
    """Native weighted arrival with 32 coprime directions, no coarse DEM."""
    if x.shape[0] < 4 or x.shape[1] < 4:
        raise ValueError('Native inherited domain requires at least four cells per axis')
    dx = float(x[0, 1]-x[0, 0]); dy = float(y[1, 0]-y[0, 0])
    if not (dx > 0. and dy > 0. and
            np.allclose(np.diff(x, axis=1), dx) and
            np.allclose(np.diff(y, axis=0), dy) and
            np.allclose(x, x[0]) and np.allclose(y, y[:, :1])):
        raise ValueError('Axis-aligned, increasing physical raster coordinates required')
    if max(dx, dy) > 50.000001:
        raise ValueError('Inherited landforms retain actual 50 m or finer unknowns')
    h, w = x.shape
    ids = np.arange(x.size, dtype=np.int32).reshape(x.shape)
    rows, columns, costs = [], [], []
    mobility = np.asarray(strength, float)**.2
    moves = [(0, 1)]+[(r, c) for r in range(1, 4) for c in range(-3, 4)
                       if gcd(r, abs(c)) == 1]
    for r, c in moves:
        aa = np.s_[0:h-r, max(0, -c):min(w, w-c)]
        bb = np.s_[r:h, max(0, c):min(w, w+c)]
        a, b = ids[aa].ravel(), ids[bb].ravel()
        cost = (.5*(mobility[aa]+mobility[bb])*np.hypot(r*dy, c*dx)).ravel()
        rows.extend((a, b)); columns.extend((b, a)); costs.extend((cost, cost))
    graph = coo_matrix((np.concatenate(costs),
                        (np.concatenate(rows), np.concatenate(columns))),
                       shape=(x.size, x.size)).tocsr()
    del rows, columns, costs
    points = np.column_stack((x.ravel(), y.ravel()))
    source = np.zeros(x.size, bool)
    floor = np.full(x.size, np.inf)
    slope = {'canyon_mesa': .002, 'sharp_alpine': .010, 'hill_plain': .0018}[family]
    for controls in COURSES[family]:
        curve, chain = _sample_course(controls)
        distance, nearest = cKDTree(curve).query(points, workers=1)
        use = distance <= .76*np.hypot(dx, dy)
        source |= use
        floor[use] = np.minimum(floor[use], 130.+slope*chain[nearest[use]])
    indices = np.flatnonzero(source)
    if len(indices) < 2:
        raise ValueError('Physical domain does not include the principal-course neighbourhood')
    distance, _, origin = dijkstra(graph, directed=True, indices=indices,
                                   min_only=True, return_predecessors=True)
    if not np.isfinite(distance).all():
        raise ValueError('Inherited physical domain is disconnected')
    return distance.reshape(x.shape), floor[origin].reshape(x.shape), source.reshape(x.shape), dx*dy


def _bed_primitive(q):
    """Horizontal run through 133 m weak and 22 m strong sedimentary units."""
    n = np.floor(q/155.)
    rem = q-155.*n
    return n*(133./.45+22./1.1)+np.minimum(rem, 133.)/.45+np.maximum(0., rem-133.)/1.1


def _canyon_height(distance, floor, body):
    # One material coordinate controls both the cap survivor and wall benches.
    # The inverse integral is monotone. No elevation is forced into a hollow.
    offset = body['displacement']+body['strata_datum']
    contact = body['cap_contact']
    below = _bed_primitive(contact)

    def travel(q):
        return np.where(q <= contact, _bed_primitive(q), below+(q-contact)/1.5)

    low = floor-offset
    high = np.maximum(low, body['bedrock']-offset)
    target = travel(low)+distance
    for _ in range(29):
        mid = .5*(low+high)
        less = travel(mid) < target
        low = np.where(less, mid, low)
        high = np.where(less, high, mid)
    return offset+.5*(low+high)


def construct(family, x, y, seed=17):
    """Construct a complete inherited body, retaining its structural identities.

    Unlike the crop-independent geological fields, the arrival solve requires
    the full connected physical neighbourhood. A visible crop must be taken
    afterwards. Larger-domain sensitivity is a required construction check.
    """
    body = structural_body(family, x, y, seed)
    distance, floor, corridor, cell_area = _arrival(x, y, body['strength'], family)
    original = body['bedrock']
    if family == 'canyon_mesa':
        inherited = _canyon_height(distance, floor, body)
        law = 'inverse material-dependent wall-run integral, layered rock and cap survivor'
    elif family == 'sharp_alpine':
        # Different from the canyon's stratigraphic benches: stress-limited
        # rock walls span both sides of a divide in the same fracture field.
        critical = np.clip(.91*body['strength']**.10, .72, 1.14)
        inherited = floor+critical*distance
        law = 'stress-limited whole rock walls meeting at connected divides'
    else:
        # Soil-mantled inherited hills have gentle concave receiving footslopes
        # and convex upper slopes, rather than scaled-down rock walls.
        relief = np.maximum(0., original-floor)
        length = 550.+4.2*relief
        inherited = floor+relief*(1.-np.exp(-(distance/length)**1.45))
        law = 'soil-mantled concave footslopes and convex upper interfluves'
    body['bedrock'] = np.minimum(original, inherited)
    removed = original-body['bedrock']
    body['principal_corridor_mask'] = corridor
    body['metadata'] = dict(body['metadata'],
        inherited_form=True, inherited_wall_law=law,
        principal_course_count=2, principal_courses_fixed_after_initialization=False,
        river_template=False, crop_independent=False,
        structural_fields_crop_independent=True,
        requires_full_connected_neighbourhood=True,
        inherited_removed_rock_m3=float(np.sum(removed)*cell_area),
        inherited_removal_ledger='Reduced inherited history before transient state; not charged as transient export',
        inherited_maximum_lowering_m=float(np.max(removed)),
        native_arrival_directions=32, native_arrival_maximum_link_cells=3,
        arrival_limits='Finite directional sampling and midpoint material costs; inspect orientation and domain sensitivity')
    return body
