#!/usr/bin/env python3
"""
c1_v17_window_score_v1.py -- score a full-sheet build (Stage D output and heights v17) on the ADQ-96 calibration windows
with the SAME instrument as the confirmation (plates_lem_sweep_v7.parity: Stage A's relief core; relief-relative ratios
= band RMS / Earth band RMS divided by the median-30-km-relief ratio; PASS = every band within +-25%, hull within +-30%).
Read-only over the generations.

    python c1_v17_window_score_v1.py --windows <lem_sweep_windows json> --builds lp:<lem dir>:<v17 dir> [ela_tarem:...] --out <new dir>
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np

import c1_dem_anchors_v1 as DA
import plates_lem_sweep_v7 as SW

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"


def score(z, cls, step, earth):
    sc = min(DA.SCALES_KM, key=lambda v: abs(v - step))
    anc = json.loads((RF / "dem_anchors_20260924_v1/anchors.json").read_text(encoding="utf-8"))["windows"][earth]["scales"][str(sc)]["relief_core"]
    pm = SW.parity(z, cls, step)
    ab = {k: pm["band_rms_m"][k] / anc["band_rms_m"][k] for k in ("2-6km", "6-15km", "15-40km")}
    ab["hull_deficit_30km"] = pm["hull_deficit_30km_m"] / anc["hull_deficit_30km_m"]
    rr = pm["local_relief_30km_m"]["median"] / anc["local_relief_30km_m"]["median"]
    rel = {k: round(v / rr, 2) for k, v in ab.items()}
    band_ok = all(abs(rel[k] - 1) <= 0.25 for k in ("2-6km", "6-15km", "15-40km"))
    hull_ok = abs(rel["hull_deficit_30km"] - 1) <= 0.30
    return dict(ratios=rel, relief30_ratio=round(rr, 2), band_ok=band_ok, hull_ok=hull_ok, passes=band_ok and hull_ok,
                abs_ratios={k: round(v, 2) for k, v in ab.items()})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--windows", required=True)
    ap.add_argument("--builds", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    W = json.loads(Path(a.windows).read_text(encoding="utf-8"))
    builds = {b.split(":")[0]: b.split(":")[1:] for b in a.builds}
    rows = []
    for wname, w in W.items():
        slug = w["slug"]
        if slug not in builds:
            continue
        lem, v17 = (Path(p) for p in builds[slug])
        rep = json.loads((lem / "report.json").read_text(encoding="utf-8"))
        part = rep["partition"]; step = rep["step_km"]
        y0, x0, h, wd = w["window"]
        sl = (slice(y0, y0 + h), slice(x0, x0 + wd))
        cls = np.load(RF / part / f"{slug}_partition.npz")["cls"][sl]
        earth = SW.FAM_WIN[w["family_code"]]
        zD = np.load(lem / f"{slug}_lem.npy", mmap_mode="r")[sl].astype(np.float64)
        zV = np.load(v17 / f"{slug}_elev_v17.npy", mmap_mode="r")[sl].astype(np.float64)
        zR = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[sl].astype(np.float64)
        row = dict(window=wname, slug=slug, earth=earth, box=[y0, x0, h, wd], record=score(zR, cls, step, earth),
                   stage_D=score(zD, cls, step, earth), v17=score(zV, cls, step, earth))
        rows.append(row)
        print(wname, "record", row["record"]["ratios"], "| D", row["stage_D"]["ratios"], row["stage_D"]["passes"],
              "| v17", row["v17"]["ratios"], row["v17"]["passes"], flush=True)
    out.mkdir(parents=True)
    (out / "v17_window_scores.json").write_text(json.dumps(dict(producer=Path(__file__).name, date=str(date.today()),
        instrument="plates_lem_sweep_v7.parity + relief-relative ratios (R88 criterion)", builds=a.builds, rows=rows), indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
