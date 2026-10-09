import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f94 = """**F94 — The base stitch b1 is COMPLETE, with ONE RED GATE; it is the record, NOT the base (Sonnet runner, 2 Oct 08:13–09:33;
`logs/stageI_20261001_b1.log`; 45 generations `*20261001_b1*`).**
- *Gates as stated:*

  | gate | result |
  |---|---|
  | G-A clip coasts | 9/9 per sheet; QA and hill-cap equal F80's |
  | G-B manifest | 12 sources; 1,012 / 128 tiles; the expected clip-coast hashes |
  | G-C 65 km grid | 8/8; land 155.28686838 M sq mi (28.9632%); relief mean 2,058.3 ft, median 867.8 ft, above 10,000 ft 4.087%; highest 8,423.99 m (Kethara); lowest −3,630 m |
  | G-D master | 1,012 tiles; land on-grid 154.00714563; replay equal |
  | G-E 32k map | 128 tiles; map / master 1.1e-13; replay equal |
  | F1–F2 | stability and independence ALL_OK |
  | F3–F4 ledger | 41 lakes, one level each, no sea contact; Titha 6,500 m; the bay open; `fjords_connected` false (expected); the 4 clip coasts as in A1 |
  | F6 | master / native −8.0e-09; f_land p99 0.0046; Minith gap 396.15 km and open; polar rules 0 cells over the ceiling on all 11 sheets |
  | F7 | 13 plates in `S12_stitch_v2_base/` |
- **RED: F5 `grid_coverage_validity` = false.** `water_level` is NaN on 78 master pixels and 4 map pixels. All are Maris (owner 8),
  nearly all dry (f_dry ≥ 0.9945), with a tiny lake fraction (≤ 0.55%), in master tiles y002_x016, y002_x017 and y003_x017.
  - *Integrator reading:* `cearoi_world_stitch_lib_v1` adds a source's lake fraction where its cells carry a lake class but sets the
    lake identity only where `lake_id > 0`. A lake fraction with no identity leaves every water-class candidate at 0, so the class is
    NONE while `water` is true, and no level is assigned.
  - **The gate is NOT relaxed** (WORLD_STITCH_INSTRUCTIONS §10). The fix goes to the designer (Agent N): root cause in Maris's
    source, a scan of all 12 sources, and a lib v2.
  - **b2 = the fix + the R116-4 LP fjord mouths, as one FULL recompute** of the master and map (~2.8 h with replays). The lib change
    alters the code digest, so seeding from b1 does not apply.
  - b1's §8 check is folded into b2's check, since b2 supersedes b1 as the base.
- *Also recorded:* the clip-coast reports' `group` field reads "Eversummser Islands", the pre-R108-3 spelling, from an older
  gazetteer source; the designer finds the source.
- *Not a pointer:* no b1 product becomes a production pointer. The canon relief figures (R114-9) are written from b2's
  `relief_set.json`. b1's 65 km relief set is a preview of them; the LP mouths change it negligibly.

"""
edits.append((A, "\n## 5. Successes", "\n" + f94 + "## 5. Successes"))
H = "CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md"
h_old = "×3–5 (to measure in B-5); 33 GB compressed per synthetic set.\n"
h_new = h_old + ("\n- **2026-10-02 09:33 — base stitch b1 DONE with ONE RED GATE (F94):** `grid_coverage_validity` false — 78 master / 4 map "
"pixels on Maris with a tiny lake fraction but no lake identity, so no water level. Not relaxed. **The bathymetry binds to b2, not b1:** b2 = the "
"stitch-library fix + the LP fjord mouths, a full recompute (Agent N designing; runbook to follow). b1 is the record.\n")
edits.append((H, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "**F92: the T0 diagnoses; ADQ-188 (the wall lock), ADQ-189 (the ordinary-trench stop rule) join batch 31.**"
m_new = m_old + (" **F93: tile engine v3 passes its pre-flight (check running). F94: base stitch b1 DONE with one red gate (water_level NaN "
"on 78 Maris pixels with an unidentified lake fraction) — b1 is the record; b2 (lib fix + LP mouths, full recompute) will be the base.**")
edits.append((M, m_old, m_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor count {n} in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
