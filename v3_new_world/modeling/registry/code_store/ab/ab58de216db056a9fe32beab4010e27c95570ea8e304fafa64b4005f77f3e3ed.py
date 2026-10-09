#!/usr/bin/env python3
"""
c1_l8_world_islands_v1.py -- L8 stage 3b: the world-only islands and Titha (R74-1: routed on the world stitch; they exist
only there, owner 254, R5-4).

Runoff = stage A water balance (`l8_water_balance_20260923_v2_a2`, R75-2a alpha 1.26) on the 656x1312 climate grid,
bilinear to each stitch cell centre. Routing on `world_stitch_20260921_v1` elevations: priority flood from the island
coasts (cearoi_route_v2), steepest-descent receivers, annual accumulation. The cells are ~64 km, so these are island
totals and main-stem mouths, not detailed networks. Cell area is the stitch's area-preserving measure (lat band x lon
step on the 10,512.07 km sphere).
Writes rf1/l8_world_islands_20260923_v1/islands.json + islands.md.
"""
import json
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

import cearoi_metric_v1 as M
import cearoi_route_v2 as RT

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
ST = RF / "world_stitch_20260921_v1"
WB = RF / "l8_water_balance_20260923_v2_a2/water_balance_v1.npz"
OUT = RF / "l8_world_islands_20260923_v1"
SEC_YEAR = 620.0 * 86400.0


def main():
    if OUT.exists():
        raise SystemExit("REFUSED: exists")
    z = np.load(ST / "world_stitch_v1.npz")
    elev, owner = z["elev"].astype(np.float64), z["owner"]
    isl = owner == 254
    H, W = elev.shape
    lat1, lon1 = M.world_latlon((H, W))
    LA = np.repeat(lat1[:, None], W, 1); LO = np.repeat(lon1[None, :], W, 0)
    wb = np.load(WB)
    Qy, Py, latc = wb["Q_year"].astype(np.float64), wb["P_year"].astype(np.float64), wb["lat"].astype(np.float64)
    Rc, Cc = Qy.shape
    fr = np.interp(LA, latc, np.arange(Rc)) if latc[0] < latc[-1] else np.interp(-LA, -latc, np.arange(Rc))
    fc = (LO % 360.0) / (360.0 / Cc)
    q = ndimage.map_coordinates(Qy, [fr, fc], order=1, mode="nearest")
    p = ndimage.map_coordinates(Py, [fr, fc], order=1, mode="nearest")
    dlat = 2 * M.WORLD_LAT_MAX / H
    area = M.cell_area_km2(LA, dlat, 360.0 / W)
    outl = RT.outlets(isl)
    nog = np.zeros_like(isl)
    F, parent, order, seen = RT.priority_flood(elev, isl, outl, nog, nog)
    dy = dlat * M.KM_PER_DEG
    dx = float(np.mean(M.ew_km_per_deg(LA[isl]) * 360.0 / W))
    rcv = RT.receivers(F, parent, isl, outl, dy, dx)
    local = np.where(isl, q * area * 1e3, 0.0).ravel()           # m3 per Cearoi year
    ordk, acyc = RT.kahn_order(rcv, isl.ravel())
    acc = np.zeros(H * W)
    for i in ordk:
        acc[i] += local[i]
        if rcv[i] >= 0:
            acc[rcv[i]] += acc[i]
    lab, n = ndimage.label(isl, np.ones((3, 3), bool))
    rows = []
    rep = json.loads((ST / "report.json").read_text(encoding="utf-8"))
    for k in range(1, n + 1):
        m = (lab == k)
        mf = m.ravel()
        mouths = np.nonzero(mf & (rcv == -1))[0]
        a_ = float(area[m].sum())
        top = mouths[np.argmax(acc[mouths])] if mouths.size else None
        is_titha = bool(abs(LA[m].mean() + 5.3) < 3 and abs(LO[m].mean() - 13.2) < 4 and m.sum() > 100)
        rows.append(dict(island=k, cells=int(m.sum()), area_km2=round(a_), lat=round(float(LA[m].mean()), 2), lon=round(float(LO[m].mean()), 2),
                         peak_m=round(float(elev[m].max())), P_mm_yr=round(float((p[m] * area[m]).sum() / a_)),
                         runoff_mm_yr=round(float((q[m] * area[m]).sum() / a_)),
                         total_Q_m3s=round(float(local[mf].sum()) / SEC_YEAR, 1),
                         largest_mouth_m3s=round(float(acc[top]) / SEC_YEAR, 1) if top is not None else 0.0,
                         titha=is_titha))
    rows.sort(key=lambda r: -r["area_km2"])
    OUT.mkdir()
    (OUT / "islands.json").write_text(json.dumps(dict(
        producer=Path(__file__).name, date=str(date.today()), authority="R74-1 (world-only islands + Titha on the stitch), R5-4",
        inputs=dict(stitch=str((ST / "world_stitch_v1.npz").relative_to(PROJECT)), water_balance=str(WB.relative_to(PROJECT))),
        acyclic=bool(acyc), n_islands=len(rows), islands=rows), indent=1), encoding="utf-8")
    L = [f"# World-only islands + Titha: L8 pass 1 ({len(rows)} islands, acyclic {acyc})", "",
         "| island | cells | area km2 | lat, lon | peak m | P mm/yr | runoff mm/yr | total Q m3/s | largest mouth m3/s |",
         "|---|---:|---:|---|---:|---:|---:|---:|---:|"]
    for r in rows:
        L.append(f"| {'**Titha**' if r['titha'] else r['island']} | {r['cells']} | {r['area_km2']:,} | {r['lat']}, {r['lon']} | {r['peak_m']:,} | "
                 f"{r['P_mm_yr']:,} | {r['runoff_mm_yr']:,} | {r['total_Q_m3s']:,} | {r['largest_mouth_m3s']:,} |")
    (OUT / "islands.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:14]))


if __name__ == "__main__":
    main()
