"""c1_world_island_frames_v1.py -- the Stage H FRAME RECORDS (Agent K, 2026-10-01; PROPOSED producer).

R107-10 / ADQ-148 (b): ONE Farhold group frame at 1.0 km/px (R85-1 / ADQ-77 a), local equirectangular (rows uniform in
latitude, dlat = 1 km / KM_PER_DEG; columns uniform in longitude, dlon = 1 km at the frame's centre latitude).
Extent: the union of the five drawn bodies' art bboxes (the world art at 8.06 km/px, R16-4; measured by Agent K k03),
EXTENDED by the R107-2 completion envelopes (each clipped straight coast may move outward by up to 30% of its length:
W-ISL-02 south, W-ISL-06 east), plus a 100 km ocean margin; H and W rounded up to multiples of 16.
Per-body frames (option a, superseded by R107-10) can still be written with --per-body, for the frame-agnostic proof.

    python c1_world_island_frames_v1.py --out <dir> [--per-body]

Writes <out>/<slug>/frame.json (the record cearoi_s12_sheet_geom_v2.LatLonSheet reads) and <out>/frames_index.json.
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

import os  # noqa: E402

HERE = Path(__file__).resolve().parent
# installed in v3_new_world/modeling/scripts: the project is parents[3]; run from elsewhere: set CEAROI_PROJECT
PROJECT = Path(os.environ.get("CEAROI_PROJECT", str(Path(__file__).resolve().parents[3])))
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
sys.path.insert(0, str(HERE))
import cearoi_metric_v1 as M  # noqa: E402
import cearoi_s12_sheet_geom_v2 as SG2  # noqa: E402

KMD = M.KM_PER_DEG
MARGIN_KM = 100.0
COMPLETION_SHARE = 0.30     # R107-2: "can vary as much as 30% from the original straight"
ART_DLAT, ART_DLON = 2 * M.WORLD_LAT_MAX / 3848, 360.0 / 8192
# the drawn bodies on the world art (Agent K k03, B < 180 component bboxes, pixel CENTRES; 8.06 km/px)
BODIES = {
    "W-ISL-01": dict(slug="w_isl_01_titha", name="Titha", bbox=(-0.153, -9.977, 9.998, 16.062)),
    "W-ISL-02": dict(slug="w_isl_02", name="(unnamed)", bbox=(-7.740, -10.722, 6.570, 10.657),
                     clip=dict(edge="south", length_km=324.8)),
    "W-ISL-03": dict(slug="w_isl_03", name="(unnamed; W-ISL-04 = its south lobe, R107-1)", bbox=(-0.417, -3.706, 7.405, 9.426)),
    "W-ISL-05": dict(slug="w_isl_05_mon_alar", name="Mon Alar", bbox=(5.548, 0.373, 8.503, 16.897)),
    "W-ISL-06": dict(slug="w_isl_06", name="(unnamed; UNLEDGERED-B)", bbox=(-2.171, -4.100, 16.018, 17.600),
                     clip=dict(edge="east", length_km=249.4)),
}


def envelope_bbox(b):
    lat_max, lat_min, lon_min, lon_max = b["bbox"]
    c = b.get("clip")
    if c:
        reach = COMPLETION_SHARE * c["length_km"]
        if c["edge"] == "south":
            lat_min = lat_min - ART_DLAT / 2 - reach / KMD
        else:
            lon_max = lon_max + ART_DLON / 2 + reach / (KMD * np.cos(np.radians(0.5 * (lat_max + lat_min))))
    return lat_max, lat_min, lon_min, lon_max


def make_frame(slug, lat_max, lat_min, lon_min, lon_max, bodies, margin_km=MARGIN_KM):
    phic = 0.5 * (lat_max + lat_min)
    cosc = np.cos(np.radians(phic))
    lat_n = lat_max + margin_km / KMD
    lat_s = lat_min - margin_km / KMD
    lon_w = lon_min - margin_km / (KMD * cosc)
    lon_e = lon_max + margin_km / (KMD * cosc)
    dlat, dlon = 1.0 / KMD, 1.0 / (KMD * cosc)
    H = int(np.ceil((lat_n - lat_s) / dlat)); H = ((H + 15) // 16) * 16
    W = int(np.ceil((lon_e - lon_w) / dlon)); W = ((W + 15) // 16) * 16
    rec = dict(slug=slug, kind="latlon", lat_n=float(lat_n), lon_w=float(lon_w), dlat_deg=float(dlat),
               dlon_deg=float(dlon), H=H, W=W, phi_c=float(phic), lat_s=float(lat_n - H * dlat),
               lon_e=float(lon_w + W * dlon), world_shape=[481, 1024], margin_km=margin_km, bodies=bodies,
               cell_center_00=[float(lat_n - dlat / 2), float(lon_w + dlon / 2)],
               ew_step_km=[float(np.cos(np.radians(lat_n - dlat / 2)) / cosc),
                           float(np.cos(np.radians(lat_n - (H - 0.5) * dlat)) / cosc)],
               authority="R85-1 (ADQ-77 a: 1.0 km/px), R107-10 (ADQ-148 b: one group frame), R107-2 (the 30% envelope)",
               producer=Path(__file__).name, date=str(date.today()))
    rec["candidate_transform"] = SG2.transform_record(rec)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--per-body", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    recs = {}
    env = {k: envelope_bbox(b) for k, b in BODIES.items()}
    lat_max = max(e[0] for e in env.values()); lat_min = min(e[1] for e in env.values())
    lon_min = min(e[2] for e in env.values()); lon_max = max(e[3] for e in env.values())
    recs["farhold_group"] = make_frame("farhold_group", lat_max, lat_min, lon_min, lon_max, list(BODIES))
    if a.per_body:
        for k, b in BODIES.items():
            recs[b["slug"]] = make_frame(b["slug"], *env[k], [k])
    for slug, rec in recs.items():
        p = out / slug
        if (p / "frame.json").exists():
            raise SystemExit(f"REFUSED: {p / 'frame.json'} exists")
        p.mkdir(parents=True, exist_ok=True)
        (p / "frame.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
        print(slug, rec["H"], "x", rec["W"], f"= {rec['H'] * rec['W'] / 1e6:.2f} M cells; phi_c {rec['phi_c']:.3f};",
              f"lat {rec['lat_n']:.3f}..{rec['lat_s']:.3f}, lon {rec['lon_w']:.3f}..{rec['lon_e']:.3f};",
              f"E-W step {rec['ew_step_km'][0]:.5f}..{rec['ew_step_km'][1]:.5f} km")
    (out / "frames_index.json").write_text(json.dumps(dict(
        producer=Path(__file__).name, date=str(date.today()), bodies=BODIES,
        frames={k: {kk: v[kk] for kk in ("H", "W", "lat_n", "lat_s", "lon_w", "lon_e", "phi_c", "dlat_deg", "dlon_deg")}
                for k, v in recs.items()}), indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
