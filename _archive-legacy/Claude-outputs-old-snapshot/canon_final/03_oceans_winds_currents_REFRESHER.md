# REFRESHER — Oceans, Winds, Currents & Temperature

> ⚠️ **DO NOT COMMIT CHANGES WITHOUT THE AUTHOR’S CONFIRMATION.** This is locked canon; propose edits and wait for sign-off before altering.


Compact load-in reference. Companion narrative: `03_oceans_winds_currents_NARRATIVE.md`.
Sources: `working/L5_STATE.md`, `working/l4_validation.txt` + `final_chain.log`, `CEAROI_WORLD_REFERENCE.md` §4–§8.
**Status: ocean + climate FULLY RE-SOLVED at 28 h; all 9 ocean checks PASS. 30-hour figures retired.**

## Engine
- Rotation 28 h = 0.855× Earth; **β = 0.518× Earth** (Ω = 6.233×10⁻⁵ s⁻¹). Basins ~65% wider.
- → larger/broader circulation; storms broader, slower, straighter; depression lingers ~2× Earth.
- Hadley terminus **21.3°** (just poleward of 21° tropic — 28 h rounding cost, margin thin but belt not collapsed).

## Ocean (28 h solution, 9/9 checks pass)
- **Austral Circumpolar Current ~232 Sv** (streamfunction measure; ~200 Sv by section flux). Through 939-mi strait at lon 38.5° (Drake analogue). *Was 211 Sv at 30 h — came out STRONGER, not weaker: bathymetry redesign (island arc + form-drag brake, R_CHAN=1.47e-6) overtook rotation scaling.*
- **No northern circumpolar current** — N land closes every circle 50–78°N. Replaced by closed N subpolar gyres **~190 Sv** + small arctic polar gyre (above 78°N, permanent pack ice).
- Subtropical gyres ~2× Earth: **N ~120 Sv, S ~75 Sv**.
- Warm western boundary currents: **Palantine** (30–41°N, +3 °C), **Kethara** (28–39°S, +2.9 °C).
- N/S Equatorial Drift 5–25°, broad westward, 20–28 cm/s.
- 5 eastern-boundary cold upwelling margins. Equatorial upwelling cold tongue ~6 °C below zonal mean.
- **No annual equatorial countercurrent** (symmetric land → cancels in mean, reappears seasonally in summer hemisphere).
- West coasts upwell / east downwell at 8–32° both hemispheres → ~6 °C basin cross-difference at same latitude.
- Surface speeds: median 13 cm/s, p90 32, p99 84 cm/s (1.64 kt), WBC cores 220 cm/s (**4.3 kt**).
- **The Sill** (submarine ridge, N sea mouth, crest ~1,400 ft deep) gates N overturning → Layer 8 job. Under steep profile a mild N coast needs ~+10–15 °C warming (NOT the +4 °C the retired flat profile implied).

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
2. Sill overturning (Layer 8) → real N-coast temperatures.
3. **No tropical cyclones** (nothing reaches 26.5 °C warmest month; L5 ocean coupling K_EX_OCN=25 vs LAM_O=8). Arguably intended (reefs without extremes).
4. Barotropic solver can't restrict flow through a strait — N strait speed (60.8 cm/s at 121.9 Sv) is a modelling choice, not derived.
5. Global-mean residual +0.15 °C (14.35 vs 14.20) — recentrable with a one-line A-nudge.
6. **Carrand Sea salinity** open (author named only the two northern lakes as freshwater); Carrand area +88% in v3 (flagged, see geology).
- *Resolved since last lock: rainfall/Köppen/hydrology built (item was #2); tropical contrast refit (was #4); habitable land settled ~105 M.*
