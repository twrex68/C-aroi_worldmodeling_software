# REFRESHER — Oceans, Winds, Currents & Temperature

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
- Global mean **14.19–14.20 °C**. Max SST **27.9 °C**; **reef band (23–29 °C) 17.4%** of ocean (was 0%); ocean >26.5 °C only 0.03%.
- Sea ice winter max ~40–46°N / 41–48°S (Earth-like ~16–22° offset from isotherm).
- Continental interiors swing hard (14 h sun / 13.8 h dark); tropical land 36–39 °C hot days, deserts 45–49 °C. Lapse rate ~7.9 K/km (Earth 6.5) → lower snow lines.
- Constants: A (OLR intercept) 235.4; K_LAND 6.0; NU_Y/NU_X 8.0e6/4.0e5.

## Tides (rev 7, moon at 508,748 km; option A)
- Lunar equilibrium 1.11 m, solar 0.12 m (**solar 10.8% of lunar**). Spring **1.84 m (2.4× Earth)**, neap **1.48 m (5.1× Earth)**, spring÷neap 1.24×.
- **No meaningful spring–neap cycle** (sun too weak). Distance-driven: e=0.06 → +20/−16% swing across anomalistic month, > phase swing. **Great tides when moon looks biggest, not full/new** → sighting-ring navigation.
- Ordinary open coast ~1.8–2.1 m (7–9 ft). ~30% gentler than the retired 448,748 km figures (spring 2.60 m / 3.3× Earth). Qualitative picture unchanged.

## Open items
1. Dedicated seasonal-winds layer (monsoons, seasonal centres); re-solve ocean if subtropical highs move.
2. Rainfall/Köppen layers → replace drawn deserts; habitable land expected to fall 120 → 90–100 M sq mi.
3. Sill overturning (Layer 8) → real N-coast temperatures.
4. **Tropical land–sea contrast +3.6 °C** (outside Earth's +1..+3); needs joint refit with A (moving K_LAND moves global mean).
5. **No tropical cyclones** (nothing reaches 26.5 °C warmest month; L5 ocean coupling K_EX_OCN=25 vs LAM_O=8). Arguably intended (reefs without extremes).
6. Barotropic solver can't restrict flow through a strait — N strait speed (60.8 cm/s at 121.9 Sv) is a modelling choice, not derived.
