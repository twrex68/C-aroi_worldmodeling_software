# Cëaroi — Oceans, Winds, Currents and Temperature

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

### How the sea and air move heat around the world

*One of six consolidated canon documents. It describes the ocean circulation, the wind belts, the tides, and the temperature bands that together set what any place on Cëaroi feels like. All of it is current: the ocean and climate were fully re-solved at the 28-hour day, the solution passes every numerical check, and the tides reflect the moon's revised orbit. The single most important thing to know up front is that the world's climate profile is close to Earth's in shape — warm tropics, cold poles, a real polar zone — because the brightened star restored Earth-equivalent sunlight. An earlier, fainter version of the star produced a flat, mild-poled world; that is retired, and you will still meet its numbers in old notes.*

---

## The engine: a slow spin on a big sphere

Two facts set the scale of everything that moves. Cëaroi turns once every 28 hours, at 0.855 times Earth's rate, and it is 1.65 times Earth's radius. Together they make the planetary vorticity gradient — the quantity that governs how ocean gyres and weather systems organise — only about half Earth's, while making every ocean basin far wider. Both push the same way: **the circulation is larger and broader than Earth's.** Storms spin up more slowly, run wider, and track straighter; a depression covers more ground and takes longer to pass. A blow that would clear in a day on Earth sits on you for two. (This is real but not extreme — an earlier 30-hour figure implied "half the Coriolis"; at 28 hours the effect is milder than that, and every figure here has been recomputed at 28.)

---

## The ocean

The circulation is solved, not sketched — a full vorticity balance over more than a million ocean cells, with each landmass carrying its own streamfunction constant so channels can actually carry net flow. It was re-solved at the 28-hour day together with a redesigned island-arc bathymetry and a form-drag brake, and it passes all nine independent numerical checks (Sverdrup consistency, mass conservation, western-boundary intensification, wind-stress realism, Ekman direction, coastal upwelling, wind power, speed distribution, and poleward heat transport).

**One circumpolar current, not two.** The polar sheets changed the hemispheres' fates. Northern land now closes every latitude circle from 50° to 78°N, so the northern circumpolar current a bare Arctic would have produced is gone; what replaces it is Earth-like — closed subpolar gyres carrying about 190 Sv, and a small polar gyre under permanent pack ice above 78°N. The south is the opposite: the channel stays open at 54–58°S, and the **Austral Circumpolar Current runs about 232 Sv** — roughly 1.5 times Earth's Antarctic Circumpolar Current — pinched at longitude 38.5° into a 939-mile strait, this world's Drake Passage. (Measured as net section flux it reads nearer 200 Sv; the ~232 figure is the streamfunction measure the model is tuned to. Note that this came out *stronger* than the old 30-hour figure of 211 Sv, not weaker as a naive rotation-scaling would predict — the bathymetry redesign overtook the rotation change.)

| Current | Where | Character |
|---|---|---|
| **Austral Circumpolar Current** | 48–58°S, unbroken | eastward, ~232 Sv, a jet at the strait |
| Northern subpolar gyres | 50–78°N | closed, ~190 Sv total, cold western limbs |
| Arctic polar gyre | above 78°N | small, under permanent pack ice |
| **Palantine Current** | 30–41°N | warm western boundary current, +3 °C |
| **Kethara Current** | 28–39°S | warm western boundary current, +2.9 °C |
| North / South Equatorial Drift | 5–25° both hemispheres | broad westward, 20–28 cm/s |
| Eastern-boundary cold currents | five major margins | cold, upwelling, equatorward |

The subtropical gyres carry roughly twice Earth's — about 120 Sv in the northern subtropics and 75 in the southern — because the vorticity gradient is only about half Earth's and the basins are wider.

**There is no equatorial countercurrent in the annual mean.** Earth has one because its rain belt sits north of the equator year-round; Cëaroi's land is nearly symmetric, so the countercurrent cancels in the annual mean and reappears seasonally in whichever hemisphere is in summer. An eastbound equatorial passage therefore opens for part of the year and closes for the rest.

**Cold coasts and warm coasts.** Between about 8° and 32°, west coasts upwell and east coasts downwell, in both hemispheres. The consequence is the thing that makes a world feel real: sea-surface temperature spans about 6 °C from one side of a basin to the other at the same latitude — coastal desert on one shore, rainforest on the other, with a reason. Five major upwelling margins carry cold water and — now that the rainfall layer has run — carry the arid coasts and the great fisheries with them. A cold tongue of equatorial upwelling runs the length of the equator, about 6 °C below the zonal mean.

