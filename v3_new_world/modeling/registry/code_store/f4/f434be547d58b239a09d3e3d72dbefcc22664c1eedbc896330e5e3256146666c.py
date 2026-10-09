import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f63 = """**F63 — Seam grade v3 (`l3_seam_grade_v3.py`, sha256 4fdf95c7…f0f7; Agent I, 2026-09-29 14:0x–14:4x; plates
`S12_seam_grade_v3/`, 30; `runs_v3/table_v3final.txt`) — THE SEAM PRODUCER THAT ROLLS (R106-2 / R106-4). The integrator
re-checked the hashes and defaults and read the Pantal south and Enidar north plates (14:5x): the gates are met on all four
test sheets; one cost is recorded for the author (small plateaus lose their top where a river runs along the foot).**
- *What v3 adds:* the ADAPTIVE ramp position per graded stretch — v2's placement (w/3 inside, 2w/3 outside, the foot raised
  with its ceiling lifted) wherever the outward reach fits within 0.9 × the smaller of the room to water and the distance
  to the first RIVER (an input channel draining ≥ 1,000 km² flowing along or toward the foot; the drainage computed on
  the Stage D input, 5–9 s); otherwise shifted inward by the shortfall, the width kept, a/w capped at 0.8 (v1's cut-back
  was 0.86; at 0.6 LP and Kethara fail the gate); narrowed only where water is still within reach at 0.8; the shifted
  zone only lowers (raising there filled SI-2b's dome valleys by 1.6 km); the keep-share default 0.10; the valley fill
  only at valley seams (the land straight out rises again by ≥ 0.5 × the drop) with no river ≥ 1,000 km² in the valley
  or on its rim (Sironia 102 filled / 47 kept, ET 703 / 570, LP 674 / 338, Kethara 46 / 137; the class shares move by
  < 0.001). Per stretch the report gives the case, the shift, a/w, w, the river and room distances; per seam cell in
  `<slug>_seam_cells.npz`. The 1,000 km² threshold: at 250 km² the classes are lower (0.088 / 0.066 / 0.097 / 0.061)
  but 1.7–2.2× more seam is shifted; the cover loss is the same either way.
- *Numbers (interior seams, extreme share before → after; the residual's parts kept / shifted-river / shifted-water /
  in place / narrowed):* island plateau Sironia 0.317 → **0.093** (0.067 / 0.011 / 0 / 0.010 / 0.001), ET 0.324 →
  **0.083**, LP 0.619 → **0.117** (0.058 / 0.032 / 0.005 / 0.015 / 0.003), Kethara 0.452 → **0.074**; fjord upland LP
  0.149 → 0.092, Kethara 0.187 → 0.127; raised-plateau region Sironia 0.101 → 0.068; every other graded class ≤ 0.094;
  **every gate true on all four sheets**. Measured, not graded: range + margin Sironia 0.195 → 0.188, ET 0.395, LP
  0.265 → 0.269, Kethara 0.300 → 0.307 (uplands beside range fronts cut back). Whole sheet Sironia 0.135 → 0.077, ET
  0.149 → 0.136, LP 0.098 → 0.070, Kethara 0.114 → 0.067. Units (v2 in brackets): Pantal north 0.287 → 0.127 (0.174),
  Pantal south 0.640 → 0.084 (0.217), Enidar 0.912 → 0.088 and 0.757 → 0.000 (0.52 / 0.53), Majoranas 0.303 → 0.087,
  Vanter 0.937 → 0.096, Odar Set 0.585 → 0.136, Grand Sol 0.998 → 0.066. Ramp placement (km of graded seam: in place /
  shifted for a river / shifted for water / narrowed; shift p50 / max): Sironia 1,614 (491 / 1,124 / 0 / 5; 26 / 33 km),
  ET 3,417 (2,158 / 1,249 / 11 / 4; 4 / 26), LP 18,853 (7,110 / 10,088 / 1,656 / 498; 13 / 34), Kethara 8,697 (2,459 /
  5,509 / 729 / 262; 16 / 35). Cells changed 65,647 (ET) – 545,725 (Sironia); the largest changes −1,755 / +1,442
  (Sironia), −2,139 / +1,240 (Kethara) — the largest lowerings plateau edges cut close to the foot (SI-2b 1,895 → 141 m,
  Pantal north 1,971 → 228 m, a lake-facing Kethara fjord upland 2,340 → 201 m), the largest raises low zones on the
  plateau side within the v2 band (Pantal 176 → 1,618 m); interior ramps lower more than they raise (Sironia 324,635
  lowered / 176,033 raised). Ceiling lifts Sironia 40,742 cells (max 789 m; v2 211,349 / 1,291), ET 1,372, LP 7,470,
  Kethara 11,851. Plateau cover (≥ 0.85 × the contract level): Pantal 0.2605 → 0.2317 (target 0.57, under it before),
  Enidar 0.054 → 0.042; ET worst Farin 0.317 → 0.275; LP mean −0.026 (worst −0.132); Kethara mean −0.030 (Pherma 0.226
  → 0.116, ISL-020 0.146 → 0.056). Water patches Sironia 19 canyons + 21 gentle over 332 km, ET 52 + 44 / 439 km, LP
  100 + 113 / 1,044 km, Kethara 155 + 164 / 1,656 km (canyons 2–6 km wide at the mouth). Drainage: 0 new closed basins
  (repair passes 3 / 3 / 3 / 2). No lone under 200 m. Null (`--dry`) bit-exact on ET and Kethara; deterministic (ET
  twice, Sironia twice).
- *The cost, for the author (ADQ-138):* the grade costs plateau edge wherever a river runs along the foot — most
  escarpment feet the Stage D erosion carved (62–72% of the graded seam km shifted on Sironia, LP and Kethara; 37% on
  ET). Pantal keeps its plateau (cover 0.26 → 0.23); **Enidar, only ~30 km deep, is now nearly all ramp — its top drops
  from ~1,650 to ~1,100 m** (the Enidar north plate); Kethara's small islands Pherma and ISL-020 lose half their cover.
  A "plateau core" guard (the cut-back may not take more than a share of a plateau's local width; the remainder of such
  a seam stays sharp within the author's 15%) is a small v4 change and, being post-model, re-runs on any sheet in
  minutes. Not built: the author judges Enidar first.
- *Limits carried:* Sironia's G_nat reads 0.0725 (v2 0.0697; the calibration sample seeded by version); LP Vanter's E-W
  streaks are Stage D's own; the valley-seam test flags most graded seam on ET and LP (the fill stays small); the grade
  is measured after Stage D, not after E / F; the lone check is a proxy; anisotropic (Maris) cells untested. Process note
  from the agent: one scratch helper and one in-place edit to v3 were made through bash heredocs (the memory's warning);
  the delivered file's hash is what the chain names.
- **Rolls:** chain v3 names `l3_seam_grade_v3.py` with `--apron-frac 0 --keep-share 0.10`; the four remaining sheets
  continue from their Stage D through it (a continuation waiter), the finished sheets are refit afterwards (R106-3).

"""
edits.append((A, "\n## 5. Successes", "\n" + f63 + "## 5. Successes"))
Q = "AUTHOR_DECISION_QUEUE.md"
q_anchor = "| ADQ-137 | **Do RANGE FRONTS count under the seam rule?**"
q_new = ("| ADQ-138 | **Small plateaus lose their top under the seam grade.** Seam grade v3 meets your 10–15% on every tested sheet by shifting the ramp INTO the plateau wherever a river runs along its foot (most escarpment feet). Pantal keeps its plateau (cover 0.26 → 0.23), but Enidar (~30 km deep) is now nearly all ramp — its top drops from ~1,650 to ~1,100 m — and two small Kethara islands lose half their plateau cover (plates `S12_seam_grade_v3/sironia_seam_grade_enidar_north.png`, `_south.png`). | (a) accept: a small plateau beside a foot river becomes a dissected dome — *what rolls now*; (b) a plateau-core guard: the cut-back may take at most ~40% of a plateau's local width, the rest of that seam stays sharp within your 15% (a small post-model change, re-run on any sheet in minutes); (c) exempt islands under a size you name | audit F63 |\n" + q_anchor)
edits.append((Q, q_anchor, q_new))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31"
h_new = ("     **SEAM v3 CHECKED 14:5x — IT ROLLS (audit F63; `l3_seam_grade_v3.py` sha256 4fdf95c7…f0f7): the island-plateau\n"
"     class ≤ 0.15 on all four test sheets (Sironia 0.093, ET 0.083, LP 0.117, Kethara 0.074), every gate true; the cost —\n"
"     small plateaus beside a foot river lose their top (Enidar 1,650 → 1,100 m) — is ADQ-138 for the author. A CONTINUATION\n"
"     waiter takes each of the four remaining sheets from its `STAGE D DONE` line through the chain again without the stop\n"
"     flag (seam grade → E → F → integrity → QA → plates → review → hill cap; log appended) and refreshes the registry; a\n"
"     REFIT waiter then runs the finished sheets on chain v3's refit mode after the four sheets' Stage D sequence completes\n"
"     (ela_tarem, arisca_ulthwain, lp, sironia, kethara, kal_torith; Maris by hand when its v31 run is done):\n"
"     `ROLLOUT_FIELD=<field> ROLLOUT_FR=<fjord regions> ROLLOUT_TILES_FROM=<archive>/_work_rollout_<slug>/<slug>\n"
"     ROLLOUT_EXTRA_D=\"--fjord-detail --fjord-detail-set rel=24:0;kvar=0;peakfit=1;t=50\" (kethara, kal_torith, arisca_ulthwain\n"
"     only) bash c1_s12_rollout_v3.sh <slug> 20260929_r1 <scratchpad>/_work_refit_<slug>`, then the archive top-up and the\n"
"     registry. The rolled generations stay as the record; the refits are the `20260929_r1` tags.**\n" + h_old)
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
