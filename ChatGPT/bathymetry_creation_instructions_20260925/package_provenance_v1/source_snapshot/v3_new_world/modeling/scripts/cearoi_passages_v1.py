#!/usr/bin/env python3
"""
cearoi_passages_v1.py  --  F02: passage contracts as FIRST-CLASS solver inputs.

THE PROBLEM
-----------
Audit F02: *"Minith's authored passage exists in a report, not in the ocean
operator. v2 LOADS Minith but the operator does not APPLY it. Make passage
contracts first-class solver inputs -- edge widths, sill depths, water-body
IDs, exchange. Test at every consuming resolution."*

R42-1 authored the Minith throat and the annex rule is explicit:

    "L4 consumes THIS, not the raster cells at this location"

because a 64-km raster cannot resolve a 60-km throat. Measured on bed v7 at
the contract location, the raster disagrees with the contract in BOTH
directions at once:

  * it is far too WIDE  -- the channel is open across 4 rows, about 258 km,
    against the contract's 60 km passable width;
  * it is far too SHALLOW -- channel cells read 16-150 m against the
    contract's 500 m sill.

Those do not cancel. Because depth wins by an order of magnitude, the
CONTRACT cross-section is roughly twice the raster's, so applying it INCREASES
exchange through Minith. That is the opposite of what "a narrow throat"
suggests, which is exactly why the contract has to be applied rather than
eyeballed.

WHAT A CONTRACT MEANS, OPERATIONALLY
------------------------------------
A contract fixes the passage's effective CROSS-SECTION:

    A_contract = passable_width_km * 1000 * sill_depth_m        [m^2]

The operator must make the passage's total cross-section equal that. This
module finds the passage on whatever grid is consuming it, measures the
raster's own cross-section, and returns a depth field scaled so the two agree.

DECLARED CHOICE. The contract fixes the TOTAL cross-section; how it is
distributed across the cells of the channel is a modelling choice not pinned
by any source. This module scales every channel cell by the same factor,
which preserves the raster's relative shape while fixing the total. The
alternative -- concentrating the whole cross-section into the single row
nearest the contract latitude -- is not used, because at coarse resolutions it
makes the result depend sharply on where the row boundary happens to fall.

RESOLUTION INDEPENDENCE is the property the audit asked to be tested, and it
is what `test_passages_v1.py` checks: the same contract applied at several
grid resolutions must yield the same effective cross-section.
"""

import json
from pathlib import Path

import numpy as np

SCHEMA_VERSION = 1


def load_contracts(path):
    """Read passage contracts from a bathymetry report or a standalone file."""
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    raw = d.get("face_contracts", d if isinstance(d, list) else [])
    out = []
    for c in raw:
        out.append(dict(
            id=c["id"], lat=float(c["lat"]), lon=float(c["lon"]),
            sill_depth_m=abs(float(c["sill_depth_m"])),
            passable_width_km=float(c["passable_width_km"]),
            water_bodies=c.get("water_bodies"),
            authority=c.get("authority", ""),
            rule=c.get("rule", ""),
        ))
    return out


def contract_area_m2(c):
    return c["passable_width_km"] * 1000.0 * c["sill_depth_m"]


def _span(open_mask, i, j, axis):
    """Contiguous open run through (i, j) along `axis` (0 = N-S, 1 = E-W).
    Longitude wraps; latitude does not."""
    H, W = open_mask.shape
    if axis == 0:
        lo = i
        while lo - 1 >= 0 and open_mask[lo - 1, j]:
            lo -= 1
        hi = i
        while hi + 1 < H and open_mask[hi + 1, j]:
            hi += 1
        return [(r, j) for r in range(lo, hi + 1)]
    lo = 0
    while lo < W and open_mask[i, (j - lo - 1) % W]:
        lo += 1
    hi = 0
    while hi < W and open_mask[i, (j + hi + 1) % W]:
        hi += 1
    return [(i, (j + k) % W) for k in range(-lo, hi + 1)]


def locate(c, lat, lon, land, depth_m, cell_ns_km, cell_ew_km):
    """Find the passage cross-section on THIS grid.

    Returns a dict with the constriction cells, its orientation, the raster's
    own cross-sectional area, and the contract's. Orientation is decided by
    measuring the open run in both directions and taking the SHORTER one --
    that is the constriction, and the flow runs perpendicular to it.
    """
    H, W = land.shape
    i = int(np.argmin(np.abs(lat - c["lat"])))
    j = int(np.argmin(np.abs(((lon - c["lon"] + 180) % 360) - 180)))
    ocean = ~land
    if not ocean[i, j]:
        # the contract location resolved onto land: search a small neighbourhood
        best = None
        for di in range(-3, 4):
            for dj in range(-3, 4):
                r, cc = i + di, (j + dj) % W
                if 0 <= r < H and ocean[r, cc]:
                    d2 = di * di + dj * dj
                    if best is None or d2 < best[0]:
                        best = (d2, r, cc)
        if best is None:
            raise ValueError(f"{c['id']}: no ocean cell near the contract point")
        _, i, j = best

    ns = _span(ocean, i, j, 0)
    ew = _span(ocean, i, j, 1)
    ns_km = len(ns) * cell_ns_km
    ew_km = len(ew) * cell_ew_km[i] if np.ndim(cell_ew_km) else len(ew) * cell_ew_km
    if ns_km <= ew_km:
        cells, orient, width_km = ns, "meridional", ns_km
        widths = np.full(len(ns), cell_ns_km)
    else:
        cells, orient, width_km = ew, "zonal", ew_km
        widths = np.array([cell_ew_km[r] if np.ndim(cell_ew_km) else cell_ew_km
                           for r, _ in cells])
    depths = np.array([depth_m[r, cc] for r, cc in cells])
    raster_area = float(np.sum(widths * 1000.0 * np.maximum(depths, 0.0)))
    return dict(id=c["id"], anchor=(i, j), cells=cells, orientation=orient,
                raster_width_km=float(width_km),
                contract_width_km=c["passable_width_km"],
                raster_area_m2=raster_area,
                contract_area_m2=contract_area_m2(c),
                raster_depths_m=depths.tolist())


def apply_to_depth(c, loc, depth_m):
    """Return (depth_out, scale). Scales every channel cell by one factor so
    the passage's TOTAL cross-section equals the contract's."""
    out = depth_m.copy()
    if loc["raster_area_m2"] <= 0:
        raise ValueError(f"{c['id']}: raster cross-section is zero")
    scale = loc["contract_area_m2"] / loc["raster_area_m2"]
    for (r, cc) in loc["cells"]:
        out[r, cc] = max(depth_m[r, cc], 0.0) * scale
    return out, float(scale)


def effective_area(loc, depth_m, cell_ns_km, cell_ew_km):
    """Re-measure the cross-section from a depth field (for verification)."""
    tot = 0.0
    for (r, cc) in loc["cells"]:
        w = (cell_ns_km if loc["orientation"] == "meridional"
             else (cell_ew_km[r] if np.ndim(cell_ew_km) else cell_ew_km))
        tot += w * 1000.0 * max(depth_m[r, cc], 0.0)
    return float(tot)
