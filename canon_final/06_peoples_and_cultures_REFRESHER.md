# REFRESHER — Peoples, Cultures & Civilizations (SKELETON)

> ⚠️ **DO NOT COMMIT CHANGES WITHOUT THE AUTHOR’S CONFIRMATION.** This is locked canon; propose edits and wait for sign-off before altering.
> **v12 CANON — locked 2026-09-11.** L1–L9 stack (relief → storm cells) fully rebuilt on v3fix9 geography with the physics-repaired L6–L9 cascade. Land 152.03 M sq mi (28.37%); global land-mean precip 980.6 mm/yr; Alturëasia four-lake package placed; Riftlands restored to canon depths. For changes since the previous lock and the full v11→v12 audit trail, see the addendum at the end of this document.


Compact load-in reference. Companion narrative: `06_peoples_and_cultures_NARRATIVE.md`.
**This layer is UNBUILT.** Contents = (a) existing named lore, (b) physics/biology-forced cultural facts, (c) labelled placeholders. Invent nothing here without flagging; peoples layer builds ON this.
Sources: `CEAROI_MASTER_PROMPT.md`, `CEAROI_L2_TECTONICS.md`, `CEAROI_WORLD_REFERENCE.md`, `CEAROI_ACTINOSOME_PHOTOBIOLOGY.md`.

## Named lore (all that exists)
- **Ertu Empire** — only named polity; invaded Santhoman states; holds Riftlands Ring (controls the only ways into blighted basin).
- **Santhoman states** — target of Ertu conquest; W southern continent; source of plate name.
- **Kethara Dragonborn** — people tied to Kethara (E continent), from "Track A" lore; no detail.
- **Almanac priesthood** — implied role (not named faith) from the unsolvable calendar.
- Named terrestrial continents (v3): Lishan & Palantine (NW), Kethara (E), Karas Guran (largest), Ulthwain & Arisca (S, split along the Ridgeline), Alturëasia (driest), Kal Ushar (N-central), Ela Tarëm (far E), Sironia/Maris/Kal Torith (N shields), Polnaria (S polar ice).
- Places: **Karo Region** (within Palantine), the Riftlands (+ craters Sil Eterna/Noxa/Inferma/Arctinis, Num Ri range, Silence blight), Carrand Sea (~1.87M, freshwater) + two northern freshwater great lakes, northern shields (fur/cold frontier 51–79°N).
- Events/phenomena: Silence blight (contained by Riftlands ring), Remnant shard (impactor; Remnant Belt in sky), great aurora (mid-latitude, read-by-it bright — folklore seed).

## Physics/biology-forced cultural facts (constraints, not inventions)
- **Sun/material culture:** deep pigment baseline outside high lat (steep latitudinal gradient); clothing = sun-defence (veils/hats/long sleeves tropics→temperate); mineral pigments, oiled/lacquered surfaces, shaded architecture (deep eaves, colonnades, covered streets); fair skin only high-lat, crippled by voyage south.
- **Actinosome twist:** sun = energy income too → well-adapted populations seek controlled exposure (bared forearms, roofless courtyards); regional dress/architecture variation, NOT one planet-wide answer; **skin tone/condition = health/status signal**; eye protection always matters; sun-defence goods = major poleward→equatorward trade.
- **Calendar:** 3 non-dividing cycles (year 531.43 ld / synodic month **20.480 ld, 25.948 per year** / anomalistic tidal month ~22.852 Ed) → standing intercalation dispute + **almanac-owning priesthood/institution**.
- **Navigation:** tides distance-driven → **great tides when moon looks biggest, not full/new** → sighting-ring not phase almanac; seafarers keep BOTH moon-reckonings; lodestone compass works crisply (strong dynamo); maps are in-world age-of-sail artifacts (1 square = 200 mi).
- **Ports (7–9 ft ordinary tide):** drying harbours norm (ships take the ground); tidal docks/flash locks EARLY tech → powerful dock-building guild; tidal mills at every river mouth; tidal bores/lethal races (Drake strait = worst water); miles-wide intertidal (food + hazard, causeways/tide-roads).
- **28-h clock:** **biphasic sleep default** ("quiet watch" between two sleeps); one-block sleepers are the oddity.
- **Illirium economy:** 30% of metals = wonder-material, bronze-age minable → tools/currency/trade (flagged, unbuilt). **Great-hull class** = wealth/status (rare illiriac timber, few yards; ordinary craft unchanged). **Illirogen reserve reshapes siege/famine** (good sun access = survives short shortage better; besieged/underground/cloudy = worse).
- **Magic:** sapient reality-manipulation is canon, runs on illirogen (light access affects capacity, exhaustion = drained reserve). Rules OPEN → much of peoples layer is downstream of an unbuilt layer.

## Placeholders (to invent in peoples/nations layer)
- **[nations]** — only Ertu / Santhoman states / Kethara Dragonborn exist; "26 nations" is a referenced target; borders/govts/relations unbuilt. **Population data STALE — regenerate, don't carry forward.**
- **[religions]** — none (almanac priesthood is a role; aurora + blight are seeds).
- **[languages]** — none.
- **[detailed history]** — only Ertu conquest, Remnant fall, blight spread/containment; no timeline.
- **[magic's social role]** — waits on magic rules.
- **[economy/trade detail]** — drivers known (illiriac metals, sun-defence goods, great hulls, tidal power, fur frontier); networks/currencies unbuilt.

## Open items
1. Entire peoples/nations/religions/languages layer unbuilt (this = frame only).
2. Population data stale — regenerate.
3. Layer is downstream of the open sapient-magic layer.
4. Physics-driven cultural facts = constraints the invented cultures must satisfy.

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
