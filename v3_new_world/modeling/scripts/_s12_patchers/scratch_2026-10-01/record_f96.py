import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f96 = """**F96 — b1's red gate ROOT-CAUSED: a sampler bug in `cearoi_world_stitch_lib_v1`, not the source data (Agent N3, 2026-10-02;
`<scratchpad>/agent_N3/`; read-only smoke against b1).**
- *Cause:* `_sample_source` smooths the lake fraction with a Gaussian (radius `int(4σ + 0.5)`) and samples it bilinearly. It
  therefore reaches native cells up to radius + 1 away. But it takes the lake id as a maximum over a ±1-cell window.
  - Only Maris is sampled with σ > 0 (footprint 1.11 native px, σ 0.32), so only Maris is affected.
  - A pixel whose lake fraction comes from cells 2 away got the fraction but no identity, hence no class and no level.
  - All 78 traced pixels have a lake cell at distance 2 and none within 1. They border Maris's six inland lakes (27–127 km²,
    R12 levels 83–755 m).
  - The scan of all 12 sources finds no lake cell without an id, and no id on another class.
  - R12-1 sealed off Maris's coastal slivers (1,766 of 2,149 px, "which were never lakes"); the six inland bodies are the remainder
    and are correct.
- *Hidden twin:* 226 more Maris pixels beside those lakes were silently classed OCEAN at 0 m, because a float-residue ocean fraction
  of about 3e-7 outvoted the missing lake.
- *The fix (lib v2):* the lake-id window covers the fraction's full support, `max(max(k,3)//2, radius+1)` per axis. It is still
  the old 3 × 3 window for σ = 0, so 11 sources are bit-exact; for Maris it is 5 × 5, and the lakes are ≥ 12 cells apart. The
  levels always come from the lake table (R12).
  - It corrects 304 master pixels (3 tiles) and 52 map pixels.
  - Master v2 and raster v2 now FAIL a tile at compute time if any water pixel lacks a level.
  - The rechecks gate is unchanged.
  - Smoke: the 22 Maris tiles plus 15 tiles across the other sources are bit-identical to b1, except the 3 tiles, which differ
    only in the lake fields; the map NaN count falls from 4 to 0; the compute-time gate fails on b1 and passes when fixed.
- *Revision requested before install:* an explicit DUST rule. A water fraction below 1e-6 after closure carries no water
  identity, and the residual folds into the largest other fraction so closure stays exact. b1 has about 1,487 OCEAN-class
  pixels with f_ocean below 1e-6, and about 1,230 Maris pixels would stay "ocean" inland without the rule.
- *b2 (runbook `RUNBOOK_stageI_b2_v1.md`, chain `c1_stageI_chain_v2.sh`):* the LP mouths, then the manifest v2 and 65 km grid, the
  master v2 and its replay, the map v2 and its replay, the proofs v2, then ledger v3, rechecks v3 (the fjords must be open), plates
  v3 and the comparison with b1. The bit-exact hash of every tile is predicted. About 3.4 h and 10 GB. It waits for the author's
  ADQ-183 width.
- *Recorded, not changed:* 3.7 M coastal dry pixels have no summit/floor value (an ungated footprint-box field). The
  "Eversummser" chain runs `island_areas_20261001_v2` (from gazetteer v3) → `island_inventory_20261001_v3` → `l3_clip_coast_v1`;
  regenerate the areas and an inventory v4 from gazetteer v4 before any future clip-coast run. No b2 output carries the old spelling.

"""
edits.append((A, "\n## 5. Successes", "\n" + f96 + "## 5. Successes"))
H = "CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md"
h_old = "answers on batches 30–31.**\n"
h_new = h_old + ("\n- **2026-10-02 — b1's red gate root-caused (F96):** a lake-id window narrower than the lake fraction's support in "
"`cearoi_world_stitch_lib_v1` (Maris only). Fixed in lib v2 (+ a dust-ocean rule being added); b2 = lib v2 + the LP mouths, full recompute, "
"runbook `<scratchpad>/agent_N3/RUNBOOK_stageI_b2_v1.md`, ~3.4 h; it runs on the author's ADQ-183 width. **To do before any future clip-coast "
"run:** regenerate `island_areas` and an inventory v4 from `island_gazetteer_authored_v4.json` (the \"Eversummser\" spelling enters via "
"`island_areas_20261001_v2`).\n")
edits.append((H, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = " **F95: tile engine v3 checked and confirmed — the pre-flight blockers are closed.**"
m_new = m_old + " **F96: b1's red gate root-caused (a lib v1 sampler window; Maris only); lib v2 + b2 runbook designed; b2 waits for ADQ-183.**"
edits.append((M, m_old, m_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor count {n} in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
