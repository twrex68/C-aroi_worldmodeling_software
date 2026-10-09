# Skill Review — Cëaroi project skills vs. the guideline set (2026-09-17)

Analysis of the 7 project-specific skills against the `guidelines/` docs, the reference notes, and the authoritative state docs (`project_cearoi_map`, `project_cearoi_layers`, `project_scripts_inventory`). Each skill is rated on **accuracy** (are the numbers/physics right and current?), **reliability** (does it steer toward the validated method or a known trap?), **efficiency** (does it save work?), and **flexibility** (does it generalize / stay reusable?).

**Headline:** the skills are high-quality and mostly current, but there are **three constant/method-drift issues that will produce wrong results if used as-is**, a cluster of **broken cross-references** to skills that don't exist, and **pipeline coverage gaps** (five layers have a guideline doc but no skill). One finding reversed a guideline error of my own (now fixed — see §0).

**Skill changes are applied by rendering a `propose_skills` review card** (each replaces the whole SKILL.md). This doc is the analysis; nothing to a skill changes until you approve a card. Priority order and drafts are at the end.

---

## §0 — The finding that corrected a guideline (read first)

`hadley-cell-and-wind-model` computes Cëaroi's annual-mean Hadley terminus at **21.3° (compressed)**. My freshly-written L5/L6/L7 guidelines said the belt sits **poleward of 30°**. **The skill is right and my guidelines were wrong** — I've fixed the guidelines. The physics:

- Held–Hou: φ_H ∝ **1/(Ω·a)** — rotation *and* radius.
- Rotation alone (Ω 0.855×) would widen the cell; radius (a 1.65×) compresses it. Net Ω·a = 1.41× Earth → φ_H ≈ 30°/1.41 ≈ **21°**. The big radius dominates the slow spin.
- Consequence: Cëaroi's subtropical dry belt sits **equatorward** of Earth's 30°, narrower and closer to the equator — which, given the land minimum at 20–30° and peak at 40–50°, is **habitability-positive** (less desert on prime land).

The skill's *number* is correct, but its *prose* is internally contradictory (states "slower rotation widens," then shows the slower 28-hr day producing a *compressed* 21.3° "from the day-length change alone" — the compression is actually from the radius, not the day length). So the skill needs a **prose fix**, not a number fix — see its entry below.

---

## 1. `energy-balance-and-insolation-model` (L0/L5) — solid, one convention mismatch

**Accuracy:** The EBM math is correct and well-calibrated (D=0.630, A=205.5, B≈2.09 → Earth global mean 14.90 °C, 0 °C isotherm 65.7° — all right). The "insolation warms tropics preferentially, greenhouse warms uniformly — they are NOT interchangeable" insight is correct and genuinely valuable. **But the greenhouse-factor convention clashes with canon:** the skill defines Earth's greenhouse as **~1.653**, which is the *flux* ratio ((T_s/T_eff)⁴ = 390/239); canon (`project_cearoi_map`) uses greenhouse **1.05** and flags Earth as **~1.13**, which is the *temperature* ratio (288/255). Two different frames for the same idea. Using the skill's frame to calibrate and canon's to compare (or vice-versa) is exactly the "two calibrations at once" trap the master prompt warns about.
- **Fix (accuracy):** state the convention explicitly, give both (temperature ratio ~1.13 and flux ratio ~1.65 for Earth), and note canon's "1.05" is in the temperature frame — so a session picks one and stays in it.
- **Fix (prose):** line calls 1.653 a "temperature ratio"; it's the 4th-power/flux ratio. Correct the wording.
- **Efficiency/flexibility:** the skill is generic (good — reusable for any world). Add a short, clearly-marked **"Cëaroi current calibration"** block (insolation 0.958×, target global mean ~13.9 °C, the greenhouse-toward-cold flag to watch) so the project numbers aren't re-derived each session — without hardcoding them as universal.
- **Reliability:** broken cross-ref to `tectonics-and-orogeny-method` (not an enabled skill) — see §8.

## 2. `hadley-cell-and-wind-model` (L5) — correct number, contradictory prose (HIGH priority)

**Accuracy:** the 21.3° result is right (see §0). **Reliability:** the *prose* will mislead — it states the general rule "slower rotation widens the cell," then presents Cëaroi's slower 28-hr day as producing a *compressed* 21.3° "from the day-length change alone," which reads as a self-contradiction and mis-teaches the cause. A future session could "correct" the 21.3° back toward >30° believing the prose.
- **Fix (reliability, the important one):** rewrite the scaling section to use **φ_H ∝ 1/(Ω·a)** explicitly, show both levers (rotation widens ×1.17, radius compresses ×0.61, net ×0.71 → 21°), and attribute the compression to the **radius**, not the day length. Keep the excellent seasonal-migration point (annual-mean 21° but summer edge ~39°, which is what governs monsoons/seasonal deserts).
- **Fix (accuracy/consistency):** add the **~17% broader synoptic systems** (Rossby radius ∝ 1/Ω) as a *separate* effect from cell latitude — cells sit lower (radius), systems are wider (rotation). Both true; easy to conflate.
- **Cross-skill:** this skill uses the correct v3 Ω (28-hr day); the ocean skill uses a stale 0.80× (see §3) — align them.
- **Reliability:** broken cross-refs to `wind-belts-and-storm-tracks` and `precipitation-and-koppen-method` — see §8.

