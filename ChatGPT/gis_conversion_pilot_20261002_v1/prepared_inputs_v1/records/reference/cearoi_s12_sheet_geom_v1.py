"""cearoi_s12_sheet_geom_v1.py -- ONE sheet-geometry adapter for the S12 terrain producers (Stage C .. plates), so the
rollout chain runs on Polnaria, the eleventh sheet (agent_J, 2026-09-29).

(`cearoi_sheet_geom_v1.py` is an older, different module -- L8 stage 3's latlon / area / partition-path interface -- hence
the name.)

    g = sheet_geom(slug, H=None, W=None)        H, W = the full sheet's shape (recorded only)
    g.kind                 'affine' -- the ten continent sheets: cearoi_native_geom_v1.NativeTransform (the registration
                           refit, rf1/c1/refit_drymatched_20260918/<slug>/candidate_transform.json)
                           'azeq'   -- Polnaria: cearoi_native_geom_v1.PolnariaAzeq (the R10-4 fitted south-polar azimuthal-
                           equidistant sheet, rf1/polnaria_20260918_v4/fit2/polnaria_fit.json)
    g.mean_step_km()       (dy, dx) scalar km. affine: NativeTransform.mean_step_km(); azeq: (radial_km, radial_km) -- the
                           convention of cearoi_sheet_geom_v2, which Stage C and c1_rough_provinces_v1 already use for Polnaria
    g.step_at(y, x)        (dy, dx) floats: the km length of a native +y / +x step at sheet cell (y, x).
                           affine: lat = float(nt.latlon(y, x)[0]); nt.step_km(lat) -- the producers' own sequence;
                           azeq: PolnariaAzeq.step_km(y, x)
    g.geom_grid(ys, xs)    the E4 per-cell frame dict (gyy, gxy, gyx, gxx float32; area_km2 float64) on the grid rows ys x
                           columns xs (1-D, SHEET coordinates -- a window's origin included):
                           affine: E5.geom_from_affine(J, dlat, dlon, c0 + np.add.outer(cy * ys, cx * xs));
                           azeq: the local (radial, tangential) orthonormal frame of l3_detail_sheets_v1.geom_from_azeq
                           (the S8 heights v14 build's frame), evaluated at (ys, xs)
    g.geom_rows(rows, xcol, xs)   the per-ROW frame some producers take at one column. affine: E5.geom_from_affine(...,
                           (c0 + cy * rows + cx * xcol)[:, None]) -> shape (n, 1) (broadcasts along a row); azeq: the frame
                           of every cell on rows x xs -> (n, len(xs)) (the azeq cell varies along a row: no per-row frame)
    g.geom_point(y, x)     the 1 x 1 frame at (y, x). affine: lat = c0 + cy * y + cx * x as a [[lat]] array
    g.kernel_params(y0w, x0w)   a float64 vector for numba kernels (l3_drainage_integrity_v4._step_m): affine = the 11 values
                           l3_drainage_integrity_v3 builds (J00, J01, J10, J11, ns, ew_eq, c0, cy, cx, y0w, x0w) + mode 0;
                           azeq = (cx, cy, px_per_deg, radial_km, 0 x 5, y0w, x0w) + mode 1
    g.latlon(y, x), g.area_km2(y, x)   as cearoi_sheet_geom_v2 (degrees; km2)

THE AFFINE PATH IS THE PRODUCERS' OWN ARITHMETIC: each method performs the same floating-point operations, in the same
order, as the code it replaces (the expressions are quoted beside them), so every producer that moves to this adapter is
bit-exact on the ten sheets (proved per producer: agent_J NOTES.md). The azeq frame: col_y = (radial, tangential)
components of a native +y step = (uy R, -ux T), col_x = (ux R, uy T), R = radial km/px, T = R sin(c)/c (c the colatitude in
radians), (uy, ux) the unit radial direction; |det| = R T = the true cell area; any orthonormal local frame gives the
engines the true step lengths and areas (the E4 contract). A native Polnaria step is <= 3.9% anisotropic (the rim, colat
27.5 deg), so the Stage D isotropic resample (aspect >= 1.25) never triggers there.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFIT = RF / "c1/refit_drymatched_20260918"
POLN_FIT = RF / "polnaria_20260918_v4/fit2/polnaria_fit.json"
AZEQ_SLUGS = ("polnaria",)


class AffineSheet:
    """The ten continent sheets: NativeTransform, delegated with the producers' own arithmetic."""
    kind = "affine"

    def __init__(self, slug, H=None, W=None):
        self.slug, self.H, self.W = slug, H, W
        self.source = str(REFIT / slug / "candidate_transform.json")
        self.nt = G.NativeTransform.from_json(REFIT / slug / "candidate_transform.json")
        self.c0, self.cy, self.cx = self.nt.lat_affine()                 # c0, cy, cx = nt.lat_affine()
        self.WH, self.WW = self.nt.world_shape                           # WH, WW = nt.world_shape
        self.J = self.nt.jacobian()                                      # J = nt.jacobian()
        self.dlat_km = (2 * M.WORLD_LAT_MAX / self.WH) * M.KM_PER_DEG    # (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG
        self.dlon_km = (360.0 / self.WW) * M.KM_PER_DEG                  # (360.0 / WW) * M.KM_PER_DEG

    def mean_step_km(self):
        return self.nt.mean_step_km()                                    # nt.mean_step_km()

    def step_at(self, y, x):
        lat_ = float(np.asarray(self.nt.latlon(y, x)[0]))               # float(np.asarray(nt.latlon(y, x)[0]))
        return tuple(float(v) for v in self.nt.step_km(lat_))           # tuple(float(v) for v in nt.step_km(lat_))

    def geom_grid(self, ys, xs):
        lat = self.c0 + np.add.outer(self.cy * ys, self.cx * xs)        # c0 + np.add.outer(cy * ys, cx * xs)
        return E5.geom_from_affine(self.J, self.dlat_km, self.dlon_km, lat)

    def geom_rows(self, rows, xcol, xs=None):
        lat_r = self.c0 + self.cy * rows + self.cx * xcol               # c0 + cy * rows + cx * xcol
        return E5.geom_from_affine(self.J, self.dlat_km, self.dlon_km, lat_r[:, None])

    def geom_point(self, y, x):
        lat = self.c0 + self.cy * y + self.cx * x                       # c0 + cy * y + cx * x
        return E5.geom_from_affine(self.J, self.dlat_km, self.dlon_km, np.array([[lat]]))

    def kernel_params(self, y0w, x0w):
        J = self.J
        return np.array([J[0, 0], J[0, 1], J[1, 0], J[1, 1], self.dlat_km, self.dlon_km,
                         self.c0, self.cy, self.cx, float(y0w), float(x0w), 0.0], np.float64)

    def latlon(self, y, x):
        return self.nt.latlon(np.asarray(y, np.float64), np.asarray(x, np.float64))

    def area_km2(self, y, x):
        lat, _ = self.latlon(y, x)
        return np.asarray(self.nt.cell_area_km2(lat), np.float64)

    def describe(self):
        return dict(kind=self.kind, slug=self.slug, source=Path(self.source).name, shape=[self.H, self.W],
                    mean_step_km=[round(float(v), 5) for v in self.mean_step_km()])


