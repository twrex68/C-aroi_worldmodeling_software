"""agent_F SWEEP HACK (scratch only): a copy of a v18 field whose contract islands take a one-sided undulating plateau
envelope: upl_peak / upl_mean / ceiling x (1 - a x smoothstep(n / 1.5)) for n > 0 (n = 20/8 km unit noise), so the
driver's knee caps the uncarved plateau top on an undulating surface instead of a flat one.

    python variant_env.py --slug ela_tarem --src <field dir> --out <dir> --bodies 6 --amp 0.07
"""
import argparse
import json
import shutil
from pathlib import Path

import numpy as np

import cearoi_noise_v1 as NZ
import cearoi_sheet_geom_v2 as SG


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True); ap.add_argument("--src", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--bodies", nargs="+", type=int, required=True); ap.add_argument("--amp", type=float, required=True)
    a = ap.parse_args()
    out = Path(a.out); assert not out.exists()
    F = dict(np.load(Path(a.src) / f"{a.slug}_uplift_field.npz"))
    tab = json.loads((Path(a.src) / f"{a.slug}_uplift_table.json").read_text(encoding="utf-8"))
    rows = {r["body"]: r for r in tab["uplands_v9"]["island_contract_v18"]["list"]}
    px = float(np.mean(SG.sheet_geom(a.slug).mean_step_km()))
    for b in a.bodies:
        y0, x0, y1, x1 = rows[b]["bbox_yxyx"]; sw = (slice(y0, y1), slice(x0, x1))
        cc = F["upl_group"][sw] == 25000 + b
        acc_ = np.zeros(cc.shape); wt = 0.0
        for i, sc in enumerate((20.0, 8.0)):
            f = NZ.value_noise(cc.shape, max(2.0, sc / px), a.slug, "agentF_env", b, i, octaves=2)
            f = (f - f.mean()) / max(float(f.std()), 1e-9); acc_ += 0.5 ** i * f; wt += 0.25 ** i
        n = acc_ / np.sqrt(wt)
        t = np.clip(n / 1.5, 0, 1); w = t * t * (3 - 2 * t)
        fac = (1.0 - a.amp * w).astype(np.float32)
        for k in ("upl_peak", "upl_mean", "ceiling"):
            arr = F[k][sw]; arr[cc] = arr[cc] * fac[cc]
        print("body", b, "factor p10/50/90", np.percentile(fac[cc], (10, 50, 90)).round(3).tolist())
    out.mkdir(parents=True)
    np.savez_compressed(out / f"{a.slug}_uplift_field.npz", **F)
    shutil.copy(Path(a.src) / f"{a.slug}_uplift_table.json", out / f"{a.slug}_uplift_table.json")
    print("wrote", out)


if __name__ == "__main__":
    main()
