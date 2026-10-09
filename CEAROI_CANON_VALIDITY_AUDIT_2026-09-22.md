# Cëaroi — canon validity audit after the redraw (2026-09-22)

**Integrator-maintained. Status: REPORTED, awaiting acceptance.**

Required by **master prompt §3b / R47**: *"any constants/numbers/climate
assumptions not built on the NEW MAP are invalid as it was built on a
different planetary configuration."*

This sorts every canon figure by **provenance**, not plausibility. The test
is: *could this number have come out differently if the coastlines moved?*

---

## 0. The headline

The planetary configuration is **unchanged** — same star, mass, radius,
gravity, rotation, tilt, year, moon. What changed is the **map drawn on it**.
So the split is clean:

- **`canon_final/01` (planet and system) survives almost entirely.**
- **`canon_final/03` (oceans, winds, currents, temperature, rainfall,
  Köppen) is almost entirely invalid** — it is a map-derived cascade.
- **`canon_final/02` (geology and tectonics) is mixed**, and its relief set
  has already been partly re-derived (R43/R44).

---

## 1. STILL VALID — configuration-derived

These cannot move when coastlines move. They stay quotable.

| figure | value | why it survives |
|---|---|---|
| Mass / radius / gravity | **3.261 M⊕ · 1.650 R⊕ = 10,512.07 km · 1.198 g** | bulk properties — *superseded 2026-09-22 (R53-1): printed 3.306 / 1.215 g. Configuration-derived, so it survives the redraw; it changed because the calculator's planet tab was adopted, not because the map moved.* |
| Rotation | 28 h, 0.855× Earth, β = 0.518× | orbital/spin |
| Axial tilt | **24°** | spin — *corrected 2026-09-22 (R52-6a): this row printed 21°; R51 landed after this audit was written* |
| Year / day | **620.0 Ed = 531.43 ld** | orbit — *corrected 2026-09-22 (R52-6a): this row printed 616.5 / 528.4* |
| Surface pressure | 1.15 atm | atmospheric mass |
| Star, insolation, spectrum | F-type block, D65 white point | stellar |
| Moon and tides | 508,748 km; spring 1.84 m, neap 1.48 m | bulk + orbit |
| Illiriac material properties | ×1.10 strength ceiling | material |
| Peak-height ceiling | 25,128 ft gravity-only → **27,641 ft** illiriac | gravity + material |
| **Hadley terminus** | **20.8–21.3°** | derived from Ω·a alone — **re-derived 2026-09-21 and CONFIRMED** |
| Rossby broadening | ×1.170 | 1/Ω |

**Note:** the Hadley terminus is the one climate number that survives,
because it comes from rotation and radius rather than from the map. That is
why it reproduced exactly.

---

## 2. ALREADY RE-DERIVED on the new map — accepted or pending

| figure | old (pre-redraw) | new (measured) | status |
|---|---:|---:|---|
| Land area | 152.66 M sq mi / 28.5% | **155.13 / 28.9%** | **accepted R44-4** |
| Per-continent areas | v3 list | measured, −37% to +56% individually | **accepted R44-4** |
| Polnaria | 14.4 M sq mi | **4.33** | **accepted R44-5** |
| Ocean mean depth | −11,649 ft (−3,551 m) | **3,834 m** | **accepted R43-2** |
| Deepest trench | −31,190 ft (−9,507 m) | **−12,000 m** | **accepted R43-3** |
| Shelf fraction | — | **8.05% of ocean** | measured, bed v5 |
| Calm belt | ~31° (provisional) | **24.6°** | **superseded R45 / L5** |
| Westerly maximum | 35–50° | **42.5°** | **CONFIRMED** |
| Northern circumpolar closure | "land closes every circle 50–78°N" | **closed above +55°** | **CONFIRMED** |
| ACC gate width | 939 mi = 1,511 km at 38.5°E | **~1,480 km at ~339°E** | width matches 2%, **location does not** |
| R_CHAN | 1.47e-6 | **0** | **corrected in canon, ADQ-37** |

---

## 3. INVALID until re-derived — map-derived, do not quote

### 3a. `canon_final/03` — the whole climate cascade

