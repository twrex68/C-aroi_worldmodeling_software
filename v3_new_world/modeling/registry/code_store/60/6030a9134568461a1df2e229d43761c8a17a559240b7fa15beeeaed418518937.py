"""agent_F SWEEP HACK (scratch only, never a producer): a copy of a v18 field whose contract islands take other carving
constants, to sweep the texture table on Stage D windows without a full Stage C run. The membership is recovered from the
field (mem = (upl_mean - record) / (upl_peak - record)); k_new = k_old / k0_old x (k_edge + (k_core - k_edge) x mem^p);
acc and d_mult likewise between their edge and core values. Only the named bodies' contract cells change.

    python variant_field.py --slug ela_tarem --src <field dir> --out <dir> --bodies 6 115 --k-core 0.6 --k-edge 1.2 --acc-core 18 --acc-edge 10
"""
import argparse
import json
import shutil
from pathlib import Path

import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
PART = {"ela_tarem": "partition_20260925_v17e_ela_tarem", "lp": "partition_20260924_v17d_lp"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True); ap.add_argument("--src", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--bodies", nargs="+", type=int, required=True)
    ap.add_argument("--k-core", type=float, required=True); ap.add_argument("--k-edge", type=float, required=True)
    ap.add_argument("--acc-core", type=float, default=None); ap.add_argument("--acc-edge", type=float, default=None)
    ap.add_argument("--dm-core", type=float, default=None); ap.add_argument("--dm-edge", type=float, default=None)
    ap.add_argument("--p", type=float, default=1.0)
    ap.add_argument("--u-scale-core", type=float, default=None, help="optional: u on the core x this (pre-raise unchanged by max-normalisation? no: relative)")
    a = ap.parse_args()
    out = Path(a.out); assert not out.exists()
    F = dict(np.load(Path(a.src) / f"{a.slug}_uplift_field.npz"))
    tab = json.loads((Path(a.src) / f"{a.slug}_uplift_table.json").read_text(encoding="utf-8"))
    rows = {r["body"]: r for r in tab["uplands_v9"]["island_contract_v18"]["list"]}
    zr = np.load(RF / PART[a.slug] / f"{a.slug}_elev_feathered.npy", mmap_mode="r")
    for b in a.bodies:
        r = rows[b]
        y0, x0, y1, x1 = r["bbox_yxyx"]
        sw = (slice(y0, y1), slice(x0, x1))
        cc = F["upl_group"][sw] == 25000 + b
        z = zr[sw].astype(np.float64)
        mem = np.clip((F["upl_mean"][sw] - z) / np.maximum(F["upl_peak"][sw] - z, 1.0), 0, 1) ** a.p
        k = F["k_mult"][sw]
        kb_old = r["k0"] if "k0" in r else (r["k_edge"] + (r["k_core"] - r["k_edge"]) * mem)
        kn = k / kb_old * (a.k_edge + (a.k_core - a.k_edge) * mem)
        k[cc] = kn[cc].astype(np.float32)
        if a.acc_core is not None:
            ac = F["acc_crit_km2"][sw]; ac[cc] = (a.acc_edge + (a.acc_core - a.acc_edge) * mem)[cc].astype(np.float32)
        if a.dm_core is not None:
            dm = F["d_mult"][sw]; dm[cc] = (a.dm_edge + (a.dm_core - a.dm_edge) * mem)[cc].astype(np.float32)
        print("body", b, "cells", int(cc.sum()), "k p10/50/90", np.percentile(k[cc], (10, 50, 90)).round(3).tolist())
    out.mkdir(parents=True)
    np.savez_compressed(out / f"{a.slug}_uplift_field.npz", **F)
    shutil.copy(Path(a.src) / f"{a.slug}_uplift_table.json", out / f"{a.slug}_uplift_table.json")
    (out / "VARIANT.json").write_text(json.dumps(vars(a), indent=1), encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
