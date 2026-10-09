"""patch_docs_v18.py -- fold the v18 advective fix into VERSION_LOG, README and the risk register.

Same discipline as patch_readme_v17.py: every replacement must match exactly once or the
script exits having written nothing.
"""
import io, os, sys

def edit(path, edits, backup=True):
    src = io.open(path, encoding="utf-8").read(); orig = src
    for old, new in edits:
        n = src.count(old)
        if n != 1:
            sys.exit("ABORT %s: %d matches (need 1) for:\n%s" % (path, n, old[:90]))
        src = src.replace(old, new)
    if backup:
        io.open(path + ".pre-v18.bak", "w", encoding="utf-8").write(orig)
    io.open(path, "w", encoding="utf-8").write(src)
    print("%s patched (%d edits)" % (path, len(edits)))

V18 = u"""## v18 — the advective anomaly solved instead of guessed *(2026-09-14)*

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
| max \\|convergence\\| | 104,677 W/m² | **29 W/m²** |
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

"""

os.chdir(os.path.dirname(os.path.abspath(__file__)) if os.path.basename(os.getcwd()) == "scripts" else ".")

# ---- 1. VERSION_LOG: insert v18 above v17 --------------------------------------------------
edit("VERSION_LOG.md", [(u"## v17 — ocean heat transport moved inside the EBM", V18 + u"## v17 — ocean heat transport moved inside the EBM")])

# ---- 2. README ------------------------------------------------------------------------------
edit("README.md", [
 (u"**Baseline: v17** · last built 2026-09-14", u"**Baseline: v18** · last built 2026-09-14"),
 (u"read `REBUILD_RISKS_v17.md` before starting them.", u"read `REBUILD_RISKS_v18.md` before starting them."),
 (u"  REBUILD_RISKS_v17.md    READ FIRST before any L6-L9 rerun",
  u"  REBUILD_RISKS_v18.md    READ FIRST before any L6-L9 rerun"),
 (u"| **`sst_overturning_v17.npz`** | **the SST field** = EBM base (albedo and ocean terms already inside) + advection + the overturning *anomaly* | `sst_overturning_v17.py` |",
  u"| **`l4_advect_relax_v18.npz`** | the **solved** advective SST anomaly (advection-relaxation, bounded, zero-sum) | `l4_advect_relax_v18.py` |\n"
  u"| **`sst_overturning_v18.npz`** | **the SST field** = EBM base (albedo and ocean terms already inside) + the solved advective anomaly + the overturning *anomaly* | `sst_overturning_v18.py` |"),
 (u"   sst_overturning_v17.py                        advection + overturning ANOMALY → SST",
  u"   l4_advect_relax_v18.py                        solve u.grad(th) + lam th = lam T_env\n"
  u"   sst_overturning_v18.py                        solved advection + overturning ANOMALY → SST"),
 (u"- **B_eff = 3.1 W/m²/K** for zonal anomalies, Earth-calibrated on the North Atlantic drift.\n"
  u"  Replaces the old 0.67 derate, which was the same number arrived at by fitting.",
  u"- **B_eff = 3.1 W/m²/K** for zonal anomalies, Earth-calibrated on the North Atlantic drift.\n"
  u"  Replaces the old 0.67 derate, which was the same number arrived at by fitting. **Both**\n"
  u"  ocean heat terms are damped by it — the advective one through `lambda = B_eff/(rho cp h)`.\n"
  u"- **The advective anomaly is solved, not evaluated.** Steady advection-relaxation, upwind, so\n"
  u"  the operator is an M-matrix and a maximum principle bounds the answer: water arriving at a\n"
  u"  coast can never be colder than the coldest water it passed through. No clamp.\n"
  u"- **Outcrop poleward of the subpolar front is a result, not a failure.** Where h² ≤ 0 the\n"
  u"  column is used for velocity (right for barotropic flow); the heat depth is the inflow\n"
  u"  layer, 71–76 m from residence time and sill-capped at 427 m — within 3% of the 75 m mixed\n"
  u"  layer already in use."),
 (u"3. **Maris and Kal Torith carry −4.0 and −3.9 °C of wind-driven advective cooling** — new in\n"
  u"   v17, not the overturning, not investigated. It puts both below freezing against L/P's +5.8.",
  u"3. ~~Maris and Kal Torith advective cooling~~ — **closed in v18**: it was an artifact of a\n"
  u"   local balance with the wrong damping, no budget, no bound, and a clamp binding on 17–19%\n"
  u"   of those cells. All four coasts are now above freezing (+7.06 / +1.35 / +4.11 / +1.75)."),
 (u"9. **Any heat you add to the ocean must come from somewhere.**",
  u"9. **Solve transported quantities; do not evaluate them pointwise.** A local balance has no\n"
  u"   memory of where the water came from, so nothing bounds it and a clamp ends up standing in\n"
  u"   for the physics. An upwind advection-relaxation solve is an M-matrix and carries its own\n"
  u"   bound. If a field needs a clamp to be presentable, the clamp is the result.\n"
  u"10. **Any heat you add to the ocean must come from somewhere.**"),
])
print("\nAll documents patched to v18.")
