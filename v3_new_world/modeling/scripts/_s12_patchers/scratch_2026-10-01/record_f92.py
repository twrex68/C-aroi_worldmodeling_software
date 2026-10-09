import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f92 = """**F92 — The three T0 diagnoses (Worker B1, `worker_B2/walls_diag/`, 2026-10-02; smoke on the T0 candidate R3 at 65 km).
Plates in `S12_bathymetry_T0_reefs/`: `B2_walls_lock_AUTHOR_v1.png`, `B2_polar_seas_13v14_v1.png` and
`P-T3_AUTHOR_b3_west_kethara_stoprule_v1.png`.**
1. **13 versus 14 polar seas: a real change; the count is a test artifact.**
   - v7's component 11 (1.01 M sq mi, a gulf of Sironia at 56–75°N, 339–359°E, walled sector B) breaks into four pieces of
     0.03–0.19 M sq mi. Each is below the test's 0.5 M sq mi floor, so it drops out of the count. Nothing merged.
   - Every lost cell lay in v7's B7 ring moat (v7 depth p50 2,312 m against R3's 82 m). v7's ring field covered 47.7% of the
     polar basin, and R00, with no trenches at all, already gives 13.
   - L4 reads the walled seas as three longitude sectors, not as these pieces.
   - **The northern sill is intact:** the wall crest maximum stays 610 m, and the spill depth between the seas, the cap and the
     open ocean stays 610 m on both grids.
   - **Removing the B7 rings itself changes the walled seas:**
     - they become shallower, with sector C's L4 median depth falling from 2,634 to 664 m;
     - the overflow falls 20.64 → 19.74 Sv (−4.4%), with sector C at 8.40 → 7.50 Sv;
     - the friction of the walled-sector areas rises ×1.7–2.4.

     All of this goes to the PENDING coupled replay (R115-1).
2. **The wall lock (ADQ-B2-T7 → ADQ-188).**

   | option | what it does | crest | 56°N mouth sections | connectivity | overflow | trade-off |
   |---|---|---|---|---|---|---|
   | (a) | R115 wins inside the lock; the crest and the 242 56°N mouth cells are kept | 610 m | = v7 | 610 m | 19.74 Sv | 631 lock cells change (0.374 M sq mi). Gates on the 75°N ring and the 272.1 / 359.6°E meridians narrow 5–20% where they cross natural shelves; the kept mouth cells are 610 m slots in shelves, which a B-4 section-contract operator could smooth [PROPOSED] |
   | (b) | the lock is reset to v7 | 610 m | = v7 | 610 m | 19.76 Sv | keeps 631 cells at v7's ring-capped 610 m where the R115 bed is shelf (median 38 m) — ring remnants. Steps over 300 m at the lock edge: 580, against (a)'s 310 |

   **Recommended (a).**
3. **B3W's ordinary continuation and the 45°N water body (→ ADQ-189).**
   - The continuation reaches an inland water body (37.9–45.4°N, facing fetch 244–668 km) by BRIDGING OVER LAND. The chaining
     joins axis pieces up to 500 km apart.
   - **Rules [PROPOSED]:**
     - an ordinary chain stops where its facing fetch to land of at least 50,000 km² falls under X_STOP = 700 km (the trench's own
       footprint: 260 + 2 × 130 + 150 km);
     - companion rule: join axis pieces only across water.
   - **Effect:** B3W's ordinary part goes from 2,120 to 570 km, 160 deepened cells are removed, and the canonical segment is
     untouched (fetch ≥ 3,076 km).
   - Applied to B7, the rule would shorten three chains and drop one; this is reported only.
   - Realizing it needs a new library file and a T0 lever R4, which is not built.

"""
edits.append((A, "\n## 5. Successes", "\n" + f92 + "## 5. Successes"))
Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "from the windows already in the project only | F91 |\n"
q_new = q_old + (
"| ADQ-188 | **The northern sea walls under the trench rebuild** (plate `B2_walls_lock_AUTHOR_v1.png`). The old floor had dug the B7 ring trench round the "
"northern islands and then capped it at 610 m under your sea walls (R65-1). With the rings gone (R115-1), 631 cells inside the wall zone would go back "
"to natural shelf (~40 m). The walls themselves are safe either way: the crest stays 610 m, the 56°N mouths keep their exact cross-sections, and the "
"three seas, the polar cap and the open ocean stay connected at 610 m. The overflow out of the walled seas drops 4.4% under BOTH options — that comes "
"from removing the rings, not from this choice, and rides with the pending climate rerun. | (a) the rebuild applies inside the wall zone too, keeping "
"only the authored crest and the 56°N mouths — *recommended* (no leftover ring trench; its cost: a few wall gates crossing natural shelves narrow by "
"5–20%, and the kept mouth cells sit as 610 m slots to be smoothed later); (b) keep the old floor everywhere inside the wall zone (leaves 610 m ring "
"remnants on what should be shelf, and sharper steps at the zone's edge) | F92 |\n"
"| ADQ-189 | **Where the ordinary trench north of B3 stops** (plate `P-T3_AUTHOR_b3_west_kethara_stoprule_v1.png`). North of 35°N it currently runs on "
"into an inland water body at 38–45°N, reaching it by bridging over land. Proposed rule: an ordinary trench stops where it faces less than 700 km of "
"open water (its own width plus a guard), and trench pieces join only across water. B3's ordinary part then runs 570 km instead of 2,120 km; the "
"canonical deep is untouched. The same rule would trim three of B7's northern chains and drop one where they face narrow polar seas. | (a) adopt both "
"rules for B3's continuation and for B7 — *recommended*; (b) adopt them for B3 only; (c) leave the continuation as built | F92 |\n")
edits.append((Q, q_old, q_new))
q2_old = "one more trench question (the northern sea walls) follows once it is diagnosed."
q2_new = "the northern sea walls (ADQ-188) and where B3's ordinary trench stops (ADQ-189) were added after diagnosis (F92)."
edits.append((Q, q2_old, q2_new))
H = "CEAROI_S12_HANDOFF_BATHYMETRY_MEDIUM_2026-10-01.md"
h_old = "B-2's tile engine is `worker_B2/b1_preflight_v3.py`.\n"
h_new = h_old + ("\n- **2026-10-02 — the T0 diagnoses (F92):** the 13-vs-14 seas count is a test artifact (the sill intact; the ring removal "
"itself lowers the walled-sea overflow 4.4%, for the PENDING climate replay); the wall lock → ADQ-188; B3's ordinary trench stop rule → ADQ-189 "
"(a T0 lever R4 to build once answered). **The tracked T0 generation waits for ADQ-188/189.**\n")
edits.append((H, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "batch 31 (ADQ-185…187).**"
m_new = m_old + " **F92: the T0 diagnoses; ADQ-188 (the wall lock), ADQ-189 (the ordinary-trench stop rule) join batch 31.**"
edits.append((M, m_old, m_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor count {n} in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