class AzeqSheet:
    """Polnaria: the R10-4 fitted south-polar azimuthal-equidistant sheet."""
    kind = "azeq"

    def __init__(self, slug="polnaria", H=None, W=None):
        self.slug, self.H, self.W = slug, H, W
        self.source = str(POLN_FIT)
        fit = json.loads(POLN_FIT.read_text(encoding="utf-8"))["fitted"]
        self.pa = G.PolnariaAzeq.from_json(POLN_FIT)
        self.cx, self.cy = (float(v) for v in fit["center_xy"])
        self.ppd = float(fit["px_per_deg_colat"])
        self.rot = float(fit["lon_rotation_deg"])
        self.flip = bool(fit["lon_flipped"])
        self.radial_km = float(self.pa.radial_km)

    def mean_step_km(self):
        return self.radial_km, self.radial_km                           # cearoi_sheet_geom_v2._Polnaria.mean_step_km

    def step_at(self, y, x):
        sy, sx = self.pa.step_km(np.asarray(y, np.float64), np.asarray(x, np.float64))
        return float(sy), float(sx)

    def geom_grid(self, ys, xs):
        """l3_detail_sheets_v1.geom_from_azeq's formulas at the rows ys x columns xs (== it on the full grid, bitwise)."""
        py = np.asarray(ys, np.float64)[:, None] - self.cy
        px = np.asarray(xs, np.float64)[None, :] - self.cx
        r = np.maximum(np.hypot(py, px), 1e-9)
        uy, ux = py / r, px / r
        c_rad = np.radians(r / self.ppd)
        s = np.where(c_rad > 1e-12, np.sin(np.maximum(c_rad, 1e-12)) / np.maximum(c_rad, 1e-12), 1.0)
        rad, tan = self.radial_km, self.radial_km * s
        gyy = (uy * rad).astype(np.float32)          # radial component of col_y
        gxy = (-ux * tan).astype(np.float32)         # tangential component of col_y
        gyx = (ux * rad).astype(np.float32)
        gxx = (uy * tan).astype(np.float32)
        area = np.abs(gyy.astype(np.float64) * gxx - gyx.astype(np.float64) * gxy)
        return dict(gyy=gyy, gxy=gxy, gyx=gyx, gxx=gxx, area_km2=area)

    def geom_rows(self, rows, xcol, xs=None):
        if xs is None:
            raise ValueError("azeq geom_rows needs the columns xs: the azeq cell varies along a row")
        return self.geom_grid(np.asarray(rows, np.float64), np.asarray(xs, np.float64))

    def geom_point(self, y, x):
        return self.geom_grid(np.array([float(y)]), np.array([float(x)]))

    def kernel_params(self, y0w, x0w):
        return np.array([self.cx, self.cy, self.ppd, self.radial_km, 0.0, 0.0, 0.0, 0.0, 0.0,
                         float(y0w), float(x0w), 1.0], np.float64)

    def latlon(self, y, x):
        dx = np.asarray(x, np.float64) - self.cx
        dy = np.asarray(y, np.float64) - self.cy
        lat = np.hypot(dx, dy) / self.ppd - 90.0
        th = np.degrees(np.arctan2(dy, dx)) - self.rot
        lon = (-th if self.flip else th) % 360.0
        return lat, lon

    def area_km2(self, y, x):
        return np.asarray(self.pa.cell_area_km2(np.asarray(y, np.float64), np.asarray(x, np.float64)), np.float64)

    def describe(self):
        return dict(kind=self.kind, slug=self.slug, source=Path(self.source).name, shape=[self.H, self.W],
                    centre_xy=[self.cx, self.cy], px_per_deg_colat=self.ppd, radial_km=round(self.radial_km, 6),
                    mean_step_km=[round(float(v), 5) for v in self.mean_step_km()])


def sheet_geom(slug, H=None, W=None):
    """The sheet's geometry: AzeqSheet for Polnaria, AffineSheet (the NativeTransform refit) for the ten others."""
    return AzeqSheet(slug, H, W) if slug in AZEQ_SLUGS else AffineSheet(slug, H, W)


def lengths(geom):
    """(len_y, len_x) float64: the km lengths of a native +y / +x step from a frame dict (hypot of the float64 components)."""
    return (np.hypot(np.asarray(geom["gyy"], np.float64), np.asarray(geom["gxy"], np.float64)),
            np.hypot(np.asarray(geom["gyx"], np.float64), np.asarray(geom["gxx"], np.float64)))
