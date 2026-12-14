"""Round the valley network in physical space before enforcing drainage."""
import numpy as np
from numba import njit
from scipy.ndimage import distance_transform_edt, gaussian_filter
from .channel_network import connected_surface, forest, distribute_fall


def fair(points, downstream, area, clearance, pitch, drift):
    """Diffuse positions along the dominant branch, sharing confluence nodes.

    Endpoints are anchored. Weight neighbours by inverse link length so
    mixed cardinal/diagonal sampling doesn't bend an already straight line.
    """
    ids = np.arange(len(points))
    live = ids != downstream
    largest = np.zeros(len(ids))
    np.maximum.at(largest, downstream[live], area[live])
    trunk = live & (area == largest[downstream])
    upstream = np.full_like(ids, len(ids))
    np.minimum.at(upstream, downstream[trunk], ids[trunk])
    head = upstream == len(ids)
    upstream[head] = ids[head]
    lengths = np.maximum(np.linalg.norm(points - points[downstream], axis=1), 1.)
    t = (lengths[upstream] / (lengths[upstream] + lengths))[:, None]
    weight = np.clip((clearance - pitch) / 310., 0., 1.)[:, None]
    weight[head | ~live] = 0.
    curve = points.copy()
    # Introduce coherent side movement near the end. Applying the full
    # diffusion to it as well would turn long reaches back into rays.
    iterations = max(2, round((180. / pitch)**2))
    for step in range(iterations):
        if step == iterations - max(1, round((72. / pitch)**2)):
            curve += drift * weight
        mean = curve[upstream] * (1-t) + curve[downstream] * t
        curve += .74 * weight * (mean - curve)
    offset = curve - points
    limit = np.minimum(225., clearance*.55)
    return points + offset * np.minimum(1., limit / np.maximum(1., np.linalg.norm(offset, axis=1)))[:, None]


@njit
def trough(shape, points, downstream, heights, pitch):
    # Evaluate continuous segments at cell centres, including the gap
    # between adjacent samples on the outside of a bend.
    bed = np.full(shape, np.inf)
    for i, j in enumerate(downstream):
        y, x = points[i]
        v, u = points[j] - points[i]
        length2 = max(1., u*u+v*v)
        radius = 210.
        for r in range(max(0, int((min(y,y+v)-radius)/pitch)), min(shape[0], int((max(y,y+v)+radius)/pitch)+1)):
            for c in range(max(0, int((min(x,x+u)-radius)/pitch)), min(shape[1], int((max(x,x+u)+radius)/pitch)+1)):
                a, b = r*pitch-y, c*pitch-x
                s = min(1., max(0., (a*v+b*u)/length2))
                distance = np.hypot(a-v*s,b-u*s)
                if distance < radius:
                    floor = heights[i] + s*(heights[j]-heights[i])
                    bed[r,c] = min(bed[r,c], floor + .105*distance)
    return bed


@njit
def reconnect(proposal, routed, z, receivers, order, blocked, seeds, editable, step):
    # A protected upstream donor can run out of head. Follow its old
    # path only until the new surface offers a lower, connected outlet.
    needed = blocked.ravel().copy()
    for i in order[::-1]:
        if not needed[i] or seeds.flat[i]:
            continue
        step.flat[i] = 1.e-10
        if editable.flat[i]:
            proposal.flat[i] = min(proposal.flat[i], z.flat[i])
        j = receivers.flat[i]
        if routed.flat[j] > z.flat[j]:
            needed[j] = True


def refine(z, wet, receivers, region, editable, pitch, seed):
    """Reshape a connected height field, preserving its immutable cells."""
    inside = np.ones_like(wet)
    seeds = wet | (receivers == np.arange(z.size).reshape(z.shape))
    links, area, order = forest(z, inside, seeds)
    local = np.arange(z.size).reshape(z.shape)[region]
    nodes = (area[local] * pitch**2 >= 260000.) & ~seeds[region]
    ids = local[nodes]
    if not len(ids):
        return z.copy(), 0, 0
    index = np.full(z.size, -1, dtype=int)
    index[ids] = np.arange(len(ids))
    dest = index[links[ids]]
    dest = np.where(dest < 0, index[ids], dest)
    h = z[region]
    clearance = distance_transform_edt(editable[region]) * pitch
    rng = np.random.default_rng(seed)
    def field(scale):
        a = gaussian_filter(rng.standard_normal(h.shape), scale/pitch)
        return a / max(1.e-8, a.std())
    # Broad, spatially coherent displacement separates parallel paths.
    drift = np.column_stack([(62.*field(240.)+35.*field(112.))[nodes] for _ in range(2)])
    curve = fair(np.argwhere(nodes)*pitch, dest, area[ids], clearance[nodes], pitch, drift)
    # A sub-cell floor must include a connected chain of centres even
    # where the entire downstream fall is smaller than a bank step.
    fall = h[nodes] - h[nodes][dest]
    shallow = (fall < .0005*pitch) & (area[ids]*pitch**2 >= 1.e6)
    floor = h[nodes] - np.where(shallow, max(3., .085*pitch), 3.)
    bed = trough(h.shape, curve, dest, floor, pitch)
    distance = distance_transform_edt(~nodes)*pitch
    fade = np.minimum(1., clearance/170.)
    shoulder = gaussian_filter(h, 110./pitch)
    # Raise the abandoned groove while keeping surrounding crests.
    fill = np.maximum(0., shoulder-h) * np.exp(-.5*(distance/105.)**2)
    proposal = z.copy()
    proposal[region] += fade*np.clip(np.minimum(h+fill, bed)-h, -14., 8.)
    step = np.full_like(z, 1.e-10)
    step[region] += fade*pitch*.002
    routed = connected_surface(proposal, inside, seeds, step)
    blocked = ~editable & (routed > z)
    if blocked.any():
        # First spend only the head available in low-gradient corridors.
        # Preserve positive descent even where a fixed boundary supplies
        # fractions of a metre across kilometres of tributary.
        step[region][np.isfinite(bed)] = 1.e-10
        routed = connected_surface(proposal, inside, seeds, step)
        blocked = ~editable & (routed > z)
    if blocked.any():
        reconnect(proposal, routed, z, receivers, order, blocked, seeds, editable, step)

        routed = connected_surface(proposal, inside, seeds, step)
    if not np.array_equal(routed[~editable], z[~editable]):
        raise ValueError("Fixed donor lost its outlet")
    rec, _, order = forest(routed, inside, seeds)
    result = distribute_fall(routed, inside, seeds, editable, rec, order, .001)
    return result, len(ids), int(blocked.sum())
