"""patch_readme_v17.py -- bring README.md from the v15 baseline to v17.

Targeted, exact-match-once edits (same discipline as canon_v14_edits / canon_v15_edits):
every replacement must match exactly once or the script exits without writing, so a
README that has drifted cannot be silently half-patched.
"""
import sys, io

P = "README.md"
src = io.open(P, encoding="utf-8").read()
orig = src

EDITS = [
("**Baseline: v15** · last built 2026-09-14 · `modeling/cearoi_model/`",
 "**Baseline: v17** · last built 2026-09-14 · `modeling/cearoi_model/`\n\n"
 "Version history, with the diff and the reason for each change, is in `VERSION_LOG.md`."),

("Layers L1–L5 are built and current; **L6–L9 have not been re-run since v12 and are stale** — read `REBUILD_RISKS_v15.md` before starting them.",
 "Layers L1–L5 are built and current; **L6–L9 have not been re-run since v12 and are stale** — read `REBUILD_RISKS_v17.md` before starting them."),

("  REBUILD_RISKS_v15.md    READ FIRST before any L5-L9 rerun",
 "  REBUILD_RISKS_v17.md    READ FIRST before any L6-L9 rerun\n"
 "  VERSION_LOG.md          what changed at each version, and why"),

# --- current data table -------------------------------------------------------------
("| `l5_winds_v13.npz` | u, v, τx, τy, **curl**, P, T (annual EBM) | `l5_winds_v13.py` |",
 "| `l5_winds_v17.npz` | u, v, τx, τy, **curl**, P, T (annual EBM) | `l5_winds_v17.py` |\n"
 "| **`ebm_v17.npz`** | annual + seasonal EBM **with interactive ice-albedo and the ocean heat term** | `ebm_v17.py` |\n"
 "| **`q_ocean_v17.npz`** | **zero-sum ocean heat-flux convergence** Q(φ,λ), the EBM's ocean term | `q_ocean_v17.py` |"),

("| `thermo_constants_v13.npz` | h₀ = 318 m, g′(φ) | `thermo_constants_v13.py` |",
 "| `thermo_constants_v17.npz` | h₀ = 310 m, g′(φ) | `thermo_constants_v17.py` |"),

("| **`l4_ocean_v15.npz`** | barotropic ψ **with the island rule** | `l4_ocean_v15_islands.py` |",
 "| **`l4_ocean_v17.npz`** | barotropic ψ **with the island rule** | `l4_ocean_v17_islands.py` |"),

("| `l4_thermocline_v15.npz` | warm-layer thickness h, outcrop mask, layer-mean and drift velocities | `l4_thermocline_v15_run.py` |",
 "| `l4_thermocline_v17.npz` | warm-layer thickness h, outcrop mask, layer-mean and drift velocities | `l4_thermocline_v17.py` |"),

("| **`sst_overturning_v15.npz`** | **the SST field** = advection + overturning + ice-albedo | `sst_overturning_v15.py` |",
 "| **`sst_overturning_v17.npz`** | **the SST field** = EBM base (albedo and ocean terms already inside) + advection + the overturning *anomaly* | `sst_overturning_v17.py` |"),

# --- pipeline -----------------------------------------------------------------------
("""L-EBM  climate baseline
   ebm_v13.py                                    annual 1-D EBM, Earth-benchmarked
   ebm_seasonal_v13.py                           seasonal cycle, winter ocean field

L5     winds
   l5_winds_v13.py                               Hadley + geostrophic, τ and curl

L4     ocean
   thermo_constants_v13.py                       h₀ derived, g′(φ)
   l4_ocean_v15_islands.py                       Stommel + ISLAND RULE → ψ
   l4_thermocline_v15_run.py                     1.5-layer h, outcrop, velocities
   find_north_basins_v13.py                      spill depths, trapped basins
   sst_overturning_v15.py                        overturning + ice-albedo → SST""",
 """L-EBM  climate baseline           (OUTER LOOP: EBM → winds → ocean → Q → EBM)
   ebm_v17.py                                    annual + seasonal EBM, interactive
                                                 ice-albedo, ocean heat term on the RHS
   q_ocean_v17.py                                zero-sum ocean convergence from the
                                                 previous iterate's ψ and thermocline

L5     winds
   l5_winds_v17.py                               Hadley + geostrophic, τ and curl

L4     ocean
   thermo_constants_v17.py                       h₀ derived, g′(φ)
   l4_ocean_v17_islands.py                       Stommel + ISLAND RULE → ψ
   l4_thermocline_v17.py                         1.5-layer h, outcrop, velocities
   find_north_basins_v13.py                      spill depths, trapped basins
   sst_overturning_v17.py                        advection + overturning ANOMALY → SST

   The loop is run once through in this order. q_ocean consumes the ocean solution and
   the EBM consumes q_ocean, so a rerun means going round again, not editing in place."""),

# --- rulings ------------------------------------------------------------------------
("- **h₀ = 318 m, derived**", "- **h₀ = 310 m, derived**"),

("- **R_CHAN = 0.** The ACC reproduces at 230 Sv (canon 232)",
 "- **R_CHAN = 0.** The ACC reproduces at 210 Sv (canon 232)"),

("- **Available, not applied:** a second overflow mouth per sea (+4.6 °C).",
 "- **Ocean heat transport lives inside the EBM.** The drift is a *redistribution* of the\n"
 "  transport `D` already carries, not an addition to it: the three seas' gain is charged\n"
 "  against the 0–56°N ocean that feeds them, and the field integrates to zero (3.9e-17 PW).\n"
 "- **Ice-albedo is interactive and lives in the EBM**, keyed to the fraction of the year\n"
 "  under ice. Global albedo 0.31648 is emergent against canon's 0.31506.\n"
 "- **B_eff = 3.1 W/m²/K** for zonal anomalies, Earth-calibrated on the North Atlantic drift.\n"
 "  Replaces the old 0.67 derate, which was the same number arrived at by fitting.\n"
 "- **The ocean transport ceiling is 2.77 PW**, from the EBM's own diffusive transport rather\n"
 "  than a scaling of Earth's 0.5 PW. v17 uses 1.44 PW / 34 Sv.\n"
 "- **Köppen uses 30-Earth-day months.** A Cëaroi calendar and a translation get built in the\n"
 "  culture layer.\n"
 "- **The habitability bias is kept, and every application is logged** in `VERSION_LOG.md`.\n"
 "- **Available, not applied:** a second overflow mouth per sea (+4.6 °C)."),

# --- invariants ---------------------------------------------------------------------
("the Norway warming method (+18.8 °C vs observed +10–15, hence the 0.67 derate) were all checked this way — and the ceiling check caught a 44 Sv overturning that would otherwise have shipped.",
 "B_eff (3.1, from the North Atlantic drift), and the transport method (3.63 PW against an observed 5.5, hence a stated ×1.52 bias) were all checked this way — and the ceiling check caught a 44 Sv overturning that would otherwise have shipped.\n"
 "9. **Any heat you add to the ocean must come from somewhere.** The EBM's `D` already carries\n"
 "   the planet's whole poleward transport. A basin warming is a redistribution within it; the\n"
 "   source region must be charged, and the field must integrate to zero. Three versions added\n"
 "   heat from nowhere before this was caught."),

# --- open items ---------------------------------------------------------------------
("""Full list with severity in `REBUILD_RISKS_v15.md`. The four blocking ones:

1. **Hard sector edges in the SST field** — 9.58 °C between adjacent cells. Will print rectangular artifacts through L6/L7.
2. **Ice-albedo double-count risk** — decide whether it lives in the EBM (correct) or as the post-hoc field (current). If the EBM, `A` must be re-tuned.
3. **Köppen months** — a twelfth of a Cëaroi year is 51.7 Earth days, not 30. Every month-counting threshold is affected.
4. **Seasonal EBM land amplitude is 66 °C** at 60°N — carry forward v12's ocean-advection and continental-heating corrections or continentality will be absurd.

Also unresolved: N subpolar gyre 129 Sv against canon 190; Austral momentum cross-check 1.5× rather than 3×; no salinity *field*; the meridional walls need a tectonic origin story.""",
 """Full list with severity in `REBUILD_RISKS_v17.md`. Two of v15's four blockers are closed
(sector edges 9.58 → 0.95 °C; ice-albedo now interactive inside the EBM). The three that
block L6:

1. **Köppen months** — settled as 30 Earth days, so L7 bins the year into ~20.7 bins, not 12.
   Nothing downstream has been rewritten to that yet.
2. **Seasonal EBM land amplitude is 66 °C** at 60°N — carry forward v12's
   `16_ocean_land_advection.py` and `17_continental_summer_heating.py` or continentality is
   absurd. The ocean half of the seasonal field is sound.
3. **Maris and Kal Torith carry −4.0 and −3.9 °C of wind-driven advective cooling** — new in
   v17, not the overturning, not investigated. It puts both below freezing against L/P's +5.8.

Also unresolved: N subpolar gyre 137 Sv against canon 190 (partly explained — the walls
partition the region); Austral momentum cross-check 1.5× rather than 3×; no salinity *field*;
the meridional walls need a tectonic origin story."""),

# --- derivations table ---------------------------------------------------------------
("| `CEAROI_STAR_AND_CLIMATE_v13.md` | star block, greenhouse, EBM calibration |",
 "| `CEAROI_STAR_AND_CLIMATE_v13.md` | star block, greenhouse, EBM calibration |\n"
 "| `REBUILD_RISKS_v15.md` | the v15 risk register, superseded by `REBUILD_RISKS_v17.md` |"),
]

for old, new in EDITS:
    n = src.count(old)
    if n != 1:
        sys.exit("ABORT: %d matches (need exactly 1) for:\n%s" % (n, old[:90]))
    src = src.replace(old, new)

io.open(P + ".pre-v17.bak", "w", encoding="utf-8").write(orig)
io.open(P, "w", encoding="utf-8").write(src)
print("README.md patched to v17 (%d edits); backup README.md.pre-v17.bak" % len(EDITS))
