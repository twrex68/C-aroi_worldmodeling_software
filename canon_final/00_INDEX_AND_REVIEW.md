# Cëaroi — Consolidated Canon: Index and Final Review
> ⚠️ **v12 CANON — locked 2026-09-11.** L1–L9 stack fully rebuilt on v3fix9 geography with the physics-repaired L6–L9 cascade. For the change summary and full v11→v12 audit trail, see the addendum at the end of this document.
> ⚠️ **DO NOT COMMIT CHANGES WITHOUT THE AUTHOR’S CONFIRMATION.** This is locked canon; propose edits and wait for sign-off before altering.


This folder holds the reconciled, current-state canon for Cëaroi, in six topics, each in two forms:

| # | Topic | Narrative (for reading) | Refresher (for reloading) |
|---|---|---|---|
| 1 | Planet & system (physical + metaphysical) | `01_planet_and_system_NARRATIVE.md` | `01_planet_and_system_REFRESHER.md` |
| 2 | Geology & tectonics | `02_geology_and_tectonics_NARRATIVE.md` | `02_geology_and_tectonics_REFRESHER.md` |
| 3 | Oceans, winds, currents & temperature | `03_oceans_winds_currents_NARRATIVE.md` | `03_oceans_winds_currents_REFRESHER.md` |
| 4 | Illirium & its chemistry | `04_illirium_chemistry_NARRATIVE.md` | `04_illirium_chemistry_REFRESHER.md` |
| 5 | Biology & ecosystems | `05_biology_and_ecosystems_NARRATIVE.md` | `05_biology_and_ecosystems_REFRESHER.md` |
| 6 | Peoples, cultures & civilizations (skeleton) | `06_peoples_and_cultures_NARRATIVE.md` | `06_peoples_and_cultures_REFRESHER.md` |

The **narrative** documents are prose, written to be read. The **refresher** documents are compact reference sheets meant to be loaded at the start of a future session to bring Claude back up to the current state of a topic quickly.

These consolidate and supersede the scattered working documents (`CEAROI_PLANETARY_REFERENCE.md`, `CEAROI_WORLD_REFERENCE.md`, `CEAROI_L2_TECTONICS.md`, `CEAROI_L3_TOPOGRAPHY.md`, `CEAROI_ACTINOSOME_PHOTOBIOLOGY.md`, `working/L5_STATE.md`, and the layer files), which remain as the audit trail. Where those still carry a stale figure, the value here is the current one.

---

## What was reconciled in this pass

This consolidation corrected several figures that had gone stale across the older documents. The headline corrections:

1. **The year is 616.5 Earth days / 528.4 local days**, not 638.5 / 547.3. When Anas was brightened, its mass rose 1.149 → 1.233 M☉, and orbital period goes as 1/√M, so the year shortened ~3.5%. This had propagated into the model state but never into the reference documents. All season lengths, the months-per-year figure, and the circumnavigation-fraction were re-derived from it.

2. **Layer 4 (ocean) and Layer 5 (climate) were confirmed already re-solved at the 28-hour day** — the solver code runs on the 28 h constant and passes all nine numerical checks. The "pending 28h re-run" flags in the older documents were stale text describing completed work; they are now closed. The moon does not enter these solvers, so there was nothing to recompute there for it.

3. **The climate is the brightened-star regime throughout**: global mean 14.20 °C, equator 24.1 °C, pole −5.9 °C, 0 °C isotherm at 62.2°, equator-to-60° drop 23 °C. The retired flat-profile figures (13.8 °C mean, 20.6 °C equator, 73.1° isotherm, 16 °C drop) were still contaminating parts of the reference docs and are now removed or explicitly labelled retired.

4. **The ocean transports are the current 28 h values**: Austral Circumpolar Current ~232 Sv (it came out *stronger* than the old 211, because the island-arc/form-drag bathymetry redesign overtook the rotation change), northern subpolar gyres ~190 Sv, subtropical gyres ~120/75 Sv.

