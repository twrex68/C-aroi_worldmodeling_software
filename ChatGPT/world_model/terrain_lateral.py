"""Current-channel undercut and material release on the native raster.

Reduced Langston/Tucker-style A*S/curvature bank retreat, following the
existing ph115 bank prototype. No channel geometry is supplied or retained.
Undercut credit is geometric work, never already-created sediment. A failed
bank enters transport custody rather than an obligatory one-cell debris pile.
"""
import numpy as np


def retreat(model, duration_years, *, lateral_k=1.e-5, min_area_m2=250000.):
    if duration_years <= 0. or lateral_k < 0. or min_area_m2 <= 0.:
        raise ValueError('Positive bank duration/area and nonnegative rate required')
    receivers, fractions, _, _, area, discharge = model.route(
        model.forcing.get('runoff_m_per_year', 1.))
    count, width, pitch = model.surface_m.size, model.shape[1], model.spacing_m
    ids = np.arange(count)
    branch = fractions.argmax(axis=1)
    target = receivers[ids, branch]
    wet = np.isfinite(model.water_stage_m).ravel()
    valid = (target >= 0) & (area >= min_area_m2) & ~wet
    donor = np.full(count, -1, np.int32)
    largest = np.full(count, -np.inf)
    source = ids[valid]
    np.maximum.at(largest, target[source], discharge[source])
    primary = source[discharge[source] == largest[target[source]]]
    np.maximum.at(donor, target[primary], primary)
    nodes = ids[valid & (donor >= 0) & ~model.fixed.ravel()]
    if not len(nodes):
        model.bank_credit = {}
        return 0
    # Multi-link tangents reduce pixel-to-pixel curvature on a straight reach.
    up, down = donor[nodes].copy(), target[nodes].copy()
    for _ in range(3):
        new_up = donor[up]
        up = np.where(new_up >= 0, new_up, up)
        new_down = target[down]
        down = np.where(new_down >= 0, new_down, down)
    xy = np.column_stack((ids % width, ids // width))*pitch
    incoming, outgoing = xy[nodes]-xy[up], xy[down]-xy[nodes]
    li, lo = np.linalg.norm(incoming, axis=1), np.linalg.norm(outgoing, axis=1)
    incoming /= np.maximum(1., li[:, None])
    outgoing /= np.maximum(1., lo[:, None])
    cross = incoming[:, 0]*outgoing[:, 1]-incoming[:, 1]*outgoing[:, 0]
    tangent = incoming+outgoing
    tangent /= np.maximum(1.e-12, np.linalg.norm(tangent, axis=1))[:, None]
    outward = np.column_stack((tangent[:, 1], -tangent[:, 0]))*np.sign(cross)[:, None]
    z = model.surface_m.ravel()
    resistance = model.resistance().ravel()
    previous, current = model.bank_credit, {}
    events = 0
    for index, n in enumerate(nodes):
        if abs(cross[index]) < .025:
            continue
        r, c = divmod(int(n), width)
        chosen, best = -1, .45
        for dy, dx in ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)):
            y, x = r+dy, c+dx
            if not (0 <= y < model.shape[0] and 0 <= x < width):
                continue
            j = y*width+x
            score = (dx*outward[index, 0]+dy*outward[index, 1])/np.hypot(dx, dy)
            if score > best and not model.fixed[y, x] and z[j] > z[n]+2.:
                chosen, best = j, score
        if chosen < 0:
            continue
        j = chosen
        key = (int(n), j)
        curvature = abs(cross[index])/max(pitch, .5*(li[index]+lo[index]))
        distance = np.linalg.norm(xy[n]-xy[target[n]])
        slope = max(0., (z[n]-z[target[n]])/distance)
        depth = .4*(discharge[n]/31557600.)**.35
        # Same material coordinates govern incision and lateral resistance.
        lateral = lateral_k*area[n]*slope*curvature/resistance[j]
        credit = previous.get(key, 0.)+lateral*depth*pitch*duration_years
        height = z[j]-z[target[n]]
        weak = resistance[j] < 2.5
        trigger_height = depth+max(0., z[n]-z[target[n]]) if weak else height
        threshold = pitch*pitch*max(.02, trigger_height)
        if credit < threshold:
            current[key] = credit
            continue
        y, x = divmod(j, width)
        loose = min(model.cover_m[y, x], height)
        hard = height-loose
        released = (hard+loose*model.solid_fraction)*pitch*pitch
        model.cover_m[y, x] -= loose
        model.bedrock_m[y, x] -= hard
        model.pending_solid_m3.ravel()[n] += released
        model.ledger.bank_m3 += released
        # Multiple channels may border one rock nose. Subsequent events see
        # its current elevation and cannot remove the original column twice.
        z[j] -= height
        events += 1
    model.bank_credit = current
    model.check()
    return events
