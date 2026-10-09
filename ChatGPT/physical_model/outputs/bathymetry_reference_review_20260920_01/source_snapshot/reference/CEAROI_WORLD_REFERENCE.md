# Cëaroi — The Physical World

> 📚 **AUDIT TRAIL / REFERENCE ONLY.** The current go-forward canon is in `canon_final/`. This document is kept as the detailed derivation record behind it; where the two differ, `canon_final` governs — do not treat a figure here as current without re-checking it there.


> **REVISION NOTE — the star was brightened and the seas warmed.**
> Anas went F7.4V → **F3V** (2.310 L☉, 6,706 K) at the unchanged 1.52 AU orbit, restoring
> **1.000 × Earth insolation** and letting the greenhouse fall from 2.187 to **1.658** — Earth's own
> value. Global mean **14.20 °C**, tropical ocean now reaching **27.9 °C** with **17.4% of the ocean
> in the 23–29 °C reef band** (previously 0%). The 0 °C isotherm moved 73.1° → **62.2°**, so the
> planet gained a real polar zone with sea ice, and the polar continent rims are no longer temperate.
> A second, independent fix gave the planet **continental shelves** it had never had: ocean shallower
> than 200 m went from 0.31 to **63.75 M sq mi**, six times Earth's. Full numbers in
> `CEAROI_PLANETARY_REFERENCE.md` §1–§2 and `working/CEAROI_CALIBRATION.md`.


*A working reference: what the planet is, how it differs from Earth, and what those differences do to the things that live on it and the ships that cross it.*

**Status.** Topography, bathymetry and ocean circulation are modelled and validated. Winds are provisional pending Layer 5. Rainfall, Köppen zones, biomes and minerals are not yet generated — the flora and fauna section below is therefore reasoning from the physics, not from a finished climate map, and will be revised when Layers 6 and 7 land.

**Figures:** `CEAROI_G6_topography.png` · `CEAROI_G6_currents.png` · `CEAROI_G6_winds.png` · `CEAROI_G6_climate.png` · `CEAROI_G6_polar.png` — plus the interactive globe.

---

## 1. The planet at a glance

| | Cëaroi | Earth | |
|---|---|---|---|
| Radius | **1.650 R⊕** = 6,532 mi | 3,959 mi | 1.65 × |
| Circumference | **41,042 mi** | 24,901 mi | 1.65 × |
| Surface area | **536.2 M sq mi** | 197.0 M | 2.72 × |
| Mass | 3.306 M⊕ | — | |
| Surface gravity | **1.215 g** | 1.000 | |
| Core mass fraction | 36% | 32% | stronger dynamo |
| Day | **28 Earth hours** | 24 | 1.17 × |
| Year | **616.5 Earth days = 528.4 local days** | 365.25 | 1.69 × |
| Axial tilt | 21° | 23.44° | tropics 0–21° |
| Air pressure | 1.15 atm | 1.000 | |
| Air density | **1.420 kg/m³** | 1.225 | 1.16 × |
| Oxygen partial pressure | **0.2444 atm** | 0.2095 | **1.17 ×** |
| Global mean temperature | **14.20 °C** | 15.0 | 0.7 °C cooler |
| Insolation | 1.000 × Earth | 1.000 | a brighter star, further away |
| Land | **152.07 M sq mi (28.4%)** | 57.5 M (29%) | 2.64 × the area |
| Highest sustainable peak | **27,641 ft** (illiriac ×1.10; gravity-only 25,128) | 29,032 (Everest) | lower, correctly |
| Abyssal plain | −21,000 ft | −19,700 | |
| Moon | 3.21 lunar masses at **508,748 km** | 1.0 at 384,400 | |
| Month | **23.73 Earth days = 20.34 local days** | 29.53 | **~26.0 months/year** |
| Tides | **2.4 × Earth's springs** | — | see §7 |

**The three numbers that do most of the work.** Everything distinctive about this planet traces back to a slow spin, a bigger body, and a fainter sun:

1. **The 28-hour day** puts Cëaroi's rotation rate at **0.855 × Earth's** (f at 45° is 8.815×10⁻⁵) — slow enough that weather systems and ocean gyres still come out broad and unhurried, but less extremely so than a 30-hour day would have made them. Daylight at the equator runs 14.17 hours, then 13.8 of dark.
2. **The 1.65 × radius** makes β (the planetary vorticity gradient) only **0.518 × Earth's** while making every ocean basin 65% wider. Both push the same way: the ocean circulation is far larger than Earth's.
3. **1.000 × Earth's sunlight on the brightened F3V star** gives a latitude profile close to Earth's in shape. The equator-to-60° drop is **23 °C** where Earth's is 26 — warm tropics (equator 24.1 °C) and genuinely cold poles (−5.9 °C), with a real polar zone and sea ice. (This is the current, steep profile; an earlier flat-profile regime under the fainter star, since retired, had only a 16 °C drop and mild polar rims.)

---


## 1a. The white sun

**Anas is not a yellow sun, and everyone who lives under it knows a different sky than we do.**

At 6,706 K against Sol's 5,772, Anas is a genuinely *white* star. Quoting its "peak" is a trap: the
per-wavelength energy peak is at **432 nm** (deep blue, where the Sun's is ~500 nm), but the
per-wavelength *photon* peak — the quantity photosynthesis actually cares about — sits at **~547 nm,
in the green**, and the star's perceived white point is a correlated colour temperature of 6,706 K,
which is almost exactly Earth's own noon daylight (the D65 standard is 6,504 K). **To the naked eye
Anas's daylight is Earth-white, a shade cooler**, not violet — the "432 nm" figure describes one
technical way of measuring the spectrum, not what a person sees.

**Stellar spectrum vs. surface spectrum.** What reaches the ground is not the raw stellar spectrum.
The atmosphere is denser than Earth's and lit by a bluer source, so Rayleigh scattering (which goes
as the inverse fourth power of wavelength) strips the deepest violet out of the direct beam and
throws it into the sky. The result is that **the daylight spectrum at the surface peaks blue-green,
around 500–520 nm**, while the sky reads a deep, slightly stronger blue than Earth's. This is
Rayleigh scattering alone — no absorbing haze is invoked: scattering merely *redistributes* the
short-wavelength light into the sky rather than destroying it, so it conserves photons, does
**not** touch the surface UV budget below (the 2×/2.3× UV-A/UV-B stands), and leaves the red end
intact — both of which matter, the UV for the
biology and the red for the range of plant pigments (see §3 and `CEAROI_ACTINOSOME_PHOTOBIOLOGY.md`).

