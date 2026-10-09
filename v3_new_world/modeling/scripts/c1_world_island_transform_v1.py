#!/usr/bin/env python3
"""c1_world_island_transform_v1.py -- the Stage H world-island frame as a REFIT-STYLE DATA GENERATION (Agent K, 2026-10-01;
PROPOSED for `v3_new_world/modeling/scripts/`; the integrator's choice for the post-D geometry: data, not eight producer
versions).

    python c1_world_island_transform_v1.py --frame <rf1/world_island_frames_*/<slug>/frame.json> --out <rf1/c1/refit_drymatched_20260918/<slug>>

Writes `<out>/candidate_transform.json`: the frame's SYNTHETIC registration record (cearoi_s12_sheet_geom_v2.transform_record:
no reduction, reflection, rotation or crop; fractional scale and placement on the 481 x 1024 world frame), with exactly the
nine keys of the refit's own records, so every producer that reads `rf1/c1/refit_drymatched_20260918/<slug>/
candidate_transform.json` (cearoi_s12_sheet_geom_v1.AffineSheet, render_phys.phys, the L8-era geometry) serves the slug with
no code change. Also `<out>/report.json` (the PROOF, run here):
  * the record == frame.json's embedded "candidate_transform" (equal after the JSON round trip, key by key);
  * v1's AffineSheet built from the written file and v2's LatLonSheet built from the frame record agree BIT FOR BIT on every
    adapter method (mean_step_km, step_at on a 7 x 7 grid, geom_grid on a 37 x 41 window (five arrays), geom_rows, geom_point,
    kernel_params, latlon and area_km2 on the grid) -- they are the same NativeTransform arithmetic;
  * the latitude / longitude of the frame's corners against the frame definition (cell centre (0, 0) at lat_n - dlat/2,
    lon_w + dlon/2).
NOTE for the integrator: once this file exists, cearoi_s12_sheet_geom_v2's dispatch takes the refit path for the slug
(AffineSheet, the same numbers; `frame_kind` and driver v35/v36's `sheet_geom_v35` report key no longer appear), and any tool
that enumerates `refit_drymatched_20260918/*` (plates_gazetteer_v1 lists the folder) sees one more sheet.
"""
import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

import numpy as np

PROJECT = Path(os.environ["CEAROI_PROJECT"]) if os.environ.get("CEAROI_PROJECT") else Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_s12_sheet_geom_v1 as V1  # noqa: E402
import cearoi_s12_sheet_geom_v2 as V2  # noqa: E402

KEYS = ("source_shape", "reduced_shape", "reflect", "rotation_deg", "crop_yxyx", "scaled_shape", "offset_yx", "world_shape", "nominal_scale")


def same(a, b):
    a = np.asarray(a); b = np.asarray(b)
    return bool(a.shape == b.shape and a.dtype == b.dtype and np.array_equal(a, b))


def proof(slug, rec, out):
    H, W = int(rec["H"]), int(rec["W"])
    old = V1.REFIT
    V1.REFIT = out.parent                      # the written file, read by v1's own class
    try:
        g1 = V1.AffineSheet(slug, H, W)
    finally:
        V1.REFIT = old
    g2 = V2.LatLonSheet(slug, H, W, frame=rec)
    ok = {}
    ok["mean_step_km"] = g1.mean_step_km() == g2.mean_step_km()
    pts = [(float(y), float(x)) for y in np.linspace(0, H - 1, 7) for x in np.linspace(0, W - 1, 7)]
    ok["step_at"] = all(g1.step_at(y, x) == g2.step_at(y, x) for y, x in pts)
    ys = np.arange(1200, 1237, dtype=np.float64); xs = np.arange(900, 941, dtype=np.float64)
    a, b = g1.geom_grid(ys, xs), g2.geom_grid(ys, xs)
    ok["geom_grid"] = all(same(a[k], b[k]) for k in ("gyy", "gxy", "gyx", "gxx", "area_km2"))
    a, b = g1.geom_rows(ys, 777.0), g2.geom_rows(ys, 777.0)
    ok["geom_rows"] = all(same(a[k], b[k]) for k in ("gyy", "gxy", "gyx", "gxx", "area_km2"))
    a, b = g1.geom_point(1500.0, 1200.0), g2.geom_point(1500.0, 1200.0)
    ok["geom_point"] = all(same(a[k], b[k]) for k in ("gyy", "gxy", "gyx", "gxx", "area_km2"))
    ok["kernel_params"] = same(g1.kernel_params(64, 128), g2.kernel_params(64, 128))
    YY, XX = np.meshgrid(np.linspace(0, H - 1, 23), np.linspace(0, W - 1, 19), indexing="ij")
    la1, lo1 = g1.latlon(YY, XX); la2, lo2 = g2.latlon(YY, XX)
    ok["latlon"] = same(la1, la2) and same(lo1, lo2)
    ok["area_km2"] = same(g1.area_km2(YY, XX), g2.area_km2(YY, XX))
    la, lo = g1.latlon(np.array([0.0, H - 1.0]), np.array([0.0, W - 1.0]))
    want_la = [rec["lat_n"] - rec["dlat_deg"] * 0.5, rec["lat_n"] - rec["dlat_deg"] * (H - 0.5)]
    want_lo = [rec["lon_w"] + rec["dlon_deg"] * 0.5, rec["lon_w"] + rec["dlon_deg"] * (W - 0.5)]
    err = dict(lat_deg=float(np.max(np.abs(np.asarray(la) - want_la))), lon_deg=float(np.max(np.abs(np.asarray(lo) - want_lo))))
    return ok, err, g1.describe()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", required=True)
    ap.add_argument("--out", required=True, help="the slug's folder, e.g. rf1/c1/refit_drymatched_20260918/farhold_group")
    a = ap.parse_args()
    fpath = Path(a.frame)
    rec = json.loads(fpath.read_text(encoding="utf-8"))
    slug = rec["slug"]
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    if out.name != slug:
        raise SystemExit(f"REFUSED: the folder must be named after the slug ({slug!r}), got {out.name!r}")
    t = V2.transform_record(rec)
    t = {k: t[k] for k in KEYS}
    emb = rec.get("candidate_transform")
    out.mkdir(parents=True)
    (out / "candidate_transform.json").write_text(json.dumps(t, indent=2), encoding="utf-8")
    back = json.loads((out / "candidate_transform.json").read_text(encoding="utf-8"))
    eq_emb = None if emb is None else bool(all(back[k] == emb.get(k) for k in KEYS))
    ok, err, desc = proof(slug, rec, out)
    green = all(ok.values()) and err["lat_deg"] < 1e-9 and err["lon_deg"] < 1e-9 and eq_emb is not False
    rep = dict(producer=Path(__file__).name, date=str(date.today()), slug=slug, frame=str(fpath),
               authority="R107-10 (the group frame); the integrator's post-D geometry choice (a data generation, 2026-10-01)",
               record=t, equals_frame_embedded_record=eq_emb, roundtrip_equal=bool(back == t),
               proof_v1_affine_vs_v2_latlon_bitexact=ok, corner_error=err, v1_describe=desc, all_green=bool(green),
               note="the dispatch of cearoi_s12_sheet_geom_v2 takes the refit path once this file exists (AffineSheet: the same numbers)")
    (out / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("equals_frame_embedded_record", "roundtrip_equal", "proof_v1_affine_vs_v2_latlon_bitexact", "corner_error", "all_green")}))
    if not green:
        raise SystemExit("REFUSED: the written record does not reproduce the frame (see report.json)")


if __name__ == "__main__":
    main()
