# -*- coding: utf-8 -*-
"""patch_docs_v19.py -- fold the v19 rerun into VERSION_LOG, README and the risk register.

Exact-match-once, aborts without writing on any miss.
"""
import io, sys

def edit(path, edits, backup=True):
    src = io.open(path, encoding="utf-8").read(); orig = src
    for old, new in edits:
        n = src.count(old)
        if n != 1:
            sys.exit("ABORT %s: %d matches (need 1) for:\n%s" % (path, n, old[:90]))
        src = src.replace(old, new)
    if backup:
        io.open(path + ".pre-v19.bak", "w", encoding="utf-8").write(orig)
    io.open(path, "w", encoding="utf-8").write(src)
    print("%s patched (%d edits)" % (path, len(edits)))

V19 = u"""## v19 — the four audit findings fixed, and the loop actually iterated *(2026-09-14)*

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

"""

edit("VERSION_LOG.md", [(u"## v18 — the advective anomaly solved instead of guessed",
                        V19 + u"## v18 — the advective anomaly solved instead of guessed")])

edit("README.md", [
 (u"**Baseline: v18** · last built 2026-09-14", u"**Baseline: v19** · last built 2026-09-14"),
 (u"read `REBUILD_RISKS_v18.md` before starting them.", u"read `REBUILD_RISKS_v19.md` before starting them."),
 (u"  REBUILD_RISKS_v18.md    READ FIRST before any L6-L9 rerun",
  u"  REBUILD_RISKS_v19.md    READ FIRST before any L6-L9 rerun"),
 (u"| **`l4_advect_relax_v18.npz`** | the **solved** advective SST anomaly (advection-relaxation, bounded, zero-sum) | `l4_advect_relax_v18.py` |",
  u"| **`ebm_v19.npz`** | the **derived** 2-D annual, winter and summer fields | `ebm_2d_v19.py` |\n"
  u"| `ebm_zonal_v19.npz` | the 1-D EBM solution the 2-D field is built from | `ebm_v19.py` |\n"
  u"| **`l4_advect_relax_v19.npz`** | the **solved** advective SST anomaly (advection-relaxation, bounded, zero-sum) | `l4_advect_relax_v19.py` |"),
 (u"| **`sst_overturning_v18.npz`** | **the SST field** = EBM base (albedo and ocean terms already inside) + the solved advective anomaly + the overturning *anomaly* | `sst_overturning_v18.py` |",
  u"| **`sst_overturning_v19.npz`** | **the SST field** = EBM base + both ocean terms, each as a zonal *anomaly* | `sst_overturning_v19.py` |"),
 (u"   l4_advect_relax_v18.py                        solve u.grad(th) + lam th = lam T_env\n"
  u"   sst_overturning_v18.py                        solved advection + overturning ANOMALY → SST",
  u"   l4_advect_relax_v19.py                        solve u.grad(th) + lam th = lam T_env\n"
  u"   sst_overturning_v19.py                        both anomalies → SST\n"
  u"   make_figures_v19.py                           audit renders -- LOOK at them\n\n"
  u"   The loop is run to convergence, not once. Three passes moved the coasts 0.63 then\n"
  u"   0.09 C: contraction 0.14. Report the movement; do not assume one pass is enough."),
 (u"- **The advective anomaly is solved, not evaluated.**",
  u"- **No inherited fields.** A field is derived from the version being built, or it is not\n"
  u"  used. v17/v18 took the 2-D longitudinal pattern from v16 while pinning it to v17's zonal\n"
  u"  profile, so every layer above ran on two different calibrations at once. If a rerun is\n"
  u"  authorised, everything it touches is re-derived — a field that is merely present is not\n"
  u"  evidence that it is current.\n"
  u"- **Both ocean heat terms are zonal ANOMALIES here.** The EBM owns every zonal mean.\n"
  u"- **The advective anomaly is solved, not evaluated.**"),
 (u"1. **Köppen months** — settled as 30 Earth days, so L7 bins the year into ~20.7 bins, not 12.\n"
  u"   Nothing downstream has been rewritten to that yet.\n"
  u"2. **Seasonal EBM land amplitude is 66 °C** at 60°N — carry forward v12's\n"
  u"   `16_ocean_land_advection.py` and `17_continental_summer_heating.py` or continentality is\n"
  u"   absurd. The ocean half of the seasonal field is sound.",
  u"1. **Köppen months** — settled as 30 Earth days, so L7 bins the year into ~20.7 bins, not 12.\n"
  u"   Nothing downstream has been rewritten to that yet.\n"
  u"2. **15% of walled-sea cells are warmer than their own inflow water** (8.45 °C), peaking at\n"
  u"   19.8 °C at 58.9°N — found by the v19 figures, not by any scalar test. The shorter decay\n"
  u"   length lands the mouth heat in too small an area."),
])
print("\nAll documents patched to v19.")