Surface currents in numbers: a median of 13 cm/s, a 99th percentile of 84 cm/s, and western-boundary cores reaching 220 cm/s — 4.3 knots, decisive for a square-rigger and effectively impassable against.

**The far north is warmed by three walled seas.** A purely wind-driven ocean gets no warm water much past 55°N — modelled directly, every northern coast came out at or below its own zonal mean, between −3 and −0.4 °C, which on Earth is the Labrador coast. Wind alone cannot do it, and no amount of steering changes that: a drift like Earth's North Atlantic is the surface limb of an **overturning** cell, and an overturning needs somewhere for dense water to be trapped.

The north polar ocean, as drawn, traps nothing — it is open water three quarters of the way round every latitude circle from 52°N to 64°N, with escape routes running to 6,400 m. So the trapping is built into the **sea floor**: a ring ridge at 56°N crested about 2,000 ft down, meridional ridges climbing from it, a second ring at 75°N closing each sea off from the central polar basin, and three walled seas — **Marisian**, **Torithic**, **Sironian** — each entered over one mouth about 1,400 ft down. Each is an annulus roughly 5.5–6 million square miles between 56°N and 75°N. Beyond 75°N the central polar basin is left unwalled and cold; it has no coast on it. Nothing breaks the surface, so no coastline and no chart changes.

Each sea then works the way Earth's Nordic Seas do. Winter cooling makes dense water — partly by chilling it, and partly by **brine rejection**, the salt left behind when sea ice forms and is carried away before it can melt back. The ring traps that water below the crest so it pools instead of dispersing; when the pool tops the crest it spills as a hydraulically-controlled overflow of roughly **10.7 Sv** per sea, **32 Sv** in all; and continuity pulls an equal volume of warm surface water in over the mouth to replace it. That inflow is the drift, carrying about **1.3 petawatts** north in total, and it delivers **28–30 W/m²** to each sea.

On top of it sits a second effect that compounds: a sea kept above freezing **loses its winter ice**, and open water absorbs sunlight that white ice would have thrown away. That **ice-albedo feedback** is worth a further **13 W/m²**, and it exists only because the drift got there first.

The result is a properly temperate far north. **Sironia runs ~11.3 °C annual and ~7.4 °C in winter; Kal Torith ~10.6 and ~6.7; Maris ~9.9 and ~6.0; Lishan/Palantine's north fjord coast ~9.5 and ~5.8.** For scale, on Earth Bergen runs 7.9 °C annual and 1.5 in winter, Dublin 9.8 and 5.3, Tromsø 3.5 and −3.5. Cëaroi's northern shields sit in the **Bergen-to-Dublin band** — ice-free harbours, a long growing season, and winters that do not close the sea. They are maritime temperate, not boreal.

This supersedes the older reading of the shields as D-dominant (Sironia D65, Kal Torith D52, Maris D44). Those figures came from a wind-driven ocean with no overturning and are retired; the Köppen split for all three must be re-derived.

**A retired figure.** Older notes asked for "+10 to +15 °C above the zonal mean," borrowing the way Earth quotes Norway's anomaly. That measure does not transfer. Earth can use it because most of that latitude band — Labrador, Siberia, the North Pacific — stays cold, so the zonal mean is a cold reference. On Cëaroi all three northern seas are warmed together, the zonal mean rises with the coasts, and the anomaly cancels to under +2 °C while the coasts themselves are mild. **Northern coast temperatures are canon in absolute terms**, as given above, not as a zonal anomaly.

---

## The winds

The wind belts sit where Earth's do, broadened by the slow spin. Trade-belt easterlies run through the low latitudes, a near-calm belt sits around 31°, and the westerlies run strongest between about 35° and 50°. The descending branch of the Hadley circulation — and the desert margin it drives — terminates near 21°, which at the current **24° obliquity sits inside the tropic circle**: the arid subtropical belt falls within the tropics rather than outside them (**R51, 2026-09-22**; the terminus is set by Ω·a, the tropic by obliquity, so the two moved independently). Storms, as noted, are broader and slower than Earth's — fewer tight violent centres, more prolonged wide gales. (The wind field is still provisional pending the dedicated seasonal-winds layer, which will add monsoons and seasonal pressure centres; if those move the subtropical highs materially, the ocean will be re-solved on top.)

---

## Temperature bands

The latitude profile is close to Earth's in shape:

