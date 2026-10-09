import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "### S12, batch 23 (2026-10-01, STAGE H — the Farhold world islands, a PROPOSAL for your correction before any heights, R85-1):"
q_new = ("### S12, batch 23 — **ANSWERED 2026-10-01: `AUTHOR_RULINGS_2026-10-01_R107.md`** (139 one island; 140 the straight edges made "
"natural, up to 30% off the line; 141–147, 149 as recommended; **145: illiriac sea cliffs at most 1,100 m — a world constant**; 150 "
"reefs on the Eversummer / Solis / Kyvan / Isles of Fain / Farhold chains in tropical or subtropical water; **148 OPEN — you asked "
"for the advantages and disadvantages, given in the session reply**; R107-13: every island remeasured). The original batch:\n"
"### S12, batch 23 (2026-10-01, STAGE H — the Farhold world islands, a PROPOSAL for your correction before any heights, R85-1):")
edits.append((Q, q_old, q_new))
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f69 = """**F69 — R107 (batch 23 answered, 2026-10-01) and the island-area remeasure.**
- *R107:* one W-ISL-03; the two inset-edge coasts replaced by natural coasts up to 30% off the straight line (the reading on a
  plate for confirmation); Titha's plate is the plan; the age order, heights, cliffs, contract reading, Mon Alar, the 2×
  feather as recommended; **a new world constant — no sea cliff above 1,100 m (illiriac rock strength)**; reefs on the five
  tropical / subtropical chains (a proposal first); ADQ-148 (frames) open. Agent K continues: the ADQ-140 completions, the
  reef proposal, the frame-agnostic adapter v2 and outline producer, the world islands' areas.
- *The island areas (`c1_island_areas_v1`, a new producer; tracked → `rf1/island_areas_20261001_v1`):* the land of each
  rolled surface is its partition's (v17b/d/e, the Stage G coasts; the final surfaces checked: no coastal land cell at or
  below 0 m), labelled as the inventory did, with every cell's own spherical area from `cearoi_s12_sheet_geom_v1`. Two
  faults in the earlier figures found on the test (Maris + Kal Ushar): (1) **the inventory's areas took each row at the
  sheet's centre column** — on rotated Maris that is off by −9 / +3 / +31% (p10 / p50 / p90) and up to ±44% per island, the
  mainland 1.4% high; (2) **the inventory's names joined each body to its nearest gazetteer island**, so 1-px specks took
  the ids of real islands beside them (14 of Maris's 30 rows). v1 matches one-to-one by distance and size (score = d_km
  + 30 km × |ln(A_new / A_gazetteer)|): every gazetteer island of the two test sheets found its body, and the areas sit
  within −2.0 / −1.0 / +1.9% of the gazetteer's rough figures (p10 / p50 / p90). The full eleven-sheet run, with the
  1,100 m sea-cliff check (`c1_sea_cliff_check_v1` → `rf1/sea_cliff_check_20261001_v1`), follows.

"""
edits.append((A, "\n## 5. Successes", "\n" + f69 + "## 5. Successes"))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = ("     **07:1x, 1 Oct: the STAGE H PROPOSAL IS IN (audit F68; `CEAROI_S12_STAGE_H_PROPOSAL_2026-10-01.md`; plates `S12_world_islands_H/`):\n")
h_new = ("     **1 Oct, R107 (`AUTHOR_RULINGS_2026-10-01_R107.md`): batch 23 answered except ADQ-148 (frames: the author asked for the pros and\n"
"     cons). New world constant: sea cliffs ≤ 1,100 m. Reefs on the tropical chains (proposal first). Agent K continues (ADQ-140 completions,\n"
"     reefs, adapter v2, outline producer, world-island areas). The island areas remeasured (`c1_island_areas_v1` →\n"
"     `rf1/island_areas_20261001_v1`) and the 1,100 m check (`c1_sea_cliff_check_v1` → `rf1/sea_cliff_check_20261001_v1`) run tracked.**\n" + h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "— batch 23 (ADQ-139…150) awaits the author.**"
m_new = (m_old + " **R107 (1 Oct): batch 23 answered except ADQ-148 (frames); new world constant: sea cliffs ≤ 1,100 m; reefs on the tropical "
"chains; every island remeasured (`rf1/island_areas_20261001_v1`) and the rolled sheets checked against the cliff limit "
"(`rf1/sea_cliff_check_20261001_v1`).**")
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "     heights before the answers (R85-1).**"
g_new = (g_old + " **R107 (`AUTHOR_RULINGS_2026-10-01_R107.md`): batch 23 answered except ADQ-148 (frames); WORLD CONSTANT: no sea cliff\n"
"     above 1,100 m (illiriac rock); reefs on the Eversummer / Solis / Kyvan / Isles of Fain / Farhold chains; islands remeasured\n"
"     (`c1_island_areas_v1`).**")
edits.append((G, g_old, g_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
for f, old, new in edits:
    texts[f] = texts[f].replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
# AGENTS ruling chain line
t = rd(G)
old = "Chain: … R84 → R85."
print("chain anchor count", t.count(old))
