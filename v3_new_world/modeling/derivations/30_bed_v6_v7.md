# Derivation 30 — bed v6 and v7: F03, F10, and the seam they uncovered

**2026-09-22. S10 step 1. Debt closed: F03, F10, D13. Gate 10 pending.**

Two generations, deliberately kept separate so the evidence survives:

- **v6** = F03 + F10, as the handoff directed. Its own gate 8 then failed.
- **v7** = v6 + the D13 seam fix that failure isolated.

## 30.1 — F03: the trench far field

v5 applied every trench as `maximum(depth, abyssal_m + add)` with an
**untruncated Gaussian**. Far from an axis `add` underflows toward zero and the
expression collapses to `maximum(depth, 4250)`, **replacing any shallower bed
with abyssal depth**. Reproduced exactly: a 100 m shelf 600 km from the B3 axis
read **4250.000625 m**.

The arc trenches carried a **second, separate defect**: their band mask cut at
`|d_arc − 330| < 120 km`, where the Gaussian is still **0.726** — so the bed
fell off a **~1,600 m cliff** at the band edge.

**Fix — one compact, deepen-only operator for both:**

    deepen = max(target − depth, 0) · w(d),   w compact, w(0) = 1

with `r_inf = 4 × halfwidth`, and the Gaussian offset by its value at `r_inf`
and renormalised so `w` reaches zero **continuously**. Three properties v5
lacked: compact support (the pre-existing bed returns bit-for-bit), deepen-only
(a bed already deeper is never shallowed), and continuity (no step at the edge).

**Gate 11 proves it BEFORE the mean is re-tuned**, as the handoff required — a
recalibration afterwards could otherwise absorb the defect and still look
green. Probe at [axis, r_inf/2, r_inf, 600 km] on a 100 m shelf:

    [12000.0, 1707.04, 100.0, 100.0]     v5 at 600 km: 4250.000625

The axis still reaches the target exactly; `r_inf` and beyond are untouched.

## 30.2 — F10: the third deep moves

R47-4 / R50-2. The **−11,500 m** deep leaves Kethara's west margin for the
**Karas Guran west margin, restricted to the subtropical section −12° to −35°**
— upwelling-favourable and already dry, so the drying a deep inshore causes
costs least there. The −40° to −60° section has onshore westerlies and stays
wet. **B7 Boreal remains deliberately spared** (R45-1): the northern sill is a
designed habitability feature.

Realized: `B10-KARASGURAN`, axis 327 cells, **11,500.0 m achieved in region**.
Gate 4 was **repointed to the deep's new location, not relaxed** to accommodate
the move.

## 30.3 — D13: the seam the fix uncovered

v6's gate 8 failed: seam mean jump **358.4 → 537.5 m**. Diagnosed rather than
assumed, and **it is not a v6 regression** — v5 was *masking* it. On the 36 seam
rows where v5 had clamped the bed flat at ~4,250 m, its seam jump read **78.9 m**
against v6's **969.1 m**: both sides of the seam had been pinned to the same
floor. v5 was also drowning shelf — the 0–200 m share of ocean runs **8.05%
(v5) → 11.44% (v6)**.

⚠ **This supersedes a figure the canon validity audit recorded as re-derived.**
It lists *"shelf fraction 8.05% of ocean — measured, bed v5"*, approvingly
close to Earth's ~8%. That agreement was **produced by the defect**. The
uncontaminated figure is **11.67%**.

**Root cause, fixed at source:** `cearoi_noise_v1.value_noise` zoomed a lattice
with `mode="nearest"` and cropped, so column 0 and column W−1 came from
uncorrelated nodes — the seam stepped **~43× a typical interior step** (1.60 vs
0.037). v7 adds an **opt-in `periodic_x`** path that picks a lattice width
dividing W exactly, tiles it three times, zooms, and takes the middle copy, so
the field is exactly periodic with period W.

**The default is unchanged and all four noise fixtures stay green** — the
approved terrain generations were built on the original path and must reproduce
bit-for-bit.

## 30.4 — Results

| | v5 | v6 (F03+F10) | **v7 (+D13)** |
|---|---:|---:|---:|
| marine mean (m) | 3,834.0 | 3,834.0 | **3,834.0** |
| deepest (m) | 12,000 | 12,000 | **12,000** |
| seam mean jump (m) | 358.4 *(masked)* | 537.5 *(exposed)* | **56.1** |
| seam max jump (m) | 2,241.0 | 3,107.9 | **691.2** |
| shelf 0–200 m (% ocean) | 8.05 *(defect)* | 11.44 | **11.67** |
| 3,000–4,000 m (% ocean) | 25.54 | 18.18 | **18.84** |

**All hard gates green on v7.** Gates 1, 2, 4, 7, 8 pass; 3, 6, 9 deferred; 5
not applicable; **10 (author visual review) PENDING** — plate at
`Review/overlays and ai output/bathymetry_v7_plate_v4.png`.

**§3b — canon comparison.** The two figures canon carries are **held exactly**:
ocean mean depth **3,834 m** (R43-2) and deepest trench **−12,000 m** (R43-3).
No canon edit is proposed. What moved is the **shelf fraction**, which was
never canon — it sat in the validity audit as a measured v5 value, and is
superseded above.

## 30.5 — Carried, not fixed

- **Sea Walls still fragment the northern basin into 14 seas** (largest 4.91 M
  sq mi) against canon's 3 at 5.5–6. Unchanged from v5 and untouched here;
  canon's partition does not reproduce on the new map, as the canon validity
  audit already recorded.
- **The ridge/transform system (B4/B8/B9) is still not built** — declared scope
  exclusion, open author item, and the subject of D08.
- Gates 3, 6 and 9 remain deferred for the reasons v5 gave.