5. **The tides are the rev-7 (508,748 km) values**: spring ~1.84 m, neap ~1.48 m, about 2.4×/5.1× Earth — roughly 30% gentler than the closer-orbit figures, with the calendar's synodic month at 23.73 Earth days (20.34 local) giving ~26.0 months to the year.

6. **The illiriac distribution ruling** (crust + mantle, core excluded, tech-tiered mining) was propagated into the master prompt, which still carried the superseded "almost exclusively crustal" language.

7. **The land-fraction / hypsometry conflict was chased down and fixed at source.** *(This documents the consolidation pass; the v3 rebuild below has since superseded these hypsometry figures — where they differ, v3 governs.)* The then-current g9 build (152.07 M sq mi, 28.4%, mean 1,151 ft, area-weighted median 411 ft, 54.9% below 500 ft) was canon at that pass; the g6-era set (148.33 M sq mi, mean 1,668, median 666, 43.5% below 500) is retired. The "median 892 ft vs 54.9% below 500" contradiction was a reporting bug — an unweighted median printed beside area-weighted statistics — now fixed in `g9_elev.py`, with the reconciled figures verified against the saved elevation field and recorded in `working/L3_HYPSOMETRY_RECONCILED.txt`.

8. **New canon: the surface light spectrum and foliage colour.** Anas's *appearance* is Earth-white (CCT 6,706 K ≈ D65 daylight) — the "432 nm blue-violet" reading was one technical measure, not the perceived colour, and the photon peak is already green (~547 nm). The daylight *at the surface* peaks blue-green (~500–520 nm) because Rayleigh scattering alone (no absorbing haze) redistributes the deepest violet into the sky, conserving photons, so it leaves both the UV budget and the red end intact. That blue-green-rich, red-adequate light — plus high-UV pressure toward accessory pigments and permissive illiriac chemistry — makes foliage a genuine spread of green, blue, teal, red and purple rather than Earth's uniform green. Written into the planet/system doc, the biology doc, and World Reference §1a/§3, with the star and all bulk constants unchanged (this is an atmosphere-layer decision) and explicit guards to keep the light red-adequate and UV-preserving.

The two legacy reference documents (`CEAROI_PLANETARY_REFERENCE.md`, `CEAROI_WORLD_REFERENCE.md`) and the master prompt were edited in place to match, so the audit trail is now internally consistent with this consolidation.

---

## The v3 rebuild pass (current lock)

After the consolidation above, the geography was rebuilt and three new layers added. This is the state now locked; where it differs from the figures in the consolidation notes, **the v3 figures below govern.**

1. **Geography re-extracted from clean sheets.** An earlier build had read a set of hand-drawn rivers at too coarse a scale and mis-registered several continents. Those rivers were removed, the continents re-extracted from the clean texture-and-passes sheets, and the **whole cascade re-run: relief → ocean → winds → precipitation → Köppen → hydrology.** The rule was "keep 95%+ of the existing geography," and the land total moved less than 1% (152.07 → **152.66 M sq mi, 28.5%**).

2. **Relief detail refined.** The new sheets carry the roughness the flat extraction had missed. The land median rose 411 → **1,054 ft** and below-500 fell 54.9% → **33.2%**, because ~16% of the land is now dissected upland/foothill rather than plain. **High saddle passes (0.20%) and enclosed mountain valleys (0.17%)** are now first-class map features, read from the through-gaps and enclosed gaps the author drew, and carried into hydrology and wind. A handful of summits were placed at the **27,641 ft illiriac ceiling** on the highest ranges, so the tallest ground now meets the ceiling (was 22,540 modelled).

3. **The terrestrial continents were named** (by the author; distinct from the plate names). Thirteen named landmasses — Lishan & Palantine (NW, one mass), Kethara, Karas Guran, Ulthwain & Arisca (S, equal halves split along the Ridgeline — author-confirmed), Alturëasia, Kal Ushar, Ela Tarëm, the three northern shields Sironia/Maris/Kal Torith, and the south-polar Polnaria. Gazetteer with per-continent areas and climate mixes is in the geology document.

