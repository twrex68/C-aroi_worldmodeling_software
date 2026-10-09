import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
edits = []

# ---------- 1. AUDIT ----------
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
row = ("| **Kal Torith (`20260927_v1`)** | 09:17–21:03 (28 Sep); Stage D 41,110 s (34 tiles in 49 groups, fresh; the group tile "
"holding the fjord strip + KT-1 + the range systems — 22.2 M cells, 6.3 M own — ran 11.3 h on one worker for the full 600 "
"steps, the other 33 tiles done by 10:43); the fjord regions from the D15 fjord-coast district (852,622 km², a N–S axis "
"2,261 km long) | **SEVEN of nine green: `at_ceiling_share_lt_5pct` RED (5.1%) and `pass_route_proof` RED (35 of 40)** — "
"recorded, not fixed (R104-5; **F58**) | 4.9% / 4.4% (region hills 3.9%) / 0.01% (D27 76 cells = 0.3% of the plateau hills) "
"| 13 lones, 0 prominence failures, 1 cone (lone 1), 11 shape findings exempt (reported, not gated); 46 pass complexes "
"(44 shaped, 2 small skipped, 4 one-sided notches): 35 of 40 two-sided proven, complex 11 on the v24 ramp; **5 unproven** — "
"3, 9, 21 and 39 by the frozen counter-climb limit (a route crosses each col within tolerance and under the 25% grade but "
"climbs 40–130 m back on the far side; the limit 20 m / 10% of the relief) and 24 (a 50 km crest at 758 m) with no usable "
"crest before or after the ramp (0 cells raised) | alps 0.32 / 0.51 (6,756 range cells); Norway fjords 0.56 / 1.26 / 2.46 "
"(2,434 RANGE cells, not the strip); the old-glaciated family (1.94 M cells) has no Earth band | 0.977 / 0.255 / **3.03** "
"(ET 1.83, LP 2.07, KE 2.01: the 0.56 × 0.90 km cells comb the drainage — `raster_axis_share` 0.336 against 0.20–0.23) | "
"**three defects recorded (F58): D30** the growth-to-envelope rescale floored at 0.2 on 13 of 71 components (free p99 relief "
"25.6–29.6 km against envelopes of 4.0–4.5 km on these small cells; ET 0 of 17 at the floor, LP 2 of 21, KE 0 of 6) leaves "
"components 8 / 32 / 33 / 77 / 2 at 12.3 / 8.4 / 5.7 / 7.6 / 6.2% on the ceiling — the two largest range systems wear broad "
"white caps on crop 1; **D31** KT-1 (\"hill and valley country with occasional canyons\", 2,011,870 cells, 1.0 M km²) is FLAT: "
"its ruled band is a 16.7 m mean rise under a 32.6 m peak rise (p50; R102-1's fractions on a low hill anchor), so v30's "
"fallback (r_g 3.45) meets the mean exactly with a 34 m lift and s = 0.0073 — 0.7% of the model's dissection kept (KE-2 "
"kept 22%; crop 5 is a featureless raised plain with the lone stamps on it) — the F44 / F57 limit at its extreme; **D32** "
"the fjord strip is taper-bound: 2,261 km long by ~380 km wide with the 150 km edge taper on both sides, so its "
"taper-weighted target mean is 618 m (built 676; the ruled M(t) 2,000 → 700 m) — the fjord review's C1 chart shows the "
"build far under the ruled average while the p99 tracks the ruled heights; the interior (> 30 km from water, 1.11 M cells) "
"has a smooth share of 7.6% and a 5-cell relief p50 of 38 m (Kethara v2 215 m), and the Stage E troughs read as a straight, "
"evenly spaced comb on a smooth dome (crops 2–4): the Norway character (R104-6) is NOT reached on this strip. Integrity: "
"unresolved 102,770 km² (1.1% of land, 273 residual), the three worst basins (4,806 km² / 1,098 m; 16,311 / 460; 3,513 / "
"1,048) intermountain valleys in the R104-4 reading; gorges to 800 m through range barriers (ADQ-109); the island contract "
"on 12 bodies (3 kept plain, 20%), 331,358 island cells; the range mean 3,025 m (record 1,550); tile seams p95 50 m (land "
"133). The Stage D tiles archived 21:03 (`archive_s12_20260925/_work_rollout_kal_torith/`), registry "
"`GENERATION_REGISTRY_20260928_v3` 21:05; plates `S12_rollout_v1/kal_torith_20260927_v1_review_crops.png`, "
"`kal_torith_20260927_v1_fjord_review.png`, `kal_torith_v17_*`. **The Kal Torith rolled surface: "
"`rf1/drainage_integrity_20260927_v1_kal_torith/kal_torith_elev_integrity.npy`, with the recorded exceptions "
"(ADQ-134…136). Arisca-Ulthwain followed automatically at 21:05.** |")
edits.append((A, "\n\n**F56 — Kethara's fjords:", "\n" + row + "\n\n**F56 — Kethara's fjords:"))

