"""Cull valley segments using bounds that preserve the original height and nearest-distance equations."""

from contextlib import contextmanager

import numpy as np

from world_model.evidence.ht35 import landform

_evaluate = landform.contribution
_PAD = 1.e-9


def extrema_sides(distance, hill, rough, ice, choose):
    """Bound hill/ordinary sides using their linear dependence on the hill weight."""
    gentle = 1.15 * distance + 2.1 * np.log1p((distance / .82)**1.55)
    valley = 13. * distance + 12. * np.log1p((distance / .72)**1.75)
    valley = 88. * np.tanh(valley / 88.)
    rugged = 68. * np.tanh((8. * distance + 4.4 * np.log1p((distance / .7)**2)) / 68.)
    ice_sides = 76. * np.tanh((9. * distance + 5.2 * distance**2) / 76.)
    mild = gentle + rough * rugged + ice * ice_sides
    sides_a = hill[0] * valley + (1. - hill[0]) * mild
    sides_b = hill[1] * valley + (1. - hill[1]) * mild
    return choose(sides_a, sides_b)


def bounded_contribution(pos, ids, starts, vectors, squared, z0, dz, width, depth, head,
                         wchange, dchange, hchange, active, rough, glacial, resistance):
    if len(ids) > 2:
        center = .5 * (np.min(pos, axis=0) + np.max(pos, axis=0))
        radius = float(np.max(np.linalg.norm(pos - center, axis=1)))
        offsets = center - starts[ids]
        arc = vectors[ids]
        param = np.clip(np.sum(offsets * arc, axis=1) / squared[ids], 0., 1.)
        center_distance = np.linalg.norm(offsets - param[:, None] * arc, axis=1)
        # The distance to a segment is 1-Lipschitz across a cell patch.
        near = np.maximum(0., center_distance - radius - _PAD)
        far = center_distance + radius + _PAD
        h = (float(np.min(active)), float(np.max(active)))
        lo_z = z0[ids] + np.minimum(0., dz[ids])
        hi_z = z0[ids] + np.maximum(0., dz[ids])
        low = lo_z + float(np.min(resistance)) * extrema_sides(
            near, h, float(np.min(rough)), float(np.min(glacial)), np.minimum)
        high = hi_z + float(np.max(resistance)) * extrema_sides(
            far, h, float(np.max(rough)), float(np.max(glacial)), np.maximum)
        # The additional shape terms are nonnegative. Only their upper bounds
        # are needed to bound the best winner available to every sample.
        min_width = np.maximum(.001, width[ids] + np.minimum(0., wchange[ids]))
        max_depth = depth[ids] + np.maximum(0., dchange[ids])
        min_head = head[ids] + np.minimum(0., hchange[ids])
        bank = max_depth * (-np.expm1(-np.minimum(64., (far / min_width)**1.72)))
        starts_of_valleys = 9.5 * (1. - min_head) * np.log1p((far / .44)**2)
        # hill + .60*rough*(1-hill) + .40*glacial*(1-hill) is at most one.
        high += bank + starts_of_valleys
        keep = (near <= np.min(far) + _PAD) | (low <= np.min(high) + _PAD)
        ids = ids[keep]
    return _evaluate(pos, ids, starts, vectors, squared, z0, dz, width, depth, head,
                     wchange, dchange, hchange, active, rough, glacial, resistance)


@contextmanager
def conservative_curve_bounds():
    """Use the previous constructor unchanged except for its candidate evaluation callback."""
    original = landform.contribution
    landform.contribution = bounded_contribution
    try:
        yield
    finally:
        landform.contribution = original
