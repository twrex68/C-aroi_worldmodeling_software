"""Native-sheet geographic geometry — S7-03 repair (R25-1).

v12's `native_lat_rows()` mapped source rows straight onto the placed bounding-box rows,
ignoring rotation/reflection/crop (one latitude per native row; Kal Torith's middle row
really spans 69.68N..58.89N), and coast/range distances used one mean latitude per
sheet. Polnaria was pushed through the equirectangular scale helper at -75 deg.

This library finishes the repair the shared metric library started:

* `NativeTransform` — the CONTINUOUS pixel-center counterpart of the registration
  `Transform.apply` chain (reduce -> optional x-reflect -> rotate -> crop -> scale ->
  place; see `ChatGPT/physical_model/scripts/c1_registration_review_v1.py`). Every step
  is affine, so world coords, latitude and longitude-rate are EXACT affine functions of
  native (y, x): per-pixel latitude costs three coefficient evaluations, not a frame.
  The audit's diagnostic reconstruction (`audit_s7_readiness_20260920_v1.native_transform`)
  is reproduced to 1e-9 by fixture t01 — same convention, now a production library.
* True local step lengths: the constant world-px Jacobian combined with the
  latitude-dependent EW scale gives the km length of a native +y / +x pixel step and the
  per-pixel cell area. A rotated sheet's native x-step mixes NS and EW; this captures it.
* `PolnariaAzeq` — the polar sheet's own metric (fitted azimuthal-equidistant): radial
  km/px is constant, tangential = radial * sin(c)/c, cell area = radial^2 * sin(c)/c.
  No cos(lat) equirectangular shortcut (S7-03), consistent with the S7-07 area fix.
* `edt_km_coarse_safe` — occupancy-preserving replacement for the point-sampled
  `edt_km_coarse` (which could drop a 1-px target entirely; audit counterexample: 15.6 px
  error at the target). Coarsening pools blocks with ALL (targets = False survive), so a
  target can never vanish; the distance error is bounded by the block diagonal
  (~q * hypot(ns_km, ew_km)) plus the upsample offset, and fixture t04 measures it.

Residual approximation, stated: scipy's EDT takes one (ns, ew) sampling pair per call,
so a caller feeding it mean step lengths still linearizes the latitude dependence over
the sheet. That error is measured (not assumed) in the v13 height build against
great-circle samples; per-pixel latitude tapers do NOT go through the EDT and are exact.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy import ndimage

import cearoi_metric_v1 as M


class NativeTransform:
    """Continuous forward map: native source pixel (y, x) -> world grid / lat-lon."""

    def __init__(self, t: dict):
        self.t = t
        self.source = np.asarray(t["source_shape"], np.float64)
        self.reduced = np.asarray(t["reduced_shape"], np.float64)
        self.reflect = bool(t["reflect"])
        ang = np.radians(float(t["rotation_deg"]))
        c, s = np.cos(ang), np.sin(ang)
        self.matrix = np.array([[c, s], [-s, c]])
        hh, ww = self.reduced
        bounds = self.matrix @ np.array([[0, 0, hh, hh], [0, ww, 0, ww]])
        rotated_shape = (np.ptp(bounds, axis=1) + .5).astype(int)
        self.rot_offset = (self.reduced - 1) / 2 - self.matrix @ ((rotated_shape - 1) / 2)
        y0, y1, x0, x1 = t["crop_yxyx"]
        self.crop0 = np.array([y0, x0], np.float64)
        self.scale = np.asarray(t["scaled_shape"], np.float64) / np.array(
            [y1 - y0, x1 - x0], np.float64)
        self.place = np.asarray(t["offset_yx"], np.float64)
        self.world_shape = tuple(t["world_shape"])

    @classmethod
    def from_json(cls, path) -> "NativeTransform":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    # ---- forward map (vectorized, float64) ------------------------------------------
    def world_yx(self, y, x):
        y = np.asarray(y, np.float64); x = np.asarray(x, np.float64)
        ry = (y + .5) * self.reduced[0] / self.source[0] - .5
        rx = (x + .5) * self.reduced[1] / self.source[1] - .5
        if self.reflect:
            rx = self.reduced[1] - 1 - rx
        dy = ry - self.rot_offset[0]; dx = rx - self.rot_offset[1]
        mT = self.matrix.T
        oy = mT[0, 0] * dy + mT[0, 1] * dx
        ox = mT[1, 0] * dy + mT[1, 1] * dx
        wy = (oy - self.crop0[0] + .5) * self.scale[0] - .5 + self.place[0]
        wx = (ox - self.crop0[1] + .5) * self.scale[1] - .5 + self.place[1]
        return wy, wx

    def latlon(self, y, x):
        wy, wx = self.world_yx(y, x)
        WH, WW = self.world_shape
        lat = M.WORLD_LAT_MAX - (wy + .5) * (2 * M.WORLD_LAT_MAX / WH)
        lon = ((wx + .5) * 360.0 / WW) % 360.0
        return lat, lon

    # ---- exact affine latitude ------------------------------------------------------
    def lat_affine(self):
        """(c0, cy, cx): lat(y, x) = c0 + cy*y + cx*x, EXACT (the chain is affine)."""
        l00 = self.latlon(0.0, 0.0)[0]
        l10 = self.latlon(1.0, 0.0)[0]
        l01 = self.latlon(0.0, 1.0)[0]
        return float(l00), float(l10 - l00), float(l01 - l00)

    def lat_field(self, shape=None, dtype=np.float32):
        """Per-pixel latitude for the native grid (memory: one HxW array of dtype)."""
        H, W = shape if shape is not None else tuple(int(v) for v in self.source)
        c0, cy, cx = self.lat_affine()
        return (np.add.outer(cy * np.arange(H, dtype=np.float64),
                             cx * np.arange(W, dtype=np.float64)) + c0).astype(dtype)

    # ---- true local metric ----------------------------------------------------------
    def jacobian(self):
        """Constant d(world_yx)/d(native_yx) 2x2 matrix (affine chain)."""
        wy0, wx0 = self.world_yx(0.0, 0.0)
        wyY, wxY = self.world_yx(1.0, 0.0)
        wyX, wxX = self.world_yx(0.0, 1.0)
        return np.array([[wyY - wy0, wyX - wy0],
                         [wxY - wx0, wxX - wx0]], np.float64)

    def world_px_km(self, lat):
        """(ns_km, ew_km) per WORLD pixel at latitude(s) lat."""
        WH, WW = self.world_shape
        ns = (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG
        ew = (360.0 / WW) * M.KM_PER_DEG * np.cos(np.radians(lat))
        return ns, np.asarray(ew, np.float64)

    def step_km(self, lat):
        """km lengths of a native +y and +x pixel step at latitude(s) lat.

        A rotated sheet's native step has both NS and EW world components; both are
        length-combined with the latitude-local EW scale. Broadcasts over lat.
        """
        J = self.jacobian()
        ns, ew = self.world_px_km(lat)
        dy_km = np.hypot(ns * J[0, 0], ew * J[1, 0])
        dx_km = np.hypot(ns * J[0, 1], ew * J[1, 1])
        return dy_km, dx_km

    def mean_step_km(self, lat_mean=None):
        """Scalar (ns, ew) native step lengths at the given (or mid-sheet) latitude.
        For callers that need one number (EDT sampling); tapers must NOT use this."""
        if lat_mean is None:
            H, W = (int(v) for v in self.source)
            lat_mean = float(self.latlon((H - 1) / 2.0, (W - 1) / 2.0)[0])
        dy, dx = self.step_km(lat_mean)
        return float(dy), float(dx)

    def cell_area_km2(self, lat):
        """True native cell area at latitude(s) lat: |det J| * ns_km * ew_km."""
        J = self.jacobian()
        ns, ew = self.world_px_km(lat)
        return float(abs(np.linalg.det(J))) * ns * ew


class PolnariaAzeq:
    """Polnaria's own metric: the R10-4 fitted azimuthal-equidistant sheet (S7-03).

    radial km/px is constant; tangential = radial * sin(c)/c; area = radial^2 * sinc.
    Latitude is -(90 - colat_deg) (southern cap). No equirectangular cos(lat) use.
    """

    def __init__(self, fit: dict):
        self.cx, self.cy = fit["center_xy"]
        self.ppd = float(fit["px_per_deg_colat"])
        self.radial_km = M.KM_PER_DEG / self.ppd

    @classmethod
    def from_json(cls, path) -> "PolnariaAzeq":
        return cls(json.loads(Path(path).read_text(encoding="utf-8"))["fitted"])

    def colat_deg(self, y, x):
        return np.hypot(np.asarray(x, np.float64) - self.cx,
                        np.asarray(y, np.float64) - self.cy) / self.ppd

    def lat(self, y, x):
        return self.colat_deg(y, x) - 90.0

    @staticmethod
    def _sinc(c_rad):
        c = np.maximum(np.asarray(c_rad, np.float64), 1e-12)
        return np.where(np.asarray(c_rad) > 1e-12, np.sin(c) / c, 1.0)

    def step_km(self, y, x):
        """km lengths of a native +y / +x pixel step at (y, x).

        Decomposes each axis step into radial/tangential components by local azimuth:
        len = radial_km * sqrt(cos^2 + sinc^2 * sin^2).
        """
        dx = np.asarray(x, np.float64) - self.cx
        dy = np.asarray(y, np.float64) - self.cy
        r = np.maximum(np.hypot(dx, dy), 1e-9)
        c_rad = np.radians(r / self.ppd)
        s = self._sinc(c_rad)
        # unit radial direction (ur_x, ur_y) = (dx, dy)/r; +x step: cos(phi)=|ur_x|
        fx = np.sqrt((dx / r) ** 2 + (s * dy / r) ** 2)
        fy = np.sqrt((dy / r) ** 2 + (s * dx / r) ** 2)
        return self.radial_km * fy, self.radial_km * fx

    def cell_area_km2(self, y, x):
        c_rad = np.radians(self.colat_deg(y, x))
        return self.radial_km ** 2 * self._sinc(c_rad)


def edt_km_coarse_safe(mask, ns_km, ew_km, q=2):
    """Occupancy-preserving coarse anisotropic EDT (replaces point-sampled coarsening).

    `mask` follows scipy convention: distance is measured on True cells to the nearest
    False cell (the targets). Coarsening pools q x q blocks with ALL, so a block
    containing ANY target stays a target — a 1-px target can never vanish (the audit's
    S7-03 counterexample against `[::q, ::q]`). Out-of-frame padding is True (no fake
    targets). Error bound: targets dilate by less than one block and the upsample is
    block-constant, so |err| <= q * hypot(ns_km, ew_km) + q * max(ns_km, ew_km),
    conservatively; fixture t04 measures the realized error on the counterexample.
    """
    H, W = mask.shape
    Hq, Wq = -(-H // q), -(-W // q)
    pad = np.ones((Hq * q, Wq * q), bool)
    pad[:H, :W] = mask
    coarse = pad.reshape(Hq, q, Wq, q).all(axis=(1, 3))
    dq = ndimage.distance_transform_edt(
        coarse, sampling=(ns_km * q, ew_km * q)).astype(np.float32)
    return np.kron(dq, np.ones((q, q), np.float32))[:H, :W]