## 3. `ocean-gyre-and-circumpolar-model` (L4) — stale constant + fidelity gap (HIGH priority)

**Accuracy — stale constant:** the worked example uses **"0.80× Earth's rotation rate"** → β = 0.48× Earth. That's the **v2 30-hr day** (Ω 0.798×). **v3 is a 28-hr day → Ω 0.855×**, so β = 0.855/1.65 = **0.52×**, and the "~5× Earth gyre transport" figure shifts accordingly. This is a live no-inherited-fields violation baked into a skill. **Fix:** update to 0.855× / β 0.52× and re-state the transport example.
**Reliability — fidelity gap:** the skill describes a **barotropic Stommel** solver, but the v3 pipeline (`project_scripts_inventory`) settled on **Sverdrup + Munk lateral viscosity + direct sparse LU** (`05a/05b/05c`) plus a **1.5-layer reduced-gravity thermocline** (the middle-ground fidelity choice, §7). A session following the skill would build the *superseded* simpler solver. **Fix:** add a note — barotropic Stommel = quick look; Munk sparse-solve + 1.5-layer = the project's chosen path (with the constants g′=0.036, H₀=350 m).
**Reliability — circumpolar brake now moot on v3:** the skill's elaborate form-drag brake (w = 1/(1+(land_fraction/k)^n), k≈0.13, n≈6) is good general machinery, but the v3 geography **blocks the circumpolar current naturally** (`R_CHAN = 0` on v3fix9). **Fix:** add "check whether the drawn geography already blocks it before imposing an artificial brake."
**Keep (excellent, reliable):** the island rule, the momentum-budget cross-check, and the strait-limitation insight (transport set by the gyres, not the strait cross-section) — all correct and high-value.

## 4. `spherical-geometry-and-bathymetry-pitfalls` (L1/L3/L4) — strongest skill, minor adds

**Accuracy/reliability:** excellent and current — the raster-EDT-on-lat/lon bug class, the KD-tree/haversine fix, the latitude-scaled ridge kernel, and the shelf power-law all match the guideline bug list exactly. Flexible (treats shelf exponent/depth as free params). No drift.
- **Add (reliability):** two field-build bugs from the state doc that are the same class and aren't here — **"trenches must SUBTRACT a depression, not `np.minimum` the field"** (clamping erases ridges) and **"lakes must be LAND for the elevation build, then painted; set the surface from a LOW percentile of the lake's own pixels"** (or alpine lakes float miles high).
- **Low priority:** cross-ref the achieved v3 bathymetry (ocean mean 3,834 m, 3 trenches at arcs) as a sanity target.

## 5. `handdrawn-map-extraction` (L1) — comprehensive but registration is outdated (HIGH priority)

**Accuracy/reliability — registration outdated:** the skill's registration method is **coastline nearest-neighbour** (median pixel distance, search lon/lat/width). v3 learned this **hits shrink-inside false minima**, and that the close-ups are at **inconsistent scale AND different rotations/reflections** vs. the world map. The validated v3 method is **area-matched scale + IoU + rotation(15° steps)/reflection search + unique-landmark anchor** (`rotate_fits.json`). A session following the skill would walk back into the exact trap v3 solved. **Fix:** replace/augment the registration section with the rotation+reflection+IoU+landmark method; keep coastline-NN only as a cross-check.
- **Add (accuracy):** the specific v3 land/ocean rule **B−R > 15** (grey mountain stamps pass a B−G ocean test → false lakes) as the concrete resolution of the "identical hue, differ only in brightness" bug the skill already describes.
- **Keep (excellent):** the grid-detection test, the local-contrast-at-native-resolution mountain detector, the "downscaling destroys the signal" lesson, coastline-glow/decorative-ring handling, the annotation-extraction method, the large-file handling. All match the guidelines. This is the best-developed skill; the length is earned.

## 6. `hydrology-and-biome-method` (L8 + L10+) — scope + quantitative bridge

**Reliability — scope creep:** the skill bundles **L8 hydrology (in-scope for the physical model)** with **biome placement (L10+, the Setting & Culture track)** — the master prompt explicitly draws the modeling boundary at L9. **Fix:** mark the boundary — river/basin work is L8; biome placement is the *handoff*, not the physical model.
**Reliability — qualitative only:** the skill is qualitative, but the v3 pipeline uses **pysheds full-resolution D8 + Budyko–Fu runoff** (the invest-upfront choice, §7). **Fix:** add a bridge to the quantitative method so a session doesn't stop at hand-drawn drainage when the pipeline expects computed networks.
**Accuracy — endorheic cap:** the skill caps endorheic drainage at "≤20% of land." Earth's actual is **~25% of continental area** (MDPI). Not wrong (the 20% is a per-landmass plausibility cap vs. a global actual), but reconcile: note Earth ~25% and that Cëaroi's wetter/temperate design likely lands lower — a lower endorheic fraction is positive drift (§2c).
**Keep (good):** drainage-pattern-vs-tectonics matching, delta-vs-estuary sediment logic, river-density-by-climate. **Reliability:** broken cross-refs to `tectonics-and-orogeny-method` and `precipitation-and-koppen-method` — see §8.

