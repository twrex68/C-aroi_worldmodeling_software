import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
row = ("| **Kal Torith (`20260929_r1`, THE REFIT: the small-cell case (R105) + v32 hill headroom + seam v3 from the archived `20260927_v1` "
"tiles; driver v33 + G5)** | 18:02 (30 Sep)–06:12 (1 Oct); 34 tiles copied, Stage D 11 h 40 (6 tiles re-rolled incl. the 22 M-cell "
"group tile; 28 resumed), seam → plates; the fjord review's first launch exited 127 in 1 s (a transient launch fault; the runner never "
"started) and the chain's loop broke before retrying it — resumed by hand 06:11 (every other step skipped by its guard); bookkeeping "
"06:09 | **EIGHT of nine green: `pass_route_proof` RED (37 of 40; was 35)** — complexes 3 and 9 by the counter-climb (64 / 77 m, "
"were 113 / 59), 24 with no usable crest; **`at_ceiling_share_lt_5pct` GREEN (0.05%; was 5.1% — D30 CLOSED on Kal Torith)**; the "
"seam grade's gates all true | 2.1% / KT-1 0.01% / — | 13 lones, 0 failures | alps 0.32 / 0.51 (6,756 cells: the alpine family only); "
"Norway fjords 0.56 / 1.26 / 2.46 (the 2,434 range cells; the strip unchanged) | 0.979 / 0.250 / 3.06 | **the small-cell case on all "
"71 range components (13 floored in v30 terms): the largest range system dissected without caps (crop 1), the range mean 2,183 m "
"(rollout 3,025, record 1,550 — v30's mean was the cap's mass); v32 on KT-1 (2,011,870 cells): plain 5-cell relief p50 48 m (16 / "
"123), 110 m at 9 km, s 0.14, the mean 329.9 vs the ruled 329.4, 0.01% on the cap — up from the rollout's flat 0.7% of the "
"dissection, still low at plate scale (crop 5); the fjord strip as the rollout (D32 open, ADQ-136); the seam grade: island plateau "
"0.579 → 0.066 (1,622 km), the fjord upland 0.024 → 0.016, 11 water-facing cliffs ≥ 50 km with 180 km graded; 7,591,474 cells "
"changed against the rollout (|Δ| p50 / p90 / max 71 / 938 / 3,835 m — the ranges refitted under the case).** Integrity unresolved "
"96,433 km² (1.05% of land). Registry `GENERATION_REGISTRY_20261001_v1`; plates `S12_rollout_v2/kal_torith_20260929_r1_review_crops.png`, "
"`_seam_grade_plate.png`, `_fjord_review.png`. **THE KAL TORITH CANDIDATE IS NOW "
"`rf1/drainage_integrity_20260929_r1_kal_torith/kal_torith_elev_integrity.npy` — the ADQ-134 refit (the caps) and ADQ-135 (KT-1) "
"done by R105 / R106.** |")
edits.append((A, "\n\n**F56 — Kethara's fjords:", "\n" + row + "\n\n**F56 — Kethara's fjords:"))
f67 = """**F67 — THE ELEVEN SHEETS ARE ROLLED (2026-10-01 06:12): every sheet's candidate carries the R106 pipeline (driver v32's hill
headroom, the seam grade v3; the small-cell case on Kal Torith, Sironia and Maris; the coarser axis on Maris and Kal Ushar; the
Polnaria set on Polnaria).**

| sheet | candidate (`rf1/drainage_integrity_<tag>_<slug>/<slug>_elev_integrity.npy`) | Stage D gates | red gates (recorded, not fixed) |
|---|---|---|---|
| Ela Tarëm | `20260929_r1` | 9 / 9 | — |
| LP | `20260929_r1` | 9 / 9 | — (complex 14 on the ramp, ADQ-132 a) |
| Kethara | `20260929_r1` | 9 / 9 | — |
| Karas Guran | `20260929_v1` | 9 / 9 | — |
| Kal Ushar | `20260929_v1` (coarse axis) | 9 / 9 | — |
| Arisca-Ulthwain | `20260929_r1` | 8 / 9 | passes 5, 8, 11 |
| Sironia | `20260929_r1` | 8 / 9 | passes 2, 18 |
| Kal Torith | `20260929_r1` | 8 / 9 | passes 3, 9, 24 |
| Polnaria | `20260929_v1` (azeq, chain v4) | 8 / 9 | pass 3 (a bypass) |
| Alturasia | `20260929_v1` | 7 / 9 | pass 9; lone 82's spike |
| Maris | `20260929_v1` (coarse axis) | 7 / 9 | passes 3, 5, 12, 22, 27; lone 66's spike |

Every seam-grade gate on the graded classes is true on all eleven. The superseded sets (`20260927_*`, the ET/LP `_v2`, Kethara
`_v1/_v2`) stay as the record. The open author items that touch the rolled surfaces: ADQ-136 (the Kal Torith fjord strip, D32),
ADQ-137 (range fronts under the seam rule; with D34, Polnaria's circle rings), ADQ-138 (small plateaus losing their top),
ADQ-132 / ADQ-134 (the unproven passes — the frozen proof), ADQ-129's speck limit (lones 66 and 82: 7 / 12 px needles),
ADQ-109 / D29, ADQ-133 (J1), ADQ-102…105, 107, 108. **Next in the order of work (S11 / S12): the stitch — Stage H (the world
islands) and Stage I (the assembly), Polnaria's 20% polar reduction (R6 / R8) applied there, then the world-map render with the
full-resolution images (ADQ-57; "wait until stitch").**

"""
edits.append((A, "\n## 5. Successes", "\n" + f67 + "## 5. Successes"))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31"
h_new = ("     **06:1x, 1 Oct — ALL ELEVEN SHEETS ROLLED (audit F67: the candidate table). Kal Torith `20260929_r1` DONE 06:12 (eight of\n"
"     nine; the caps gone — D30 closed; KT-1 48 m of relief; its fjord review resumed by hand after a transient exit 127). NEXT: the\n"
"     stitch (Stage H world islands + Stage I assembly) with Polnaria's 20% polar reduction, then the world-map render (ADQ-57).**\n" + h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "Kal Torith's refit running (~07:30, 1 Oct), then the stitch.**"
m_new = (m_old + " **06:1x, 1 Oct: ALL ELEVEN SHEETS ROLLED (audit F67 lists every candidate: ET / LP / Kethara / AU / Sironia / Kal Torith "
"`20260929_r1`; Alturasia / Karas Guran / Kal Ushar / Polnaria / Maris `20260929_v1`). Next: the stitch (H / I), then the world map.**")
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "Kal Torith's refit (~07:30, 1 Oct) is the last.**"
g_new = (g_old + " **06:1x, 1 Oct: ALL ELEVEN SHEETS ROLLED — the candidate table is audit F67; next the stitch (Stage H / I, Polnaria's 20%\n"
"     polar reduction) and the world-map render.**")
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
