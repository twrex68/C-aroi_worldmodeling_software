"""R5-3: decompose the world-mask disagreement by signature.

The author attributes the fresh-threshold vs cached-registration-mask difference to some mix of
resolution, uncaptured hill stamps, and islands added to the world map but never drawn on the
continent zoom-ins. R5-3 rules this a measurement, not a question. This classifies every
differing cell so the three causes can be separated and sized.

Each connected group of differing cells is classified by what it touches in the CACHED mask:

  interior_hole  touches no open ocean -- enclosed by cached land. Ink read as non-land:
                 hill/mountain glyph holes and label text. The "uncaptured hill stamp" term.
  detached       touches open ocean, touches no cached land -- a landmass wholly absent from
                 the cached mask. The "added island" term.
  fringe         touches both -- coastline wiggle at the threshold. The "resolution" term.

Diagnostic only; adopts nothing and modifies no array.
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
CHECK = PROJECT / "ChatGPT/physical_model/outputs/world_source_check_20260918_01"
CACHED = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
S8 = np.ones((3, 3), bool)


def classify(diff, cached_land, open_ocean, km2):
    lab, n = ndimage.label(diff, structure=S8)
    buckets = {k: {"components": 0, "cells": 0, "largest_cells": 0} for k in
               ("interior_hole", "detached", "fringe")}
    rows = []
    for i in range(1, n + 1):
        comp = lab == i
        grown = ndimage.binary_dilation(comp, S8)
        touches_land = bool((grown & cached_land & ~comp).any())
        touches_ocean = bool((grown & open_ocean & ~comp).any())
        kind = ("fringe" if (touches_land and touches_ocean)
                else "detached" if touches_ocean else "interior_hole")
        cells = int(comp.sum())
        b = buckets[kind]
        b["components"] += 1; b["cells"] += cells
        b["largest_cells"] = max(b["largest_cells"], cells)
        rows.append((kind, cells, [int(v) for v in ndimage.center_of_mass(comp)]))
    for b in buckets.values():
        b["km2"] = round(b["cells"] * km2)
        b["largest_km2"] = round(b["largest_cells"] * km2)
    return buckets, rows


def main():
    cached = np.load(CACHED, allow_pickle=False)
    with np.load(CHECK / "fresh_world_color_mask.npz", allow_pickle=False) as z:
        fresh = z["review_land"]
    if fresh.shape != cached.shape:
        raise SystemExit(f"Shape mismatch {fresh.shape} vs {cached.shape}")

    # Open ocean = the ocean component(s) reaching the map's east/west wrap, not enclosed water.
    ocean = ~cached
    olab, _ = ndimage.label(ocean, structure=S8)
    edge = set(np.unique(np.concatenate([olab[:, 0], olab[:, -1], olab[0, :], olab[-1, :]]))) - {0}
    open_ocean = np.isin(olab, list(edge))

    km_lat = 2 * 84.375 / cached.shape[0] * 183.42
    km_lon = 360 / cached.shape[1] * 183.42
    km2 = km_lat * km_lon  # equatorial cell; a cos(lat) weighting is deferred to debt 2

    out = {"_meta": "c1_world_mask_decompose_v1; diagnostic only",
           "cell_km2_equatorial": round(km2, 1),
           "caveat": "Areas use an equatorial cell. Latitude weighting is debt 2 (transformed "
                     "latitude and physical scale) and will shrink high-latitude figures.",
           "cached_cells": int(cached.sum()), "fresh_cells": int(fresh.sum()),
           "differing_cells": int((fresh ^ cached).sum())}

    for name, diff in (("source_only", fresh & ~cached), ("cached_only", cached & ~fresh)):
        buckets, rows = classify(diff, cached, open_ocean, km2)
        out[name] = {"total_cells": int(diff.sum()), "by_signature": buckets}
        big = sorted((r for r in rows if r[0] == "detached"), key=lambda r: -r[1])[:8]
        out[name]["largest_detached"] = [{"cells": c, "yx": p} for _, c, p in big]

    print(json.dumps(out, indent=2))
    d = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/scale_match_20260918"
    (d / "world_mask_decomposition.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nwrote {d / 'world_mask_decomposition.json'}")


if __name__ == "__main__":
    main()
