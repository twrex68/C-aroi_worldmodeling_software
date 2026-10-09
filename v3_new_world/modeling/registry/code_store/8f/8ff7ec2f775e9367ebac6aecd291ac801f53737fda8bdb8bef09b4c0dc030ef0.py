import io, os, glob
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
reg = sorted(glob.glob("v3_new_world/modeling/registry/GENERATION_REGISTRY_20260928_v*.md"))[-1]
regname = os.path.basename(reg).replace(".md", "")
print("registry:", regname)
edits = []

A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
row = ("| **Arisca-Ulthwain (`20260927_v1`)** | 21:05–22:50 (28 Sep); Stage D 5,366 s (57 tiles in 174 groups, fresh); cells "
"2.4 × 1.8 km (step 2.10) — a large-cell sheet; the fjord regions from its three D15 fjord-coast districts (127,000 / "
"238,000 / 254,000 km²; 635 / 493 / 719 km long) | **SEVEN of nine green: `pass_route_proof` RED (5 of 7) and "
"`lone_no_spike_crater_moat` RED (lone 17)** — recorded, not fixed (R104-5) | 1.3% / UA-1…3 0.6–1.3% but **UA-4 6.1% "
"(hills 7.0%)** / 0.5% (D27 10 cells) | 74 lones, 0 prominence failures, 2 acted (lones 17 and 18 coned, 18 rebuilt on "
"the second pass); **lone 17 (7 px at y2527 x7307; record top 250 m on 3 m of record relief, inside a raised region) "
"keeps a 123 m spike over its 28 raised cells — the ADQ-129 needle on a stamp one cell too large for the speck "
"exemption**; 14 pass complexes (9 shaped, 4 small skipped, 1 without an approach, 2 one-sided): 5 of 7 two-sided "
"proven; complex 5 (4,222 px, y3172–3315 x2670–2852) fails the counter-climb limit (224 m back-climb), complex 8 "
"(266 px) has neither a route nor a usable crest and the ramp raised nothing | alps 0.90 / 0.95 (532,621 cells); "
"Himalaya 0.96 / 1.06; Andes 0.95 / 0.95; **Norway fjords 1.03 / 1.22 / 1.95** (31,736 range cells); Colorado Plateau "
"1.91 / 1.64 | 0.978 / 0.265 / 1.92 | the at-ceiling share 0.1% (1 of 18 components at the 0.2 floor): the large-cell "
"pipeline as calibrated; **the three fjord regions met their band — D32 did NOT recur here** (compact regions: the "
"fjord upland mean 996 m, its interior (65,341 cells > 30 km from water) smooth share 0.0% and 5-cell relief p50 412 m; "
"the C1 chart's mean on the taper-weighted target, the p99 on the ruled heights); **UA-4 (\"hill and valley\", 61,041 "
"cells, ruled peak margin 24 m) is KT-1's case on a LARGE-cell sheet: v30's fallback (r_g 3.08) left s = 0.0212 — D31 "
"is the anchor rule's, not the cell size's** (UA-1…3, with 208–438 m of headroom, fit at 1.1–1.9% error); regions on "
"1,200,913 cells (543,371 non-default: UA-2 / 3 / 4 hill and valley at 0.35 / 50, UA-1 raised plateau at 0.75 / 25); "
"the island contract on 51 bodies (15 kept plain, 22.7%), 458,140 island cells; 58 plateau lones lowered (v23); "
"integrity: unresolved 334,012 km² (0.56% of land), 2,601 sanctioned endorheic basins (41,356 km²), the three worst "
"basins (14,890 km² / 1,480 m; 20,834 / 770; 11,696 / 948) intermountain; 40 gorges > 150 m (cut max 800 m); the "
"range mean 3,111 m (record 3,872); tile seams p95 96 m (land 506). Tiles archived 22:52 "
"(`archive_s12_20260925/_work_rollout_arisca_ulthwain/`, 57), registry `" + regname + "` 22:54; plates "
"`S12_rollout_v1/arisca_ulthwain_20260927_v1_review_crops.png`, `arisca_ulthwain_20260927_v1_fjord_review.png`, "
"`arisca_ulthwain_v17_*`. **The rolled surface: "
"`rf1/drainage_integrity_20260927_v1_arisca_ulthwain/arisca_ulthwain_elev_integrity.npy`, with the exceptions "
"recorded (ADQ-134's pass item extended; lone 17 listed with ADQ-129's reading).** The v30 sequence ended here "
"(R105): nothing launched after it. |")
edits.append((A, "\n\n**F56 — Kethara's fjords:", "\n" + row + "\n\n**F56 — Kethara's fjords:"))

