# L7 — Köppen Climate Classification

**Purpose.** Turn the L5/L6 temperature and precipitation fields into a climate-zone map — the standard Köppen–Geiger classes — and validate the global band fractions against Earth-like/canon expectations. L7 is the readable summary of the whole physical model: it's what "the climate of Cëaroi" *is*, and it's the handoff product the Setting & Culture track consumes for biomes.

**Inputs:** L5/L6 monthly temperature (Tmon) + precipitation (Pmon), L3 elevation (for lapse-rate correction).
**Outputs:** `l7_koppen_v12.npz` (per-cell class codes — small file). Status: v13-era method built; **v3 re-run pending**. Achievement bar (prior): **78.8% habitable land vs canon 68.7%** (habitability-positive drift, accepted per §2c).

---

## Physics / method this layer rests on

**Köppen thresholds (standard, modern 0 °C convention — matches canon).** Classify each cell from monthly T and P:
- **A — Tropical:** coldest month **≥ 18 °C**. (Af rainforest / Am monsoon / Aw–As savanna by dry-season rainfall.)
- **B — Dry:** defined by a **precipitation vs. potential-evaporation threshold**, checked *first* and overriding A/C/D. Dryness threshold (mm) = **20·T_annual + k**, where k = **+280 if ≥70% of precip falls in the warm (high-sun) half-year, +140 if 30–70% does, +0 if <30% does** (the standard seasonality modifier — more summer rain means more evaporation, so a higher threshold to stay non-desert). **BW (desert)** if annual P < ½·threshold; **BS (steppe)** if between ½ and full threshold. (This is the operational form of the AI = P/PET idea from L6.)
- **C — Temperate:** coldest month between **0 °C and 18 °C**, warmest month **≥ 10 °C**. (Cf humid / Cs Mediterranean dry-summer / Cw dry-winter.)
- **D — Continental:** coldest month **< 0 °C**, warmest month **≥ 10 °C**. (Df/Dw/Ds; sub-split a/b/c/d by summer warmth.)
- **E — Polar:** warmest month **< 10 °C**. **ET tundra** 0–10 °C; **EF ice cap** < 0 °C.

**Lapse-rate correction.** Reduce temperature with elevation at **4.46 °C/km** (Cëaroi working lapse) before classifying, so highlands get their true (colder) class. This is what turns tall L3 belts into H/E highland climates.

**Cëaroi regime shifts to expect** (don't assume Earth's exact bands):
- Subtropical dry belt sits at **~21° annual mean — equatorward of Earth's 30°** (Cëaroi's 1.65× radius compresses the Hadley cell via φ_H ∝ 1/(Ω·a); see L5), with the summer edge reaching ~39°. The B belt is *narrower and closer to the equator* than an Earth template — and since Cëaroi's land dips at 20–30° and peaks at 40–50°, that puts the dry belt over less land = **habitability-positive** (§2c).
- Larger tilt + long year → **stronger seasonality** → more D (continental) and monsoon (w) sub-types; a/b/c summer-warmth splits shift.
- Temperate-heavy geography (land peak 40–50°) + warm-current/Norway-effect coasts → lots of **Cfb/Dfb/Dfc** (the "comfortable" oceanic + humid-continental classes the author is optimizing for).

**Band-fraction validation.** Compare the class histogram to Earth's and to canon intent (temperate-heavy, deserts minimized). The habitable fraction (roughly A+C+D minus true desert/ice) is the headline number — 78.8% achieved vs 68.7% canon = positive drift.

---

## The Pasta / Hersfeldt bioclimate system — the upgrade path (invest-upfront option)

Köppen is the deliverable and the cross-track handoff standard, but it's coarse. The **Hersfeldt "Beyond Köppen-Geiger" system** (worldbuildingpasta) is a finer classification — **95 land + 9 ocean zones** — keyed on: **MinT, MaxT, Growing-Degree-Days (GDD), Growth Interruption, Aridity Factor (AET/PET), Growth Supply Factor, Evaporation Ratio.** It captures growing-season and moisture-timing distinctions Köppen blurs, and maps more directly to biomes.

