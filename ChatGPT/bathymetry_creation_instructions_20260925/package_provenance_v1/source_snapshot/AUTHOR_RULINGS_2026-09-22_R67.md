# Author rulings, 2026-09-22 (R67)

Recorded by the integrator (S10). Chain: R65 → R66 → **R67**.

## R67-1: D08 ridge experiment DONE (integrator report, under R66-6)

Derivation 35. An experiment bed carries the coarse Jenti–Sironia ridge: 9,510 km, 6.51 M sq mi
raised, with the ocean mean held at 3,834 m. It was solved under a flat bottom and under f/H
steering at three compensation depths, each arm against a matched no-ridge control.

**The ridge moves northern ψ by ≤0.3 Sv** (p95 ≤0.2 Sv) in every physically admissible arm.
That is under 1% of the northern gyres. **It is not load-bearing for northern warmth.** The
binding constraint from derivation 34, the inflow temperature, cannot move through it.

Building it remains a *geography* choice (seafloor honesty, bed v5's flat-floor flag) with no
climate claim. **Awaiting the author: build the ridge into production bed v8, or leave bed v7.**

## R67-2: F05 f/H steering, tested and REJECTED for this model class

The operator is verified: flat mode matches v6 exactly, and a uniform-depth run reproduces v6
to 1.6e-6. **A homogeneous f/H ocean gives an ACC of 840–1,560 Sv** at every tested cap, 6–12×
Earth's. **Production stays flat-bottom (v6).** The isobath mechanism would need a stratified
ocean of at least 2 layers.

## R67-3: New debt D-ACC, the v6 ACC is conditional

Two changes each raise the ACC, and they compound:
- the island rule's physically required 1/H weighting alone: 132 → **325 Sv**
- interior f/H alone: 132 → **339 Sv**

v6's Earth-like 132 Sv rests on the flat-bottom simplification. It stays the production
baseline (R63-5), flagged as **not robust physics**. This joins R63-4's gyre-magnitude tension.

## R67-4: The remaining physics item needs a seasonal EBM

The 2-D maritime/lapse air field (`ebm_2d_v20`) is built on the EBM's seasonal land and ocean
cycles. The R55 EBM is annual-only. Porting it means first building the seasonal EBM on the R51-2
16-phase basis, which step 9 also requires, and then the 2-D air advection with the 16-phase
winds.
