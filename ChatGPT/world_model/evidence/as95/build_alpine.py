"""Build a sharp-alpine analytical specimen on a synthetic 50 m grid."""

import argparse
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image, ImageDraw, ImageFont
from rasterio.transform import from_origin
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates

from world_model.obligations import declared
from world_model.safe_io import file_identity, write_new_json


CELL = 50.0
SIZES = (401, 601)
ROUND = Path('F:/LP-terrain/ChatGPT/world_model/evidence/as95')


@dataclass(frozen=True)
class Axis:
    name: str
    # East and north in km, stage or crest in m, left and right widths in km.
    knots: tuple
    form: str
    parent: str = ''

    def profiles(self, step=80):
        controls = np.asarray(self.knots, dtype=float).copy()
        controls[:, (0, 1, 3, 4)] *= 1000
        station = np.r_[0, np.cumsum(np.linalg.norm(np.diff(controls[:, :2], axis=0), axis=1))]
        dense = np.unique(np.r_[np.arange(0, station[-1], step), station])
        return PchipInterpolator(station, controls, axis=0)(dense), dense


@dataclass(frozen=True)
class FittedValley:
    axis: Axis
    station: np.ndarray
    stage: np.ndarray

    @property
    def name(self):
        return self.axis.name

    @property
    def form(self):
        return self.axis.form

    @property
    def parent(self):
        return self.axis.parent

    def profiles(self, step=80):
        points, s = self.axis.profiles(step)
        points[:, 2] = np.interp(s, self.station, self.stage)
        return points, s


