"""Seat a drawn lone mountain on the local land, with converging bedrock ravines."""

from dataclasses import dataclass

import numpy as np

from world_model.evidence.ht35.landform import eased, gradnoise, rock


@dataclass(frozen=True)
class LoneShape:
    center_yx_km: tuple[float, float]
    axes_km: tuple[float, float]
    bearing_rad: float
    peak_m: float
    tier_cap_m: float
    seed: int

    def __post_init__(self):
        if min(self.axes_km) <= 0.0 or not 0.0 < self.peak_m <= self.tier_cap_m:
            raise ValueError('Lone relief needs positive physical axes and a peak within its tier')


def wrap(angle):
    return (angle + np.pi) % (2. * np.pi) - np.pi


def ravines(radius, angle, physical_radius, seed):
    """Curve two sizes of ravine and join subordinate arms smoothly to their receiving trunks."""
    rng = np.random.default_rng(seed)
    n = 13
    azimuths = np.arange(n) * 2. * np.pi / n + rng.uniform(-.17, .17, n)
    strongest = np.zeros_like(radius)
    for bearing in azimuths:
        phase, bend = rng.uniform(-np.pi, np.pi), rng.uniform(.045, .16)
        head = rng.uniform(.19, .43)
        reach = rng.uniform(.81, 1.20)
        trunk = bearing + bend * np.sin(radius * 5.8 + phase) + .052 * np.sin(radius * 12.1 - phase)
        opening = eased((radius - head) / .24) * eased((reach - radius) / .33)
        axis = physical_radius * wrap(angle - trunk)
        width = rng.uniform(.32, .87) * (.48 + 1.58 * eased(radius / 1.18))
        depth = rng.uniform(.12, .31)
        valley = opening * depth * np.exp(-np.square(axis / width))
        strongest = np.maximum(strongest, valley)
        tip = head + rng.uniform(.04, .16)
        join = rng.uniform(max(.56, tip + .13), .86)
        side = rng.choice((-1., 1.))
        fork = trunk + side * rng.uniform(.075, .24) * eased((join - radius) / (join - tip))
        fork += .025 * np.sin(radius * 16. + phase) * eased((join - radius) / .14)
        branch = (eased((radius - tip) / .11) * eased((join - radius) / .065) * depth * .51
                  * np.exp(-np.square(physical_radius * wrap(angle - fork) / (width * .55))))
        strongest = np.maximum(strongest, branch)
    return strongest


def seated_lone(shape, y_km, x_km, base_m, interior_km):
    """Evaluate the summit and relief at final sample positions over an existing bed.

    `interior_km` is a continuous signed distance to the mapped mountain footprint.
    The input base already carries authored regional height and hydrology.
    """
    y, x = np.broadcast_arrays(y_km, x_km)
    base = np.broadcast_to(base_m, y.shape)
    clearance = np.broadcast_to(interior_km, y.shape)
    dy = y - shape.center_yx_km[0]
    dx = x - shape.center_yx_km[1]
    c, s = np.cos(shape.bearing_rad), np.sin(shape.bearing_rad)
    a = (c * dy + s * dx) / shape.axes_km[0]
    b = (-s * dy + c * dx) / shape.axes_km[1]
    polar = np.arctan2(b, a)
    r0 = np.hypot(a, b)
    physical = np.hypot(dy, dx)
    radius_km = float(np.sqrt(np.prod(shape.axes_km)))
    warp = (1. + .092 * np.sin(3. * polar + .44) + .052 * np.sin(5. * polar - .83)
            + .032 * np.sin(8. * polar + .68))
    r = r0 * warp
    peakward = np.exp(-2.19 * r**1.47)
    flank = eased((clearance + min(1., .035 * radius_km)) / max(1.e-6, .34 * radius_km))
    summit_guard = eased(r / .23)
    fine = (.0046 * rock(y, x) + .128 * gradnoise(y, x, max(.35, .054 * radius_km), .66, shape.seed + 31))
    network = ravines(r, polar, physical, shape.seed)
    envelope = np.clip(flank * peakward * (1. + summit_guard * (.30 * fine - network)), 0., 1.)
    envelope = np.minimum(envelope, np.exp(-1.05 * r0**1.52))
    # Any base above the summit is an unresolved constraint conflict, not permission to lower it.
    if np.any((base >= shape.peak_m) & (envelope > .5)):
        raise ValueError('The carried regional base reaches the selected lone summit')
    return base + np.maximum(0., shape.peak_m - base) * envelope
