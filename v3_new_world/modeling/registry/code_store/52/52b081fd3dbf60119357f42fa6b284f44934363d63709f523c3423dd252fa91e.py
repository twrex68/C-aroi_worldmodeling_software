import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
rows = ("| **Maris (`20260929_v1`, chain v3m: driver v33 `--iso-mode coarse` (R106-5), the small-cell case, seam v3)** | 22:53 (29 Sep)–12:31 "
"(30 Sep); Stage D 47,583 s (8 tiles in 10 groups, ALL inverse-resampled — the rows down to the 0.63 km E-W cell: the giant "
"tile 37,992,288 native → 15.8 M model cells, 600 steps, 47,044 s = 13.1 h; the other seven in minutes), then seam → plates; "
"bookkeeping 12:42; cells 0.255 × 0.634 km (step 0.44, the case ACTIVE) | **SEVEN of nine green: `pass_route_proof` RED (17 of "
"21) and `lone_no_spike_crater_moat` RED (lone 66)** — recorded, not fixed; **the seam grade's graded-class gate true** (the "
"sheet-level share 0.15 gate false only through the measured, ungraded stamp and range classes) | 0.6% / MA-1 0.4%, MA-2 0.01% / "
"— | 87 lones, 0 prominence failures, 2 acted; **lone 66 (7 px, record top 750 m on 2 m of relief inside a raised region) keeps a "
"517 m spike** (the ADQ-129 needle, one cell above the speck exemption); 33 pass complexes (25 shaped, 4 one-sided, 8 skipped: "
"6 small, 1 without an approach, 1 without a crest): 17 of 21 two-sided proven, complex 29 on the ramp; unproven — 3, 22 and 27 "
"without a route under the frozen thresholds (27 also crest-less after the ramp), 12 a bypass with a shape fault, 5 unshaped | "
"alps 0.40 / 0.65 / 1.10 (50,592 cells); Colorado Plateau 1.20 / 1.46 / 1.53 (63,564) | 0.982 / 0.250 / **4.42** (axis share "
"0.49 — the strongest grid combing of the eleven, on the native 0.26 × 0.63 km cells after the rows-down resample) | **the "
"small-cell case (F59) on 46 range components (1 floored in v30 terms; the at-ceiling share 0.2%; the range mean 1,959 m against "
"the record 1,244 — the coarse mean 8% under the native, F65); v32 on MA-2 (rolling, 1,527,442 cells): s 0.26, plain 5-cell "
"relief p50 53 m (19 / 171), the mean 409 vs the ruled 409, 0.01% on the cap — the fine-cell relief limit (F60 (v), SI-2a);** "
"MA-1 (raised plateau / canyonlands, 4,647,748 cells) fit to 0.01%; the seam grade: raised-plateau region 0.064 (under the keep "
"budget), plateau stamps 0.259 and range + margin 0.260 measured, not graded (ADQ-137), 16 water-facing cliffs ≥ 50 km with 117 km "
"graded; 0 new closed basins. Integrity: unresolved 43,029 km² (1.0% of land), the worst basins 11,146 / 11,388 / 2,985 km² "
"intermountain; 40 gorges > 150 m (cut max 684). Registry `GENERATION_REGISTRY_20260930_v3`; plates "
"`S12_rollout_v2/maris_20260929_v1_review_crops.png`, `_seam_grade_plate.png`, `maris_v17_*`. **The rolled surface: "
"`rf1/drainage_integrity_20260929_v1_maris/maris_elev_integrity.npy` — the only sheet at the coarser axis with Kal Ushar; no "
"refit needed (it carries v32 and the seam grade).** |\n"
"| **Sironia (`20260929_r1`, THE REFIT: v32 hill headroom + seam v3 from the archived `20260927_v1` tiles; driver v33)** | 00:41–09:34 "
"(30 Sep); 3 tiles copied, Stage D 8 h 53 (tiles 0 and 2 re-rolled for the hill-kind regions — 11.6 M own cells; tile 1 resumed), "
"seam → plates; bookkeeping 09:45 | **EIGHT of nine green: `pass_route_proof` RED (16 of 18, the same two: complex 2 a 117 m "
"back-climb, complex 18 no route)**; the seam grade's gates all true | 1.0% / SI-1 0.0%, SI-1c 0.01%, SI-2a 0.0% (D33's 20.6% "
"GONE), SI-1b 4.1%, SI-2b 3.1% / — | 23 lones, 0 failures | as the rollout | 0.990 / 0.214 / 3.39 | **v32 on SI-1 / SI-1c / SI-2a: "
"plain 5-cell relief p50 36 / 42 / 32 m (s 0.45 / 0.26 / 0.25), the means met to 1.7%, nothing on the cap — the fine-cell relief "
"limit again (F60 (v): the 0.55 km cells' model relief sits at long wavelengths); the seam grade: island plateau 0.282 → 0.072 "
"(5,435 km), the raised-plateau region 0.106 → 0.067, range + margin measured; 7,325,133 cells changed against the rollout "
"(|Δ| p50 / p90 / max 19 / 204 / 2,500 m — the two re-rolled tiles' hill country and the seams).** Registry "
"`GENERATION_REGISTRY_20260930_v4`; plates `S12_rollout_v2/sironia_20260929_r1_review_crops.png`, `_seam_grade_plate.png`. **THE "
"SIRONIA CANDIDATE IS NOW `rf1/drainage_integrity_20260929_r1_sironia/sironia_elev_integrity.npy`.** |")
edits.append((A, "\n\n**F56 — Kethara's fjords:", "\n" + rows + "\n\n**F56 — Kethara's fjords:"))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31"
h_new = ("     **12:5x, 30 Sep — MARIS `20260929_v1` DONE 12:31 (seven of nine: 4 passes and lone 66's spike; the case and v32 in; the\n"
"     giant tile 13.1 h at the coarser axis) and SIRONIA `20260929_r1` DONE 09:34 (eight of nine; D33's pinning gone). Kethara's refit\n"
"     runs (from 09:45, ~7 h), then Kal Torith's (~11.5 h). Candidates now: ET / AU / LP / Sironia `20260929_r1`; Alturasia, Karas\n"
"     Guran, Kal Ushar, Polnaria, Maris `20260929_v1`; Kethara and Kal Torith `20260927_v2` / `_v1` until their `_r1` land.**\n" + h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "Sironia / Kethara / Kal Torith refits running on v33; Maris on v33 coarse (~13:00). Then the stitch.**"
m_new = (m_old + " **12:5x: Maris `20260929_v1` DONE (seven of nine; the coarse-axis run, 13 h) and Sironia `20260929_r1` DONE (eight "
"of nine; D33 gone) — both candidates; Kethara then Kal Torith refits remain.**")
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "     Kethara / Kal Torith refits and Maris running; then the stitch with Polnaria's 20% polar reduction (R6 / R8) and the world map.**"
g_new = (g_old + " **12:5x: Maris `20260929_v1` (seven of nine) and Sironia `20260929_r1` (eight of nine) DONE; Kethara and Kal Torith\n"
"     refits remain, then the stitch.**")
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