RIDGES = (
    Axis('main divide', (
        (-5.8, -17, 2310, 3.8, 2.5), (-5, -13, 2460, 3.6, 2.1),
        (-3.8, -10.2, 2740, 3.2, 2.1), (-4.2, -7.8, 2360, 2.9, 2.0),
        (-3.2, -5.5, 3350, 3.7, 2.5), (-2.75, -4.05, 3200, 3.8, 2.35),
        (-3.1, -2.1, 2670, 3.2, 2.2), (-2.2, -0.15, 2620, 2.9, 1.95),
        (-2.7, 1.6, 2980, 3.5, 2.0), (-1.4, 3.45, 3550, 4.0, 2.1),
        (-1.1, 4.6, 3460, 4.1, 2.0), (-1.5, 6.1, 2860, 3.2, 2.0),
        (-0.8, 7.15, 2780, 3.1, 2.15), (-0.6, 9.5, 3260, 3.7, 2.3),
        (-1.35, 11.15, 3040, 3.4, 2.6), (-0.3, 12.8, 2710, 3.0, 2.5),
        (-0.8, 15.3, 2940, 3.5, 2.5), (-1.15, 17, 3040, 3.7, 2.5),
    ), 'divide'),
    Axis('northwest shoulder', (
        (-0.6, 9.5, 3260, 2.1, 2.4), (-3.65, 10.7, 3010, 2.6, 2.2),
        (-5.7, 12.25, 2550, 2.3, 1.7), (-7.5, 12.35, 2675, 1.65, 1.7),
        (-9.5, 13.9, 2170, 1.7, 1.8), (-10.7, 15.8, 1810, 1.8, 1.8),
        (-13.4, 16.7, 1120, 1.7, 2.25),
    ), 'shoulder', 'main divide'),
    Axis('high western spur', (
        (-1.4, 3.45, 3550, 1.55, 2.0), (-3.9, 4.1, 3260, 2.2, 1.7),
        (-5.4, 5.3, 2980, 1.55, 1.7), (-6.8, 6.65, 3115, 1.9, 1.35),
        (-7.9, 6.4, 2420, 1.5, 1.15), (-9.0, 7.2, 1910, 1.35, 1.4),
        (-10.1, 8.9, 1170, 1.2, 1.3),
    ), 'arete', 'main divide'),
    Axis('west spur split', (
        (-5.4, 5.3, 2980, 1.3, 1.3), (-6.55, 3.45, 2680, 1.25, 1.5),
        (-8.1, 2.5, 2480, 1.7, 1.35), (-9.6, 3.25, 1720, 1.3, 1.45),
        (-10.9, 3.05, 1175, 1.4, 1.3),
    ), 'rib', 'high western spur'),
    Axis('central west spur', (
        (-3.1, -2.1, 2670, 1.65, 1.95), (-5.2, -1.8, 2610, 1.7, 1.45),
        (-7.4, -0.65, 2200, 1.65, 1.7), (-9.4, -1.0, 1935, 1.55, 1.6),
        (-11.75, -0.7, 1150, 1.6, 1.55),
    ), 'shoulder', 'main divide'),
    Axis('southwest split ridge', (
        (-3.2, -5.5, 3350, 1.75, 2.3), (-4.85, -5.55, 3130, 1.7, 1.5),
        (-6.6, -5.0, 2730, 1.4, 2.0), (-8.15, -5.65, 2890, 1.45, 1.7),
        (-9.55, -5.8, 2340, 1.9, 1.5), (-10.85, -7.25, 1650, 1.6, 1.35),
        (-12.55, -7.8, 1110, 1.2, 1.65),
    ), 'arete', 'main divide'),
    Axis('southwestern terminal rib', (
        (-5, -13, 2460, 1.6, 1.75), (-7.2, -12.3, 2290, 1.6, 2.05),
        (-9.2, -12.7, 2130, 1.7, 1.9), (-10.65, -11.95, 1660, 1.7, 1.5),
        (-12.45, -12, 1100, 1.45, 1.4),
    ), 'rib', 'main divide'),
    Axis('northeast face spur', (
        (-1.35, 11.15, 3040, 1.3, 1.45), (0.4, 11.85, 2870, 1.25, 1.35),
        (1.6, 11.55, 2780, 1.2, 1.35), (2.25, 12.8, 2220, 1.45, 1.3),
        (3.05, 13.05, 1400, 1.05, 1.4),
    ), 'rib', 'main divide'),
    Axis('north cirque wall', (
        (-0.6, 9.5, 3260, 1.25, 1.3), (0.65, 8.65, 2840, 1.2, 1.45),
        (1.4, 8.9, 2650, 1.25, 1.45), (2.5, 8.3, 2030, 1.0, 1.4),
        (3.7, 7.95, 1260, 1.45, 1.3),
    ), 'arete', 'main divide'),
    Axis('east rock shoulder', (
        (-1.1, 4.6, 3460, 1.65, 1.3), (0.05, 4.95, 3220, 1.4, 1.45),
        (1.65, 4.4, 2840, 1.55, 1.25), (2.35, 3.8, 2150, 1.35, 1.3),
        (3.35, 3.7, 1190, 1.35, 1.3),
    ), 'arete', 'main divide'),
    Axis('east spur split', (
        (1.65, 4.4, 2840, 1.15, 1.25), (2.05, 5.2, 2590, 1.25, 1.20),
        (3.2, 5.55, 1580, 1.0, 1.25), (3.65, 6.45, 1200, 1.0, 1.4),
    ), 'rib', 'east rock shoulder'),
    Axis('lower southeast ridge', (
        (-2.75, -4.05, 3200, 1.4, 1.4), (-0.8, -4.35, 2870, 1.65, 1.4),
        (0.65, -3.7, 2660, 1.55, 1.25), (1.5, -4.5, 2530, 1.4, 1.4),
        (2.9, -4.15, 1990, 1.45, 1.45), (4.9, -4.15, 1280, 1.3, 1.55),
    ), 'shoulder', 'main divide'),
    Axis('low southern rib', (
        (-3.8, -10.2, 2740, 1.6, 1.65), (-2.0, -10.05, 2480, 1.5, 1.5),
        (-0.2, -9.45, 2170, 1.45, 1.5), (1.3, -10.2, 2080, 1.55, 1.6),
        (2.95, -10.5, 1750, 1.8, 1.55), (5.9, -11.4, 1250, 2.2, 2.3),
        (8.0, -12, 930, 1.8, 2.0),
    ), 'shoulder', 'main divide'),
    Axis('terminating eastern flank', (
        (8.2, 16.8, 2320, 2.7, 3.2), (8.9, 13.25, 2140, 2.6, 3.0),
        (7.65, 11.0, 2300, 2.45, 2.8), (7.7, 8.75, 2110, 2.3, 2.3),
        (6.5, 6.6, 1850, 2.0, 2.3), (7.55, 4.6, 1580, 2.3, 2.0),
        (8.05, 2.2, 1240, 2.3, 2.0), (9.2, 0.5, 1040, 1.8, 1.7),
        (10.1, -2.5, 875, 1.4, 2.0),
    ), 'shoulder'),
    Axis('far northeast spur', (
        (7.65, 11.0, 2300, 1.8, 1.75), (10.5, 10.0, 2050, 1.75, 1.5),
        (11.4, 8.4, 1860, 1.85, 1.4), (13.75, 8.8, 1445, 1.6, 1.35),
        (15.9, 7.7, 960, 1.6, 1.9),
    ), 'rib', 'terminating eastern flank'),
    Axis('far western buttress', (
        (-17, 7.4, 1970, 2.4, 2.55), (-15.3, 6.05, 2090, 2.05, 2.5),
        (-13.9, 4.4, 1730, 1.8, 2.2), (-13.4, 2.15, 1805, 2.2, 2.2),
        (-14.15, -1.2, 1580, 2.2, 2.35), (-14.6, -3, 1340, 2.0, 2.1),
        (-16.3, -6.8, 2020, 2.25, 2.5),
    ), 'shoulder'),
    Axis('west glen west rock rib', (
        (-6.8, 6.65, 3115, .62, .76), (-6.55, 7.15, 2875, .57, .51),
        (-6.77, 7.82, 2450, .55, .73), (-7.12, 8.21, 2240, .46, .61),
        (-7.87, 8.7, 1710, .58, .61),
    ), 'rib', 'high western spur'),
    Axis('north cirque upper sill rib', (
        (-0.6, 9.5, 3260, .44, .65), (-0.12, 9.92, 3020, .53, .47),
        (0.31, 9.85, 2970, .51, .47), (0.71, 10.09, 2790, .58, .50),
        (1.03, 9.97, 2400, .42, .43),
    ), 'rib', 'main divide'),
    Axis('upper western glen divide', (
        (-1.5, 6.1, 2860, .50, .59), (-2.2, 6.0, 2750, .64, .58),
        (-3.15, 6.25, 2660, .55, .73), (-3.58, 6.82, 2530, .68, .71),
        (-4.10, 6.85, 2250, .56, .62),
    ), 'shoulder', 'main divide'),
    Axis('east middle chute spur', (
        (-3.1, -2.1, 2670, .82, .94), (-2.4, -2.77, 2650, .73, .78),
        (-1.45, -2.92, 2520, .62, .57), (-0.37, -2.65, 2310, .69, .81),
        (0.43, -1.91, 2000, .68, .75), (1.65, -1.62, 1480, .63, .74),
    ), 'rib', 'main divide'),
    Axis('lateral mouth buttress', (
        (2.9, -4.15, 1990, .73, .82), (2.74, -4.95, 1860, .70, .87),
        (3.26, -5.19, 1700, .65, .74), (3.63, -5.98, 1460, .62, .72),
        (3.98, -6.32, 1335, .66, .91),
    ), 'rib', 'lower southeast ridge'),
    Axis('lower western glen rock rib', (
        (-8.15, -5.65, 2890, .69, .75), (-8.4, -6.4, 2620, .63, .73),
        (-8.28, -6.9, 2510, .67, .68), (-8.64, -7.76, 2100, .67, .80),
        (-9.11, -8.44, 1640, .65, .73),
    ), 'rib', 'southwest split ridge'),
    Axis('west saddle outer rock spur', (
        (-5.2, -1.8, 2610, .73, .84), (-5.66, -2.4, 2460, .82, .64),
        (-6.14, -2.57, 2270, .71, .75), (-6.87, -2.73, 1920, .68, .69),
    ), 'shoulder', 'central west spur'),
)


