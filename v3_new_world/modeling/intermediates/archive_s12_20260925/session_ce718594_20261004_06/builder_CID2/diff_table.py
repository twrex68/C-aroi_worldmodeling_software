"""Step 4a of the brief: a diff table draft-vs-authored per split sheet -- cells that changed side, km2, and
which side gained."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cid_lib2 as L

WORKDIR = Path(__file__).resolve().parent
PRED = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_CID")

SHEETS = {
    "lp": dict(names={1: "Lishan", 2: "Palantine"}),
    "arisca_ulthwain": dict(names={1: "Ulthwain", 2: "Arisca"}),
}


def main():
    out = {}
    for slug, info in SHEETS.items():
        draft = np.load(PRED / f"{slug}_continent_ids.npy")
        new = np.load(WORKDIR / f"{slug}_continent_ids.npy")
        assert draft.shape == new.shape
        H, W = draft.shape
        ar = L.row_area_km2(slug, H, W)  # km2 per px, per row (valid: lp/arisca_ulthwain are affine, not azeq)

        changed = draft != new
        n_changed = int(changed.sum())
        # per-row changed-pixel counts, weighted by row area, broken down by (from, to) label pair
        pairs = {}
        for f_ in (0, 1, 2):
            for t_ in (0, 1, 2):
                if f_ == t_:
                    continue
                m = (draft == f_) & (new == t_)
                n = int(m.sum())
                if n == 0:
                    continue
                counts_per_row = m.sum(axis=1).astype(np.float64)
                km2 = float((counts_per_row * ar).sum())
                pairs[f"{f_}->{t_}"] = dict(
                    from_label=("non-land" if f_ == 0 else info["names"][f_]),
                    to_label=("non-land" if t_ == 0 else info["names"][t_]),
                    n_px=n, km2=round(km2, 2),
                )
        total_km2_changed = sum(p["km2"] for p in pairs.values())
        # net gain per named side (ignoring non-land, since land mask itself is unchanged -- only 1<->2 swaps)
        west_name, east_name = info["names"][1], info["names"][2]
        west_gain_km2 = pairs.get("2->1", {}).get("km2", 0.0) - pairs.get("1->2", {}).get("km2", 0.0)
        out[slug] = dict(
            shape=[H, W], n_px_changed_side=n_changed,
            total_km2_in_changed_cells=round(total_km2_changed, 2),
            transitions=pairs,
            net_change_km2={west_name: round(west_gain_km2, 2), east_name: round(-west_gain_km2, 2)},
            which_side_gained=(west_name if west_gain_km2 > 0 else east_name if west_gain_km2 < 0 else "no net change"),
        )
    with open(WORKDIR / "diff_table.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
