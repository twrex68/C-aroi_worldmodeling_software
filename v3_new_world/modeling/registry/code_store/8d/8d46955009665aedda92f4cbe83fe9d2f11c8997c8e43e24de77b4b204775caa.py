"""Patcher (S12, R100-2 / R100-3, 2026-09-27): l3_uplift_field_v18 -> v19. Written by a parallel Opus agent (agent_F); the
integrator checks it before any tracked use.

THE BOUND ROUGH-COUNTRY REGIONS KEEP PRECEDENCE OVER THE ISLAND CONTRACT (the coordinator's follow-up to agent_F's v18
report, item 9; the author's SI-2 / SI-3 are regions on Sironia's massive islands). v18 ran the contract BEFORE the
canyons and the regions and marked its islands type 3, so the region path (which takes types 0 / 2 only) never reached
an island. v19 moves the whole v18 contract block, unchanged but for the lines below, to AFTER the region path (before the
v10 pass-col release):
 - v17's island loop still skips the contract islands (as v18), so at the region path their cells carry their pre-island
   types (0 / 1 / 2) and a region takes every island cell its own rule takes (RC16: membership support, free, class
   6 / 8 / 9 / 12, type 0 / 2) -- with the region's own values: the region formulas are per cell, so on every cell that is
   a region cell in a run without the contract the arrays are bit-exact with that run;
 - the contract then builds each island on the cells NOT taken by a region (type 2 with group >= REGION_GROUP0), nor by a
   canyon plateau (type 4) or a protected canyon trunk; its core keeps off the region cells as it keeps off the coast
   (the score x smoothstep(distance to the region cells / 2 x the coast offset); no core cell within the coast offset
   of a region), and its membership falls to the region over the coast offset (S x smoothstep(distance / offset)), so
   the contract meets a region's low fringe low instead of standing on its edge as a wall (first draft: Enidar);
 - the canyon plateaus (ET) never take contract-island cells (as in v18, where the contract ran first): one line in the
   canyon block, run only with --island-contract;
 - the report: per island the region cells and region ids it carries (region_px, regions), regions_first_v19.
Null path: no --island-contract = v18 = v17 bit-for-bit (the moved block does not run; the canyon line does not run).
Without --regions, v19 = v18 with the contract (the contract's inputs on the island cells are unchanged by the move).
Authority: R100-2 / R101-1 / R102-1 (the bound regions), R100-3 / R101-3 (the contract), the coordinator's v19 task.

    python make_uplift_field_v19.py [--src l3_uplift_field_v18.py] [--out l3_uplift_field_v19.py] [--check]
(--check: rebuild the text and compare it with the existing --out; nothing is written.)
"""
import argparse
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)


def rep(p, old, new):
    assert p.count(old) == 1, (p.count(old), old[:120])
    return p.replace(old, new)


