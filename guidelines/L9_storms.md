# L9 — Storms & Interannual Variability

**Purpose.** The last modeled layer: seasonal and extreme weather on top of the mean climate — tropical cyclones, thunderstorms/convection, tornado-favorable zones, monsoon dynamics, the polar vortex, and interannual oscillations (ENSO/IOD analogs). L9 tells you not just the average but *what the weather does to you*, which is where a lot of lived habitability actually sits.

**Inputs:** L5 winds + pressure, L4 SST + thermocline, L6/L7 T & P fields.
**Outputs:** `l9_storm_v12.npz` (storm cells, TC tracks/genesis, monsoon phases — 16 phases). Status: v13-era method built; **v3 re-run pending**.

---

## Physics this layer rests on

**Tropical cyclones (TCs).** Form over **warm ocean (~≥26.5 °C to depth), high humidity, and enough Coriolis** to spin up — so **not right at the equator**; they need a minimum latitude. **Cëaroi's lower Coriolis (0.855×) pushes the genesis latitude slightly poleward** and makes storms **~17% broader** (larger Rossby radius) — bigger, possibly slightly weaker-per-area systems, forming a touch further from the equator than Earth's ~5–20° band. They track westward then poleward, intensify over warm water, die over land/cold water. Denser air (1.171×) modestly raises the energy available. (`oceanservice.noaa.gov/facts/how-hurricanes-form.html`)

**Thunderstorms & convection.** Need instability + moisture + lift; most common where surface heating + moisture peak (ITCZ, summer continents, warm-season mid-latitudes). Feed the convective share of L6 precip.

**Tornadoes.** Favored where strong low-level moisture (warm sea) meets dry upper air with strong vertical wind shear — classically a mid-latitude continental-interior setup downwind of a moisture source and a mountain-dried air mass (a "tornado alley" analog appears where geography stacks those ingredients). Lower Coriolis slightly changes the shear environment; treat genesis zones as *favorable regions*, not point predictions.

**Monsoon dynamics.** The seasonal ITCZ + land–sea pressure reversal (L5) → wet-summer / dry-winter on qualifying coasts. Cëaroi's **long seasons (~155 Earth days)** make monsoon onset/withdrawal long and the wet/dry states deep — a major habitability rhythm.

**Polar vortex.** A cold cyclonic circulation over each winter pole; when it weakens/displaces, cold outbreaks spill equatorward. Sets the severity of high-latitude winters (relevant to the northern shields' habitability). Broader on Cëaroi (Coriolis).

**Interannual oscillations (ENSO/IOD analogs).** An equatorial basin bounded E/W by continents + a mean thermocline tilt (from L4) + coupled wind–SST feedback → an **irregular multi-year dipole**: warm/dry ↔ cool/wet on paired coasts, with monsoon teleconnections. Irregular (not a clean cycle) is the realistic signature. Use it deliberately to justify **feast-or-famine year cycles** on specific coastlines — a rich narrative lever, and a real hazard for agrarian habitability. (`salinity.oceansciences.org`)

**Other tertiary features** (place qualitatively): dust/sand storms (arid margins under strong seasonal winds), foehn/chinook winds (leeward of ranges — already a dryness term in L6), and **auroras** (high latitudes; note the F-type star Anas is hotter/more active than the Sun, so auroral activity could be enhanced — a flavor detail, verify against the magnetosphere assumption before asserting).

---

## Method (v3 re-run)

1. **TC genesis & tracks:** mask warm-enough SST (from L4) × sufficient Coriolis (computed minimum latitude for Ω=0.855×) × humidity/shear (L5) → genesis zones; advect tracks westward-then-poleward; decay over land/cold water.
2. **Convective/thunderstorm frequency** from instability + moisture + lift (L5/L6).
3. **Tornado-favorable zones** where moisture/shear/dry-air ingredients stack.
4. **Monsoon phases** (the 16-phase seasonal cycle) from L5 ITCZ + pressure reversal.
5. **Polar vortex** strength/variability per hemisphere.
6. **Oscillation index** from the L4 thermocline tilt + coupled feedback → interannual wet/dry anomaly maps on paired coasts.
7. **Emit** with a `_meta` string (phases + genesis stats).

### Validation checks
- TC genesis sits at/poleward of the computed minimum latitude — **not on the equator** — and over warm water only.
- Storm sizes reflect the ~17% broadening.
- Monsoon phases align with L5 ITCZ migration and L6 seasonal precip.
- Oscillation anomalies land on the correct paired coasts and are **irregular**, not periodic.
- **Render tracks/fields and look** — genesis over cold water or at the equator is the tell-tale artifact.

### Pitfalls
- **Forgetting the Coriolis change** — TCs should form further poleward and be broader than an Earth template would place them.
- **Making oscillations periodic** — real ones are erratic; a clean sine is wrong.
- **No inherited fields** — re-run on v3 SST/winds.
- **Auroral/magnetosphere claims** — don't assert enhanced auroras without checking the magnetic-field assumption; flag as flavor.

---

## §2a material-property flags
None on storm physics (air/water behave normally). Indirect habitability: illiriac-boosted building materials and seafaring hulls (canon, downstream) change how survivable storms *are* for the inhabitants — but that's Setting & Culture / TTRPG, not L9 physics. Note it in the handoff, don't model it here.

## ASK-don't-decide choices at L9
- **How active to make the oscillation** (amplitude/frequency of the ENSO/IOD analog) — a tunable with big narrative consequences; present the physical range and let the author set the drama level (empirical-sweep ASK).
- **Auroral prominence** — flavor; offer, don't impose.
- Any storm-climatology result that makes a region uninhabitable (a TC-battered coast, a tornado-alley heartland) → §2c flag: is it wanted, or a fixable geography consequence?

## Habitability read-out (L9 level)
This is where the mean climate becomes lived weather. Name: TC-exposed coasts (warm-water western margins in the genesis band — seasonal danger, storm-hardened cultures); monsoon lands (wet-summer farming, but long dry seasons and failure years from the oscillation); tornado-favorable interiors (episodic violence); high-latitude polar-vortex winters (long, severe — the northern shields and their Norway-effect coasts are livable *because* L4/L5 soften them, so a weak Sill shows up here as brutal winters, §2c). The interannual oscillation is the quiet killer of agrarian habitability — good decade, bad decade. Per §2b: storm exposure traces partly to constants (Coriolis, insolation) and partly to geography (which coasts face warm water, which interiors stack tornado ingredients) — name the geography-driven ones as revisable. Per §2c: calmer-than-canon weather is fine to keep; a newly storm-battered or famine-prone region is a flag to diagnose.

## Tools
- Cëaroi: `14_l9_storms.py`, plus `15_derived_diagnostics.py` (RH, snow, ice, cloud, growing season, frost, DTR — the lived-conditions fields). numpy/scipy.
- **ExoPlaSim** for a physical storm/variability cross-check if the parametric approach is doubted.
- Estimation: storm-cell + TC + monsoon pass is **tens of minutes** at most; the 215 MB output is 16 phases × fields — hold phases, not all at once (RAM ceiling).
- Reproducibility: **derivation doc** for the genesis/oscillation parameterizations (empirical); `_meta` string.

## Sources
- Cëaroi: `project_scripts_inventory`, `project_l4_l9_v13_rebuild`.
- Method: NOAA (hurricanes), UCAR/SciEd (thunderstorms, tornadoes), Britannica (polar vortex), NASA (oscillations/dipoles), WMO (dust storms). See `REFERENCES.md` → "L9 / storms & variability."
