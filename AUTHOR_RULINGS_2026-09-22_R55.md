# Author rulings — 2026-09-22 (R55)

Recorded by the integrator (S10). Authority: the author's session statements
of 2026-09-22.

Chain: R51 → R52 → R53 → R54 → **R55**.

> *"1.05 and 1.15 were tunes. run those and 1.1 so we settle at the right
> temperature and gradient to satisfy habitability goals."*
> *"lock 1.05 and proceed"*

---

## R55-1 — GREENHOUSE LOCKED AT 1.05 × Earth's

**The greenhouse is 1.05 × Earth's 33.4 K temperature increment**, giving a
design global mean of **13.77 °C** (airless −21.3 °C + 35.07 K).

**The convention is settled and must be stated wherever the number appears:**
the multiple is applied to Earth's greenhouse **temperature increment
(≈33.4 K)**, *not* to a flux ratio. This resolves the ambiguity
`CEAROI_STAR_AND_CLIMATE_v13.md` §3 left open and never had confirmed. Its
adopted reading (ii) — the flux ratio, 1.05 × 1.653 = 1.736 — is **withdrawn**;
the figures in that document's §4 and §5 rest on it and are superseded.

The authority for the convention is the standing v3 build method,
`Claude outputs/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md` §4.5/6/7:

> *"A bisected to the canon global mean **13.9 °C** (= airless −21.3 °C +
> **1.05× Earth's 33.4 K greenhouse**)"*

**Superseded: the 1.15 that appears on the supplied planet tab.** It was a
tune, not a datum — and the tab is self-inconsistent on it: its own printed
**286 K** follows from 1.05 (251.00 + 35.07 = 286.07 ✅) and not from 1.15
(which gives 289.41 ✗).

## R55-2 — Why 1.05 and not 1.10 or 1.15

`c1_greenhouse_tunes_v1.py` → `rf1/greenhouse_tunes_20260922_v1/`, scored
against the R53-6 target. All three tunes, same model, same constants:

| g | mean | equator | 60° | pole | drop | 0 °C iso | LP north | albedo |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **1.05** | **13.77** | 23.57 | 2.97 | −3.68 | 20.60 | 68.1° | **1.60** | 0.3017 |
| 1.10 | 15.44 | 24.98 | 4.99 | −1.25 | 19.99 | 76.6° | 3.70 | 0.2964 |
| 1.15 | 17.11 | 26.50 | 6.86 | 0.90 | 19.65 | 85.9° | 5.63 | 0.2933 |

- **T1 (mean ≈13.9):** only 1.05 passes. 1.10 is +1.5 °C warm, 1.15 is +3.2 °C.
- **T3 (tropics 2–4 °C below Earth's ~25):** 1.05 gives a tropical mean of
  **21.50** (−3.5, squarely in band); 1.15 gives 24.49 (−0.5) and **loses the
  "cooler, less extreme tropics" character entirely**.
- **T5 (Scandinavian north of LP):** all three pass; 1.05 at +1.60 °C.

**Also recorded — the model's own Bond albedo comes out 0.293–0.302 against the
authored 0.31**, which is the R53-4 comparison and confirms the R54-3
prediction that the realized albedo would fall on the smaller Polnaria.

## R55-3 — The greenhouse is the MEAN knob, not the gradient knob

Moving g from 1.05 → 1.15 shifts the **mean by 3.34 °C** but the **gradient by
only 0.95 °C**. **No greenhouse tune can fix the gradient**, and all three come
out flatter than the T2 target of 21–25.

The gradient knob is the transport **D**. Swept at g = 1.05:

| D_mid | equator | 60° | drop | 0 °C iso | LP north | T2 | T5 |
|---:|---:|---:|---:|---:|---:|---|---|
| 0.70 | 24.74 | 0.80 | 23.94 | 61.6° | −0.97 | PASS | **FAIL** |
| 0.75 | 24.37 | 1.50 | 22.87 | 63.2° | −0.15 | PASS | **FAIL** |
| **0.80** | **24.03** | **2.12** | **21.92** | **65.0°** | **+0.59** | **PASS** | **PASS** |
| 0.88 (spec) | 23.57 | 2.97 | 20.60 | 68.1° | 1.60 | **flat** | PASS |

**D_mid = 0.80 is adopted PROVISIONALLY**, pending the ocean-coupled run. The
build spec's 0.88 over-flattens against T2.

## R55-4 — A structural finding: T2 and T5 oppose each other, and the ocean is the answer

**Flattening enough to keep LP's north habitable over-flattens the global
gradient; steepening to hit the gradient target freezes the north.** Only
D_mid ≈ 0.80 satisfies both, and only just — LP north at +0.59 °C sits at the
very bottom of the Scandinavian band.

This is not a model defect. It is why the world's design calls for **ocean**
heat delivery to the north: the build spec's own 2-D step adds "maritime
high-latitude warming", and R45 calls the northern warm-water gating a
**designed habitability feature**.

**Consequence for D08.** The ridge experiment now has a concrete job with a
number attached: it must buy the north enough warmth that **D_mid can sit
nearer 0.70–0.75, where the global gradient is right.** The ridge is therefore
load-bearing, and R51-4's ordering — (a) friction, then (c) thermal — is
testing the right thing.

**And a note on canon's own profile:** the invalid-but-intent-bearing canon
profile (equator 24.14, 60° 1.10, drop 23.0, isotherm 62.2°) reproduces almost
exactly at **D_mid ≈ 0.70**, which fails T5 in the atmosphere alone.
**Canon's stated profile and canon's stated Scandinavian north have always
implied ocean heat transport; they were never consistent without it.**

## R55-5 — Method record

The model implements the **design recipe** (`CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md`
§4.5/6/7) rather than a fresh construction — latitude-dependent D, smooth-ramp
ice-albedo 0.29→0.50 centred at −2 °C, S₀ 1303.9, obliquity 24°, B 2.09, A
bisected to the target mean. Validated five ways, including a **regression
check against the dense-solve implementation it replaced (worst deviation
0.0042 °C)**.

**Two defects were found and fixed during the run, both recorded in the script:**

1. **scipy's `lu_solve` segfaulted** on this host after tens of thousands of
   calls (scipy 1.18.1, reproduced). Replaced with a cached explicit inverse —
   safe here because B = 2.09 on the diagonal makes the operator strictly
   diagonally dominant.
2. **A concurrent background run of the superseded code path clobbered the
   report**, overwriting the complete artifact with a pre-sweep version. Caught
   by inspecting the file rather than assuming the write. That run also served
   as an **independent confirmation** — it reproduced every printed digit.

**Declared implementation choices the spec does not pin:** the D(lat)
transition shape (smoothstep, 10°–45°) and the ice-albedo ramp half-width
(5 °C). Held identical across every run, so comparisons are matched; absolute
values carry that uncertainty.

**Caveats:** annual-mean and zonal, no seasonal cycle; the LP figure is
zonal-mean air temperature **before** the elevation lapse (lowers it) and
maritime warming (raises it); no precipitation, so **T3's desert-extremity half
and T4's Köppen test are NOT evaluated.**

---

**Open after R55:** D_mid's final value (at the ocean-coupled run); T4 and the
precipitation half of T3 (at L6/L7); and from R52–R54 — ADQ-31, ADQ-32,
ADQ-33, ADQ-26, **Gate A**, and gate 10.
