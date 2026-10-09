#!/usr/bin/env python3
"""
c1_pass2_compare_v1.py -- pass-2 lever comparison (R81): baseline vs lever, sheet by sheet.

    python c1_pass2_compare_v1.py --base-tag pass1 --lever-tag p2a --lever A --out l8_pass2_leverA_compare_v1

Reads the L8 routing reports (baseline = the pass-1 generations of record; lever = l8_routing_20260923_v15_<tag>_<slug>)
and the two L7 Koppen reports. Tabulates, per sheet: land P, runoff ratio, endorheic %, largest river; and for EVERY
ruled great lake: inflow / evaporation (the R79 deficit target), with deficit flags before and after. Also the Koppen
main-class shares. Writes rf1/<out>/COMPARE.md + compare.json.
"""
import argparse
import json
from datetime import date
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PASS1 = {"alturasia": "l8_routing_20260923_v8_r1_alturasia", "arisca_ulthwain": "l8_routing_20260923_v8_r1_arisca_ulthwain",
         "kal_torith": "l8_routing_20260923_v8_r1_kal_torith", "kal_ushar": "l8_routing_20260923_v8_r1_kal_ushar",
         "karas_guran": "l8_routing_20260923_v8_r1_karas_guran", "kethara": "l8_routing_20260923_v8_r1_kethara",
         "maris": "l8_routing_20260923_v8_r1_maris", "sironia": "l8_routing_20260923_v8_r1_sironia",
         "ela_tarem": "l8_routing_20260923_v8_p8", "lp": "l8_routing_20260923_v15_r7_lp",
         "polnaria": "l8_routing_20260923_v11_r3_polnaria"}
L7_BASE = "l7_koppen_20260922_v3_sth"


def rep(gen, slug):
    return json.loads((RF / gen / f"{slug}_l8_report.json").read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lever-tag", required=True)
    ap.add_argument("--lever", required=True)
    ap.add_argument("--base", default="pass1", help="'pass1' or a previous lever tag (e.g. p2a)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    OUT = RF / a.out
    if OUT.exists():
        raise SystemExit("REFUSED: exists")
    base_gen = (lambda s: PASS1[s]) if a.base == "pass1" else (lambda s: f"l8_routing_20260923_v15_{a.base}_{s}")
    rows, lakes = [], []
    for s in PASS1:
        b = rep(base_gen(s), s)
        l_ = rep(f"l8_routing_20260923_v15_{a.lever_tag}_{s}", s)
        rows.append(dict(sheet=s, rr_base=b["land"]["runoff_ratio"], rr_lever=l_["land"]["runoff_ratio"],
                         endo_base=b["land"]["endorheic_pct"], endo_lever=l_["land"]["endorheic_pct"],
                         q_base=b["rivers_top"][0]["q_m3s"] if b["rivers_top"] else 0, q_lever=l_["rivers_top"][0]["q_m3s"] if l_["rivers_top"] else 0))
        lb = {tuple(t["lakes"]): t for t in b["ruled_lakes"]}
        for t in l_["ruled_lakes"]:
            k = tuple(t["lakes"]); t0 = lb.get(k)
            r0 = t0["inflow_km3"] / t0["evap_km3"] if t0 and t0["evap_km3"] else None
            r1 = t["inflow_km3"] / t["evap_km3"] if t["evap_km3"] else None
            lakes.append(dict(sheet=s, lake=list(k), ratio_base=round(r0, 3) if r0 is not None else None, ratio_lever=round(r1, 3) if r1 is not None else None,
                              flag_base=bool(t0 and t0.get("FLAG")), flag_lever=bool(t.get("FLAG")),
                              outflow_base=t0["outflow_m3s"] if t0 else None, outflow_lever=t["outflow_m3s"]))
    def l7(gen):
        p = RF / gen / "report.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    k0, k1 = l7(L7_BASE if a.base == "pass1" else f"l7_koppen_20260922_v3_{a.base}"), l7(f"l7_koppen_20260922_v3_{a.lever_tag}")
    nb, nl = sum(x["flag_base"] for x in lakes), sum(x["flag_lever"] for x in lakes)
    OUT.mkdir()
    (OUT / "compare.json").write_text(json.dumps(dict(producer=Path(__file__).name, date=str(date.today()), lever=a.lever, lever_tag=a.lever_tag,
                                                      base=a.base, sheets=rows, ruled_lakes=lakes, koppen_base=k0.get("main_classes"),
                                                      koppen_lever=k1.get("main_classes"), deficit_flags=dict(base=nb, lever=nl)), indent=1, default=str), encoding="utf-8")
    L = [f"# Pass 2 lever {a.lever} (`{a.lever_tag}`) vs {a.base}", "", f"Deficit great lakes: **{nb} -> {nl}**.", "",
         "| sheet | runoff ratio | endorheic % | largest river m3/s |", "|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['sheet']} | {r['rr_base']:.3f} -> {r['rr_lever']:.3f} | {r['endo_base']:.1f} -> {r['endo_lever']:.1f} | {r['q_base']:,.0f} -> {r['q_lever']:,.0f} |")
    L += ["", "| sheet | lake | inflow/evap | deficit | outflow m3/s |", "|---|---|---|---|---|"]
    for x in lakes:
        f0 = "yes" if x["flag_base"] else "no"; f1 = "yes" if x["flag_lever"] else "no"
        L.append(f"| {x['sheet']} | {x['lake']} | {x['ratio_base']} -> {x['ratio_lever']} | {f0} -> {f1} | {x['outflow_base']} -> {x['outflow_lever']} |")
    L += ["", f"Koppen main classes: {a.base} {k0.get('main_classes')} -> lever {k1.get('main_classes')}"]
    (OUT / "COMPARE.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:18]))
    print(f"deficit lakes {nb} -> {nl}; wrote {OUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
