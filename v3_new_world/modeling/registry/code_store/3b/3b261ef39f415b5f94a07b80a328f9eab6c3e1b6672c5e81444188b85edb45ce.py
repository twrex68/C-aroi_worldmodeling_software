import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")

def apply(path, reps):
    s = io.open(path, encoding='utf-8').read()
    n = 0
    for a, b in reps:
        if a in s:
            s = s.replace(a, b, 1); n += 1
        else:
            print(f'  NOT FOUND in {path}: {a[:60]}')
    io.open(path, 'w', encoding='utf-8').write(s)
    print(f'{path}: {n}/{len(reps)}')

# --- the planetary reference's polar-band prose and tables (D05) -------------
apply('reference/CEAROI_PLANETARY_REFERENCE.md', [
("The midnight-sun band begins at **67.9°** rather than the geometric 69°, while polar night does not begin until **70.1°** — a 2.2°-wide ring of latitude where the sun rises on every day of the year but never fails to set even at midwinter.",
 "The midnight-sun band begins at **64.9°** rather than the geometric 66°, while polar night does not begin until **67.1°** — a 2.21°-wide ring of latitude where the sun rises on every day of the year but never fails to set even at midwinter. *(**D05 re-derived at 24° obliquity, 2026-09-22**; superseded: 67.9° / 70.1°, which were 21°-derived. Both bands moved equatorward by exactly the 3° change in tilt; the ring's width is set by refraction alone and did not move. Evidence: `rf1/polar_bands_20260922_v1/`.)*"),
("| 67.9° | 28.00 h | 14.46 h | 4.21 h | 23.79 h | 5.5 |\n| 70.1° | 28.00 h | 14.51 h | 0.23 h | 27.77 h | 6.2 |",
 "| ~~67.9°~~ | 28.00 h | 14.46 h | 4.21 h | 23.79 h | 5.5 |\n| ~~70.1°~~ | 28.00 h | 14.51 h | 0.23 h | 27.77 h | 6.2 |\n\n⚠ **The two struck rows are 21°-derived band starts, superseded by D05 (2026-09-22): the midnight-sun band now begins at 64.9° and polar night at 67.1°.** The remaining rows are ordinary latitudes and stand. The daylight columns at the NEW band latitudes have not been recomputed — flagged, not silently rescaled."),
("| 67.9° | 4.7 Ed = 4.1 ld | 0.0 Ed = 0.0 ld |\n| 70.1° | 93.3 Ed = 79.9 ld | 0.0 Ed = 0.0 ld |",
 "| ~~67.9°~~ | 4.7 Ed = 4.1 ld | 0.0 Ed = 0.0 ld |\n| ~~70.1°~~ | 93.3 Ed = 79.9 ld | 0.0 Ed = 0.0 ld |\n| **64.9°** *(new band start)* | 0.0 Ed | 0.0 Ed |\n| **67.1°** *(new polar-night start)* | **84.2 Ed** | 0.0 Ed |\n| **70.0°** | **129.8 Ed** | **94.2 Ed** |"),
])

# --- 02 geology: the relief ceiling ------------------------------------------
apply('canon_final/02_geology_and_tectonics_NARRATIVE.md', [
("A 1.215 g planet cannot hold up an Earth-normal Everest: rock fails under its own weight sooner, and gravity alone caps a sustainable peak at 25,128 ft.",
 "A **1.198 g** planet cannot hold up an Earth-normal Everest: rock fails under its own weight sooner, and gravity alone caps a sustainable peak at **25,475 ft**. *(R53-1, 2026-09-22; superseded: 1.215 g, 25,128 ft. The ceiling ROSE with the lower gravity, so the approved terrain sits further below it and needs no re-run.)*"),
])

# --- 05 biology narrative: flight --------------------------------------------
apply('canon_final/05_biology_and_ecosystems_NARRATIVE.md', [
("A creature that can fly on Earth can fly here at almost exactly the same airspeed (a factor of 1.024), but burn",
 "A creature that can fly on Earth can fly here at almost exactly the same airspeed (a factor of **1.016**; *superseded 1.024*), but burn"),
])

# --- 01 narrative: the daylight ring ------------------------------------------
s = io.open('canon_final/01_planet_and_system_NARRATIVE.md', encoding='utf-8').read()
a = "opens a 2.2°-wide ring of latitude (67.9° to 70.1°) where the sun rises every day of the year but never quite fails to set at midwinter"
b = ("opens a 2.21°-wide ring of latitude (**64.9° to 67.1°**) where the sun rises every day of the year "
     "but never quite fails to set at midwinter *(D05 re-derived at 24°, 2026-09-22; superseded: 67.9° to 70.1°, 21°-derived)*")
if a in s:
    io.open('canon_final/01_planet_and_system_NARRATIVE.md', 'w', encoding='utf-8').write(s.replace(a, b, 1))
    print('01 NARRATIVE daylight ring: 1/1')
else:
    print('  01 NARRATIVE ring NOT FOUND')

# --- flag the v13 star document as the prior-work find -----------------------
p = 'canon_final/CEAROI_STAR_AND_CLIMATE_v13.md'
s = io.open(p, encoding='utf-8').read()
NOTE = """
---

## ⚠ Status note added 2026-09-22 (S10, R54)

**This document was found AFTER the S10 star analysis was done, not before it.
That is a master-prompt §3a failure by the integrator and is recorded as such.**

What it means for R54:

- **R54-1 RESTORES a decision the author had already made here on 2026-09-14**,
  not a new one. This document already supplies F5.6V / 1.220 M☉ / 2.215 L☉ and
  already states that the F3V / 2.310 regime "is retired". Canon reverted to
  F3V at some point after; today's switch puts it back.
- **It independently corroborates the S10 work**: insolation 1,305.0 W/m² =
  0.9587× Earth (S10 got 1,303.9 = 0.958× at a = 1.5205); CO₂ 565 ppm and the
  full atmosphere; and the mechanism — *"lower insolation with more greenhouse
  gives a flatter equator-to-pole gradient"* — which S10 re-derived from
  scratch.
- **Its OLR intercept A = 193.30 W/m²** for the new star sits close to S10's
  independently computed **195.88** at albedo 0.31 (this document uses 0.31506).

**Two things it leaves open, which S10 does not settle either:**

1. **The greenhouse number has CHANGED in the author's own sheet.** This
   document records the supplied value as **1.05**; the planet tab supplied on
   2026-09-22 reads **1.15**. That is a change, not a transcription error, and
   the two are not interchangeable.
2. **§3's reading was never confirmed** — it says "Confirm before this is
   locked," and it was not. Its adopted reading (ii), *greenhouse = multiple of
   Earth's FLUX ratio*, gives 1.05 × 1.653 = 1.736 and lands on the old 14.20 °C
   target. **But that reading does NOT reproduce the current sheet**: 1.15 ×
   1.653 = 1.901 implies a surface temperature near 21 °C, whereas the sheet
   itself prints **286 K = 13 °C**. The reading that DOES reproduce the sheet
   exactly is *greenhouse = multiple of Earth's temperature INCREMENT*
   (1.15 × 30.43 K = 35.00 K above T_eq 251.00 K = 286.00 K).

**So the convention is still open, and the two candidate readings differ by
about 8 °C in global mean.** It is the single largest unresolved number in the
climate chain and must be settled before the cascade runs.
"""
if 'Status note added 2026-09-22' not in s:
    io.open(p, 'w', encoding='utf-8').write(s + NOTE)
    print('v13 star doc: status note appended')
