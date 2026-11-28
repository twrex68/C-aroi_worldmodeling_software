"""Keep the drawn summit while bending and opening the mountain's tributary valleys."""

import numpy as np

from world_model.evidence.ht35.landform import eased, gradnoise, rock
from world_model.evidence.ph37.lone import seated_lone, wrap


def dissect(radius, angle, physical_radius, seed):
    rng = np.random.default_rng(seed)
    azimuths = np.arange(11) * (2. * np.pi / 11.) + rng.uniform(-.22, .22, 11)
    ravine = np.zeros_like(radius)
    for azimuth in azimuths:
        phase, long_bend = rng.uniform(-np.pi, np.pi), rng.uniform(.057, .20)
        short_bend = rng.uniform(.016, .042)
        mouth_bearing = (azimuth + long_bend * np.sin(radius * 7.9 + phase) +
                         short_bend * np.sin(radius * 24.1 - phase))
        begin = rng.uniform(.19, .42)
        established = eased((radius - begin) / .33)
        distance = physical_radius * wrap(angle - mouth_bearing)
        width = rng.uniform(.53, 1.12) * (.59 + 1.24 * eased(radius / 1.17))
        depth = rng.uniform(.073, .158)
        trunk = established * depth * np.exp(-np.square(distance / width))
        # A ravine stays open downhill. The whole mountain profile supplies
        # its fade into the apron, so there is no artificial lip at its mouth.
        ravine += (1. - ravine) * trunk
        for side in (-1., 1.):
            head = begin + rng.uniform(.055, .19)
            fork_join = rng.uniform(max(.57, head + .14), .86)
            apart = eased((fork_join - radius) / (fork_join - head))
            fork_bearing = mouth_bearing + side * rng.uniform(.07, .24) * apart
            fork_bearing += .024 * np.sin(radius * 19.6 + phase * side) * apart
            distance = physical_radius * wrap(angle - fork_bearing)
            inlet = eased((radius - head) / .18) * eased((fork_join - radius) / .12)
            tributary = inlet * depth * .48 * np.exp(-np.square(distance / (width * .63)))
            ravine += (1. - ravine) * tributary
    return np.clip(ravine, 0., .27)


def revised_lone(shape, y_km, x_km, base_m, interior_km):
    """Evaluate relief through meandering incisions. Keep the dominant peak at the drawn core."""
    y, x = np.broadcast_arrays(y_km, x_km)
    base = np.broadcast_to(base_m, y.shape)
    clearance = np.broadcast_to(interior_km, y.shape)
    dy, dx = y - shape.center_yx_km[0], x - shape.center_yx_km[1]
    c, s = np.cos(shape.bearing_rad), np.sin(shape.bearing_rad)
    A, B = shape.axes_km
    physical = np.hypot(dy, dx)
    r0 = np.hypot((c * dy + s * dx) / A, (-s * dy + c * dx) / B)
    radius_km = np.sqrt(A * B)
    # Curved bedrock structures vary at intermediate wavelengths across the
    # slope. Taper all coordinate deformation out at the held summit.
    moving = eased(r0 / .30)
    warp_y = (2.83 * gradnoise(y, x, 9.7, .44, shape.seed + 13) +
              .94 * gradnoise(y, x, 3.83, -.57, shape.seed + 81) +
              .28 * gradnoise(y, x, 1.37, .91, shape.seed + 113))
    warp_x = (2.52 * gradnoise(y, x, 8.4, -.81, shape.seed + 51) +
              .86 * gradnoise(y, x, 3.06, .47, shape.seed + 37) +
              .31 * gradnoise(y, x, 1.18, -.49, shape.seed + 157))
    dy += moving * warp_y
    dx += moving * warp_x
    a, b = (c * dy + s * dx) / A, (-s * dy + c * dx) / B
    angle = np.arctan2(b, a)
    warp = 1. + .092 * np.sin(3. * angle + .44) + .052 * np.sin(5. * angle - .83) + .032 * np.sin(8. * angle + .68)
    radius = np.hypot(a, b) * warp
    surface = np.exp(-2.19 * radius**1.47)
    edge = eased((clearance + min(1., .035 * radius_km)) / max(1.e-6, .34 * radius_km))
    fine = (.0049 * rock(y, x) + .145 * gradnoise(y, x, max(.35, .054 * radius_km), .66, shape.seed + 31))
    incisions = dissect(radius, angle, physical, shape.seed)
    envelope = np.clip(edge * surface * (1. + moving * (.29 * fine - incisions)), 0., 1.)
    envelope = np.minimum(envelope, np.exp(-1.05 * r0**1.52))
    if np.any((base >= shape.peak_m) & (envelope > .5)):
        raise ValueError("The carried regional base reaches the exact revised summit")
    return base + np.maximum(0., shape.peak_m - base) * envelope


def revise_original(shape, y, x, raw, clearance):
    """Replace only e₁ in the saved linear seated-lone mix b + (peak - b) * e₁."""
    old = seated_lone(shape, y, x, 0., clearance) / shape.peak_m
    new = revised_lone(shape, y, x, 0., clearance) / shape.peak_m
    transparent = old < 1.
    remaining = np.zeros_like(old)
    np.divide(shape.peak_m - raw, 1. - old, out=remaining, where=transparent)
    revised = raw + remaining * (new - old)
    revised[~transparent] = shape.peak_m
    return revised
