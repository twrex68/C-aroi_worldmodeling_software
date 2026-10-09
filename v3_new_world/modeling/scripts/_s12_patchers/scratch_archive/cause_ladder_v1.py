#!/usr/bin/env python3
r"""cause_ladder_v1.py -- Worker B: CAUSE ATTRIBUTION by the stage ladder.

For each attribution site, measure the comb/orientation suite through the SAVED stages
C(start) -> D raw -> D fitted -> seam -> glacial -> F -> integrity, at equal scale (the site's own coarser-axis
spacing), and show at which stage axis_lock / coherence / comb-peak appears or worsens. Decides: source/class
geometry (start), the grown drainage skeleton (raw), the post-growth envelope fit (fitted), or a later operator.
ONLY READS rf1. Writes out/cause_ladder_v1.json.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cearoi_comb_metrics_v1 as CM
A1 = HERE.parent / "worker_A1" / "out"
RF = CM.RF
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)

SCAN = json.loads((A1 / "gate_table_scan_raw_v1.json").read_text(encoding="utf-8"))
GEN = {r["slug"]: {k: v.get("generation") for k, v in r["stages"].items()} for r in SCAN["rows"]}

def stage_paths(slug):
    g = GEN[slug]
    sd = RF / g["stage_d"]
    out = {
        "C_start": sd / f"{slug}_lem_start.npy",
        "D_raw":   sd / f"{slug}_lem_raw.npy",
        "D_fit":   sd / f"{slug}_lem.npy",
        "seam":    RF / g["seam"] / f"{slug}_seam_graded.npy",
        "glacial": RF / g["glacial"] / f"{slug}_glacial.npy",
        "F":       RF / g["plains_f"] / f"{slug}_elev_v17.npy",
        "integ":   RF / g["integrity"] / f"{slug}_elev_integrity.npy",
    }
    return {k: v for k, v in out.items() if v.exists()}

LADDER = ["C_start", "D_raw", "D_fit", "seam", "glacial", "F", "integ"]

SITES = [
    dict(key="kt_fjord_comb", slug="kal_torith", cy=1959, cx=706, fam="fjord", rel_min=250,
         note="KT fjord q0.2 (atlas: ax1.86, raster spectral peak prom2.65 ang0)"),
    dict(key="lp_himalaya", slug="lp", cy=4259, cx=3460, fam="range", rel_min=400,
         note="LP himalayan range (evidence: grid-aligned lattice)"),
    dict(key="lp_volcanic", slug="lp", cy=5627, cx=7981, fam="range", rel_min=400,
         note="LP volcanic range (atlas worst LP, ax2.45 ent0.24)"),
    dict(key="au_fjord", slug="arisca_ulthwain", cy=3655, cx=6348, fam="fjord", rel_min=250,
         note="AU fjord upland q0.8 (coh0.64)"),
    dict(key="et_canyon_edge", slug="ela_tarem", cy=1535, cx=2326, fam="canyon", rel_min=250,
         note="ET canyon plateau 30000 (geometric support edge)"),
    dict(key="kethara_control", slug="kethara", cy=986, cx=4372, fam="fjord", rel_min=250,
         note="Kethara fjord q0.5 (dendritic CONTROL)"),
    dict(key="sironia_plain_join", slug="sironia", cy=3968, cx=4032, fam="plain", rel_min=150,
         note="Sironia plains sample 2 (ax2.76 ent0.23: plain comb / lobed join candidate)"),
]

def main():
    results = {}
    for s in SITES:
        sp = stage_paths(s["slug"])
        row = {"site": s, "ladder": {}}
        for st in LADDER:
            if st not in sp:
                row["ladder"][st] = {"missing": True}; continue
            try:
                met, _ = CM.model_window(sp[st], s["slug"], s["cy"], s["cx"], rel_min=s["rel_min"])
                cs = met.get("comb_spectral") or {}
                row["ladder"][st] = dict(
                    axis_lock=met["axis_lock"],
                    coh50=met["coherence"][1] if met["coherence"] else None,
                    orient_entropy=met["orient_entropy"],
                    comb_prom=cs.get("prominence"), comb_lam=cs.get("spacing_km"), comb_ang=cs.get("angle_from_raster_deg"),
                    rough=met["rough_share"], rel_p50=met["rel_p50"], s_km=met.get("_s_km"))
            except Exception as e:
                row["ladder"][st] = {"error": str(e)[:120]}
        results[s["key"]] = row
    (OUT / "cause_ladder_v1.json").write_text(json.dumps(results, indent=1), encoding="utf-8")

    for key, row in results.items():
        s = row["site"]
        print(f"\n=== {key}  [{s['slug']}]  {s['note']} ===")
        print(f"  {'stage':8s} {'axlock':>6s} {'coh50':>6s} {'oent':>5s} {'prom':>5s} {'lam':>5s} {'ang':>5s} {'rough':>5s} {'rel50':>6s}")
        for st in LADDER:
            e = row["ladder"].get(st, {})
            if e.get("missing") or e.get("error"):
                print(f"  {st:8s} {e.get('error','MISSING')}")
                continue
            print(f"  {st:8s} {str(e['axis_lock']):>6s} {str(e['coh50']):>6s} {str(e['orient_entropy']):>5s} "
                  f"{str(e['comb_prom']):>5s} {str(e['comb_lam']):>5s} {str(e['comb_ang']):>5s} {str(e['rough']):>5s} {str(e['rel_p50']):>6s}")


if __name__ == "__main__":
    main()
