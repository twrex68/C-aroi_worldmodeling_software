import io, os
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
def rd(p): return io.open(p, encoding="utf-8").read()
def wr(p, s): io.open(p, "w", encoding="utf-8", newline="").write(s)
A = "CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md"
f87 = """**F87 — The bathymetry pre-flight, RUN by a Sonnet runner (R115-4; 2026-10-01 19:18–20:05, 46 min; runbook
`worker_B1/RUNBOOK_bathymetry_preflight_v1.md` 3696500b…; logs `<scratchpad>/runner_bathy/`; the report was returned as text because
the tool refuses subagent report files, so its key numbers are kept here). Scratch only, on Agent N's 2 km prototype as the stand-in;
it ran beside the base-stitch runner. No crash, no step over budget, every script exit 0. An independent Sonnet checker (§15) is
verifying it.**

| step | result (the runbook's own criteria, read literally) |
|---|---|
| R-0 pins | PASS: 29 / 274 ALL MATCH, at the start and at the end |
| R-1 QA v4 proof, Kal Ushar | **FAIL**: `zero_where_v3_zero` false. Everything else true: the conditioned surface, conditioning, acc and strahler identical; Q_v4 = Q_v3 × 0.5891129, max rel. dev. 1.093e-07; only the expected report keys differ. **QA v4 is NOT installed** until the cells are explained. v3 178.4 s, v4 157.9 s |
| R-2 mouth diagnostics | PASS on all 12 sources: acc identical; max relq 1.4823e-07. 941 mouths: HIGH / MEDIUM / LOW 209 / 310 / 422. MOUTH-kethara-y2532-x4889: 77,374 m³/s, catchment 2.55 M km², shares 0 / 0 / 0 / 0.001, LOW. 6 large mouths are lake-fed (≥ 0.01). 4 confidences differ from `provisional_mouths_v2` |
| R-3 census | PASS. Tiles with any / ≥ 10% / ≥ 50% ocean: 909 / 859 / 700 at halo 0, 953 / 889 / 718 at 425 px, 967 / 901 / 725 at 594 px |
| R-4 eight cases | **FAIL on 4**. Replay is bit-exact on all 8. `delta_in_lock_guard` is a float32 ulp, not 0, on C1p (6.1e-05), C1, C6 and C4 (1.22e-04); the designer's smoke had the same. Halo sufficiency fails on C1_minith (core z up to 200 m on 408 cells, fans) and C6_kethara_fjord (991.6 m on 8,102 cells; canyon / fan; the distance field differs by 24.6 km). Cost 3.0–6.7 s per Mpx; peak ≤ 4.2 GB |
| R-5 tile independence | **FAIL**: the 9-tile run equals the monolith, but the half-shifted 2 × 2 tiling does not (40 m, 7,448 cells) |
| R-6 enclosed waters at ~8 km | PASS. Libera separates at a 200 km half-width (~400 km bottleneck); Holsein at 300 (~600); Palan and Kunis are open |
| R-7 the 2 km pre-pass | PASS: the extrapolated global time is 876–1,524 s |
| R-8 the Solis re-rank | the null is exact. Barrier totals: 8,706 km (0.301) on the k32 mouths and 8,526 km (0.3011) on the v2 union, for either wind; the per-island split moves with the wind (Opallas 290 → 577 km; Nocta 1,080 → 1,488 km; KETHARA-ISL-044 161 → 0). Plates `worker_B1/k46_runs/r8*/` |
| R-9 the extrapolation | synthetic operators, single process: 9.1 h median / 14.5 h worst at a 425 px halo; 11.5 / 18.3 h at 594 px; ×2 for the replay; compressed disk 77–98 GB per set. The ×3–5 production multiplier is UNMEASURED |
| R-10 cross-process replays | PASS: all 5 EQUAL |

- *Integrator reading (pending the check):* R-4's halo failures and R-5 show NON-LOCAL selection. Fan and canyon heads are picked per
  tile, and the distance field is capped by the tile's extent. The tile engine must take its far field from the global pre-pass and
  its features from global, position-keyed lists, and must mask locked cells exactly. → Worker B1, design item 5 (`b1_preflight_v3`
  + runbook v2; R-4 / R-5 rerun). R-1 → the checker locates the cells (suspected: negative runoff cancelling to exactly 0 under one
  scaling).

"""
t = rd(A); old = "\n## 5. Successes"; assert t.count(old) == 1
wr(A, t.replace(old, "\n" + f87 + "## 5. Successes", 1)); print("written F87")
