# Derivation 35: the D08 ridge experiment and F05 f/H steering

**2026-09-22. S10 step 8. Ruling R67.** Author (R66-6): *"Finish the physics first."*

- **Scripts:**
  - `c1_bathymetry_ridge_exp_v1.py` (experiment bed)
  - `c1_l4_ocean_repointed_v7.py` (v6 + f/H + experiment freezes)
  - `cearoi_climate_loader_v1.py` (+ `purpose="experiment"`, 15/15 fixtures)
  - `c1_climate_stage_freeze_v1.py` (+ `--override`, experiment freezes only)
  - `c1_l4_thermal_core_v3.py` and `c1_l4_ocean_ebm_couple_v2.py` (freeze/core arguments; not needed in the end, see 35.5)
- **Freezes:** `climate_stage_freeze_20260922_exp_{ridge,noridge}_v1.json`. Production freeze v5 is untouched.

## 35.1: The experiment bed

Bed v7 plus the coarse Jenti–Sironia ridge, on the great-circle arc (10°N, 340°E) → (50°N, 20°E),
9,510 km long:

- **Depth law:** Parsons–Sclater, d = 2,500 + 350·√age, at a 2 cm/yr half-rate.
- **Shape:** the ridge only raises the floor, never lowers it, and the ends taper over 400 km.
- **Extent:** 6.51 M sq mi raised, by 861 m on average and 3,239 m at most.
- **Ocean mean held at 3,834.0 m** by deepening the far abyss (×1.0052). The trenches are
  untouched.

## 35.2: The f/H operator (F05), and its verification

The equation is H·J(ψ, f/H_e) + r∇²ψ = curl τ/ρ − (∇H×τ)_z/(ρH). The island rule is the
circulation of momentum/H, so both its drag and its wind terms are divided by the local H.

- **H_e:** min(H, H_c), smoothed 100 km.
- **Differencing:** hybrid centred/upwind. 16% of J terms are upwinded at full depth.
- **Regressions:**
  - `--topo flat` reproduces v6 **exactly** (max |Δψ| = 0).
  - An f/H run at uniform 4,000 m reproduces v6 to **1.6e-6** of the ψ range.
- **Found and fixed on the way:** the first f/H build also changed the friction to a
  conservative face-averaged form. That was a second lever, and in the uniform test it moved the
  ACC from 177 to 54 Sv. It was reverted to v6's form, and that run was kept under
  `_superseded_v7_tests/`.

## 35.3: Results (annual, B_SEA-independent)

| arm | circumpolar | ACC gate | N subpolar | N subtropical |
|---|---:|---:|---|---|
| flat (v6 baseline) | 176.7 | 132.2 | 49/38/37 | 59/55/45 |
| flat + ridge | 176.6 | 132.2 | 49/38/37 | 59/55/— |
| f/H full depth | 1,625 | 1,561 | 54/44/12 | 121/86/10 |
| f/H full + ridge | 1,599 | 1,534 | 53/47/12 | 120/81/10 |
| f/H H_c 3000 | 1,407 | 1,328 | 61/34/19 | 103/77/29 |
| f/H H_c 3000 + ridge | 1,406 | 1,327 | 61/34/19 | 103/77/29 |
| f/H H_c 1500 | 920 | 838 | 56/40/21 | 78/67/35 |
| f/H H_c 1500 + ridge | 919 | 838 | 56/40/21 | 78/67/36 |

**The ridge's effect on northern ψ (ridge minus matched control):**

| arm | 40–56°N, max / p95 | 10–40°N, max / p95 |
|---|---:|---:|
| flat | 0.30 / 0.18 Sv | 0.57 / 0.21 Sv |
| H_c 1500 | 0.29 / 0.13 Sv | 0.99 / 0.20 Sv |
| H_c 3000 | 0.38 / 0.20 Sv | 1.27 / 0.32 Sv |
| full depth | 11.2 / 6.8 Sv | 26.4 / 7.8 Sv |

The full-depth arm is the only one that shows a real ridge effect, and its ACC is unphysical.

## 35.4: Attributing the f/H ACC

| change applied | circumpolar | ACC gate |
|---|---:|---:|
| none (v6) | 176.7 | 132.2 |
| island rule 1/H only | 455.3 | **324.9** |
| interior f/H only (H_c 1500) | 392.0 | **338.6** |
| both (H_c 1500) | 919.6 | 838.2 |

Both corrections are required physics once depth varies along a contour. Without the 1/H
weighting, ∮gH∇η·t does not vanish. They compound.

**v6's Earth-like ACC is therefore conditional on the flat-bottom simplification.** A
homogeneous model whose only sink is linear bottom friction over-predicts the ACC once depth is
treated consistently. The real ACC is balanced by topographic form stress, which needs
stratification this model class lacks. This joins the gyre tension flagged in R63-4 as a known
limit of the barotropic chain.

## 35.5: Conclusions

1. **D08: the Jenti–Sironia ridge is NOT load-bearing for northern warmth.** It moves northern
   ψ by ≤0.3 Sv, under 1% of the 49–59 Sv gyres, in every physically admissible arm. The
   northern inflow temperature, the binding constraint found in derivation 34, cannot move
   through it. The thermal chain was not run on the ridge arms: a ψ change under 1% bounds the
   heat change below the chain's own sensitivity. The ridge can still be built for **seafloor
   honesty** (bed v5's flat-floor flag). That is a geography decision with no climate claim.
2. **F05: homogeneous f/H is not adoptable.** It gives an ACC of 840–1,560 Sv at every tested
   cap. **Production stays flat-bottom (v6).** F05 is closed as *tested and rejected for this
   model class*: the isobath mechanism needs a stratified (≥2-layer) ocean.
3. **New open debt, D-ACC:** v6's ACC depends on the constant-H island rule. It holds as the
   production baseline because it is Earth-like and the author confirmed it (R63-5). It is
   **not** robust physics.
