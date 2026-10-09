# Author ruling R23 — ±3% naturalness, elevated interior plains, coastal cliffs

**Given 2026-09-19** in the S6 session (response to the v12.2 delivery).
Chain: ... R21 -> R22 -> R23.

## R23-1 — Rounded authored numbers carry ±3% variance (standing, cross-cutting)

Whenever the author gives a rounded number, read it as **±3% variance unless explicitly
stated tighter**. Things should have a natural feel: exact numbers, outside the occasional
coincidence, read as fake. Implementation: deterministic per-feature jitter within ±3% of
every authored magnitude (envelopes, tier caps, offsets, drops), seeded for
reproducibility. Propagated to the master prompt (§5 Numbers) per its §10.

## R23-2 — Base plain variance: elevated interiors

Non-mountain topography varies before erosion. Some areas of continental interior are
**elevated, with base plains anywhere from 800–1,500 m**. Implementation: seeded regional
plateau patches in interior land (far from coast), smooth-edged, coverage an implementation
choice reviewed on renders; everything that rides the base (hills ±100, margins, lake
levels) rides the elevated base automatically — upland lakes emerge naturally.

## R23-3 — Coastal cliffs

**3–5% of each continent's coastline, randomly distributed**, are cliff coasts with
**100–300 m drops to the sea.** Excluded: coast adjacent to fjords, channel mouths and lake
seals (drawn water features keep their intended shores).

## R23-4 — v12.2 accepted as a read of the drawn terrain; ADQ-14 stands

"Other than that this looks like a good read and representation of the drawn terrain."
The ADQ-14 envelope numbers stand (now ±3%-jittered per R23-1); v12.3 adds R23-2/R23-3 and
the jitter, and is otherwise the accepted v12.2 interpretation. LP-45 remains the one open
one-liner (interim: two normal lones).
