import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f75 = """**F75 — Stage H v3: the feather fix, R109 applied, the heights inputs, the Stage D proof (Agent K, 2026-10-01).
Integrator-checked and installed; the Stage H chain is tracked through Stage D.**

- *The feather.* At 1 km per pixel the production core's thin-feature holds stopped the R86-1 2× feather on 52% of the island
  shore: it reached 58% of the field's displacement, RMS 1.96 km. Core v4's neck-only holds (V2) realize 90% (RMS 3.03 km,
  max 8.6 km; 5.9% of the shore under weight 0.5). The field is bounded at 3.36 km, so 4.03 km is unreachable under any hold
  rule. Areas hold to within 7 km². **V2 is adopted by the integrator as the delivered R86-1 amplitude (a fidelity fix,
  reported to the author).**
- *R109 applied (outline v2, `l3_world_island_outline_v2.py` b3fee420…, patcher `make_world_island_outline_v2.py`).*
  - Titha's V: a 3 km channel (3 cells), 30.1 km long, opened along the brush seam to the NW bay. It holds through the
    feather. Its 355 shore cells are reef-eligible (winter SST 23.7 °C) and lie inside the authored NW reef.
  - Inward bays: 3 on W-ISL-02 (10.6 / 8.4 / 6.6 km inside the old straight line; −1.58%, now 328,072 km²) and 2 on W-ISL-06
    (7.0 / 7.5 km; −3.81%, now 71,561 km²).
  - Solis barrier reefs: 8,706 of 28,921 km of eligible coast (30.1%) on 16 islands. Chosen by windward score (winds v9), shelf
    width (bed v7) and exposure, capped at 60% per island.
  - Final island areas: Titha 1,041,183, Mon Alar 869,350, W-ISL-02 328,072, W-ISL-03 119,829, W-ISL-06 71,561 km² —
    **2,429,996 km² = 938,224 sq mi** (the canon figure 0.941 → 0.938 M sq mi; a 0.003 M sq mi change, recorded).
- *The heights inputs.*
  - `l3_world_island_layout_v1.py` (acda9b73…) writes the partition and plan surface.
  - `l3_world_island_field_v1.py` (8457d0ce…) writes the field; `stageH_layout_spec_v1.json` (e4461e0b…) holds the R107 plan.
  - Every island cell uses the driver's type-4 upland path, with ages carried as erodibility factors on one 25 Myr clock
    (Titha's shield 0.05 … Mon Alar 1.0).
  - Landforms come from erodibility structure: planèze, canyon country, cirques, Mon Alar's strata benches (pre-compensated
    to 9e-7 m).
  - Titha's summit and caldera are held: 6,500.0 m exactly.
  - Cliff arcs sit on the feathered coast at 20.2–20.8% per island. The tops are ≤ 607 m, under the 1,100 m cap.
- *Windows beside the ETOPO analogues.*
  - Mon Alar: uncut share 0.737 (Ethiopian traps 0.756); band RMS 35 / 60 m (36 / 70 m).
  - W-ISL-02 canyon country: uncut share 0.662 (Kauai core 0.657); incision p90 190 m (186 m); high 2,112 m (band 1,900–2,300 m).
  - Titha's plateau valleys: 86 m deep (R45-5 asks 50–150 m).
  - **Titha's shield is far smoother than the Big Island:** band RMS 10 / 18 / 81 m against 20 / 76 / 237 m. It is a single
    smooth dome with radial gullies, as the plan's "single broad shield" reads. → **ADQ-160** (the plate
    `stageH_window_titha_v3.png`).
  - Full frame (untracked): 5 tiles, 407 s, every gate green, every high inside its band.
- *The driver.* Agent K's driver changes (adapter v2, the CEAROI_PROJECT override, the type-4 strata guard) were written as
  "v35" on v34. Agent M had meanwhile installed its own **`l3_mountain_lem_v35.py`** (a01c6435…: THE TILE PLAN — a field
  rebuild re-rolls only the tiles whose inputs changed; v34's tile signature held the field's path but no data hash, so a new
  field generation re-ran every tile). The integrator rebased K's patcher on M's v35:
  - **`l3_mountain_lem_v36.py`** (a662e1ab…, patcher `make_mountain_lem_v36.py` 58a163a1…, `--check` identical);
  - its hunks against v35 equal K's against v34 exactly (checked);
  - the eleven sheets are v34 bit-exact with M's flags off (by K's proofs and the composition).
- **Tracked: the frame (`world_island_frames_20261001_v1`), then the Stage H chain through Stage D** (`c1_stageH_chain_v1.sh
  20261001_v1`, core v4, stop after D; log `logs/stageH_farhold_group_20261001_v1.log`).
- *What blocks after Stage D* (Agent K's survey; K builds these next):
  - the geometry — a synthetic candidate transform as a data generation, by the integrator's choice;
  - hill cap v5;
  - L8-equivalent routing on the frame;
  - the heights v13/v14 stand-ins;
  - a districts generation carrying farhold_group;
  - then the post-D chain with the spike grade and the collapse → Stage H chain v2.

"""
edits.append((A, "\n## 5. Successes", "\n" + f75 + "## 5. Successes"))
Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "| ADQ-159 | **ANSWERED R110-1:"
q_new = ("| ADQ-160 | **Titha's shield reads as one smooth dome.** The approved plan (R45-5, R107-4: \"a single broad shield\") builds a 90 km dome to the 6,500 m datum. Eroded at Titha's young age, it stays far smoother than the Big Island at 2–40 km: band relief 10 / 18 / 81 m against 20 / 76 / 237 m. The Big Island is several overlapping volcanoes with rift-zone ridges. Plate `S12_world_islands_H/stageH_window_titha_v3.png`. | (a) keep the single broad shield as authored; (b) add 2–3 rift zones (ridges radiating from the summit, with lines of small cones), as on Hawaiian shields — a new form within \"one shield\"; (c) add a second, older volcano on the shield's flank | F75 |\n" + q_old)
edits.append((Q, q_old, q_new))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **1 Oct, R110 (ADQ-159): spikes flattened and graded"
h_new = ("     **1 Oct: STAGE H v3 installed (F75): outline v2 (core v4 feather ADOPTED; the V inlet; the bays), layout v1, field v1, spec v1,\n"
"     chain `c1_stageH_chain_v1.sh` (Stage D on driver v36 = Agent M's v35 tile plan + Agent K's geometry). Tracked run through Stage D:\n"
"     tag `20261001_v1`, log `logs/stageH_farhold_group_20261001_v1.log`. Agent K builds the post-D enablement + Stage H chain v2.\n"
"     ADQ-160 (Titha's smooth shield) to the author.**\n" + h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "ET / LP / AU / Alturasia refit to `20261001_c2`.**"
m_new = m_old + (" **Stage H v3 installed (F75); the Stage H chain tracked through Stage D (`20261001_v1`); driver v36 = v35 (tile plan) + the Stage H "
"geometry. ADQ-160.**")
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "     chain v6 `c1_s12_rollout_v6.sh`); new runs use chain v6.**"
g_new = g_old + (" **Stage H v3 (F75): driver v36 (Agent M's v35 tile plan + Agent K's world-island\n"
"     geometry); the Stage H chain `c1_stageH_chain_v1.sh` runs tracked through Stage D; ADQ-160 (Titha's shield).**")
edits.append((G, g_old, g_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
    texts[f] = t.replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
