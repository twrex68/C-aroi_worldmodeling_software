"""Prevent artificial collectors at terrain edits and reshape long channel beds."""
import numpy as np
from numba import njit
from scipy.ndimage import distance_transform_edt, label

from .channel_network import forest
from .channel_tangents import refine
from .tributary_quality import check_forest, StraightTributary


@njit
def _carry_fall(result, previous, moving, blocked, rec, order):
    # Spend at most half the existing descent on recovering the bank
    # height. Preserve the downstream escape from the minimum grade
    # pass even where the new bank already offers enough fall.
    active = blocked.ravel().copy()
    for i in order[::-1]:
        if not active[i]:
            continue
        j = rec[i]
        if not moving.flat[j]:
            continue
        drop = previous.flat[i]-previous.flat[j]
        if drop <= 0:
            continue
        # Never extend an unrelated excavation below the reference.
        limit = max(previous.flat[j], result.flat[i]-.5*drop)
        if result.flat[j] > limit:
            result.flat[j] = limit
        active[j] = True
    return active.reshape(result.shape)


def preserve_crossfall(previous, proposal, inside, wet, editable, pitch, graph):
    """Keep lateral escape slopes where a new bank would dam a fixed edge.

    Only intervene where the old ground fell from fixed land onto mobile
    land and the proposal reverses that fall. Fade the correction into
    the proposal over the width of the valley shoulder.
    """
    moving = inside & editable & ~wet
    fixed = inside & ~editable & ~wet
    blocked = np.zeros_like(wet)
    for axis in (0, 1):
        for sign in (-1, 1):
            a = [slice(None)]*2
            b = a.copy()
            a[axis], b[axis] = (slice(1,None), slice(None,-1))[::sign]
            i, j = tuple(a), tuple(b)
            blocked[i] |= (moving[i] & fixed[j] & (previous[i] < previous[j])
                           & (proposal[i] >= proposal[j]) & (previous[i] < proposal[j]))
    if not blocked.any():
        return proposal, blocked
    distance = distance_transform_edt(~blocked)
    t = np.minimum(1., distance*pitch/300.)
    weight = (1.-t)**2*(1.+2.*t)
    result = proposal.copy()
    lower = moving & (previous < proposal) & (weight > 0)
    result[lower] += weight[lower]*(previous[lower]-proposal[lower])
    result[blocked] = previous[blocked]
    return result, _carry_fall(result, previous, moving, blocked, *graph)


@njit
def _destinations(rec, order, labels):
    dest = labels.ravel().copy()
    for i in order:
        dest[i] = dest[rec[i]]
    return dest


def finish_channels(z, inside, wet, seeds, editable, pitch, seed):
    """One bounded pass on offending valleys. Recheck the delivered heights."""
    graph = forest(z, inside, seeds)
    try:
        check_forest(graph, wet, pitch, editable)
        return z
    except StraightTributary as error:
        runs = error.runs
        line = np.zeros_like(wet)
        for run in runs:
            start, end = np.array(run['start']), np.array(run['end'])
            step = (end-start)//run['steps']
            y, x = start[:,None]+step[:,None]*np.arange(run['steps'])
            line[y,x] = True
        if not (line & editable).any():
            raise

    # Keep the outer sample ring, mouths and their immediate approaches.
    mobile = editable & inside & ~seeds & (distance_transform_edt(~line)*pitch <= 450.)
    mobile[[0,-1],:] = False
    mobile[:,[0,-1]] = False
    mobile &= distance_transform_edt(~seeds) > 1.5
    rec, _, order = graph
    result, _, _ = refine(z, seeds, rec.reshape(z.shape), np.s_[:,:], mobile,
                          pitch, seed, inside=inside)
    if not np.array_equal(result[~mobile], z[~mobile]):
        raise ValueError('Channel transport displaced a control')
    final = forest(result, inside, seeds)
    try:
        check_forest(final, wet, pitch, editable)
    except StraightTributary as rejected:
        rejected.diagnostic_surface = result
        raise
    labels, n = label(wet, structure=np.ones((3,3),bool))
    other = seeds & ~wet
    labels[other] = n+1+np.arange(other.sum())
    if not np.array_equal(_destinations(rec, order, labels),
                          _destinations(final[0], final[2], labels)):
        rejected = ValueError('Channel transport changed a watershed destination')
        rejected.diagnostic_surface = result
        raise rejected
    return result


def shape_before_cut(z, inside, wet, editable, pitch, graph):
    """Find incipient straight channels before incision confines them.

    Transport the still-shallow valley floor along with the adjacent banks.
    Leave protected control approaches untouched. The public carver extracts
    runoff again before incision and enforces its usual final geometry gate.
    """
    from .channel_network import cut
    # Preview channels to include alignments promoted over the area threshold
    # by incision. Do not bake these straight trenches into the terrain.
    preview, _ = cut(z, *graph, editable, wet, pitch)
    line = np.zeros_like(wet)
    for network in (graph, forest(preview, inside, wet)):
        try:
            check_forest(network, wet, pitch, editable)
        except StraightTributary as e:
            for run in e.runs:
                a,b = np.array(run['start']),np.array(run['end'])
                cells = a[:,None]+((b-a)//run['steps'])[:,None]*np.arange(run['steps'])
                line[tuple(cells)] = True
    if not (line & editable).any():
        return z
    from scipy.ndimage import gaussian_filter, map_coordinates
    # Advect the shallow surface through a smooth displacement field.
    # Keep it coherent across confluences and taper towards fixed ground.
    mobile = editable & inside & ~wet
    clearance = distance_transform_edt(np.pad(mobile,1))[1:-1,1:-1]*pitch
    d = distance_transform_edt(~line)*pitch
    def smooth(t):
        t = np.clip(t,0.,1.)
        return t*t*(3.-2.*t)
    support = smooth((clearance-2.*pitch)/350.)*smooth((700.-d)/500.)
    rng = np.random.default_rng(0)
    velocity = []
    for _ in range(2):
        layer = gaussian_filter(rng.standard_normal(z.shape),175./pitch)
        velocity.append(support*105.*np.tanh(layer/max(1.e-10,layer.std()))/pitch)
    coords = np.indices(z.shape,dtype=float)
    for _ in range(6):
        coords -= np.array([map_coordinates(v,coords,order=1,mode='nearest')
                             for v in velocity])/6.
    carried = map_coordinates(z,coords,order=1,mode='nearest')
    from .channel_network import connected_surface
    # Preserve the original channel's local available head when reconnecting.
    drop = z-z.ravel()[graph[0]].reshape(z.shape)
    step = np.where(mobile,np.clip(.5*drop,1.e-10,.001),1.e-10)
    routed = connected_surface(carried,inside,wet,step)
    if not np.array_equal(routed[~mobile],z[~mobile]):
        return z
    return routed