f58 = """**F58 — Kal Torith rolled (`20260927_v1`, 2026-09-28 09:17–21:03): the first small-cell sheet under the rollout and the
first with red gates; three defects recorded, NOT fixed (R104-5); the sequence went on to Arisca-Ulthwain at 21:05.**
- *Symptom:* seven of nine Stage D gates green. `at_ceiling_share_lt_5pct` red at 5.1% (cell-weighted over the 65 range
  components; five components above 5%: 8 at 12.3%, 32 at 8.4%, 77 at 7.6%, 2 at 6.2%, 33 at 5.7% — 32 and 33 are the
  two largest range systems, 479 k and 307 k cells). `pass_route_proof` red: 35 of the 40 two-sided complexes proven.
  On the review crops (`S12_rollout_v1/kal_torith_20260927_v1_review_crops.png`): the largest old-glaciated range wears
  broad white caps with gullies cut into them (crop 1); the fjord strip is a smooth dome combed by straight, evenly
  spaced troughs (crops 2–4, beside the Norway ETOPO window); KT-1 is a featureless raised plain with the lone stamps
  standing on it (crop 5). The plains, islands and the super river read as on the other sheets.
- *Cause 1 — the ceiling (named D30):* the driver fits each range component's grown relief to its envelope by a
  scale clipped to [0.2, …]. On Kal Torith's cells (0.56 km E–W × 0.90 km N–S; `step_km` 0.73 against 1.76–2.04 on
  ET / LP / Kethara) the transient model's free relief reaches a p99 of 25.6–29.6 km over the base against envelopes of
  4.0–4.5 km, so 13 of 71 components sit at the floor (ET 0 of 17, LP 2 of 21, Kethara 0 of 6): 0.2 × the free relief
  still overshoots the envelope and the soft ceiling (v13) clips the overshoot onto the cap — `soft_ceiling_v13` shows
  195 k of the 1.60 M range cells over the ceiling before the clip and 343 k in the band. The margin rescale (R91) sits
  at the same floor (p10 / p50 0.2). Same producers, same parameters as the green sheets: the cell size is the
  difference (the balance height of the model scales with the cell, memory `lem-anisotropic-grid-combing`).
- *Cause 2 — the passes:* four complexes (3, 9, 21, 39) have a route that crosses the col within tolerance and under
  the 25% grade limit but climbs 40–130 m back on the far side (`counter_climb_m` 113 / 59 / 40 / 130 against the
  frozen 20 m / 10%-of-relief limit, R102-3 / ADQ-119); complex 24 (a 50 km class-9 crest at 758 m, y3147–3378
  x3799–3986) has a usable crest share of 0.0 before and after the v24 ramp (which raised no cell there: the ramp
  repairs the approach, not the crest). Four further complexes are one-sided notches (nothing to prove) and two are
  too small. The same reading as ADQ-132 on LP: the proof is frozen, the exceptions are listed.
- *Cause 3 — KT-1 flat (named D31):* the region ("hill and valley country with occasional canyons", R101; 2,011,870
  cells, 1.0 M km², target mean 329 m) carries a ruled band of a 16.7 m mean rise under a 32.6 m peak rise (p50 over
  the region; R102-1's mean / peak fractions 0.25 / 0.45 on the anchor relief of low hill provinces). v30's fallback
  triggered (r_g 3.45 > 3): the shaped lift (mean 34 m, p10 / p50 / p90 0 / 12 / 78 m) met the mean to 0.01% and the
  symmetric relief scale came out at s = 0.0073 (e99 of the lifted relief 136) — 0.7% of the model's dissection kept,
  where KE-2 kept 22% (F57). `hill_at_cap_share` is 4.9% and the region's cells within 5 m of the ceiling 4.4% (no
  D28 pinning), but the country under the band is smooth: the F44 / F57 limit ("more texture on low-headroom hill
  country needs an upstream change") at its extreme.
- *Cause 4 — the fjord strip (named D32):* the D15 fjord-coast district gives one region 2,261 km long and ~380 km
  wide (852,622 km²); the LP producer's 150 km edge taper on both sides covers ~300 of the 380 km, so the
  taper-weighted target mean is 618 m (built 676 m) against the ruled M(t) of 2,000 → 700 m — the fjord review's C1
  chart shows the build's mean far under the ruled average line (peaks ~1,100 m, troughs ~300 m where the strip
  narrows at the lake tapers) while the p99 tracks the ruled heights P(t) (C2). With that little headroom the G5
  detail has nothing to carve: the interior (> 30 km from water, 1,107,319 cells) keeps a 7.6% smooth share and a
  5-cell relief p50 of 38 m (Kethara v2: 4.4% / 215 m; the fjord peak fit's factors 0.28–0.51), and the Stage E
  trough set — straight U-troughs at their spacing — reads as a comb on the smooth dome. The Norway character asked
  in R104-6 is not reached on this strip. Kethara's zone (land within 200 km of the sea, compact) met its band
  because the taper is a minority of it.
- *Change:* none (R104-5 — recorded, not fixed). The fix paths, for the author (ADQ-134…136): D30 — a per-sheet
  rescale floor (or the uplift scaled by the cell area so the free growth meets the envelope) and a refit of the
  range tiles; the passes — a far-side ramp (the mirror of v24's approach ramp) for the counter-climb four, complex
  24 an exception under the frozen rule; D31 — a Stage C peak-margin floor for the "hill and valley" / "rolling"
  kinds (a peak rise of ~150 m over the mean, the least that reads as hill country at 1 km) and KT-1's tile refit;
  D32 — the fjord profile measured across the strip's half-width (the ruled means held on the axis, the taper in the
  outer third) with the G5 detail, and the fjord tiles refit. On Kal Torith all three share the 11 h group tile.
- *Evidence:* `rf1/mountain_lem_20260927_v1_kal_torith/report.json` (`at_ceiling`, `rescale`, `soft_ceiling_v13`,
  `pass_saddles_v19.complexes`, `pass_ramp_v24`, `upland_fit_v30`, `upland_u_headroom_v21`, `fjord_detail_v28.final`),
  `rf1/uplift_field_20260927_v1_kal_torith/kal_torith_uplift_table.json` (`uplands_v9.regions_v16.regions[KT-1]`,
  `uplands_v9.fjord.profile`), `rf1/fjord_regions_20260927_v1_kal_torith/fjord_regions.json`,
  `rf1/plates_fjord_review_20260927_v1_kal_torith/fjord_review.json`; plates `S12_rollout_v1/kal_torith_20260927_v1_*`.
- *Limits:* Arisca-Ulthwain's three fjord regions (127,000–254,000 km²) are taper-bound the same way (D32 expected);
  Maris (0.26 × 0.63 km cells) will show D30 more strongly; every remaining sheet is recorded as it lands, none is
  tuned. The routing QA's grid-alignment index 3.03 (ET 1.83) is the same small-cell effect on the drainage (memory
  `lem-anisotropic-grid-combing`), recorded with D30.

"""
edits.append((A, "\n## 5. Successes", "\n" + f58 + "## 5. Successes"))

