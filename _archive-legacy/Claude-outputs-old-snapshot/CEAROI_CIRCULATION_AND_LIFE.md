# Cëaroi — winds, currents, and what they mean for life

State of the coupled ocean/climate model after the Layer 1–5 rebuild. The loop is **converged**,
not merely closed: the sea-surface temperature Layer 5 consumed was 13.434 °C and the one Layer 4
returned is 13.433 °C.

Global mean surface temperature **14.01 °C**, on the case you chose. All nine ocean validation
checks pass.

---

## 1. Where the winds stand

Annual-mean zonal wind stress over ocean, in millipascals. Negative is easterly.

| latitude | stress | band |
|---|---|---|
| +75° | −18 | polar easterlies |
| +60° | +53 | westerlies |
| **+51°** | **+138** | **westerly maximum** |
| +40° | +72 | westerlies |
| +30° | +16 | weak westerly |
| **+27°** | **0** | **changeover** |
| +20° | −32 | trades |
| **+10°** | **−81** | **trade maximum** |
| 0° | −38 | equatorial |
| **−10°** | **−75** | **trade maximum** |
| **−29°** | **0** | **changeover** |
| −45° | +78 | westerlies |
| **−55°** | **+138** | **westerly maximum** |
| −70° | +2 | calm |

**The ITCZ migrates −12.3° to +13.1°**, a 25° annual sweep. Total wind power into the ocean is
**11.5 TW** — Earth puts about 1 TW into the large-scale geostrophic circulation and up to 60 TW
counting all Ekman motion, so this sits comfortably inside the envelope.

**Against Earth:** the westerly belts are marginally stronger than Earth's (138 vs ~100–150 mPa)
and sit at almost exactly Earth's latitudes. The trades are the notable departure — **−81 mPa at
10°, against Earth's 50–80** — and they are unusually *narrow*, with the changeover at 27–29°
rather than Earth's ~30° and a sharp peak rather than a broad plateau. That narrowness is the
28-hour day at work: a faster-spinning planet compresses the Hadley circulation, and the
compression shows up as a tighter, harder trade belt rather than a wider one.

---

## 2. Where the currents stand

| | Cëaroi | Earth |
|---|---|---|
| Southern circumpolar current | **234.6 Sv** | 137 Sv (ACC) |
| Subtropical/subpolar gyres | **−265 to +244 Sv** | 30–65 Sv |
| Western boundary current core | 365 m²/s over **65 km** | Gulf Stream ~90 km |
| Median surface speed | 12.0 cm/s | ~10 cm/s |
| p99 surface speed | 61.4 cm/s | 60–80 cm/s |
| Peak wind-driven heat transport | 0.307 PW at 52° | ~0.8 PW gyre component |
| Coastal upwelling | up to 1.4 m/day | 1–3 m/day |

**The gyres are the extreme feature of this planet's ocean, and it is not a model artefact.**
Sverdrup transport scales as wind-stress curl divided by β, and Cëaroi's β is only **0.48× Earth's**
(it spins 0.80× as fast and is 1.65× as wide), while its basins are 1.65× wider. Both factors push
the same way. A gyre carrying 250 Sv is roughly **five times** its Earth counterpart, and that is
the honest consequence of the planet you specified rather than something I can tune away.

The circumpolar current at 234.6 Sv is deliberately Earth-equivalent: 137 Sv scaled by the 1.65×
channel width gives the same *speed*, which is what determines whether a ship can cross it. Your
island arc is what holds it there — without the arc it runs at 417 Sv.

**One strait is worth naming.** At **lon 8.7°E, latitude 51–54°N**, a 328-mile-wide, 2.1 km-deep gap
between the north polar shield and Lishan carries **153 Sv at 13.6 cm/s** — the northern subpolar
gyre's entire return flow squeezing through one opening. That is 2.4× Drake Passage's transport per
unit cross-section. It is a strait, not a circumpolar current, and it is the Florida Straits pattern
rather than the ACC pattern.

