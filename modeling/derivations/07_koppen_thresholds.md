# Köppen-Geiger Thresholds — Earth Standard Applied to Cëaroi

**Script**: `modeling/scripts/12_l7_koppen.py`
**Output**: `reference/data-archive/v12/l7_koppen_v12.npz`
**Purpose**: classify each land cell into 26 Köppen zones for narrative + downstream biome use
**Status**: retroactive derivation, written 2026-09-13

---

## 1. What Köppen thresholds are

Köppen-Geiger is an empirical classification developed in 1900 (revised 1936, Peel 2007) for Earth's climates. The thresholds encode observations about:
- What tropical vegetation needs (T_cold ≥ 18°C)
- Where continental winters kill non-hardy trees (T_cold < −3°C)
- When tundra sets in (T_warm < 10°C, no month reaches growing-season temperature)
- Aridity via a simplified PET proxy (see 04_PET_and_aridity.md)
- Seasonal precipitation patterns (Cf/Cs/Cw etc.)

The thresholds were calibrated against biome distributions on Earth. They are not derived from planetary physics — they encapsulate the specific relationship between temperature and vegetation productivity on Earth.

## 2. Thresholds we applied to Cëaroi (unchanged from Earth)

### Main class (first letter)
| Class | Criterion |
|-------|-----------|
| A (tropical) | T_cold ≥ 18°C AND not arid AND not polar |
| B (arid) | P_ann < 20·T_ann + 280·f_summer (see 04_PET_and_aridity.md) |
| C (temperate) | −3°C ≤ T_cold < 18°C AND T_warm ≥ 10°C AND not arid |
| D (continental) | T_cold < −3°C AND T_warm ≥ 10°C AND not arid |
| E (polar) | T_warm < 10°C |

### Second letter — precipitation regime
| Sub | Criterion |
|-----|-----------|
| f (no dry season) | not s, not w |
| s (dry summer) | driest summer month <40 mm AND wettest winter > 3× driest summer |
| w (dry winter) | driest winter month < (wettest summer)/10 AND wettest summer > 10× driest winter |
| W (desert) | P_ann < P_thresh/2 |
| S (steppe) | P_thresh/2 ≤ P_ann < P_thresh |

### Third letter — temperature regime
| Sub | Criterion |
|-----|-----------|
| a (hot summer) | T_warm ≥ 22°C |
| b (warm summer) | T_warm < 22°C AND ≥4 months ≥10°C |
| c (cool summer) | <4 months ≥10°C |
| d (severe winter) | T_cold < −38°C (D class only) |
| h (hot arid) | T_ann ≥ 18°C |
| k (cold arid) | T_ann < 18°C |
| T (tundra) | 0°C ≤ T_warm < 10°C |
| F (frost) | T_warm < 0°C |

## 3. Why we didn't Cëaroi-correct these

### Physical reasoning
The thresholds are calibrated against **Earth vegetation types**. Cëaroi's biosphere is a canon-defined analog to Earth's — the same broad biome types (rainforest, savanna, temperate forest, boreal forest, tundra, desert). So the "when tropical rainforest can grow" temperature is presumably the same on Cëaroi as on Earth, because it's about the plants, not about the planet.

**Where Cëaroi differs from Earth in a way that WOULD affect thresholds**:
- **Day length**: 28 hours vs 24. Cëaroi photosynthesis has ~17% more daylight per rotation. But plants integrate over the growing season, not per-day, so this effect is small.
- **Air density**: 1.42 vs 1.225 kg/m³. Higher CO₂ mixing with same partial pressure means slightly more CO₂ per volume for photosynthesis. Marginal effect.
- **Higher gravity** (1.215g): affects tree limit (taller trees harder), transpiration (higher gravitational potential slows sap flow slightly). Could shift boreal→tundra boundary by a few °C, but there's no first-principles derivation of this shift.
- **Solar spectrum**: canon-consistent with Earth's sun.

**Conclusion**: no first-order corrections to Köppen thresholds are physically necessary. Second-order corrections (a few percent shifts in boundary temperatures) are within uncertainty of the thresholds themselves.

### Canon consistency
The canon targets (A24.4 / B41.8 / C17.4 / D5.6 / E10.8) were themselves derived from an Earth-analog canon expectation. Using Earth thresholds preserves this consistency: the same thresholds that produce Earth's ~30% habitable temperate/continental band will produce Cëaroi's equivalent under similar T/P inputs.

## 4. Specific choices made in the implementation

### 4.1 Growing season definition
`n_warm_months = (Tmon ≥ 10).sum(axis=0)`

The 10°C threshold is the canonical growing-season lower bound (below which most temperate crops and boreal trees cannot photosynthesize). Cëaroi-corrected: probably 8.5–11°C given photosynthesis physics + longer day, but 10°C is inside error bars.

### 4.2 Summer half / winter half definition
Uses fixed calendar halves: MJJAS for NH summer, ONDJFM for SH summer. Determined per cell by comparing Tmon_JJA to Tmon_DJF. This handles the SH shift automatically.

