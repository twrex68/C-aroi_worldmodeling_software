# Cëaroi — Layer 4: Ocean Currents (rev 1)

Built on the Layer 3 global bathymetry, extended to the full sphere, and solved as a real wind-driven circulation rather than drawn by eye.

**Deliverables:** `CEAROI_L4_currents.png` (8,000 × 4,000, the chart) · `CEAROI_L4_upwelling.png` · `CEAROI_L4_sst_winds.png` · `l4_validation.txt` (nine independent checks)

---

## 1. The finding that reorganises the planet

Your chart's land **stops at 47.4°N and 50.0°S.** North of 46° only 2.2% of longitudes carry any land at all, and the southern edge is the same. Combined with your Layer 2 decisions — an open Arctic, a south polar continent ringed by a seaway — that means something Earth does not have:

> **Cëaroi has two circumpolar currents, one at each pole.**

Earth has one. The Arctic is enclosed by Eurasia and North America, so the northern hemisphere has no unbroken latitude circle and no circumpolar flow; the Antarctic does, and that single asymmetry is why Earth's sea ice is wildly asymmetric — Arctic ice reaching 45°N in the Okhotsk against Antarctic ice at 60°S.

**Your drawn ice is symmetric: 39.9–46.3°N and 41.0–48.3°S.** You drew it that way intuitively. It is symmetric because the ocean configuration is symmetric. That is the second time this project has found the chart independently confirming the physics — and this one falls out of the geography you drew, not from anything I imposed.

What follows from it:

- Both poles are thermally isolated behind a fast zonal current. Neither hemisphere gets a Gulf Stream running all the way to the ice.
- There is a hard thermal wall at roughly 48–52° in both hemispheres — a polar front where surface temperature drops several degrees over a few hundred miles. Ships crossing it would notice within a day.
- There is no Cëaroin equivalent of Norway's mild coast at 60°N, or of Alaska, or of Siberia. **Nothing lives poleward of about 50° except on the ice.**
- Both polar oceans freeze hard. The region beyond 84° in the north is modelled as a permanent pack-ice lid, which is what a fully circumpolar Arctic gives you.

---

## 2. How it was solved

Not sketched. The depth-integrated transport streamfunction ψ satisfies the vorticity balance

> r ∇²ψ + β ∂ψ/∂x = curl(τ)/ρ

on the sphere, over 1.07 million ocean cells at ~40 km resolution, with **every landmass carrying its own unknown ψ constant** rather than a hard zero. That last point is the whole game: a landmass pinned to zero cannot have net flow around it, so a model that pins them all can never produce a circumpolar current. The constants are closed by summing the discrete vorticity equation over each landmass, which is the discrete form of the island rule and therefore carries the correct signs by construction rather than by my choosing them.

**Wind first.** Sea-level pressure is built as a three-cell zonal profile plus a continentality anomaly, and the surface wind is solved from the linear-drag momentum balance — geostrophic where f is large, cross-isobar where f is small. That is what puts the subtropical anticyclones over the *ocean basins* rather than in featureless bands, which is in turn what makes eastern-boundary upwelling land on the right coasts. The zonal mean is then calibrated against Earth's observed surface wind profile, scaled for this planet's denser air and weaker rotation.

**Friction is physical, not a fudge.** Linear bottom drag r = R_b/H, so it is strong over shelves and slopes and weak in the abyss. A first solve used the textbook constant-r Stommel caricature and an independent audit caught it over-damping the interior by a factor of two; the depth-dependent form fixed it.

**The one honest thumb on the scale** is an extra drag in the zonally unblocked bands. A flat-bottom barotropic model has no way to generate the topographic form stress that actually brakes a circumpolar current, and left alone it returns about 2,800 Sv — the well-known runaway of a frictional channel. The extra drag is calibrated so the transport lands where Earth's ACC scales to for this planet. That is a parameterisation, and it is the least-derived number in the layer.

---

## 3. Why this planet's gyres are bigger than Earth's

Two numbers do all the work:

