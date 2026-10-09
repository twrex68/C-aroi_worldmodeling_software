# Derivation 27 — marine proofs P1–P3 (R29-authorized; R30 annex)

**2026-09-21 (S8 continuation). Scripts: `c1_marine_proof_p{1,2,3}_v1.py`
+ `cearoi_render_v1.render_bathy`. Authority: R29 (three underwater
proofs in-phase) under the R30 annex contracts; stage-A registry NOT
required for these (P2/P3 synthetic per the annex; P1 uses the authored
passage controls only).**

## Shared contracts honored

z_bed only (+up, m); eta = 0 marine; depth = eta − z_bed inside wet
masks; genuine closed bed lows never filled; sediment nonnegative with
imposed reservoirs DECLARED (procedural reconstruction, no fictitious
closed budgets); all morphological parameters candidate values recorded
per report; no Earth constants transferred; plates state VE.

## P2 — synthetic margin (1,024 km @ 1 km) — GREEN

Variable shelf (power-law, sharp break) → 10 gully-cluster canyon heads
routed by the ENGINE V4 kernels with marine shelf-edge sources (not
rainfall), flux-scaled depth AND width, **routing on a noise-textured
surface so paths meander** (D8 on a smooth ramp walks 45/90° lines — a
recorded method lesson) → channel/levee trunks → per-trunk-system fan
apexes burying directional basement hills under basinward drape → quiet
floor. Gates: 100% source→outlet connectivity; quiet-floor band-RMS
ratio 1.001 (the quiet control measures floor AWAY from declared
sediment systems); nonnegative sediment; deterministic.

## P3 — synthetic ridge/transform/abyssal (2,048 km @ 2 km) — GREEN

Five-segment slow-spreading axis (axial valley kept readable beneath the
fabric), transform offsets 26–99 km with fracture-zone lineaments
persisting off-axis, sqrt-form subsidence (declared SHAPE prior),
axis-parallel abyssal-hill fabric (anisotropy ~7.9×) progressively
buried under off-axis drape (high-frequency RMS decay 0.18 near→far),
quiet draped far-field. Fast-spreading variant deliberately not run
(the annex's optional extension).

## P1 — Minith on the authored controls — GREEN, with a FINDING

Registered narrowest (R16): **(x=1370, y=2177)** on the 8192×3848 world
frame — the (y,x) reading lands inland; the (row 2177, col 1370) reading
sits in the LP–AU channel at ~11.1°S 60.2°E (verified on the art;
recorded so no session re-guesses). Water classified from the map art
(8.06 km backbone tier; strait domain = the E-W corridor band — the open
ocean also joins the seas around the southern landmass, so the band is
what makes the proof measure the STRAIT).

**Finding (→ ADQ-19 + the R15-1 exaggeration register):** the drawn
surface strait at the registered narrowest is **~325 km** wide vs
canon's 40 mi. Coasts are frozen, so canon is realized as the
**deep-channel throat**: 90–250 m banks flanking a channel that narrows
to **82 km effective (≤−400 m) width** at the −720 m sill and opens
eastward; three Libera-side deep pockets (−1,053/−1,213/−1,256 m —
canon's "deeps of a thousand meters or more"); thalweg monotone east of
the sill into Kunis (100-km smoothing, 25 m tolerance); Libera
background 96% inside the 90–650 brief. **Solver-grid check (annex §7):
at 64-km cells the resampled mask CLOSES the strait → the emitted FACE
CONTRACT (sill −720.1 m, effective width 82 km) is what a coarse
circulation solver must consume — never the resampled mask.**

## Method lessons recorded

1. Registered coordinates carry their axis order with them from now on.
2. Passage proofs need an explicit strait DOMAIN — connectivity alone
   follows any ocean detour.
3. Bank/deep thresholds interact with gates: a "bank" formula bottoming
   below the deep threshold silently classifies the whole strait deep.
4. Width gates measure transverse to the local thalweg, never along
   raster axes.

Outputs: `rf1/marine_proofs_20260921_v1/{p1_minith,p2_margin,p3_ridge}/`
(npz + report.json + plate); plates published as `marine_p*_plate.png`.
