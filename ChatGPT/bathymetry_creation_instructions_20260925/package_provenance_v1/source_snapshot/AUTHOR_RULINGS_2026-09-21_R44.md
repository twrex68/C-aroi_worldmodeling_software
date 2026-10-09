# Author rulings — 2026-09-21 (R44)

Recorded by the integrator (S9). Authority: the author's session answers of
2026-09-21 to the Q1–Q7 round following R43.

Author verbatim:

> *"Q1 B
> Q2 1 hotspot confirmed, farhold fain swap confirmed, transposition error on
> my end
> Q3 show me a gazetteer with these to confirm
> Q4 yes, replace, this was a new mapping exercise
> Q5 A
> Q6 explain the difference in A and B
> Q7 whats needed for titha layout?"*

---

## R44-1 — ADQ-21 AUTHORED: reading (b), the arc sets coexist

**R42-2 named the arcs THAT HAVE ISLANDS. The old margin trenches survive as
arcs without island chains.**

- **ARC-01 Deep Channel, ARC-02 Anasura, ARC-03 Isles of Fain** (R42-2) are
  the **island-bearing** arcs.
- `canon_final/02`'s **B3 Ostral** (Kethara east), **B10 Kethara** (Kethara
  west), **B5 Austral** (southern continent south coast) and **B7 Boreal**
  (northern coastal uplift + volcanics) **stand** as continental cordilleras
  — Andean-type arcs with no offshore island chain, which is why R41's
  island table could not have surfaced them.
- Nothing already built is discarded. `guidelines/L2`'s 5-arc list (Kethara
  ×2, LP west, Alturëasia, Kal Torith) is **superseded** — it disagreed with
  `canon_final/02` before R42-2 existed.

**(impl)** The three canonical deeps **−12,000 / −11,800 / −11,500 m**
(R43-3) are sited on the surviving B-list subduction margins — B3 Ostral,
B10 Kethara, B5 Austral, B7 Boreal are the candidate set, and R43-1 has
already removed the LP margin from contention (relict scar only). **Which
three of the four** carry the canonical depths is the remaining siting
question, now a narrow one → **ADQ-30**.

## R44-2 — ADQ-22 PART-AUTHORED: one hotspot; the Farhold/Fain swap confirmed

- **Hotspot count: ONE.** The Farhold (Titha) track is the only hotspot.
  `guidelines/L2`'s three (Meridian Isles, Kethara interior swell, Southern
  Ocean seamounts) are **superseded**.
- **LP-ISL-097 moves from the Farhold Islands to the Isles of Fain** —
  *"transposition error on my end"*. Realized in
  `island_gazetteer_authored_v2.json` (append-only; the row carries a
  `group_history` entry with the authority and the geometric evidence). v1
  preserved.
- **Consequence — ARC-03 is re-fitted as a FOUR-member arc**
  (`rf1/r44_arcs_and_areas_20260921_v1.json`):

  | | members | chain length | bearing | straightness |
  |---|---:|---:|---:|---:|
  | ARC-03 before | 3 | 3,511 km | 210.1° | 0.989 |
  | **ARC-03 after** | **4** | **4,299 km** | **022.1°** | **0.956** |

  Still a textbook linear arc; the new member extends it ~800 km north and
  swings the trend. **The trench pairing in annex stage B keys off the new
  fit, not the old one.**

**STILL OPEN in ADQ-22:** the **Farhold track direction** was not answered.
The measured candidate stands unconfirmed — principal limb of 14 members on
bearing **041.9°**, Titha the young active end, islands older to the NE,
with the recorded caveat that size does **not** grade with distance
(correlation −0.364). The swap does not change that fit (LP-ISL-097 was
already rejected as off-track at 1,782 km cross-track).

## R44-3 — ADQ-24: confirmation gazetteer DELIVERED

> *"show me a gazetteer with these to confirm"*

Published **`Review/overlays and ai output/world_islands_confirm_plate_v1.png`**
(`c1_worldisland_confirm_v1.py`): all six world-ocean bodies cropped from
**the author's own drawn map** (`Cëaroi New World Map flat no grid.png`,
8192×3848 — the R16 registration frame, which maps onto the 481×1024 world
frame at exactly 8×), every panel the same 11° window at ×3 so size and
isolation compare directly. Fill-in table appended to
`AUTHOR_GAZETTEER_TABLES.md`.

