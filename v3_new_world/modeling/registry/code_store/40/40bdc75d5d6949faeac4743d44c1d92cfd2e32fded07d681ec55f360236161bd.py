import io, os, glob
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
regs = sorted(glob.glob("v3_new_world/modeling/registry/GENERATION_REGISTRY_2026092*_v*.md"), key=os.path.getmtime)
regname = os.path.basename(regs[-1]).replace(".md", ""); print("registry:", regname)
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
row = ("| **Alturasia (`20260929_v1`, THE FIRST SHEET ON THE R106 PIPELINE: driver v32 hill headroom + seam grade v3; chain v3)** | "
"13:54–17:14 (29 Sep); Stage C 13:54–13:59, Stage D 13:59–16:43 (9,845 s; 43 tiles in 72 groups, fresh; 14 workers), tiles "
"archived 16:55, then the continuation 16:55–17:14 (seam grade → E → F → integrity → QA → plates → review → hill cap); cells "
"1.59 × 1.39 km (step 1.49; the case inactive) | **SEVEN of nine green: `pass_route_proof` RED (18 of 19) and "
"`lone_no_spike_crater_moat` RED (lone 82)** — recorded, not fixed; **the seam grade's gates ALL TRUE** | 0.8% / ALT-1…4 ≤ 1.2% "
"(no region pinned) / 7.0% of island cells within 5 m of the v27 ceiling (D27 49 cells = 0.1% of the plateau hills) | 95 lones, 0 "
"prominence failures, 1 coned; **lone 82 (12 px) keeps a 345 m spike** (the ADQ-129 needle, above the speck exemption); 27 pass "
"complexes (24 shaped, 5 one-sided, 1 without an approach, 2 small): 18 of 19 two-sided proven, complex 6 on the ramp; complex 9 "
"(3,564 px, y1493–1634 x4342–4524) a 111 m back-climb | alps 0.87 / 0.89 / 1.12 (1.34 M cells); Himalaya 0.49 / 0.74; Andes 0.98 / "
"0.99; the hill regions' family (297,780 cells, Allegheny anchor) 2.46 / 3.56 / 5.01 — the ruled 60 km envelopes and the v32 "
"relief above the Allegheny Plateau's ETOPO bands (8.7 / 31 / 119 m record → 38 / 138 / 248 m built against 15 / 39 / 50 m Earth) | "
"0.959 / 0.244 / 2.30 | **v32 on the hill kinds (F60):** ALT-3 (hill and valley, 383,628 cells, ruled margin p50 89 m → widened on "
"63%; r_g 16.2, the v30 fallback would have flattened it) λ 1.07, s 0.24 (local 0.23–0.53), plain 5-cell relief p50 **100 m** (p10 / "
"p90 32 / 283), the mean 641 m against the ruled 636 (kept cells to 0.006%), 0.02% within 5 m of the cap; ALT-4 (212,049 cells, "
"margin 19 m → 150 on 98%; r_g 22.3) λ 3.53, s 0.27, plain relief **91 m**, mean 226 vs 225, 0% on the cap; ALT-1 (rolling, "
"720,703 cells, margin 101 m; r_g 0.84) λ −0.31, s 0.37, plain relief **110 m**, mean 468 vs 477 (kept 0.01%), 0.01% on the cap; "
"the crops (lone-cluster uplands 40001 / 40004) read as dissected hill country beside the Washington reference; 6 of 43 tiles "
"carried the `|hh32` signature. **Seam grade v3 (F63):** island plateau 0.151 → **0.012** (2,131 km of seam), raised-plateau "
"region ALT-2 0.263 → **0.096** (17,015 km), lone-cluster upland 0.117 → 0.063, plateau stamps 0.036 (under the keep budget), "
"plain 0.005 → 0.003; range + margin 0.343 measured, not graded (ADQ-137); the sheet 0.140 → 0.114; interior ramps 139,123 "
"cells (73,796 raised / 65,327 lowered; |Δ| p50 / p90 191 / 620 m, extremes −1,740 / +1,532), water patches 5,279 cells "
"(665 km of water-facing cliffs, 245 km under the 3 km rule); every gate true (0 new closed basins, no lone under 200 m, "
"protections bit-exact, ceiling lifts only on ramp feet). Integrity: unresolved 758,850 km² (**1.7% of land** — a 306,142 km² / "
"851 m interior basin among the ranges, 62,115 / 1,055 and 22,568 / 1,294: intermountain basins, the R104-4 reading; 2,666 "
"sanctioned endorheic basins, 11,952 km²), 40 gorges > 150 m (cut max 800); the island contract 17 bodies (5 kept plain, "
"22.7%), 236,085 island cells; 62 plateau lones lowered; the range mean 2,570 m (record 2,509); tile seams p95 108 m (land 321). "
"Registry `" + regname + "` 17:17; plates `S12_rollout_v2/alturasia_20260929_v1_review_crops.png`, "
"`alturasia_20260929_v1_seam_grade_plate.png`, `alturasia_v17_*`. **The rolled surface: "
"`rf1/drainage_integrity_20260929_v1_alturasia/alturasia_elev_integrity.npy` (the seam-graded Stage D surface "
"`rf1/seam_grade_20260929_v1_alturasia/` feeds every later stage).** |")
t = rd(A); old = "\n\n**F56 — Kethara's fjords:"; n = t.count(old); print("count", n); assert n == 1
wr(A, t.replace(old, "\n" + row + old, 1)); print("written")