| | Cëaroi | vs Earth |
|---|---|---|
| Rotation rate Ω | 5.818 × 10⁻⁵ s⁻¹ | **0.798 ×** |
| β = 2Ω cos φ / a | — | **0.484 ×** |
| Basin width | — | **1.65 ×** |
| Air density | 1.420 kg/m³ | 1.16 × |

Sverdrup transport is the wind-stress curl divided by β, integrated across the basin. β is less than half Earth's and the basins are two-thirds wider again, and both push the same way. **The subtropical gyres carry roughly twice what Earth's do** — about 110 Sv in the northern subtropics against Earth's 30–50.

The 30-hour day is the root cause. Weak Coriolis means broad, slow, massive circulation: wide western boundary currents instead of narrow fast ones, and gyres that fill their basins.

---

## 4. The current system

| Current | Where | Character |
|---|---|---|
| **Austral Circumpolar Current** | 48–66°S, unbroken | eastward, **~213 Sv** — 1.6 × Earth's ACC |
| **Boreal Circumpolar Current** | 50–82°N, unbroken | eastward, **~129 Sv** — has no Earth counterpart at all |
| **Palantine Current** | 30–41°N, lon 69–74 | warm western boundary current, **+3 °C**, ~33 cm/s poleward — the Gulf Stream of this world |
| **Kethara Current** | 28–39°S, lon 151–154 | warm western boundary current off Kethara's east coast, **+2.9 °C** |
| *(unnamed)* | 32–41°S, lon 312–318 | the third warm western boundary current, on the far-side continent's east coast, **+2.8 °C** — **awaiting a name from you** |
| **North / South Equatorial Drift** | 5–25° both hemispheres | broad westward flow, ~20–28 cm/s, the trade-wind highway |
| Eastern-boundary cold currents | five major zones, see §5 | cold, upwelling, equatorward |

**There is no equatorial countercurrent in the annual mean.** On Earth the NECC exists because the ITCZ sits north of the equator year-round, a consequence of continental asymmetry. Cëaroi's land is close to symmetric about the equator, so the annual-mean ITCZ sits on it and the countercurrent cancels out. **It appears seasonally instead, in whichever hemisphere is in summer** — which is a genuinely useful navigational fact: an eastbound equatorial passage is possible for part of the year and not for the rest.

---

## 5. The cold coasts — Layer 1's Finding 4, now answered

Layer 1 flagged that your chart treats west and east coasts identically, when at 30° they should be opposites: cold upwelling desert on the west (Atacama, Namib), humid subtropical forest on the east. Layer 4 supplies the mechanism, and the asymmetry is now measured and verified:

| Latitude band | Offshore Ekman transport, west coasts | east coasts |
|---|---|---|
| 8–32°N | **+0.91 m²/s** (upwelling) | −0.44 (downwelling) |
| 8–32°S | **+0.99 m²/s** (upwelling) | −0.60 (downwelling) |

**Five major upwelling margins**, each a cold-water coast that should read as arid at the shoreline and as a great fishery offshore:

1. **lon 165–190, 6–24°N** — the largest, −3.2 °C
2. **lon 261–297, 17–26°S** — −3.3 °C
3. **lon 238–261, 11–22°N** — −3.0 °C
4. **lon 317–341, 21–26°N** — −2.7 °C
5. **lon 7–21, 10–22°N** — the north-western continent's own west coast, −3.3 °C

Sea-surface temperature east-to-west across a basin now spans **6 °C at 20° latitude and 6 °C at 40°** — the coastal desert on one side and the rainforest on the other, at the same latitude, with a physical reason.

**Equatorial upwelling** runs the length of the equator at up to 2.5 m/day, giving a cold tongue about 6 °C below the zonal mean. Extratropical Ekman pumping runs −0.18 to +0.10 m/day, squarely in Earth's range.

---

## 6. For the sailors

The chart is drawn by age-of-sail explorers, so the currents matter as a hull feels them. Surface current here is the geostrophic flow plus the classic Ekman drift of ~2.5% of the wind speed, deflected ~30° right in the north and left in the south.

| | speed | in knots |
|---|---|---|
| Open-ocean median | 16 cm/s | **0.3 kt** |
| p90 | 44 cm/s | 0.9 kt |
| p99 | 93 cm/s | **1.8 kt** |
| Western boundary current cores | up to 221 cm/s | **4.3 kt** |
| Circumpolar current, median | 36 cm/s | 0.7 kt |

