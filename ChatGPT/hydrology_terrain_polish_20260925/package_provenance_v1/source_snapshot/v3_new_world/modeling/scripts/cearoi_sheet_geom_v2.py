"""cearoi_sheet_geom_v2.py -- v1 with LP pointed at the AUTHORED Riftlands rim (R78-2): heights_v16_20260923_v12,
partition_20260923_v16, lp_rift_canyon_20260923_v13; canyon_path() added.

cearoi_sheet_geom_v1.py -- one geometry interface for every native sheet (L8 stage 3).

    g = sheet_geom(slug)
    g.mean_step_km() -> (dy_km, dx_km)          scalar native step lengths
    g.latlon(y, x)   -> (lat, lon) degrees       per native pixel (arrays ok)
    g.area_km2(y, x) -> km2 per native pixel     true cell area
    partition_path(slug)                         the approved partition (Polnaria: v4, R33-2)

Ten continent sheets: cearoi_native_geom_v1.NativeTransform (the registration refit). Polnaria:
the R10-4 fitted south-polar azimuthal-equidistant sheet (cearoi_native_geom_v1.PolnariaAzeq), with
the INVERSE of cearoi_metric_v1.azeq_south_px: colat = r / px_per_deg, lat = colat - 90,
theta = atan2(y - cy, x - cx), lon = (theta - rot) (negated first if the fit is flipped).
"""
import json
from pathlib import Path

import numpy as np

import cearoi_native_geom_v1 as G

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFIT = RF / "c1/refit_drymatched_20260918"
POLN_FIT = RF / "polnaria_20260918_v4/fit2/polnaria_fit.json"


def partition_path(slug):
    """Approved partition: Polnaria v4 (R33-2); LP v16 (R78-2 authored rift class); others v3."""
    if slug == "lp":
        return RF / "partition_20260923_v16/lp_partition.npz"
    return RF / ("partition_20260920_v4" if slug == "polnaria" else "partition_20260920_v3") / f"{slug}_partition.npz"


def elev_path(slug):
    """Approved final heights: LP v16 (R78-2 authored rim, heights_v16_20260923_v12), ET v14 corrected (R39), others v14."""
    if slug == "lp":
        return RF / "heights_v16_20260923_v12/lp_elev_v16.npy"
    if slug == "ela_tarem":
        return RF / "heights_v14_20260921_v2/ela_tarem_elev_v14.npy"
    return RF / f"heights_v14_20260920_v1/{slug}_elev_v14.npy"


def canyon_path():
    """R35-1 hard canyon, remapped to the authored rim (R78-2)."""
    return RF / "lp_rift_canyon_20260923_v13.npz"


def graph_path(slug):
    """Drainage graph: ET v2 (R39), LP v3 (+ Carrand falls, R77-1), others v1."""
    if slug == "ela_tarem":
        return RF / "drainage_graph_20260921_v2/ela_tarem_graph.json"
    if slug == "lp":
        return RF / "drainage_graph_20260923_v3/lp_graph.json"
    return RF / f"drainage_graph_20260920_v1/{slug}_graph.json"


class _Native:
    def __init__(self, slug):
        self.nt = G.NativeTransform.from_json(REFIT / slug / "candidate_transform.json")

    def mean_step_km(self):
        return self.nt.mean_step_km()

    def latlon(self, y, x):
        return self.nt.latlon(np.asarray(y, np.float64), np.asarray(x, np.float64))

    def area_km2(self, y, x):
        lat, _ = self.latlon(y, x)
        return np.asarray(self.nt.cell_area_km2(lat), np.float64)


class _Polnaria:
    def __init__(self):
        fit = json.loads(POLN_FIT.read_text(encoding="utf-8"))["fitted"]
        self.pa = G.PolnariaAzeq.from_json(POLN_FIT)
        self.cx, self.cy = fit["center_xy"]
        self.ppd = float(fit["px_per_deg_colat"])
        self.rot = float(fit["lon_rotation_deg"])
        self.flip = bool(fit["lon_flipped"])

    def mean_step_km(self):
        return float(self.pa.radial_km), float(self.pa.radial_km)

    def latlon(self, y, x):
        dx = np.asarray(x, np.float64) - self.cx
        dy = np.asarray(y, np.float64) - self.cy
        lat = np.hypot(dx, dy) / self.ppd - 90.0
        th = np.degrees(np.arctan2(dy, dx)) - self.rot
        lon = (-th if self.flip else th) % 360.0
        return lat, lon

    def area_km2(self, y, x):
        return np.asarray(self.pa.cell_area_km2(np.asarray(y, np.float64), np.asarray(x, np.float64)), np.float64)


def sheet_geom(slug):
    return _Polnaria() if slug == "polnaria" else _Native(slug)