So, what a person actually sees:

- **Daylight is Earth-white, a shade cooler** — close to a bright overcast noon. Warm colours read a
  touch duller outdoors than on Earth, blues and greens a touch stronger, but the difference is minor.
- **The sky is a deeper blue**, for the Rayleigh reasons above — a clear zenith is closer to the blue
  you would see from a mountaintop on Earth than from a beach.
- **Shadows are crisper and bluer at their edges**, because more of the sky-light filling them comes
  from the short end.
- **Plant life is not uniformly green** — the blue-green-peaked, red-adequate surface spectrum
  supports several photosynthetic pigment strategies at once, so foliage spans green, blue, teal,
  red and purple (see §3). This is the single most visible everyday difference from an Earth landscape.
- **The sun looks small.** Anas subtends **0.395°** against our Sun's 0.533°, because it sits at
  1.52 AU. It is brighter, whiter, and visibly a smaller disc. An eclipse by Cëaroi's oversized moon
  is a wildly generous totality.

**And it burns.** At the same total flux, Anas delivers **twice the UV-A and 2.3× the UV-B** of the
Sun. This is the single most consequential difference for anything alive on land:

- **Unprotected pale skin burns in a fraction of the time it would on Earth.** Deep pigmentation is
  not a regional adaptation here, it is a baseline requirement outside the high latitudes, and the
  latitudinal gradient in skin tone is far steeper than Earth's.
- **Clothing is a sun-defence before it is anything else.** Expect veils, broad hats, long sleeves
  and covered forearms as universal working dress from the tropics well into the temperate belt —
  not modesty, not fashion, just survival. Fair-skinned peoples exist only at high latitude and are
  visibly crippled by a summer voyage south.
- **Dyes, timbers, canvas and paint degrade fast.** Sails and awnings have short lives; bright
  pigments fade in a season on an exposed wall. A culture here has strong incentives toward mineral
  pigments, oiled and lacquered surfaces, and shaded architecture — deep eaves, colonnades, covered
  streets.
- **This is where illiriac biochemistry earns its keep on land.** UV screening is exactly the sort of
  pressure §3's permissive factor answers: expect pigments, cuticles and eye tissues with
  performance no Earth organism achieves, and expect plants to be doing it too. The megafauna
  ceiling and the UV load are not unrelated — a large, long-lived animal accumulates far more
  lifetime UV damage than a small short-lived one, so anything titanic here *must* have solved this.

**That answer now has a name: the actinosome (§3, full treatment in `CEAROI_ACTINOSOME_PHOTOBIOLOGY.md`).**
It does not replace anything above — it explains why the pressure produces a *benefit* rather than
just a defence, and it sharpens where the danger still lives:
  - Actinosome density and deep pigment are complementary, not substitutes — a population with both
    dense pigment and a dense actinosome layer gets safe, even income-generating, all-day sun; a
    population with neither (the fair-skinned high-latitude traveller above) gets none of the
    protection and none of the income, and burns exactly as fast as stated.
  - **Eyes are the one tissue that stays a straightforward hazard.** A structure that has to remain
    optically clear cannot also carry a light-absorbing organelle, so "eye tissues with performance
    no Earth organism achieves" means screening and repair chemistry, not actinosome coverage —
    veils, brims and eye-shades stay load-bearing gear even for a population whose skin has nothing
    left to fear from the sun.
  - Extreme flux can still outrun capture throughput even in a well-adapted population, so peak
    equatorial noon, high altitude, and high-albedo terrain keep a residual burn risk at the true
    extremes — this is a matter of degree, not a reopened question.

**Anas also spins in nine hours.** F-type stars sit above the Kraft break and never magnetically
brake, so Anas keeps its birth rotation at about 150 km/s at the equator — where the Sun manages 2.
It is measurably **oblate, by about 3%**, and gravity-darkened: its poles run **278 K hotter** than
its equator, so its apparent brightness and colour depend slightly on which way it is tilted to you.
No age-of-sail instrument will resolve that flattening, but a sufficiently advanced observer would,
and it is a real physical fact about the star rather than an ornament.

The same rapid rotation drives a stronger magnetic dynamo than the Sun's: expect **more frequent and
more violent flares**, a harder stellar wind, and **aurorae that reach far lower latitudes and far
greater brightness** than Earth's. A great aurora here is not a polar curiosity. It is a
mid-latitude event, bright enough to read by, and frightening.


## 2. Topography

**152.07 M sq mi of land — 2.64× Earth's — on a planet that is only slightly more oceanic in proportion.** The extra area is the story: this world has room for civilisations that never hear of one another. *(These are the current g9 build's area-weighted figures; earlier notes carrying 148.33 M sq mi, a 1,668 ft mean and a 666 ft median are the g6-era set and are superseded — see the reconciliation note below.)*

| | |
|---|---|
| Land mean elevation | 1,151 ft |
| Land median | 411 ft |
| Land p25 / p75 / p99 | 104 / 1,268 / 8,690 ft |
| Below 500 ft | 54.9% (Earth 50–60%) |
| Above 10,000 ft | 0.35% |
| Highest ground modelled | 22,540 ft (build achieved 22,553) |
| Ocean mean depth | −11,807 ft (Earth −12,100) |
| Deepest trench | −31,190 ft |
| Mountain belts | 25.94 M sq mi drawn footprint (17% of land); 3.64 M sq mi steep-crest core |

**By region:**

| Region | Land | Mean elevation | Highest bedrock/landmark |
|---|---|---|---|
| Equatorial belt (within 51.43°) | 129.46 M sq mi | 742 ft | 22,540 ft |
| North polar cap | 7.34 M sq mi | 1,008 ft | 12,943 ft |
| South polar cap | 15.27 M sq mi | 4,687 ft | 11,481 ft (ice-dome crest) |