def build(p):
    HEAD = '"""' + NL + 'l3_uplift_field_v18.py --'
    p = rep(p, HEAD, '"""' + NL + 'l3_uplift_field_v19.py -- v18 with the bound rough-country regions keeping precedence over the island contract: the' + NL
            + 'contract runs after the region path and builds each island on the cells no region took (its core kept off them);' + NL
            + 'the region cells are bit-exact with a run without the contract. Off = v18 = v17 bit-for-bit.' + NL + NL + 'l3_uplift_field_v18.py --')
    # ---- cut the v18 contract block out of its place (before the canyons) ...
    A0 = "    # ---- v18: THE ISLAND PLATEAU CONTRACT (R100-3 / R101-3, ADQ-111 a; --island-contract) --------------------------" + NL
    A1 = "    # ---- v13: R99 CANYON PLATEAUS (upland type 4), carved by the landscape model around an ANTECEDENT trunk river ------" + NL
    assert p.count(A0) == 1 and p.count(A1) == 1
    i0, i1 = p.index(A0), p.index(A1)
    assert i0 < i1
    blk = p[i0:i1]
    p = p[:i0] + p[i1:]
    # ---- ... edit it ...
    blk = rep(blk, A0, "    # ---- v18: THE ISLAND PLATEAU CONTRACT (R100-3 / R101-3, ADQ-111 a; --island-contract) --------------------------" + NL
              + "    # v19: run AFTER the region path; the bound regions keep every island cell they took (R100-2 precedence), the canyon" + NL
              + "    # plateaus theirs; the contract builds the rest of each island and keeps its core off the region cells." + NL)
    OLD = "            cells = m & free_[sl] & np.isin(cls[sl], (6, 8, 9, 11, 12))" + NL
    NEW = (OLD
           + "            reg19 = m & (upl_type[sl] == 2) & (upl_group[sl] >= REGION_GROUP0)          # v19: the region cells on this island" + NL
           + "            cells &= ~reg19 & ~protect[sl] & (upl_type[sl] != 4)                         # v19: not the regions', a canyon's or a trunk's" + NL)
    blk = rep(blk, OLD, NEW)
    OLD = "            score = np.exp(-0.5 * dmin2) * smoothstep(dco / max(2.0 * W_off, 1e-3))" + NL
    NEW = (OLD
           + "            dreg19 = ndimage.distance_transform_edt(~reg19, sampling=(dyl, dxl)) if reg19.any() else None" + NL
           + "            if dreg19 is not None:   # v19: the core keeps off the region cells as off the coast" + NL
           + "                score = score * smoothstep(dreg19 / max(2.0 * W_off, 1e-3))" + NL)
    blk = rep(blk, OLD, NEW)
    OLD = "            A_tgt = min(A_core, ISL18_CORE_MAX * float(ar[cells].sum()))" + NL
    NEW = (OLD + "            if dreg19 is not None:   # v19: no core within the coast offset of a region (the plateau falls toward it)" + NL
           + "                A_tgt = min(A_tgt, float(ar[cells & (dreg19 >= W_off)].sum()))" + NL)
    blk = rep(blk, OLD, NEW)
    OLD = "            S = 1.0 - smoothstep(dcore / np.maximum(Wsx, 1e-3))" + NL
    NEW = (OLD + "            if dreg19 is not None:   # v19: the plateau falls toward a region as toward the coast (a region's own fringe is low)" + NL
           + "                S = S * smoothstep(dreg19 / max(W_off, 1e-3))" + NL)
    blk = rep(blk, OLD, NEW)
    OLD = "            stamp_px = int((m & (rng_c[sl] | lone_c[sl])).sum())" + NL
    NEW = (OLD
           + "            rid19 = sorted(set(np.unique(upl_group[sl][reg19]).tolist())) if reg19.any() else []" + NL)
    blk = rep(blk, OLD, NEW)
    OLD = "                                upl_group=ISL18_GROUP0 + b_, took_upland_cells=took, centroid_yx=[cyc, cxc],"
    NEW = ("                                upl_group=ISL18_GROUP0 + b_, took_upland_cells=took, centroid_yx=[cyc, cxc],"
           + NL + "                                region_px=int(reg19.sum()), regions=[int(g_) - REGION_GROUP0 for g_ in rid19],")
    blk = rep(blk, OLD, NEW)
    OLD = "        upl_rep[\"island_contract_v18\"] = icon_rep" + NL
    NEW = ("        icon_rep[\"regions_first_v19\"] = dict(order=\"v17 islands (contract islands skipped) -> canyons -> regions -> contract -> pass cols\"," + NL
           + "                                             region_cells_on_contract_islands=int(sum(r_[\"region_px\"] for r_ in ic_rows))," + NL
           + "                                             islands_with_regions=[(r_[\"body\"], r_[\"name\"], r_[\"region_px\"], r_[\"regions\"]) for r_ in ic_rows if r_[\"region_px\"]])" + NL
           + OLD)
    blk = rep(blk, OLD, NEW)
    OLD = ('reason="< 3 contract cells: %d protected, %d range / lone stamp, %d kept fjord (of %d)" % (' + NL
           + '                                        int((m & protect[sl]).sum()), int((m & (rng_c[sl] | lone_c[sl])).sum()),')
    NEW = ('reason="< 3 contract cells: %d region, %d protected, %d range / lone stamp, %d kept fjord (of %d)" % (' + NL
           + '                                        int(reg19.sum()), int((m & protect[sl]).sum()), int((m & (rng_c[sl] | lone_c[sl])).sum()),')
    blk = rep(blk, OLD, NEW)
    # ---- ... and put it back after the region path, before the pass-col release
    B0 = "    # ---- v10: passes inside raised uplands become plateau cols (R94/R95 consequence; ADQ)" + NL
    p = rep(p, B0, blk + B0)
    # ---- the canyon plateaus never take contract-island cells (v18 behaviour: the contract ran first)
    OLD = "            sub_ok = (cls[ya:yb, xa:xb] == 12) & ~protect[ya:yb, xa:xb] & land_[ya:yb, xa:xb] & (upl_type[ya:yb, xa:xb] == 0)" + NL
    NEW = (OLD + "            if icm18 is not None:   # v19: the contract runs after the canyons now; its islands stay theirs (as v18)" + NL
           + "                sub_ok &= ~icm18[ya:yb, xa:xb]" + NL)
    p = rep(p, OLD, NEW)
    # ---- the region path's comment
    OLD = "    # fjord (1) and island (3) uplands, protected cells, lake buffers, passes and canyon trunks are never region cells." + NL
    NEW = (OLD + "    # v19: with --island-contract the contract islands are not type 3 yet (the contract runs after this path): a region" + NL
           + "    # takes their cells by its own rule and the contract builds the rest of each island." + NL)
    p = rep(p, OLD, NEW)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(S / "l3_uplift_field_v18.py"))
    ap.add_argument("--out", default=str(S / "l3_uplift_field_v19.py"))
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    p = build(Path(a.src).read_text(encoding="utf-8"))
    out = Path(a.out)
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == p
        print("identical" if same else "DIFFERS", out)
        raise SystemExit(0 if same else 1)
    assert not out.exists(), f"{out} exists: never regenerate a producer in use"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(p, encoding="utf-8")
    print("wrote", out)


if __name__ == "__main__":
    main()