### 4.3 Continuous vs stepped B thresholds
We used continuous `frac_summer` scaling instead of the strict piecewise Köppen (70%/30% steps). See 04_PET_and_aridity.md. Small deviation from strict Köppen — smooths transitions but doesn't change gross classification.

### 4.4 −38°C for Dfd threshold
Standard Köppen. Only engages in Cëaroi at a small band around the innermost boreal continent interior — same as Earth (Yakutia). Preserved.

## 5. Constants

| Symbol | Value | Basis | Sensitivity |
|--------|-------|-------|-------------|
| A/C boundary (T_cold) | 18°C | Tropical vegetation | Low |
| C/D boundary (T_cold) | −3°C | Deciduous tree hardiness | Med: shifts D fraction |
| Growing-season min | 10°C | Plant photosynthesis | Low |
| Continental winter | −38°C (Dfd) | Extreme cold tolerance | Very low |
| a/b subtemp | 22°C (T_warm) | Hot-summer marker | Med: shifts Cfa/Cfb ratio |
| b/c subtemp | 4 months ≥10°C | Growing season | Med |
| Tundra/frost | 0°C (T_warm) | Melt point | Low |
| B threshold slope | 20 mm/°C | Köppen PET proxy | High: sets B fraction (see PET doc) |

## 6. Alternatives considered

### Cëaroi-calibrated thresholds
Adjust T thresholds to match Cëaroi's higher gravity + longer day + slightly higher solar constant:
- Growing season: 10°C → 9°C (longer day compensates)
- C/D boundary: −3°C → −2°C (slightly milder biosphere due to higher CO₂ per volume)

**Rejected**: uncertainty in these corrections is larger than the correction itself. Standard Köppen preserves canon reference.

### Trewartha simplified (5-class only)
A/B/C/D/E only, no subdivisions.

**Rejected**: we want the detailed subdivisions for narrative use (Cfa vs Cfb has different feel — Mediterranean vs oceanic).

### Whittaker biome
Classifies by mean annual T and P directly, without seasonality. Gives cleaner boundaries but loses monsoon/Mediterranean distinctions.

**Rejected**: less useful for narrative differentiation.

### Holdridge life zones
Based on biotemperature, precipitation, PET ratio. More biological, less climatological.

**Rejected**: designed for tropical mountains; not commonly used for global classification.

## 7. Achieved results

| Class | Cëaroi | Canon | Delta |
|-------|--------|-------|-------|
| A | 28.0 | 24.4 | +3.6 (habitability-positive) |
| B | 39.4 | 41.8 | −2.4 (habitability-positive) |
| C | 16.7 | 17.4 | −0.7 (in tolerance) |
| D | 5.1 | 5.6 | −0.5 (in tolerance) |
| E | 10.7 | 10.8 | −0.1 (perfect) |

Habitable fraction (excluding BW true desert + EF perpetual frost): **78.8%** vs canon 68.7% → +10.1 pts habitability-positive (aligned with Tyler's habitability bias).

## 8. Reproducibility

Deterministic. Standard Köppen algorithm.

Inputs:
- Tmon (with ocean advection + continental summer heating)
- Pmon from L6
- Land mask

Re-run: `python 12_l7_koppen.py`. Outputs KZONE integer array 1–26 with legend.

## 9. Known limitations

1. **Earth thresholds unchanged for Cëaroi** — see §3. Second-order corrections not applied.
2. **Vegetation feedback not iterated**: real biomes modify local climate (albedo, evapotranspiration). Köppen classifies snapshot climate, not the equilibrium biome-climate state.
3. **PET proxy is temperature-only** (see 04_PET_and_aridity.md).
4. **Frost frequency not distinguished**: Cwa and Cfa have same T_cold ≥ −3°C but different frost frequencies at −3°C boundary.
5. **Discrete class boundaries**: cells straddling boundaries flip classes with small T/P shifts. Small parameter changes can move ~5% of cells at boundaries.
6. **No spatial coherence enforcement**: single-cell speckle at boundaries preserved. Real biomes have minimum patch size.

## 10. Sensitivity — retuning effects

**If C/D boundary: −3 → −5°C** (Cëaroi-mild adjustment): D fraction drops ~1 pt, C rises. Habitability-neutral.

**If growing-season: 10 → 9°C**: E fraction drops ~1 pt (more Dfc, less ET), D rises. Habitability-positive.

**If a/b subtemp: 22 → 20°C**: shifts Cfa/Cfb ratio, doesn't change habitable fraction.

**If B threshold slope: 20 → 24 mm/°C** (Cëaroi-corrected PET): B rises ~3 pts, C/D drop ~2 pts. Habitability-negative. Would match canon B better but user prefers habitability positive drift.

## 11. If we go back and do this properly

Priority for future work:
1. Derive Cëaroi-corrected T thresholds from first-principles vegetation-photosynthesis physics. Requires plant model. Low value.
2. Apply spatial smoothing to remove single-cell speckle. Low effort.
3. Add biome feedback iteration (Köppen → biome → albedo → EBM → repeat). Medium effort.
4. Include a Trewartha-B alternative field for readers preferring simpler classification.