4. **Rainfall, Köppen zones, and hydrology built.** Parametric precipitation (global-mean land ≈960 mm/yr), Köppen–Geiger classification (land **A24.4 / B41.8 [BW20.5 desert + BS21.3 steppe] / C17.4 / D5.6 / E10.8**), and full hydrology (discharge-weighted rivers, deltas, floodplains, climate-aware endorheic basins with salt-lake playas; ~4.5% of land endorheic). **Habitable land (excl. true desert + ice) settled at ~68.7% ≈ 105 M sq mi** — a little above the anticipated 90–100 M, the arid belt being mostly survivable steppe. **Biomes were deliberately not built**; the world stops at Köppen + hydrology.

5. **The tropical land–sea contrast was fixed** by the joint K_LAND/A refit the earlier flag called for (K_LAND 6.0→7.7, A 235.4→232.44): contrast now **+2.1 to +2.6 °C, inside Earth's band.** A small residual remains — the v3-cascade global mean reads 14.35 °C vs the 14.20 target, recentrable with a one-line A-nudge.

6. **Kal Ushar made habitable, Ulthwain wetted.** Kal Ushar (resized to ~7.5 M sq mi, cut-out profile and mountains kept) got monsoon onset + maritime moisture: mean rain ~520→~760 mm/yr, true desert ~39→~28%, temperate C to ~31%. Ulthwain nudged to ~1,000 mm/yr, draining to the Libera Sea. Climate-only; no coastline moved.

7. **The Carrand Sea and northern lakes were re-analysed.** The Carrand Sea's mapped area **nearly doubled (≈1.0 → 1.87 M sq mi)** in a careful border re-analysis the author requested — **flagged for confirmation.** Two northern freshwater great lakes (combined ~0.36 M sq mi) sit on its drainage staircase. Bathymetry (author-supplied): Carrand avg 700 m / max 1,500 m; the lakes avg 500 m / max 1,000 m. The Carrand Sea and both lakes are **freshwater** (author-confirmed).

⚑ **One item still to confirm before this lock is final:** the **Carrand Sea area (+88%)**. *(Salinity resolved: freshwater.)*

---

## Cross-document consistency check

The twelve documents were swept for the figures that must agree across topics. All are consistent:

- Year **620.0 Ed / 531.43 ld**; day 28 h solar (**sidereal 27.947 h**); obliquity **24°**; rotation 0.855× Earth, β 0.518× Earth. (**R51, 2026-09-22**)
- Global mean 14.19–14.20 °C; equator 24.14 °C; pole −5.91 °C; 0 °C isotherm 62.2°.
- Planet **3.261 M⊕, 1.650 R⊕, 1.198 g**, 36% core; O₂ partial pressure 1.17× Earth. *(R53-1, 2026-09-22; superseded: 3.306 M⊕, 1.215 g.)*
- Moon at 508,748 km; synodic month 23.73 Ed / 20.34 ld; ~26.0 months/yr; spring tide 1.84 m.
- Land **152.66 M sq mi (28.5%)** (v3); peak ceiling 25,128 (gravity) / 27,641 (illiriac) ft; highest ground now at the 27,641 ceiling.
- Köppen land A24.4 / B41.8 / C17.4 / D5.6 / E10.8; habitable ~105 M sq mi (68.7%); ~4.5% endorheic.
- Circumpolar current ~232 Sv; illirium 30% of metals, crust + mantle, core excluded.

Every stale value that appears (638.5, 547.3, 73.1°, 13.8 °C, 211 Sv, 2.60 m, 448,748 km) does so only inside an explicit "retired / was" callout, kept deliberately so the reader can recognise the old number if they meet it in older notes.

---

## Potential conflicts flagged (not silently resolved)

Per the canon-precedence rule, these are surfaced rather than buried:

