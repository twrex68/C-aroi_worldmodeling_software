#!/usr/bin/env python3
"""
c1_pass2_compare_v2.py -- pass-2 lever comparison, v1 + the SEASONAL record (for R81 lever D, lake storage routing).
Generation names are given as format strings, so any driver version compares with any other:

    python c1_pass2_compare_v2.py --lever D --lever-fmt l8_routing_20260924_v16_p2d_{s} \
        --base-fmt l8_routing_20260923_v15_p2c_{s} --base-label p2c --out l8_pass2_leverD_compare_20260924_v1

Per sheet (as v1): runoff ratio, endorheic %, largest river annual Q -- plus its phase min/max. Per ruled great lake:
inflow/evap and deficit flag (as v1) plus the OUTLET's per-phase min / max (m3/s) read from river_Q_phase_m3s at the
exit pixel. Per sheet: the share of river cells (Q_ann >= 1 m3/s) with a DRY phase (phase Q = 0), and of large rivers
(Q_ann >= 1,000 m3/s) whose weakest phase is below 10% of their mean. Writes rf1/<out>/COMPARE.md + compare.json.
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SHEETS = ["alturasia", "arisca_ulthwain", "kal_torith", "kal_ushar", "karas_guran", "kethara", "maris", "sironia",
          "ela_tarem", "lp", "polnaria"]


def load(gen, s):
    rep = json.loads((RF / gen / f"{s}_l8_report.json").read_text(encoding="utf-8"))
    z = np.load(RF / gen / f"{s}_l8.npz")
    idx, qp, qa = z["river_idx"], z["river_Q_phase_m3s"], z["Q_ann_m3s"]
    W = qa.shape[1]
    qa_r = qa.ravel()[idx]
    m1 = qa_r >= 1.0
    dry = float((qp[m1].min(1) <= 0.0).mean()) if m1.any() else 0.0
    m2 = qa_r >= 1000.0
    weak = float((qp[m2].min(1) < 0.1 * qa_r[m2]).mean()) if m2.any() else 0.0
    pos = {int(v): i for i, v in enumerate(idx)} if idx.size < 5_000_000 else None

    def at(yx):
        if pos is None:
            return None
        i = pos.get(int(yx[0]) * W + int(yx[1]))
        return None if i is None else (float(qp[i].min()), float(qp[i].max()))
    return rep, dry, weak, at


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lever", required=True)
    ap.add_argument("--lever-fmt", required=True)
    ap.add_argument("--base-fmt", required=True)
    ap.add_argument("--base-label", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    OUT = RF / a.out
    if OUT.exists():
        raise SystemExit("REFUSED: exists")
    rows, lakes = [], []
    for s in SHEETS:
        b, bd, bw, bat = load(a.base_fmt.format(s=s), s)
        l_, ld, lw, lat_ = load(a.lever_fmt.format(s=s), s)
        tb, tl = (b["rivers_top"] or [{}])[0], (l_["rivers_top"] or [{}])[0]
        rows.append(dict(sheet=s, rr=(b["land"]["runoff_ratio"], l_["land"]["runoff_ratio"]),
                         endo=(b["land"]["endorheic_pct"], l_["land"]["endorheic_pct"]),
                         top_q=(tb.get("q_m3s"), tl.get("q_m3s")), top_min=(tb.get("q_min_phase"), tl.get("q_min_phase")),
                         top_max=(tb.get("q_max_phase"), tl.get("q_max_phase")), dry_share=(bd, ld), weak_large=(bw, lw),
                         storage=l_.get("lake_storage") and {k: v for k, v in l_["lake_storage"].items() if k != "earth_anchor"}))
        lb = {tuple(t["lakes"]): t for t in b["ruled_lakes"]}
        for t in l_["ruled_lakes"]:
            t0 = lb.get(tuple(t["lakes"]))
            r0 = t0["inflow_km3"] / t0["evap_km3"] if t0 and t0["evap_km3"] else None
            r1 = t["inflow_km3"] / t["evap_km3"] if t["evap_km3"] else None
            lakes.append(dict(sheet=s, lake=t["lakes"], ratio=(r0, r1), flag=(bool(t0 and t0.get("FLAG")), bool(t.get("FLAG"))),
                              outflow=(t0["outflow_m3s"] if t0 else None, t["outflow_m3s"]),
                              outlet_phase_minmax=(bat(t0["exit_yx"]) if t0 else None, lat_(t["exit_yx"]))))
    r0_ = json.loads((RF / a.lever_fmt.format(s=SHEETS[0]) / f"{SHEETS[0]}_l8_report.json").read_text(encoding="utf-8"))
    anchor = (r0_.get("lake_storage") or {}).get("earth_anchor")
    nb, nl = sum(x["flag"][0] for x in lakes), sum(x["flag"][1] for x in lakes)
    OUT.mkdir()
    (OUT / "compare.json").write_text(json.dumps(dict(producer=Path(__file__).name, date=str(date.today()), lever=a.lever,
        lever_fmt=a.lever_fmt, base_fmt=a.base_fmt, sheets=rows, ruled_lakes=lakes, deficit_flags=dict(base=nb, lever=nl),
        earth_anchor=anchor), indent=1, default=str), encoding="utf-8")
    f = lambda v: "-" if v is None else f"{v:,.0f}"
    mm = lambda p: "-" if not p else f"{p[0]:,.0f}..{p[1]:,.0f}"
    L = [f"# Pass 2 lever {a.lever} vs {a.base_label}", "", f"Deficit great lakes: **{nb} -> {nl}**.", "",
         "| sheet | runoff ratio | endorheic % | largest river m3/s (annual) | its phase min..max | river cells with a dry phase | large rivers weakest phase <10% |",
         "|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['sheet']} | {r['rr'][0]:.3f} -> {r['rr'][1]:.3f} | {r['endo'][0]:.1f} -> {r['endo'][1]:.1f} | "
                 f"{f(r['top_q'][0])} -> {f(r['top_q'][1])} | {f(r['top_min'][0])}..{f(r['top_max'][0])} -> "
                 f"{f(r['top_min'][1])}..{f(r['top_max'][1])} | {100*r['dry_share'][0]:.1f}% -> {100*r['dry_share'][1]:.1f}% | "
                 f"{100*r['weak_large'][0]:.0f}% -> {100*r['weak_large'][1]:.0f}% |")
    L += ["", "| sheet | lake | inflow/evap | deficit | outflow m3/s (annual) | outlet phase min..max m3/s |", "|---|---|---|---|---|---|"]
    for x in lakes:
        r0, r1 = x["ratio"]
        L.append(f"| {x['sheet']} | {x['lake']} | {'-' if r0 is None else f'{r0:.3f}'} -> {'-' if r1 is None else f'{r1:.3f}'} | "
                 f"{'yes' if x['flag'][0] else 'no'} -> {'yes' if x['flag'][1] else 'no'} | {f(x['outflow'][0])} -> {f(x['outflow'][1])} | "
                 f"{mm(x['outlet_phase_minmax'][0])} -> {mm(x['outlet_phase_minmax'][1])} |")
    if anchor:
        L += ["", "Earth anchor (Ladoga -> Neva; observed ~+-15-20%, peak Jul-Aug): " +
              "; ".join(f"w_coef {k}: +-{100*v['half_range_frac']:.0f}%, peak month {v['peak_month']}" for k, v in anchor.items())]
    (OUT / "COMPARE.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:17]))
    print(f"deficit lakes {nb} -> {nl}; wrote {OUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
