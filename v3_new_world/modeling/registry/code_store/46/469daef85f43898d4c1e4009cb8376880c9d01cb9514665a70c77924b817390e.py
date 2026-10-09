"""R5-4: inventory world land that no placed continent covers.

R5-4 rules that a landmass drawn on the world map over blank ocean on the detail sheets
survives and is carried into the stitch as its own component. This finds and sizes those
components so they can be confirmed against the art before the stitch is built.

Separates three populations, which must not be pooled:
  polar        below the latitude cut the target labeling already excludes (Polnaria, the
               south polar continent, has no hill-art sheet and was never a stitch candidate)
  fringe       within `--fringe` cells of a placed continent: coastline disagreement on a
               landmass both drawings show. Governed by detail-sheet precedence, NOT preserved.
  standalone   everything else: land the detail sheets do not draw at all. R5-4 preserves these.

Diagnostic only. Adopts nothing and writes no mask into the production path.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "ChatGPT/physical_model/scripts"))
import c1_registration_review_v1 as geom
from connected_components_v2 import components
geom.components = components

GEN = PROJECT / "ChatGPT/physical_model/outputs/hill_art_v3_20260918_01"
NEW = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918"
WORLD = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
S8 = np.ones((3, 3), bool)


def placed(slug):
    t = json.loads((NEW / slug / "candidate_transform.json").read_text(encoding="utf-8"))
    tr = geom.Transform(tuple(t["source_shape"]), tuple(t["reduced_shape"]), t["reflect"],
                        t["rotation_deg"], tuple(t["crop_yxyx"]), tuple(t["scaled_shape"]),
                        tuple(t["offset_yx"]), tuple(t["world_shape"]), t["nominal_scale"])
    with np.load(GEN / slug / f"intermediates/rf1/{slug}_rf1_masks.npz", allow_pickle=False) as z:
        return tr.apply(z["land"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fringe", type=int, default=3, help="cells from placed land still counted as coastline slop")
    a = ap.parse_args()

    world = np.load(WORLD, allow_pickle=False)
    union = np.zeros(world.shape, bool)
    # A continent dir is one with a candidate_transform.json; auxiliary subdirectories
    # (e.g. authored_islands/) are not continents and used to crash this loop.
    for d in sorted(p for p in NEW.iterdir()
                    if p.is_dir() and (p / "candidate_transform.json").exists()):
        union |= placed(d.name)

    cut = int(112 / 120 * world.shape[0])
    world_only = world & ~union
    near = ndimage.binary_dilation(union, S8, iterations=a.fringe)

    lat_deg = 2 * 84.375 / world.shape[0]
    lon_deg = 360 / world.shape[1]

    lab, n = ndimage.label(world_only, structure=S8)
    groups = {"polar": [], "fringe": [], "standalone": []}
    for i in range(1, n + 1):
        comp = lab == i
        ys, xs = np.where(comp)
        cells = int(comp.sum())
        if ys.min() >= cut:
            kind = "polar"
        elif (comp & near).any():
            kind = "fringe"
        else:
            kind = "standalone"
        lat = 84.375 - ys.mean() * lat_deg
        lon = xs.mean() * lon_deg
        groups[kind].append({"cells": cells, "lat": round(float(lat), 1), "lon": round(float(lon), 1)})

    out = {"_meta": "c1_world_only_land_v1; diagnostic only; nothing adopted",
           "fringe_cells_allowed": a.fringe,
           "world_cells": int(world.sum()), "placed_cells": int(union.sum()),
           "world_only_cells": int(world_only.sum())}
    for k, v in groups.items():
        v.sort(key=lambda r: -r["cells"])
        out[k] = {"components": len(v), "cells": sum(r["cells"] for r in v), "largest": v[:12]}

    print(json.dumps({k: (v if k.startswith("_") or not isinstance(v, dict)
                          else {kk: vv for kk, vv in v.items() if kk != "largest"})
                      for k, v in out.items()}, indent=2))
    print("\nStandalone components R5-4 preserves (largest first):")
    for r in out["standalone"]["largest"]:
        print(f"  {r['cells']:5d} cells   lat {r['lat']:+6.1f}   lon {r['lon']:6.1f}")
    p = NEW / "world_only_inventory.json"
    p.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nwrote {p}")


if __name__ == "__main__":
    main()