VALLEYS = (
    Axis('eastern through trough', (
        (5.4, 17, 1480, .69, .56), (4.3, 12.5, 1378, .72, .60),
        (3.7, 10.2, 1303, .55, .45), (4.25, 7.4, 1240, .54, .48),
        (4.55, 5.8, 1203, .64, .55), (4.0, 3.2, 1146, .60, .46),
        (4.15, 1.4, 1094, .72, .62), (4.9, -0.4, 1052, .82, .75),
        (5.65, -3.2, 1012, .89, .78), (6.7, -5.9, 963, .72, .85),
        (8.85, -7.15, 897, .86, .98), (10.4, -8.7, 850, .91, 1.05),
        (12.7, -9.7, 823, .9, .93), (17, -11.35, 780, 1.1, 1.0),
    ), 'trough'),
    Axis('western through valley', (
        (-12.55, 17, 1490, .36, .41), (-11.9, 12.2, 1390, .44, .55),
        (-11.4, 8.5, 1300, .54, .67), (-11.75, 5.9, 1240, .56, .61),
        (-12.0, 2.25, 1190, .48, .54), (-12.55, -1.0, 1134, .52, .62),
        (-12.35, -4.3, 1102, .55, .65), (-13.1, -7.5, 1062, .52, .60),
        (-13.2, -10.8, 1007, .42, .51), (-13.6, -13.85, 962, .48, .55),
        (-14.0, -17.0, 930, .56, .58),
    ), 'trough'),
    Axis('north hanging basin', (
        (0.25, 10.9, 2560, .26, .29), (1.55, 10.35, 2380, .42, .39),
        (2.35, 10.55, 2160, .36, .43), (2.8, 10.25, 1640, .25, .35),
        (3.7, 10.2, 1303, .25, .34),
    ), 'cirque', 'eastern through trough'),
    Axis('east glacial headwater', (
        (-0.5, 6.2, 2480, .35, .38), (0.6, 6.1, 2090, .54, .51),
        (1.3, 6.6, 1860, .53, .45), (2.6, 6.65, 1510, .42, .53),
        (3.05, 7.1, 1380, .40, .45), (4.25, 7.4, 1240, .45, .42),
    ), 'cirque', 'eastern through trough'),
    Axis('lower east ravine', (
        (-1.65, 1.15, 2440, .19, .22), (-0.35, 0.9, 2150, .24, .26),
        (0.4, 1.4, 1970, .30, .30), (1.8, 1.6, 1540, .25, .28),
        (2.95, 2.3, 1260, .35, .41), (4.0, 3.2, 1146, .44, .38),
    ), 'ravine', 'eastern through trough'),
    Axis('south-facing lateral valley', (
        (-2.05, -7.15, 2310, .22, .24), (-0.25, -6.45, 2025, .35, .34),
        (0.7, -6.9, 1870, .39, .37), (2.5, -7.35, 1525, .48, .45),
        (3.85, -6.8, 1320, .52, .54), (5.1, -6.75, 1140, .51, .57),
        (6.7, -5.9, 963, .48, .51),
    ), 'lateral', 'eastern through trough'),
    Axis('opposite wall tributary', (
        (10.4, 6.9, 1380, .19, .22), (10.1, 5.15, 1250, .24, .28),
        (10.0, 3.65, 1150, .27, .31), (10.4, 1.3, 1090, .28, .39),
        (10.65, -1.25, 1055, .35, .38), (9.9, -3.55, 1034, .35, .35),
        (8.2, -4.25, 1000, .34, .40), (6.7, -5.9, 963, .32, .37),
    ), 'lateral', 'eastern through trough'),
    Axis('western cirque and glen', (
        (-2.35, 7.05, 2480, .45, .43), (-3.65, 7.95, 2240, .62, .6),
        (-5.3, 8.1, 1970, .43, .49), (-6.4, 8.65, 1780, .44, .53),
        (-8.4, 9.5, 1500, .55, .56), (-10.0, 9.6, 1370, .57, .64),
        (-11.4, 8.5, 1300, .58, .61),
    ), 'cirque', 'western through valley'),
    Axis('oblique west ravine', (
        (-3.0, 0.15, 2435, .24, .23), (-4.7, 1.7, 2130, .27, .31),
        (-6.75, 1.35, 1810, .38, .40), (-8.2, 1.0, 1570, .33, .40),
        (-9.9, 1.33, 1320, .40, .44), (-12.0, 2.25, 1190, .34, .46),
    ), 'ravine', 'western through valley'),
    Axis('southwestern hanging glen', (
        (-4.85, -3.9, 2640, .29, .30), (-6.6, -3.65, 2250, .37, .31),
        (-7.7, -2.95, 1980, .38, .41), (-9.7, -3.0, 1560, .49, .46),
        (-11.2, -3.35, 1260, .37, .50), (-12.35, -4.3, 1102, .47, .42),
    ), 'lateral', 'western through valley'),
    Axis('southern trough', (
        (-5.25, -8.8, 2200, .33, .45), (-6.85, -8.95, 2000, .45, .55),
        (-8.55, -9.25, 1700, .61, .64), (-10.3, -9.7, 1335, .64, .59),
        (-11.2, -9.6, 1180, .61, .58), (-13.2, -10.8, 1007, .52, .52),
    ), 'lateral', 'western through valley'),
)