d31_old = "  *Fix path:* a Stage C peak-margin floor for the hill kinds (~150 m over the mean) and the region's tiles refit.\n  **Open; recorded under R104-5; ADQ-135.**"
d31_new = ("  *Fix path:* a Stage C peak-margin floor for the hill kinds (~150 m over the mean) and the region's tiles refit.\n"
"  **Open; recorded under R104-5; ADQ-135.** *Addendum (22:55, Arisca-Ulthwain rolled):* **UA-4** (\"hill and valley\", 61,041\n"
"  cells, ruled margin 24 m) shows the same on a LARGE-cell sheet (s = 0.0212, 6.1% within 5 m of the ceiling): D31 is\n"
"  the R102-1 anchor rule's consequence wherever a hill region lies far from ranges, on every sheet — Kethara's KE-2\n"
"  (75 m), Kal Torith's KT-1 (33 m), Arisca-Ulthwain's UA-4 (24 m). R105 puts the headroom floor in driver v31's\n"
"  small-cell case; whether it applies to every sheet's hill regions is ADQ-135 (amended).")
edits.append((A, d31_old, d31_new))

d32_old = "  the axis, the taper in the outer third) with G5, then the fjord tiles refit; the same on Arisca-Ulthwain's three\n  small regions. **Open; recorded under R104-5; ADQ-136.**"
d32_new = ("  the axis, the taper in the outer third) with G5, then the fjord tiles refit. **Open; recorded under R104-5;\n"
"  ADQ-136.** *Addendum (22:55):* Arisca-Ulthwain's three fjord regions (127,000–254,000 km², 493–719 km long, compact)\n"
"  MET their band (fjord upland mean 996 m, interior 5-cell relief p50 412 m, smooth share 0.0%, Norway band 1.03 / 1.22):\n"
"  D32 is the long narrow strip's geometry (Kal Torith: 2,261 × 380 km), not the small regions' — the F58 prediction\n"
"  for Arisca-Ulthwain was wrong and is withdrawn.")
edits.append((A, d32_old, d32_new))

Q = "AUTHOR_DECISION_QUEUE.md"
q_old = "Still open here: whether Kal Torith itself is refit on v31 (~11.5 h; recommended), the five unproven passes (ADQ-134 part 2), and the fjord strip (ADQ-136).**"
q_new = ("Still open here: whether Kal Torith itself is refit on v31 (~11.5 h; recommended), the five unproven passes (ADQ-134 part 2), and the fjord strip (ADQ-136).** "
"*Arisca-Ulthwain (22:50, a large-cell sheet on v30, audit F55 row): two more recorded exceptions of the same kinds — pass complexes 5 (a 224 m back-climb) and 8 (no route, no usable crest) unproven, and lone 17 (a 7-px stamp) keeping a 123 m spike (the ADQ-129 needle one cell above the speck exemption); "
"and UA-4 (\"hill and valley\", ruled margin 24 m) flattened like KT-1 (s = 0.021) — D31 on a LARGE-cell sheet, so ADQ-135's floor is a question for every sheet's hill regions (KE-2, KT-1, UA-4), not only the small-cell ones: (a) apply the v31 headroom floor to hill regions on every sheet still to roll and refit KE-2 / KT-1 / UA-4 after the rollout — recommended; (b) small-cell sheets only (R105 as read); (c) accept the ruled bands. Its three compact fjord regions met their band (D32 is the narrow strip's geometry only).*")
edits.append((Q, q_old, q_new))

texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old); print(f"{f}: count {n}")
    assert n == 1, f"anchor not unique in {f}: {old[:60]!r}"
for f, old, new in edits:
    texts[f] = texts[f].replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
