# Author rulings — 2026-09-22 (R59)

Recorded by the integrator (S10). Chain: R51 → … → R58 → **R59**.
Author: *"proceed"* — F02.

---

## R59-1 — F02 CLOSED: passage contracts are now APPLIED, not merely loaded

R42-1's rule reads *"L4 consumes THIS, not the raster cells at this
location"*. Until now the port **loaded** the Minith contract, reported it,
and then solved on the raster anyway — which the audit named as F02.

**`cearoi_passages_v1.py`** makes contracts first-class solver inputs: a
schema (id, position, sill depth, passable width, water bodies, authority),
resolution-independent location of the passage on any consuming grid,
measurement of the raster's own cross-section, and an override that rescales
the channel so it carries the **contracted** cross-section

    A_contract = passable_width_km × 1000 × sill_depth_m

**`test_passages_v1.py`** proves it at three resolutions, which is what the
audit actually asked for (*"Test at every consuming resolution"*).

## R59-2 — What the test found, which is the reason the contract exists

**The raster's own answer for Minith is not stable under regridding:**

| grid | cell N-S | raster width | raster cross-section | scale applied | result |
|---|---:|---:|---:|---:|---:|
| 481×1024 | 64.4 km | 322 km | 18,482,204 m² | ×1.623 | 30,000,000 |
| 240×512 | 129.0 km | 387 km | 21,860,918 m² | ×1.372 | 30,000,000 |
| 160×256 | 193.5 km | 581 km | 45,764,579 m² | ×0.656 | 30,000,000 |

**The raster varies by a factor of 2.5 across resolutions, and the correction
changes SIGN** — at the finest grid the contract *opens* Minith, at the
coarsest it *restricts* it. Without the contract, the exchange through Minith
depends on which grid you happen to solve on. With it, the cross-section is
30,000,000 m² at every resolution.

**And the direction is counter-intuitive, which is why it had to be measured
rather than eyeballed.** At the solver's own resolution the raster is **4×
too wide** (322 km against the contracted 60) but **10× too shallow** (16–150 m
against a 500 m sill). Depth wins: **the authored throat carries MORE exchange
than the resolved cells, not less** — ×1.623.

**Declared choice.** The contract fixes the TOTAL cross-section; how it is
distributed across the channel's cells is not pinned by any source. The module
scales every channel cell by one factor, preserving the raster's relative
shape. Concentrating the whole section into the row nearest the contract
latitude was rejected because at coarse resolution it makes the answer depend
sharply on where a row boundary happens to fall.

## R59-3 — Stale self-description corrected in the port

Wiring F02 in exposed that the port's own banner and docstring had drifted
badly from what it does. They still announced *"F02 … operator still does not
apply it"*, *"F09 wind is prescribed and zonal"*, *"bed v5"*, a *"v2"* header
and the legacy benchmark as a live comparison.

**A script that misdescribes itself is a trap for the next reader**, and this
one had accumulated four generations of drift. Banner and docstring both
rewritten to match the file, including the R57-2 withdrawal stated in the
place a reader would otherwise reach for the old numbers.

---

**Open after R59:** **F08** (the versioned input graph — inputs are currently
pinned by path), **F10b/D03** (fraction-aware physics mask) and **D04**
(native-Polnaria polar adapter). Then **Gate A**.

---

## R59-4 — CORRECTION (2026-09-22, during the first R62 solve)

**R59-2's claim that "at the solver's own resolution … the contract OPENS
Minith ×1.623" is WRONG and is withdrawn.**

×1.623 was measured on the **481×1024 world grid**. The L4 solver runs on
**656×1312**, and `test_passages_v1.py` tested 481×1024, 240×512 and 160×256 —
**none of which is the grid that actually consumes the contract.** The audit's
requirement was *"test at every consuming resolution"*, and the one resolution
that mattered most was the one left out.

The first live solve measured it directly:

```
F02 PASS-MINITH: raster 403 km / 40,273,954 m2 -> contract 30,000,000 m2 (x0.745)
```

**At the real solver grid the contract RESTRICTS Minith, ×0.745.** (The raster
section is also wider there — 403 km — because the solver now takes its
wet/dry test from the less-dilated physics mask, R62.)

**What stands:** the contract makes the cross-section resolution-independent,
which is the property that matters, and the applied section is 30,000,000 m² on
every grid including the solver's. **What changes:** the *direction* of the
correction is grid-dependent, and on the consuming grid it narrows Minith
rather than widening it. My earlier "depth wins" framing described the wrong
grid and should not be repeated.
