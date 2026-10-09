import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f61 = """**F61 — The seam grade producer `l3_seam_grade_v1` (R106-2 / R106-4; Agent I, 2026-09-29 09:2x–12:0x; sha256
4c088dff…a810; notes `<scratchpad>/agent_I/NOTES.md`; plates `S12_seam_grade_v1/`, 27). The integrator read the reports and
the Pantal, Vanter, LP range-front and Kethara water-cliff plates (12:1x): the plateau-to-plain grading is the right shape;
two revisions are ordered before it rolls (→ v2, F62); range fronts are exempted pending the author (ADQ-137).**
- *What it does (between Stage D and Stage E; its folder is the drop-in `--lem` for E, F, QA, plates, hill-cap):* labels the
  feature units (island contract plateaus as whole bodies, canyon plateaus, plateau stamps, raised-plateau regions,
  ranges with their margins, hills, plains); measures the step across each seam at 2 / 5 / 10 km inside each side,
  scanned along the seam normal and the maximum taken; a stretch is EXTREME when its step exceeds the ETOPO p90 of the
  same statistic on Earth's plateau edges (Colorado Plateau, Norway: 448 / 475 / 432 m at 2 / 5 / 10 km on Sironia's
  cells) or mountain fronts (Alps, Andes, Himalaya, Southern Alps: 686 / 747 / 684 m); water-facing = the lower side
  within 3 km of sea/lake, or water within 15 km straight out (a plateau above a coastal strip), or an R99 canyon trunk
  within 6 km (else the grade widened Ela Tarëm's canyons); per unit a seeded 12% of the interior join stays sharp
  (contiguous stretches), the rest is graded in one JOINT pass per cluster (units graded one at a time undid each
  other) as a ramp w = max(D / G, k_T · D) with G = 0.64 × the Colorado median 10–90% grade (0.044; the k_T term
  governs: ~50–55 km for a 1,500 m drop), the front warped, the drainage continued down the ramp by a 20-step engine
  transient; ramps act only along their seam's normal; Ela Tarëm's enclosed holes inside ranges belong to the range
  unit. Gates: the extreme share ≤ 0.15 per sheet and per graded class; frozen / protected / water / lake / channel cells
  bit-exact; no changed cell above its ceiling; no graded land cell under the 0.5 m floor; no new closed basin after
  the drainage repair; no lone's prominence under 200 m. `--dry` → the input bit-exact (Kethara, identical sha256);
  deterministic (Ela Tarëm twice, identical). Stages E and F ran unmodified on the Sironia output with their gates as
  in the tracked run. Runtime 141–320 s per sheet.
- *Results (v1 with range fronts graded, `--apron-frac 1`):* the sheet extreme share Sironia 0.135 → 0.078, Ela Tarëm
  0.149 → 0.079, LP 0.098 → 0.063, Kethara 0.114 → 0.055; island plateaus 0.317 → 0.128 / 0.324 → 0.101 / 0.619 →
  **0.157** (LP: Stage C's block-aligned plateau edges — Vanter 94 → 30%, Humble 94 → 57%) / 0.452 → 0.076; range +
  margin 0.195 → 0.139 / 0.395 → **0.163** / 0.265 → **0.184** / 0.300 → **0.210** (the range's own steep edge band,
  which the apron cannot reach); Pantal north (unit 6) 28.7 → 18.4% extreme (12.0% kept sharp, ramp width p50 63 km,
  drop p50 1,698 m, 531,014 cells), Pantal south (unit 14) 64.0 → 10.3%, Enidar 91 → 0 and 76 → 0. R106-4: Sironia 10
  cliffs ≥ 50 km, 323.5 km graded (Pantal's 807 km west coast: 80.9 km in 4 stretches); Ela Tarëm 50 cliffs, 361 km; LP
  116, 940 km; Kethara 152, 1,491 km — the 5% / 10% shares met. Cells changed 0.48–1.32 M per sheet; the largest changes
  −2,762 / +3,394 m (LP) — the range-front APRONS.
- *The integrator's findings on the plates:* (i) the range-front apron raises a range's foot by up to ~3 km and reads as
  a comb of parallel gullies over ~60 km of plain (the LP range-front plate) — a landscape change to the reviewed
  ranges, not a graded join; **range fronts are EXEMPTED (`--apron-frac 0`: measured, not graded) until the author
  rules (ADQ-137)**; (ii) where the lower unit's ceiling caps the foot (SI-2b's ~300 m beside Pantal's ~1,500 m
  plateau) v1 CUTS BACK into the plateau by up to 0.86 w (~50 km) instead of raising the foot — the Pantal north and
  Vanter profiles show the plateau side lowered over 40 km; the author's example asks for the grade on the plain side;
  (iii) the water-facing patches (R106-4) use the same ~55 km ramp, so a "patch" removes ~50 km of coastal plateau
  (the Kethara 1,137 km cliff plate). *Ordered for v2 (F62):* the ramp goes outward with the foot cells' ceiling LIFTED
  to it (reported; as v24's pass ramp does), the plateau edge rounded only within w/3, the island contract's plateau
  cover reported before / after per island; the water-facing patches at the natural median grade (0.069, ~20 km for
  1,500 m), half of them canyons 2–6 km wide as the author described, half gentle grades; range fronts at apron 0.
- *Limits recorded:* Stage E and F add their own steep walls — on Sironia's FINAL surface the extreme share is 0.127
  with the grade against 0.190 without (island plateau 0.179 vs 0.372): the ≤ 0.15 measured after Stage D does not hold
  class by class on the final surface; a post-F measure (and, if the author wants it, a post-F pass) is a later item;
  breach channels show as one-cell notches; Maris-type very anisotropic cells untested; the lone check is a proxy
  (summit − the 5 km ring p90); one 66 km SI-2b piece beside Pantal north's ramp went 2 → 72% extreme (a ramp edge).

"""
edits.append((A, "\n## 5. Successes", "\n" + f61 + "## 5. Successes"))
Q = "AUTHOR_DECISION_QUEUE.md"
q_anchor = "### S12, batch 21 (2026-09-28 evening, after Kal Torith rolled):"
q_new = ("### S12, batch 22 (2026-09-29 midday, on the seam producer): range fronts — audit F61; plates `Review/overlays and ai output/S12_seam_grade_v1/` (the `*_auto_range___margin_*.png` plates show a graded range front before | after | Earth)\n\n"
"| ID | question | options (recommended first) | doc |\n|---|---|---|---|\n"
"| ADQ-137 | **Do RANGE FRONTS count under the seam rule?** R106-2 names plateaus and cliffs; measured the same way, the ranges' feet are 20–40% \"extreme\" against Earth's mountain fronts (Alps / Andes / Himalaya p90). The producer's apron (a concave foothill belt rising to the range edge) brought Ela Tarëm / LP / Kethara to 16–21% but raised the foot by up to ~3 km and reads as a comb of parallel gullies over ~60 km of plain (the LP plate): a change to the reviewed ranges, not a graded join. The R91 margins (foothills / hinterland) already carry the range-to-plain transition. | (a) range fronts EXEMPT — measured and reported, not graded (what rolls now, `--apron-frac 0`) — *recommended*; (b) a modest apron (0.35 of the front: Ela Tarëm stayed at 34% extreme); (c) trim the ranges' own outer band to Earth's front steepness (touches the reviewed ranges; a driver change) | audit F61 |\n\n" + q_anchor)
edits.append((Q, q_anchor, q_new))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31"
h_new = ("     **THE SEAM PRODUCER v1 DELIVERED and CHECKED 12:1x (audit F61; `l3_seam_grade_v1.py` sha256 4c088dff…a810): the\n"
"     plateau grading is right (Pantal north 28.7 → 18.4% extreme, south 64 → 10%; the R106-4 coast shares met); v2 ordered\n"
"     (the ramp outward with the foot's ceiling lifted, the plateau edge rounded only within w/3, coast patches at the natural\n"
"     grade, half of them canyons; range fronts at apron 0 → ADQ-137); chain v3 written (`c1_s12_rollout_v3.sh`: v32 +\n"
"     the case on small-cell sheets + the seam grade + the refit mode via ROLLOUT_FIELD / ROLLOUT_FR / ROLLOUT_TILES_FROM;\n"
"     pub-dir `S12_rollout_v2`); the remaining sheets launch on it when v2 is in.**\n" + h_old)
edits.append((Hf, h_old, h_new))
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
for f, old, new in edits:
    texts[f] = texts[f].replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