## 7. `map-to-globe-artifact` (globe) — accurate, one geometry note

**Accuracy/reliability:** current and correct — 2:1 equirect, Three.js from the CDN allowlist with pinned UMD builds, unlit `MeshBasicMaterial` for painted textures, the 16 MB inline-texture cap, the pole-smearing and antimeridian-seam checks. Good.
- **Add (accuracy):** the v3 map frame is **±84.375° latitude, not ±90°** (256×120, bottom strip = Polnaria). A globe built from the equirect composite must **fill/handle the missing polar caps** rather than assuming a full-height source, or the poles pinch/smear. Worth an explicit note.
- **Low priority:** cross-ref `projectionpasta` as an alternative reprojection path; note the polar-cap ROT/handedness constants come from the extraction record (already implied).

---

## §8 — Cross-cutting findings

**A. Broken companion-skill cross-references.** Multiple skills point to skills that are **not in the enabled set**: `tectonics-and-orogeny-method` (from EBM, hydrology), `precipitation-and-koppen-method` (from hadley, hydrology), `wind-belts-and-storm-tracks` (from hadley). Either these were planned and never made, or renamed. **Fix:** repoint each to the corresponding **guideline doc** (`L2_tectonics.md`, `L6_precipitation.md`/`L7_koppen_climate.md`, `L5_winds_polar_sheets.md`) or create the skills (see B).

**B. Pipeline coverage gaps.** Guideline docs exist for all layers; **skills exist only for L0/L1/L4/L5/L8 + globe.** No skill for **L2 tectonics, L3 topography/erosion, L6 precipitation, L7 Köppen, L9 storms.** The guidelines fill these, but if the intent is a skill per major method, five are missing. **Options:** (a) leave the guidelines as the reference for those layers and just fix the dangling cross-refs to point at them; (b) mint new skills for the highest-value gaps (L7 Köppen classification and L2 tectonics are the most "procedure-like" and reusable). Recommend (a) now, (b) later if you want the auto-triggering that skills give.

**C. No skill carries current Cëaroi constants.** The physics skills are generic (good for flexibility) but that means each session re-derives the project numbers. **Fix:** add a compact, clearly-marked "Cëaroi current calibration" block to the quantitative skills (EBM, hadley, ocean), citing `project_cearoi_map` as the source of truth — improves efficiency and accuracy without sacrificing the generic method.

**D. Stale-constant hygiene.** The ocean skill's 0.80× (v2 30-hr day) is the only hard stale constant found, but it's a reminder: any skill quoting a Cëaroi number should cite the state doc, not embed a frozen copy — so a v-bump doesn't silently rot the skill.

---

## §9 — Priority-ranked actions

| # | Skill | Change | Why | Priority |
|---|---|---|---|---|
| 1 | hadley-cell-and-wind-model | Rewrite scaling to φ_H ∝ 1/(Ω·a), attribute compression to radius, add ~17%-broader as separate effect | Drives desert-belt placement in L6/L7; current prose self-contradicts | **Critical** |
| 2 | ocean-gyre-and-circumpolar-model | 0.80×→0.855× / β 0.52×; add Munk sparse-solve + 1.5-layer fidelity note; circumpolar-brake-moot-on-v3 note | Stale v2 constant + steers to superseded solver | **High** |
| 3 | handdrawn-map-extraction | Replace registration with rotation/reflection+IoU+landmark; add B−R>15 rule | Current method walks into the false-minima trap v3 solved | **High** |
| 4 | energy-balance-and-insolation-model | Reconcile greenhouse convention (flux 1.65 vs temp 1.13/canon 1.05); fix prose; add Cëaroi calibration block | Two-calibration trap risk | Medium |
| 5 | hydrology-and-biome-method | Mark L8/L10+ boundary; bridge to pysheds D8 + Budyko-Fu; reconcile endorheic 20%/25% | Scope creep + qualitative-only vs quantitative pipeline | Medium |
| 6 | (all) | Repoint broken cross-refs to guideline docs; decide on missing-layer skills | Dangling references reduce reliability | Medium |
| 7 | spherical-geometry-and-bathymetry-pitfalls | Add trench-subtract & lake-as-land bugs | Completeness | Low |
| 8 | map-to-globe-artifact | Add ±84.375° source-frame / polar-cap note | Prevents pole pinch | Low |

Guideline docs already corrected this session: **L5, L6, L7** (Hadley terminus ~21°).
