from pathlib import Path
ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
r = ROOT / "AUTHOR_RULINGS_2026-09-23_R78.md"
t = r.read_text(encoding="utf-8")
assert "## Build record" not in t
t = t.rstrip("\n") + """

## Build record (2026-09-23; all tracked, every generation kept)

| script | outputs | result |
|---|---|---|
| `l3_rift_organic_v1.py` (2-D domain warp) | heights_v16_20260923_v1, partition_20260923_v5, canyon v2 | the fold constraint cut the amplitude to 3.5 px; outline unchanged (2.59 → 2.60%). **Ineffective** |
| `l3_rift_organic_v2.py` (radial remap) | heights_v16_20260923_v2, partition v6, canyon v3 | rim radius mis-measured (332 vs ~417 px, from interior floor islands). **Defective** |
| `l3_rift_organic_v3.py` (radius fixed) | heights_v16_20260923_v3, partition v7, canyon v4 | lobes only (std 4.74%, perimeter +0.2%). Blobby |
| **`l3_rift_organic_v4.py`** (flatter spectrum, 20-px octave) | **heights_v16_20260923_v4, partition_20260923_v8, lp_rift_canyon_20260923_v5** | outline std 2.59 → 4.64%, perimeter 2,629 → 2,804 px, **floor area −0.12%**, rift class −0.04%. Mountain sectors (Num Ri) and Sil craters unchanged. **Candidate for the author's sign-off** |

Diff plate: `Review/overlays and ai output/R78-1_lp_rift_organic_diff_plate_v4.png`.
"""
r.write_text(t, encoding="utf-8")
s = ROOT / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
u = s.read_text(encoding="utf-8")
assert "entry 40" not in u
u = u.rstrip("\n") + """
- **Author, 2026-09-23 (entry 40):** *"marking of falls is correct on the locator plate"* → **R77-1**: the falls are at the natural
  spill, 62.5°N 73.4°E.
- **Author, 2026-09-23 (entry 41):** organic Riftlands rim before LP hydrology (≤ ~5% size change) → **R78-1**.
  - Four tracked attempts. v4 is the candidate: floor area −0.12%, outline std 2.59 → 4.64%.
- **Running log:** L8 stage 1 is DONE on 8 sheets (summary `l8_stage1_summary_20260923_v1`).
  - Endorheic 7.6% (area-weighted); 57 terminal basins ≥ 1 km³/yr, the largest ~56 km³/yr (Aral-scale).
  - **18 ruled great lakes run deficits:** Arisca 5/5, Karas Guran 5/5, Alturasia 5/5, Kethara 1, Maris 1.
    This goes to the author as ADQ-49.
  - Wrapper lesson: overlapping tracked runs fail (tracked_run v2 made).
"""
s.write_text(u, encoding="utf-8")
print("recorded")
