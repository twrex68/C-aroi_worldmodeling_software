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
    """Bounded bed transport and spill grading on offending valleys. Recheck the delivered heights."""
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
    except StraightTributary as residual:
        result = _spill_relief(result, inside, seeds, editable, wet, pitch, seed, residual.runs)
        final = forest(result, inside, seeds)
        try:
            check_forest(final, wet, pitch, editable)
        except StraightTributary as rejected:
            rejected.diagnostic_surface = result
            raise
    labels, n = label(wet, structure=np.ones((3,3),bool))
    other = seeds & ~wet
    labels[other] = n+1+np.arange(other.sum())
    if not np.array_equal(result[~editable | seeds], z[~editable | seeds]):
        raise ValueError("Spill grading displaced a protected cell")
    if not np.array_equal(_destinations(rec, order, labels),
                          _destinations(final[0], final[2], labels)):
        raise ValueError('Channel transport changed a watershed destination')
    return result


def _spill_relief(z, inside, seeds, editable, wet, pitch, seed, runs):
    """Reconstruct shallow swales where constant spill grades followed the grid.

    The same resistance field persists through all spill adjustments. Expand
    support only to affected shoulders, and cap cumulative vertical movement.
    """
    from .channel_network import connected_surface
    from .valley_landscape import fabric
    rng = np.random.default_rng(seed)
    mobile = editable & inside & ~seeds
    resistance = fabric(z.shape, pitch, rng, [(215,.76),(93,.85),(45,.68)])
    grade = pitch*.0024*np.exp(np.clip(resistance,-2.4,1.55))
    result = z.copy()
    for _ in range(6):
        line = np.zeros_like(wet)
        for run in runs:
            a,b = np.array(run['start']),np.array(run['end'])
            cells = a[:,None]+((b-a)//run['steps'])[:,None]*np.arange(run['steps'])
            line[tuple(cells)] = True
        if not (line & mobile).any():
            break
        t = np.minimum(1.,distance_transform_edt(~line)*pitch/520.)
        weight = mobile*(1.-t)**2*(1.+2.*t)
        # Small-scale bank relief gives flow alternatives in filled hollows.
        noise = fabric(z.shape,pitch,rng,[(245,1.35),(118,.91),(52,.43)])
        proposal = np.clip(result+weight*noise,z-5.,z+5.)
        step = np.maximum(1.e-10,grade*weight)
        routed = connected_surface(proposal,inside,seeds,step)
        if np.any(routed[~mobile]!=z[~mobile]) or np.any(routed>z+8.):
            break
        result = routed
        try:
            check_forest(forest(result,inside,seeds),wet,pitch,editable)
        except StraightTributary as error:
            runs = error.runs
        else:
            break
    return result
