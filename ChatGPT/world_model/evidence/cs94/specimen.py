"""A native analytical plateau with a prescribed, graded branching canyon system."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import traceback

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import rasterio
from rasterio.transform import from_origin
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter, label, map_coordinates, minimum_filter
from scipy.spatial import cKDTree


CELL_KM = 0.05
FRAMES = (256, 512)
HALO = 12

# Local engineering coordinates and relief only. The outline carries a main cap,
# several forelands between embayments and one detached remnant.
RIMS = (
    ((-16, 16), (-5, 15), (3.4, 14.6), (7.25, 11.8), (6.4, 9.4), (7.2, 8.1),
     (8.85, 7.7), (9.18, 5.5), (7.95, 4.1), (7.07, 3.55), (7.5, 2.29),
     (6.3, 1.23), (6.1, -0.45), (7.32, -1.75), (6.40, -3.1), (4.65, -3.78),
     (4.9, -5.4), (3.3, -6.06), (3.04, -7.7), (3.42, -9.4), (1.7, -10.12),
     (-0.3, -10.24), (-2.03, -12.17), (-4.78, -11.1), (-7.44, -10.92),
     (-11.6, -13.6), (-16, -12.8)),
    ((8.3, 0.65), (9.4, 1.7), (10.44, 1.3), (11.2, 0.12), (10.8, -1.3),
     (9.8, -1.5), (9.01, -0.93)),
    ((7.9, -4.45), (8.58, -4.05), (9.15, -4.75), (8.97, -5.64),
     (8.01, -5.41), (7.65, -5.0)),
)


def smoothstep(start, end, value):
    t = np.clip((value - start) / (end - start), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def value_field(x, y, spacing, seed):
    """World-indexed deterministic interpolation, used only for material variation."""
    i = np.floor(x / spacing).astype(np.int64)
    j = np.floor(y / spacing).astype(np.int64)
    fx = smoothstep(0, 1, x / spacing - i)
    fy = smoothstep(0, 1, y / spacing - j)

    def lattice(a, b):
        bits = (a * 374761393 + b * 668265263 + seed * 1274126177).astype(np.uint64)
        bits = (bits ^ (bits >> 13)) * np.uint64(1274126177)
        return ((bits ^ (bits >> 16)) & 0xFFFFFFFF).astype(float) / 2147483647.5 - 1

    north = (1 - fx) * lattice(i, j) + fx * lattice(i + 1, j)
    south = (1 - fx) * lattice(i, j + 1) + fx * lattice(i + 1, j + 1)
    return (1 - fy) * north + fy * south


@dataclass
class Channel:
    name: str
    parent: str | None
    xy: np.ndarray
    grades: np.ndarray
    widths: np.ndarray
    scale: float
    handedness: float

    def __post_init__(self):
        self.knots = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.xy, axis=0), axis=1))]
        self.curve = CubicSpline(self.knots, self.xy, axis=0, bc_type="natural")
        self.grade = PchipInterpolator(self.knots, self.grades)
        self.width = PchipInterpolator(self.knots, self.widths)
        self.stations = np.linspace(0, self.knots[-1], int(self.knots[-1] / .022) + 1)
        self.trace = self.curve(self.stations)


def channels():
    trunk = Channel(
        "trunk", None,
        np.asarray(((-10.2, 10.5), (-8.15, 8.15), (-6.53, 6.08), (-4.63, 5.86),
                    (-3.05, 3.35), (-3.62, 1.55), (-1.54, .35), (.38, .14),
                    (1.76, -1.24), (1.45, -2.53), (2.35, -4.11), (4.26, -5.24),
                    (4.67, -7.05), (6.10, -8.83), (9.76, -11.42), (13.9, -13.8))),
        np.asarray((1030, 871, 773, 735, 694, 658, 615, 580, 543, 504, 457, 409, 363, 314, 259, 219)),
        np.asarray((.46, 1.58, 2.05, 2.15, 1.65, 2.53, 2.14, 1.75,
                    2.38, 2.15, 1.83, 2.54, 2.75, 3.06, 3.5, 3.9)), 1, .24,
    )
    named = {trunk.name: trunk}

    def branch(name, parent, junction, points, heights, widths, scale, handedness):
        receiving = named[parent]
        named[name] = Channel(
            name, parent, np.vstack((points, receiving.xy[junction])),
            np.asarray((*heights, receiving.grades[junction])),
            np.asarray(widths), scale, handedness,
        )

    branch("north branch", "trunk", 4,
           [(2.65, 11.1), (1.24, 9.8), (1.38, 8.41), (-.8, 6.75), (-.89, 4.68)],
           [1110, 1004, 934, 843, 777], [.42, 1.12, 1.36, 1.63, 1.59, .84], .67, -.39)
    branch("upper arm", "north branch", 3,
           [(-4.2, 11.2), (-3.15, 10.51), (-3.32, 9.15), (-2.09, 8.28)],
           [1115, 1016, 950, 904], [.25, .76, .83, .68, .45], .37, .43)
    branch("west branch", "trunk", 7,
           [(-12.31, 1.6), (-9.92, 1.33), (-8.79, -.14), (-7.44, -1.19),
            (-5.84, -2.05), (-3.59, -2.47), (-2.3, -1.56), (-.98, -1.31)],
           [1125, 1001, 903, 827, 773, 736, 690, 653],
           [.49, 1.17, 1.55, 1.49, 1.92, 1.61, 1.48, 1.31, 1.16], .78, .27)
    branch("fork of west branch", "west branch", 4,
           [(-8.57, -6.78), (-7.34, -5.62), (-7.6, -4.33), (-6.33, -3.39)],
           [1130, 1015, 936, 858], [.29, .94, .83, .94, .65], .39, -.52)
    branch("south branch", "trunk", 10,
           [(-4.65, -7.61), (-3.36, -6.41), (-1.49, -6.13), (-.43, -5.02), (.83, -5.1)],
           [1080, 920, 786, 680, 571], [.38, 1.20, 1.43, 1.18, 1.37, .91], .61, .52)
    branch("short south arm", "south branch", 2,
           [(-1.63, -9.54), (-1.19, -8.33), (-1.96, -7.31)],
           [1075, 994, 894], [.23, .66, .63, .48], .31, -.33)
    branch("east branch", "trunk", 8,
           [(5.82, 6.9), (4.51, 5.45), (4.99, 3.65), (3.46, 2.84), (2.34, 1.3), (2.97, -.38)],
           [1050, 926, 833, 763, 700, 620], [.32, 1.05, 1.55, 1.32, 1.28, 1.04, .75], .52, -.55)
    branch("east spur recess", "east branch", 3,
           [(6.43, 2.21), (5.39, 2.52), (4.55, 2.31)],
           [1050, 958, 860], [.17, .69, .64, .51], .24, .62)
    branch("inner reentrant", "trunk", 5,
           [(-7.5, 4.34), (-6.18, 3.67), (-5.52, 2.5)],
           [1080, 931, 804], [.2, .72, .82, .54], .31, .50)
    branch("west slot", "west branch", 2,
           [(-8.3, 2.91), (-8.63, 1.92), (-8.31, 1.21)],
           [1040, 1012, 965], [.10, .30, .37, .44], .22, -.44)
    branch("trunk west recess", "trunk", 6,
           [(-5.83, -.12), (-4.96, .23), (-4.45, -.11), (-3.04, -.38)],
           [1104, 1040, 948, 771], [.10, .34, .42, .58, .62], .20, -.61)
    branch("south rim slot", "south branch", 1,
           [(-4.69, -5.4), (-4.12, -5.59), (-4.23, -6.11)],
           [1116, 1050, 988], [.12, .30, .35, .39], .22, .46)
    branch("lower trunk spur", "trunk", 12,
           [(2.32, -8.1), (2.66, -7.7), (3.45, -7.37)],
           [884, 709, 526], [.12, .39, .54, .56], .28, -.39)
    return list(named.values())


def closest_segment(stations, trace, tree, points):
    _, near = tree.query(points)
    starts = np.clip(near[:, None] + np.asarray([-2, -1, 0, 1]), 0, len(trace) - 2)
    delta = trace[starts + 1] - trace[starts]
    offset = points[:, None, :] - trace[starts]
    t = np.clip(np.sum(offset * delta, axis=-1) / np.sum(delta * delta, axis=-1), 0, 1)
    vectors = offset - t[..., None] * delta
    squared_distances = np.sum(vectors * vectors, axis=-1)
    best = np.argmin(squared_distances, axis=1)
    rows = np.arange(len(points))
    start = starts[rows, best]
    r = t[rows, best]
    direction = delta[rows, best]
    cross = vectors[rows, best]
    side = np.sign(direction[:, 0] * cross[:, 1] - direction[:, 1] * cross[:, 0])
    return (stations[start] + r * (stations[start + 1] - stations[start]),
            np.sqrt(squared_distances[rows, best]), side)


def rim_distance(poly, points):
    closed = np.vstack((poly, poly[0]))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))]
    intervals = np.linspace(0, s[-1], int(s[-1] / .025) + 1)
    curve = CubicSpline(s, closed, axis=0, bc_type="periodic")(intervals)
    # The outline is counterclockwise or clockwise as given. The left or right
    # side sign is fixed by orientation, including at concave bends.
    signed_area = np.sum(closed[:-1, 0] * closed[1:, 1] - closed[:-1, 1] * closed[1:, 0])
    _, distance, side = closest_segment(intervals, curve, cKDTree(curve), points)
    return distance * side * np.sign(signed_area)


@dataclass
class Rock:
    cap: np.ndarray
    upper: np.ndarray
    middle: np.ndarray
    lower: np.ndarray
    retreat: np.ndarray
    fracture: np.ndarray


def stratigraphy(x, y):
    # Shared structural horizons bend across several walls and remnant caps.
    # Small relief is attached to the outcrop rather than painted over all cells.
    bend = 58 * value_field(x, y, 5, 27) + 24 * value_field(x, y, 2.3, 44)
    dip = 3.2 * x + 1.9 * y
    camber = np.zeros_like(x)
    for cx, cy, bearing, length, breadth, relief in (
        (-3.6, 8.4, 30, 4.2, .9, 64), (1.9, 4.1, -13, 4.3, 1.6, 68),
        (-7.4, 2.7, 5, 5.7, .87, 55), (-7.4, -4.6, 24, 4.9, 1.9, 51),
        (-4.3, -8.9, 5, 3.7, 1.8, 68), (2.2, -6.7, 67, 4.5, .7, 40),
        (6.1, 4.4, 30, 5, .6, 42),
    ):
        angle = np.deg2rad(bearing)
        along = (x - cx) * np.cos(angle) + (y - cy) * np.sin(angle)
        across = -(x - cx) * np.sin(angle) + (y - cy) * np.cos(angle)
        camber += relief * np.exp(-((along / length)**2 + (across / breadth)**2))
    cap = (1080 + bend + dip + camber + 15 * value_field(x, y, .95, 18)
           + 6 * value_field(x, y, .23, 24))
    return Rock(
        cap,
        944 + bend + dip + .53 * camber + 22 * value_field(x, y, 3.4, 51),
        762 + bend * .82 + dip + .21 * camber + 43 * value_field(x, y, 4.42, 70),
        641 + bend * .76 + dip + 33 * value_field(x, y, 3.14, 121),
        value_field(x, y, .99, 15),
        .68 * value_field(x + .38 * y, .55 * y, .42, 74)
        + .32 * value_field(x - .46 * y, y, .18, 63),
    )


def cross_section(u, bed, rock, near_floor, width_weight):
    """A lower debris apron, middle rock rib, recess, and cap scarp."""
    relief = np.maximum(rock.cap - bed, 0)
    lo = np.maximum(rock.lower, bed + relief * .21)
    mid = np.maximum(rock.middle, lo + relief * .065)
    upper = np.maximum(mid, rock.upper)
    # Unequal layer thickness and wall position keep benches discontinuous
    # where a resistant horizon loses expression or intersects the floor.
    lower_toe = smoothstep(near_floor, .38 + .11 * width_weight, u)**.72
    rib = smoothstep(.32 + .12 * width_weight, .49 + .17 * width_weight, u)
    weak_wall = smoothstep(.44 + .16 * width_weight, .86 + .08 * width_weight, u)
    cap_scarp = smoothstep(.68 + .15 * width_weight, 1 + .05 * width_weight, u)
    return np.minimum(rock.cap,
                      bed + (lo - bed) * lower_toe + (mid - lo) * rib + (upper - mid) * weak_wall
                      + np.maximum(rock.cap - upper, 0) * cap_scarp)


def smooth_min(a, b, width):
    correction = np.maximum(width - np.abs(a - b), 0) / width
    return np.minimum(a, b) - correction**3 * width / 6


def canyon(channel, east, rock):
    """Sweep bounded across-canyon sections and keep their continuous lower envelope."""
    s = channel.stations
    shape = .93 * channel.width(s) * (.16 + .84 * smoothstep(0, .85 + .6 * channel.scale, s)**.53)
    derivative = channel.curve(s, 1)
    second = channel.curve(s, 2)
    curvature = derivative[:, 0] * second[:, 1] - derivative[:, 1] * second[:, 0]
    asymmetry = channel.handedness + .31 * np.tanh(2.6 * curvature)
    bed = channel.grade(s)
    active = smoothstep(0, 1.5 * channel.scale + .42, s)**1.35
    floor_w = .017 + .016 * channel.scale
    nx, ny = len(east), len(east)
    grid = Rock(**{key: field.reshape(ny, nx) for key, field in vars(rock).items()})
    out = grid.cap.copy()
    position = np.full_like(out, np.inf)
    for index, (x, y) in enumerate(channel.trace):
        if active[index] <= .002:
            continue
        tx, ty = derivative[index] / np.linalg.norm(derivative[index])
        section_width = shape[index]
        along_radius = .15 + .04 * section_width
        across_radius = 2.08 * section_width + CELL_KM
        along_support = 1.45 * along_radius + CELL_KM
        rx = abs(tx) * along_support + abs(ty) * across_radius
        ry = abs(ty) * along_support + abs(tx) * across_radius
        c0, c1 = np.searchsorted(east, [x - rx, x + rx])
        r1, r0 = ny - np.searchsorted(east, [y - ry, y + ry])
        if c0 == c1 or r0 == r1:
            continue
        zone = np.s_[r0:r1, c0:c1]
        dx, dy = east[None, c0:c1] - x, east[::-1][r0:r1, None] - y
        along = dx * tx + dy * ty
        across = dy * tx - dx * ty
        section = Rock(**{key: field[zone] for key, field in vars(grid).items()})
        side = np.sign(across) * smoothstep(0, .22, np.abs(across))
        local_width = section_width * (1 + side * .47 * asymmetry[index])
        u = np.hypot(across / local_width, np.maximum(np.abs(along) - .010, 0) / along_radius)
        retreat = np.clip(section.retreat * (.10 + .15 * channel.scale) + section.fracture * .22, -.25, .23)
        u *= 1 + smoothstep(.17, .8, u) * retreat
        grade = section.cap - np.maximum(section.cap - bed[index], 0) * active[index]
        local = cross_section(u, grade, section, floor_w,
                              .81 * section.retreat + .29 * asymmetry[index] * side)
        floor_variation = (section.fracture * 1.2 + 1.4) * smoothstep(0, floor_w + .035, u)
        local += floor_variation * (1 - smoothstep(.13, .35, u))
        incision_depth = section.cap - grade
        local += (6.8 * section.fracture + 3.1 * section.retreat) * smoothstep(0, 90, incision_depth) * (
            smoothstep(.17, .52, u) * (1 - smoothstep(.64, .99, u)))
        reaches = local < out[zone]
        out[zone][reaches] = local[reaches]
        position[zone][reaches] = u[reaches]
    return out.ravel(), position.ravel()


def specimen(count, network):
    east = (np.arange(count + 2 * HALO) - (count + 2 * HALO - 1) / 2) * CELL_KM
    x, y = np.meshgrid(east, east[::-1])
    x, y = x.ravel(), y.ravel()
    points = np.column_stack((x, y))
    rock = stratigraphy(x, y)
    rim = np.maximum.reduce([rim_distance(np.asarray(poly), points) for poly in RIMS])
    receiver = (396 + 4.1 * y - 5.4 * x + 65 * value_field(x, y, 6.4, 31)
                + 15 * value_field(x, y, 2.15, 32) + 4 * value_field(x, y, .55, 33))
    outer_width = 2.42 + .72 * value_field(x, y, 5.95, 51) + .31 * rock.retreat
    outer_u = 1 + (rim + .17 * rock.fracture + .17 * rock.retreat) / outer_width
    z = cross_section(outer_u, receiver, rock, 0, -.22 + .7 * rock.retreat)
    # Lateral cut is confined to the named canyon network. Outside its walls
    # the cap, remnant and lower receiving terrain remain directly measurable.
    owner = np.zeros(len(z), dtype=np.uint8)
    apron = np.where((outer_u > .12) & (outer_u < .51), .3, 0)
    floor_distance = np.full(len(z), np.inf)
    for idx, channel in enumerate(network, 1):
        candidate, u = canyon(channel, east, rock)
        eligible = (u < 1.14)
        winning = (candidate < z) & eligible
        join = eligible & (rock.cap - candidate > 15) & (rock.cap - z > 15) & (np.abs(candidate - z) < 11)
        union = join | winning
        z[union] = smooth_min(z[union], candidate[union], 11)
        owner[winning] = idx
        apron[winning] = .45 * smoothstep(.15, .26, u[winning]) * (1 - smoothstep(.47, .63, u[winning]))
        floor_distance[winning] = u[winning]

    shape = (len(east), len(east))
    z = z.reshape(shape)
    # Sub-cell to 100 m smoothing is applied only at debris aprons. Native
    # channel floors, benches and resistant cap edges bypass it.
    transport = np.clip(gaussian_filter(z, sigma=1.1) - z, -4.5, 4.5) * apron.reshape(shape)
    interior = np.s_[HALO:-HALO, HALO:-HALO]
    fields = {"z": z + transport, "cap": rock.cap, "upper": rock.upper,
              "middle": rock.middle, "lower": rock.lower, "rim_km": rim, "cap_u": outer_u,
              "owner": owner, "u": floor_distance, "transport": transport}
    return {key: val.reshape(shape)[interior].astype(np.uint8 if key == "owner" else np.float32)
            for key, val in fields.items()}


def sample(field, xy):
    midpoint = (len(field) - 1) / 2
    xy = np.asarray(xy)
    return map_coordinates(field, [midpoint - xy[:, 1] / CELL_KM, midpoint + xy[:, 0] / CELL_KM],
                           order=1, mode="constant", cval=np.nan)


def series_details(z, network):
    rows = []
    for ch in network:
        s = ch.stations[::2]
        xy = ch.curve(s)
        sampled = sample(z, xy)
        modeled = ch.grade(s)
        # The analytical headwall fades from cap into the first floor reach.
        interior = (s >= 1.5 * ch.scale + .42) & np.isfinite(sampled)
        grades = np.diff(sampled[interior]) / (1000 * np.diff(s[interior]))
        difference = sampled[interior] - modeled[interior]
        rows.append({"reach": ch.name, "parent": ch.parent, "length_km": float(ch.knots[-1]),
                     "analyzed_samples": int(interior.sum()),
                     "prescribed_drop_m": float(ch.grades[0] - ch.grades[-1]),
                     "max_local_reversal_m_per_km": float(max(0, 1000 * grades.max())) if grades.size else None,
                     "floor_line_error_p90_m": float(np.percentile(np.abs(difference), 90)) if difference.size else None,
                     "floor_line_max_abs_error_m": float(np.max(np.abs(difference))) if difference.size else None})
    return rows


def tint_relief(z, rgb, azimuth=318, altitude=43):
    gy, gx = np.gradient(gaussian_filter(z.astype(float), .68), 50.0)
    nx, ny = -gx, gy
    n = np.sqrt(nx * nx + ny * ny + 1)
    az, el = np.deg2rad([azimuth, altitude])
    direct = (nx * np.sin(az) * np.cos(el) + ny * np.cos(az) * np.cos(el) + np.sin(el)) / n
    sky = (.43 + .57 / n)
    enclosure = gaussian_filter(z, 5) - z
    light = np.clip(.35 + .66 * np.clip(direct, .05, 1) + .22 * sky
                    - .12 * np.maximum(0, np.tanh(enclosure / 40)), .35, 1.13)
    result = np.clip(rgb * light[..., None], 0, 255)
    return Image.fromarray(result.astype(np.uint8), mode="RGB")


def relief_data(f):
    z = f["z"]
    high, low = smoothstep(420, 1090, z), 1 - smoothstep(390, 820, z)
    ochre = smoothstep(7, 55, f["cap"] - z) * (1 - smoothstep(46, 130, f["cap"] - z))
    rgb = (np.asarray([191, 176, 147]) + high[..., None] * np.asarray([43, 38, 28])
           + low[..., None] * np.asarray([-24, -12, -3]) + ochre[..., None] * np.asarray([18, -7, -18]))
    unit = np.ones_like(z, dtype=np.uint8)
    unit = np.where(z >= f["lower"], 2, unit)
    unit = np.where(z >= f["middle"], 3, unit)
    unit = np.where(z >= f["upper"], 4, unit)
    unit = np.where(f["cap"] - z <= 12, 5, unit)
    unit = np.where((f["cap_u"] < .10) & (f["owner"] == 0), 0, unit)
    unit = np.where((f["u"] < .085) & (f["owner"] > 0), 6, unit)
    colors = np.array([[197, 187, 151], [174, 166, 131], [212, 185, 144], [159, 117, 92],
                       [221, 155, 107], [228, 213, 176], [137, 188, 197]])
    return tint_relief(z, rgb), tint_relief(z, colors[unit]), unit


def map_xy(xy, count, size):
    return [(float((p[0] / CELL_KM + count / 2) * size / count),
             float((count / 2 - p[1] / CELL_KM) * size / count)) for p in xy]


def panel(f, plan, structure, network, out):
    count = len(f["z"])
    size = 768
    plan = plan.resize((size, size), Image.Resampling.BICUBIC)
    structure = structure.resize(plan.size, Image.Resampling.BICUBIC)
    draw = ImageDraw.Draw(structure)
    for idx, channel in enumerate(network):
        draw.line(map_xy(channel.trace[::3], count, size), fill="#332e27", width=2 if idx else 3)
    traces = {"A": [(-6, 1.0), (-.9, 2.68)], "B": [(-2.90, -4.9), (2.6, -1.03)],
              "C": [(4.25, 4.6), (11.95, 4.8)]}
    for name, xy in traces.items():
        p = map_xy(xy, count, size)
        draw.line(p, fill="white", width=2)
        draw.text((p[0][0] - 14, p[0][1] - 14), name, fill="white", stroke_width=1, stroke_fill="#44372c")
    image = Image.new("RGB", (size * 2 + 40, size + 104), "#27231d")
    image.paste(plan, (12, 56))
    image.paste(structure, (28 + size, 56))
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 20)
    small = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15)
    draw.text((12, 16), f"Canyon and mesa | {count * CELL_KM:.1f} km square | Native 50 m", font=font, fill="#f2ead9")
    draw.text((28 + size, 16), "Stratigraphic roles, stream connections and sections", font=font, fill="#f2ead9")
    end = int(2 / (count * CELL_KM) * size)
    draw.line([(22, size+78), (22+end, size+78)], fill="#f2ead9", width=2)
    draw.text((29+end, size+69), "2 km     North up, synthetic local coordinates", font=small, fill="#f2ead9")
    draw.text((28+size, size+69), "Tan cap • red resistance bands • cream and olive aprons • blue floors", font=small, fill="#f2ead9")
    image.save(out / f"review_{count}.png")
    return traces


def render_profiles(f, network, traces, out):
    z = f["z"]
    canvas = Image.new("RGB", (1200, 690), "#f2ead9")
    d = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 21)
    small = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 15)
    d.text((32, 16), "Native sections through canyon walls and external scarp", fill="#29231e", font=font)

    def plot(line, distance, name, idx):
        a, b = 65 + (idx % 2) * 575, 90 + (idx // 2) * 290
        w, h = 510, 208
        for level in (250, 500, 750, 1000, 1250):
            py = b + (1250 - level) * h / 1000
            d.line([(a, py), (a + w, py)], fill="#d3c4ae")
            d.text((a - 41, py - 8), str(level), fill="#51453a", font=small)
        px = a + distance / distance[-1] * w
        py = b + (1250 - line) / 1000 * h
        xy = list(zip(px[np.isfinite(py)], py[np.isfinite(py)]))
        d.line(xy, fill="#723b2b", width=3)
        d.text((a, b - 32), name, fill="#3b3228", font=font)
        d.text((a, b+h+12), "0 km", fill="#564d43", font=small)
        d.text((a+w, b+h+12), f"{distance[-1]:.2f} km", anchor="ra", fill="#564d43", font=small)

    for idx, (name, (start, end)) in enumerate(traces.items()):
        xy = np.linspace(start, end, 240)
        distance = np.linalg.norm(xy - xy[0], axis=1)
        title = {"A": "A  Inner canyon across two cap surfaces", "B": "B  Lower trunk and weak slope",
                 "C": "C  Outer scarp and receiving ground"}[name]
        plot(sample(z, xy), distance, title, idx)
    trunk = network[0]
    plot(sample(z, trunk.trace), trunk.stations, "Trunk  Longitudinal bed", 3)
    d.text((32, 660), "Elevation in metres. Profile dimensions are provisional analytical choices.",
           fill="#564d43", font=small)
    canvas.save(out / "profiles.png")


def write_tif(path, data, tags):
    channels = data[None, ...] if data.ndim == 2 else np.moveaxis(data, -1, 0)
    count, size, _ = channels.shape
    transform = from_origin(-25 * size, 25 * size, 50, 50)
    with rasterio.open(path, "w", driver="GTiff", height=size, width=size, count=count,
                       dtype=data.dtype, transform=transform, compress="deflate") as dst:
        dst.write(channels)
        dst.update_tags(**tags)


def sha(path):
    return hashlib.file_digest(path.open("rb"), "sha256").hexdigest()


def run(out):
    network = channels()
    fields = {n: specimen(n, network) for n in FRAMES}
    report = {
        "scope": "analytical no-world-region structure diagnostic, no Earth raster inputs",
        "native_cell_m": 50,
        "source": {"name": Path(__file__).name, "sha256": sha(Path(__file__))},
        "outputs": {},
        "fixtures": {},
        "source_roles": {
            "wollemi": "kilometre-scale sandstone cap, exterior margin and lower receiving slopes",
            "grand_mesa": "kilometre-scale independently supported cap, compound margin and separate lower slope",
            "flat_tops": "kilometre-scale independently supported cap, erosion margin and lower surface",
        },
        "provisional": "All generated dimensions, stratigraphy, spatial patterns and grades are engineering values.",
        "channel_vertices": [{"reach": ch.name, "parent": ch.parent, "xy_km": ch.xy.tolist(),
                              "grade_m": ch.grades.tolist()} for ch in network],
    }
    for n, f in fields.items():
        plan, structure, units = relief_data(f)
        z = f["z"]
        np.savez_compressed(out / f"fixture_{n}.npz", **f)
        plan.save(out / f"relief_{n}.png")
        tags = {"sampling_m": "50", "frame": "synthetic local metres (no geodetic CRS)", "round": "cs94",
                "worker_sha256": report["source"]["sha256"], "world_cells": "0"}
        if n == max(FRAMES):
            write_tif(out / "elevation_512.tif", z, tags)
            write_tif(out / "relief_512.tif", np.asarray(plan), tags)
        traces = panel(f, plan, structure, network, out)
        core = (f["cap"] - z < 12) & (f["rim_km"] > .03)
        caps, _ = label(core, structure=np.ones((3, 3)))
        tallies = np.sort(np.bincount(caps.ravel())[1:])[::-1]
        minima = z <= minimum_filter(z, size=3)
        minima[[0, -1], :] = False
        minima[:, [0, -1]] = False
        report["fixtures"][n] = {
            "cells": n * n, "side_km": n * CELL_KM, "relief_m": float(np.ptp(z)),
            "large_cap_areas_km2": (tallies[tallies >= 40] * CELL_KM**2).tolist(),
            "structural_role_area_km2": (np.bincount(units.ravel(), minlength=7) * CELL_KM**2).tolist(),
            "local_minima_unconditioned": int(minima.sum()),
            "apron_refinement_max_m": float(np.max(np.abs(f["transport"]))),
            "channels": series_details(z, network),
        }
    render_profiles(fields[512], network, traces, out)
    report["exact_nested_native_overlap"] = all(
        np.array_equal(val, fields[512][key][128:384, 128:384])
        for key, val in fields[256].items()
    )
    if not report["exact_nested_native_overlap"]:
        raise RuntimeError("Nested fields disagree; native geometry cannot depend on a crop edge")
    report["outputs"] = {p.name: {"sha256": sha(p), "bytes": p.stat().st_size}
                         for p in sorted(out.iterdir()) if p.is_file()}
    (out / "MEASURES.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parse = argparse.ArgumentParser(description=__doc__)
    parse.add_argument("--root", type=Path, required=True)
    parse.add_argument("--work", type=Path, required=True)
    parse.add_argument("--out", type=Path, required=True)
    args = parse.parse_args()
    args.out.mkdir()
    try:
        run(args.out)
    except Exception:
        (args.out / "ERROR.txt").write_text(traceback.format_exc(), encoding="utf-8")
        raise
