import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
rows = ("| **Polnaria (`20260929_v1`, THE ELEVENTH SHEET — chain v4: the Polnaria set, F66)** | 23:33 (29 Sep)–00:58 (30 Sep); Stage C v21 "
"23:33–23:38, Stage D v34 23:38–00:41 (3,772 s; 46 tiles in 108 groups, native — the azeq cell 1.23 km, aspect ~1), seam v4 → "
"glacial v3 → plains v7 → integrity v4 → QA v3 → plates v4 → review v2 → hill cap v4; bookkeeping 01:11 | **EIGHT of nine green: "
"`pass_route_proof` RED (2 of 3)** — complex 3 (2,861 px, y3608–3774 x4728–4837) has a lower crossing 17 m under its control "
"beside it (a bypass, not a back-climb); **the seam grade's gates all true; the glacial gates all true** | 1.3% / PO-1 (raised "
"plateau / canyonlands, 888,424 cells) 4.4% (hills 3.4%) / — | 21 lones, 0 failures, 0 acted; 4 pass complexes (3 shaped, 1 "
"small): 2 of 3 proven | alps 0.44 / 0.62 / 0.88 (520,171 cells); the hill family 1.12 / 1.86 / 2.91 (5,861 cells) | (QA v3 on the "
"azeq frame: see the row's report) | **the first S12 run of the polar sheet, on `cearoi_s12_sheet_geom_v1`'s azeq path;** no "
"hill-kind region (PO-1 is a plateau kind: v32's headroom idle); the seam grade: raised-plateau region 0.065 → 0.060 (4,778 km), "
"lone-cluster upland 0.024 → 0.022, range + margin 0.206 measured, not graded — **D34: the author's range circles survive in the "
"partition as margin class (ring ridges, smooth shelves; with ADQ-137)**; the range mean 1,470 m (record 931); the margin "
"rescale at the floor (p10 0.2, p50 0.216). Registry `GENERATION_REGISTRY_20260930_v2`; plates "
"`S12_rollout_v2/polnaria_20260929_v1_review_crops.png`, `_seam_grade_plate.png`, `polnaria_v17_*`, and the builder's "
"`S12_polnaria_v1/`. **The rolled surface: `rf1/drainage_integrity_20260929_v1_polnaria/polnaria_elev_integrity.npy`** — the R6 / "
"R8 20% polar reduction is applied at the stitch, not here. |\n"
"| **LP (`20260929_r1`, THE REFIT: v32 + seam v3 from the archived `20260927_v2` tiles; driver v32)** | 22:46 (29 Sep)–00:28 (30 Sep); "
"179 tiles copied, Stage D 1 h 43 (21 tiles re-rolled for LP-3 / 4 / 5 / 6, 158 resumed; no handle fault), seam → fjord review → "
"plates; bookkeeping 00:41 | **ALL NINE GREEN; the seam grade's gates all true** | 1.3% / — / — | 252 lones, 0 failures; 13 of 13 "
"passes proven (complex 14 on the ramp as before) | alps 1.05 / 1.10; Norway fjords 0.87 / 1.06 / 1.79; Himalaya 1.26 / 1.25; "
"Andes 0.76 / 0.86 (as the rollout) | 0.97 / 0.26 / 2.07 (as the rollout) | **v32 on LP-3 / 4 / 5 / 6 (hill and valley): plain 5-cell "
"relief p50 237 / 154 / 100 / 120 m, s 0.38 / 0.32 / 0.37 / 0.32, the means met to 0.8%, 0% on the cap; the seam grade: island "
"plateau 0.625 → 0.112 (9,759 km — Stage C's block-aligned island edges), the fjord upland 0.149 → 0.092 (88,362 km), "
"lone-cluster uplands 0.088 → 0.063, plains 0.016 → 0.011; 113 water-facing cliffs ≥ 50 km with 1,037 km graded; 2,576,051 cells "
"changed against the rollout (|Δ| p50 / p90 / max 8 / 243 / 2,350 m).** Plates `S12_rollout_v2/lp_20260929_r1_review_crops.png`, "
"`_seam_grade_plate.png`, `_fjord_review.png`. **THE LP CANDIDATE IS NOW `rf1/drainage_integrity_20260929_r1_lp/lp_elev_integrity.npy` "
"(LP's own fjords stay the R104-9 comparator — no G5 on LP).** |")
edits.append((A, "\n\n**F56 — Kethara's fjords:", "\n" + rows + "\n\n**F56 — Kethara's fjords:"))
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
h_old = "     **THE ORDER FROM HERE (R106-3):** Maris finishes on v31"
h_new = ("     **01:1x, 30 Sep — POLNARIA `20260929_v1` DONE 00:58 (eight of nine; the seam and glacial gates true; D34 noted) — ALL ELEVEN\n"
"     SHEETS HAVE A ROLLED SURFACE except Maris (running on v33 coarse: its giant tile passed step 50 at 00:04, ~14 h for 600 →\n"
"     done ~13:00). LP `20260929_r1` DONE 00:28 (ALL NINE GREEN; its candidate is now the `_r1` array). Sironia's refit launched\n"
"     00:41 on v33 (2 of 3 tiles re-roll, ~6 h), then Kethara (~7 h) and Kal Torith (~11.5 h) — the refit waiter (task bu7jvskxk),\n"
"     each archived and registered. THEN: every sheet's candidate is its latest tag (ET / AU / LP `20260929_r1`; Alturasia, Karas\n"
"     Guran, Kal Ushar, Polnaria, Maris `20260929_v1`; Sironia / Kethara / Kal Torith `20260929_r1` when in) → the stitch (Stage H / I)\n"
"     with Polnaria's 20% polar reduction (R6 / R8) → the world-map render (ADQ-57).**\n" + h_old)
edits.append((Hf, h_old, h_new))
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
m_old = "D34: Polnaria's range circles as margin class (with ADQ-137).**"
m_new = (m_old + " **01:1x, 30 Sep: Polnaria `20260929_v1` DONE (eight of nine; seam + glacial gates true); LP `20260929_r1` DONE (all nine "
"green) — LP's candidate is now `_r1`; Sironia / Kethara / Kal Torith refits running on v33; Maris on v33 coarse (~13:00). Then the "
"stitch.**")
edits.append((M, m_old, m_new))
G = "AGENTS.md"
g_old = "     ADQ-137. New runs use chain v4 from here.**"
g_new = (g_old + " **01:1x, 30 Sep: Polnaria `20260929_v1` DONE (eight of nine); LP `20260929_r1` DONE (all nine green); Sironia /\n"
"     Kethara / Kal Torith refits and Maris running; then the stitch with Polnaria's 20% polar reduction (R6 / R8) and the world map.**")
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
