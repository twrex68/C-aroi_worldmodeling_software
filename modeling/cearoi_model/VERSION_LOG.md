# Cëaroi Physical Model — Version Log

Every version, what changed, why, and what it cost. Newest first. Figures are the four
northern test coasts (L/P north fjord · Maris · Sironia · Kal Torith), annual SST in °C,
because that is the quantity this whole sequence has been arguing about.

---

## L6/L7 v26 — monsoon *(2026-09-15)*

v12's "no convective closure" closed. Seasonal land-sea thermal contrast drives a signed,
**asymmetric** precipitation index: wet amplitude 2.0, dry 0.6, reaching 1500 km inland and
limited by the solved moisture field.

**Two errors, both caught by diagnostics.** dT was first read off the SOLVED air field (p90
under 3 K — that field is the response, already coupled to the ocean); read off the local
equilibrium it is 7–12 K, the order Earth runs at. And a symmetric amplitude over-dried winter,
taking B from 43% to 52% and collapsing Cfb from 3.1% to 0.2%. The asymmetry is physics: summer
monsoon is moist convection with latent-heat amplification, winter monsoon is dry subsidence.

**Adopted v26 against v24:** Cfa **0.26 → 2.78%** (was effectively absent, Earth ~4–5%),
Csa **14.17 → 9.63%** (was absurd against Earth's 1–2%), Cfb **3.13 → 4.73%**, Dwb 0 → 1.33%.
Cost: true desert **28.35 → 28.88%**, steppe 14.7 → 16.4%. Main classes A 16.8 / B 45.3 /
C 19.1 / D 7.6 / E 11.2.

**A hypothesis tested and rejected:** I suspected BWk (18.8%) was polar land misclassifying
because of the known Arctic warm bias. It is not — polar land is 78.3% ET/EF, 0.3% BWk, warmest
month +5.6 °C. The cold desert sits at 25–40° and is geography: 27% of Cëaroi's land is in that
belt against Earth's 21%.

**Stated limitation:** L5 gives one annual wind field, so the winds do not reverse seasonally.
The thermal forcing and its precipitation consequence are modelled; the reversal of the flow is
not.

---

## L7 v24 — Köppen, and two defects the Earth benchmark caught *(2026-09-15)*

**Classes (area-weighted land), against canon as a COMPARISON not a target:**
A 17.4 (canon 24.4) · B 43.1 (41.8) · C 20.8 (17.4) · D 7.6 (5.6) · E 11.2 (10.8).

**Two basis corrections, neither a preference.** Köppen's aridity test is a RATE, so a
Cëaroi-year precipitation total compared against an Earth-year PET threshold made the planet
look **1.72× wetter than it is** — v12 did that, and the error ran toward a friendlier world.
And a count-of-months criterion is a DURATION: v12's "four months above 10 °C" was 207 days
against the 120 Köppen means. Both fixed; both increase aridity.

**Two defects, found by checking the output and then benchmarking against Earth.** The first run
gave E = 0.2% of land with polar summers at **+23.4 °C**. Rather than adjust anything,
`check_land_amplitude.py` ran the same seasonal land solve on EARTH: at the inherited
C_land = 2.0e7 it gives Earth a **71.6 °C** polar annual range and a **+33.9 °C** Arctic summer
against an observed 30–35 and +5. It failed the planet we can check. **C_land = 6.0e7** brings
Earth back inside the spread of real continental interiors. Separately, **elevation was not in
the temperature field at all** — a 4,000 m plateau was as warm as the coast beside it, on a
planet with **24% of its land above 1500 m**; a 6.5 °C/km lapse rate now applies to the land side
of the local equilibrium in ebm_2d, L6 and L7. Fixing the two moved **E from 0.2% to 11.2%**,
landing within 0.4 points of canon without being aimed at it.

**The structural absence, and it is the one that matters to the setting.** Csa (Mediterranean)
is **14.2%** where Earth's is 1–2%; Cfa (humid subtropical) is **0.3%** where Earth's is 4–5%.
Every subtropical margin is summer-dry and there is no China, south-east US or southern Brazil
analog anywhere. The cause is L6's missing monsoon closure — v12's known limitation #2, carried
forward. It is the largest gap in the chain and the main lever on the desert/subtropical balance.

**Residual bias, stated:** the Earth benchmark still gives the Arctic a +11 °C summer against
+5, because a bare slab cannot spend energy melting snow. E is under-represented.

---

## L6 v23 — precipitation, rebuilt on the frozen chain *(2026-09-15)*

Baseline frozen at **v23 pass 2** — the earliest fully-coupled state, chosen because later
passes are further along a drift rather than closer to a fixed point (see
`SCOPE_AND_STOPPING.md`). Coasts: L/P +5.24, Maris −1.74, Sironia +5.62, Kal Torith −1.67,
carrying the stated ±1.5 °C band.

**Kept** v12's parametric decomposition and its rejections (full moisture PDE, Lagrangian
back-trajectories — both costed and refused for good reasons that still hold).

