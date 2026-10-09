import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f79 = """**F79 — The three-island rebuild prepared (Agent M) and launched; a preservation gap found and closed; Stage H v5 (Agent K)
installed (2026-10-01 afternoon).**

**The three-island rebuild (R108-4).**
- *Inventory v3:* `c1_island_inventory_fix_v1.py` (0b485909…). It refuses unless v2 round-trips byte-for-byte and its draws
  reproduce. Only the three rows change, each with a `correction_r108`:

  | island | area (km²) | was → now | class / plateau top |
  |---|---|---|---|
  | KG-ISL-017 | 12,948 | large → medium | 2,000 → 1,200 m; top 1,887 → 1,132 m |
  | KE-ISL-040 | 1,968 | medium → small | 1,200 → 500 m |
  | KT-ISL-019 | 109 | islet → small | eligible; category "low" by v2's own seeded in-bin order; class 500 m |

- *The plain-share trap:* v20's stratified kept-plain rule would move other islands in or out of v17's recipe. On Karas Guran,
  Tip Island and KG-029 swap; on Kal Torith the target goes 3 → 4. **Stage C v22** (`l3_uplift_field_v22.py` 6a7bc2ac…, patcher
  `make_uplift_field_v22.py`, `--check` identical) adds `--island-contract-plain-pin <the candidate's uplift_table>`.
  - Null: byte-identical on all three sheets.
  - With the pin only the island's cells change: KG 7,754 cells (level 1,840 → 1,104 m); KE 1,118 (1,014 → 423 m).
- *Stage D — the tile plan:* the tile signature held the field's path, no data hash, so a new field path re-ran every tile
  (KE 7.8 h, KT 11.7 h). Agent M's **driver v35** (`--sig-field-as`, `--tile-plan`, `--tile-plan-ref`, `--plan-only`) hashes
  each tile's inputs over its dependency set and re-rolls only the changed tiles. It is installed as v35 and carried in v36.
  - KG proof: only tile 45 re-ran ("1 of 47"), and the output differs only on the island; KG-017 now reads as the 1,200 m
    class (max 1,107 m).
  - KE: only tile 31 re-runs. Fjord-upland cells drift at most 0.28 m on v36 (0.079 m on the optional v37 splice), through the
    fjord-group fits that KE-040's 71 fjord cells share.
- *Kal Torith:* with inventory v3 the rule itself keeps KT-ISL-019 on v17's recipe (draw 0.0033, the lowest in its stratum).
  **Pin B (the candidate set + KT-019 kept plain) reproduces the candidate field byte-for-byte**, so no Stage C or D rebuild is
  needed. The integrator takes pin B as the rules' own result (pin A, a 463 m contract plateau, would override the R104-7 draw).
- *Launched:* `c1_s12_island_rebuild_r2_v1.sh` (the integrator): inventory v3 → Stage C v22 on KG / KE → chain v6 on KG / KE
  with driver v36 and the tile plan (tag `20261001_r2`) → chain v6 on Kal Torith (spike + collapse, tag `20261001_c2`) → the
  archive top-up and registry. Logs: `logs/rebuild_<slug>_20261001_r2.log`, `logs/collapse_kal_torith_20261001_c2.log`.

**PRESERVATION GAP (found by Agent M, measured by the integrator).** Three archived tiles were stale: Kethara refit tile 2,
Sironia refit tiles 0 and 2.
- *Cause:* an archive top-up ran while those refits were mid-run and caught the tiles before their re-roll finished. Later
  top-ups refused to overwrite the changed files — the tool's rule — and the waiters' `tail -1` hid the refusal.
- *Fix:* the final folders are archived as `archive_s12_20260925/_work_refit_kethara__final_20261001/` and
  `_work_refit_sironia__final_20261001/`, verified file by file against scratch. Kethara's rebuild resumes from the final
  copy. Every other work folder matches its archive copy (checked, 30 folders).
- *Rule from here:* after any top-up, read its refused list, and archive the finals of re-rolled tiles under a versioned
  folder.

**Stage H v5 (Agent K; installed, every patcher `--check` identical).**
- *The straight NW–SE line on Titha was a D8 channel across a filled closed basin.* Its causes:
  - the plateau's R19 variance hard-clipped into flat plates (floors at 395 m over 13,859 km², tops at 605 m over 28,402 km²);
  - a 16,969 km², 81 m deep closed plan basin;
  - the flood-order fill's 45° lines, cut into a 55 km channel.

  **Layout v3** fixes it with a soft clip, a plan-drain fill of 74 basins (83,949 km², a 0.4 m/km tilt, ≤ 40 m) and a cone
  edge fade. The start surface's largest closed depression falls from 15,968 to 3,536 km², and the line is gone.
- *R106-4 applied once:* **seam v5** skips coast within 2 cells of an authored cliff arc, and its `dry_or_null` gate excludes
  the water patches. Titha: 116 cells lowered → 0, every gate true. Null on Polnaria.
- *R112-1, the rift raise:* NE / SW / NW measured relief p50 468 / 499 / 302 m (Mauna Loa 512 / 590 m). The col rises
  2,024 → 2,070 m.
- *R112-2, glacial v5* (`--ice-limit-band 2500,3000 --troughs follow --cirques open`):
  - 42 glaciers with seeded termini (p10 / p50 / p90 2,549 / 2,751 / 2,960 m); the lowest carved cell is 2,537 m (v4 about
    1,000 m).
  - 16 continuous U-troughs in the existing drainage; amphitheatre cirques at their heads, with arêtes; no round bowls.
  - Main-shield band RMS 2–6 km: 16 m (Big Island 20 m).
  - Flags off: byte-identical on all eleven sheets' tracked Stage E.
- *R112-3, the radial canyon islands* (layout v3 / field v3):
  - The bands and combs are gone: ranked dominant courses with amphitheatre heads, curved and wandering, a structural trend per
    island, convergence (fewer mouths than heads), uneven wedges.
  - Uncut share moves toward the analogues: W-02 0.81 → 0.77 (Kauai 0.67).
  - **Junction angles got WORSE, not better:** W-02 p50 64° → 72°, against Kauai 41° and Réunion 45°.
  - The agent's reading: the islands are very gentle by design. W-02 falls ~5 m/km against Kauai's ~75 m/km, and junction
    angles follow cos θ ≈ S_main / S_tributary, so steep side tributaries meet near-level trunks square-on. A Kauai-like pattern
    needs steeper planèze, an authored height change → **ADQ-163**.
- *The full final-plan run (scratch):* every gate true; integrity residuals = the 10 held pits + the caldera.
  `c1_stageH_chain_v3.sh` (2e441bc1…) is the chain. **The tracked Stage H run waits for ADQ-163**, because its districts and L8
  generations are not tag-keyed: a second tracked run would collide.

"""
edits.append((A, "\n## 5. Successes", "\n" + f79 + "## 5. Successes"))
Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "| ADQ-161 | **ANSWERED R112-1:"
q_new = ("| ADQ-163 | **The radial canyon islands after the rework** (plates `S12_world_islands_H/stageH_radial_W-0{2,3,6}_v5.png`). The combs and straight bands are gone: there are a few dominant amphitheatre-headed canyons, curved wandering courses, valleys merging downstream and uneven ridges between. One measure moved the wrong way: side valleys still meet the trunks at near right angles (median 72° on W-02, against Kauai's 41°). The reason is that these islands are very gently sloped. W-02 is ~600 km across and falls ~5 m per km from its 2,100 m high; Kauai is 50 km across and falls ~75 m per km. On gentle trunks, tributaries come in square-on. | (a) accept the rework as it is (the look is natural now; the angle measure reflects the islands' size) — *recommended*; (b) steepen the inner flanks: keep each island's summit and band but put more of its relief within ~60–80 km of the centre (a steeper inner shield over a broad lowland apron), which sharpens the junctions there; (c) raise the central highs (a height change to R107-6's bands) | F79 |\n" + q_old)
edits.append((Q, q_old, q_new))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **1 Oct, R112 (batch 26):"
h_new = ("     **1 Oct, ~14:xx: THE THREE-ISLAND REBUILD LAUNCHED (F79): `c1_s12_island_rebuild_r2_v1.sh` — inventory v3, Stage C v22 (pinned),\n"
"     chain v6 on KG / KE with driver v36's tile plan (tag `20261001_r2`), Kal Torith spike + collapse (`20261001_c2`; pin B = its\n"
"     candidate field). Preservation gap closed: Kethara / Sironia refit finals archived as `_work_refit_<slug>__final_20261001`.\n"
"     Stage H v5 installed; `c1_stageH_chain_v3.sh` runs tracked after ADQ-163.**\n" + h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "then the tracked Stage H run.**"
m_new = m_old + (" **F79: the three-island rebuild running (KG / KE `20261001_r2`; KT `20261001_c2`); Kethara / Sironia refit finals re-archived; "
"Stage H v5 installed, its tracked run after ADQ-163.**")
edits.append((M, m_old, m_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
