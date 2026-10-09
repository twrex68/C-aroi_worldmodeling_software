"""c1_land_area_canon_v1.py -- the canon land figures by the native per-cell measure (R108-2, 2026-10-01: the author adopted
the native measure as the canon land figures, ADQ-152 a).

CONVENTION (the canon's, R44): a continent's area INCLUDES its inland lakes -- R44's figures were measured on the world grid,
where an inland lake is land; canon lists the lakes (2.62 M sq mi) as part of the land. The island-area table
(c1_island_areas_v2) counts dry land only (lakes excluded), so its 28.3% under-states the canon figure by the lakes; this
producer gives both. Per sheet, with every cell's own spherical area (cearoi_s12_sheet_geom_v1) on the rollout's partition:
dry land, inland lakes (class lake or a lake body), channels (class channel), ocean / fjord; the CONTINENT = the largest
component of (land | lake | channel), 8-connected (its lakes and lake islands inside it); the SEA ISLANDS = every other
component (with any lakes on them). The world total adds the Farhold world islands from the Stage H outline (Agent K's
feathered 1 km outlines, R107-13) as given on the command line, and the planet's area from cearoi_metric_v1's radius.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_metric_v1 as M
import cearoi_s12_sheet_geom_v1 as SG
from c1_island_areas_v1 import PART, RF, PROJECT, SQMI_KM2, area_grid
from c1_island_inventory_v2 import CONT


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--world-islands-km2", type=float, required=True, help="the Farhold world islands' total (Stage H outline)")
    ap.add_argument("--world-islands-source", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.mkdir(parents=True)
    R = float(M.R_KM) if hasattr(M, "R_KM") else float(M.RADIUS_KM)
    planet = 4.0 * np.pi * R * R
    per = {}
    for slug in PART:
        print(f"== {slug}", flush=True)
        P = np.load(RF / PART[slug] / f"{slug}_partition.npz")
        cls, lake_id = P["cls"], P["lake_id"]
        H, W = cls.shape
        area = area_grid(SG.sheet_geom(slug, H, W), H, W)
        lake = (cls == 2) | (lake_id > 0)
        chan = (cls == 3) & ~lake
        dry = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
        allL = dry | lake | chan
        lab, n = ndimage.label(allL, np.ones((3, 3), bool))
        km2 = np.bincount(lab.ravel(), weights=area.ravel(), minlength=n + 1)
        main_i = int(np.argmax(km2[1:]) + 1)
        mmask = lab == main_i
        per[slug] = dict(continent=CONT[slug], partition=PART[slug],
                         dry_km2=round(float(area[dry].sum()), 1), lake_km2=round(float(area[lake].sum()), 1),
                         channel_km2=round(float(area[chan].sum()), 1),
                         continent_incl_lakes_km2=round(float(km2[main_i]), 1),
                         continent_lakes_km2=round(float(area[mmask & lake].sum()), 1),
                         sea_islands=int(n - 1), sea_islands_incl_lakes_km2=round(float(km2.sum() - km2[0] - km2[main_i]), 1))
        v = per[slug]
        v["land_incl_lakes_km2"] = round(v["dry_km2"] + v["lake_km2"] + v["channel_km2"], 1)
        for k in list(v):
            if k.endswith("_km2"):
                v[k.replace("_km2", "_Msqmi")] = round(v[k] / SQMI_KM2 / 1e6, 4)
        print("   ", {k: v[k] for k in ("continent_incl_lakes_Msqmi", "lake_Msqmi", "sea_islands_incl_lakes_Msqmi", "land_incl_lakes_Msqmi")}, flush=True)
        del area, lab, cls, lake_id
    tot = lambda k: sum(v[k] for v in per.values())
    world_isl = float(a.world_islands_km2)
    land_canon = tot("land_incl_lakes_km2") + world_isl
    land_dry = tot("dry_km2") + world_isl
    summary = dict(planet_km2=round(planet, 0), planet_Msqmi=round(planet / SQMI_KM2 / 1e6, 3), radius_km=R,
                   sheets_land_incl_lakes_Msqmi=round(tot("land_incl_lakes_km2") / SQMI_KM2 / 1e6, 3),
                   sheets_lakes_Msqmi=round(tot("lake_km2") / SQMI_KM2 / 1e6, 3),
                   sheets_channels_Msqmi=round(tot("channel_km2") / SQMI_KM2 / 1e6, 4),
                   continents_incl_lakes_Msqmi=round(tot("continent_incl_lakes_km2") / SQMI_KM2 / 1e6, 3),
                   sea_islands_incl_lakes_Msqmi=round(tot("sea_islands_incl_lakes_km2") / SQMI_KM2 / 1e6, 3),
                   world_islands_Msqmi=round(world_isl / SQMI_KM2 / 1e6, 3), world_islands_source=a.world_islands_source,
                   LAND_CANON_Msqmi=round(land_canon / SQMI_KM2 / 1e6, 3), LAND_CANON_share_pct=round(100 * land_canon / planet, 3),
                   dry_land_only_Msqmi=round(land_dry / SQMI_KM2 / 1e6, 3), dry_land_only_share_pct=round(100 * land_dry / planet, 3),
                   R44=dict(land_Msqmi=155.13, share_pct=28.9))
    doc = dict(producer="c1_land_area_canon_v1.py", date=str(date.today()),
               authority="R108-2 (ADQ-152 a: the native measure adopted as the canon land figures); R44 (the convention: lakes are land)",
               convention="a continent includes its inland lakes and channels; sea islands with their lakes; ocean and fjord water excluded",
               summary=summary, per_sheet=per)
    (out / "land_area_canon.json").write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print("summary:", json.dumps(summary))


if __name__ == "__main__":
    main()
