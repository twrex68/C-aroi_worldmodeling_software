# Author ruling R19 — hills, rough country and badlands are VARIANCE on the local mean

**Given 2026-09-19** in the S6 session, correcting the calibration proposal's rough-country
treatment. Chain: ... R17 -> R18 -> R19.

## R19-1 — Roughness classes are local-relief amplitudes, not an elevation band

Hill/rough/badlands terrain is a description of **variation in the local topography**,
riding on whatever the local mean elevation is:

| class | variance about the local mean |
|---|---|
| hills | **±100 m** |
| rough country | **±150 m** |
| badlands | **±200 m** |

The variance is **random and varied off the local mean** — texture, not a plateau at a
fixed height.

**Author's example (verbatim in substance):** if the plains rise from sea level to, say,
1,500 m toward interior mountains whose ridges average 5,000 m with peaks to 6,000 m, the
foothills there are an area varying **1,400–1,600 m above sea level**, abutting true
mountains at 5,000+ m.

## R19-2 — What this supersedes

- The reading of the constants table's "Foothills / rough country ~1,680 m" as an absolute
  hill height: that line described a typical absolute magnitude and is **superseded as a
  cap or assignment**. Hill country near high terrain sits high; near the coast it sits low.
- Derivation 11/18's hill relation `plain + (1680 − plain) · hill_density` for any v12+
  height work: v12 computes a **local base-mean field** and applies the class variance as
  seeded random texture on it. Hill *density* still shapes texture wavelength/character
  (R7-3 spirit); the R7-6 roughness continuum maps onto the 100→150→200 m amplitude scale.
- Nothing else moves: the mountain anchors (R18-1), micro-ranges (R18-2), lone caps, pass
  and valley semantics, margins, and the R8/R15-4/R6-1 tapers are unchanged.

## Implementation consequence flagged with the ruling (not a new ask)

The author's example has base means reaching ~1,500 m against major ranges; the current
apron relation clips its rise at plain + 800 m (~1,100 m). The v12 base-mean field will
therefore let the mountain-approach rise scale with the adjoining range's magnitude so
foothill bases like the example are attainable; the resulting profiles are part of the
same visual sign-off (ADQ-3) — if the cross-sections look wrong, the author says so there.
