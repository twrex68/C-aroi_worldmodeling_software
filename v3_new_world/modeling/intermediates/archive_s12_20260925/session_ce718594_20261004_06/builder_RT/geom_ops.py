"""geom_ops.py -- direction-word parsing and ray-casting against a sheet's land/sea or
lake/fjord mask. Used to (a) resolve the author's direction claims to a real coastline/lake/fjord
point for the verification-plate arrows, and (b) supply geometric evidence for the ambiguous
double-mention basins (ruled "resolved by geometry" in R127-2 item 2, and the two further
instances this builder found). [PROPOSED] wherever a reading is inferred rather than stated.

Pixel convention confirmed against candidates_by_continent.json: increasing row (y) = decreasing
latitude (south), increasing column (x) = increasing longitude (east) -- standard raster/image
convention, true on every sheet checked (ela_tarem, kal_torith both confirmed). Bearing math below
uses this convention directly in pixel space; it is not geodesically exact near the poles but is
adequate for picking an 8-way compass direction and an illustrative arrow endpoint, which is all
either use needs.
"""
import math

import numpy as np

# compass angle (deg, 0=N,90=E,180=S,270=W), matching (dy,dx) = (-cos(a), sin(a))
_BASE_ANGLE = {"north": 0, "east": 90, "south": 180, "west": 270}


def direction_to_angle(word):
    """Parse a direction phrase from R127's text into a compass bearing in degrees, or None if
    the phrase names no direction (e.g. a bare lake/bay reference). Handles the forms actually
    used: single words, 'X/Y' and 'X and Y' two-word compounds (e.g. 'south/west', 'north and
    east'), and the two-word-no-conjunction form ('north east', 'south west')."""
    if not word:
        return None
    w = word.lower().replace(" and ", "/").replace(" ", "")
    # direct compass word already (northeast, southwest, ...)
    compass8 = {"north": 0, "northeast": 45, "east": 90, "southeast": 135,
                "south": 180, "southwest": 225, "west": 270, "northwest": 315}
    if w in compass8:
        return compass8[w]
    parts = [p for p in w.split("/") if p]
    angles = [_BASE_ANGLE[p] for p in parts if p in _BASE_ANGLE]
    if not angles:
        return None
    if len(angles) == 1:
        return angles[0]
    # circular mean of two base directions (always <=90 deg apart for the N/E/S/W vocabulary used)
    rad = [math.radians(a) for a in angles]
    sy = sum(math.sin(r) for r in rad) / len(rad)
    sx = sum(math.cos(r) for r in rad) / len(rad)
    return math.degrees(math.atan2(sy, sx)) % 360


def angle_to_compass8(angle_deg):
    if angle_deg is None:
        return None
    names = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    idx = int(((angle_deg + 22.5) % 360) // 45)
    return names[idx]


def angle_to_dydx(angle_deg):
    """Unit (dy, dx) step for a compass bearing, in the raster's (row, col) pixel convention."""
    rad = math.radians(angle_deg)
    dx = math.sin(rad)
    dy = -math.cos(rad)
    return dy, dx


def cast_ray(target_mask, sink_y, sink_x, angle_deg, max_dist_px, step_px=2.0):
    """Walk from (sink_y, sink_x) along angle_deg until target_mask is True or max_dist_px is
    exceeded / the ray leaves the array. Returns dict(hit, y, x, dist_px) -- hit=False means no
    target pixel was found within max_dist_px (the direction is not geometrically supported, or
    the target lies further than the search radius)."""
    H, W = target_mask.shape
    dy, dx = angle_to_dydx(angle_deg)
    n_steps = int(max_dist_px / step_px)
    for i in range(1, n_steps + 1):
        y = sink_y + dy * i * step_px
        x = sink_x + dx * i * step_px
        yi, xi = int(round(y)), int(round(x))
        if yi < 0 or yi >= H or xi < 0 or xi >= W:
            return dict(hit=False, y=None, x=None, dist_px=None, reason="left sheet bounds")
        if target_mask[yi, xi]:
            return dict(hit=True, y=yi, x=xi, dist_px=round(i * step_px, 1), reason="ok")
    return dict(hit=False, y=None, x=None, dist_px=None, reason=f"no hit within {max_dist_px:.0f}px")


def cast_cone(target_mask, sink_y, sink_x, angle_deg, max_dist_px, spread_deg=40, n_rays=7,
              step_px=2.0):
    """Like cast_ray, but tries n_rays angles spread evenly across +/-spread_deg around angle_deg
    and returns the CLOSEST hit among them (with which sub-angle found it). This treats the
    author's compass word as a general heading, not an exact bearing -- a single straight ray from
    a sink deep in mountainous terrain quite often leaves the sheet before reaching a lake/coast
    that is in roughly, but not exactly, that direction. [PROPOSED relaxation of the ray-cast
    method; still direction-word evidence, not a free-form nearest-anything search.]"""
    if target_mask is None or angle_deg is None:
        return dict(hit=False, y=None, x=None, dist_px=None, reason="no mask or no direction")
    best = None
    for k in range(n_rays):
        off = -spread_deg + 2 * spread_deg * k / (n_rays - 1) if n_rays > 1 else 0.0
        a = (angle_deg + off) % 360
        hit = cast_ray(target_mask, sink_y, sink_x, a, max_dist_px, step_px)
        if hit["hit"] and (best is None or hit["dist_px"] < best["dist_px"]):
            best = dict(hit, tried_angle_deg=round(a, 1), offset_deg=round(off, 1))
    if best is None:
        return dict(hit=False, y=None, x=None, dist_px=None,
                     reason=f"no hit within {max_dist_px:.0f}px across a +/-{spread_deg:.0f} deg cone")
    return best


def nearest_true(mask, sink_y, sink_x, max_dist_px=None):
    """Nearest True pixel to (sink_y, sink_x) by brute-force on a cropped window (mask is small
    enough, or max_dist_px bounds the window) -- used for 'the lake'/'the bay' with NO direction
    word, where we just want the closest candidate water body."""
    H, W = mask.shape
    if max_dist_px is None:
        max_dist_px = max(H, W)
    y0, y1 = max(0, int(sink_y - max_dist_px)), min(H, int(sink_y + max_dist_px) + 1)
    x0, x1 = max(0, int(sink_x - max_dist_px)), min(W, int(sink_x + max_dist_px) + 1)
    sub = mask[y0:y1, x0:x1]
    ys, xs = np.nonzero(sub)
    if len(ys) == 0:
        return dict(hit=False)
    d2 = (ys + y0 - sink_y) ** 2 + (xs + x0 - sink_x) ** 2
    k = np.argmin(d2)
    return dict(hit=True, y=int(ys[k] + y0), x=int(xs[k] + x0), dist_px=round(float(d2[k]) ** 0.5, 1))


def bearing_between(y0, x0, y1, x1):
    """Compass bearing (deg) from point0 to point1 in (row,col) pixel space."""
    dy, dx = (y1 - y0), (x1 - x0)
    ang = math.degrees(math.atan2(dx, -dy)) % 360
    return ang
