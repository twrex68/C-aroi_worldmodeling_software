# Author rulings — 2026-09-22 (R52)

Recorded by the integrator (S10). Authority: the author's session statements
of 2026-09-22, answering the three S10 gates (G1–G3) in
`CEAROI_S10_PLAN_2026-09-22.md` §0.

Author verbatim:

> *"A, explanation is the lesser density due to a lower fraction of heavier
> metals above silicon in cearois crust, enough to account for that
> difference and keep numbers in line and explain some other features of the
> world and culture related to metallurgy."*

> *"for adq 39 the recorded explanation is that the crust is comparitively
> metal poor to earth on frequency, the size of cearoi means likely more
> absolute or equal crustal and core/mantel metal, but it's less by
> percentage. More of the planets metal is in the core then the crust
> proportionally then earth as well, giving cearoi a magnetic field ~1.2x
> earths strength leading to more active auroras. Additionally Illiriac
> isotopes of metals do not drift lower then the upper mantel due to their
> properties and are not present in the core.*
>
> *Any portion of this written explanation that does not support the numbers
> (size, gravity, rockiness, ocean, etc) is to be handwaved, this is one of
> the areas the harder sci fi drops and the softer scifantasy takes over"*

> *"re-derive and note that updates will need to be made after full climate
> pass and sign off"*

Plus: R47 hold scoped to **the ocean solve only**; ADQ-38 proposal 1
**accepted as "mark the file head"**; proposal 3 accepted as **"one pass,
plus an early habitability read."**

---

## R52-1 — ADQ-39 RESOLVED: option (a), licence ACCEPTED, with an authored cause

The planetary block stands **exactly as written** — M 3.306 M⊕ · R 1.650 R⊕ ·
g 1.215 g. Nothing downstream moves. The map scale is safe.

**The author supplied a physical cause rather than taking bare licence:** the
lower density comes from **a depleted fraction of elements heavier than
silicon** — the metals. This is a real mechanism and it was quantified before
being recorded, per §3c.

**What the mechanism actually buys**, on Zeng et al. (2016)
`R/R⊕ = (1.07 − 0.21·CMF)·(M/M⊕)^(1/3.7)` at M = 3.306 M⊕:

