#!/usr/bin/env python3
"""
c1_l8_stage_summary_v1.py -- L8 rollout summary + the R76-1 SALT-BASIN WATCH.

    python c1_l8_stage_summary_v1.py --gens l8_routing_20260923_v8_r1_kal_ushar ... --out l8_stage1_summary_v1

For each sheet generation: runoff ratio, endorheic share, mass balance, breached valleys, largest
rivers, ruled-lake balances; and every TERMINAL (endorheic) basin with its terminal-lake area and the
inflow it evaporates (km3/yr) -- the author's watch item: "if this pattern creates large numbers of
large volume salt basins we will revisit that specific aspect" (R76-1).
Writes rf1/<out>/summary.json + SUMMARY.md (read-only on the generations).
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

import cearoi_sheet_geom_v1 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
REFIT = RF / "c1/refit_drymatched_20260918"
SEC_YEAR = 620.0 * 86400.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gens", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    OUT = RF / a.out
    if OUT.exists():
        raise SystemExit("REFUSED: summary generation exists")
    OUT.mkdir()
    sheets, basins_all = [], []
    for g in a.gens:
        GEN = RF / g
        rep_p = next(GEN.glob("*_l8_report.json"))
        slug = rep_p.name.replace("_l8_report.json", "")
        rep = json.loads(rep_p.read_text(encoding="utf-8"))
        z = np.load(GEN / f"{slug}_l8.npz")
        res, rcv, Q, tl = z["reservoir"].ravel(), z["rcv"], z["Q_ann_m3s"].ravel(), z["terminal_lake"].ravel()
        nt = SG.sheet_geom(slug)
        dy, dx = nt.mean_step_km()
        H, W = z["reservoir"].shape
        term = np.nonzero(rcv == -2)[0]
        rid = res[term]
        # a terminal pixel outside any reservoir label is an unlabelled sink (should be none)
        vol = np.bincount(rid, weights=Q[term].astype(np.float64), minlength=res.max() + 1) * SEC_YEAR / 1e9
        tla = np.bincount(res[tl], minlength=res.max() + 1) * dy * dx
        ids = np.nonzero(vol > 0)[0]
        ids = ids[ids > 0]
        rows = []
        for i in ids:
            pix = np.nonzero(res == i)[0] if vol[i] > 1.0 else None
            if pix is not None:
                yy, xx = pix // W, pix % W
                la, lo = nt.latlon(float(yy.mean()), float(xx.mean()))
                pos = (round(float(la), 1), round(float(lo), 1))
            else:
                pos = None
            rows.append(dict(sheet=slug, basin=int(i), inflow_km3_yr=round(float(vol[i]), 3),
                             terminal_lake_km2=round(float(tla[i]), 0), latlon=pos))
        rows.sort(key=lambda r: -r["inflow_km3_yr"])
        basins_all += rows
        big = [r for r in rows if r["inflow_km3_yr"] >= 1.0]
        mb = rep["checks"]["mass_km3"]
        sheets.append(dict(sheet=slug, gen=g, runoff_ratio=rep["land"]["runoff_ratio"], endorheic_pct=rep["land"]["endorheic_pct"],
                           land_km2=rep["land"]["area_km2"], mass_km3=mb, breached=rep.get("mountain_breach", {}).get("breached"),
                           terminal_basins=len(rows), terminal_basins_ge_1km3=len(big),
                           terminal_inflow_km3=round(sum(r["inflow_km3_yr"] for r in rows), 1),
                           terminal_lake_km2=round(sum(r["terminal_lake_km2"] for r in rows)),
                           largest_terminal=rows[:5], rivers_top=rep["rivers_top"][:5], ruled_lakes=rep["ruled_lakes"],
                           sinuosity=rep.get("sinuosity"), acyclic=rep["checks"]["acyclic"]))
    tot_land = sum(s["land_km2"] for s in sheets)
    summ = dict(producer=Path(__file__).name, date=str(date.today()), authority="R76-1 watch + R76-2 rollout", gens=a.gens,
                land_km2=tot_land,
                endorheic_pct_area_weighted=sum(s["endorheic_pct"] * s["land_km2"] for s in sheets) / tot_land,
                terminal_basins=sum(s["terminal_basins"] for s in sheets),
                terminal_basins_ge_1km3=sum(s["terminal_basins_ge_1km3"] for s in sheets),
                terminal_inflow_km3=sum(s["terminal_inflow_km3"] for s in sheets),
                largest_terminal=sorted(basins_all, key=lambda r: -r["inflow_km3_yr"])[:15], sheets=sheets)
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1, default=str), encoding="utf-8")
    L = [f"# L8 stage summary `{a.out}`", "", f"{len(sheets)} sheets, {tot_land/1e6:.1f} M km2 land. "
         f"Endorheic (area-weighted) **{summ['endorheic_pct_area_weighted']:.1f}%**. "
         f"R76-1 watch: **{summ['terminal_basins']:,} terminal basins**, of which **{summ['terminal_basins_ge_1km3']}** "
         f"evaporate >= 1 km3/yr; total terminal inflow {summ['terminal_inflow_km3']:,.0f} km3/yr.", "",
         "| sheet | runoff ratio | endorheic % | breached valleys | terminal basins (>=1 km3/yr) | terminal lake km2 | largest river m3/s | mass in = sea + term + evap (km3/yr) |",
         "|---|---:|---:|---:|---:|---:|---:|---|"]
    for s in sheets:
        m = s["mass_km3"]
        L.append(f"| {s['sheet']} | {s['runoff_ratio']:.3f} | {s['endorheic_pct']:.1f} | {s['breached']} | {s['terminal_basins']} ({s['terminal_basins_ge_1km3']}) | "
                 f"{s['terminal_lake_km2']:,} | {s['rivers_top'][0]['q_m3s'] if s['rivers_top'] else 0:,.0f} | "
                 f"{m['runoff_in']:,.0f} = {m['sea']:,.0f} + {m['terminal']:,.0f} + {m['reservoir_evap']:,.0f} |")
    L += ["", "## Largest terminal (salt) basins", "", "| sheet | inflow km3/yr | terminal lake km2 | centre lat, lon |", "|---|---:|---:|---|"]
    for r in summ["largest_terminal"]:
        L.append(f"| {r['sheet']} | {r['inflow_km3_yr']:,.2f} | {r['terminal_lake_km2']:,.0f} | {r['latlon']} |")
    L += ["", "## Ruled lakes", ""]
    for s in sheets:
        for t in s["ruled_lakes"]:
            L.append(f"- {s['sheet']} lake {t['lakes']}: inflow {t['inflow_km3']} km3/yr, evaporation {t['evap_km3']}, "
                     f"outflow {t['outflow_m3s']} m3/s" + ("  **DEFICIT FLAG**" if t.get("FLAG") else "")
                     + (f"  (author-sustained: {t['author_sustained']})" if t.get("author_sustained") else ""))
    (OUT / "SUMMARY.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:len(sheets) + 6]))
    print(f"wrote {OUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
