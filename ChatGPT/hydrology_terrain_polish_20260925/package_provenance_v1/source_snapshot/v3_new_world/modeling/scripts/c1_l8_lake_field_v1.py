#!/usr/bin/env python3
"""
c1_l8_lake_field_v1.py -- pass-2 lever A (R81): the climate-grid FRESHWATER FIELD from L8's actual water bodies.

For each sheet's L8 generation of record, the water pixels are:
  * ruled great lakes (partition lake_id > 0);
  * standing lakes in depressions that fill and spill (reservoir > 0, not breached, not endorheic);
  * valley lakes of breached mountain valleys (`valley_lake`);
  * terminal lakes of endorheic basins (`terminal_lake`).
A reservoir is endorheic if any of its pixels is a terminal (rcv == -2). The Riftlands aquifers are underground and
not water surface. Each native water pixel's true area (cearoi_sheet_geom_v2) goes to the nearest cell of the
656 x 1312 climate grid (lat from air2d; lon = j x 360 / 1312, the L6 convention); f_lake = water area / cell area
(the L6 cell-area formula), clipped to [0, 1].
Writes rf1/l8_lake_field_<date>_v1/lake_field_v1.npz (f_lake, lat) + report.json, comparing with the physics-mask field.
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image

import cearoi_climate_loader_v1 as CL
import cearoi_metric_v1 as M
import cearoi_sheet_geom_v2 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PASS1 = {"alturasia": "l8_routing_20260923_v8_r1_alturasia", "arisca_ulthwain": "l8_routing_20260923_v8_r1_arisca_ulthwain",
         "kal_torith": "l8_routing_20260923_v8_r1_kal_torith", "kal_ushar": "l8_routing_20260923_v8_r1_kal_ushar",
         "karas_guran": "l8_routing_20260923_v8_r1_karas_guran", "kethara": "l8_routing_20260923_v8_r1_kethara",
         "maris": "l8_routing_20260923_v8_r1_maris", "sironia": "l8_routing_20260923_v8_r1_sironia",
         "ela_tarem": "l8_routing_20260923_v8_p8", "lp": "l8_routing_20260923_v15_r7_lp",
         "polnaria": "l8_routing_20260923_v11_r3_polnaria"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="v1")
    a = ap.parse_args()
    OUT = RF / f"l8_lake_field_{date.today():%Y%m%d}_{a.tag}"
    if OUT.exists():
        raise SystemExit("REFUSED: exists")
    A2, a2m = CL.load("air2d", purpose="solve", expect_keys=["land", "lat"])
    PM, pmm = CL.load("physics_mask", purpose="solve", expect_keys=["f_lake"])
    land, LAT = A2["land"].astype(bool), A2["lat"].astype(np.float64)
    MR, MC = land.shape
    R_M = M.RADIUS_KM
    ca = (R_M ** 2) * np.radians(360.0 / MC) * np.abs(np.sin(np.radians(LAT + 90.0 / MR)) - np.sin(np.radians(LAT - 90.0 / MR)))
    water_km2 = np.zeros((MR, MC))
    per_sheet = {}
    for slug, gen in PASS1.items():
        z = np.load(RF / gen / f"{slug}_l8.npz")
        res, rcv = z["reservoir"], z["rcv"]
        H, W = res.shape
        lake_id = np.load(SG.partition_path(slug))["lake_id"]
        term = rcv.reshape(H, W) == -2
        endo_ids = np.unique(res[term & (res > 0)])
        breached = z["breached"] if "breached" in z.files else np.zeros((H, W), bool)
        standing = (res > 0) & ~breached & ~np.isin(res, endo_ids) & (lake_id == 0)
        vl = z["valley_lake"] if "valley_lake" in z.files else np.zeros((H, W), bool)
        wat = (lake_id > 0) | standing | vl | z["terminal_lake"]
        wy, wx = np.nonzero(wat)
        g = SG.sheet_geom(slug)
        la, lo = g.latlon(wy.astype(np.float64), wx.astype(np.float64))
        ar = g.area_km2(wy.astype(np.float64), wx.astype(np.float64))
        ii = np.clip(np.searchsorted(LAT, la) - 1, 0, MR - 2)
        ii = np.where(np.abs(LAT[ii + 1] - la) < np.abs(LAT[ii] - la), ii + 1, ii) if LAT[0] < LAT[-1] else \
            np.argmin(np.abs(LAT[None, :] - la[:, None]), 1)
        jj = np.rint((lo % 360.0) / (360.0 / MC)).astype(int) % MC
        np.add.at(water_km2, (ii, jj), ar)
        per_sheet[slug] = dict(gen=gen, water_px=int(wat.sum()), water_km2=round(float(ar.sum())),
                               ruled=int((lake_id > 0).sum()), standing=int(standing.sum()), valley=int(vl.sum()),
                               terminal=int(z["terminal_lake"].sum()))
        print(f"  {slug:16s} water {per_sheet[slug]['water_km2']:>10,} km2  (ruled {per_sheet[slug]['ruled']:,} px, standing "
              f"{per_sheet[slug]['standing']:,}, valley {per_sheet[slug]['valley']:,}, terminal {per_sheet[slug]['terminal']:,})", flush=True)
    f_lake = np.where(land, np.clip(water_km2 / ca[:, None], 0.0, 1.0), 0.0)
    fl = PM["f_lake"].astype(np.float32)
    h, wv = fl.shape
    n_cap = int(round((90.0 - M.WORLD_LAT_MAX) * h / (2 * M.WORLD_LAT_MAX)))
    fl = np.vstack([np.zeros((n_cap, wv), np.float32), fl, np.zeros((n_cap, wv), np.float32)])
    f_old = np.asarray(Image.fromarray(fl, mode="F").resize((MC, MR), Image.BOX), float)
    f_old = np.where(land, np.clip(f_old, 0, 1), 0.0)
    AR = np.repeat(ca[:, None], MC, 1)
    tot_new = float((AR * f_lake).sum()); tot_old = float((AR * f_old).sum()); land_a = float(AR[land].sum())
    OUT.mkdir()
    np.savez_compressed(OUT / "lake_field_v1.npz", f_lake=f_lake.astype(np.float32), lat=LAT, f_lake_physics_mask=f_old.astype(np.float32))
    rep = dict(producer=Path(__file__).name, date=str(date.today()), authority="R81 lever A (pass 2: L8 lake surfaces into L6)",
               inputs=dict(l8=PASS1, air2d=a2m, physics_mask=pmm), per_sheet=per_sheet,
               freshwater_km2=dict(l8_field=round(tot_new), physics_mask=round(tot_old)),
               freshwater_pct_of_land=dict(l8_field=round(100 * tot_new / land_a, 3), physics_mask=round(100 * tot_old / land_a, 3)),
               lake_cells_gt30pct=dict(l8_field=int((f_lake > 0.3).sum()), physics_mask=int((f_old > 0.3).sum())))
    (OUT / "report.json").write_text(json.dumps(rep, indent=1, default=str), encoding="utf-8")
    print(f"freshwater: L8 field {tot_new/1e6:.3f} M km2 ({100*tot_new/land_a:.2f}% of land) vs physics mask "
          f"{tot_old/1e6:.3f} M km2 ({100*tot_old/land_a:.2f}%); lake cells >30%: {(f_lake>0.3).sum()} vs {(f_old>0.3).sum()}")


if __name__ == "__main__":
    main()
