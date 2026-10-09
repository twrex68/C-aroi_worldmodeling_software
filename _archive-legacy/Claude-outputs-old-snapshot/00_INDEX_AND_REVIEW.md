# Cëaroi — Consolidated Canon: Index and Final Review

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

7. **The land-fraction / hypsometry conflict was chased down and fixed at source.** The current g9 build (152.07 M sq mi, 28.4%, mean 1,151 ft, area-weighted median 411 ft, 54.9% below 500 ft) is canon; the g6-era set (148.33 M sq mi, mean 1,668, median 666, 43.5% below 500) is retired. The "median 892 ft vs 54.9% below 500" contradiction was a reporting bug — an unweighted median printed beside area-weighted statistics — now fixed in `g9_elev.py`, with the reconciled figures verified against the saved elevation field and recorded in `working/L3_HYPSOMETRY_RECONCILED.txt`.

8. **New canon: the surface light spectrum and foliage colour.** Anas's *appearance* is Earth-white (CCT 6,706 K ≈ D65 daylight) — the "432 nm blue-violet" reading was one technical measure, not the perceived colour, and the photon peak is already green (~547 nm). The daylight *at the surface* peaks blue-green (~500–520 nm) after a narrow, Rayleigh-dominated violet trim that conserves photons, so it leaves both the UV budget and the red end intact. That blue-green-rich, red-adequate light — plus high-UV pressure toward accessory pigments and permissive illiriac chemistry — makes foliage a genuine spread of green, blue, teal, red and purple rather than Earth's uniform green. Written into the planet/system doc, the biology doc, and World Reference §1a/§3, with the star and all bulk constants unchanged (this is an atmosphere-layer decision) and explicit guards to keep the light red-adequate and UV-preserving.

The two legacy reference documents (`CEAROI_PLANETARY_REFERENCE.md`, `CEAROI_WORLD_REFERENCE.md`) and the master prompt were edited in place to match, so the audit trail is now internally consistent with this consolidation.

---

## Cross-document consistency check

The twelve documents were swept for the figures that must agree across topics. All are consistent:

- Year 616.5 Ed / 528.4 ld; day 28 h; rotation 0.855× Earth, β 0.518× Earth.
- Global mean 14.19–14.20 °C; equator 24.14 °C; pole −5.91 °C; 0 °C isotherm 62.2°.
- Planet 3.306 M⊕, 1.650 R⊕, 1.215 g, 36% core; O₂ partial pressure 1.17× Earth.
- Moon at 508,748 km; synodic month 23.73 Ed / 20.34 ld; ~26.0 months/yr; spring tide 1.84 m.
- Land 152.07 M sq mi (28.4%); peak ceiling 25,128 (gravity) / 27,641 (illiriac) ft; modelled max 22,540 ft.
- Circumpolar current ~232 Sv; illirium 30% of metals, crust + mantle, core excluded.

Every stale value that appears (638.5, 547.3, 73.1°, 13.8 °C, 211 Sv, 2.60 m, 448,748 km) does so only inside an explicit "retired / was" callout, kept deliberately so the reader can recognise the old number if they meet it in older notes.

---

## Potential conflicts flagged (not silently resolved)

Per the canon-precedence rule, these are surfaced rather than buried:

- **Land fraction had several values in the record; now resolved to the current build.** An early tectonic prediction (~23.5%), the first topographic measurement (29.8%), a g6-era set (27.66% / 148.33 M sq mi), and the current g9 build (28.4% / 152.07 M sq mi). **Canon is the current g9 build (28.4%).** The g6-era set — including its 1,668 ft mean, 666 ft median, 43.5%-below-500, and 25.94 M sq mi "17% of land" mountain figure — is superseded. The apparent contradiction that had made the current build look untrustworthy (54.9% below 500 ft beside an 892 ft median) turned out to be a *reporting bug* — the median was computed unweighted while the mean and below-500 fraction were area-weighted — not a data artefact. Fixed at source (`g9_elev.py`): the area-weighted median is 411 ft, and the set is fully consistent. A residual ~2.50 M sq mi of coastal land (1.6%) reads spuriously below 0 ft and is left in place, since removing it would regenerate the terrain field and invalidate the ocean solution; it does not affect the below-500 figure or any headline number.
- **The mountain-height ceiling's gravity value** (1.215 g vs a retired 1.263 g) is the one genuine open number on the physical planet. If 1.263 was used, the gravity-only ceiling is ~26,100 ft and the illiriac ceiling ~28,710 — still under Everest. Carried forward as open, not guessed.
- **The debris disk's inner edge** (88.5 AU) was tied to Ninis at 67.56 AU; Ninis is now at 45.5 AU, so the edge is an unsupported number until set by another cause or moved. Carried forward as open.