**Reconciliation note (hypsometry).** The land-fraction and hypsometry figures moved through several stages. The current, canonical set is the g9 build above: 152.07 M sq mi (28.4%), mean 1,151 ft, area-weighted median 411 ft, 54.9% below 500 ft. Earlier documents carried a g6-era set (148.33 M sq mi, mean 1,668, median 666, 43.5% below 500, and a 25.94 M sq mi "17% of land" mountain figure from the broad g6 detector mask); those are superseded. A reporting bug in the build once printed an *unweighted* median (892 ft) alongside the *area-weighted* below-500 figure (54.9%), which looked like a contradiction — it was only a weighting mismatch, now fixed at source, and the consistent area-weighted median is 411 ft. A residual ~2.50 M sq mi of coastal land reads spuriously below 0 ft (a 0.7-pixel blur mixing shore cells with the sea); it is 1.6% of land, does not move the below-500 figure, and is left rather than re-run because fixing it regenerates the whole terrain field and the ocean solution built on it.

The south cap's mean elevation is over four times the north cap's not because its rock stands higher — its own highest point is the lowest of the three regions — but because the south cap is almost entirely ice sheet, and the surface being averaged is the dome, not the bedrock beneath it. A dome that crests a few thousand feet above its own base and covers nearly the whole cap pulls the mean well above anywhere the ice hasn't buried.

**The vertical scale is compressed at the top and stretched at the bottom.** A 1.215 g planet cannot hold up an Earth-normal Everest: rock fails under its own weight sooner, and gravity alone caps a sustainable peak at 25,128 ft. Illiriac minerals push that back: illiriac rock is stronger and more weathering-resistant than Earth's, and that buys peaks about **1.10× higher** — 25,128 × 1.10 = **27,641 ft** — still short of Earth's 29,032 ft Everest, so Cëaroi's mountains remain modestly lower than Earth's despite the planet being far larger, just by a smaller margin than gravity alone would have left. The modelled maximum is **22,540 ft** against that 27,641 ft ceiling — **5,101 ft of headroom**, no conflict. (The 21,222 ft figure once cited here was the modelled maximum before the polar rebuild; it is superseded.) None of the drawn topography needs rebuilding. Meanwhile the ocean basins are deeper and the abyssal plain sits lower. The result is a world whose mountains are a little more modest than Earth's and whose seas are a little more profound.

**Illiriac rock also changes the world's texture, not just its height.** Stronger, more weathering-resistant rock holds steeper slopes for longer before they fail, lets cliffs and escarpments keep vertical faces at greater heights than an Earth-age landscape could sustain, keeps canyon walls standing rather than slumping into talus, and leaves glacial troughs and fjords with sharper, less-rounded profiles long after the ice retreats. Cëaroi should read as more angular and more freshly-cut than an Earth landscape of the same age — a look-and-feel consequence of the rock, not a change to any elevation figure above. See §3 for the full illiriac canon.

**Slopes are steeper than the numbers suggest.** A degree of latitude is 114.01 mi here against Earth's 69.05 — but that is a *horizontal* stretch, and the vertical scale did not stretch with it. Ranges rise the same few thousand feet over a wider run, so at map scale the world looks gentler than Earth; walk it and the local gradients are ordinary, because the fractal detail lives well below the grid.

**The features that matter:**

- **The Riftlands** — a sunken basin below sea level with a rim scarp, ringed by mountains, holding the four canon craters. The mountain ring is why the blight is bounded rather than spreading.
- **The Carrand Sea** — 1.5 M sq mi of fresh water in an uplifted basin between colliding **Lishan** (west) and **Palantine** (east), draining north to the ocean through a staircase of miles-wide falls, balanced by rain off the surrounding ranges and glacial melt.
- **The southern ice sheet** — 15.25 M sq mi, a dome cresting at 11,481 ft. Twice Antarctica's area. It sits inside its circumpolar current and is going nowhere.
- **The northern shields** — three separate glaciated landmasses between 51° and 79°N, drawn with their own ranges. They are new to the model and they change the whole northern hemisphere (see §4).
- **The Sill** — a submarine ridge across the mouth of the northern sea, crest about 1,400 ft below the surface. Invisible on any chart. See §4.
- **Passes** — 2.2% of all land is high pass country: saddles standing well above the ground on either side, the only ways through the belts.

---

## 3. Illiriac — what the planet is made of

Cëaroi's materials do not run on Earth chemistry. **Illiriac isotope compounds** — present at real, quantified abundance, not just a plot device — give Cëaroin rock and biochemistry strength, lightness, flexibility and resilience beyond terrestrial equivalents. This section is the author's ruling; the physics elsewhere in this document is what illiriac is competing against, not what produces it.

### How much there is

