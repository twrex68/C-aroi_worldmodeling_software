#!/usr/bin/env python3
"""make_comparison_plate.py (Agent F3, task 3; FIXED by Agent F4, 2026-10-02 -- see "F4 FIXES" below) -- the ONE
comparison plate: a representative ~250 km LP area, small multiples of A_min (800/1500/3000 km2, rows) x branch
threshold (200/1000 km2, columns), each carved for real (--only-window, a real run, not --dry-count -- the geometry
has to be rasterized to draw it) at the SAME window so the six panels are directly comparable. World locator, scale
bar, graticule, caption with the decision stated, matching the other R117-2 plates' rules.

The six source runs (cmp_<amin>_<abranch>/) were produced by l3_fjord_extension_v1.py --only-window 745 855 6653 7007
on LP; each shows ONE expected red gate (r13_bodies_connected) because the window does not include LP's R13
crossings (documented in the runbook as expected for a windowed run) -- not a defect, noted on the plate. These six
source runs are agent_F3's (unchanged by Agent F4 -- the sensitivity comparison numbers are not in question, only
the plate's layout); this script now imports the FIXED plates_fjord_extension_v1.py (agent_F4) for world_locator()/
scalebar()'s new signatures.

F4 FIXES (R117-2 rejected this plate: the caption box covered the bottom row of panels):
 (a) The caption was anchored bottom-left near y=0.015 growing UPWARD (va="bottom") into the same y-range the
     bottom row of panels used (y_bottoms[2]=0.08, grid_h=0.27 -> panel top 0.35) -- a long caption overlapped it.
     Fix: the grid is tightened (grid_h 0.27->0.22, three rows now fit 0.24-0.96) and the caption sits BELOW every
     panel (y 0.02-0.205, anchored va="top" so it grows DOWNWARD from a fixed ceiling at y=0.205, well under the
     lowest panel's bottom at y=0.24) -- it cannot reach the panels regardless of how many lines it wraps to.
 (b) The figure height is taller (19 vs 16) so this reshuffle still gives each panel the same drawn size.
 (c) world_locator()'s new signature/size (R117-2: the box was unreadable) and scalebar()'s water-aware placement
     are used here too, for consistency with the other R117-2 plates.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.append(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_F4")
import plates_fjord_extension_v1 as PL  # noqa: E402  (the F4-fixed version: world_locator/scalebar signatures)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
F3 = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_F3")
F4 = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_F4")
BOX = (745, 855, 6653, 7007)   # y0, y1, x0, x1 -- ~247 x 249 km, the representative LP area
A_MIN_ROWS = [800.0, 1500.0, 3000.0]
A_BRANCH_COLS = [200.0, 1000.0]
DPI = 150.0


def main():
    slug = "lp"
    geo = PL.G3.sheet_geom(slug)
    z0 = np.load(RF / "drainage_integrity_20261001_b1_cc_lp" / "lp_elev_integrity.npy").astype(np.float32)
    with np.load(PL.resolve("partition_20261001_b1_cc_lp") / f"{slug}_partition.npz") as P:
        cls = P["cls"]; land = P["land_final"].astype(bool)
    world = PL.load_world(str(PL.WORLD_STITCH_DEFAULT))
    y0, y1, x0, x1 = BOX
    sl = (slice(y0, y1), slice(x0, x1))
    dy, dx = geo.step_at((y0 + y1) / 2, (x0 + x1) / 2)
    water0 = np.isin(cls[sl], (0, 1)) & ~land[sl]

    # F4 FIX (a, b): taller figure, shorter rows, so a 3-row grid + a below-panels caption both fit without overlap.
    fig = plt.figure(figsize=(15, 19))
    grid_w, grid_h = 0.27, 0.22
    x_lefts = [0.06, 0.37]
    y_bottoms = [0.74, 0.49, 0.24]
    panels = []
    for ri, a_min in enumerate(A_MIN_ROWS):
        for ci, a_branch in enumerate(A_BRANCH_COLS):
            tag = f"{int(a_min)}_{int(a_branch)}"
            d = F3 / "out" / f"cmp_{tag}"
            led = json.loads((d / "fjord_extension.json").read_text(encoding="utf-8"))
            za = np.load(d / f"{slug}_elev_fjordext.npy").astype(np.float32)
            nw = (np.load(d / f"{slug}_fjordext_zones.npy") == 255)
            zc, nwc = za[sl], nw[sl]
            rgb = PL.shade_rgb(PL.land_rgb(zc, cls[sl], land[sl], newwater=nwc), zc, dy, dx, water0 | nwc)
            ax = fig.add_axes([x_lefts[ci], y_bottoms[ri], grid_w, grid_h])
            ax.imshow(rgb, origin="upper", interpolation="nearest")
            ax.set_aspect(dy / dx)
            ax.set_xlim(0, x1 - x0); ax.set_ylim(y1 - y0, 0)
            ax.set_autoscale_on(False)
            ax.set_xticks([]); ax.set_yticks([])
            s = led["summary"]
            gates = led["gates"]
            red = [k for k, v in gates.items() if not v]
            red_txt = ("all green" if not red else
                        ("r13_bodies_connected only (expected)" if red == ["r13_bodies_connected"]
                         else f"RED: {red}"))
            ax.set_title(f"A_min={a_min:g}, branch={a_branch:g} km\u00b2  \u2014  {red_txt}", fontsize=8.8)
            ax.text(0.02, 0.98, f"window: {s['carved']} carved\n{s['new_water_km2']:,.0f} km\u00b2 new water",
                    transform=ax.transAxes, fontsize=8, va="top", ha="left", color="white", weight="bold",
                    bbox=dict(boxstyle="round", fc="black", alpha=0.45, ec="none"))
            PL.scalebar(ax, dx, loc=(0.06, 0.06), water=(water0 | nwc))  # F4 FIX (c): off-land where possible
            if ri == 0 and ci == 0:
                PL.graticule(ax, geo, y0, x0, y1 - y0, x1 - x0, n=4)
            panels.append((ax, s))
    fig.suptitle("LP \u2014 R117-1 fjord-extension sensitivity: A_min \u00d7 branch threshold, same ~250 km area "
                 "(y 745\u2013855, x 6653\u20137007)", fontsize=13, weight="bold", y=0.985)
    # F4 FIX (c): world_locator()'s new (left, bottom, width) signature; 30% of the figure width; sits above the
    # panel grid (bottom=0.80) and right of both columns (left=0.68, columns end at 0.64) -- overlaps nothing.
    PL.world_locator(fig, [0.68, 0.80, 0.30], world, geo, y0, y1, x0, x1, slug=slug)
    by_amin = {}
    for ax, s in panels:
        by_amin.setdefault((s["eligible"], s["selected"]), True)
    sheet_rows = []
    seen = set()
    for a_min in A_MIN_ROWS:
        tag = f"{int(a_min)}_200"
        led = json.loads((F3 / "out" / f"cmp_{tag}" / "fjord_extension.json").read_text(encoding="utf-8"))
        s = led["summary"]
        if a_min not in seen:
            sheet_rows.append(f"A_min={a_min:g}: sheet-wide {s['selected']}/{s['eligible']} selected/eligible "
                               f"(K=floor(0.4N+0.5))")
            seen.add(a_min)
    sheet_table = "  |  ".join(sheet_rows)
    cap = (f"SHEET-WIDE (unaffected by branch threshold): {sheet_table}.\n"
           f"WHAT: the SAME {( (y1-y0)*dy):.0f} x {((x1-x0)*dx):.0f} km LP area, carved six times under the real "
           f"producer (not --dry-count) with the two [PROPOSED] thresholds varied: A_min (rows: 800/1500/3000 km\u00b2 "
           f"\u2014 the eligibility floor on mouth drainage area) and the branch threshold (columns: 200/1000 km\u00b2 "
           f"\u2014 --a-branch-km2, how far upstream a tributary keeps counting as part of the system). New fjord "
           f"water in cyan; thin white = the thalweg. Lower A_min admits more, smaller systems (more cyan fingers "
           f"reaching further inland in the LEFT column at a given row vs the RIGHT column: the branch threshold "
           f"governs how far up each one is traced, not whether it is carved at all -- it visibly shortens the "
           f"upstream reach of the SAME selected systems between columns). Each panel's own window-local selected/"
           f"carved count and new-water area are printed above it; the SHEET-WIDE eligible/selected counts (same "
           f"for every panel in a row) come from the full producer run.\n"
           f"CAVEAT: these six are --only-window smoke carves for this comparison ONLY (not tracked, not the "
           f"candidate generation) -- each shows one EXPECTED red gate, r13_bodies_connected, solely because this "
           f"small window does not include LP's two R13 crossings (documented in the runbook as expected for a "
           f"windowed run); no other gate is red in any of the six.\n"
           f"DECISION: which A_min / branch-threshold pair should become the installed default? (Currently "
           f"A_min=1500, branch=200 -- the centre-left panel.)")
    # F4 FIX (a): the caption's ceiling is fixed at y=0.205 (va="top", grows DOWNWARD) -- a full 0.035 below the
    # lowest panel row's bottom (y_bottoms[2]=0.24) -- so it can never cover any panel regardless of its length.
    fig.text(0.06, 0.205, cap, fontsize=9.0, va="top", ha="left", wrap=True,
             bbox=dict(boxstyle="round", fc="#f6f6f2", ec="0.6"))
    out = F4 / "plates" / "lp_fjordext_sensitivity_comparison.png"
    fig.savefig(out, dpi=DPI, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print("Wrote", out)


if __name__ == "__main__":
    main()