def smoothstep(value):
    t = np.clip(value, 0, 1)
    return t * t * (3 - 2 * t)


def construction_envelope(axis, coords, reach, base=None):
    """Combine all relevant spans without nearest-station seams on flanks."""
    line, stations = axis.profiles()
    size = len(coords)
    distance2 = np.full((size, size), np.inf)
    nearest_height = np.zeros((size, size))
    nearest_width = np.zeros((size, size))
    s = np.zeros((size, size))
    envelope = np.full((size, size), 1e6) if base is None else base.copy()
    ridge_power = dict(divide=1.28, arete=1.15, rib=1.37, shoulder=1.62).get(axis.form)
    for index, (start, end) in enumerate(zip(line[:-1], line[1:])):
        xy = np.stack((start[:2], end[:2]))
        ix0, iy0 = np.searchsorted(coords, xy.min(axis=0) - reach)
        ix1, iy1 = np.searchsorted(coords, xy.max(axis=0) + reach, side='right')
        if ix0 == ix1 or iy0 == iy1:
            continue
        rows = slice(iy0, iy1)
        cols = slice(ix0, ix1)
        dx = coords[None, cols] - start[0]
        dy = coords[rows, None] - start[1]
        vx, vy = end[:2] - start[:2]
        vv = vx * vx + vy * vy
        fraction = np.clip((dx * vx + dy * vy) / vv, 0, 1)
        d2 = (dx - fraction * vx) ** 2 + (dy - fraction * vy) ** 2
        cross = (vx * dy - vy * dx) / np.sqrt(vv)
        cross_side = smoothstep(0.5 + cross / 360)
        attrs = [start[col] + fraction * (end[col] - start[col]) for col in (2, 3, 4)]
        height, left, right = attrs
        width = right + cross_side * (left - right)
        station = stations[index] + fraction * (stations[index + 1] - stations[index])
        phase = station / stations[-1]
        d = np.sqrt(d2)
        ratio = d / width
        longitudinal = np.sqrt(np.maximum(d2 - cross * cross, 0))

        region = envelope[rows, cols]
        if base is not None:
            foundation = base[rows, cols]
            rind = (0.84 + 0.29 * np.sin(2 * np.pi * phase - 0.3) ** 2) * ratio ** ridge_power
            decay = 0.77 * np.exp(-rind) + 0.23 * np.exp(-0.49 * ratio ** 2)
            decay *= 1 - smoothstep((ratio - 2.4) / 0.65)
            profile = foundation + np.maximum(height - foundation - 0.48 * longitudinal, 0) * decay
            np.maximum(region, profile, out=region)
        else:
            if axis.form in ('cirque', 'trough'):
                dz = 40 * ratio ** 2 + (0.90 + 0.22 * np.sin(phase * np.pi)) * width * np.maximum(ratio - 0.62, 0) ** 1.46
            else:
                dz = (0.87 + 0.26 * np.cos(phase * np.pi)) * (np.sqrt(d * d + (width * 0.24) ** 2) - width * 0.24)
                dz += 0.24 * width * np.maximum(ratio - 0.8, 0) ** 1.46
            # Longitudinal grade stays local to the span. Clamped ends rise
            # faster in the longitudinal direction than across the valley.
            np.minimum(region, height + dz + 1.05 * longitudinal, out=region)

        best = d2 < distance2[rows, cols]
        np.copyto(distance2[rows, cols], d2, where=best)
        np.copyto(nearest_height[rows, cols], height, where=best)
        np.copyto(nearest_width[rows, cols], width, where=best)
        np.copyto(s[rows, cols], station, where=best)
    return envelope, distance2, nearest_height, nearest_width, s, stations[-1]


def rounded_join(a, b, span):
    overlap = np.maximum(span - np.abs(a - b), 0) / span
    return np.maximum(a, b) + 0.25 * span * overlap ** 2


def ridge_surface(axis, coords, base):
    reach = 3.2 * 1000 * np.asarray(axis.knots)[:, 3:].max()
    support, distance2, _, _, _, _ = construction_envelope(axis, coords, reach, base)
    return support, distance2


