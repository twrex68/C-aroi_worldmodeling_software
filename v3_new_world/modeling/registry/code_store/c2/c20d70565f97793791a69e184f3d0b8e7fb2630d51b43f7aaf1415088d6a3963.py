import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f72 = """**F72 — The sea-cliff collapse (R108-1; Agent L; integrator-checked 2026-10-01).**
- *Files:* `l3_sea_cliff_collapse_v1.py` (sha256 7f441245…8d66, new), `c1_sea_cliff_check_v2.py` (4ce0609c…30f7, from patcher
  `_s12_patchers/make_sea_cliff_check_v2.py` 90e1df70…face, `--check` identical; v1 8032bb1e… untouched); plates
  `S12_cliff_collapse_v1/` (an overview plus the three worst sites per sheet, before / after with a profile; Ela Tarëm's read
  by the integrator: plateau edges at 2,790 m over the sea now step to 1,100 m at the shore and climb at 35° to the old
  ground; where two coasts close in, a bench at the limit).
- *The algorithm:*
  - Water levels are the check's (sea and fjord 0 m; lakes and channels their surface).
  - The distance is the physical length of each index offset in the cell's own frame (the integrity pass's step formulas,
    ≤ 3e-16). An axis-sampled EDT would be wrong on the skewed sheets (cell axes meet at 105° on Maris, 132° on Sironia).
  - The ceiling is the lowest of L + 1,100 + tan 35° × the distance to a cliff top. The cliff tops are the land cells
    8-adjacent to water, each at its lowest adjacent level.
  - Lowered: every connected group above that surface containing a flagged cliff cell (`--scope collapse`). It only lowers;
    water is bit-exact; a 1 m floor above the water was never reached.
  - Flags: `--exempt-sea | fjord | lake`.
- *Results (scratch, all eleven candidates' Stage F):* every gate green. After the pass nothing is over the limit, max slope
  35.00°.

  | sheet | cells lowered | km² | max lowering (m) |
  |---|---|---|---|
  | Ela Tarëm | 3,425 | 11,115 | 1,691 |
  | LP | 7,588 | 12,835 | 1,725 |
  | Kethara | 4,108 | 6,616 | 2,253 |
  | Arisca-Ulthwain | 1,411 | 6,188 | 1,685 |
  | Karas Guran | 1,152 | 3,900 | 2,720 |
  | Kal Torith | 1,212 | 181 | — |
  | Alturasia | 147 | 372 | — |
  | Kal Ushar | 49 | 61 | — |
  | Maris | 128 | 21 | — |

  - Talus reach ≤ 6.0 km. Almost all lowered cells are margin and plain cells (plateau, contract-island and fjord-upland
    edges), not range fronts: 20 range cells on Ela Tarëm, 1 on Karas Guran, no lone or pass cell anywhere. No new closed
    depression; 18 small ones removed.
  - Sironia and Polnaria come out as byte-identical copies; Ela Tarëm with `--exempt-sea` too. A rerun is bit-exact.
  - Integrity v4 on the collapsed Ela Tarëm and Karas Guran keeps the gate (max drop 1,100.0 m) and raises no collapsed
    cell. Far from the coast it flips some breach cuts (Ela Tarëm 436 cells > 5 m, max 251 m): **D29**, the integrity pass
    reacting to any change in its input. Lowering one unrelated plain cell by 1 m flips the same sites, so every refit
    carries it.
- *Recorded, not fixed (new):*
  - **D36:** on Ela Tarëm's candidate final surface, cell (6275, 4388) stands at 5,568 m on a 17 m coastal plain two cells
    from the sea. Stage C (`uplift_field_20260927_v2_ela_tarem`) gave that one cell a 5,568 m ceiling, and Stage D grew it
    from 275 m. The check misses it (not next to water).
  - LP (2757, 6570): a 2,936 m land cell inside a 111 m channel. The collapse lowers it to 1,211 m (a channel bank, an
    extension the check does not measure).
- **Chain v5 (`c1_s12_rollout_v5.sh`, the integrator, from v4 by `<scratchpad>/make_chain_v5.py` with asserted anchors):**
  - the collapse after Stage F, with the integrity on the collapsed array;
  - the 1,100 m gate (`c1_sea_cliff_check_v2`) after the hill cap check, part of the DONE test;
  - `ROLLOUT_UPSTREAM_TAG` (reuse a candidate's Stage D / seam / E / F folders, write onward under the new tag);
  - `ROLLOUT_INVENTORY` (R108-4);
  - plates to `S12_rollout_v3`.

  **The collapse-only refits launched 11:3x on six sheets** (Ela Tarëm, LP, Arisca-Ulthwain, Alturasia, Kal Ushar,
  Maris; tag `20261001_c1`; logs `logs/collapse_<slug>_20261001_c1.log`). Karas Guran, Kethara and Kal Torith wait for
  Agent M's three-island rebuild (R108-4) and take the collapse in the same refit.

"""
edits.append((A, "\n## 5. Successes", "\n" + f72 + "## 5. Successes"))
d36 = """- **D36 — a one-cell 5,568 m spike on Ela Tarëm's coastal plain (found 2026-10-01 by Agent L; audit F72).** At (6275, 4388), two
  cells from the sea on a 17 m plain. Stage C `uplift_field_20260927_v2_ela_tarem` set that one cell's ceiling at 5,568 m;
  Stage D grew it there from 275 m; it survives into the candidate final surface (`_20260929_r1`, and `_20261001_c1`). The
  sea-cliff check does not see it (not adjacent to water), nor did the lone or range gates (it belongs to no stamp). **Open;
  a despike is a one-cell fix — the author's word (ADQ-159).**

"""
edits.append((A, "\n## 7. Data and intermediates", "\n" + d36 + "## 7. Data and intermediates"))
Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "| ADQ-158 | **The two completed coasts** (R107-2)."
q_new = ("| ADQ-159 | **A one-cell 5,568 m spike on Ela Tarëm's coastal plain** (D36; at native cell (6275, 4388), two cells from the sea, on 17 m ground): a single cell the field builder gave a 5,568 m ceiling, grown there by the erosion model. No gate caught it. | (a) fix it: a one-cell despike to its neighbours' level (and a sweep of all eleven sheets for any other isolated single-cell spike above, say, 1,000 m over its 8 neighbours, reported first) — *recommended*; (b) leave it (recorded) | F72, D36 |\n"
         + q_old)