| figure | canon value | why invalid |
|---|---|---|
| **ACC transport** | 232 Sv | solved on the old basin + a 14.81 M sq mi Polnaria |
| N subpolar gyres | ~190 Sv | old basin geometry |
| Subtropical gyres | N ~120 / S ~75 Sv | old basin geometry |
| Warm western boundary currents | Palantine +3 °C (30–41°N); Kethara +2.9 °C (28–39°S) | continents moved |
| Eastern-boundary upwelling margins | 5 of them; 5 west-coast fog-deserts | coastlines moved |
| Northern Sea Walls overflow | 10.7 Sv/sea, 32 Sv, 1.3 PW | old northern basin; the 3-sea partition does **not** reproduce on the new map (measured: ~6 fragments of 2.5–4.9 M sq mi, not 3 of 5.5–6) — ⚠ **CORRECTED 2026-09-22 (R64-2): it DOES reproduce.** By the three meridional sectors the walled annulus holds 5.64 / 5.92 / 5.21 M sq mi (total 16.77 vs canon 16.5–18.0). The fragment count was an artifact of counting sub-basins and the tiers outside the walls. The overflow *values* (10.7 Sv/sea, 32 Sv, 1.3 PW) remain map-derived and invalid until re-solved. |
| North-coast temperatures | Sironia 11.3/7.4 · Kal Torith 10.6/6.7 · Maris 9.9/6.0 · L/P fjord 9.5/5.8 °C | solved downstream of all the above — **R65-3 (2026-09-22): these figures are from legacy v15, which the legacy VERSION_LOG marks 'superseded — inflated'; no valid solve has produced them. The new-map overflow gives +1.2 to +2.9 °C (derivation 33). ADQ-40.** |
| Temperature profile by latitude | 24.1 at 0° … −5.6 at 80° | land/ocean distribution changed |
| Global mean temperature | ~14.2 °C | depends on land fraction and albedo |
| Sea-ice winter limits | 40–46°N / 41–48°S | depends on the southern heat sink, now ⅓ its size |
| Reef band | 23–29 °C over 17.4% of ocean | SST-derived |
| Global land-mean precipitation | 980.6 mm/yr | map-derived |
| **Köppen split** | A 24.4 / B 41.8 / C 17.4 / D 5.6 / **E 10.8** | E was carried by a Polnaria three times larger |
| **Habitable fraction** | 68.7% ≈ 105 M sq mi | downstream of Köppen |
| Endorheic fraction | ~4.5% of land | basins moved |
| Surface current speeds | median 13, p90 32, WBC 220 cm/s | solved field |

### 3b. `canon_final/02` — the remaining map-derived relief figures

| figure | canon value | note |
|---|---|---|
| Land mean / median elevation | 1,849 ft / 1,054 ft | not yet re-measured on v15/stitch |
| Below 500 ft / above 10,000 ft | 33.2% / 1.21% | hypsometry, not re-measured |
| Mountain belts / dissected upland | 13.66 / 24.88 M sq mi | and their percent-of-land shares move with the new denominator |
| High passes / enclosed valleys | 0.31 / 0.25 M sq mi | same |
| Lakes | 2.62 M sq mi | not re-measured |
| **Ice cap** | 15.10 M sq mi | **already flagged R44-5** — keyed to the old Polnaria |
| Riftlands basin | −250 m ±50 floor, ~630 mi across | authored canon, but its realized extent should be checked |

**Still valid in `02`:** the nine-plate names, the ten boundary types, the
volcanism rule (volcanoes on subduction chains, not sutures), the four Sil
crater depths (authored), and the peak-height chain.

---

## 4. What this changes, in plain terms

1. **There is currently no valid climate description of Cëaroi.** Every
   temperature, rainfall and Köppen figure in canon was solved on the old
   map. The world has topography and bathymetry; it does not yet have a
   climate.
2. **The southern hemisphere is the biggest single change.** Polnaria at
   4.33 M sq mi instead of 14.4 removes most of the southern ice — less
   albedo, less thermal isolation, a weaker cold reservoir. Expect the far
   south to come out **warmer**, the E (polar) Köppen share to **fall**
   sharply, and the habitable fraction to **rise**. Under §2c that is
   positive drift, reported not flagged.
3. **The arid-drift flag (ADQ-33) is still the one to watch.** The land mix
   moved toward arid (Alturëasia +27.5% share, Kethara −38%). Whether that
   shows up as more desert is exactly what the re-run decides.
4. **Two canon claims already survived testing** — the Hadley terminus and
   the northern circumpolar closure. That is evidence the redraw preserved
   the world's large-scale character even as the numbers moved.

---

## 5. What I propose, for acceptance

1. **Mark `canon_final/03` provisionally invalid at the head of the file**,
   listing the surviving figures (winds-from-Ω·a, tides), rather than
   editing forty numbers that are about to be replaced wholesale.
2. **Re-derive the `canon_final/02` hypsometry** from the stitched world —
   cheap, and it closes §3b for the topography layer.
3. **Re-run the climate cascade** on the new map (ADQ-36 — the chain is
   being re-pointed now, not run), then bring the full new-vs-old table back
   for acceptance in one pass rather than piecemeal.

**Nothing in canon has been edited by this audit** beyond the ADQ-37
R_CHAN correction the author directed. Everything else is held.

---

## ⚠ Corrections applied 2026-09-22 (R52-6a, R53, R54)

This audit was written at 08:00 on 2026-09-22. **R51 landed at 09:56 the same
morning, and R53/R54 later the same day.** Three rows in §1 "STILL VALID" were
therefore stale as printed and have been corrected in place above:

- **axial tilt** 21° → **24°** (R51-1)
- **year** 616.5 Ed → **620.0 Ed** (R51-1)
- **mass / gravity** 3.306 M⊕ / 1.215 g → **3.261 M⊕ / 1.198 g** (R53-1)

All three were right *in kind* — they are configuration-derived and do survive
the redraw, which is what this audit was assessing. They were wrong *in value*.

**Two further rows are now superseded for a reason this audit could not have
anticipated** — not the redraw, but the adoption of the calculator as source of
record (R53) and the retirement of the stellar brightening (R54-1):

- the **star** (F3V / 2.310 L☉ / 1.233 M☉ → **F5.6V / 2.215 / 1.220**)
- **insolation** (1,361.2 W/m² = 1.000× Earth → **1,303.9 = 0.958×**)

**This strengthens rather than weakens the audit's central finding.** It sorted
canon by provenance and concluded that `canon_final/03` was invalid because it
was map-derived. It is now invalid *twice over* — map **and** star.