d3x = """- **D30 — The range envelope clips onto the ceiling on small-cell sheets (found 2026-09-28 on Kal Torith `20260927_v1`,
  audit F58).** The component rescale of the grown relief to the envelope is floored at 0.2; on 0.56 × 0.90 km cells
  the transient model's free relief reaches 25–30 km against envelopes of 4.0–4.5 km, 13 of 71 components sit at the
  floor and the soft ceiling clips 195 k range cells onto the cap: 5.1% of the range cells within 5 m of the ceiling
  (gate red at 5%), 8–12% on the two largest range systems, which wear broad white caps on the crops. ET / LP /
  Kethara (1.8–2.0 km cells): 0.1%. *Fix path:* a per-sheet floor (or the uplift scaled by the cell area) so the
  free growth meets the envelope, then the range tiles refit. **Open; recorded under R104-5 (not fixed); ADQ-134.**
  Expected stronger on Maris (0.26 × 0.63 km).
- **D31 — A "hill and valley" region flattened by its ruled band (KT-1 on Kal Torith, 2026-09-28; audit F58; the F44 /
  F57 limit at its extreme).** KT-1's band is a 16.7 m mean rise under a 32.6 m peak rise (R102-1's fractions on a low
  hill anchor); v30's fallback meets the mean and scales the relief by s = 0.0073 — 0.7% of the model's dissection
  survives on 1.0 M km² of country the author described as hill and valley with occasional canyons. KE-2 kept 22%.
  *Fix path:* a Stage C peak-margin floor for the hill kinds (~150 m over the mean) and the region's tiles refit.
  **Open; recorded under R104-5; ADQ-135.**
- **D32 — A narrow fjord strip is taper-bound: the R94 profile is not reached and the G5 detail has no headroom
  (Kal Torith, 2026-09-28; audit F58).** The D15 fjord district gives a 2,261 × ~380 km strip; the 150 km edge taper on
  both sides leaves a taper-weighted target mean of 618 m against the ruled 2,000 → 700 m; the interior's 5-cell relief
  p50 is 38 m (Kethara v2 215 m), its smooth share 7.6%, and the Stage E troughs read as a straight comb on a smooth
  dome. Kethara's compact zone met its band. *Fix path:* the profile across the half-width (the ruled means held on
  the axis, the taper in the outer third) with G5, then the fjord tiles refit; the same on Arisca-Ulthwain's three
  small regions. **Open; recorded under R104-5; ADQ-136.**

"""
edits.append((A, "\n## 7. Data and intermediates", "\n" + d3x + "## 7. Data and intermediates"))

