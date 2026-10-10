"""cearoi_s12_sheet_geom_v2.py -- v1 + LatLonSheet: the world-island frames of Stage H (Agent K, 2026-10-01; R85-1 /
ADQ-77 a: 1.0 km/px; R107-10 / ADQ-148 b: ONE Farhold group frame). PROPOSED for installation in
`v3_new_world/modeling/scripts/` beside v1 (v1 untouched).

    g = sheet_geom(slug, H=None, W=None, frame=None)

  * the eleven sheets: EXACTLY v1's dispatch and v1's own classes (AffineSheet / AzeqSheet are imported from v1, not
    copied), so every method is the same code on the same inputs -> bit-exact by construction (proof:
    test_cearoi_s12_sheet_geom_v2.py on all eleven sheets);
  * a slug with no refit transform (`rf1/c1/refit_drymatched_20260918/<slug>/candidate_transform.json`) and a FRAME
    RECORD (`<root>/<slug>/frame.json`; roots: the env var CEAROI_WORLD_ISLAND_FRAMES, then
    `rf1/world_island_frames_*` newest first) -> LatLonSheet; `frame=` (a path or a dict) forces LatLonSheet.

LatLonSheet: a local equirectangular frame -- rows uniform in latitude (dlat_deg), columns uniform in longitude
(dlon_deg), cell (0, 0) centred at (lat_n - dlat/2, lon_w + dlon/2) -- expressed as a SYNTHETIC registration record for
cearoi_native_geom_v1.NativeTransform (no reduction, no reflection, no rotation, no crop; fractional scale and
placement on the 481 x 1024 world frame). It IS an AffineSheet: kind 'affine', kernel mode 0, the same geom_grid /
geom_rows / geom_point / kernel_params / latlon / area_km2 arithmetic, so every producer that reads the adapter serves
it with no new formula. The record reproduces the frame to 1e-14 deg (Agent K k12 / this module's tests).
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_s12_sheet_geom_v1 as V1
from cearoi_s12_sheet_geom_v1 import AffineSheet, AzeqSheet, AZEQ_SLUGS, lengths  # noqa: F401  (re-exported)

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFIT = V1.REFIT
FRAME_ENV = "CEAROI_WORLD_ISLAND_FRAMES"
FRAME_GLOB = "world_island_frames_*"
WORLD_SHAPE = (481, 1024)


def frame_roots():
    roots = []
    env = os.environ.get(FRAME_ENV)
    if env:
        roots.append(Path(env))
    roots += sorted(RF.glob(FRAME_GLOB), reverse=True)
    return roots


def frame_record_path(slug):
    for r in frame_roots():
        p = r / slug / "frame.json"
        if p.exists():
            return p
    return None


def transform_record(rec):
    """The synthetic NativeTransform record of a local equirectangular frame (see the module docstring)."""
    H, W = int(rec["H"]), int(rec["W"])
    WH, WW = (int(v) for v in rec.get("world_shape", WORLD_SHAPE))
    dlat_w, dlon_w = 2 * M.WORLD_LAT_MAX / WH, 360.0 / WW
    return dict(source_shape=[H, W], reduced_shape=[H, W], reflect=False, rotation_deg=0.0, crop_yxyx=[0, H, 0, W],
                scaled_shape=[H * float(rec["dlat_deg"]) / dlat_w, W * float(rec["dlon_deg"]) / dlon_w],
                offset_yx=[(M.WORLD_LAT_MAX - float(rec["lat_n"])) / dlat_w, float(rec["lon_w"]) / dlon_w],
                world_shape=[WH, WW], nominal_scale=None)


def load_frame(frame):
    if isinstance(frame, dict):
        return frame, "<dict>"
    p = Path(frame)
    return json.loads(p.read_text(encoding="utf-8")), str(p)


class LatLonSheet(AffineSheet):
    """A world-island frame: an AffineSheet whose NativeTransform is built from a frame record."""
    kind = "affine"
    frame_kind = "latlon"

    def __init__(self, slug, H=None, W=None, frame=None):                # noqa: D107 (AffineSheet's fields, same names)
        if frame is None:
            frame = frame_record_path(slug)
            if frame is None:
                raise FileNotFoundError(f"no frame record for {slug!r} (roots: {[str(r) for r in frame_roots()]})")
        rec, src = load_frame(frame)
        self.frame = rec
        self.slug = slug
        self.H = int(rec["H"]) if H is None else H
        self.W = int(rec["W"]) if W is None else W
        self.source = src
        self.nt = G.NativeTransform(transform_record(rec))
        self.c0, self.cy, self.cx = self.nt.lat_affine()
        self.WH, self.WW = self.nt.world_shape
        self.J = self.nt.jacobian()
        self.dlat_km = (2 * M.WORLD_LAT_MAX / self.WH) * M.KM_PER_DEG
        self.dlon_km = (360.0 / self.WW) * M.KM_PER_DEG

    def describe(self):
        d = super().describe()
        d.update(frame_kind="latlon", source=self.source, lat_n=self.frame["lat_n"], lon_w=self.frame["lon_w"],
                 dlat_deg=self.frame["dlat_deg"], dlon_deg=self.frame["dlon_deg"], phi_c=self.frame.get("phi_c"))
        return d


def sheet_geom(slug, H=None, W=None, frame=None):
    """v1's dispatch for every slug v1 serves (Polnaria azeq; a slug with a refit transform affine); otherwise a slug
    with a frame record (or an explicit frame=) is a LatLonSheet; anything else falls to v1 (which raises as before)."""
    if frame is not None:
        return LatLonSheet(slug, H, W, frame=frame)
    if slug in AZEQ_SLUGS:
        return AzeqSheet(slug, H, W)
    if (REFIT / slug / "candidate_transform.json").exists():
        return AffineSheet(slug, H, W)
    if frame_record_path(slug) is not None:
        return LatLonSheet(slug, H, W)
    return AffineSheet(slug, H, W)
