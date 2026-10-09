"""cearoi_s12_sheet_geom_v3.py -- v2 + the INVERSE map (lat, lon -> fractional native (y, x)) and a vectorised
forward-with-area, for the Stage I stitch (Agent N, 2026-10-01; PROPOSED for installation in
v3_new_world/modeling/scripts/ beside v1 / v2, both untouched).

    g = sheet_geom(slug)            # EXACTLY v2.sheet_geom(slug) (v2's / v1's own objects), wrapped
    g.latlon(y, x), g.area_km2(y, x), g.step_at(y, x), g.geom_grid(...), ...   -> delegated to v2 unchanged (bit-exact
                                                                                 by construction: the same objects)
    lat, lon, area = g.forward_cells(ys, xs)  # = (g.latlon(ys, xs), g.area_km2(ys, xs)) -- v2's arithmetic
    y, x = g.inverse(lat, lon)                # NEW: fractional native coordinates (cell centres at integers); may fall
                                              # outside the frame; longitude-wrap aware (the 0/360 copy inside the
                                              # frame is chosen, no duplicate column)
    g.inside(y, x, margin=0.5)                # NEW: in-frame test with the pixel-as-area convention
    g.frame_shape                             # (H, W) of the native sheet

INVERSE. Affine sheets (the ten continents and the LatLon world-island frames, all NativeTransform): the forward chain
reduce -> reflect -> rotate -> crop -> scale -> place is affine, so world (wy, wx) = w00 + J (y, x) with w00, J from
NativeTransform.world_yx at (0,0), (1,0), (0,1) (the same probes cearoi_native_geom_v1.jacobian uses) and
(y, x) = J^-1 ((wy, wx) - w00); wy, wx from lat / lon on the sheet's own world frame (NativeTransform.latlon's
convention inverted). For longitude the three copies wx, wx - WW, wx + WW are tried and the one inside the frame kept.
Polnaria (azeq): cearoi_metric_v1.azeq_south_px with the R10-4 fit (centre, px/deg colatitude, rotation, flip).

NULL PROOF (test_cearoi_s12_sheet_geom_v3.py): every delegated method returns v2's result bit-for-bit on all twelve
sources; inverse(forward(y, x)) == (y, x) to <= 1e-9 px on random cells, frame corners and edges; the wrap fixture
(a cell on each side of 0/360 on a sheet that straddles it); geographic anchors (Titha's summit cell, the Sil Eterna
floor cell, the Minith throat in both the LP and Arisca-Ulthwain frames).
"""
from __future__ import annotations

import numpy as np

import cearoi_metric_v1 as M
import cearoi_s12_sheet_geom_v2 as V2
from cearoi_s12_sheet_geom_v2 import AZEQ_SLUGS  # noqa: F401

VERSION = "cearoi_s12_sheet_geom_v3"


class Geo3:
    """v2's sheet object plus inverse / forward_cells / inside. Attribute access falls through to v2's object."""

    def __init__(self, g, slug):
        self._g = g
        self.slug = slug
        if g.kind == "affine":
            nt = g.nt
            self.frame_shape = tuple(int(v) for v in nt.source)
            w00 = np.array(nt.world_yx(0.0, 0.0), np.float64)
            wY = np.array(nt.world_yx(1.0, 0.0), np.float64) - w00
            wX = np.array(nt.world_yx(0.0, 1.0), np.float64) - w00
            J = np.array([[wY[0], wX[0]], [wY[1], wX[1]]], np.float64)
            self._w00 = w00
            self._Jinv = np.linalg.inv(J)
            self._WH, self._WW = (int(v) for v in nt.world_shape)
        else:
            self.frame_shape = (8192, 8192)     # the Polnaria native sheet (R6-2: preserved whole)

    def __getattr__(self, name):
        return getattr(self._g, name)

    # ---------------------------------------------------------------- forward (v2's own arithmetic)
    def forward_cells(self, ys, xs):
        lat, lon = self._g.latlon(ys, xs)
        return lat, lon, np.asarray(self._g.area_km2(ys, xs), np.float64)

    # ---------------------------------------------------------------- inverse
    def inverse(self, lat, lon):
        lat = np.asarray(lat, np.float64)
        lon = np.asarray(lon, np.float64)
        if self._g.kind == "affine":
            H, W = self.frame_shape
            wy = (M.WORLD_LAT_MAX - lat) / (2 * M.WORLD_LAT_MAX / self._WH) - 0.5
            wx0 = lon / (360.0 / self._WW) - 0.5
            dy = wy - self._w00[0]
            best_y = best_x = best_bad = None
            for k in (0.0, -float(self._WW), float(self._WW)):
                dx = wx0 + k - self._w00[1]
                y = self._Jinv[0, 0] * dy + self._Jinv[0, 1] * dx
                x = self._Jinv[1, 0] * dy + self._Jinv[1, 1] * dx
                bad = (y < -0.5) | (y > H - 0.5) | (x < -0.5) | (x > W - 0.5)
                if best_y is None:
                    best_y, best_x, best_bad = y, x, bad
                else:
                    use = best_bad & ~bad
                    best_y = np.where(use, y, best_y)
                    best_x = np.where(use, x, best_x)
                    best_bad = best_bad & bad
            return best_y, best_x
        px, py = M.azeq_south_px(lat, lon, (self._g.cx, self._g.cy), self._g.ppd, self._g.rot, self._g.flip)
        return py, px

    def inside(self, y, x, margin=0.5):
        H, W = self.frame_shape
        return (y >= -margin) & (y <= H - 1 + margin) & (x >= -margin) & (x <= W - 1 + margin)

    def footprint_px(self, lat, lon, dlat, dlon):
        """Native-pixel vectors of one target step north->south (dlat) and west->east (dlon) at (lat, lon): the inverse
        Jacobian by central differences. For affine sheets they are CONSTANT (the map from an equirectangular target to
        an affine sheet is affine); for the azeq sheet they vary with position."""
        lat = float(lat); lon = float(lon)
        y0, x0 = self.inverse(np.array([lat]), np.array([lon]))
        y1, x1 = self.inverse(np.array([lat - dlat]), np.array([lon]))
        y2, x2 = self.inverse(np.array([lat]), np.array([lon + dlon]))
        return np.array([y1[0] - y0[0], x1[0] - x0[0]]), np.array([y2[0] - y0[0], x2[0] - x0[0]])


def sheet_geom(slug, H=None, W=None, frame=None):
    """v2.sheet_geom(slug, ...) wrapped with the inverse (see the module docstring)."""
    return Geo3(V2.sheet_geom(slug, H, W, frame=frame) if frame is not None else V2.sheet_geom(slug, H, W), slug)