Illiriac isotopes are **30% of the planet's total metals**, and — this is the author's ruling, superseding an earlier draft of this section — they are distributed through **both the crust and the mantle**, following the same broad geochemical partitioning as their ordinary-isotope counterparts (a siderophile metal's illiriac isotope still travels with iron-loving deposits, a chalcophile metal's with sulfide ores, a lithophile metal's with silicate/crustal minerals — illiriac is not a separate ore in its own right, it is the neutron-rich sibling isotope mixed into each ordinary metal's own deposits, at whatever fraction the planet's bulk 30% figure implies for that metal group). **The core is the one reservoir illiriac does not reach.** Three things follow:

- **Illiriac chemistry must resist core-partitioning even where its ordinary-isotope sibling does not.** A genuinely siderophile metal sinks to the core during differentiation on Earth-normal chemistry; illiriac isotopes of that same metal staying in the crust and mantle instead is itself a distinctive, load-bearing piece of illiriac chemistry, not an incidental detail — it is *why* the core stays the one place illiriac cannot be found, no matter how deep a future civilisation can eventually dig.
- **Nothing is in a truly unreachable location.** Crustal illiriac is common and rich wherever the crust is exposed or shallowly mined, exactly as before. Mantle illiriac is real but reaches the surface (or shallow, minable depth) only where geology has already done the work of bringing mantle material up — ophiolite belts, kimberlite-style pipes carrying mantle xenoliths, and deeply eroded ancient shield terrain exposing lower-crustal/uppermost-mantle rock. No illiriac deposit needs literal in-situ deep-mantle mining, which no tech level on this world's timeline could plausibly do.
- **This gives mining a real tech ladder rather than a flat resource.** Shallow crustal outcrops and alluvial placers are minable from the **bronze age** onward — the "common and rich wherever the crust is exposed" framing stands unchanged at this tier. Progressively deeper and more dispersed crustal ore (following each metal's normal vein, stratiform, or porphyry hosting) opens up through later tech. The exhumed-mantle deposits — ophiolites, kimberlite-style pipes, ancient shield cores — are the top tier, reachable only with deep hard-rock mining and ore-processing tech at the advanced end of the stated range, up to roughly **50 years beyond current real-world technology**. That ceiling is a design choice for how far this world's civilisations get, not a physical limit — the deposits themselves are already there, waiting on tech to catch up, which gives a long, satisfying exploration/extraction arc from a bronze-age placer claim to a near-future deep mantle-xenolith mine.
- **It implies the core is correspondingly depleted in illiriac**, relative to a hypothetical illiriac-average core. This does not touch the **36% core mass fraction** already established (§1) — that figure is the iron-and-nickel mass of the core as a whole, and illiriac is a fraction *of* the planet's metals, not an addition to them. A 36%-core, illiriac-poor-core planet and a 36%-core, illiriac-average-core planet have the same dynamo; only the crust and mantle look different from an illiriac-average world, not the core.

### What it does to rock

**Where illirium comes from, now that the star has changed.** Anas is a metal-rich F3V that most
likely formed from gas enriched by a nearby r-process event — a neutron-star merger or a rare
supernova. That single origin accounts for three things at once: the anomalous heavy-element
abundance that puts illiriac isotopes in a planetary crust at 30% of total metals, the modified
stellar opacity that lengthens Anas's life by 25–30% beyond the naive figure (see
`CEAROI_PLANETARY_REFERENCE.md` §1a), and a formation environment exotic enough to justify chemistry
Earth does not have. Illirium stops being an assumption and becomes a consequence.

Illiriac minerals make rock **stronger and more resistant to weathering** than Earth's, and that strength buys height: illiriac compounds allow peaks about **1.10× higher** than gravity and spin alone would permit. Gravity alone caps a sustainable peak at 25,128 ft (§2); illiriac raises that ceiling to **27,641 ft** — still short of Earth's 29,032 ft Everest, so Cëaroi's mountains stay modestly lower than Earth's despite a far larger planet, but by a smaller margin than gravity alone would have left. See §2 for the full peak-height treatment: the modelled maximum is 22,540 ft, 5,101 ft inside the ceiling.

The weathering resistance is a look, not just a height. Stronger rock holds steeper slope angles for longer before failing, keeps cliffs and escarpments standing with vertical faces at greater heights than an Earth-age landscape would sustain, leaves canyon walls standing rather than slumping into talus, and keeps glacial troughs and fjords sharper and less rounded deep into their post-glacial history. Cëaroi should look more angular and more freshly-cut than an Earth landscape of the same age — not because it is younger, but because its rock does not give up its edges as readily. See §2.

### What it does to biology — the general principle

The author's framing, stated plainly because it is easy to over- or under-read: illiriac biochemistry "is often an agent that would allow evolution's arms race to go nuts given the right ecological, geographic, and evolutionary pressure factors," and it "can also lead to the development of species traits and abilities otherwise deemed magical, or only possible through advanced technology."

This is a **permissive** factor, not a deterministic one, and the distinction governs every downstream use of it. Illiriac biochemistry removes ceilings that terrestrial chemistry imposes — on size, strength, healing, sensory range, whatever the pressure calls for. It does not, by itself, produce anything. Where ecological or evolutionary pressure exists — an arms race between predator and prey, an empty niche, a harsh selective filter — illiriac biology can go somewhere Earth's could not. Where that pressure does not exist, nothing happens: an illiriac world with mild, unpressured ecosystems looks unremarkable. Every specific extraordinary trait in a biome needs its pressure identified before it is licensed, not assumed from the material alone.

**The concrete substrate: the actinosome.** §1a's UV pressure now has a named biological answer. Early in Cëaroi's evolutionary history, an illiriac-based organelle — working name **actinosome** — evolved that fixes incident UV-A/B directly into a storable, transportable energy molecule (working name **illirogen**), present in some form across every kingdom, single-origin, running alongside each kingdom's normal metabolism rather than replacing it. It is the concrete metabolic substrate underneath the unconscious bio-illiriac loop described just below, and it is the fuel tank the sapient ability draws on too — a caster runs on the same illirogen economy everything else in this document runs on, deprived of light for long enough. Full mechanism, energy budget, kingdom-by-kingdom variation, the dark-biome pathway, and the reconciliation with §1a's UV-danger framing are in `CEAROI_ACTINOSOME_PHOTOBIOLOGY.md`.

**Foliage is not uniformly green.** The actinosome runs on UV; ordinary photosynthesis still runs on visible light, and the visible light at the surface is different from Earth's in a way that matters for pigment colour. A plant's colour is what it *reflects* — what it does not absorb — and the surface spectrum here (blue-green-peaked around 500–520 nm, with strong blue, abundant green, and still-adequate red — see §1a) supplies enough photons across the whole visible band that several pigment strategies pay off at once, rather than the single chlorophyll strategy that makes Earth's land monotonously green:

- **Green foliage** — chlorophyll-dominant, absorbing blue and red and reflecting green. Earth's strategy, still viable here because both blue and red are well-supplied.
- **Red and purple foliage** — dominated by green-absorbing accessory pigments (phycobilin-analogues, peaking ~500–560 nm) that reflect the red and blue flanks; viable here because the surface spectrum is green-rich, where on Earth the green-harvesting strategy mostly stays underwater.
- **Blue and teal foliage** — pigments absorbing red and part of the green, reflecting the short end; viable because red stays adequate for them to absorb.
- **Every mix between**, since real tissue layers several pigments — so the expected land palette is a genuine spread of greens, blues, teals, reds and purples, not a green monoculture.

Two things make this an illiriac-world outcome rather than an Earth one: the blue-green-rich, red-adequate light itself, and the fact that the high-UV environment already pushes plants toward a thick layer of protective accessory pigments that double as light-harvesters — a pressure §3's permissive factor answers with a pigment chemistry more elaborate than Earth's. The one balance to keep: the surface spectrum must stay *red-adequate* (§1a's violet trim is deliberately narrow for exactly this reason), because it is red that the blue- and teal-reflecting plants depend on absorbing — starve the red and the non-green palette collapses.

### Trees and forests

Maximum tree height is **1.5× Earth's** — a genuine ceiling, not an average. Earth's tallest trees reach about 380 ft, so Cëaroi's illiriac ceiling is roughly **570 ft**, with correspondingly thick trunks. It is reached only by species that heavily adapt illiriac biology for height, in biomes that support it — it is not a universal canopy height, and this document does not state one. Canopy height and forest density have to be derived per biome once Layers 6 and 7 deliver rainfall and Köppen zones; §6 below records what a purely gravity-driven, non-illiriac baseline looks like (107 m / ~351 ft, stouter and squatter than Earth's), and any given forest's true height sits somewhere between that baseline and the 570 ft ceiling, depending on species and pressure.

The 570 ft figure is doubly remarkable given where it happens: Cëaroi pulls **1.215 g**. Higher gravity makes lifting water *harder*, not easier — the hydraulic column a tree sustains against gravity is one of the terrestrial ceiling's two constraints, the other being trunk buckling under the tree's own bending moment. An illiriac tree reaching 570 ft here is beating both the hydraulic limit and the buckling limit at once, against a gravity that makes each one worse than it is on Earth.

### Megafauna

For animals, illiriac biology "allows biology to push the bounds of what's possible in a given biome and ecology": the author's list is larger size and agility, greater strength and durability, longer age and more resilient health, and greater speed and mass in flying creatures.

Cëaroi already has two physical factors that independently favour large, active animals and large fliers, established elsewhere in this document: **oxygen partial pressure at 1.17× Earth's**, and **air density at 1.16× Earth's** (§1). Both push the same direction illiriac biology pushes — bigger, more metabolically active animals and more capable fliers — before illiriac is even invoked. Illiriac then removes the ceilings that would otherwise cap what that oxygen and air density can support: the gravity-driven land-animal mass ceiling recorded in §6 below (roughly ×0.56 Earth's largest) is the non-illiriac baseline, and it is exactly the kind of terrestrial-chemistry limit illiriac is licensed to exceed where the ecology calls for it.

**Specific creature sizes and abilities are an authorial choice, not a derived limit.** This section establishes that illiriac permits titanic, fast, durable, long-lived megafauna; it does not compute how big any particular species gets. That is a per-biome, per-species decision for the future biomes and megafauna layer, made against real ecological pressure, not against a physics ceiling.

### The two modes of the seemingly-magical

Illiriac produces abilities that look magical through two distinct mechanisms — two different mechanisms, not one ability on a sliding scale, and the distinction should be kept sharp wherever illiriac biology comes up:

- **Non-sapient creatures.** An ability that looks magical in a non-sapient animal is "a function of an unconscious bio-illiriac loop that allows for it" — a biological system operating automatically, the way electroreception or bioluminescence operate on Earth, just with a wider envelope of what "automatically" can produce.
- **Sapient creatures.** Sapient species have a "broad based ability to use illiriac biochemistry to manipulate reality at will," to a **much greater extent** than the unconscious animal loop reaches. This is deliberate and willed, and categorically broader than anything a non-sapient bio-illiriac loop does — not the same mechanism turned up, a different mechanism entirely.

The sapient mode is a magic system, and its rules are not established by this canon note. What it can and cannot do, what it costs, who can access how much of it, and how it interacts with technology and social structure all belong in their own layer document — not here. Treat its existence as confirmed and its mechanics as an open layer. Both modes now share a named fuel source — the actinosome/illirogen system above — which fixes *where the energy comes from* without pre-deciding any of those still-open rules.

### What this changes downstream

Five layers now carry an open illiriac question that did not exist before this canon:

- **Minerals and metallurgy** — illiriac ore distribution, extraction, and what it means for tools, currency and trade that 30% of the planet's metal is a wonder-material concentrated at the surface.
- **Biomes and megafauna distribution** — where the ecological pressure that licenses illiriac's permissive effect actually exists, and what specific species result.
- **The magic system** — the sapient "manipulate reality at will" ability needs its own rules, costs and limits.
- **Structural and siege engineering** — illiriac materials change what fortifications, siege engines and large structures can do; see the master prompt's list of places this is known to bite.
- **The great-hull class of ships** — see §8.

---

## 4. The ocean

The circulation is solved, not sketched: a Stommel vorticity balance over 1.07 million ocean cells, with every landmass carrying its own streamfunction constant so that channels can actually carry net flow.

**This Layer 4 solution is the completed 28-hour run** (Ω = 6.233×10⁻⁵ s⁻¹, β = 0.518 × Earth), re-solved together with an island-arc bathymetry and a form-drag brake, and it passes all nine independent numerical checks. The earlier 30-hour figures are retired. Note that the naive "β rises 7%, so transports fall 7%" prediction from the old flag was overtaken by the bathymetry redesign: the circumpolar current actually came out *stronger*, because the brake was tuned to a higher target. The pattern and the players are unchanged; the magnitudes below are the current ones.

### One circumpolar current, not two

The polar sheets changed this. Northern land now closes **every latitude circle from 50° to 78°N**, so the northern circumpolar current that a bare Arctic would have produced is gone. What replaces it is Earth-like: **closed subpolar gyres carrying about 190 Sv total**, and above 78°N a small polar gyre under permanent pack ice.

The south is the opposite. The channel stays open at 54–58°S and the **Austral Circumpolar Current runs about 232 Sv** (≈200 Sv measured as net section flux) — roughly 1.5 × Earth's ACC — pinched at longitude 38.5° into a **939-mile strait**, this world's Drake Passage. Earth's is 500 miles.

| Current | Where | Character |
|---|---|---|
| **Austral Circumpolar Current** | 48–58°S, unbroken | eastward, ~232 Sv, a jet at the strait |
| Northern subpolar gyres | 50–78°N | closed, ~190 Sv total, cold western limbs |
| Arctic polar gyre | above 78°N | small, under permanent pack ice |
| **Palantine Current** | 30–41°N | warm western boundary current, +3 °C |
| **Kethara Current** | 28–39°S | warm western boundary current, +2.9 °C |
| **North / South Equatorial Drift** | 5–25° both hemispheres | broad westward, 20–28 cm/s |
| Eastern-boundary cold currents | five major margins | cold, upwelling, equatorward |

**The subtropical gyres carry roughly twice Earth's** — about 120 Sv in the northern subtropics and ~75 Sv in the southern, against Earth's 30–50 — because β is only about half Earth's and the basins are wider.

**There is no equatorial countercurrent in the annual mean.** Earth has one because the ITCZ sits north of the equator year-round; Cëaroi's land is nearly symmetric, so it cancels and reappears seasonally in whichever hemisphere is in summer. An eastbound equatorial passage exists for part of the year and not the rest.

### Cold coasts, warm coasts

West coasts between 8° and 32° upwell; east coasts at the same latitudes downwell. Measured, both hemispheres. The consequence is the thing that makes a world feel real: **sea-surface temperature spans about 6 °C from one side of a basin to the other, at the same latitude.** Coastal desert on one shore, rainforest on the other, with a reason.

Five major upwelling margins carry cold water and, once Layer 7 runs, will carry the arid coasts and the great fisheries with them.

**Equatorial upwelling** runs the length of the equator at up to 2.5 m/day — a cold tongue about 6 °C below the zonal mean.

### The Sill, and what the far north is waiting for

In a purely wind-driven ocean, no warm water reaches past about 55°N: the subtropical gyre stops there, the subpolar gyre's western limb is cold, and the westerlies push surface water equatorward. **Every northern coast currently runs slightly colder than its own zonal mean.**

The Sill is what changes that. A shallow ridge across the mouth of the northern sea lets warm salty surface water in while trapping the cold dense water forming behind it — the geometry that starts an overturning limb. Earth's version is the Greenland–Scotland Ridge, and it is why Bergen sits at +7.6 °C at 60°N.

**The Sill's job is nearly as large as Earth's now.** Under the earlier flat profile the pole-to-equator gradient was only 16 °C and a Bergen here needed just +4 °C of ocean warming; on the brightened star's steeper profile (equator-to-60° drop of 23 °C, close to Earth's 26) that margin is gone, and a mild northern coast needs something much closer to what Earth's North Atlantic Drift supplies (+10 to +15 °C). The Sill is now cut into the bathymetry; modelling the overturning it enables is a Layer 8 job, and it matters more than the old figures implied.

---

## 5. Air and weather

**Slower rotation, on a bigger sphere.** Cëaroi's rotation rate is **0.855 × Earth's** and β is **0.518 × Earth's** — real but well short of the "half the Coriolis" the old 30-hour figure implied. Storms still spin up more slowly, run broader, and track straighter than Earth's, just less extremely so. The Rossby radius is larger, so weather systems are physically bigger — a depression covers more ground and takes longer to pass — though at 28 h that radius runs about 7% smaller than the 30-hour figure would have given, so expect storms and eddies a bit more numerous and a bit less enormous than earlier drafts suggested. Expect fewer tight, violent eyewalls and more prolonged, wide gales even so. A blow that would clear in a day on Earth sits on you for two.

**14.17 hours of sun, then 13.8 of dark** (at the equator). Diurnal heating is brutal and so is the nocturnal cooling. Afternoon convection over land is violent and reliable; continental interiors swing much harder between day and night than Earth's. Coasts, moderated by that enormous ocean, do not.

**A steeper lapse rate.** Dry adiabatic is g/cp = **11.9 K/km** against Earth's 9.8; the environmental rate runs about **7.9 K/km** against 6.5. Mountains get cold faster with height. Snow lines sit lower than the latitude alone would suggest — a 6,500 ft range at 60°N carries permanent ice.

**But altitude sickness behaves as on Earth.** The atmosphere starts at 1.15 atm and falls off faster (scale height 6.87 km against 8.4), and the two effects nearly cancel: air pressure equals Earth sea level at **3,150 ft**, and Earth's half-atmosphere limit sits at **18,770 ft** here against 18,050. A climber's experience is almost identical.

**Temperature by latitude** (annual mean, sea level):

| 0° | 20° | 30° | 40° | 50° | 60° | 70° | 80° |
|---|---|---|---|---|---|---|---|
| 24.1 | 20.6 | 16.9 | 12.0 | 6.6 | 1.1 | −3.5 | −5.6 °C |

**0 °C isotherm at 62.2°** (was 73.1° on the retired flat profile — the brightened star's steeper gradient pulls the freezing line ~11° equatorward, giving a real polar zone with sea ice). Tropical land reaches 36–39 °C on the hottest days; deserts 45–49 °C, driven by dry ground, subsidence and that 14.17-hour sun rather than by a warm mean.

**Seasons are long — and no longer quite equal.** They run from **150 to 158 Earth days** (128–136 local days) depending on which one, biased so that northern summer is the longest of the four and the coolest, and northern winter the shortest and the mildest; see `CEAROI_PLANETARY_REFERENCE.md` §4 for the full table and the reasoning behind the bias. All four are still well over their Earth equivalents in length — a growing season, a campaign season, a sailing season all run more than twice as long.

---

## 6. What lives there

Reasoning from the physics. Revise when Layers 6, 7 and 9 land.

### Flight is as easy as on Earth — which is not obvious

Higher gravity should ground things. Denser air lifts them. The two very nearly cancel:

| | |
|---|---|
| Flight speed needed by a given animal | **× 1.024** — essentially unchanged |
| Power to stay airborne | × 1.244 |

**A creature that can fly on Earth can fly here at almost exactly the same airspeed**, but it burns about a quarter more power doing it. So flight is common and unremarkable; sustained soaring and long migration are costlier, and the very largest fliers top out somewhat below Earth's ceiling. For a world that may want great fliers, this is the good news: 1.215 g does not forbid them.

### Bigger arthropods

Oxygen partial pressure is **1.17 × Earth's**. Insect body size is limited by tracheal diffusion, which scales with that pressure — this is the mechanism behind Earth's Carboniferous giants. Combine it with denser air and small fliers get a double advantage. **Expect arthropods substantially larger than Earth's, and more of them airborne.** Dragonfly-analogues with hand-span wings are defensible; so are large terrestrial arthropods in humid forest.

### Shorter trees, smaller giants — the gravity-only baseline

**These figures are the non-illiriac baseline: what gravity and air density alone permit, before illiriac biochemistry is applied. See §3 for what illiriac does to both ceilings.**

- **Maximum tree height ≈ 107 m** against Earth's ~130. Water columns are held up against gravity, so the ceiling scales as 1/g. And 16% denser air means 16% more wind drag on the same crown, so trees are not just shorter — they are **stouter, with heavier root plates and thicker boles**. A Cëaroin old-growth forest built of ordinary, non-illiriac-adapted trees looks squat and massive rather than soaring. Illiriac-adapted species, where the biome and the pressure support them, can run well past this — up to the 570 ft / 1.5× ceiling in §3 — so this is a floor for ordinary trees, not a statement about the tallest tree on the planet.
- **Maximum land-animal size**: bone stress scales as g × length, so the linear ceiling is × 0.823 and the mass ceiling about **× 0.56**. The largest *ordinary, non-illiriac-adapted* land animals here are roughly half the mass of Earth's largest — sauropod-scale is hard for them, elephant-to-Paraceratherium scale is comfortable, and everything built for load-bearing runs stockier: thicker limb bones, more upright postures, less gracility. Illiriac megafauna are not bound by this ceiling — see §3.
- **In water none of this applies.** Buoyancy cancels gravity, so **marine megafauna face no such ceiling** — and with 2.72 × Earth's surface area, most of it ocean, there is far more sea to be big in. If this world has leviathans, they belong in the water, and they can be larger than anything Earth has carried.

### Life on a 28-hour clock

Nearly fourteen hours of darkness is still a long time to be inactive. Expect **biphasic rest** as the default across many lineages — two sleeps a night, with a waking interval between — and a strong crepuscular bias, since the long dawn and dusk are the comfortable hours in the tropics. Plants face 13.8 hours of respiration without photosynthesis: expect greater carbohydrate storage, thicker cuticles, and CAM-like water strategies further from the deserts than on Earth.

**Human cultures inherit the same clock.** A two-sleep night with a "quiet watch" between them is not a quirk here; it is what everyone does, and any culture that does otherwise is the odd one.

### The shape of the biosphere

- **The tropics are wide and only slightly cool.** 0–21° is 2,394 mi either side of the equator — 48% wider than Earth's tropical belt in absolute terms — and on the brightened star the equator now sits at **24.1 °C**, only a little below Earth's ~26. A vast, warm, humid tropical world, with a tropical ocean that reaches 27.9 °C and now carries a real reef band (17% of the ocean in the 23–29 °C range, against 0% under the old fainter star).
- **Nothing lives poleward of about 50° except on the ice** in the south; in the north the new shields put real land at 51–79°N, which is where the boreal forest, the fur trade and the cold frontier now live.
- **Habitable land is around 120 M sq mi as a ceiling** — but only 2.2% of the drawn land is desert against Earth's ~33% arid, so expect Layer 7 to pull that to **90–100 M sq mi**. Still 1.6 × Earth's entire land surface.
- **The intertidal zone is enormous** (§7), which makes shellfish, saltmarsh and mudflat ecologies far more important than on Earth — and coastal foraging a much richer way to live.

---

## 7. Tides, seafaring and harbours

**This is where Cëaroi differs from Earth most sharply in daily life.**

| | Cëaroi | Earth |
|---|---|---|
| Lunar equilibrium tide | 1.11 m | 0.36 m |
| Solar tide | 0.12 m | 0.16 m |
| **Solar as a fraction of lunar** | **10.8%** | **46%** |
| Spring range | 1.84 m | 0.78 m — **2.4 ×** |
| Neap range | 1.48 m | 0.29 m — **5.1 ×** |
| Spring ÷ neap | **1.24 ×** | 2.70 × |

**The tide is large and it is almost constant.** Anas is 1.52 AU away and the moon is 3.2 lunar masses, so the sun barely contributes. Spring and neap differ by about 24% here against 170% on Earth. (These are the rev-7 figures for the moon at 508,748 km; the tide is roughly 30% gentler than the earlier 448,748 km figures, a change of degree, not of kind.)

Scaled from Earth's ~1 m mean open-coast range, expect **1.8–2.1 m (7–9 ft) on an ordinary open coast**, several times that in shelf seas that amplify, and ranges in resonant funnels that no Earth port has ever had to cope with.

**What varies is the moon's distance, not its phase.** At e = 0.06 the tide runs as 1/d³ between perigee and apogee — a **43% swing** (+20% to −16% about the mean), bigger than the spring–neap effect. So the great tides come when the moon *looks biggest*, not when it is full or new. The moon obliges: it swings between **0.484° and 0.546°** of apparent diameter across the month (mean 0.515°, now almost exactly our own Moon's apparent size). **A Cëaroin harbour master predicts the flood with a calibrated sighting ring, not a phase almanac.**

### Consequences for ports

- **Drying harbours are the norm, not the exception.** With a 7–9 ft range on an ordinary coast, most natural anchorages empty twice a day. Ships are built to **take the ground** — flat floors, bilge keels, strong bottoms — or they lie to moorings offshore and work cargo by lighter.
- **Tidal docks and flash locks are early, not late, technology.** On Earth wet docks are an 18th-century answer to a 4 m Thames range. Here every serious port needs one, and needs it centuries earlier. Expect gated basins, mud berths and elaborate sill-and-gate engineering to be ordinary civic infrastructure — and expect the guild that builds them to be powerful.
- **The tide is dependable, and that is worth as much as its size.** Because there is effectively no spring–neap cycle, tide tables are simple and reliable: the same range nearly every day, modulated by a ~23.7-day distance cycle a navigator can *see*. There is no "wait a fortnight for the spring tide to float her over the bar" — but equally, no rescue from an exceptional tide when you need one.
- **Tidal mills are far more powerful** than Earth's, and available on any estuary. A pre-industrial civilisation here has a large, reliable, non-fuel power source at every river mouth.
- **Tidal bores run up every funnel-shaped estuary**, and tidal races through the narrow straits are lethal — Saltstraumen-class maelstroms as ordinary coastal hazards. The Drake-analogue strait at longitude 38.5° combines a 939-mile pinch, the full ~232 Sv of the circumpolar current, and a ~2 m tide. It is the worst water on the planet.
- **The intertidal is miles wide** on any gently shelving coast, which is both an enormous food resource and an enormous obstacle: causeways, tide-roads and drowned paths become real infrastructure and real dangers.

---

## 8. Navigation

**You can see 28% further.** Horizon distance goes as √(2Rh), and R is 1.65 ×:

| From | Cëaroi | Earth |
|---|---|---|
| Eye height, 6 ft | **6.2 km (3.9 mi)** | 4.8 km |
| Poop deck, 10 m | 14.5 km | 11.3 km |
| Masthead, 30 m | **25.1 km (15.6 mi)** | 19.6 km |
| Two 30 m mastheads | **50 km** | 39 km |

Landfall is sighted sooner, coastal piloting is easier, and a fleet holds visual contact over a much wider front. It also means **you cannot hide as easily** — a blockade or a picket line covers 28% more sea per hull.

**A compass that works well.** The 36% core mass fraction implies a dynamo substantially stronger than Earth's: a crisp, stable needle, and aurorae into the mid-latitudes rather than only near the poles.

**Longitude is harder, not easier.** The sun moves 12.86° per hour instead of 15 — but a degree is 114.01 mi instead of 69.05. Net: **a one-minute chronometer error costs 23.6 miles of longitude at the equator, against Earth's 17.3.** Timekeeping matters *more* here. A world that solves the longitude problem gains proportionally more.

**Voyages are long but they fit inside a year.** A circumnavigation is 41,042 miles. At 4 knots that is **372 Earth days**, or 60% of a 616.5-day year; at 6 knots, 248 Earth days. A 28-hour day covers **129 miles** between noons at 4 knots — legs are longer and noon sights are further apart than a 24-hour day would give, if a bit less so than the old 30-hour figure implied.

**A small class of hulls beats all of this — but only a handful of yards can build them.** Illiriac timber from height-adapted trees (§3) allows keels longer and masts taller than any age-of-sail hull Earth ever built — length and rig an Earth shipwright could not source in ordinary wood. This is a **great-hull class**, not a change to seafaring in general: it takes the rare stands of height-adapted illiriac timber and the handful of yards with the skill to work it, at great expense, so these ships are rare, expensive and story-bearing, not the fleet. **Ordinary trade and fishing craft are unchanged** — they stay exactly as built above, age-of-sail, and every voyage-time and circumnavigation figure in this section holds regardless of the great-hull class existing alongside them. What the extra length buys is speed: hull speed goes as the square root of waterline length, so a great hull's much longer keel is meaningfully faster over a long passage than anything Earth's age of sail produced — by how much is not computed here and needs deriving once a specific hull is drawn.

**The wind and current pattern for a sailing world** (current speeds and Sv figures below are the completed 28-hour Layer 4 solution):

- **Westward highways at 5–25° in both hemispheres** — the North and South Equatorial Drifts, 20–28 cm/s under the trades. The classic outbound-west route.
- **Eastward return in the westerlies at 35–50°**, with the warm western boundary currents (Palantine, Kethara) as the poleward on-ramps.
- **The Austral Circumpolar Current is a one-way road.** ~232 Sv eastward, unbroken. You round the world eastward in the far south and you do not come back that way. Circumnavigation is directional, exactly as it was on Earth and for the same reason.
- **The northern ocean is now a set of closed basins**, not a conveyor — so unlike the south, the north can be sailed in loops. That is a direct consequence of the polar sheets, and it makes the northern hemisphere the one where round-trip trade routes work.
- **No annual equatorial countercurrent**: eastbound equatorial passages open seasonally in the summer hemisphere and close again.
- **Surface currents in numbers**: median 13 cm/s (0.26 kt), p90 32 cm/s, p99 84 cm/s (1.64 kt), western boundary cores to 220 cm/s (**4.3 kt**). A 4-knot current is decisive for a square-rigger — worth days on a passage and effectively impassable against.
- **Storms are broader and slower.** Fewer sudden violent centres, more long heavy weather. A ship caught out stays caught out longer.

---

## 9. Open items

1. **Layer 5 winds** will refine the pressure field with monsoons and seasonal centres. If the subtropical highs move materially, the ocean solution should be re-run on top of the current one — about fifteen minutes.
2. **Layers 6 and 7** — rainfall and Köppen — will replace the drawn deserts with generated arid zones. Expect habitable land to fall from 120 to 90–100 M sq mi.
3. **Layer 8** can now model the overturning the Sill enables, and with it the real temperature of the northern coasts — and it matters more than the old flat-profile figures implied (see §4).
4. **The Tectonics tab's gravity** — was the 25,128 ft gravity-only ceiling computed at 1.215 g or the retired 1.263? At 1.215 it should be about 26,100, which the illiriac ×1.10 factor (§3) would carry to about 28,710 ft — still under Everest either way. **This is the one remaining number-level open item on the physical planet.**
5. **The calendar** — 528.4 local days to the year, ~26.0 synodic months of 20.34 local days each, and a tidal (anomalistic) month (~22.85 Earth days) of a different length from the phase month (23.73 Earth days). Any seafaring culture keeps both.

**Closed since the last revision:** the Layer-4 ocean solution has been re-run at the 28-hour rotation (with the island-arc bathymetry and the form-drag brake) and passes all nine numerical checks — §4, §7 and §8 now carry the current 28 h figures; and the **year** has been corrected to 616.5 Earth days / 528.4 local days after the star-brightening mass increase shortened it from 638.5.

**Closed this revision:** the three modelled-maximum peak figures previously in circulation (21,222 / 25,199 / 22,540 ft) are reconciled. 21,222 ft was the modelled maximum before the polar rebuild and is superseded. 22,540 ft is the current modelled maximum — the live figure, used throughout §2. 25,128 ft and 27,641 ft (§2, §3) are the gravity-only and illiriac sustainable-peak *ceilings*, not modelled terrain, and were never in conflict with the other two; 25,199 ft, where it appeared, was a stale variant of the 25,128 ft ceiling. The modelled maximum sits 5,101 ft inside the 27,641 ft ceiling.

---

*Constants: `CEAROI_PLANETARY_REFERENCE.md`. Ocean solution: `CEAROI_L4_OCEAN_CURRENTS.md` and `l4_validation.txt`. Polar sheets: `CEAROI_L5_POLAR_SHEETS.md`.*
