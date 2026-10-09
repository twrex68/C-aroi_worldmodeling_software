"""Post-erosion drainage/partition rechecks (handoff §4.5; R40-2), run on
the FINAL per-sheet elevation build: v15 (LP, with craters), v14-20260921
(ET, corrected route), v14 (the other nine). Consolidated verification —
publish-blocking findings would refuse the stitch:

  C1 protected classes bit-exact vs v13 — EXCEPT inside the four canon
     crater windows on LP (R8-3/R40-2 authorizes that cut; overlap counted)
  C2 lake surfaces bit-exact AND one level per body (R12)
  C3 realized channel beds bit-exact (V8/V10/V11 carry-over); zero overlap
     between channels and crater windows
  C4 authored passes + corridors untouched
  C5 new below-sea land outside the rift/craters: DIAGNOSTIC count (the
     Riftlands is the only canon below-sea land, R16-2)

Output: rf1/final_rechecks_20260921_v1.json + console table.
"""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SLUGS = ["lp", "alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith",
         "kal_ushar", "karas_guran", "kethara", "maris", "polnaria",
         "sironia"]


def final_paths(slug):
    part = RF / ("partition_20260920_v4" if slug == "polnaria"
                 else "partition_20260920_v3")
    hts13 = RF / ("heights_v13_20260920_v4" if slug == "polnaria"
                  else "heights_v13_20260921_v5" if slug == "ela_tarem"
                  else "heights_v13_20260920_v3")
    if slug == "lp":
        fin = RF / "heights_v15_20260921_v1/lp_elev_v15.npy"
    elif slug == "ela_tarem":
        fin = RF / "heights_v14_20260921_v2/ela_tarem_elev_v14.npy"
    else:
        fin = RF / f"heights_v14_20260920_v1/{slug}_elev_v14.npy"
    return part, hts13, fin


def main():
    out = RF / "final_rechecks_20260921_v1.json"
    if out.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    crater_win = np.zeros(0, bool)
    lp_rows = json.loads((RF / "heights_v15_20260921_v1/lp_elev_v15.json")
                         .read_text(encoding="utf-8"))["craters"]
    results = {}
    all_green = True
    for slug in SLUGS:
        part, hts13, fin = final_paths(slug)
        z0 = np.load(hts13 / f"{slug}_elev_v13.npy", mmap_mode="r")
        zf = np.load(fin, mmap_mode="r")
        aux = np.load(hts13 / f"{slug}_elev_v13_aux.npz",
                      allow_pickle=False)
        pz = np.load(part / f"{slug}_partition.npz", allow_pickle=False)
        cls, lake = pz["cls"], pz["lake_id"]
        H, W = cls.shape
        exempt = np.zeros((H, W), bool)
        if slug == "lp":
            for r in lp_rows:
                y0, x0, y1, x1 = r["window"]
                exempt[y0:y1, x0:x1] = True
        protect = (aux["protect"] > 0) | np.isin(cls, (0, 1, 2, 3)) | \
            (lake > 0)
        pm = protect & ~exempt
        c1 = bool(np.array_equal(np.asarray(zf)[pm], np.asarray(z0)[pm]))
        prot_in_crater = int((protect & exempt).sum())
        lakes_ok = True
        levels = {}
        for lid in np.unique(lake[lake > 0]):
            vals = np.asarray(zf)[lake == lid]
            levels[int(lid)] = round(float(vals.min()), 2)
            if float(vals.max() - vals.min()) > 1e-3:
                lakes_ok = False
        chan = aux["chan_mask"]
        c3 = bool(np.array_equal(np.asarray(zf)[chan],
                                 np.asarray(z0)[chan]))
        chan_crater_overlap = int((chan & exempt).sum())
        passes = np.isin(cls, (7, 9))
        c4 = bool(np.array_equal(np.asarray(zf)[passes],
                                 np.asarray(z0)[passes]))
        land = pz["land_final"].astype(bool)
        rift = cls == 10
        below0 = land & ~rift & ~exempt & (np.asarray(zf) < 0.0)
        below0_v13 = land & ~rift & ~exempt & (np.asarray(z0) < 0.0)
        new_below = int((below0 & ~below0_v13).sum())
        row = dict(C1_protected_bitexact=c1,
                   protected_px_in_crater_windows=prot_in_crater,
                   C2_lakes_one_level=lakes_ok, lake_levels_m=levels,
                   C3_channels_bitexact=c3,
                   channel_crater_overlap_px=chan_crater_overlap,
                   C4_passes_untouched=c4,
                   C5_new_below_sea_land_px=new_below)
        hard = c1 and lakes_ok and c3 and (chan_crater_overlap == 0) and c4
        row["hard_green"] = hard
        all_green &= hard
        results[slug] = row
        print(f"{slug:16s} C1={c1} C2={lakes_ok} C3={c3} C4={c4} "
              f"crater_prot={prot_in_crater} chanXcrater="
              f"{chan_crater_overlap} newBelow0={new_below}")
    doc = dict(producer=Path(__file__).name, date=str(date.today()),
               authority="R40-2 (handoff §4.5 rechecks) on the final "
                         "build: LP v15 / ET v14-corrected / nine v14",
               all_hard_green=all_green, sheets=results)
    out.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print("RECHECKS:", "ALL HARD GREEN" if all_green else "FAILURES - "
          "stitch REFUSED")
    if not all_green:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