**Confirming your design intent:** there is **no northern circumpolar current**. Every latitude
circle from 40°N to 62°N is blocked by land (the most open, 52.3°N, is still 5.3% land). The only
all-ocean circles in the north lie at 76.9–89.9°N — a bounded polar sea that circulates as a gyre.
In the south there are exactly three all-ocean circles at 52.3–57.2°S. One circumpolar current, in
the south, and gyres in the north. That is what you asked for and that is what the model has.

---

## 3. The result that should change how you think about this world

**No ocean anywhere on Cëaroi is warmer than 23 °C.**

| | Cëaroi | Earth |
|---|---|---|
| Tropical mean SST | **19.6 °C** | ~28 °C |
| Warmest ocean anywhere | **23.0 °C** | 32 °C |
| Warmest-month ocean maximum | **21.6 °C** | 32 °C |
| Ocean above 26.5 °C | **0.00 %** | ~15 % |
| Equator-to-pole SST drop | 21.5 °C | ~27 °C |

Three consequences follow directly, and they are large:

**There are no tropical cyclones on Cëaroi.** Hurricane genesis requires sea surface temperatures
above about 26.5 °C. Not one square mile of this ocean reaches it, in any month. No hurricanes, no
typhoons, no cyclone season — anywhere, ever. Coastal settlement, port siting, ship design and the
whole rhythm of maritime life change when the sea never does that.

**There are no warm-water coral reefs.** Reef-building corals need 23–29 °C; the planet's warmest
water is 23.0 °C, which is the bare floor of that range and only in isolated pockets. What Cëaroi
can support is the **cold-water reef**: 33.7% of the ocean clears the 18 °C minimum, so expect
extensive but slow-growing, low-diversity structures rather than tropical reef systems.

**Winter sea ice is far more extensive than the annual means suggest** — it reaches **54.9°N and
54.1°S** in the coldest month, covering 12.3% of the ocean. That is Earth's Sea of Okhotsk latitude,
not Earth's Arctic latitude. Half the planet's ocean has a winter ice edge within the temperate zone.

### The caveat, and it matters

**I am not confident the tropical ocean is really this cool, and you should know exactly why.**

The sea surface temperature is not computed by the ocean model. Layer 4 computes only an *anomaly*
around a zonal-mean reference profile `T_ref(lat)` that comes from the Layer 0 energy-balance model,
whose equatorial value is **20.62 °C**. Layer 5 then relaxes toward that same field. So both layers
inherit the tropical temperature rather than deriving it independently — the 19.6 °C figure traces
back to a single number in a one-dimensional model.

Diffusive energy-balance models are known to under-predict tropical temperatures, because they do
not carry the tropical water-vapour greenhouse that keeps Earth's equatorial ocean near 28 °C. On
Earth, an EBM tuned to the right global mean typically returns 25–26 °C at the equator against the
observed 28. Cëaroi's equator-to-global-mean spread is **6.6 °C** where Earth's is 10 °C, which is
the signature of exactly that flattening.

So: the cool tropical ocean may be a real property of a planet receiving 77% of Earth's sunlight,
or it may be several degrees of missing tropical greenhouse in a 1-D model. **The difference
between those two decides whether your world has hurricanes.** I would not write "no cyclones" into
canon until Layer 0's tropical value has been checked against something better than a diffusive
EBM.

---

## 4. Life on land

| | annual mean | seasonal range | summer max | winter min |
|---|---|---|---|---|
| tropical land | 21.9 °C | 7.0 | **45.8** | +2.9 |
| +30° land | 19.2 °C | 16.6 | 42.8 | −19.9 |
| +45° land | 10.7 °C | 20.6 | 23.6 | −5.6 |
| +60° land | 2.3 °C | 20.9 | 19.3 | −35.4 |
| +75° land | 2.6 °C | 31.8 | 21.7 | −12.8 |
| −60° land | −3.1 °C | 18.5 | 11.4 | −16.6 |
| −75° land | −13.1 °C | 21.6 | 8.2 | −37.6 |