# ---------- 2. HANDOFF ----------
Hf = "CEAROI_S12_HANDOFF_2026-09-26b.md"
hpara = """     **Kal Torith `20260927_v1` DONE 21:03 (28 Sep) — SEVEN of nine gates green (audit F55 row, F58): the at-ceiling
     share 5.1% (the growth rescale floored at 0.2 on 13 of 71 components on these 0.56 km cells — the two largest
     range systems wear ceiling caps; D30) and 5 of 40 passes unproven under the frozen proof (four by the counter-climb
     limit, one with no usable crest); KT-1 flattened by its 33 m ruled peak margin (s = 0.0073; D31); the fjord strip
     taper-bound (target mean 618 m against the ruled 2,000 → 700; interior 5-cell relief 38 m, a combed dome; D32).
     ALL RECORDED, NOT FIXED (R104-5); the questions are ADQ-134…136 (batch 21). The rolled surface:
     `rf1/drainage_integrity_20260927_v1_kal_torith/kal_torith_elev_integrity.npy`; plates
     `S12_rollout_v1/kal_torith_20260927_v1_review_crops.png` and `_fjord_review.png`; the Stage D tiles archived
     21:03 (`archive_s12_20260925/_work_rollout_kal_torith/`), registry `GENERATION_REGISTRY_20260928_v3` 21:05.
     Stage D took 11.4 h (the group tile of the fjord strip + KT-1 + the ranges, 22.2 M cells, 600 steps on one
     worker). Arisca-Ulthwain launched by the waiter at 21:05 (log `logs/rollout_arisca_ulthwain_20260927_v1.log`;
     Stage D from 21:09); its three small fjord regions will show D32 the same way — recorded when it lands.**
"""
anchor_h = "     **HOW TO RESUME after a reboot or crash:** (1) if Kethara's chain died mid-Stage D"
edits.append((Hf, anchor_h, hpara + anchor_h))