| 0° | 20° | 30° | 40° | 50° | 60° | 70° | 80° |
|---|---|---|---|---|---|---|---|
| 24.1 | 20.6 | 16.9 | 12.0 | 6.6 | 1.1 | −3.5 | −5.6 °C |

The equator sits at 24.1 °C, the pole at −5.9 °C, and the 0 °C annual isotherm at 62.2° — giving the planet a real polar zone with sea ice, where the retired flat profile had put the freezing line out at 73.1° with temperate polar rims. The equator-to-60° drop is about 23 °C, close to Earth's 26.

The global mean is 14.19–14.20 °C. The tropical ocean now reaches 27.9 °C, and about 17% of the ocean falls in the 23–29 °C reef band — where under the old fainter star it was 0%, and reefs were impossible. Winter sea ice reaches roughly 40–46°N and 41–48°S, a comfortably Earth-like margin against the 62.2° isotherm.

Continental interiors swing hard between day and night — 14 hours of sun then nearly 14 of dark makes afternoon convection over land violent and reliable, and nocturnal cooling brutal — while coasts, moderated by the enormous ocean, do not. Tropical land reaches 36–39 °C on the hottest days and deserts 45–49 °C, driven by dry ground, subsidence, and that long sun rather than by a warm mean. The lapse rate is steeper than Earth's (about 7.9 K/km against 6.5), so mountains get cold faster with height and snow lines sit lower than latitude alone suggests.

One feature of the current climate model is worth naming honestly. Nothing in the ocean quite reaches the 26.5 °C threshold in its warmest month, so **there are no tropical cyclones** — which is arguably the world the brightened redesign was aiming for, reefs without Earth's extremes, rather than a flaw.

The tropical land–sea contrast, which older notes flagged as running hot at +3.6 °C, was fixed by the **joint refit** the flag called for: the land–atmosphere coupling K_LAND was raised 6.0 → 7.7 and the OLR intercept A re-fit alongside it (235.4 → 232.44) to hold the global mean. The contrast now lands at **+2.1 to +2.6 °C — inside Earth's +1 to +3 band** — with the global mean at roughly 14.2 °C (the current v3-cascade build reads 14.35 °C, about 0.15 °C above the 14.20 target, a small documented residual that a one-line A-nudge would recentre if wanted). This is the temperature field the v3 precipitation, Köppen, and hydrology layers were built on.

---

## Rainfall, climate zones, and hydrology

The v3 build added the three layers that turn a temperature map into a lived-in world: where the rain falls, what climate each place therefore has, and where the water goes once it lands.

**Rainfall** is a parametric model — physically-motivated terms summed and calibrated, not a full GCM. It combines a zonal base (a wet ITCZ that migrates with the season, the dry subtropical subsidence belt on the Hadley terminus, a mid-latitude storm-track maximum, dry poles), a moisture-supply term that decays inland *along the wind vector* to give dry continental interiors, an orographic term that wets windward slopes and dries the lee, cold-upwelling suppression on the five west-coast margins, and a wind-convergence term that sharpens the ITCZ and drives monsoon onset. The global-mean land rainfall comes out at **≈960 mm/yr** (Earth ~990), the ITCZ band runs wettest, and the arid belt sits right on the ~21.3° tropic line as the wind field demands. The dry lees of the great ranges, the five Atacama-style coastal fog-deserts, and real windward/lee contrasts across the collision belts all fall out of it.

**Köppen–Geiger climate zones** are then classified from the monthly precipitation and temperature (modern scheme, 0 °C C/D boundary, twelve equal sub-year periods so the thresholds stay valid despite the ~26-month calendar). The land breaks down as:

| Group | Share of land | Character |
|---|---|---|
| **A** tropical | 24.4% | the equatorial belt and monsoon coasts |
| **B** arid | 41.8% | of which **20.5% true desert (BW)** + **21.3% semi-arid steppe (BS)** |
| **C** temperate | 17.4% | the mid-latitude and maritime lands |
| **D** continental | 5.6% | the cold interiors and the northern shields |
| **E** polar | 10.8% | Polnaria's ice cap and the high alpine |

Excluding true desert and ice, **habitable land is about 68.7% — roughly 105 million square miles.** That is a little above the ~90–100 M sq mi the earlier layers anticipated, because the arid belt, while broad, is dominated by *survivable steppe* rather than absolute desert. The arid fraction (41.8% including steppe) is close to Earth's ~33% but larger, as expected for a world with wider continents and more interior far from any coast.