def valley_surface(axis, coords):
    cap, dist2, stage, width, s, length = construction_envelope(axis, coords, 5500)
    d = np.sqrt(dist2)
    w = np.maximum(width, CELL)
    floor_rise = 52 * np.minimum(1.35, d / w) ** 2 + 0.22 * np.maximum(d - 0.58 * w, 0)
    influence = 1 - smoothstep((d - 0.39 * w - 75) / (0.67 * w + 260))
    # Headwater floor closes toward the uphill wall beyond the known axis end.
    end = (s == 0) | (s == length)
    influence *= np.where(end, 1 - smoothstep((d - 50) / 350), 1)
    return cap, d, stage + np.where(np.isfinite(d), floor_rise, 0), influence


def refine_rock(z, x, y, crest_guard, floor_guard):
    """Bounded discontinuous rock beds across three existing steep faces."""
    dy, dx = np.gradient(z, CELL)
    slope = np.hypot(dx, dy)
    active = smoothstep((slope - 0.53) / 0.38) * crest_guard * floor_guard
    offset = np.zeros_like(z)
    # Local center E/N, footprint long/short axes, orientation, dip component,
    # and finite bed intersections. Amplitudes and relief offsets are m.
    patches = (
        (790, 5930, 2580, 1080, 0.24, 0.19, ((1470, 12, 65), (1660, -14, 99), (1885, 16, 72), (2190, 21, 122), (2485, -16, 88), (2720, 12, 90))),
        (-4210, 7680, 2260, 1480, -0.36, -0.17, ((1590, 11, 76), (1790, -15, 110), (2170, 20, 102), (2480, -16, 116), (2790, 15, 80))),
        (1870, -5040, 2660, 1250, 0.31, 0.15, ((1425, 9, 57), (1680, -12, 92), (1950, 21, 125), (2160, -14, 76))),
    )
    for x0, y0, a, b, bearing, dip, beds in patches:
        east, north = x - x0, y - y0
        along = np.cos(bearing) * east + np.sin(bearing) * north
        across = -np.sin(bearing) * east + np.cos(bearing) * north
        along_warped = along + 320 * np.sin(across / 590)
        footprint = np.hypot(along_warped / a, across / b)
        weight = 1 - smoothstep((footprint - 0.36) / 0.64)
        bed = z - dip * along + 0.13 * across + 45 * np.sin(along / 780 + across / 540)
        for intercept, amp, width in beds:
            section = (bed - intercept) / width
            offset += weight * amp * (1 - smoothstep(np.abs(section)))
    return z + active * offset


def ridge_scaffold(coords):
    x, y = np.meshgrid(coords, coords)
    # Base slopes to the eastern apron with low-relief regional overlap.
    base = 1005 - 0.0136 * x + 0.013 * y
    base += 56 * np.exp(-((x + 6000) / 8300) ** 2 - ((y - 4200) / 13500) ** 2)
    z = base.copy()
    nearest_crest = np.full(z.shape, np.inf)
    for axis in RIDGES:
        surface, dist2 = ridge_surface(axis, coords, base)
        join = rounded_join(z, surface, 94)
        emergence = smoothstep((surface - base) / 135) * smoothstep((z - base) / 135)
        z = np.maximum(z, surface) + emergence * (join - np.maximum(z, surface))
        nearest_crest = np.minimum(nearest_crest, dist2)
    return z, nearest_crest


def flank_support(axis, coords, terrain):
    """Read the constructed shoulder neighborhoods, with no elevation data input."""
    points, station = axis.profiles(100)
    tangents = np.gradient(points[:, :2], axis=0)
    lengths = np.linalg.norm(tangents, axis=1)
    normal = np.column_stack((-tangents[:, 1] / lengths, tangents[:, 0] / lengths))
    section = np.column_stack((-0.62 * points[:, 4], -0.31 * points[:, 4], np.zeros(len(points)),
                               0.31 * points[:, 3], 0.62 * points[:, 3]))
    east = points[:, 0, None] + normal[:, 0, None] * section
    north = points[:, 1, None] + normal[:, 1, None] * section
    sections = sample(terrain, coords, east, north)
    # All bands inside the inner trough must support a low floor. An 80 m
    # cross-wall contribution is screened out before it can become a levee.
    physical = np.min(sections - np.array([26, 9, 0, 9, 26]), axis=1) - 12
    design = points[:, 2]
    smooth = gaussian_filter1d(np.minimum(physical, design), 2.8, mode='nearest')
    return points, station, np.minimum(smooth, physical)


def fit_valleys(coords, terrain):
    """Fit descending trial floors under the full low-bank scaffold."""
    support = {axis.name: flank_support(axis, coords, terrain) for axis in VALLEYS}
    root_limits = {axis.name: [] for axis in VALLEYS if not axis.parent}
    for axis in VALLEYS:
        if axis.parent:
            points, station, upper = support[axis.name]
            maximum_junction = np.min(upper - .010 * (station[-1] - station))
            root_limits[axis.parent].append((points[-1, :2], maximum_junction))

    resolved = {}
    for axis in VALLEYS:
        points, s, upper = support[axis.name]
        if not axis.parent:
            for xy, limit in root_limits[axis.name]:
                index = int(np.argmin(np.linalg.norm(points[:, :2] - xy, axis=1)))
                # A junction-controlled lowering propagates into a continuous
                # upstream grade, with enough reach to avoid a single-cell lip.
                upper = np.minimum(upper, limit + 0.075 * np.maximum(s[index] - s, 0))
            minimum_gradient = .006
            lower = None
        else:
            parent = resolved[axis.parent]
            parent_points, parent_s = parent.profiles(60)
            index = int(np.argmin(np.linalg.norm(parent_points[:, :2] - points[-1, :2], axis=1)))
            assert np.allclose(parent_points[index, :2], points[-1, :2])
            tail = np.interp(parent_s[index], parent.station, parent.stage)
            minimum_gradient = .010
            lower = tail + minimum_gradient * (s[-1] - s)
            upper = np.minimum(upper, tail + 0.26 * (s[-1] - s))

        grade = np.minimum.accumulate(upper + minimum_gradient * s) - minimum_gradient * s
        grade = np.minimum(grade, gaussian_filter1d(grade, 2.4, mode='nearest'))
        if lower is not None:
            grade = np.maximum(grade, lower)
            grade[-1] = lower[-1]
        assert np.all(np.diff(grade) <= 1e-10)
        resolved[axis.name] = FittedValley(axis, s, grade)
    return tuple(resolved.values())