**Changed**, each from v12's own limitations list:
- **Oceanicity is solved and directional.** `u·∇M + λM = E`, evaporation from THIS chain's SST,
  τ = 9.1 d Earth-calibrated, land recycling r = 0.40, plus **orographic rainout**
  `max(w,0)/H_q` with H_q = 2.5 km. The old symmetric `exp(−d_coast/5000km)` contradicted the
  v20 coast-orientation finding outright.
- **Spherical distance** — v12's `distance_transform_edt` violated invariant 1.
- **Air density** ×1.16 on orographic efficiency (v12's own improvement #2, never applied).
- **The subtropical trough was counted twice** — `P_base` subtracted 350 mm at |φ| 25 while
  `f_sub` halved the same band. Removed from `P_base`; it had driven the 25–40 band, which
  holds 27% of Cëaroi's land, to a 213 mm median against Earth's ~500.
- **30-Earth-day months**, 20.67 per year, so L7 counts Köppen months directly.

**Three errors of mine, each caught by a check rather than by reading the code:** evaporation
over water only put 48.6% of land under 250 mm (a desert planet) until land recycling was
added; depletion by residence time alone gave a 1.2× windward/leeward contrast because its
decay length is 13,000 km, until orographic rainout was added; and the 48.6% itself was an
unweighted cell count — area-weighted the same field gives **31%**, against Earth's ~33%.
Invariant 2 applies to statistics, not only to sums.

**Two accounting bases**, differing by 1.7×: `P_cearoi_year` (mm per 620 Earth days, what
canon's 980.6 refers to) and `P_earth_year` (mm per 360 Earth days, 0.581×, **what L7 must use
for every Köppen threshold**). Land mean 980.6 / 569.4.

**Checks a reader would make.** Rain shadow across mid-latitude ranges **2.61×** (Earth 3–5×
typical); inland gradient decaying 4–5× over 1500 km with windward ~30% above leeward at every
distance. Figures rendered and inspected: no blocks, no sector stripes, no coastline steps.

**Habitability bias, logged:** `P_base` mid-latitude peak 1500 mm/yr against Earth's ~1000,
inherited from v12. It acts on the 9.5% of land between 40–55°.

---

## v21/v22 — re-run from bathymetry: a buried inherited field, and a loop that does not converge *(2026-09-15)*

**Status: NOT a shippable version.** Recorded because what it found invalidates part of v17–v20
and has to be fixed before any L6.

**Why this run happened.** Author ruling: re-examine whether the Northern Sea Walls should
exist at all, and re-run from the bathymetry. v21 = open north (`g9_bathy_v13`), v22 = walls
(`g9_bathy_v15`), same physics, so the comparison is clean.

**Finding 1 — the thermocline has been reading the v13 ocean since v17.**

    SRC = os.environ.get("L4SRC", "l4_ocean_v13.npz")

No run from v17 to v20 set `L4SRC`. So every thermocline since v17 was built on the **v13
barotropic streamfunction**, while the island-rule solve for that version ran, printed its
transports, and was ignored. The thermocline sets the velocities, which drive both SST terms,
so this reaches every coastal number v17–v20 published. It survived because `_` is a word
character: `re.sub(r"l4_ocean_v\d+\b", ...)` does not match inside `l4_ocean_v13.npz` followed
by nothing, and my eye never caught it either. **The coast figures in the v17, v18, v19 and v20
entries above are superseded.**

**Finding 2 — with that fixed, the outer loop does not converge.**

| pass | L/P | Maris | Sironia | Kal Torith | max move | overflow Sv | basin ice |
|---|---|---|---|---|---|---|---|
| 1 | 5.38 | −0.91 | 5.59 | −1.28 | — | 18.3 | 0.671 |
| 2 | 5.24 | −1.74 | 5.62 | −1.67 | 0.83 | 16.0 | 0.539 |
| 3 | 6.93 | −3.26 | 4.66 | −2.44 | 1.69 | 11.8 | 0.506 |
| 4 | 8.07 | −3.67 | 4.32 | −2.92 | 1.14 | 9.1 | 0.458 |

No contraction. The driver is measured, not guessed: **basin winter ice falls monotonically**,
which weakens brine rejection, which weakens the overflow, which cools the far coasts — while
the near-mouth sectors warm, which removes yet more ice. Nothing in the cycle restores it.

**v17–v20 appeared to converge because the frozen v13 streamfunction broke the loop.** Fixing
the inherited field is what exposed the instability; the instability was always there.

**Fix attempted, and insufficient.** The sea solve's mouth was a Dirichlet condition at
`T_inflow`, which holds the mouth at 8.45 °C whether the overflow carries 18 Sv or 1 — a
one-way ratchet. It is now a transport-set relaxation, `mu = Q/(A_mouth·h)`, so the forcing
falls with the transport. The maximum principle survives. It slowed the drift; it did not stop
it.

**Diagnosed root cause, not yet fixed.** Brine rejection uses the BASIN-MEAN ice fraction and a
basin-mean density contrast. Dense water is not made basin-wide: it is made in the cold,
ice-forming corner and spills from there. Warming one sector should not weaken the overflow in
proportion. The density contrast should be evaluated over the ice-forming region and the
volume flux scaled by that region's area — two separate quantities the current formulation
conflates into one.

**Consequence for the walls question.** It cannot be answered yet. v21 (open north) and v22
(walls) are only comparable at a fixed point, and there is not one. The walls comparison waits
on a stable loop.

**Tooling, because the old way of making a version was part of the problem.**
`make_chain.py` generates a whole tagged chain from one source set with the bathymetry as a
parameter, rewrites every chain-internal version literal, **compiles every generated file**,
and **refuses to emit a chain that still references another version's artifact** — the check
that would have caught Finding 1 years of versions earlier. `run_chain.sh` runs an outer pass
end to end and **resumes**: re-invoking it continues the iteration instead of restarting from
the seed, and it records each pass's report so convergence is measured rather than assumed.

---

## v19 — the four audit findings fixed, and the loop actually iterated *(2026-09-14)*

**Coasts: +6.47 · −0.05 · +2.53 · +0.47** · converged, three passes.

**Changed**

| file | change |
|---|---|
| `ebm_2d_v19.py` | NEW. Derives the 2-D field from this version's own solves. |
| `ebm_v19.py` | `= ebm_v17 −` the 2-D block, which is what read v16. Zonal solve only. |
| `q_ocean_v19.py` | decay length from the inflow layer, not the unoutcropped remnant. |
| `sst_overturning_v19.py` | applies the advective term as a zonal ANOMALY, like the overturning one. |
| `l5_winds_v19`, `thermo_constants_v19`, `l4_ocean_v19_islands`, `l4_thermocline_v19`, `l4_advect_relax_v19` | re-runs; physics unchanged. |
| `make_figures_v19.py` | NEW. Audit renders — nothing had been rendered since v16. |

**Why. An audit before starting L6 found four things, two of which would have broken a clean
rerun outright.**

**1. A required input was not in the archive.** Five scripts load `g9_bathy_v15.npy`; only the
`.npz` was on disk. Committed.

**2. The 2-D field was inherited from v16, under a v17 label.** This is the important one:

    T_old = np.load("l5_winds_v16.npz")["T"]            # v16
    T2 = interp(T_annual_zonal) + (T_old - T_old_zonal) # v17 profile, v16 pattern

The zonal profile was current. Every land–sea contrast — the whole reason the field is 2-D —
came from v16's calibration, which has a different `alpha_warm`, a different `A`, and no ocean
heat term. Winds, the ocean solve, the thermocline and both SST terms all consumed it. The
pattern is now solved in `ebm_2d_v19.py` from this version's own land and ocean seasonal
cycles, moved around by this version's own winds, with the same operator used for the ocean:

    u_air · grad(theta) + lambda_air · theta = lambda_air · T_local

`lambda_air = U_ref / L_maritime` = 10 m/s / 900 km, Earth-calibrated on how far maritime
influence reaches inland, so Cearoi's winds set how far it reaches here. Each row is offset
back onto the EBM's own zonal mean afterwards, because the 1-D model already carried that
transport — the same discipline as Q' against Q_zonal.

**This also closed the 66 °C land-amplitude blocker**, and by the mechanism rather than by
bolting on v12's two correction scripts: air that has crossed a coast carries the ocean's
amplitude inland. Annual range, land, controlled for latitude:

| lat band | 0–200 km | 200–500 | 500–1000 | 1000–2000 |
|---|---|---|---|---|
| 20–40 | 21.4 | 24.8 | 25.6 | 22.5 |
| 40–55 | 24.1 | 29.2 | 32.7 | — |
| 55–65 | 29.7 | 36.0 | 35.9 | — |
| 65–80 | 41.3 | 44.1 | 44.5 | 44.9 |

It rises inland, which is continentality. Earth at 40–55N runs Bergen 15 / Warsaw 22 /
Moscow 28 / Omsk 38, so Cearoi sits 1.2–1.6× high — which is the expected signature of a
1.70× longer year: the ocean's seasonal amplitude is capacity-limited and scales as 1/omega,
while land is already near radiative equilibrium and barely moves. The zonal EBM's 66 °C is
now **32.6 °C** at 55–65.

**3. The advective term double-counted at the zonal mean — the v17 error, on the other term.**
The v18 field is zero-sum globally but its zonal mean is not zero (+0.54 °C at 60N, −1.25 at
50N, max 1.80, p90 1.10), and the EBM already carries the ocean's zonal-mean transport through
Q_ocean. v19 applies `dT_adv − <dT_adv>_zonal`. Cost at the coasts: about −1 °C each.

**4. The decay length rested on 2.1% of the data.** `q_ocean` took `median(h where h > 0)`
over each sea — but the seas are 96–100% outcropped, so that was a median over 15,068 of
703,954 cells, and the least representative 2%. It returned 244.6 m against the inflow layer's
73 m, making every decay length **3.4× too long**. Now derived from `h = Q·tau/A`, sill-capped:
decay 1,685–2,728 km, was 5,750–16,748.

**Two errors of mine inside the fix, both caught by checking the output rather than the code.**
The seasonal rows were first pinned to the OCEAN zonal profile, correct only for an all-ocean
row; on rows carrying continents the offset reached 17 °C and destroyed the land–sea structure
the solve had just produced — continentality came out at 1.6 °C near the coast and NEGATIVE
inland. Pinning to the area-weighted blend fixed it. Then the annual range was reported as
`T_sum − T_win` globally, which mixes hemispheres, since those are NORTHERN summer and winter:
the southern half reported negative ranges. Both are the same lesson as the v18 discretisation
error: **the number that looks wrong is telling you something, and it is usually not the
physics.**

**The loop was iterated, for the first time.** Previous versions ran the chain once and called
it an outer loop. Three passes:

| coast | pass 1 | pass 2 | pass 3 | 1→2 | 2→3 |
|---|---|---|---|---|---|
| L/P north fjord | 5.93 | 6.56 | 6.47 | +0.63 | −0.09 |
| Maris | 0.43 | 0.00 | −0.05 | −0.43 | −0.05 |
| Sironia | 3.21 | 2.62 | 2.53 | −0.59 | −0.09 |
| Kal Torith | 0.91 | 0.56 | 0.47 | −0.35 | −0.09 |

Largest movement 0.63 °C then 0.09 °C — **contraction ratio 0.14**. Converged, and now with a
stated tolerance instead of an assumption.

**Figures rendered** (`fig_v19_fields`, `_structure`, `_north`) — the first audit renders since
v16. They confirm the sector edges are gone: no stripes on the 56/75°N lines or the sector
longitudes, no blocks, no coastal discontinuities.

**And they found something no scalar test had.** A hot spot of **19.8 °C at 58.9°N, 328.3°E**,
of which **+14.2 °C is the overturning anomaly**, and **15.2% of walled-sea cells sit above
their own inflow temperature of 8.45 °C** (Marisian 16.8%, Torithic 12.7%, Sironian 16.0%).
A sea cannot be warmer than the water feeding it plus what the sun adds locally, and solar
cannot explain +11 °C above inflow at 59°N in the annual mean. This is the shorter decay
length landing the mouth heat in too small an area: v17 spread it too far, v19 concentrates it
too much. **Open, and it is the next thing to settle.**

**Standing rule added.** See "No inherited fields" under the conventions.

---

## v18 — the advective anomaly solved instead of guessed *(2026-09-14)*

**Coasts: +7.06 · +1.35 · +4.11 · +1.75** — all four above freezing for the first time.

**Changed**

| file | change |
|---|---|
| `l4_advect_relax_v18.py` | NEW. Solves the advective SST anomaly as a steady advection-relaxation problem on the 40 km grid. |
| `sst_overturning_v18.py` | `= v17 −` the inline local-balance advection `+` a read of the solved field. The ±15 °C clamp is gone. |
| `diag_advection_v17.py`, `diag_velocity_v17.py`, `diag_outcrop_v17.py` | NEW. The four tests that condemned the v17 term, kept because they are the argument. |

**Why.** v17 left Maris at −1.88 °C and Kal Torith at −1.62 °C, and attributed it to −4.0 and
−3.9 °C of wind-driven advective cooling. That number was an artifact, and four independent
tests say so:

1. **Two dampings for one kind of physics.** The advective anomaly used a 90-day relaxation
   over a 75 m mixed layer — an effective damping of **39.5 W/m²/K**, against the overturning
   anomaly's **3.1**. Both are ocean heat-flux convergence. They cannot differ by 12.7×.
2. **No budget.** Converted to W/m² the field implied **18.8 PW gross** against a 2.77 PW ocean
   ceiling, and failed to close: net +0.80 PW where a non-divergent flow must give zero. At the
   two cold coasts the implied convergence was **−277 and −216 W/m²**, against the whole
   overturning's +31.
3. **Unbounded.** A local balance re-derives the anomaly at every point with no memory of where
   the water came from, so nothing limits it. Largest raw value anywhere: **2,648 °C**.
4. **The clamp was doing the work.** **18.9%** of Maris's coastal cells and **16.6%** of Kal
   Torith's sat on the ±15 °C clamp. Those two coasts were reporting the clamp, not the ocean.

The tell: the two warm coasts are the two with a real warm layer, the two cold ones the two
that are outcropped and shallow. `u = transport / column`, and the coast boxes sample within
six cells of land — the shallowest columns on the grid. Maris's mean v was **−29.6 cm/s with a
median of −6** and a p1 of **−239**. A handful of shelf cells were setting the coast.

**The fix.** Solve for the temperature, not the anomaly:

    u · grad(theta) + lambda · theta = lambda · T_env,    lambda = B_eff / (rho · cp · H_mix)

upwind, 593,428 unknowns, no-flux at coasts, `T' = theta − T_env`. Three things follow, and
each one answers a numbered failure above: lambda is **derived from B_eff** so both ocean terms
share a damping constant (1); the field is **zero-sum** and budget-checked (2); and the upwind
operator is an **M-matrix, so a maximum principle holds** — theta is provably bounded between
the min and max of `T_env`, meaning water arriving at a coast can never be colder than the
coldest water it passed through (3, 4). No clamp exists to bind.

**One error of mine, corrected.** The first version solved for `T'` directly and returned
**−1,690 °C**. The equation was right; the discretisation was not. Advection of `T'` was upwind
while the source `−u·grad T_env` was centred — two different operators for the same derivative
do not cancel, so the source manufactured extrema the advection could not carry away. Solving
for theta puts both derivatives inside one upwind operator, which is what buys the maximum
principle. **A bound you can prove beats a clamp you have to choose.**

**Velocity treatment, stated rather than implied.** Smoothed over **200 km** (what is advected
is a large-scale SST anomaly; a sub-resolution boundary jet should not carry it — the same
argument, and the same remedy, as q_ocean_v17's 800 km source smoothing) and capped at
**150 cm/s**, Earth's western-boundary-core speed. After smoothing, **no cell reaches the cap**.

**Outcrop, investigated and dismissed as a bug.** The three seas are 96–100% outcropped. That
is a correct subpolar signature, not a fault: outcrop is **0.0%** through the subtropics and
97–100% in both subpolar bands, and Earth's Nordic Seas outcrop under LPS too. LPS is a theory
of the ventilated subtropical gyre; where h² ≤ 0 it is saying "this water was never subducted
from the subtropics", not "there is no warm layer". The full 4,700 m column it substitutes is
**right for velocity** (a barotropic flow's surface velocity is its transport over the column)
and would be wrong for heat — but it never touched the heat budget. The heat depth is the
inflow layer: sill-capped at 427 m, and from residence time `h = Q·tau/A` at 11.5 Sv over
5.9 M sq mi with tau = 3 yr, **71–76 m**. That is within **3%** of the 75 m mixed layer already
in use, so the investigation **confirms** the depth rather than changing it.

**Results.**

| quantity | v17 | v18 |
|---|---|---|
| implied convergence, net | +0.80 PW | **+1.3e-16 PW** |
| implied convergence, gross | 18.79 PW | **3.01 PW** |
| max \|convergence\| | 104,677 W/m² | **29 W/m²** |
| largest raw anomaly | 2,648 °C | **+9.35 / −7.47 °C** |
| cells on a clamp | 0.38% of ocean | **none — no clamp** |
| transport at 56°N | — | −0.12 PW (ceiling 2.77) |

Coasts, annual SST: L/P **+5.80 → +7.06**, Maris **−1.88 → +1.35**, Sironia **+2.75 → +4.11**,
Kal Torith **−1.62 → +1.75**. Against Earth: Bergen 7.9 annual / 1.5 winter, Tromsø 3.5 / −3.5.
**L/P at 7.06 / 3.34 is now a Bergen.** The advective term is a mild **warming** at every coast
(+0.21 to +0.86 °C) rather than the −4 °C it was, because a solved field carries warm water
downstream — persistence the local balance had no way to express.

**Note.** Maris and Kal Torith winter figures both sit at the −1.90 °C seawater freezing floor,
so their winter number is a floor, not a result. Annual values are unaffected.

**Open.** The raw solve came out at −0.74 PW net before the zero-sum correction, removed as a
uniform +0.248 °C offset. That residual is the velocity field's own divergence
(p99 of |div U|·L/|U| = 0.35) plus the no-flux approximation at coasts. Small, corrected, and
reported — but it is the honest place to look if a later layer needs a tighter ocean budget.

---

## v17 — ocean heat transport moved inside the EBM *(2026-09-14)*

**Coasts: +5.80 · −1.88 · +2.75 · −1.62**

**Changed**

| file | change |
|---|---|
| `q_ocean_v17.py` | NEW. Builds the ocean heat-flux convergence as a field that integrates to zero. |
| `ebm_v17.py` | `= ebm_v16 +` `Q_ocean_zonal(x)` added to the RHS of both the annual and seasonal solves. |
| `sst_overturning_v17.py` | Applies only the zonal *anomaly* `Q′`; the `0.67` derate replaced by `B_eff = 3.1`. |
| `l5_winds_v17`, `thermo_constants_v17`, `l4_ocean_v17_islands`, `l4_thermocline_v17` | re-runs on the new EBM. |

**Why.** Through v16 the drift heat was added to SST *after* the EBM solved. The EBM's `D` already carries the planet's entire poleward transport, so this (a) double counted, (b) took heat from nowhere — no compensating deficit was ever charged, and (c) applied the warming basin-uniform, leaving **9.58 °C steps between adjacent cells** at the sea walls, which L6 would have printed as rectangular precipitation artifacts and L7 as rectangular biomes.

**Three errors of mine, corrected in sequence**

1. The compensating cooling was first charged to the polar ocean next door (22 M sq mi → 9.9 °C, which would freeze it solid). Wrong region: the drift draws on the subtropical gyre, replenished from the tropics. Spread over the real source (156 M sq mi) it costs **2.94 W/m², ~1.5 °C** — which is how Earth behaves.
2. The source weighting used raw poleward velocity. Western boundary currents are narrow and fast, so a handful of cells took **539 W/m²**. Smoothed over 800 km and blended 40% uniform → peak **12.2 W/m²**.
3. The mouth-decay length was a flat 1,500 km guess. The physics gives `L = ρ·c_p·h·v / B_eff` — the distance over which a current sheds its heat — which is **5,750–16,748 km** per sea. At 1,500 km, Maris (at the far end of its sea from the mouth) received essentially nothing.

**The derate was never a fudge.** v13–v16 computed `warming = flux/B × 0.67`, the 0.67 because the Earth benchmark ran a third high. A zonal anomaly isn't damped only by radiation — the atmosphere smooths it zonally — so the effective damping exceeds `B`. Earth calibrates it: the North Atlantic drift delivers ~39 W/m² and runs ~+12.5 °C above its zonal mean, so `B_eff = 3.1`. And `2.09/0.67 = 3.12`. Same number, now checkable.

**Results.** Zero-sum holds to 3.9e-17 PW. Worst ocean-to-ocean jump in the heating field: **0.95 °C**, down from 9.58. Total drift 1.40 PW / 34 Sv, inside the 2.77 PW budget ceiling. The ocean term warms the zonal profile **+1.56 °C at 56°N rising to +2.58 °C at 70°N**.

**Open.** Maris and Kal Torith are cold not from the overturning but from **−4.0 and −3.9 °C of wind-driven advective cooling** — a separate mechanism, not yet investigated.

---

## v16 — ice-albedo moved inside the EBM; asymmetric westerly *(2026-09-14)*

**Coasts: +5.55 · +2.26 · +5.27 · +2.37**

**Changed**: `ebm_v16.py` (new, replaces the inline EBM in the wind script), `l5_winds_v16.py`, `thermo_constants_v16`, `l4_ocean_v16_islands`, `l4_thermocline_v16`, `sst_overturning_v16.py` (albedo term deleted), `investigate_subpolar_gyre.py` (new).

**Why, ice-albedo.** v15 applied it as a post-hoc flux over the three seas — not a feedback, and it left the SST field carrying a term the EBM didn't know about.

**A false start worth keeping.** Keying albedo to *annual-mean* temperature returned `ice line = NaN` for both Earth and Cëaroi: neither pole reaches −5 °C annually. Ice is a winter phenomenon; an annual-mean field cannot see it. Albedo is now keyed to the **fraction of the year under ice**, with annual and seasonal solved together.

**Why, the westerly.** The subpolar gyre ran 129 Sv against canon's 190. Sverdrup theory says the winds could support far more, so it was never solver dissipation — only the calm-belt crossover and the westerly maximum were ever constrained, and the **poleward flank was free**. It left u = 1.6 m/s at 60°N against Earth's ~5, and stress goes as u², a 10× deficit. Widening symmetrically broke canon's 31° calm belt (→26.2°), so the belt is now **asymmetric**: w_eq 10 unchanged, w_pol 10→16.

**Results.** Both canon targets hit (14.200 °C; albedo 0.31648 vs 0.31506, now *emergent* rather than an input). Feedback worth **+1.6 °C** globally. Gyre 129 → **137 Sv**.

**Cost.** The north got **6.5 °C colder**, because v15's post-hoc term applied only the albedo *gain*, only inside already-warm seas; done globally it also applies the *penalty* everywhere carrying ice. ACC fell 230 → **210** (canon 232). And v16's profile is *more* Earth-like: at 70° Earth is −8, v16 −5.4, v13 −2.2.

---

## v15 — three levers: smaller seas, salinity, ice albedo *(2026-09-14)*

**Coasts: +9.48 · +9.93 · +11.34 · +10.55** *(superseded — inflated, see v16/v17)*

**Changed**: `build_bathy_v15.py`, `sst_overturning_v15.py`, `l4_ocean_v15_islands`, `l4_thermocline_v15_run`.

**Why.** Author asked for +1–2 °C more; picked L1 (area −25%), L4 (salinity), L5 (ice albedo).

**L1** couldn't be taken in longitude (cuts coasts out of their own sea) or by raising the ring (L/P's coast tops at 59.3°N — a 60°N ring excludes it, which is the trap where tightening *raised* the basin mean and *lowered* the coasts). Taken from the poleward side instead: a second ring at **75°N**, leaving each sea an annulus 56–75°N, exactly −25%, no coast excluded.

**L4, the subtlety that mattered.** Brine rejection uses `dS = S(h_ice/h_mix)(1−S_ice/S)` — but **h_ice is the thickness EXPORTED, not grown**. Ice melting where it froze returns its own salt; the annual net is zero. Fram Strait exports ~10% of Arctic volume. Using grown thickness (1.0 m) gave 44 Sv and 1.76 PW — 2.5× Earth's entire AMOC. Exported thickness (0.25 m) gives 32 Sv, 1.32 PW, and lands exactly on the +4.8 °C approved.

---

## v14 — the Northern Sea Walls *(2026-09-14)*

**Coasts: +6.71 · +4.87 · +6.16 · +4.35**

**Changed**: `build_north_v14.py`, `build_north_v14b.py`, `build_bathy_v14_full.py`, `l4_ocean_v14_islands`, `sst_overturning_v14.py`.

**Why.** The four coasts came out at −0.4 to −3.0 °C. Wind alone cannot make a drift; a drift is the surface limb of an overturning, and an overturning needs somewhere to trap dense water. **The art check settled that the mask was faithful** — the north polar sheet shows three isolated shields in open water, and canon's "northern sea with a mouth" was never drawn.

**What was built**: ring ridge at 56°N crest −600 m; three walled seas (35–115°E, 180–250°E, 310–30°E) each with a −427 m mouth; meridional walls to the pole. **Shallowest crest 427 m down — the drawn map is untouched.**

**P3 was tested and rejected**: shoaling the walls to −40 m (island arcs, breaking the surface) bought **+0.1–0.3 °C**. The binding constraint is the overflow, not the trapping. What boosted was *more seas* — each adds a channel while shrinking the area it must warm.

---

## v13 — the baseline chain *(2026-09-13/14)*

L1–L3 masks and terrain, EBM, L5 winds, L4 with the island rule, 1.5-layer thermocline, first SST.

Key derivations that survive unchanged into v17: **h₀ derived** (318 m, Earth benchmark 357 m against an observed 300–500); **g′(φ) latitude-varying** with an Arctic-halocline floor; **the island rule** (86 landmasses with their own constant of integration, Godfrey torque balance); **R_CHAN = 0** (the ACC reproduces with no form-drag brake, contra canon's calibrated 1.47e-6).

Errors found and fixed in v13, all documented in `derivations/09_thermocline_and_sst_v13.md`: the two Ekman velocities conflated (skin drift used to advect a 300 m layer — 40× too large); outcrop treated as clipping rather than as a physical surfacing of the warm layer; α integrated rather than evaluated at the endpoint (near-freezing water was coming out *less* dense than warmer water).

---

## Standing conventions

- **Report, don't tune.** Shortfalls are reported and diagnosed; only known correctness bugs are fixed.
- **Earth first.** No scaling is trusted until it reproduces Earth: the EBM (14.90 °C), h₀ (357 m), B_eff (3.1), the transport method (3.63 PW vs 5.5 observed → a stated ×1.51 bias).
- **Budgets before belief.** Every result is checked against a conservation constraint before it ships. This caught a 44 Sv overturning and a 2.38 PW transport that both looked plausible ingredient by ingredient.
- Northern coast temperatures are quoted **absolute**, never as anomalies against the zonal mean — that metric only works on Earth because most of the latitude band stays cold.

---

## Archive state at v17 *(2026-09-14)*

`MANIFEST.json` regenerated: **198 files, 1.45 GB**, SHA-256 for every one, baseline `v17`.

Transferred this session: the nine v17 scripts, six v17 reports, and eight v17 data files.
Four of those exceeded the 20 MB-per-file bridge limit (`l4_thermocline_v17` 233 MB,
`l5_winds_v17` 176 MB, `sst_overturning_v17` 77 MB, `l4_ocean_v17` 37 MB) and were split into
37 × 15 MB parts, committed, reassembled on the device and **checksum-verified against the
container originals** (`data/BIG_SHA256_v17.txt`, all four OK). The parts were then moved to
`_to_delete/v17chunks/`.

v13/v15/v16 data superseded by the v17 chain moved to `data/_superseded/` — nothing deleted.
`REBUILD_RISKS_v15.md` moved to `derivations/` and replaced by `REBUILD_RISKS_v17.md`.
`README.md` patched to the v17 baseline by `scripts/patch_readme_v17.py` (15 exact-match-once
edits, backup `README.md.pre-v17.bak`) — same discipline as the canon edit scripts, so a
drifted README aborts rather than half-applying.

**Canon is NOT yet updated to v17.** The v15 canon text (northern coasts 9.5–11.3 °C,
"Bergen-to-Dublin") describes a north that v17 does not produce. It should be rewritten from
the finished chain, not mid-flight.

**Habitability-bias log** (author ruling: keep the bias, log every application)

| version | lever | size |
|---|---|---|
| v14 | Northern Sea Walls — three walled seas built to make an overturning possible at all | +5 to +7 °C |
| v15 | basin area −25% via a 75°N polar ring | ~+1.2 °C |
| v15 | brine rejection with exported ice thickness (0.25 m) | ~+1.4 °C |
| v16 | interactive ice-albedo (this one is physics, and it cost the north 6.5 °C) | −6.5 °C net |
| v17 | none — v17 removed warming that was not paid for | −2.5 °C net |
