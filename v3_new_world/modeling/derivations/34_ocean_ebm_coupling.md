# Derivation 34: the overflow heat coupled into the EBM, and the matched D_mid

**2026-09-22. S10. ADQ-40 answer (b), "Physics, then your levers". Ruling R66.**
Script `c1_l4_ocean_ebm_couple_v1.py` → `rf1/l4_ocean_ebm_couple_20260922_v1_{tag}/`.

## 34.1: Method (ported, §3a)

The coupling follows the legacy **q_ocean_v20 + ebm_v17/v20** method:

- **The heat field sums to zero.** The sink in each sea is B_SEA·(θ − T_local)₊, taken from the
  solved sea circulation (derivation 33). The source is spread over the 0–56°N ocean, weighted
  40% uniformly and 60% by the poleward layer velocity smoothed over 800 km. The whole field is
  then smoothed over 350 km and brought back to zero sum.
- **Its zonal mean enters the EBM right-hand side.** Albedo depends on T, so the ice line moves.
- **A is re-bisected.** The global mean stays at the locked 1.05 target of 13.77 °C.
- **Only the overflow's zonal anomaly is applied to the SST.** This removes derivation 33's (i)/(ii)
  ambiguity and leaves one answer.

**Regressions:** the Q = 0 path matches the EBM exactly. The refactored core matches core v2 to
9.8e-7 °C. The advect-relax residual is 6.5e-13.

**The outer loop converges in every run, in 3–6 passes.** VERSION_LOG v21/v22 recorded this loop
as non-convergent. The fix in derivation 33 holds up under coupling.

**Declared:** u, v and h are held from thermal core v2 at every D_mid.

## 34.2: Coupling at the R55 calibration (D_mid 0.80)

| | before | after |
|---|---:|---:|
| EBM 60°N air | +2.12 | **+3.10** (+0.98) |
| EBM 65 / 70°N | −0.01 / −1.88 | +1.13 / −0.64 |
| tropical mean | 21.97 | 21.76 (−0.21, the source cost) |
| 0 °C isotherm | 65.0° | **68.1°** |
| equator-to-60° drop (T2 21–25) | 21.92 | **20.68: TOO FLAT** |
| LP-north air (T5 0–8) | +0.59 | +1.66 |
| overflow | 20.6 Sv (uncoupled) | **23.6 Sv** (T_in rose 7.4 → 8.0 °C) |
| 55–65°N coasts, SST | −0.3 … +2.3 | **+1.4 … +3.1** |

B_SEA 3.1 does less, as its unclosed budget predicted: 0.39 PW and coasts at −0.3 to +1.5 °C.
B_SEA 15 remains the reading used.

## 34.3: The matched D_mid (R55-4 predicted this)

R55 chose D_mid 0.80 as the only value passing T2 and T5 **with the atmosphere alone**. The ocean
now flattens the gradient by about 1.4 °C, so 0.80 fails T2. Swept on the coupled system, with
B_SEA 15:

| D_mid | drop (T2) | LP-north (T5) | 60°N air | L/P W / E 55–65 | Sironia | Maris | Kal Torith |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.80 | 20.68 flat | +1.66 | +3.10 | +2.26 / +1.44 | +2.92 | +3.06 | +2.80 |
| **0.75** | **21.51 PASS** | **+1.03 PASS** | +2.59 | +1.72 / +0.83 | +2.41 | +2.54 | +2.25 |
| 0.70 | 22.51 PASS | +0.26 PASS | +1.95 | +1.07 / +0.08 | +1.77 | +1.90 | +1.56 |

**Applying R55's criterion to the coupled system selects 0.75**, the highest D_mid that passes T2.
This is carried **provisionally, awaiting the author**. At 0.75 the winter coast runs −0.8 to
−1.7 °C, and the annulus freezes over 76% of its area in winter.

## 34.4: What the physics has done

The physics raised the global ice-free ocean and put the ocean transport into the EBM. It also
**colder-shifted the north through the matched D_mid**, because the ocean took over transport the
atmosphere had been carrying. The net result against the uncoupled core: **55–65°N coasts
+0.8 to +2.5 °C**, winters freezing at the coast. That is still a Labrador-to-Tromsø sea. The §2c
flag (R65-4) stands.

## 34.5: Physics NOT yet applied

- **The D08 ridge experiment.** This is S10 step 8 proper. It needs bed v8 with the ridge, an
  experiment entry in the freeze, and a re-solve of ψ, the core, the overflow and the coupling.
  The current barotropic solver sees depth only through friction (r = R_B/H). **No f/H steering**
  is modelled (F05), so the ridge's effect is expected to be small unless (b) is built.
- **The 2-D EBM corrections** (ebm_2d_v20: lapse rate and maritime high-latitude warming). These
  raise coastal AIR temperature above the zonal field. They act on air, not SST. They are part of
  the step-7 port list and have not been ported yet.

## 34.6: Lever preview: overflow mouths per sea (measured, NOT adopted)

Tags `*_bsea15_d075_lever_m{2,3}`, run at D_mid 0.75 and B_SEA 15:

| mouths | overflow | limit | delivered | 55–65°N coasts | 60°N air | T2 |
|---|---:|---|---:|---:|---:|---|
| 1 | 22.7 Sv | channel | 0.80 PW | +0.8 … +2.5 | +2.59 | 21.51 |
| 2 | **39.4 Sv** | formation | **1.04 PW** | +0.9 … +2.7 | +2.91 | 21.11 |
| 3 | 39.4 Sv | formation | 1.04 PW | identical to 2 | +2.91 | 21.11 |

**The lever saturates.** A second mouth reaches canon's volume, but it buys only
**+0.1–0.2 °C at the coasts**. A third mouth buys nothing: every sea becomes formation-limited
at about 13 Sv. Canon's "~+4.6 °C per extra mouth" came from the inflated v15 chain.

**The binding constraint is the INFLOW TEMPERATURE.** T_in is 6.9–8.6 °C at 45–52°N. The upwind
maximum principle makes a sea's SST a bounded function of its inflow, and B_SEA 15 then pulls
the sea toward the cold local air. Coasts at 9.5–11.3 °C would need inflow of roughly 12 °C:
a North Atlantic Current analogue, a warm-core boundary current reaching 50°N. The gyres on
this map do not supply that. This is the question the D08 ridge (R47-3: *"steers the northern
subtropical gyre"*) and the F05 f/H steering exist to answer.
