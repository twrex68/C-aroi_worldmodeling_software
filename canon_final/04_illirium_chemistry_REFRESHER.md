# REFRESHER — Illirium & Its Chemistry

> ⚠️ **DO NOT COMMIT CHANGES WITHOUT THE AUTHOR’S CONFIRMATION.** This is locked canon; propose edits and wait for sign-off before altering.
> **v12 CANON — locked 2026-09-11.** L1–L9 stack (relief → storm cells) fully rebuilt on v3fix9 geography with the physics-repaired L6–L9 cascade. Land 152.03 M sq mi (28.37%); global land-mean precip 980.6 mm/yr; Alturëasia four-lake package placed; Riftlands restored to canon depths. For changes since the previous lock and the full v11→v12 audit trail, see the addendum at the end of this document.


Compact load-in reference. Companion narrative: `04_illirium_chemistry_NARRATIVE.md`.
Sources: `CEAROI_WORLD_REFERENCE.md` §3, `CEAROI_PLANETARY_REFERENCE.md` §1a, `CEAROI_ACTINOSOME_PHOTOBIOLOGY.md`.

## What it is
- **Illiriac isotope compounds** — neutron-rich sibling isotopes mixed into ordinary metals, with material/chemical behaviour beyond terrestrial counterparts. NOT a single element or a standalone ore.

## Origin (r-process)
- Anas formed from gas enriched by a nearby **r-process event** (neutron-star merger / rare supernova). One cause of THREE things: (a) heavy-element abundance → illiriac at 30% of crustal+mantle metals; (b) modified opacity → +25–30% stellar lifetime; (c) exotic formation chemistry.
- r-process → radioactive nuclides → some illiriac isotopes **mildly radioactive** (geological timescales) → dark-biome energy pathway (see biology doc).

## Abundance & distribution (author's ruling)
- **30% of the planet's total metals.**
- Distributed through **crust AND mantle** (NOT "almost exclusively crustal" — that framing is retired), following each metal's normal partitioning: siderophile→iron deposits, chalcophile→sulfide ores, lithophile→silicate/crustal minerals.
- **Core is the one excluded reservoir.** Illiriac chemistry **resists core-partitioning even for siderophile metals** — this is load-bearing, distinctive chemistry, and the reason the core stays illirium-free at any dig depth.
- **Nothing truly unreachable.** Crustal illirium common/rich where crust exposed/shallow. Mantle illirium reaches minable depth only via exhumation: ophiolites, kimberlite-style pipes, eroded ancient shields.
- **Mining tech ladder:** bronze-age shallow crustal outcrops/placers → deeper crustal (vein/stratiform/porphyry) with later tech → exhumed-mantle deposits (top tier) reachable only at ~50 yr beyond current real-world tech. Ceiling = design choice, not physical limit.
- **Does NOT change 36% core mass fraction** (that's iron/nickel mass; illirium is a fraction OF metals, not an addition). Illirium-poor vs illirium-average core → same dynamo.

## Effect on rock
- **Peak ceiling ×1.10:** gravity-only 25,128 ft → illiriac **27,641 ft** (both under Everest 29,032). Highest ground now at the 27,641 ceiling (a few summits placed there in v3; was 22,540 modelled). (Open: gravity 1.215 vs retired 1.263 — see geology doc.)
- **Landscape texture:** stronger/weathering-resistant rock → steeper slopes, taller cliffs, standing canyon walls, sharper fjords/glacial troughs. World reads **more angular/freshly-cut** than Earth of same age. No elevation figure changes beyond the ceiling.

## Effect on materials
- Strength/lightness/flexibility/resilience beyond terrestrial.
- **Great-hull class:** illiriac timber from height-adapted trees → longer keels, taller masts than any Earth age-of-sail hull. RARE/expensive (rare timber stands + few skilled yards); ordinary craft unchanged; story-bearing not fleet.
- **Structural/siege engineering** changed — flagged, unbuilt.
- Currency/trade implication of a surface-abundant wonder-metal — flagged, unbuilt (minerals layer).

## Link to biology (see biology doc)
- Illiriac biochem = **permissive** factor: removes terrestrial ceilings (size/strength/healing/senses) where ecological pressure exists; does nothing where it doesn't.
- **Actinosome** organelle (illiriac chemistry) fixes UV → **illirogen** (storable energy molecule) → fuels both modes of "magic." One origin under rock, materials, and life.

## Open items
1. Minerals/metallurgy layer unbuilt (deposit-level concentration, extraction per tier, currency/trade effects).
2. Radioactive-decay fraction unquantified (needs isotope half-lives/abundances) → dark-biome budget unresolved.
3. Structural/siege engineering unbuilt.
4. Great-hull speed advantage uncomputed (needs a specific hull).
5. Names: "illirium/illiriac" stable; "actinosome/illirogen" working suggestions.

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