---

## Genuine open questions (by design, awaiting future layers)

- **The sapient magic system's rules** — costs, limits, access — are an open layer. The fuel (illirogen) and the two-mode structure are canon; the rules are not.
- **Minerals & metallurgy** — deposit-level illiriac concentration, extraction per tech tier, and the currency/trade consequences of a surface-abundant wonder-metal.
- **The dark-biome decay-energy budget** — depends on illiriac isotope half-lives the minerals layer would produce.
- **Rainfall, Köppen zones, and biomes** — which set real canopy heights, biome boundaries, arid-zone extents (habitable land expected to fall from ~120 to 90–100 M sq mi), and specific megafauna.
- **The Sill's overturning** — which sets the real temperature of the northern coasts (a Layer 8 job).
- **The tropical land–sea contrast** (+3.6 °C, just outside Earth's band) — needs a joint refit with the global-mean constant.
- **The entire peoples/nations/religions/languages layer** — unbuilt; population data stale.
- **Seasonal winds** — monsoons and seasonal pressure centres, after which the ocean may be re-solved.

---

## Interesting implications worth noting

Several consequences fall out of the reconciled state that are worth a worldbuilder's attention:

- **The moon now looks almost exactly like Earth's Moon** (mean apparent diameter 0.515° against our 0.518°), yet its tides are still 2.4× Earth's and, unlike Earth's, barely vary with phase. A sky that looks familiar behaves alien — the great tides track the moon's *size*, not its phase, and any seafaring culture reads the flood off a sighting ring.
- **The world became more Earth-like when the star brightened, not less.** The steep temperature profile gave it a real polar zone, sea ice on an Earth-like margin, and a genuine reef band — but it also means the far north now *needs* a strong ocean-overturning (like Earth's Gulf Stream) to be habitable, where the old flat-profile world did not. Habitability of the northern shields is now contingent on the Sill.
- **Illirium ties the whole world to one event.** A single r-process origin explains the star's longevity, its UV-rich spectrum, the wonder-metal in the crust, *and* — through mildly radioactive isotopes — how life fixes energy in lightless caves and deep sea. Four separate oddities collapse into one cause.
- **The actinosome makes sunlight a form of wealth.** Skin tone signals health and sun-access; siege and famine turn partly on daylight access, not just food; and the tension between covering up for UV defence and baring skin for energy income is a live cultural axis with no single planet-wide answer. The sun is simultaneously the world's chief hazard and a universal second income.
- **Giants must advertise.** Because captured energy scales with surface area but metabolic need scales with mass, every large lineage that wants a meaningful illirogen income is pushed toward sails, plates, and frills as *income organs* — so a "sail-back" silhouette should recur convergently across unrelated giants, for a real physical reason rather than a stylistic one.
- **The world looks Earth-like overhead but alien underfoot.** The sky is Earth-blue (a shade deeper) and the daylight Earth-white, because the star's white point is essentially Earth daylight — but the plant life is a spread of greens, blues, teals, reds and purples rather than a green monoculture, because the blue-green-rich surface light lets several photosynthetic pigment strategies win at once. A traveller from Earth would notice the ground long before the sky.
- **Timekeeping is a source of power.** Three astronomical cycles that refuse to divide into one another hand the world a permanent calendar dispute and an almanac-owning priesthood — and a second, independent power in whoever masters longitude, which matters *more* here than on Earth (a one-minute chronometer error costs 23.6 miles at the equator, against Earth's 17.3).

---

*Consolidated in this pass from the full working corpus. The narrative and refresher documents in this folder are the current canon; the working files remain as the audit trail.*