Land mean **15.9 °C** against an ocean mean of 12.2 °C. Planet extremes on land: **45.8 °C** at
23°S/127°E, **−59.9 °C** on the southern ice dome. The hot end lands inside the "not much above
40 °C, deserts peaking 48–50 °C" you specified.

**The defining feature of living here is that the sea is cold and the land is not.** Tropical land
runs 21.9 °C mean and peaks at 45.8 °C, while the water offshore never passes 23 °C. That is a
maritime/continental split far sharper than Earth's tropics, and it drives the world:

- **Coasts are cold, foggy and productive.** Cold water against hot land is the upwelling recipe —
  the Peruvian and Namibian coast written large. Expect fog belts, desert coasts with rich
  fisheries immediately offshore, and a sharp thermal wall a few miles inland. Coastal cities live
  off the sea, not off the land behind them.
- **Continental interiors are harsh in a way Earth's tropics are not.** A 7 °C tropical seasonal
  range sounds mild until you notice the 45.8 °C peak: the annual mean is temperate and the
  afternoon is lethal. Tropical interior life is nocturnal, fossorial, or heat-adapted to a degree
  Earth's rainforest fauna never had to be.
- **The mid-latitudes are the good ground.** 45° land at 10.7 °C mean with a 20.6 °C seasonal swing
  is a proper four-season temperate climate — cold winters, warm summers, no killing extremes.
  This is where a farming civilisation belongs, and it is where I would expect your nations.
- **The far north is strange and worth using.** +75° land runs a **31.8 °C seasonal range**, the
  largest on the planet, but a warmer annual mean (2.6 °C) than +60° land (2.3 °C) — a maritime
  polar climate with a violent seasonal cycle. Short, hot, frantic summers at 21.7 °C followed by
  −12.8 °C winters, milder than the −35.4 °C at 60°. Life there is boom-and-bust on an annual clock.

**Where the illiriac biosphere gets used.** The pressures this climate creates are exactly the kind
that §2a says illiriac biochemistry lets evolution answer harder than Earth chemistry allows:

- **Thermal tolerance in tropical interiors.** A 45.8 °C afternoon is at the edge of protein
  stability for Earth-type life. Illiriac tissue's strength and resilience is a plausible route to
  large diurnal animals where Earth would permit only small nocturnal ones — and the megafauna
  ceiling you established makes those animals big.
- **The cold-productive seas.** A cool, well-mixed, nutrient-rich ocean with 1.4 m/day upwelling is
  a very high-primary-productivity ocean. Combined with 1.17× Earth's oxygen partial pressure, the
  marine megafauna envelope here is wider than Earth's — and unlike the tropics, the pressure is
  abundance rather than scarcity.
- **The polar boom-bust.** A 31.8 °C annual swing rewards organisms that can shut down and restart.
  Illiriac's permissive factor plus a hard annual clock is a strong candidate for the "abilities
  otherwise deemed magical" you described — dormancy, rapid regrowth, stored metabolic capacity.

**What traces to a drawing decision.** Two things, and both are still cheap to change:

1. **The cool ocean is not geographic** — it comes from the insolation and greenhouse case you
   picked, not from where you put the continents. If you want hurricanes and warm reefs, the lever
   is Layer 0's tropical temperature, not the map.
2. **The 250 Sv gyres are geographic** and are a consequence of basin width. If you ever want a
   calmer ocean, that means narrower basins — but I would leave it. Enormous gyres are a distinctive
   and defensible feature of a big slow planet, and they cost nothing in habitability.

---

## 5. Two things that got worse, stated plainly

Both are still passing, and both are the price of the fix that tamed the northern strait:

- **Sverdrup consistency fell from 0.886 to 0.790** (threshold 0.70). This is now the closest any
  check sits to its limit. The extra drag at 50–76°N pulls the interior away from pure Sverdrup
  balance — that is the brake doing its job, but it is worth watching.
- **Peak ocean heat transport fell from 0.692 to 0.307 PW** (band 0.2–1.2). Nearer the lower edge
  than the upper now. The gyre heat transport fell with the gyre speeds.