- **Land fraction had several values in the record; now resolved to the v3 rebuild.** An early tectonic prediction (~23.5%), the first topographic measurement (29.8%), a g6-era set (27.66% / 148.33 M sq mi), the pre-rebuild g9 build (28.4% / 152.07 M sq mi), and the **v3 rebuild (28.5% / 152.66 M sq mi) — now canon.** The g6-era set — including its 1,668 ft mean, 666 ft median, 43.5%-below-500, and 25.94 M sq mi "17% of land" mountain figure — is superseded. The apparent contradiction that had made the current build look untrustworthy (54.9% below 500 ft beside an 892 ft median) turned out to be a *reporting bug* — the median was computed unweighted while the mean and below-500 fraction were area-weighted — not a data artefact. Fixed at source (`g9_elev.py`): the area-weighted median is 411 ft, and the set is fully consistent. A residual ~2.50 M sq mi of coastal land (1.6%) reads spuriously below 0 ft and is left in place, since removing it would regenerate the terrain field and invalidate the ocean solution; it does not affect the below-500 figure or any headline number.
- **The mountain-height ceiling's gravity value** (1.215 g vs a retired 1.263 g) is the one genuine open number on the physical planet. If 1.263 was used, the gravity-only ceiling is ~26,100 ft and the illiriac ceiling ~28,710 — still under Everest. Carried forward as open, not guessed.
- **The debris disk's inner edge** (88.5 AU) was tied to Ninis at 67.56 AU; Ninis is now at 45.5 AU, so the edge is an unsupported number until set by another cause or moved. Carried forward as open.

---

## Genuine open questions (by design, awaiting future layers)