| CMF | radius | canon excess over it |
|---|---:|---:|
| 0.36 (canon's own) | 1.3738 R⊕ | +20.1% |
| 0.20 | 1.4202 R⊕ | +16.2% |
| 0.10 | 1.4492 R⊕ | +13.9% |
| **0.00** (coreless silicate) | **1.4782 R⊕** | **+11.6%** |

- Metal depletion **closes 37.8% of the gap** (0.1044 of 0.2762 R⊕).
- A **residual +11.6% remains licence** even at zero core.
- The canon radius implies **CMF = −0.592** — *no rocky solution exists at
  any composition*, which is precisely why this is a licence call and not a
  parameter to be tuned.
- Bulk density: canon **4.058 g/cm³**; CMF 0.36 would give 7.030; coreless
  5.643. Earth 5.513, Mars 3.933.

### R52-1a — The authored explanation, as the author states it

Recorded in the author's own terms, and this is the version that goes to canon:

1. **The crust is metal-poor by FREQUENCY, not in absolute terms.** Cearoi's
   size means its absolute crustal and core/mantle metal is likely **equal to
   or greater than** Earth's; what is lower is the **percentage**. This is the
   distinction that makes the metallurgy consequence work -- a smith is limited
   by ore concentration, not by planetary inventory.
2. **The partition is core-heavy.** Proportionally **more of Cearoi's metal
   sits in the core rather than the crust** than is the case on Earth.
3. **The magnetic field runs ~1.2x Earth's strength**, giving markedly more
   active auroras.
4. **Illiriac isotopes do not drift below the upper mantle** -- their own
   properties keep them there -- and **illiriac is absent from the core.**

### R52-1b — Where the licence does the work, stated openly

> *"Any portion of this written explanation that does not support the numbers
> (size, gravity, rockiness, ocean, etc) is to be handwaved, this is one of
> the areas the harder sci fi drops and the softer scifantasy takes over"*

**This is an authored seam, declared in advance, not a defect.** It is recorded
precisely so the seam's location is known and nobody -- author, integrator, or
a later session -- mistakes it for an unnoticed error. The seam sits in exactly
one place:

- **Item 2 pushes against the density account.** Concentrating more metal into
  the core *raises* CMF, and a higher CMF gives a *smaller* radius -- the
  opposite direction from the 4.058 g/cm3 the canon block needs. Item 1 (a
  low-percentage, metal-poor crust) and item 2 (a core-rich partition) are a
  coherent pair for **magnetism**, and they are the right story for
  **metallurgy and aurora**; they are not the mechanism that produces the low
  bulk density. **The bulk density is the handwave.** Everything else stands on
  it rather than deriving it.
- **Working in the licence's favour:** a ~1.2x field is *consistent* with the
  1.15 atm surface pressure canon already carries -- stronger magnetospheric
  shielding means better atmospheric retention over geological time. That is a
  genuine supporting consistency, not a rationalization.
- **Item 4 carries no tension at all.** Illiriac confined to the upper mantle
  and crust, absent from the core, is a section-2a material statement that
  costs the physical model nothing and tells the setting track exactly where
  illiriac can and cannot be found.

**(impl)** Documented plainly in `canon_final/01` and
`reference/CEAROI_PLANETARY_REFERENCE.md` (D12) as an accepted licence with a
named cause, a stated residual, and **the seam marked** -- so it is never
re-discovered as a bug. The "internally consistent three ways" claim is
replaced: those checks were **arithmetic, not physical**. The metallurgy,
aurora and illiriac-depth consequences are **flagged to the setting/culture
track as authored hooks**, not written there by this track (R14 boundary).

## R52-2 — G1: the R47 hold covers THE OCEAN SOLVE ONLY

Plan steps **0–5 may run now** — configuration re-derivations, bed v6,
synthetic fixtures, passage contracts, the input graph, the adapters. None of
them solves the ocean.

**Gate A stands.** The repaired package is presented as one piece — bed v6
accepted, fixtures green, contracts applied and tested, input graph live,
adapters built — and **the author releases the hold before any ocean run.**
The audit does not release it and the integrator does not release it.

## R52-3 — ADQ-38 proposal 1 ACCEPTED: mark the file head

`canon_final/03` takes **one header block** stating that the file was solved
on the pre-redraw map and is provisionally invalid, listing the figures that
survived independent testing — **the Hadley terminus (20.8–21.3°), the
westerly maximum (42.5°), the northern circumpolar closure (above +55°), and
R_CHAN = 0**. Forty individual numbers are **not** edited; step 9 replaces
them wholesale.

## R52-4 — ADQ-38 proposal 2 ACCEPTED, with a standing rider

> *"re-derive and note that updates will need to be made after full climate
> pass and sign off"*

`canon_final/02`'s hypsometry is re-derived **now** from
`world_stitch_20260921_v1` — land mean/median, elevation band fractions,
mountain-belt and dissected-upland areas, passes/valleys, lakes, ice cap. It
is **measurement of already-approved terrain**: R40 heights and the stitch are
not touched.

**The rider is standing and applies to every figure the re-derivation
produces:** these values are **provisional pending the full climate pass and
its sign-off**, and are marked as such in canon. Specifically, the **ice cap**
cannot be final before the climate run — 15.10 M sq mi was keyed to the old
Polnaria, and its replacement depends on the temperature field, not on
topography alone. Any figure with a climate dependency is re-visited in the
step-9 table rather than being treated as closed.

## R52-5 — ADQ-38 proposal 3 ACCEPTED as modified: one pass + an early read

Full new-vs-old acceptance arrives in **one table at the end** of the
cascade. **In addition**, immediately after step 6 (the friction-sensitivity
ocean solve), the author receives a short **§2b plain-language habitability
read on the ocean result alone** — what it does to the northern coasts —
**so the ridge decision is not the first thing heard about it.**

This is an acceptance style, not a run authorization. Gate A still governs.

---

## R52-6 — Two integrator findings recorded at the same time

**(a) `CEAROI_CANON_VALIDITY_AUDIT_2026-09-22.md` §1 is stale in two rows.**
It was written at 08:00; **R51 landed at 09:56** the same morning. Its "still
valid" table prints **axial tilt 21°** and **year 616.5 Ed**. Both are
superseded — **24°** and **620.0 Ed**. The rows are right in kind (tilt and
year are configuration-derived and do survive the redraw) and wrong in value.
Corrected in place, with the supersession marked.

**(b) D3 — the 3 km radius discrepancy is still open.** `canon_final/01`
states **10,512 km**; `cearoi_metric_v1.py` carries **`RADIUS_KM = 10509.0`**
(= 6,530 mi, from `CEAROI_V3_CONSTANTS.md`), and **every distance in the
build derives from the latter**. 0.03% — physically nothing, but canon and
the build disagree about the size of the planet, and the mismatch has been
logged since the stage-A reconciliation without being closed. Pinned as part
of D12 while the planetary reference is open; a one-line author call on which
figure is authoritative closes it.

---

**Open after R52:** ADQ-31 (W-ISL-03/04), ADQ-32 (ARC-02 / Sana Ger), ADQ-33
(arid drift — decided at the L6/L7 gate, step 9), ADQ-26 (PASS-NORTH —
deferred to the sea/climate runs), **D3** (which radius is authoritative),
**Gate A** (release of the R47 ocean-solve hold), and **gate 10**
(bathymetry appearance sign-off, due with bed v6).