A 4-knot boundary current is a serious thing for a square-rigger — worth two or three days on a passage, and effectively impassable against. The two circumpolar currents are eastbound roads: a ship running the southern latitudes goes east easily and cannot practically come back the same way. **The great circumnavigation is one-directional**, as it was on Earth for the same reason.

---

## 7. Validation

Nine independent checks, in `l4_validation.txt`. **Eight pass; one is marginal.**

| Check | Result |
|---|---|
| Mass conservation | net meridional transport = 0.0000 Sv against 493 Sv gyres |
| Western intensification | 164× / 98× / 50×; core widths 86 / 89 / 174 km against a theoretical 92–103 km |
| Wind stress realism | trades −88 to −103 mPa, westerlies +143 mPa — Earth-like |
| Ekman transport direction | exactly −90° north, +90° south |
| Coastal upwelling asymmetry | west coasts more offshore *and* colder, both hemispheres |
| Wind power into the ocean | 18.0 TW, mid-envelope |
| Surface speed distribution | median 16.4, p99 94.7 cm/s (Earth 10–15 / 60–80) |
| Poleward heat transport | +0.42 / −0.57 PW at ±40°, peak 0.78 PW — correct sign both hemispheres |
| **Sverdrup interior balance** | **MARGINAL** — correlation 0.590, amplitude ratio 1.254 |

On the marginal one: interior transport should track the local Sverdrup prediction. It does so at r = 0.59 with amplitude within 25%, improved from 0.47 and a factor of 2.2 in the first solve. The residual is expected — the test is pointwise while the model integrates, and the numerical friction from upwinding the β term is not zero. It is not hiding an error, but it is the softest number here and I am flagging it rather than burying it.

**Poleward heat transport of 0.78 PW is the wind-driven gyre contribution only.** Earth's total ocean heat transport peaks near 1.8 PW, most of which is overturning circulation that this layer does not model. Thermohaline overturning — deep water forming in the two polar embayments of the south polar continent, and under the Arctic pack — is a Layer 8 problem.

---

## 8. What is provisional

- **The extra channel drag** (§2) is calibrated, not derived. The circumpolar transports of 213 and 129 Sv are good to perhaps ±40%.
- **The wind field is provisional.** Layer 5 will rebuild it with monsoons, seasonal pressure centres and proper continental forcing. If the subtropical highs move materially, Layer 4 should be re-run — it takes about four minutes.
- **The polar caps beyond ±51.43° are extrapolated,** not drawn. The south polar continent's coastline, the Arctic ridge and the two southern embayments are my construction, consistent with Layer 2 but not authored by you. Say the word and they can be redrawn.
- **Absolute polar sea-surface temperatures** come from Layer 0's zonal profile, not from this model. The layer supplies the *departure* from that profile; the profile itself is Layer 0's business and Layer 6's to refine.

---

## 9. Pipeline

L0 ✅ · L1 ✅ · L1b ✅ · L2 ✅ · L2b ✅ · L3 ✅ · **L4 ocean currents ✅ (this)** · L5 winds ⬜ · L6 temp+precip ⬜ · L7 Köppen ⬜ · L8 hydrology ⬜ · L9 biomes ⬜ · L10 minerals ⬜ · L11 nations ⬜

**L8 is now unblocked** — the moon is locked and the tides are recomputed. Note for that layer: spring tides run ~3.3x Earth's and neap tides ~7.7x, but the spring-neap swing is only 16% (Earth 170%), and the dominant monthly tidal cycle is the moon's DISTANCE, not its phase (43% swing at e = 0.06). See `CEAROI_PLANETARY_REFERENCE.md` rev 3 sec 4b.

---

*Constants: `CEAROI_PLANETARY_REFERENCE.md` rev 3. Bathymetry: `CEAROI_L3_TOPOGRAPHY.md` rev 6. Solver: Stommel vorticity balance with the island rule, algebraic-multigrid preconditioned, 1.07 M unknowns.*