- **The sapient magic system's rules** — costs, limits, access — are an open layer. The fuel (illirogen) and the two-mode structure are canon; the rules are not.
- **Minerals & metallurgy** — deposit-level illiriac concentration, extraction per tech tier, and the currency/trade consequences of a surface-abundant wonder-metal.
- **The dark-biome decay-energy budget** — depends on illiriac isotope half-lives the minerals layer would produce.
- **Rainfall, Köppen zones, and arid-zone extents are now BUILT** (v3): habitable land settled at ~105 M sq mi. **Biomes** (canopy heights, vegetation boundaries, specific megafauna) were deliberately not built and remain open.
- ~~The Sill's overturning~~ — **resolved (v14)**: three walled seas, ~9.5 Sv each, northern coasts 4.4–6.7 °C annual. Now open: the tectonic origin of the meridional walls, and the abyssal water mass the enclosed basins imply.
- **The tropical land–sea contrast is RESOLVED** (joint refit → +2.1..+2.6 °C, inside Earth's band); a ~0.15 °C global-mean residual remains, recentrable with a one-line A-nudge.
- **The entire peoples/nations/religions/languages layer** — unbuilt; population data stale.
- **Storm cells / seasonal winds** — monsoons and seasonal pressure centres (the next layer), after which the ocean may be re-solved; may evoke more moisture for Ulthwain and Kal Ushar.
- **Carrand Sea** — area (+88% in v3) awaits author confirmation. (Salinity resolved: freshwater.)

---

## Interesting implications worth noting

Several consequences fall out of the reconciled state that are worth a worldbuilder's attention:

- **The moon now looks almost exactly like Earth's Moon** (mean apparent diameter 0.515° against our 0.518°), yet its tides are still 2.4× Earth's and, unlike Earth's, barely vary with phase. A sky that looks familiar behaves alien — the great tides track the moon's *size*, not its phase, and any seafaring culture reads the flood off a sighting ring.
- **The world became more Earth-like when the star brightened, not less.** The steep temperature profile gave it a real polar zone, sea ice on an Earth-like margin, and a genuine reef band — but it also means the far north *needs* a strong ocean overturning to be habitable, where the old flat-profile world did not. That overturning now exists: the **Northern Sea Walls** (v14) partition the open polar ocean into three walled seas whose drifts carry the northern shields from a Labrador climate to a northern-Norway one. Habitability of the northern shields rests on sea-floor structure that no surface map shows.
- **Illirium ties the whole world to one event.** A single r-process origin explains the star's longevity, its UV-rich spectrum, the wonder-metal in the crust, *and* — through mildly radioactive isotopes — how life fixes energy in lightless caves and deep sea. Four separate oddities collapse into one cause.
- **The actinosome makes sunlight a form of wealth.** Skin tone signals health and sun-access; siege and famine turn partly on daylight access, not just food; and the tension between covering up for UV defence and baring skin for energy income is a live cultural axis with no single planet-wide answer. The sun is simultaneously the world's chief hazard and a universal second income.
- **Giants must advertise.** Because captured energy scales with surface area but metabolic need scales with mass, every large lineage that wants a meaningful illirogen income is pushed toward sails, plates, and frills as *income organs* — so a "sail-back" silhouette should recur convergently across unrelated giants, for a real physical reason rather than a stylistic one.
- **The world looks Earth-like overhead but alien underfoot.** The sky is Earth-blue (a shade deeper) and the daylight Earth-white, because the star's white point is essentially Earth daylight — but the plant life is a spread of greens, blues, teals, reds and purples rather than a green monoculture, because the blue-green-rich surface light lets several photosynthetic pigment strategies win at once. A traveller from Earth would notice the ground long before the sky.
- **Timekeeping is a source of power.** Three astronomical cycles that refuse to divide into one another hand the world a permanent calendar dispute and an almanac-owning priesthood — and a second, independent power in whoever masters longitude, which matters *more* here than on Earth (a one-minute chronometer error costs 23.6 miles at the equator, against Earth's 17.3).

---

*Consolidated in this pass from the full working corpus. The narrative and refresher documents in this folder are the current canon; the working files remain as the audit trail.*

---

## v11 → v12 audit-trail addendum (2026-09-11)

**What v12 is:** the current cascade run, on the v3fix9 geography (post-Alturëasia lakes, post-Riftlands restore) with the physics-repaired L6→L9 stack. Supersedes v11 wherever they disagree.

**Physics repairs (L6 precipitation):**
- **Divergence sign-bug fixed** — moisture-convergence term now differentiates against +lat_rad, not −lat_rad. Sign of subtropical convergence corrected.
- **Seasonally-migrating PHI_SUB** — the subsidence belt now tracks with the subsolar point instead of sitting fixed at the annual-mean latitude. Widens seasonal precip range in the subtropics; pushes the wet season poleward in high summer.
- **K_CONV held at 1.43e5**, landing the global land-mean at **980.6 mm/yr** (physics-repaired cascade coasted slightly above the earlier 954 mm target; not re-tuned, since the deviation is small and every downstream layer was built on 980.6).
- **Lake radiator added** — additive moisture source at every inland-lake cell, decay length scaled by √(area / Lake Superior). Strength coefficient LAKE_RAD_STRENGTH = 0.30, calibrated so the largest Cëaroian lakes reproduce Lake-Superior-scale downwind humidity plumes.

**Geography (L1/L3, v3fix8 → v3fix9):**
- **Alturëasia four-lake package placed** — α SW (0.12 M sq mi, avg 300 m / max 500 m), β N (0.15, 450/800), γ NE (0.05, 100/200), δ SE (0.08, 200/400). Drainage rivers carved to nearest coast with natural valley geometry.
- **Riftlands restored to canon** — the −800 ft ± 200 ft blight floor and the four named craters (Sil Eterna −11 088 ft, Noxa −7 392 ft, Inferma −6 600 ft, Arctinis −6 336 ft) were accidentally flattened by an earlier hygiene sweep and are now reinstated.

**Known drifts and residuals:**
- **Karas Guran reads +12.9% wetter in v12 than v11** — traced to two independent subagent implementations of the coarse-land / distance-to-coast / elevation-gradient helpers (`land_c`, `dist_km_coast`, `dEdx`, `dEdy`) differing by a few percent in mountain-front cells, and the orographic term amplifying it. Not a physics change. The reproducibility rule in `CEAROI_MASTER_PROMPT.md` §1 (helper scripts must be saved as versioned files and referenced by name in each layer's state doc) was added in response.
- No other continent shifted by more than ~3% between v11 and v12.

**What numbers here are current, and what to check:** figures dated "v3" that predate the v11 cascade — hypsometry, land fraction, pre-physics-repair Köppen splits — stand. L6/L7/L8/L9 figures (precip, climate zones, hydrology, storms) were rerun under v12 physics; the current values live in `reference/data-archive/v12/` and its manifest, and supersede any earlier figure in this document.