# ---------- 3. MANIFEST ----------
M = "CEAROI_CURRENT_STATE_MANIFEST.md"
madd = (" **Kal Torith `20260927_v1` DONE 21:03 (28 Sep): SEVEN of nine gates green — the at-ceiling share 5.1% on the "
"largest ranges (the growth rescale floored at 0.2 on the 0.56 km cells, D30), 5 of 40 passes unproven under the frozen "
"proof, KT-1 flattened by its 33 m ruled peak margin (D31), the fjord strip taper-bound and combed (D32): RECORDED, NOT "
"FIXED (audit F55 / F58; ADQ-134…136 for the author); the rolled surface "
"`rf1/drainage_integrity_20260927_v1_kal_torith/kal_torith_elev_integrity.npy`; registry `GENERATION_REGISTRY_20260928_v3`. "
"Arisca-Ulthwain running from 21:05.**")
edits.append((M, "The handoff §10.3 has the exact commands.**", "The handoff §10.3 has the exact commands.**" + madd))

# ---------- 4. AGENTS ----------
G = "AGENTS.md"
gadd = (" **Kal Torith `20260927_v1` rolled 21:03 (28 Sep): seven of nine gates green — the at-ceiling share 5.1% on\n"
"     the biggest ranges (the growth rescale floored at 0.2 on the sheet's 0.56 km cells; D30) and 5 of 40 passes unproven\n"
"     under the frozen proof; KT-1 flattened by its 33 m ruled peak margin (D31); the fjord strip taper-bound, a combed dome\n"
"     (D32): RECORDED, NOT FIXED (audit F58; ADQ-134…136); Arisca-Ulthwain running from 21:05.**")
anchor_g = "     per sheet; per-sheet 8k renders wait for the stitch.**"
edits.append((G, anchor_g, anchor_g + gadd))