def build(coords, valleys):
    x, y = np.meshgrid(coords, coords)
    z, nearest_crest = ridge_scaffold(coords)
    parent_support = z.copy()

    near_floor = np.full(z.shape, np.inf)
    valley_fields = []
    for axis in valleys:
        cap, distance, floor, influence = valley_surface(axis, coords)
        valley_fields.append((distance, floor, influence))
        near_floor = np.minimum(near_floor, distance)
        z = -rounded_join(-z, -cap, 92)

    # The fitted floor is supported by the whole shoulder neighborhood.
    # Install the trunks last to retain the receiving level at contacts.
    for distance, floor, influence in reversed(valley_fields):
        z += influence * (np.minimum(floor, parent_support) - z)

    # Local toe transition is on lower concave slopes, away from stage and crest.
    crest_guard = smoothstep((np.sqrt(nearest_crest) - 75) / 125)
    floor_guard = smoothstep((near_floor - 145) / 120)
    smoother = gaussian_filter(z, sigma=1.80, mode='nearest')
    z += (0.18 + 0.82 * crest_guard) * floor_guard * np.clip(smoother - z, -25, 25) * 0.65
    structural = z.copy()
    return refine_rock(z, x, y, crest_guard, floor_guard), structural


def shade(z, azimuth=315):
    dy, dx = np.gradient(z, CELL)
    grad = np.hypot(dx, dy)
    tone = np.empty((*z.shape, 3))
    levels = [720, 1080, 1450, 2000, 2480, 2900, 3550]
    colors = np.asarray([(170, 177, 144), (167, 175, 138), (170, 172, 143),
                         (184, 177, 155), (195, 185, 172), (205, 197, 184), (221, 217, 203)])
    for channel in range(3):
        tone[..., channel] = np.interp(z, levels, colors[:, channel])
    accent = smoothstep((grad - 0.53) / 0.75)
    tone += accent[:, :, None] * np.array([8, 5, 3])
    angle = np.radians(azimuth)
    illum = (-np.sin(angle) * dx - np.cos(angle) * dy + 0.76) / np.sqrt(1 + grad ** 2) / 1.256
    light = np.clip(0.66 + 0.53 * illum, 0.43, 1.20)
    weighted = np.clip(light[:, :, None] * tone, 0, 255)
    weighted[:, :, 2] += 11 * (1 - light)
    return np.rint(weighted).astype(np.uint8)


def sample(z, coords, x, y):
    return map_coordinates(z, np.stack(((y - coords[0]) / CELL, (x - coords[0]) / CELL)), order=1, mode='nearest')


def save_raster(path, data, coords):
    north_first = np.flip(data, axis=-2)
    with rasterio.open(
        path, 'w', driver='GTiff', height=len(coords), width=len(coords),
        count=data.shape[0], dtype=data.dtype, compress='deflate',
        transform=from_origin(coords[0] - CELL / 2, coords[-1] + CELL / 2, CELL, CELL),
    ) as dst:
        dst.write(north_first)
        dst.update_tags(frame='synthetic local metric grid; no geographic CRS', units='metres', spacing='50 m')


def text_font(size=19):
    return ImageFont.truetype('C:/Windows/Fonts/arial.ttf', size)


def plate(path, rgb, coords, valleys, overlay=False):
    width = 860
    canvas = Image.new('RGB', (width + 48, width + 120), '#f5f2eb')
    native = Image.fromarray(rgb[::-1]).resize((width, width), Image.Resampling.BICUBIC)
    canvas.paste(native, (24, 64))
    draw = ImageDraw.Draw(canvas)
    draw.text((24, 16), 'Sharp alpine analytical specimen', '#252421', font=text_font(26))
    draw.text((24, 48), 'Synthetic metric grid  |  50 m terrain samples  |  North up', '#44433d', font=text_font(14))
    extent = coords[-1] - coords[0] + CELL
    if overlay:
        observed = [(axis, '#fef0b5' if axis.form in ('divide', 'arete', 'rib', 'shoulder') else '#85dde6') for axis in (*RIDGES, *valleys)]
        for axis, ink in observed:
            points, _ = axis.profiles()
            inside = np.max(np.abs(points[:, :2]), axis=1) <= coords[-1] + CELL / 2
            use = points[inside, :2]
            if len(use) < 2:
                continue
            image_xy = np.stack((24 + width * (use[:, 0] + extent / 2) / extent,
                                 64 + width * (extent / 2 - use[:, 1]) / extent), axis=-1)
            pixels = list(map(tuple, image_xy))
            draw.line(pixels, width=4, fill='#393b3a')
            draw.line(pixels, width=2, fill=ink)
    y = width + 86
    end = 24 + width * 5000 / extent
    draw.line((24, y, end, y), fill='#292825', width=3)
    draw.line((24, y - 5, 24, y + 5), fill='#292825', width=2)
    draw.line((end, y - 5, end, y + 5), fill='#292825', width=2)
    draw.text((end + 10, y - 10), '5 km', '#292825', font=text_font(15))
    desc = 'Yellow ridge graph  |  Cyan valley graph' if overlay else f'{extent / 1000:.2f} km footprint  |  NW illumination'
    draw.text((width - 260, y - 10), desc, '#292825', font=text_font(15))
    canvas.save(path)


