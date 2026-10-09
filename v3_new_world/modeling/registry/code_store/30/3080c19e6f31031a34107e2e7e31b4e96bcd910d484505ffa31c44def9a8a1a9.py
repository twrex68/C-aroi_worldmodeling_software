#!/usr/bin/env python3
"""
c1_north_fragments_v1.py  --  where the cold sits: the thermal-core baseline
mapped onto the northern basin's deep fragments.

Author, deferring the Sea Walls decision: *"Decide after the core baseline"* --
look at where the cold actually sits, then choose the wall treatment.

The fragments are reconstructed exactly as bed v7's partition test defines
them: connected ocean poleward of 50 N deeper than 1.15 x the 610 m wall crest
(701.5 m), with longitude wrap. Bed v7 found 14 above 0.5 M sq mi against
canon's 3 seas of 5.5-6.0.

Run:  python c1_north_fragments_v1.py
"""

import json
from pathlib import Path

import numpy as np
from scipy import ndimage

import cearoi_metric_v1 as M

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
NAMES = {0: "Alturasia", 1: "Arisca-Ulthwain", 2: "Ela Tarem", 3: "Kal Torith",
         4: "Kal Ushar", 5: "Karas Guran", 6: "Kethara", 7: "L/P", 8: "Maris",
         9: "Sironia", 10: "Polnaria", 254: "world islands"}
CREST_M = 610.0


def main():
    b = np.load(RF / "bathymetry_20260922_v7/bathymetry_v7.npz")
    zb, landw, own = b["z_bed"], b["land"], b["owner"]
    H, W = landw.shape
    lat, lon = M.world_latlon((H, W))
    LA = np.repeat(lat[:, None], W, 1)
    LO = np.repeat((lon % 360)[None, :], H, 0)
    cell = np.repeat(np.atleast_1d(
        M.cell_area_km2(lat, 2 * M.WORLD_LAT_MAX / H, 360.0 / W))[:, None], W, 1)

    sea = (~landw) & (LA > 50) & (-zb > CREST_M * 1.15)
    lab3, _ = ndimage.label(np.concatenate([sea] * 3, axis=1))
    lab = lab3[:, W:2 * W]

    t = np.load(RF / "l4_thermal_core_20260922_v2/thermal_core_v1.npz")
    SSTs, ICEs = t["SST"], t["ice"]
    MRs, MCs = SSTs.shape
    ri = np.clip(np.round((90 - LA) / 180 * MRs - 0.5).astype(int), 0, MRs - 1)
    cj = np.clip(np.round(LO / 360 * MCs - 0.5).astype(int), 0, MCs - 1) % MCs
    SST, ICE = SSTs[ri, cj], ICEs[ri, cj]

    rows = []
    for k in np.unique(lab):
        if k == 0:
            continue
        m = lab == k
        area = float(cell[m].sum() * 0.386102 / 1e6)
        if area < 0.5:
            continue
        ring = ndimage.binary_dilation(m, np.ones((5, 5)), iterations=2) & landw
        border = {}
        for o in own[ring]:
            border[int(o)] = border.get(int(o), 0) + 1
        top = [NAMES.get(o, str(o)) for o, _ in
               sorted(border.items(), key=lambda x: -x[1])[:3]]
        yy, xx = np.where(m)
        clon = float(np.degrees(np.arctan2(np.sin(np.radians(lon[xx])).mean(),
                                           np.cos(np.radians(lon[xx])).mean())) % 360)
        rows.append(dict(area_Msqmi=round(area, 2),
                         sst_C=round(float(np.mean(SST[m])), 2),
                         ice_frac=round(float(np.mean(ICE[m])), 3),
                         lat_mean=round(float(lat[yy].mean()), 1),
                         lon_centre=round(clon, 0), bordered_by=top))
    rows.sort(key=lambda r: -r["area_Msqmi"])

    print("=" * 78)
    print("WHERE THE COLD SITS -- northern deep fragments (> 701 m, poleward of 50N)")
    print("thermal core v2, NO overflow")
    print("=" * 78)
    print(f"{'#':>3}{'M sq mi':>9}{'SST C':>8}{'ice':>6}{'lat':>7}{'lon':>7}   bordered by")
    for n, r in enumerate(rows, 1):
        print(f"{n:>3}{r['area_Msqmi']:>9.2f}{r['sst_C']:>+8.2f}"
              f"{100*r['ice_frac']:>5.0f}%{r['lat_mean']:>7.1f}{r['lon_centre']:>7.0f}"
              f"   {', '.join(r['bordered_by'])}")
    tot = sum(r["area_Msqmi"] for r in rows)
    big3 = sum(r["area_Msqmi"] for r in rows[:3])
    print(f"\n{len(rows)} fragments > 0.5 M sq mi, total {tot:.2f} M sq mi "
          f"(canon: 3 seas x 5.5-6.0 = 16.5-18.0)")
    print(f"largest three together: {big3:.2f} M sq mi = "
          f"{100*big3/tot:.0f}% of the fragmented basin")
    out = RF / "l4_thermal_core_20260922_v2/north_fragments.json"
    out.write_text(json.dumps(dict(fragments=rows, total_Msqmi=round(tot, 2),
                                   crest_m=CREST_M), indent=1), encoding="utf-8")
    print(f"wrote {out.name}")


if __name__ == "__main__":
    main()
