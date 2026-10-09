#!/usr/bin/env python3
"""l3_world_island_standins_v1.py -- the HEIGHTS-v13 / v14 STAND-INS of a world-island frame (Agent K, 2026-10-01; Stage H;
PROPOSED for `v3_new_world/modeling/scripts/`). Stage F (plains v8 --h13 / --h14), integrity v5 (--h13) and the sheet plates
v5 (--h13) read the continent sheets' heights-v13 record (the plains base and its aux) and heights-v14 surface; a world island
has neither. Its record IS the Stage H plan surface (l3_world_island_layout_v1's `<slug>_elev_feathered.npy`), so:

    python l3_world_island_standins_v1.py --slug farhold_group --partition <dir> --out <new generation dir>

  * `<slug>_elev_v13.npy` = the plan surface (Stage F's plains base: the held plains rise from it);
  * `<slug>_elev_v14.npy` = the plan surface (Stage F's Stage G feather-band test: v14 == the record, so no band -- the
    world islands' feather is already in their outline, R107-11);
  * `<slug>_elev_v13_aux.npz` with v13's keys: base (the plan), chan_mask False and chan_elev 0 (no drawn channels), treat (the
    partition class), protect 0 (no lake rings, no record bits: the field's own protect governs the lock), cliff_arcs False
    (the Stage H cliff arcs are the layout's, carried through Stage D; Stage F's R96 cliff pass is NOT asked to add more:
    the chain passes --cliff-island 0, and an empty record keeps Stage F's cliffs_bitexact gate meaningful), plateau_uplift 0,
    rift_floor / rift_rim False;
  * `<slug>_elev_v13.json`: what each array is and why.
"""
import argparse
import json
import os
from datetime import date
from pathlib import Path

import numpy as np

PROJECT = Path(os.environ["CEAROI_PROJECT"]) if os.environ.get("CEAROI_PROJECT") else Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--partition", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    pdir = Path(a.partition) if Path(a.partition).exists() else RF / a.partition
    P = np.load(pdir / f"{a.slug}_partition.npz")
    cls = P["cls"]
    z = np.load(pdir / f"{a.slug}_elev_feathered.npy").astype(np.float32)
    H, W = cls.shape
    out.mkdir(parents=True)
    np.save(out / f"{a.slug}_elev_v13.npy", z)
    np.save(out / f"{a.slug}_elev_v14.npy", z)
    np.savez_compressed(out / f"{a.slug}_elev_v13_aux.npz", base=z, chan_mask=np.zeros((H, W), bool), chan_elev=np.zeros((H, W), np.float32),
                        treat=cls.astype(np.uint8), protect=np.zeros((H, W), np.uint8), cliff_arcs=np.zeros((H, W), bool),
                        plateau_uplift=np.zeros((H, W), np.float32), rift_floor=np.zeros((H, W), bool), rift_rim=np.zeros((H, W), bool),
                        _meta=np.array(json.dumps(dict(producer=Path(__file__).name, slug=a.slug, partition=pdir.name))))
    rep = dict(producer=Path(__file__).name, date=str(date.today()), slug=a.slug, generation=out.name, partition=str(pdir),
               authority="Stage H (R107): the world islands' record is the plan surface (l3_world_island_layout_v1)",
               arrays=dict(elev_v13="the plan surface (Stage F's plains base)", elev_v14="the plan surface (no Stage G feather band: the feather is in the outline, R107-11)",
                           base="the plan", chan_mask="False (no drawn channels)", chan_elev="0", treat="the partition class",
                           protect="0 (no lake rings / record bits; the field's protect governs the lock)",
                           cliff_arcs="False (the Stage H cliffs are the layout's, carried through Stage D; Stage F adds none: --cliff-island 0)",
                           plateau_uplift="0", rift_floor="False", rift_rim="False"),
               shape=[H, W], plan_m=dict(max=float(z.max()), land_mean=float(z[cls > 0].mean())))
    (out / f"{a.slug}_elev_v13.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep["plan_m"]), "->", out)


if __name__ == "__main__":
    main()