def oblique(path, rgb, z, coords, bearing=48, elevation=30):
    # Orthographic sweep at the actual z scale. Each new row is in front of the
    # previous row. Fill intervening projected rows to retain continuous walls.
    theta = np.radians(bearing)
    alpha = np.radians(elevation)
    step = CELL / 2
    bound = coords[-1] * (abs(np.cos(theta)) + abs(np.sin(theta)))
    horizontal = np.arange(-bound, bound + step, step)
    v_max = bound * np.sin(alpha) + z.max() * np.cos(alpha)
    v_min = -bound * np.sin(alpha) + z.min() * np.cos(alpha)
    height = int((v_max - v_min) / step) + 4
    result = np.full((height, len(horizontal), 3), (241, 239, 231), dtype=np.uint8)
    previous = np.full(horizontal.shape, -1)
    for depth in np.arange(-bound, bound + step, step):
        x = np.cos(theta) * horizontal + np.sin(theta) * depth
        y = -np.sin(theta) * horizontal + np.cos(theta) * depth
        allowed = (np.abs(x) <= coords[-1]) & (np.abs(y) <= coords[-1])
        if not allowed.any():
            continue
        col = np.where(allowed)[0]
        px = np.stack(((y[col] - coords[0]) / CELL, (x[col] - coords[0]) / CELL))
        h = map_coordinates(z, px, order=1)
        tone = np.stack([map_coordinates(rgb[:, :, j], px, order=1) for j in range(3)], axis=1)
        row = np.rint((v_max - h * np.cos(alpha) + depth * np.sin(alpha)) / step).astype(int)
        prior = np.where(previous[col] >= 0, previous[col], row)
        start = np.minimum(row, prior)
        span = np.abs(row - prior)
        for ip in range(span.max() + 1):
            covered = (span >= ip) & (start + ip >= 0) & (start + ip < height)
            result[start[covered] + ip, col[covered]] = tone[covered]
        previous[col] = row
    land = np.where(np.any(result != np.array((241, 239, 231)), axis=2))
    terrain = Image.fromarray(result[land[0].min():land[0].max() + 1, land[1].min():land[1].max() + 1])
    terrain.thumbnail((1200, 850), Image.Resampling.LANCZOS)
    canvas = Image.new('RGB', (terrain.width + 48, terrain.height + 98), '#f1efe7')
    canvas.paste(terrain, (24, 55))
    draw = ImageDraw.Draw(canvas)
    draw.text((24, 14), f'Oblique from {bearing} degrees  |  {elevation} degree elevation', '#252421', font=text_font(22))
    draw.text((24, terrain.height + 69), 'Orthographic projection of the numerical terrain  |  No vertical exaggeration', '#44433d', font=text_font(15))
    canvas.save(path)


def outline_profiles(path, z, coords, valleys):
    east = np.arange(-8250, 8751, CELL)
    sections = {
        'A: Across the 3.45 km north summit and the eastern trough': (east, np.full_like(east, 3450)),
        'B: Across the southeastern ridge, trough and lower apron': (east, np.full_like(east, -4050)),
    }
    canvas = Image.new('RGB', (1030, 965), '#f5f2eb')
    draw = ImageDraw.Draw(canvas)
    summary = {}
    curves = []
    for name, (x, y) in sections.items():
        values = sample(z, coords, x, y)
        curves.append((name, (x - x[0]) / 1000, [(values, '#695043')], f'East from {-8.25:.2f} km origin'))
        summary[name] = {'x_m': x.tolist(), 'y_m': y.tolist(), 'z_m': values.tolist()}

    for name in ('eastern through trough', 'east glacial headwater'):
        axis = next(axis for axis in valleys if axis.name == name)
        points, s = axis.profiles(30)
        inside = np.max(np.abs(points[:, :2]), axis=1) <= coords[-1]
        points, s = points[inside], s[inside]
        land = sample(z, coords, points[:, 0], points[:, 1])
        title = 'C: Eastern through trough' if name == 'eastern through trough' else 'D: East glacial headwater'
        curves.append((title, (s - s[0]) / 1000, [(land, '#695043'), (points[:, 2], '#437f85')], 'Downstream distance (km)'))

    for idx, (title, x, lines, xlabel) in enumerate(curves):
        top = 40 + 226 * idx
        left, right, bottom = 80, 993, top + 156
        all_z = np.concatenate([line[0] for line in lines])
        lo = 250 * np.floor(all_z.min() / 250)
        hi = 250 * np.ceil(all_z.max() / 250)
        draw.text((left, top - 29), title, '#252421', font=text_font(19))
        for elevation in np.linspace(lo, hi, 5):
            row = bottom - (elevation - lo) / (hi - lo) * (bottom - top)
            draw.line((left, row, right, row), fill='#d4d0c5', width=1)
            draw.text((15, row - 9), f'{elevation:,.0f} m', '#44433d', font=text_font(13))
        for values, ink in lines:
            cols = left + x / x[-1] * (right - left)
            rows = bottom - (values - lo) / (hi - lo) * (bottom - top)
            draw.line(list(zip(cols, rows)), fill=ink, width=3)
        for distance in np.linspace(0, x[-1], 6):
            col = left + distance / x[-1] * (right - left)
            draw.text((col - 11, bottom + 3), f'{distance:.1f}', '#44433d', font=text_font(12))
        draw.text((left, bottom + 21), xlabel, '#44433d', font=text_font(13))
        if len(lines) == 2:
            draw.text((720, top + 7), 'Brown terrain  |  Cyan design floor', '#44433d', font=text_font(13))
    canvas.save(path)
    return summary