**Hydrology** draws the consequences: river networks weighted by discharge (Budyko–Fu runoff over the precipitation and temperature fields), deltas and floodplains at the river mouths, and — where a basin has no outlet to the sea — a **climate-aware endorheic pass** that routes the water to an evaporative sink and marks it as a salt lake or playa. About **4.5% of the land is endorheic** (interior drainage), concentrated in the arid hearts of Alturëasia, Kal Ushar, and the southern continent. Rivers cross the mountain belts at the saddle passes the relief layer marked, not through solid rock.

Two continents were deliberately wetted in this pass. **Kal Ushar**, once the most hostile habitable continent, was given monsoon onset and maritime moisture off its coasts: mean rainfall rose from ~520 to ~760 mm/yr, its true-desert fraction fell from ~39% to ~28%, and temperate (C) country rose to ~31% — a marginal continent turned genuinely settlable along its wetter flanks. **Ulthwain** was nudged wetter as well (to ~1,000 mm/yr mean), draining toward the Libera Sea. Both changes are climate-only; no coastline moved.

**The Carrand Sea and the northern lakes** anchor the north-west continent's drainage: the Carrand basin (avg 700 m, max 1,500 m) collects the melt and rain off the surrounding ranges and drains north through a staircase of falls into the two great freshwater lakes (avg 500 m, max 1,000 m) and on to the ocean. The Carrand Sea itself is freshwater (author-confirmed), consistent with that open outlet. See the geology document for their extents.

---

## The tides

This is where Cëaroi differs from Earth most sharply in daily life, even after the moon's orbit moved out.

| | Cëaroi | Earth |
|---|---|---|
| Lunar equilibrium tide | 1.11 m | 0.36 m |
| Solar tide | 0.12 m | 0.16 m |
| Solar as a fraction of lunar | 10.8% | 46% |
| Spring range | 1.84 m — **2.4×** | 0.78 m |
| Neap range | 1.48 m — **5.1×** | 0.29 m |
| Spring ÷ neap | 1.24× | 2.70× |

The tide is large and, unusually, almost constant. The distant sun contributes so little that spring and neap differ by only about 24% here, against Earth's 170% — there is effectively **no spring–neap cycle.** What varies instead is the moon's distance across its eccentric orbit: the tide swings +20% to −16% about the mean between periapsis and apoapsis, a bigger effect than the phase cycle. So the great tides come when the moon *looks biggest*, not when it is full or new, and a harbour master predicts the flood by the moon's apparent diameter with a sighting ring, not by a phase almanac. (These are the current figures for the moon at 508,748 km; the tide is roughly 30% gentler than the closer-orbit figures older notes carry — a change of degree, not of kind.)

On an ordinary open coast, expect a range of about 1.8–2.1 m (7–9 ft), several times that in shelf seas that amplify. The practical consequences for ports and seafaring — drying harbours as the norm, tidal docks as early technology, tidal mills at every river mouth, tidal bores and lethal races through the straits — are treated in the peoples & cultures document, since they are as much cultural facts as physical ones.

---

## Open items

- **The rainfall, Köppen, and hydrology layers are DONE** (v3): generated arid zones, climate classification, and river/lake/endorheic networks now exist (see the new section above). Habitable land settled at ~105 M sq mi (68.7%), a little above the anticipated 90–100 M. **Biomes** (canopy heights, vegetation boundaries, megafauna) were deliberately *not* built — the world stops at Köppen + hydrology for now.
- **The tropical land–sea contrast is RESOLVED** — the joint K_LAND/A refit brought it inside Earth's band (+2.1 to +2.6 °C). One small residual remains: the v3-cascade global mean reads 14.35 °C, ~0.15 °C above the 14.20 target, recentrable with a one-line A-nudge if desired.
- **The next layer is storm cells** (seasonal winds / monsoons / seasonal pressure centres); it may evoke still more moisture for Ulthwain and Kal Ushar, and if the subtropical highs move materially the ocean solution can be re-run on top.
- **The overturning the sea walls enable** has been modelled (v14) and sets the temperature of the northern coasts. What remains open is the **tectonic origin of the meridional walls**, and the **abyssal water mass** the enclosed basins imply — old, poorly ventilated and oxygen-poor, with consequences for deep biology.
- **No tropical cyclones**, by the current ocean-coupling; likely intended, but flagged.

*Companion documents: planet & system (the year, seasons, and moon); peoples & cultures (seafaring and harbours). Underlying working files: `working/L5_STATE.md`, `working/l4_validation.txt`, `CEAROI_WORLD_REFERENCE.md` §4–§8.*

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