- **When to use it:** if the Setting & Culture track needs biome fidelity beyond Köppen (likely), run the Pasta system *in addition to* Köppen from the same Tmon/Pmon/PET fields — a middle-ground/invest-upfront call (§7): the inputs already exist, so producing both is cheap insurance against re-deriving later.
- **Tool:** **koppenpasta** automates both classifications from monthly climate grids.
- Track as debt if deferred: name it, note Köppen is the current approximation, point here.

---

## Method (v3 re-run)

1. **Assemble Tmon, Pmon** on the classification grid; apply the **4.46 °C/km lapse correction** using L3 elevation.
2. **Run the Köppen decision tree** (B-check first, then A/C/D/E by the thresholds above), including seasonality sub-types.
3. **Compute band fractions**; compare to Earth + canon; report the habitable fraction.
4. **(Recommended) also run the Pasta system** from the same fields via koppenpasta for the biome handoff.
5. **Emit** `l7_koppen_v12.npz` with a `_meta` string (method version + band fractions).

### Validation checks
- Thresholds applied in the right order (B overrides).
- Highlands come out cold (lapse applied) — spot-check a tall belt cell.
- Band fractions temperate-heavy, deserts minimized; habitable fraction reported.
- The **six-point Sill test panel** (coords in `SESSION_LESSONS_2026-09-13.md` §10) still delivers habitable **Dfb/Dfc** at the northern coasts — the Norway-effect design intent (§2c). If the Sill coasts come out E/BW, that's a negative drift flag even if the global numbers look fine.
- **Render the class map and look** — Köppen boundaries are where lapse errors and P/T-field artifacts show as speckle or implausible enclaves.

### Pitfalls
- **Wrong C/D boundary convention** — use 0 °C (canon), not the old −3 °C, consistently.
- **Skipping the lapse correction** → highlands misclassified as temperate.
- **B-threshold seasonality modifier** — get the warm-half-year test right; it flips desert↔steppe.
- **No inherited fields** — reclassify from v3 Tmon/Pmon, don't reuse v2 codes.

---

## §2a material-property flags
None on the classification itself. (Biome *content* within a zone — tree height 1.5×, megafauna — is illiriac biology, downstream in the Setting & Culture track, not L7.)

## ASK-don't-decide choices at L7
- **Run Pasta system now or defer?** — an invest-upfront call to put to the author (recommend: run it, inputs are free).
- **Which habitability definition** to headline (A+C+D-minus-desert/ice vs. a comfort-weighted metric) — the author's "comfortable N-European/N-American" goal suggests weighting Cfb/Dfb/Dfc, so confirm the metric.
- Any zone that comes out surprising vs. canon → §2c drift flag (positive: inform; negative: diagnose + propose).

## Habitability read-out (L7 level)
This *is* the habitability read-out, made rigorous. Name, for each continent: where the comfortable classes (Cfb/Dfb/Dfc/Cfa) land — that's where people want to live and farm; where the marginal classes (Dfc/Dsc/ET, BSk steppe) are — survivable, hard winters or thin water; where the killing classes (BWh desert, EF ice cap, extreme-continental Dfd) are — and what kills you (heat+drought, cold, no water). Call out where a §2a flag mattered (highland cold via lapse; ice extent via ice rheology). And per §2b's whole purpose: **for every bad-habitability zone, say whether it traces to a constant (tilt, insolation — not changeable by moving the map) or to a drawing decision (a barrier casting a rain shadow, a continent parked under the subtropical high, a closed strait killing a warm current) — and if the latter, that it can be revisited on the map.** Per §2c: better-than-canon habitability is the wanted direction — keep it, note it.

## Tools
- Cëaroi: `12_l7_koppen.py`. numpy (small output).
- **koppenpasta** — automates Köppen *and* the Pasta bioclimate system from monthly grids (the reason to keep monthly fields around).
- Estimation: classification is **seconds to a minute** (it's per-cell logic on existing fields).
- Reproducibility: `_meta` with band fractions; if the Pasta system is added, note its parameters.

## Sources
- Cëaroi: `project_scripts_inventory`, `project_l4_l9_v13_rebuild`, `SESSION_LESSONS_2026-09-13.md` (Sill panel).
- Method: Köppen (standard/Wikipedia thresholds), the Climate Cookbook (18-type classification + forest sub-rules), `references/worldbuildingpasta` ("Beyond Köppen-Geiger", the 95+9 Pasta system). See `REFERENCES.md` → "L7 / climate classification."