# ---------- 5. ADQ ----------
Q = "AUTHOR_DECISION_QUEUE.md"
qblock = """### S12, batch 21 (2026-09-28 evening, after Kal Torith rolled): three defects recorded on the first small-cell sheet — audit `CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md` F58 / D30–D32; plates `Review/overlays and ai output/S12_rollout_v1/kal_torith_20260927_v1_review_crops.png` (crop 1 the caps, crops 2–4 the fjord strip beside Norway, crop 5 KT-1) and `kal_torith_20260927_v1_fjord_review.png` (the C1 chart: the build's mean against the ruled average). None of these stops the rollout (R104-5: recorded, not fixed); each is a targeted refit after the rollout if you want it, and all three share Kal Torith's 11-hour group tile.

| ID | question | options (recommended first) | doc |
|---|---|---|---|
| ADQ-134 | **Kal Torith's two red gates.** (1) 5.1% of the range cells sit within 5 m of the ceiling (gate 5%): on this sheet's 0.56 km cells the landscape model grows 25–30 km of free relief against 4.0–4.5 km envelopes, the fit's floor of 0.2 cannot bring it under, and the soft ceiling clips the overshoot — the two largest range systems wear broad white caps (8.4% and 5.7% of their cells; 12.3% on a third). ET / LP / Kethara, on 1.8–2.0 km cells, sit at 0.1%. (2) 5 of 40 two-sided pass complexes fail the frozen route proof: four have a route over the col within tolerance and under the 25% grade but it climbs 40–130 m back on the far side (the limit is 20 m); one (a 50 km crest at 758 m) has no usable crest before or after the ramp. Maris (0.26 km cells) will show (1) more strongly. | (a) after the rollout, a targeted refit of Kal Torith's range tiles with the fit's floor set per sheet (or the uplift scaled by the cell area) so the ranges meet their envelopes, plus a far-side ramp (the mirror of the v24 approach ramp) for the four counter-climb passes — the crest-less complex 24 stays a listed exception — *recommended*; (b) accept as rolled with the exceptions listed (the caps stay); (c) relax the frozen proof (ADQ-119) on the small-cell sheets | audit F58, D30 |
| ADQ-135 | **KT-1 is flat by its ruled band.** Kal Torith's one bound region ("hill and valley country with occasional canyons", 1.0 M km²) carries, under R102-1's fractions on its low hill anchor, a ruled mean rise of 17 m under a peak rise of 33 m. The driver met the mean exactly and, to stay in that band, scaled the model's dissection to 0.7% — a featureless raised plain (crop 5). Kethara's KE-2 (75 m headroom) kept 22%. This is the limit recorded at F44 / F57 ("more texture on low-headroom hill country needs an upstream change"), now at its extreme. | (a) a Stage C peak-margin floor for the "hill and valley" and "rolling" kinds — a peak rise of about 150 m over the mean, the least that reads as hill country at 1 km — and KT-1's tiles refit after the rollout (KE-2 too if you want the kinds consistent) — *recommended*; (b) accept: the band is what the ruled fractions give on this anchor; (c) name the numbers yourself for KT-1 (mean / peak in metres) | audit F58, D31; F44, F57 |
| ADQ-136 | **The Kal Torith fjord strip does not reach the Norway character (R104-6).** Its D15 fjord district is a 2,261 × ~380 km strip; the LP producer's 150 km edge taper on both sides covers most of its width, so the target mean is 618 m against the ruled 2,000 → 700 m profile (the C1 chart: the build's mean far under the ruled average, the high points on the ruled line), and with that little headroom the G5 detail has nothing to carve — the interior's relief at 5 cells is 38 m (Kethara v2 215 m), its smooth share 7.6%, and the glacial troughs read as a straight comb on a smooth dome (crops 2–4). Arisca-Ulthwain's three small regions (127,000–254,000 km²) will be taper-bound the same way. | (a) after the rollout, the fjord profile measured across the strip's half-width (the ruled means held on the axis, the taper in the outer third) with the G5 detail, and the fjord tiles of Kal Torith and Arisca-Ulthwain refit — *recommended*; (b) accept as rolled; (c) widen the strips first: a 200 km coastal zone like Kethara's R90-3 zone instead of the D15 district blocks, then (a) | audit F58, D32; R104-6 |

"""
anchor_q = "### S12, batch 20 (2026-09-26 evening"
edits.append((Q, anchor_q, qblock + anchor_q))

# ---- check every anchor first, then write ----
texts = {}
for f, old, new in edits:
    t = texts.get(f) or rd(f); texts[f] = t
    n = t.count(old)
    print(f"{f}: anchor {old[:48]!r} count {n}")
    assert n == 1, f"anchor not unique in {f}"
for f, old, new in edits:
    texts[f] = texts[f].replace(old, new, 1)
for f, t in texts.items():
    wr(f, t); print("written", f, len(t))