def measures(z, structural, coords, valleys):
    axes = {}
    for axis in (*RIDGES, *valleys):
        points, s = axis.profiles(50)
        inside = np.max(np.abs(points[:, :2]), axis=1) <= coords[-1]
        if not inside.any():
            continue
        points, s = points[inside], s[inside]
        land = sample(z, coords, points[:, 0], points[:, 1])
        error = land - points[:, 2]
        axes[axis.name] = {
            'form': axis.form, 'parent': axis.parent,
            'length_in_fixture_m': float(s[-1] - s[0]),
            'axis_residual_p05_p50_p95_m': np.quantile(error, (.05, .50, .95)).tolist(),
            'axis_residual_max_abs_m': float(np.max(np.abs(error))),
            'planned_chord_rises_over_half_m': int((np.diff(points[:, 2]) > .5).sum()),
            'sampled_chord_rises_over_half_m': int((np.diff(land) > .5).sum()),
            'sampled_max_chord_rise_m': float(np.max(np.diff(land), initial=0)),
        }
    dy, dx = np.gradient(z, CELL)
    slope = np.degrees(np.arctan(np.hypot(dx, dy)))
    deltas = z - structural
    return {
        'span_between_sample_centers_m': float(coords[-1] - coords[0]),
        'footprint_m': float(len(coords) * CELL),
        'height_min_max_m': [float(z.min()), float(z.max())],
        'slope_p50_p90_p99_degrees': np.quantile(slope, (.50, .90, .99)).tolist(),
        'slope_over_60_share': float((slope > 60).mean()),
        'rock_refinement_min_max_m': [float(deltas.min()), float(deltas.max())],
        'rock_refinement_over_1_m_share': float((np.abs(deltas) > 1).mean()),
        'axes': axes,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root', 'work', 'out'):
        parser.add_argument(f'--{key}', type=Path, required=True)
    args = parser.parse_args()
    scope = declared.record()['declaration']
    assert scope['no_world_region'] and scope['kind'] == 'manufactured_fixture'
    args.work.mkdir()
    args.out.mkdir()
    checks = []
    fixtures = []
    # Fit stages over the full analytical axis domain, then redraw both
    # footprints independently from the fitted structure and native coordinates.
    support_coord = np.arange(-18_000, 18_001, CELL)
    support, _ = ridge_scaffold(support_coord)
    valleys = fit_valleys(support_coord, support)
    for size in SIZES:
        coords = (np.arange(size) - size // 2) * CELL
        z, structural = build(coords, valleys)
        assert np.isfinite(z).all() and z.shape == (size, size)
        checks.append(z)
        rgb = shade(z)
        save_raster(args.out / f'alpine-{size}-elevation.tif', z[None, :].astype('float32'), coords)
        save_raster(args.out / f'alpine-{size}-rgb.tif', np.moveaxis(rgb, -1, 0), coords)
        np.savez_compressed(args.out / f'alpine-{size}.npz', coordinate_m=coords, elevation_m=z, structural_m=structural)
        plate(args.out / f'alpine-{size}-plan.png', rgb, coords, valleys)
        plate(args.out / f'alpine-{size}-structure.png', rgb, coords, valleys, overlay=True)
        oblique(args.out / f'alpine-{size}-oblique.png', rgb, z, coords)
        profiles = outline_profiles(args.out / f'alpine-{size}-profiles.png', z, coords, valleys)
        fixtures.append({'size': size, 'measures': measures(z, structural, coords, valleys), 'cross_profiles': profiles})
        print(f'{size} square at 50 m through construction and export.', flush=True)

    overlap = (SIZES[1] - SIZES[0]) // 2
    difference = checks[1][overlap:-overlap, overlap:-overlap] - checks[0]
    output = {path.name: file_identity(path) for path in sorted(args.out.iterdir())}
    write_new_json(args.out / 'BUILD.json', {
        'state': 'manufactured specimen for internal inspection',
        'world_binding': None, 'file_units': 'meters', 'resolution_m': CELL,
        'axis_input_kind': 'explicit engineering hypotheses on a local synthetic grid',
        'valley_profile_support': 'complete 50 m analytical ridge scaffold evaluated across axis neighborhoods',
        'resolved_valley_profiles': {axis.name: {'station_m': axis.station.tolist(), 'stage_m': axis.stage.tolist()}
                                     for axis in valleys},
        'read_earth_or_world_elevation': False, 'production_allowed': False,
        'extent_overlap_max_abs_m': float(np.abs(difference).max()),
        'extent_overlap_250m_inside_max_abs_m': float(np.abs(difference[5:-5, 5:-5]).max()),
        'fixtures': fixtures, 'outputs': output,
    })


if __name__ == '__main__':
    main()
