# REFRESHER — Oceans, Winds, Currents & Temperature

> # ⚠ THIS FILE IS PROVISIONALLY INVALID — DO NOT QUOTE ITS CLIMATE FIGURES
>
> **Marked 2026-09-22 under R52-3 (ADQ-38 proposal 1), per master prompt §3b / R47.**
>
> Every temperature, rainfall, transport, ice and Köppen figure below was solved
> on **the pre-redraw map** and, since R54-1, also on a **retired star**. Both
> inputs have changed. The figures are kept — not deleted — so the new cascade
> can be compared against them, but **none of them may be quoted, carried
> forward, or used as a fitting target** until re-derived.
>
> **Stated plainly: Cëaroi currently has no valid climate description.** It has
> topography and bathymetry; it does not yet have a climate.
>
> **The four figures that DID survive independent testing:**
>
> | figure | value | why it survives |
> |---|---|---|
> | Hadley terminus | **20.8–21.3°** | derived from Ω·a alone — re-derived 2026-09-21 and CONFIRMED |
> | Westerly maximum | **42.5°** | re-measured on the L5 wind field |
> | Northern circumpolar closure | **closed above +55°** | re-measured on the new map (canon's "50–78°N" was close) |
> | R_CHAN | **0** — there is no form-drag brake | corrected in canon at R47-6 (ADQ-37) |
>
> **Everything else in this file is held pending the re-run.** The full
> new-vs-old acceptance table arrives in one pass at the end of the cascade
> (R52-5), with an early plain-language habitability read after the ocean solve.
>
> Individual figures are deliberately **not** annotated one by one: there are
> roughly forty of them and the cascade replaces them wholesale.

---


> ⚠️ **DO NOT COMMIT CHANGES WITHOUT THE AUTHOR’S CONFIRMATION.** This is locked canon; propose edits and wait for sign-off before altering.
> **v12 CANON — locked 2026-09-11.** L1–L9 stack (relief → storm cells) fully rebuilt on v3fix9 geography with the physics-repaired L6–L9 cascade. Land 152.03 M sq mi (28.37%); global land-mean precip 980.6 mm/yr; Alturëasia four-lake package placed; Riftlands restored to canon depths. For changes since the previous lock and the full v11→v12 audit trail, see the addendum at the end of this document.


Compact load-in reference. Companion narrative: `03_oceans_winds_currents_NARRATIVE.md`.
Sources: `working/L5_STATE.md`, `working/l4_validation.txt` + `final_chain.log`, `CEAROI_WORLD_REFERENCE.md` §4–§8.
**Status: ocean + climate FULLY RE-SOLVED at 28 h; all 9 ocean checks PASS. 30-hour figures retired.**

## Engine
- Rotation 28 h = 0.855× Earth; **β = 0.518× Earth** (Ω = 6.233×10⁻⁵ s⁻¹). Basins ~65% wider.
- → larger/broader circulation; storms broader, slower, straighter; depression lingers ~2× Earth.
- Hadley terminus **20.8–21.3°** — independently re-derived from Ω·a (Held–Hou) at **20.8°**, confirming the 21.3° figure (**R51, 2026-09-22**). **At the new 24° obliquity it sits INSIDE the tropic circle rather than just poleward of it**, so the arid subtropical belt now falls clearly within the tropics. ⚠ MAP-DERIVED/obliquity-dependent downstream: the surface calm belt was re-derived at **24.6°** on the 21° wind build and **must be re-run at 24°** (ITCZ migration ±13° → ~±15°).

## Ocean (28 h solution, 9/9 checks pass)
- **Austral Circumpolar Current ~232 Sv** (streamfunction measure; ~200 Sv by section flux). Through 939-mi strait at lon 38.5° (Drake analogue). **R_CHAN = 0 — there is NO form-drag brake** (**R47/ADQ-37, author-confirmed 2026-09-22**): the v20 solve reproduced the ACC at 210 Sv with no brake at all, and the geography itself does the blocking. *Superseded, do not reuse: the calibrated R_CHAN = 1.47e-6, which belonged to the retired 30-hour build.* ⚠ **MAP-DERIVED — INVALID for current work (R47/§3b):** 232 Sv, the 939-mi strait and its 38.5° longitude were all computed on the PRE-REDRAW geography. On the new map the southern corridor constricts to ~1,480 km near **339°E**, not 38.5°E (a 2% width match at a different place), and the transport must be re-solved on bed v5 before any figure here is quoted.
- **No northern circumpolar current** — N land closes every circle 50–78°N. Replaced by closed N subpolar gyres **~190 Sv** + small arctic polar gyre (above 78°N, permanent pack ice).
- Subtropical gyres ~2× Earth: **N ~120 Sv, S ~75 Sv**.
- Warm western boundary currents: **Palantine** (30–41°N, +3 °C), **Kethara** (28–39°S, +2.9 °C).
- N/S Equatorial Drift 5–25°, broad westward, 20–28 cm/s.
- 5 eastern-boundary cold upwelling margins. Equatorial upwelling cold tongue ~6 °C below zonal mean.
- **No annual equatorial countercurrent** (symmetric land → cancels in mean, reappears seasonally in summer hemisphere).
- West coasts upwell / east downwell at 8–32° both hemispheres → ~6 °C basin cross-difference at same latitude.
- Surface speeds: median 13 cm/s, p90 32, p99 84 cm/s (1.64 kt), WBC cores 220 cm/s (**4.3 kt**).
- **The Northern Sea Walls** (ring ridges at 56°N and 75°N, crest ~2,000 ft, + meridional ridges between them) partition the open polar ocean into the **Marisian / Torithic / Sironian** seas, each an annulus of ~5.5–6 M sq mi entered over a ~1,400 ft mouth. Nothing breaks the surface. Per sea: overflow **~10.7 Sv** (**32 Sv** total, **1.3 PW**), **28–30 W/m²** drift + **13 W/m²** ice-albedo.
- Dense water is made by **cooling + brine rejection**; the effective figure is the ice *exported* before it melts (0.25 m), not the 1–2 m grown — ice that melts in place returns its own salt.
- **N coast temperatures (absolute, canon):** Sironia **11.3 °C** annual / **7.4** winter · Kal Torith **10.6 / 6.7** · Maris **9.9 / 6.0** · L/P north fjord **9.5 / 5.8**. Earth: Bergen 7.9/1.5, Dublin 9.8/5.3, Tromsø 3.5/−3.5. Cëaroi = **Bergen-to-Dublin**, maritime temperate.
- **RETIRED:** the shields as boreal D-dominant (D65/D52/D44). Pre-overturning figures; Köppen must be re-derived.
- **Available future lever:** a second overflow mouth per sea (Earth has three such channels) would add a further ~+4.6 °C. Not applied.
- **RETIRED:** "+10–15 °C above the zonal mean." With all three seas warmed there is no cold reference at that latitude and the anomaly cancels to <+2 °C. Quote absolute temperatures.

## Winds (provisional pending dedicated L5 winds)
- Trade easterlies low-lat; calm belt ~31°; westerlies strongest 35–50°. Broader/slower storms, fewer violent centres.

## Temperature bands
- Profile (annual mean, sea level): 0°=24.1 / 20°=20.6 / 30°=16.9 / 40°=12.0 / 50°=6.6 / 60°=1.1 / 70°=−3.5 / 80°=−5.6 °C.
- Equator 24.1, pole −5.9, **0 °C isotherm 62.2°**, equator-to-60° drop **23 °C**. *Retired flat profile: 20.6 equator, isotherm 73.1°, drop 16 °C.*
- Global mean **~14.2 °C** (v3-cascade build reads 14.35, ~0.15 above target — small residual, one-line A-nudge recentres). Max SST **27.9 °C**; **reef band (23–29 °C) 17.4%** of ocean (was 0%); ocean >26.5 °C only 0.03%.
- Sea ice winter max ~40–46°N / 41–48°S (Earth-like ~16–22° offset from isotherm).
- Continental interiors swing hard (14 h sun / 13.8 h dark); tropical land 36–39 °C hot days, deserts 45–49 °C. Lapse rate ~7.9 K/km (Earth 6.5) → lower snow lines.
- **Tropical land–sea contrast RESOLVED via joint refit: +2.1..+2.6 °C (inside Earth's +1..+3).** Constants now: A (OLR intercept) **232.44**; K_LAND **7.7**; NU_Y/NU_X 8.0e6/4.0e5. *(Retired: A 235.4 / K_LAND 6.0 / contrast +3.6.)*

## Rainfall / Köppen / hydrology (v3 — DONE)
- Parametric precip; **global-mean land ≈960 mm/yr**. ITCZ wettest; arid belt on 21.3°; 5 west-coast fog-deserts; orographic windward/lee.
- **Köppen land split: A 24.4 / B 41.8 (BW 20.5 desert + BS 21.3 steppe) / C 17.4 / D 5.6 / E 10.8.**
- **Habitable (excl true desert + ice) ≈68.7% = ~105 M sq mi** (a bit above the anticipated 90–100M; arid belt is mostly survivable steppe).
- Hydrology: discharge-weighted rivers (Budyko–Fu), deltas/floodplains, climate-aware endorheic routing → salt lakes/playas; **~4.5% of land endorheic** (Alturëasia, Kal Ushar, S continent hearts). Rivers cross ranges at the saddle passes.
- Wetted in v3: **Kal Ushar** (monsoon+maritime: ~520→~760 mm/yr, BW ~39→~28%, C→~31%); **Ulthwain** (~1,000 mm/yr, drains to Libera Sea). Climate-only, no coastline moved.
- Biomes deliberately NOT built (stop at Köppen+hydrology).

## Tides (rev 7, moon at 508,748 km; option A)
- Lunar equilibrium 1.11 m, solar 0.12 m (**solar 10.8% of lunar**). Spring **1.84 m (2.4× Earth)**, neap **1.48 m (5.1× Earth)**, spring÷neap 1.24×.
- **No meaningful spring–neap cycle** (sun too weak). Distance-driven: e=0.06 → +20/−16% swing across anomalistic month, > phase swing. **Great tides when moon looks biggest, not full/new** → sighting-ring navigation.
- Ordinary open coast ~1.8–2.1 m (7–9 ft). ~30% gentler than the retired 448,748 km figures (spring 2.60 m / 3.3× Earth). Qualitative picture unchanged.

## Open items
1. **Next layer: storm cells** (seasonal winds/monsoons/seasonal pressure centres); may evoke more moisture for Ulthwain + Kal Ushar; re-solve ocean if subtropical highs move.
2. ~~Sill overturning → real N-coast temperatures.~~ **DONE (v14).** Open instead: tectonic origin of the meridional walls; the enclosed-basin abyssal water mass; L6/L7 re-run on v14.
3. **No tropical cyclones** (nothing reaches 26.5 °C warmest month; L5 ocean coupling K_EX_OCN=25 vs LAM_O=8). Arguably intended (reefs without extremes).
4. Barotropic solver can't restrict flow through a strait — N strait speed (60.8 cm/s at 121.9 Sv) is a modelling choice, not derived.
5. Global-mean residual +0.15 °C (14.35 vs 14.20) — recentrable with a one-line A-nudge.
6. **Carrand Sea** freshwater (author-confirmed); area +88% in v3 (flagged for confirmation, see geology).
- *Resolved since last lock: rainfall/Köppen/hydrology built (item was #2); tropical contrast refit (was #4); habitable land settled ~105 M.*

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