edits.append((Q, q_old, q_new))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **1 Oct, evening: R108 (`AUTHOR_RULINGS_2026-10-01_R108.md`):"
h_new = ("     **1 Oct, 11:3x: the COLLAPSE (F72): `l3_sea_cliff_collapse_v1` + the gate `c1_sea_cliff_check_v2` + CHAIN v5 (`c1_s12_rollout_v5.sh`:\n"
"     the collapse after Stage F, `ROLLOUT_UPSTREAM_TAG`, `ROLLOUT_INVENTORY`, plates to `S12_rollout_v3`). The collapse-only refits run\n"
"     (task botmkp7tz: ela_tarem → lp → arisca_ulthwain → alturasia → kal_ushar → maris, tag `20261001_c1`; each:\n"
"     `ROLLOUT_FIELD=<field> [ROLLOUT_FR=<fjord regions>] ROLLOUT_UPSTREAM_TAG=<candidate tag> bash c1_s12_rollout_v5.sh <slug> 20261001_c1\n"
"     <scratchpad>/_work_collapse_<slug>`). Karas Guran / Kethara / Kal Torith wait for Agent M (R108-4 rebuild + the collapse, one refit).\n"
"     D36 (an Ela Tarëm one-cell spike) → ADQ-159.**\n" + h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "Stage H v2 in (F71) — batch 25 (ADQ-155…158).**"
m_new = (m_old + " **11:3x: the collapse built and checked (F72; chain v5); the collapse-only refits run on six sheets (`20261001_c1`); "
"Karas Guran / Kethara / Kal Torith follow with the three-island rebuild. D36 → ADQ-159.**")
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "(lakes counted); Eversummer Islands (gazetteer v4); the three islands rebuilt. Stage H v2 (F71) → batch 25 (ADQ-155…158).**"
g_new = (g_old + " **The collapse\n"
"     (F72; `l3_sea_cliff_collapse_v1`, chain v5 `c1_s12_rollout_v5.sh`) runs on six sheets (`20261001_c1`); KG / KE / KT follow with\n"
"     the island rebuild. New runs use chain v5.**")
edits.append((G, g_old, g_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