**What the drawn art shows:** both unledgered bodies are **drawn islands
with proper coastlines**, not registration noise — UNLEDGERED-A
(+2.63°, 12.96°E, 192 cells, ~307,000 sq mi) is plainly an island, and it is
**17× larger than W-ISL-03/04, which ARE ledgered at 11 cells each**. Areas
cross-check against the round-1 gazetteer to within ~1–4% on the four
ledgered bodies, so the measurement is sound.

**ADQ-24 stays open pending the author's confirm**, but on the evidence the
open question is narrowing from *do they exist* to *what are they called and
what geology do they carry*.

## R44-4 — ADQ-27 AUTHORED: per-continent areas REPLACED

> *"yes, replace, this was a new mapping exercise"*

`canon_final/02`'s "Named terrestrial continents (v3)" list is **replaced**
by the measured mainland areas (area-preserving measurement of the frozen
partition, `rf1/land_attribution_20260921_v1.json`). Canon updated in place.

| continent | new | old | Δ | | continent | new | old | Δ |
|---|---:|---:|---:|---|---|---:|---:|---:|
| Lishan & Palantine | **35.05** | 25.0 | +40% | | Kethara | **13.01** | 20.8 | −37% |
| Ulthwain + Arisca | **22.24** | 16.9 | +32% | | Kal Ushar | **7.31** | 7.5 | −2% |
| Karas Guran | **20.96** | 26.3 | −20% | | Kal Torith | **3.44** | 2.2 | +56% |
| Ela Tarëm | **19.14** | 13.1 | +46% | | Sironia | **1.70** | 2.2 | −23% |
| Alturëasia | **16.97** | 13.1 | +30% | | Maris | **1.66** | 2.2 | −24% |

**Note: Lishan & Palantine is now the largest continent**, not Karas Guran —
the old list's "largest" tag moves.

**Accounting correction (integrator).** R43-5 quoted the world total as
**154.27 M sq mi**; that covered the **eleven sheets only** and silently
omitted the world-only islands. With them (**0.86**) the total is:

> mainland **141.48** + islands of the ten sheets **8.46** + Polnaria
> **4.33** + world-only islands **0.86** = **155.13 M sq mi = 28.9%**
> (+1.6% on the old 152.66 / 28.5%, inside R23's ±3%).

## R44-5 — ADQ-28 AUTHORED: option (a), the drawn Polnaria sheet is the truth

Polnaria takes its measured **4.33 M sq mi**; canon's ~14.4 M sq mi is
**pre-redraw and superseded**. Canon updated in place (both the continent
list and the "S ice sheet" landmark line).

**Derived figures now needing RE-DERIVATION, not rescaling** (master prompt
§5 — when a constant changes, sweep what depends on it and say which moved):

- **ice cap 15.10 M sq mi** — keyed to a 14.4 M sq mi Polnaria. Not rescaled
  here, because it is not a ratio: it must come from the measured Polnaria
  plus the `glacial_overlay_20260920_v1` shares and the northern shields, at
  the L6/L7 pass. Flagged in canon.
- **every percent-of-land in the Relief set** (mountain belts 8.95%,
  dissected upland 16.3%, passes 0.20%, enclosed valleys 0.17%) — their
  absolute M sq mi stand; their shares move with the new denominator.
- **L4/L6 consequence to watch:** Polnaria is the southern heat sink, and a
  4.33 M sq mi ice continent is a materially different boundary condition
  from a 14.4 M sq mi one. The circumpolar current, the southern ice-albedo
  term and the 0 °C isotherm all read off it.

## R44-6 — Q6 and Q7 ANSWERED BY THE INTEGRATOR (still open decisions)

- **Q6 (ADQ-29)** — the difference between options (a) and (b) was explained
  in session; the decision remains open.
- **Q7 (ADQ-25)** — what a Titha layout needs was listed in session; the
  layout itself remains the author's to dictate (R15-5).

---

**Still open after R44:** ADQ-22 (Farhold **track direction** only), ADQ-24
(confirm the two islands, then name + geology), ADQ-25 (Titha layout),
ADQ-26 (deferred, R43-4), ADQ-29 (re-stitch decision), the new **ADQ-30**
(which three margins carry the canonical deeps), and gazetteer round 2
(28 plates out, R43-6).
