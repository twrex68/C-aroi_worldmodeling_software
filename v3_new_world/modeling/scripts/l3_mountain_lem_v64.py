#!/usr/bin/env python3
# REUSE CHECK: v63 scopes existing family-carve operands by complete lone ID.
# Off is the v62 scientific path; changed inputs require full-source dependency planning.
# REUSE CHECK: v62 extends the existing post-model lone target and pass ramp.
# Both options are off by default; raw growth and checkpoint identities are unchanged.
# REUSE CHECK: v60 owns the lone height budget; v61 adds its
# opt-in identity to every tile checkpoint signature.
# REUSE CHECK: v59 owns the lone cone, family roughness and local
# ceiling guard; v60 budgets their combined start height.
# REUSE CHECK: v58 owns exact Stage D preparation and trace;
# v59 only permits one measured author-directed review exception.
# REUSE CHECK: Stage D v57 owns the refusal trace; v58 adds
# opt-in report-only samples of its existing preparation stages.
# REUSE CHECK: Stage D v56 owns the local cone, roughness and
# refusal guard. v57 adds opt-in report-only evidence.
# REUSE CHECK: Stage D v55 owns the terrain path; v43 already reads
# per-cell lone targets. v56 repairs the compact-summit gate only.
# REUSE CHECK: Stage D v54 owns the plateau-lone cone and tile contracts.
# v55 bounds that cone to each cell's approved local ceiling, opt-in.
# REUSE CHECK: Stage D v53 already owns optional pit tracing and tile jobs.
# Repair the no-trace worker boundary in the same line; no terrain math change.
# REUSE CHECK: Inspected code inventory, registry, LP handoff, Stage D v52,
# erosion v6/v7 and its own checkpoint/callback path. Extend Stage D in
# the same line for a diagnostic prefix; no new runner or terrain math.
# REUSE CHECK: Searched code inventory, registry, LP handoff, Stage D v51,
# erosion v6/v7. Extend Stage D's checkpoint and v6's existing pit count;
# no new runner, engine, terrain equation, or parallel producer line.
# REUSE CHECK: Searched code inventory, generation registry, scripts, and latest handoff.
# Closest: Stage D v50 owns exact-window guards; Stage C v33 selects Carry tiles;
# source-support v13 verifies tile bytes. This extends Stage D v50's guard only.
"""
v43 (2026-10-06, Sonnet 5 builder; follow-up to the D47/R135 window proof, builder_V25PROOF): the
`one_summit_per_lone` GATE ONLY becomes R135-aware -- no terrain/array computation changes (z/dom/zs/z_raw and
every np.save are byte-for-byte what v41 produces; proved by hash + np.array_equal on a window, both flags). The
proof found this gate (not the plan's named `ceiling_zero_exceedance`, which stayed green throughout) turns RED
under the v25 --stamp-base-rise ON field: a connected cls==5 "lone" component can carry a non-uniform
ceiling/lone_target across its own footprint (v25's radius=10 base-rise is local), or merge several separate
little massifs by incidental 8-connectivity, so competing near-top summits legitimately spread > 5 km apart used
to fail outright. v43 keeps the existing single-scalar check (spread_km<=5: `abs(top-tref)>1.0`, bit-identical to
v41) for the ordinary tight-single-peak case, and for spread_km>5 instead checks EVERY near-top (within 0.5 m of
the realized max) pixel against ITS OWN local `lone_target` (the same field key v41 already loads as `ltgt`, which
Stage C v25 re-derives post-raise into -- nothing is read that v41 didn't already read, and no rise is
reconstructed): a tie is legitimate iff every tied pixel sits within the gate's existing 1 m tolerance of its own
target; any pixel still off its own target by more than that still fails the gate. Flag-independent (always
active); on an unraised field the spread>5 branch is never exercised (confirmed empirically: 0 of 7 lones on the
proof's unraised w2 window exceed 5 km spread), so v43 == v41 on every gate and every array for that case too.
v39 (2026-10-02, Sonnet 5 builder; R123-4, S1, audit F104): --erod-bands gains a LOCAL per-pixel
strike (SET key strike=domain|local, default domain = v38 bit-exact). domain keeps v38's
erod_band_field call UNCHANGED (one structure-tensor strike averaged over the whole growth domain).
local computes a PER-PIXEL strike (erod_band_field_v39_local): the structure tensor of the same
low-pass start relief, smoothed at sscale km (default 60, not domain-averaged); coherence
c = (l1-l2)/(l1+l2). An oriented band is built for each of bins (default 12) strike angles from the
SAME base noise and the SAME along/across sigmas as v38 (rotate -> anisotropic gaussian -> rotate
back), blended per pixel between the two nearest bins (angles mod 180); where c < cmin (default 0.2)
the blend moves toward an ISOTROPIC band (sigma = sqrt(along*across)) with weight (1 - c/cmin). A
sheet over ~40M cells computes the field on a grid coarsened to <= 1.5 km (never coarser than
across/3) and upsamples the multiplier bilinearly. Every flag off, or strike=domain, == v38 bit-exact.
v38 (2026-10-02, Builder B; R123-4, the medium update -- comb/orientation repair): THREE independent,
default-OFF flags, all argument-only / gated so every flag off == v37 bit-exact. --routing {d8,dinf}
(Stage-D flow through cearoi_erosion_v7; dinf = D-infinity receivers+accumulation+incision+sediment, a
less raster-locked skeleton; threaded per worker via _ROUTING38; '|rt38:dinf' on the base signature when
on). --erod-bands (spatially correlated erodibility bands ALONG the domain strike folded into km during
growth, deterministic seed sha256('erodband2:'+slug); '|eb38:...' when on). --fit-texture-preserve
(post-model: restore the raw high-pass texture at the fitted envelope amplitude on the upland fitted
cells; the tile signature is UNCHANGED). A documented C1/C2 extension point precedes _grow.
v37 (2026-10-01, agent_M; R108-4): --tile-plan-splice -- a re-rolled tile's groups whose own inputs equal the reference
plan's (a per-group hash over the group's dependency set) keep the reference checkpoint's heights (kept as tile_NNNN_ref35.npz),
so an island rebuilt in a bucket tile does not recompute its tile-mates. Every flag off == v36 bit-exact.
v36 (2026-10-01, agent_K; R107-10, Stage H): THE SHEET GEOMETRY THROUGH cearoi_s12_sheet_geom_v2 -- the world-island
frames run (a slug with a frame record gets a LatLonSheet: an AffineSheet on a synthetic NativeTransform record, the
same arithmetic); PROJECT from the env var CEAROI_PROJECT when set (a copy run outside scripts/); a latlon frame's
report adds sheet_geom_v36; the strata benches / inner gorge branch taken only when a type-4 cell carries a strata
height (Stage C's canyon plateaus always do; the Stage H type-4 shields carry none). The eleven sheets == v34 bit-exact.
v35 (2026-10-01, agent_M; R108-4): THE TILE PLAN -- --sig-field-as (the base tile signature takes the archived field's
path), --tile-plan / --tile-plan-ref / --tile-plan-strict / --plan-only (per tile an input hash over its dependency set:
the own cells, the non-seed cells connected to them, the resample stencil; a tile whose hash differs from the reference
plan's gains |in35:... and re-rolls, the rest resume). Every flag off == v34 bit-exact.
v34 (2026-09-29, agent_J): THE SHEET GEOMETRY THROUGH cearoi_s12_sheet_geom_v1 -- Polnaria (the azeq sheet) runs: the tile
frame, the point steps, the row steps and the gate frame come from the adapter (the ten sheets: the NativeTransform
arithmetic of v33, the same operations; Polnaria: its azeq per-cell frame, never resampled); report sheet_geom_v34 on an
azeq sheet. The ten sheets == v33 bit-exact.
v33 (2026-09-29, agent_H2; R106-5 follow-up): THE INVERSE ISOTROPIC RESAMPLE, no new flag. v32 resampled a tile only when
its N-S cell was the coarser axis (fiso = len_y / len_x >= ISO_MIN); a tile whose E-W cell is the coarser axis (Maris
0.2551 x 0.6339 km, fiso 0.40) ran natively under either --iso-mode. v33 adds the mirror for fiso <= ISO_INV = 1 / ISO_MIN:
'coarse' = the ROWS DOWN to the E-W cell length (Hc = round(Ht fiso); a 0.5 / fy Gaussian along y then linear sampling;
gyy / gxy and the area / fy; back by linear interpolation along y), 'fine' = the COLUMNS UP to the N-S cell length
(Wc = round(Wt / fiso); linear; the geometry at the model columns' latitudes, gyx / gxx and the area / fx; back by a 0.5 fx
Gaussian along x and linear interpolation). Planned per tile in the main process (_iso33_plan, the aspect measured as
_tile_job measures it); the tile signature gains '|iso33:...'; the ledger's iso_factor / resampled say what was done (+ an
iso33 record); the report gains iso_inverse_v33. (2) THE RESUME HANDLES CLOSED: the tile-checkpoint check and _grow's
partial read now close the .npz they read (on Windows the open handle made a re-rolled tile's os.replace fail, WinError 5,
and a tile resumed from a partial could never save its next chunk nor unlink it, WinError 5 / 32). A fresh run never
takes those paths. A sheet whose tiles all have fiso > ISO_INV == v32 bit-exact.
v32 (2026-09-29, agent_H; R106-1, ADQ-135 a): --hill-headroom [SET] -- THE HILL KINDS FIXED AT SOURCE on every sheet: for
the type-2 groups of the 'hill and valley' / 'rolling' regions (1) v21's run-uplift multiplier on the widened peak
max(upl_peak, upl_mean + HH_MARGIN_M) (the tiles holding a changed cell re-roll, '|hh32:...'; the rest resume), (2) the
cells within HH_EXCL_KM of a lone stamp left out of the fit's statistics, (3) one fit whatever r_g: v30's shaped lift
meeting the mean, the symmetric scale on margin' = max(upl_peak - upl_mean, HH_MARGIN_M), no adjustment pass, no v21
p99 step, the knee at upl_mean + UPL_PEAK_K margin'; the small-cell case's part 2 disabled; option sloc (a local s,
default off). Report hill_headroom_v32.
Flag off == v31 bit-exact.
v31 (2026-09-28, agent_G2; R105, the small-cell sheets): --small-cell-case [SET] -- THE SMALL-CELL CASE, active only when
the sheet's mean cell step < SC_STEP_KM (1.0 km: Kal Torith, Sironia, Maris; every other sheet == v30 bit-exact):
(1, D30) a range component whose envelope ratio q < SC_R_TEX is fitted as a broad part (masked Gaussian low-pass at
SC_LO_KM) scaled to fit the envelope and a texture kept at r_hi = max(r_lo, SC_R_TEX), the valleys' extra deepening
softened above the base; its R91 margins likewise; (2, D31) the 'hill and valley' / 'rolling' regions' peak margin
floored at SC_MARGIN_M and, on v30's fallback, the model's relief kept (a rational soft cap, the mean met, s <= 1 guarded by SC_CAP_SHARE);
(3) optional erodibility variation SC_KVAR / channel-initiation area SC_ACC on the case's range / region cells. Report
small_cell_case_v31. Flag off == v30 bit-exact.
v30 (2026-09-28, agent_E; Kethara KE-2): THE LOW-HEADROOM FALLBACK of the type-2 group fit -- a group whose mean-fit
scale r_g exceeds UPL_SCALE_MAX (3.0) is not scaled: a shaped additive lift (lambda x the target rise) meets its mean
with the model's relief, then (UPL_FALLBACK_MODE 'symmetric') the relief around the target is scaled to the peak margin
(s = min(1, 1 / e99), the mean kept) and the knee applied (v21's cap with --upland-peak-fit); the fallback groups enter
the r_g spread at 1. Report upland_fit_v30. Groups with r_g <= 3 (and no fallback group within the spread) == v29.
v29 (2026-09-27, agent_G; the Kethara refit on G5): the fjord DISSECTION TIME carried inside the fjord-detail set --
t=NN in --fjord-detail-set replaces the type-1 entry of the transient's T (exactly --upl-t 1:NN's use), so --upl-t
stays at the chain's value and the base tile signature is unchanged; t > 0 with a type-1 --upl-t entry is refused; the
affected set gains the type-1 cells and the plateau stamps on their clock, suffix |fd29:<model inputs incl. t>; report
fjord_detail_v28.fjord_time_v29. Flag off == v27 bit-exact.
v28 (2026-09-27, agent_G; R104-8, Kethara's fjords): --fjord-detail -- MULTIPLE LEVELS OF DETAIL in the R94 fjord upland
(type 1) through the landscape model: (a) a seeded start relief at nested scales (FJD_REL, fractions of the local
pre-raise) on the pre-carve plateau, (b) lithologic erodibility variation K x exp(FJD_KVAR n) at FJD_KSC km, (c) an
optional lower channel-initiation area (FJD_ACC beyond FJD_ACCD km of the water), (d) the fjord time via --upl-t 1:NN,
(e) the fjord run uplift x FJD_UFRAC, (f) FJD_PEAKFIT: v21's D28 peak fit on the type-1 groups (the above-mean excess
scaled to the peak margin, the means re-met, the knee cap at upl_mean + FJD_PEAK_K x margin: the v10 knee crushed the
grown remnants onto a smooth cap, D25); the noise a km-isotropic cubic B-spline lattice (window == full sheet).
--fjord-detail-set overrides. The R94 mean fit is v27's. Tiles holding a changed fjord cell carry |fd28:<model inputs>.
Report fjord_detail_v28. Flag off == v27 bit-exact.
v27 (2026-09-27, agent_E; the island plateau contract, Stage C v18): --upland-peak-fit also fits the ISLAND (type-3)
groups' top: v10's p99-to-level scale kept, the knee cap of their cells lifted to the cell's upl_peak + (capL - L),
capL = L + UPL_ISL_K (L - base) (0.15; <= 3,000 m; <= a higher drawn stamp's own target; >= L), the ceiling lifted to
it (the uncarved plateau top was held at ~0.92 L under the old knee). Report island_peak_fit_v27. Flag off == v26
bit-exact; types 1, 2, 4 unchanged.
v26 (2026-09-27, agent_E; the coordinator's decision on v25): with --region-kinds, the LONES standing on a region keep
v24's treatment -- their plateau background from the type-2 pre-raise at UPL_Q0[2] and, where their nearest upland cell
is a non-default region cell, the TYPE clock T_my[2] (>= LONE_T_MIN_MYR); the region's rough country (its cells and
the plateau hills) keeps v25's per-kind q0 / T. The tile signature's affected set is exact (the non-default region
cells and the plateau hills whose background or clock they change). Report region_kinds_v25.lones_v26 / tiles_v26.
Flag off, or the default table == v25 == v24 bit-exact.
v25 (2026-09-27, agent_E; R104-3 / ADQ-131 a): --region-kinds <bindings json> -- the transient uplands' pre-raise
fraction q0 and run time T PER REGION KIND for the bound rough-country regions (type-2 cells of upl_group >= 40000):
each region's kind (and each province's, where the bindings give province_kinds, blended as Stage C blends the kind
fractions) sets (q0, T) from REGION_KIND_DISSECTION (every kind 0.75 / 25 Myr by default = v24 with --upl-t 2:25;
--region-kind-set "KIND:Q0:T,..." overrides). The per-cell T replaces the type clock of those cells (plateau lones
and hills on them follow their nearest upland cell, as before); R95 lone clusters (10000+), fjords, islands and canyon
plateaus are unchanged. Tiles a non-default kind setting reaches carry "|rk25:..." in their signature (the rest keep
v24's and resume). Report region_kinds_v25. Flag off == v24 bit-exact; flag on with the default table == v24 bit-exact.
v24 (2026-09-27, agent_D; LP pass complex 14): --pass-ramp -- a shaped two-sided pass whose route proof fails (no
route under the control + tol with steps <= the grade limit, or the usable crest share short) takes the GRADED
APPROACH FLOOR: the domain cells of its complex and approach zones under max_c(Hc(c) - PASS_RAMP_G x distance)
(PASS_RAMP_G = 0.9 x the proof's grade limit) are raised to it; the proof is untouched (ADQ-119); passes the proof
already proves are left bit-exact. Post-model (the tile signature is v23's). Flag off == v23 bit-exact.
v23 (2026-09-26, F46): a plateau lone LOWERED to its target takes a multiplicative fit about its edge level
(inside --lone-prominence; the additive v12 form stays for raising). Flag off == v22 == v20 bit-exact.
l3_mountain_lem_v22.py -- l3_mountain_lem_v21 with (v22, agent_A2) the --lone-prominence CONES loop repaired: the apex on the
current summit unless the target exceeds every footprint cell, one top asserted, the model's incisions carried, the
footprint / 2-cell ring / raised cells filled to their spill level, a second pass that re-checks every lone and rebuilds
a cone whose prominence failed, specks (< 5 px) exempt from the shape gate only (reported), and the shape gate over
closed depressions in Stage D domain cells only (the coordinator's option a; held-cell ones reported as held_depressions).
No new flags; the flag off = l3_mountain_lem_v21 bit-for-bit.

l3_mountain_lem_v21.py -- v20 with (D28) --upland-u-headroom: the type-2 uplands' run uplift scaled by their headroom
(upl_peak - record) / UPL_U_HREF, clipped [UPL_U_MIN, 1] (the bound regions no longer take ~1 km of uplift for +150 m of
target), and --upland-peak-fit: after the mean fit of each type-2 group, a p99 fit of its above-mean excess to the peak
margin, the mean re-met, the knee at upl_mean + UPL_PEAK_K x (upl_peak - upl_mean), the ceiling lifted to it (no
smooth cap under upl_peak). Both off = v20 bit-for-bit.

l3_mountain_lem_v20.py -- v19 with (R102-6) the held divide along the whole mountain boundary of a shaped pass (its complex and
approach zones) out to 15 km from the crest and the released approaches' erosion capped (x0.1) during the model (the LP
wind gaps), the masked 3x3 flatness test, and a raised lone built as a cone centred on its stamp core when the raise exceeds
its modelled relief. No new flags; both off = v18 bit-for-bit.

l3_mountain_lem_v19.py -- v18 with --pass-saddles (ADQ-112 / R100-4, D23: the held pass polygons inside ranges become broad
saddles -- enclosed pockets absorbed, the crest held at the record height and its divide spur into the flanks held, the
approaches released on a saddle start, carved and fitted, the approach margins faded, the complex capped at the crest + tol,
a route PROOF in the report; only tiles holding a changed cell rerun) and --lone-prominence (ADQ-113 / R100-5, D24: every
lone fitted after the hills and checked against its local base and high ground; a lone under P_min is re-based, with a cone
for tiny lones and spikes, or the upland lowered when a tier cap prevents the raise; post-model, tiles resume). Default OFF =
v18 bit-for-bit.

l3_mountain_lem_v18.py -- v16 with --plateau-hill-base-fit (D27, third step): each plateau hill's grown relief is rescaled
about a per-cell base (the plateau level of the raise plus the plateau fit's change) to the stamp's authored relief, as
ordinary hills are rescaled about their start (R19). v17 (one base per component) is not carried: it dragged components
that span plateau and plain below their start. Default OFF = v16 bit-for-bit. Tile signature unchanged.

l3_mountain_lem_v16.py -- v14 with the D27 repair behind --plateau-hill-ceiling: the plateau hills (hill stamps lifted onto a
transient upland) take a ceiling lifted with their start, following the plateau fit, and the class-6 soft knee; the v12 code
lifted their start but left the R19 cap of the record, so the guard clamp held about half of their cells flat on it
(ET v4 19,109 cells, LP v5 32,564). Default OFF = v14 bit-for-bit. The tile signature is unchanged (v13/v14 tiles resume).
(v15, the unused "start above target" rule, is not carried.)

l3_mountain_lem_v14.py -- v13 with the one-summit rule applied to plateau lones too (LP v4 kept two twin-topped
plateau lones).

l3_mountain_lem_v13.py -- v12 with a SOFT CEILING (no flat summit mesas; --hard-ceiling = v12), the R99 INNER
GORGE of the canyon plateaus (--no-gorge = v12), and FAMILY ROUGHNESS v2 (--family-rough-v 2: start relief and
lithologic variation, no uplift variation; v1 = v12).

l3_mountain_lem_v12.py -- v11 with the TRANSIENT UPLAND MODE (R94/R95/R98 "raise, then carve"): upland cells start on
a raised pre-carve surface and are carved for their own time T by a time-compressed landscape model (no ring
scarps at lone footprints); --upland-mode grow = v11.

l3_mountain_lem_v11.py -- v10 with the group tiles run in parallel worker processes (--workers), atomic
checkpoints, and a rebuilt pool after a host crash (defect D8). The per-tile arithmetic is v10's.

l3_mountain_lem_v10.py -- v9 + the UPLAND REGIONS fit (R94 fjord coasts, R95 lone clusters, R98 islands: mean /
peak targets, soft knee), lone summits from Stage C v9 lone_target, and chunked checkpoints for long tiles.

l3_mountain_lem_v9.py -- v8 with the isotropic tiles resampled to the FINER axis (maximum native detail, R93-4;
--iso-mode coarse = v8) and --family-carve CODE:ACC:DMULT[:KMULT] overrides (the fjord calibration, R93-1).

l3_mountain_lem_v8.py -- v7 with lone identity enforced: secondary tops within 1 m of a lone's summit and > 5 km
from it are lowered to summit - 1 m (a twin-peaked Ela Tarem lone broke the one-summit gate).

l3_mountain_lem_v7.py -- v6 with the domain floor capped at the ceiling (a Riftlands hill at record -176 m was lifted to
+1 m above its -76 m cap on the LP sheet run, the one ceiling-gate failure of mountain_lem_20260925_v1_lp).

l3_mountain_lem_v6.py -- Stage D on the FULL SHEET (ADQ-98 GO; the author 2026-09-25: "build full sheet, include plains
uplifts, cliffs, carving, and all"). v5's physics (engine v6, per-type carving fields, balance stop, per-range linear
rescale to the envelope with the [0.2, 5] clip, ceilings, gates), with:

 1. THE LEM DOMAIN = the uplifted mountain-stage cells: range, lone, hill and the R91 margin classes (4, 5, 6, 11),
    unprotected, u > 0. Every other cell (plains, valleys, pass corridors, the Riftlands, cliffs, water) is HELD at its
    record height as the mountains' base level: the plains are Stage F's (ADQ-70/71: re-detailed from v13 with soft
    conservation), and the v5 sweep windows' free erosion of plains (60 Myr of stream power with no uplift) is not a
    plains model;
 2. GROUP TILING (exact under 1): the domain is split into groups, 8-connected after a GROUP_PX dilation, so distinct
    groups are > 2 GROUP_PX apart with only held ground between them and drain independently. A group whose bbox
    exceeds SMALL_PX runs in its own tile (bbox + BUFFER_PX of held ground; the tile border drains); smaller groups are
    bucketed per BUCKET_PX cell. Other groups' cells inside a tile are held; only the tile's own cells are written back.
    Each tile stops at ITS OWN balance (crest p99 growth < 0.1% per step over 10 steps; >= 20 steps). Tiles checkpoint
    to --work and a rerun resumes (the host is unstable: memory note host-tooling-pitfalls);
 3. the R91 margins (class 11) take the rescale factor of their nearest range component, about their own start; each
    HILL component (R19: variance on the local mean) is rescaled so its p99 meets its record p99, then the hill cap;
 4. gates and metrics on the full sheet as v5, plus the tile ledger;
 5. ISOTROPIC TILES: the native cell is up to ~2.4:1 at high latitude (LP north 0.93 x 2.25 km) and the channel network
    combs E-W on it; each tile whose aspect is >= ISO_MIN runs on a grid resampled E-W to its N-S cell length (the
    physical resolution is the coarser axis anyway) and returns by linear interpolation along x.

    python l3_mountain_lem_v6.py --slug lp --field <Stage C v6 dir> --out <new dir> [--work <dir>]
        --kalp 1.25e-3 --u0 6e-4 --D 0.3 --acc-scale 1.0 --dt 1e5 --max-steps 600 [--window Y0 X0 H W] [--tag name]
Outputs <slug>_lem.npy (full sheet), <slug>_lem_domain.npy (bool), report.json (+ tiles), plate PNG.
"""
import argparse
import hashlib
import json
import os
import tempfile
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from concurrent.futures.process import BrokenProcessPool
from datetime import date
from pathlib import Path

import numpy as np
import l3_source_support_v5 as SOURCE
from PIL import Image, ImageDraw
from scipy import ndimage

import c1_dem_anchors_v1 as DA
import cearoi_erosion_v7 as E5     # v38 (R123-4): the engine with the D-infinity option (routing='d8' == v6 bit-exact)
import cearoi_f5_metrics_v1 as F5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_noise_v1 as NZ
import cearoi_seeds_v1 as SS
import cearoi_s12_sheet_geom_v2 as SGEO     # v36: the adapter v2 (v1's dispatch and classes for the eleven sheets; LatLonSheet for the world-island frames)

PROJECT = Path(os.environ["CEAROI_PROJECT"]) if os.environ.get("CEAROI_PROJECT") else Path(__file__).resolve().parents[3]   # v36: env override (a copy run outside scripts/)
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
ANCH = RF / "dem_anchors_20260924_v1/anchors.json"
FAM_ANCHOR = {1: "alps", 8: "norway_fjords", 10: "himalaya_front", 11: "andes_central", 2: "appalachian_vr",
              3: "allegheny_plateau", 16: "basin_and_range", 4: "ethiopian_rift", 5: "colorado_plateau", 9: "maine_coast"}
BANDS = ((2, 6), (6, 15), (15, 40))
DOMAIN_CLS = (4, 5, 6, 11)
GROUP_PX = 4
BUFFER_PX = 24
SMALL_PX = 192
BUCKET_PX = 512
ISO_MIN = 1.25            # tiles whose cell aspect (N-S / E-W) is >= this run on an isotropic E-W-resampled grid
ISO_INV = 1.0 / ISO_MIN   # v33: tiles whose cell aspect is <= this (the E-W cell the coarser axis) take the INVERSE resample (rows down / columns up)
ISO33_CHUNK_PX = 4000000  # v33: the planner measures a tile's aspect in row chunks of about this many cells (element for element _tile_job's values)
SUMMIT_BAND_M, SUMMIT_SEP_KM = 1.0, 5.0   # v8: lone identity
CHUNK_STEPS, CHUNK_MIN_CELLS = 50, 1500000   # v10: long tiles checkpoint every 50 steps
UPL_T_MYR = {1: 35.0, 2: 8.0, 3: 4.0, 4: 25.0}   # v12: transient carving time (fjord, lone cluster, island, canyon plateau); fjord 35 = the LP calibration against the Norway window
LONE_T_MIN_MYR = 20.0                      # v12: a lone standing on a plateau is carved for at least this long (its radial ravines; at 2 Myr it stayed a smooth dome)
FJ_E_COMP = 1.10                           # v12: fjord groups fit to 1.10 x the ruled mean: Stage E's troughs then lower the mean 8-12% (pf3 review), so the FINAL meets R94
FAM_ROUGH = {3: (40.0, 0.30), 5: (30.0, 0.25), 18: (30.0, 0.25)}   # v12: families without a directional fabric (dissected, plateau, volcanic): seeded start relief (m) and uplift variation, so the network does not freeze onto straight D8 lines (ET-R07 plate)
UPL_U_FRAC = 0.06                         # v12: rock uplift kept during the transient (fraction of Stage C's upland uplift)
UPL_Q0, UPL_QA = {1: 0.95, 2: 0.75}, 0.5  # v12: the pre-carve plateau sits Q0 of the way from the record to the ruled high points,
                                          #      +- QA x Stage C's local upland shape (coastal ramp, noise, stamp massifs)
UPL_ISL_PRE = 0.85                        # v12: island pre-carve high point / ruled peak
PASS_COL_FRAC = 0.9                        # v12: a released pass starts as a col at this fraction of the local plateau raise
STRATA_N, STRATA_RISE, STRATA_BLEND = 5, 0.35, 0.55   # v12: canyon-plateau benches (flat-lying strata): steps, riser share, blend
FJ_R_FAST_KM, FJ_R_SLOW_KM, FJ_BETA = 4.0, 40.0, 0.2   # v12: fjord plateau rise from its water: a steep coastal rise and a gentle
                                          #      regional dome, so every point drains toward its nearest water
FJ_NOISE = ((25.0, 0.25), (8.0, 0.012))    # v12: seeded plateau undulation: a 25 km distance warp and a light 8 km relief
FJ_WARP_BIG = (60.0, 0.30)                 # v12: a larger distance warp (km, amplitude) that gathers catchments; --fj-warp
UPL_BG_KM, LONE_BG_KM = 30.0, 10.0        # v12: local-mean scale of the upland shape; the plateau under a lone
CEIL_KNEE = {4: (600.0, 0.15), 11: (600.0, 0.15), 6: (60.0, 0.5)}   # v13: soft ceiling by class: (band max m, band share of the headroom)
GORGE_KW, GORGE_W = 4.4, (3.0, 10.0)      # v13: gorge half-width km per km of depth (Grand Canyon ~16 km rim to rim at 1.8 km); clip km
GORGE_KNOTS = ((0.0, 0.0), (0.10, 0.26), (0.40, 0.34), (0.52, 0.60), (0.72, 0.70), (0.84, 0.92), (1.0, 1.0))   # v13: wall profile (distance share, height share): inner gorge, platform, cliff, slope, cliff, rim
FAM_ROUGH2 = {3: (40.0, 0.0, 0.5), 5: (30.0, 0.0, 0.0), 18: (30.0, 0.0, 0.0)}   # v13: family roughness v2 (start m, uplift var, erodibility var)
HILL_CLIP = (0.002, 5.0)   # hills: the free relief runs 5-20x the authored hill relief (scratch test); linear, exact for n = 1
# v19 (ADQ-112 / R100-4, D23): pass saddles
PASS_CLS = (7, 9)                          # pass_authored, pass_corridor
PASS_MIN_PX = 20                           # smaller pass complexes stay held (sub-resolution)
PASS_PAD_PX = 36                           # the bbox pad around a complex (pockets, approach zones, the flank distance)
PASS_POCKET_MAX = 1.0                      # an enclosed low-ground pocket up to 1 x the complex's size is absorbed into it
PASS_APP_KM = (10.0, 40.0)                 # the approach zone reach: the median half-route, clipped (the margin growth fades there)
PASS_FOOT_KM = 15.0                        # proof: no lower crossing through ANY land (flank feet included) within 15 km of the crest
PASS_FLANK_KM = 5.0                        # the divide into the flanks: the crest's extension (the medial line between the two
PASS_SPUR_G = 0.05                         # sides) through the mountain cells within 5 km of the crest is HELD, like the crest,
                                           # at crest + tol + 5% x distance (a resistant spur, x0.2 erodibility, was cut 361-750 m
                                           # below it in the draft test: the range edge drains into the released approaches)
PASS_RING_PX = 2                           # the contact ring (flanks = range / lone cells; approaches = other land)
PASS_TOL_FRAC, PASS_TOL_MIN_M = 0.02, 10.0   # the col tolerance: 2% of the control height, >= 10 m (inside R23-1's +-3%)
PASS_CREST_W = 1.0                         # crest band: |g1 - g2| <= this x the mean cell length
PASS_GRADE_MIN = 0.01                      # the approach descends from the crest at >= 1% (the col stays the crossing's high point)
PASS_START_AMP_M, PASS_START_FRAC = 30.0, 0.15   # seeded start relief: min(30 m, 15% of the crest-to-side drop), nil at the crest
PASS_U = 1e-6                              # the released approaches: erosion only (the start ramp is carved, not grown)
PASS_GULLY_M, PASS_GULLY_FRAC = 80.0, 0.35   # the pass fit: carving p90 -> min(80 m, 35% of the drop p50) (shallow gullies)
PASS_FIT_CLIP = (0.05, 3.0)
PASS_TAPER_Q = 0.3                         # the carving (and the start relief) fade to nil at the crest over 30% of the half-route
PASS_CLIMB_W = 20.0                        # the least-climb route: cost = km + 20 x climb (km)
PASS_ROUTE_GRADE_MAX = 0.25                # proof: no step on the route steeper than 25% (14 deg): no cliff across the route
PASS_USE_SLOPE = 0.25                      # a usable cell: steepest grade <= 25% and z <= control + tol
PASS_USABLE_MIN = 0.5                      # proof: the usable share of the crest (the authored width) >= 50%
PASS_COUNTER_M, PASS_COUNTER_FRAC = 20.0, 0.10   # proof: counter-climb <= max(20 m, 10% of the route relief) ("monotone enough")
PASS_SIDE_DROP_M = 10.0                    # proof: the route descends >= 10 m from its col to each side
PASS_FLAT_M, PASS_FLAT_MAX = 2.0, 0.25     # proof: the flat share (5-cell relief < 2 m, the D27 probe) of the polygon <= 25%
# v19 (ADQ-113 / R100-5, D24): lone prominence
LONE_RING_KM = 5.0                         # the local base: the median of the land ring within 5 km of the footprint
LONE_PROM_M, LONE_PROM_SLOPE = 200.0, 0.15   # P_min = min(200 m [heights v13 lone floor b_loc + 200], 15% x equivalent radius)
LONE_TIER_CAP = {"normal": 3185.0, "moderate": 3800.0, "large": 4300.0, "extreme": 5000.0}   # R22 tier caps
LONE_CAP_JIT = 1.031                       # R23-1: the caps carry +-3% jitter (heights v12's own check: max cap x 1.031)
LONE_SKIRT_CELLS, LONE_SKIRT_FRAC = 2.0, 0.5   # a cone reaches max(2 cells, 0.5 x r_eq) beyond the equivalent radius
LONE_LOWER_KM = 15.0                       # lower mode: the upland dips over >= 15 km (>= 3 x r_eq)
LONE_SPIKE_M, LONE_SPIKE_FRAC = 30.0, 0.5  # spike: the summit > max(30 m, 50% of P) above its 8-neighbour mean
LONE_CRATER_M = 5.0                        # crater: a closed depression > 5 m deep inside the footprint
LONE_MOAT_M = 10.0                         # moat: a closed depression > 10 m deep in the 2-cell ring around the footprint
# v20 (R102-6, ADQ-122 a): the divide along the whole mountain boundary; the approach drop capped during the model
PASS_RIM_PX = 1                            # the held rim: mountain cells within 1 cell (8-connected) of the complex or its zones
PASS_RIM_KM = 15.0                         # ... out to the foot distance from the crest (R102-6; = PASS_FOOT_KM)
PASS_RIM_UND_M = 60.0                      # ... held at crest + tol + a seeded 0..60 m undulation (6 km), never below crest + tol
PASS_APP_K = 0.1                           # the released approaches' erodibility during the model (v19 kept 0.08-0.19 of its carving)
PASS_FOOT30_KM = 30.0                      # information only (not gated): the lowest crossing within 30 km of the crest
PASS_RAMP_G = 0.9 * PASS_ROUTE_GRADE_MAX   # v24 (--pass-ramp): the graded approach floor falls from the crest at 0.9 x the proof's limit
LONE_CORE_FRAC = 0.9                       # v20 (L8): the stamp core = the cell nearest the centroid among those >= 90% of the max edge distance
LONE_INC_FRAC = 0.25                       # v20 (L8): the centred cone carries the model's incisions down to 25% of its relief
LONE_CORE_OFF = 1.0                        # v20 (L8): ... or when its modelled summit lies > 1 x r_eq off the stamp core (the tilt)
# v21 (D28): the type-2 uplands (lone clusters, bound rough-country regions)
UPL_U_HREF = 1000.0                        # --upland-u-headroom: the run uplift x clip((upl_peak - record) / 1,000 m, UPL_U_MIN, 1)
                                           #   (agent_B2 windows: the mean-fit scale ~1 -- W1 0.85, W2 1.12; 2,000 m: 1.15, 1.57)
UPL_U_MIN = 0.05                           # ... never below 5% of v20's
UPL_PEAK_K = 1.4                           # --upland-peak-fit: the knee cap (and ceiling) upl_mean + 1.4 x (upl_peak - upl_mean)
                                           #   (agent_B2 windows: e99 after 1.20-1.27; 1.5: 1.27-1.36)
REGION_G0_V21 = 40000                      # the bound regions' fit groups (Stage C v16+ REGION_GROUP0): report only
UPL_SCALE_MAX = 3.0                        # v30: a type-2 group whose mean-fit scale r_g exceeds this takes the additive-lift fallback
UPL_FALLBACK_MODE = "symmetric"            # v30: 'symmetric' = the lift, then the relief around the target scaled to the peak margin
                                           #   (the mean kept); 'v21' = the lift, then v21's p99 step and adj passes (the literal spec)
UPL_ISL_K = 0.15                           # v27 (--upland-peak-fit): the island knee cap stands UPL_ISL_K x (L - base) above the level L
UPL_ISL_MAX_M = 3000.0                     # v27: ... never above the island contract's maximum (R100-3)
# v28 (R104-8, --fjord-detail): MULTIPLE LEVELS OF DETAIL in the R94 fjord upland (type 1), through the landscape model
FJD_REL = ((24.0, 0.04), (12.0, 0.03), (6.0, 0.02), (3.0, 0.01))   # seeded start relief: (scale km, fraction of the local pre-raise)
FJD_KVAR = 0.5                             # lithologic erodibility variation: K x exp(FJD_KVAR n), n nested at FJD_KSC km
FJD_KSC = (32.0, 16.0, 8.0, 4.0)           # ... weights 0.5^i, renormalised to unit sd (family roughness v2's mechanism)
FJD_ACC = 0.0                              # channel-initiation area on the fjord cells (km2); 0 = the field's (Stage C's fjord 10 km2) kept
FJD_ACCD = 0.0                             # ... only beyond this distance from the water (km; 0 = every fjord cell)
FJD_UFRAC = 1.0                            # the fjord cells' RUN uplift x this (1 = v27's u x UPL_U_FRAC x the clock: the uncarved remnants
                                           #   grow +500..1,200 m above the pre-raise, far over upl_peak, and the fit's knee crushes them)
FJD_PEAKFIT = 0                            # 1 = THE FJORD PEAK FIT (v21's D28 fit on the type-1 groups): the above-mean excess scaled so
FJD_PEAK_K = 1.4                           #   its p99 meets the peak margin, the means re-met, the knee cap at upl_mean + K (upl_peak - upl_mean)
FJD_T = 0.0                                # v29: the fjord (type-1) dissection time in Myr carried in the set (t=NN); 0 = the type clock of --upl-t / UPL_T_MYR
FJD_SEED = 20260918                        # the project seed; the noise is a km-isotropic lattice (spacing = the scale on the sheet's
FJD_BSPL_SD = 151.0 / 315.0                # fjord-row mean steps), cubic B-spline (local: a window sees the full sheet's field exactly);
                                           # FJD_BSPL_SD = the sd of a 2-D cubic B-spline over unit white noise
# v31 (R105, --small-cell-case): THE SMALL-CELL CASE, active only on a sheet whose mean cell step `step` < SC_STEP_KM
SC_STEP_KM = 1.0                           # the trigger (not overridable): KT 0.73, Sironia 0.55, Maris 0.44 on; Kal Ushar 1.24 .. AU 2.10 off
SC_R_TEX = 0.40                            # part 1: q = (envelope - base) / (p99 free - base) < SC_R_TEX -> the split fit, r_hi = max(r_lo, SC_R_TEX)
SC_LO_KM = 12.0                            # part 1: the broad part = a masked Gaussian low-pass, sigma SC_LO_KM per axis (physical km)
SC_SPLIT = "soft"                          # part 1: 'soft' = the valleys' extra deepening softened above the base; 'add' = the literal additive split; 'pos' = only the relief above the local mean kept at r_hi
SC_MARGIN_M = 150.0                        # part 2: the hill kinds' peak margin floor: upl_peak' = max(upl_peak, upl_mean + SC_MARGIN_M)
SC_HILL_KINDS = ("hill and valley", "rolling")
SC_HILL_MODE = "keep"                      # part 2: 'keep' = a fallback group keeps the model's local relief on upl_mean under a rational soft cap; 'floor'; 'off'
SC_CAP_SHARE = 0.04                        # part 2 (keep): a guard -- the gain lowered until at most this share of the group (and of its hills) lies within 5 m of its cap
SC_HILL_LO_KM = 6.0                        # part 2 (keep): the local relief kept = the model's departure from upl_mean above a masked low-pass at this km
SC_HILL_GAIN = 1.0                         # part 2 (keep): the kept local relief x this (1 = the model's own)
SC_KVAR = 0.0                              # part 3: K x exp(SC_KVAR n) on the case's range / margin / region cells (0 = off: the model untouched)
SC_KSC = (32.0, 16.0, 8.0, 4.0)            # part 3: n nested at these km, weights 0.5^i, unit sd, clipped +-2.5 (v28's lattice noise)
SC_ACC = 0.0                               # part 3: the channel-initiation area (km2) on the same cells, only lowered (0 = off)
# v32 (R106-1, ADQ-135 a, --hill-headroom): THE HILL KINDS FIXED AT SOURCE, on every sheet (not gated by the cell size)
HH_KINDS = ("hill and valley", "rolling")
HH_MARGIN_M = 150.0                        # (1) the run uplift's widened peak max(upl_peak, upl_mean + HH_MARGIN_M); (3) margin' = max(upl_peak - upl_mean, HH_MARGIN_M)
HH_U_HREF = 1000.0                         # (1) the hill kinds' run uplift x clip((peak' - record) / HH_U_HREF, UPL_U_MIN, 1) (= v21's UPL_U_HREF)
HH_EXCL_KM = LONE_BG_KM                    # (2) the group cells within this of a lone stamp (cls 5) are left out of the fit's statistics
HH_MIN_PX = 50                             # (2) a group with fewer non-excluded cells takes its statistics over every cell
HH_LONE_MASK_KEYS = ("lone_surround", "lone_raised", "lone_ring")     # (2) a field mask of raised lone surroundings, if a field carries one (Stage C v20: none)
HH_COH_HP_KM, HH_COH_WIN_KM = 6.0, 8.0     # report: the texture-coherence probe's high-pass and structure-tensor window (km)
HH_SLOC_KM = 0.0                           # (3) option (not the ruling's default): > 0 = the symmetric scale LOCAL -- s per sloc-km block (its
                                           #   3x3-block neighbourhood's p99), log s smoothed over a block, lambda re-met; 0 = ONE s per group (R106-1)
HH_SLOC_NMIN = 200                         # (3) option: a block neighbourhood with fewer above-mean kept cells takes the group's s
HH_SLOC_ITER = 3                           # (3) option: the local s and lambda solved alternately this many times (the mean exact for the last s)
# v25 (R104-3, ADQ-131 a): the transient uplands' dissection PER REGION KIND (--region-kinds): kind -> (q0 = the pre-raise
# fraction of the way from the record to upl_peak, T = the run time, Myr) for the bound regions' type-2 cells. Every kind
# defaults to v24's type-2 values (UPL_Q0[2] = 0.75 and the chains' --upl-t 2:25), so the flag on with this table is v24
# bit-exact; the calibrated values go on the command line (--region-kind-set) until the author picks them.
REGION_KIND_DISSECTION = {
    "raised plateau / canyonlands": (0.75, 25.0),
    "high plateau canyon and valley": (0.75, 25.0),
    "raised plateau": (0.75, 25.0),
    "raised ridge and hill": (0.75, 25.0),
    "canyon and hill": (0.75, 25.0),
    "hill and valley": (0.75, 25.0),
    "rolling": (0.75, 25.0),
}


def parse_fjord_detail_set(spec):
    """v28: --fjord-detail-set 'rel=24:0.04/12:0.03/6:0.02/3:0.01;kvar=0.5;ksc=32/16/8/4;acc=0;accd=0' over the FJD_* defaults."""
    cfg = dict(rel=[[float(s_), float(f_)] for s_, f_ in FJD_REL], kvar=float(FJD_KVAR), ksc=[float(s_) for s_ in FJD_KSC],
               acc=float(FJD_ACC), accd=float(FJD_ACCD), ufrac=float(FJD_UFRAC), peakfit=float(FJD_PEAKFIT), peakk=float(FJD_PEAK_K),
               t=float(FJD_T))
    for item in [s_.strip() for s_ in (spec or "").split(";") if s_.strip()]:
        k_, eq_, v_ = item.partition("=")
        k_ = k_.strip()
        try:
            if not eq_:
                raise ValueError("no '='")
            if k_ == "rel":
                cfg["rel"] = [[float(p_.split(":")[0]), float(p_.split(":")[1])] for p_ in v_.split("/") if p_.strip()]
            elif k_ == "ksc":
                cfg["ksc"] = [float(p_) for p_ in v_.split("/") if p_.strip()]
            elif k_ in ("kvar", "acc", "accd", "ufrac", "peakfit", "peakk", "t"):
                cfg[k_] = float(v_)
            else:
                raise ValueError("unknown key")
        except (ValueError, IndexError) as e_:
            raise SystemExit(f"REFUSED v28: --fjord-detail-set item {item!r}: {e_} (keys rel, kvar, ksc, acc, accd, ufrac, peakfit, peakk, t)")
    if not (0.0 <= cfg["ufrac"] <= 1.0) or cfg["peakfit"] not in (0.0, 1.0) or not (1.0 <= cfg["peakk"] <= 2.0):
        raise SystemExit(f"REFUSED v28: ufrac must lie in [0, 1], peakfit 0 or 1, peakk in [1, 2] (got {cfg})")
    if not (cfg["t"] >= 0.0):
        raise SystemExit(f"REFUSED v29: t (the fjord dissection time, Myr) must be >= 0 (got {cfg['t']})")
    if any(s_ <= 0.0 or not (0.0 <= f_ <= 0.5) for s_, f_ in cfg["rel"]):
        raise SystemExit(f"REFUSED v28: rel scales must be > 0 km and fractions in [0, 0.5] (got {cfg['rel']})")
    if not (0.0 <= cfg["kvar"] <= 2.0) or any(s_ <= 0.0 for s_ in cfg["ksc"]) or cfg["acc"] < 0.0 or cfg["accd"] < 0.0:
        raise SystemExit(f"REFUSED v28: kvar must lie in [0, 2], ksc > 0, acc >= 0, accd >= 0 (got {cfg})")
    return cfg


def fjd_noise(slug, key, sc_km, Hf, Wf, y0w, x0w, sel, sy_ref, sx_ref):
    """v28: a unit seeded noise at sc_km on a km-isotropic lattice (spacing sc_km on the sheet's fjord-row mean steps sy_ref,
    sx_ref), a cubic B-spline (local support: a window run sees exactly the full sheet's values), / FJD_BSPL_SD, clipped +-2.5;
    evaluated on sel only (0 elsewhere)."""
    gh = int(np.ceil(Hf * sy_ref / sc_km)) + 5
    gw = int(np.ceil(Wf * sx_ref / sc_km)) + 5
    lat_ = SS.rng(FJD_SEED, "lem_v28", slug, key, int(round(sc_km * 1000.0))).standard_normal((gh, gw))
    ys_, xs_ = np.nonzero(sel)
    v_ = ndimage.map_coordinates(lat_, [(ys_ + y0w) * (sy_ref / sc_km) + 1.0, (xs_ + x0w) * (sx_ref / sc_km) + 1.0],
                                 order=3, prefilter=False, mode="nearest")
    out_ = np.zeros(sel.shape, np.float32)
    out_[sel] = np.clip(v_ / FJD_BSPL_SD, -2.5, 2.5)
    return out_


def parse_small_cell_set(spec):
    """v31: --small-cell-case [SET]: 'rtex=0.4;lo=12;split=soft;margin=150;hill=keep;hlo=6;gain=1;capshare=0.04;kvar=0;ksc=32/16/8/4;acc=0' over SC_*."""
    cfg = dict(rtex=float(SC_R_TEX), lo=float(SC_LO_KM), split=SC_SPLIT, margin=float(SC_MARGIN_M), hill=SC_HILL_MODE,
               capshare=float(SC_CAP_SHARE), kvar=float(SC_KVAR), ksc=[float(s_) for s_ in SC_KSC], acc=float(SC_ACC),
               hlo=float(SC_HILL_LO_KM), gain=float(SC_HILL_GAIN))
    for item in [s_.strip() for s_ in (spec or "").split(";") if s_.strip()]:
        k_, eq_, v_ = item.partition("=")
        k_ = k_.strip(); v_ = v_.strip()
        try:
            if not eq_:
                raise ValueError("no '='")
            if k_ in ("rtex", "lo", "margin", "capshare", "kvar", "acc", "hlo", "gain"):
                cfg[k_] = float(v_)
            elif k_ == "ksc":
                cfg["ksc"] = [float(p_) for p_ in v_.split("/") if p_.strip()]
            elif k_ == "split":
                if v_ not in ("soft", "add", "pos"):
                    raise ValueError("split is soft, add or pos")
                cfg["split"] = v_
            elif k_ == "hill":
                if v_ not in ("keep", "floor", "off"):
                    raise ValueError("hill is keep, floor or off")
                cfg["hill"] = v_
            else:
                raise ValueError("unknown key")
        except (ValueError, IndexError) as e_:
            raise SystemExit(f"REFUSED v31: --small-cell-case item {item!r}: {e_} (keys rtex, lo, split, margin, hill, capshare, hlo, gain, kvar, ksc, acc)")
    if not (0.0 <= cfg["rtex"] <= 1.0) or cfg["lo"] <= 0.0 or cfg["margin"] < 0.0 or not (0.0 < cfg["capshare"] < 0.5):
        raise SystemExit(f"REFUSED v31: rtex in [0, 1], lo > 0 km, margin >= 0 m, capshare in (0, 0.5) (got {cfg})")
    if cfg["hlo"] <= 0.0 or not (0.0 <= cfg["gain"] <= 3.0):
        raise SystemExit(f"REFUSED v31: hlo > 0 km, gain in [0, 3] (got {cfg})")
    if not (0.0 <= cfg["kvar"] <= 2.0) or any(s_ <= 0.0 for s_ in cfg["ksc"]) or (cfg["kvar"] > 0 and not cfg["ksc"]) or cfg["acc"] < 0.0:
        raise SystemExit(f"REFUSED v31: kvar in [0, 2], ksc > 0 km, acc >= 0 km2 (got {cfg})")
    return cfg


def sc_lowpass(g, m, sig):
    """v31: the masked Gaussian low-pass of g over the cells m (filter(g m) / filter(m); mode constant, so a bbox == the full grid)."""
    den = ndimage.gaussian_filter(m.astype(np.float64), sig, mode="constant")
    num = ndimage.gaussian_filter(np.where(m, g, 0.0), sig, mode="constant")
    return np.where(m, num / np.maximum(den, 1e-12), 0.0)


def sc_split_apply(g, glo, ghi, rl, rh, split):
    """v31 part 1: the composite of the split fit (rl, rh scalars or per cell). 'add' = rl g_lo + rh g_hi; 'soft' = the same
    where g_hi >= 0, and where g_hi < 0 the linear a = rl g with the extra deepening e = (rh - rl)(-g_hi) softened as
    a exp(-e / a) (== the additive form to first order; >= 0: never below the base; == rl g exactly when rh == rl);
    'pos' = rl g + (rh - rl) max(g_hi, 0): the relief above the local mean kept at rh, everything below it -- the valleys
    and their along-channel descent -- scaled with the broad part (a uniform scale keeps the channels monotone: agent_G2's
    W1 window, closed depressions > 1 m on 2.0% of the range cells at lo 4 against 3.2% for 'soft' at lo 2, v30 1.3%)."""
    if split == "add":
        return rl * glo + rh * ghi
    if split == "pos":
        return rl * g + (rh - rl) * np.maximum(ghi, 0.0)
    a_ = rl * g
    e_ = (rh - rl) * np.maximum(-ghi, 0.0)
    return np.where(ghi >= 0.0, a_ + (rh - rl) * ghi, a_ * np.exp(-e_ / np.maximum(a_, 1e-6)))


def sc_tex_fit(zi, m, bl, target, q, sig, cfg, glo_m=None):
    """v31 part 1 (D30): the texture-preserving envelope fit of one range component, IN PLACE on zi[m] (zi = the bbox view of
    the surface, m = the component's cells); glo_m = the broad part on m (the union low-pass over the case components and
    their margins, so the component and its margins share one broad surface: no seam), else the component's own low-pass.
    Returns (r_lo, r_hi, report row)."""
    T = target - bl
    zv = zi[m].astype(np.float64)
    neg = np.minimum(zv - bl, 0.0)
    g = np.where(m, np.maximum(zi - bl, 0.0), 0.0)
    glo = sc_lowpass(g, m, sig)[m] if glo_m is None else np.asarray(glo_m, np.float64)
    gm = g[m]
    ghi = gm - glo
    rt = cfg["rtex"]; sp = cfg["split"]

    def p99c(rl):
        return float(np.percentile(sc_split_apply(gm, glo, ghi, rl, max(rl, rt), sp), 99))
    if p99c(0.0) > T:
        rl = rh = float(q); comp = rl * gm; mode = "plain_unfloored"     # even r_lo = 0 overshoots: the plain fit, no 0.2 floor
    else:
        lo_, hi_ = 0.0, 5.0
        for _ in range(48):
            mid = 0.5 * (lo_ + hi_)
            if p99c(mid) > T:
                hi_ = mid
            else:
                lo_ = mid
        rl = lo_; rh = max(rl, rt); mode = "split"
        comp = sc_split_apply(gm, glo, ghi, rl, rh, sp)
    zi[m] = bl + comp + neg
    row = dict(q=round(float(q), 4), mode=mode, r_lo=round(rl, 5), r_hi=round(rh, 5), envelope_above_base_m=round(T, 1),
               composite_p99_over_envelope=round(float(np.percentile(comp, 99)) / max(T, 1e-6), 4),
               g_hi_p99_m=round(float(np.percentile(ghi, 99)), 1), g_lo_p99_m=round(float(np.percentile(glo, 99)), 1),
               near_base_50m_share=round(float((comp + neg < 50.0).mean()), 4))
    return rl, rh, row


def sc_keep_fit(zu_, zsu_, tm_, tpw_, K, share, gain, hill_, yy_, xx_, sig):
    """v31 part 2 (D31, hill = keep): a fallback hill-kind group fitted with the MODEL'S LOCAL RELIEF KEPT on the ruled mean
    field: d = zu - tm; hp = d - the masked Gaussian low-pass of d over the group (sigma sig px per axis: the local relief,
    the model's broad departures from the ruled mean dropped); x = c + gain hp; z = tm + x below the mean and the RATIONAL
    soft cap z = tm + M x / (M + x) above it, M = K (tp' - tm) (the cap v21 uses; slope 1 at the mean, never reaching the
    cap: no pinned cell); c by bisection so the group mean == the mean of tm; gain as set, or (a guard) the largest gain with
    at most `share` of the cells -- and of the hill cells hill_ -- within 5 m of the cap. yy_, xx_: the cells' grid rows /
    columns (the low-pass). Returns (z, info)."""
    M_ = np.maximum(K * (tpw_ - tm_), 1e-3)
    cap_ = tm_ + M_
    tgt_ = float(tm_.mean())
    a0_, b0_ = int(yy_.min()), int(xx_.min())
    mk_ = np.zeros((int(yy_.max()) + 1 - a0_, int(xx_.max()) + 1 - b0_), bool); mk_[yy_ - a0_, xx_ - b0_] = True
    dg_ = np.zeros(mk_.shape); dg_[yy_ - a0_, xx_ - b0_] = zu_ - tm_
    dlo_ = sc_lowpass(dg_, mk_, sig)[yy_ - a0_, xx_ - b0_]
    del mk_, dg_
    hp_ = (zu_ - tm_) - dlo_

    def fit_(g_, c_):
        x_ = c_ + g_ * hp_
        xp_ = np.maximum(x_, 0.0)
        return tm_ + np.where(x_ > 0.0, M_ * xp_ / (M_ + xp_), x_)

    def c_for(g_):
        lo_, hi_ = -1000.0, 1000.0; n_ = 0
        while float(fit_(g_, lo_).mean()) > tgt_ and n_ < 30:
            lo_ *= 2.0; n_ += 1
        while float(fit_(g_, hi_).mean()) < tgt_ and n_ < 60:
            hi_ *= 2.0; n_ += 1
        for _ in range(60):
            mid = 0.5 * (lo_ + hi_)
            if float(fit_(g_, mid).mean()) < tgt_:
                lo_ = mid
            else:
                hi_ = mid
        return 0.5 * (lo_ + hi_)

    def share_(g_):
        c_ = c_for(g_)
        z_ = fit_(g_, c_)
        at_ = z_ >= cap_ - 5.0
        return max(float(at_.mean()), float(at_[hill_].mean()) if hill_.any() else 0.0), z_, c_
    sh_, z_, c_ = share_(gain)
    g_ = float(gain); sh1_ = sh_
    if sh_ > share:
        lo_, hi_ = 0.0, float(gain)
        best_ = None
        for _ in range(22):
            mid = 0.5 * (lo_ + hi_)
            r_ = share_(mid)
            if r_[0] > share:
                hi_ = mid
            else:
                lo_ = mid; best_ = (mid, r_)
        if best_ is None:
            best_ = (0.0, share_(0.0))
        g_, (sh_, z_, c_) = best_
    at_ = z_ >= cap_ - 5.0
    rise_ = tm_ - zsu_; res_ = z_ - tm_
    bins_ = {}
    for lo_, hi_ in ((-1e9, 5.0), (5.0, 20.0), (20.0, 50.0), (50.0, 150.0), (150.0, 1e9)):
        k_ = (rise_ >= lo_) & (rise_ < hi_)
        if k_.any():
            bins_[f"{lo_:g}..{hi_:g}"] = dict(px=int(k_.sum()), resid_m_p10_p50_p90=[round(float(np.percentile(res_[k_], q_)), 1) for q_ in (10, 50, 90)])
    return z_, dict(gain=round(g_, 5), gain_set=float(gain), c_m=round(float(c_), 2), cap_share_max_all_hills=round(sh_, 4), cap_share_at_gain_set=round(sh1_, 4),
                    within5_cap_all=round(float(at_.mean()), 4), within5_cap_hills=round(float(at_[hill_].mean()), 4) if hill_.any() else None,
                    soft_cap="rational: tm + M x / (M + x), M = K (tp' - tm)",
                    local_relief_m_p10_p50_p90=[round(float(np.percentile(hp_, q_)), 1) for q_ in (10, 50, 90)],
                    broad_departure_dropped_m_p10_p50_p90=[round(float(np.percentile(dlo_, q_)), 1) for q_ in (10, 50, 90)],
                    residual_vs_upl_mean_by_rise=bins_)


def parse_hill_headroom_set(spec):
    """v32: --hill-headroom [SET]: 'margin=150;href=1000;excl=10;sloc=0' over HH_MARGIN_M, HH_U_HREF, HH_EXCL_KM, HH_SLOC_KM."""
    cfg = dict(margin=float(HH_MARGIN_M), href=float(HH_U_HREF), excl=float(HH_EXCL_KM), sloc=float(HH_SLOC_KM))
    for item in [s_.strip() for s_ in (spec or "").split(";") if s_.strip()]:
        k_, eq_, v_ = item.partition("=")
        k_ = k_.strip(); v_ = v_.strip()
        try:
            if not eq_:
                raise ValueError("no '='")
            if k_ not in cfg:
                raise ValueError("unknown key")
            cfg[k_] = float(v_)
        except ValueError as e_:
            raise SystemExit(f"REFUSED v32: --hill-headroom item {item!r}: {e_} (keys margin, href, excl, sloc)")
    if cfg["margin"] < 0.0 or cfg["href"] <= 0.0 or cfg["excl"] < 0.0 or cfg["sloc"] < 0.0:
        raise SystemExit(f"REFUSED v32: margin >= 0 m, href > 0 m, excl >= 0 km, sloc >= 0 km (got {cfg})")
    return cfg


def hh_local_s(ratio, ab, yy, xx, By, Bx, s_glob):
    """v32 (3) option sloc > 0: the symmetric scale LOCAL. The group's cells are binned on the sheet's global grid of blocks
    By x Bx cells (yy, xx: the sheet rows / columns, so a window sees the full sheet's blocks); each block takes
    s_b = min(1, 1 / e_b), e_b = the p99 of `ratio` ((z_l - tm) / margin') over the above-mean kept cells (ab) of its 3x3-block
    neighbourhood (fewer than HH_SLOC_NMIN: the group's s); log s is smoothed over one block (Gaussian, sigma 1 block) and
    sampled bilinearly at the cells (<= 1). Continuous: no seam. Returns (s per cell, info)."""
    by = yy // By; bx = xx // Bx
    b0y, b0x = int(by.min()), int(bx.min())
    ny, nx = int(by.max()) - b0y + 1, int(bx.max()) - b0x + 1
    lab = (by - b0y) * nx + (bx - b0x)
    la = lab[ab]; ra = ratio[ab]
    o_ = np.argsort(la, kind="stable"); la = la[o_]; ra = ra[o_]
    k_ = np.arange(ny * nx)
    st_ = np.searchsorted(la, k_); en_ = np.searchsorted(la, k_, side="right")
    sb = np.full((ny, nx), np.nan)
    for iy in range(ny):
        for ix in range(nx):
            parts = [ra[st_[jy * nx + jx]:en_[jy * nx + jx]] for jy in range(max(0, iy - 1), min(ny, iy + 2))
                     for jx in range(max(0, ix - 1), min(nx, ix + 2)) if en_[jy * nx + jx] > st_[jy * nx + jx]]
            n_ = sum(p_.size for p_ in parts)
            if n_ >= HH_SLOC_NMIN:
                e_ = float(np.percentile(np.concatenate(parts), 99))
                sb[iy, ix] = min(1.0, 1.0 / e_) if e_ > 0.0 else 1.0
    nglob = int((~np.isfinite(sb)).sum())
    sb = np.where(np.isfinite(sb), sb, s_glob)
    ls = ndimage.gaussian_filter(np.log(np.maximum(sb, 1e-6)), 1.0, mode="nearest")
    fy = (yy - b0y * By + 0.5) / By - 0.5; fx = (xx - b0x * Bx + 0.5) / Bx - 0.5
    sc = np.minimum(np.exp(ndimage.map_coordinates(ls, [fy, fx], order=1, mode="nearest")), 1.0)
    return sc, dict(blocks_yx=[ny, nx], block_px_yx=[int(By), int(Bx)], blocks_on_group_s=nglob,
                    s_block_p10_p50_p90=[round(float(np.percentile(sb, q_)), 4) for q_ in (10, 50, 90)])


def hh_coherence(zb, mb, dy, dx):
    """v32 (report): the texture-coherence probe's measure (_s12_patchers/scratch_2026-09-26/texture_coherence_probe.py: the
    structure-tensor coherence of the HH_COH_HP_KM high-pass relief, window HH_COH_WIN_KM, on an isotropic grid at the coarser
    axis after a prefilter) over the cells mb of the bbox zb -- a hill region's own cells, where the probe takes rough ground
    (10-km relief >= 400 m, which hill country lacks); the mask eroded by the window. Parallel scratches -> near 1; a branching
    (dendritic) texture -> low (the probe's ETOPO Norway 0.31, Alps 0.23 on rough ground)."""
    s = max(dy, dx)
    sig = (max(0.0, 0.5 * s / dy - 0.25), max(0.0, 0.5 * s / dx - 0.25))
    zf = ndimage.gaussian_filter(zb.astype(np.float64), sig) if max(sig) > 0 else zb.astype(np.float64)
    zi = ndimage.zoom(zf, (dy / s, dx / s), order=1)
    mi = ndimage.zoom(mb.astype(np.float64), (dy / s, dx / s), order=1) > 0.5
    del zf
    hp = zi - ndimage.gaussian_filter(zi, HH_COH_HP_KM / s)
    gy, gx = np.gradient(hp)
    w = HH_COH_WIN_KM / s
    jxx = ndimage.gaussian_filter(gx * gx, w); jyy = ndimage.gaussian_filter(gy * gy, w); jxy = ndimage.gaussian_filter(gx * gy, w)
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / np.maximum(jxx + jyy, 1e-9)
    b = max(3, int(round(HH_COH_WIN_KM / s)))
    mi = ndimage.binary_erosion(mi, iterations=b, border_value=0)
    if mi.sum() < 200:
        return None
    q = np.percentile(coh[mi], [25, 50, 75])
    return dict(coh_p25=round(float(q[0]), 3), coh_p50=round(float(q[1]), 3), coh_p75=round(float(q[2]), 3), px_iso=int(mi.sum()),
                spacing_km=round(s, 3), mask="the region's non-excluded cells, eroded by the window")


def parse_region_kind_set(spec, table):
    """v25: --region-kind-set "KIND:Q0:T,KIND:Q0:T" over the kind table (a kind name may hold spaces and '/')."""
    t = {k_: (float(v_[0]), float(v_[1])) for k_, v_ in table.items()}
    for item in [s_.strip() for s_ in (spec or "").split(",") if s_.strip()]:
        parts = item.rsplit(":", 2)
        if len(parts) != 3:
            raise SystemExit(f"REFUSED v25: --region-kind-set item {item!r} is not KIND:Q0:T")
        k_ = parts[0].strip()
        try:
            q_, T_ = float(parts[1]), float(parts[2])
        except ValueError:
            raise SystemExit(f"REFUSED v25: --region-kind-set item {item!r}: Q0 and T must be numbers")
        if k_ not in t:
            raise SystemExit(f"REFUSED v25: unknown region kind {k_!r} (known: {sorted(t)})")
        if not (0.0 <= q_ <= 1.0) or not (T_ > 0.0):
            raise SystemExit(f"REFUSED v25: {k_!r}: Q0 must lie in [0, 1] and T > 0 (got {q_}, {T_})")
        t[k_] = (q_, T_)
    return t


def region_province_blend(slug, provs, prov_kinds, kind, kt, ledger, y0w, x0w, H, W, cache):
    """v25: the per-cell (q0, T) of a region whose provinces carry their own kinds: every cell takes the kind of the nearest
    core cell of the region's provinces and the values are blended over Stage C's kind-fraction scale, exactly as
    c1_rough_regions_v2.membership blends the kind fractions (the 1/Q grid, the membership bbox = the cores' bbox + the
    largest reach, FRAC_SMOOTH_KM, an order-1 map to native). Returns (q0, T) on the run's window (NaN outside the bbox)."""
    import c1_rough_provinces_v1 as RP
    import c1_rough_regions_v2 as RR
    if "PV" not in cache:
        cache["PV"] = RP.recompute(slug, ledger)
        if cache["PV"]["max_rel_err"] > 0.005 or not cache["PV"]["same_method"]:
            raise SystemExit(f"REFUSED v25: the recomputed provinces do not match the ledger (max rel err {cache['PV']['max_rel_err']})")
    PV = cache["PV"]
    Q, dy, dx = PV["Q"], PV["dy"], PV["dx"]
    labq, coreq = PV["labq"], PV["coreq"]
    Hn, Wn = PV["lab"].shape
    Hq, Wq = labq.shape
    lab_of = {}
    for pid in provs:
        if pid not in PV["patches"]:
            raise SystemExit(f"REFUSED v25: province {pid} is not in the ledger")
        lab_of[pid] = int(PV["patches"][pid]["label"])
    qf = np.full((H, W), np.nan); Tf = np.full((H, W), np.nan)
    core_q = coreq & np.isin(labq, list(lab_of.values()))
    if not core_q.any():
        return qf, Tf
    ys, xs = np.nonzero(core_q)
    my, mx = int(np.ceil(RR.REACH_MAX_KM / (dy * Q))) + 3, int(np.ceil(RR.REACH_MAX_KM / (dx * Q))) + 3
    qy0, qy1 = max(0, ys.min() - my), min(Hq, ys.max() + 1 + my)
    qx0, qx1 = max(0, xs.min() - mx), min(Wq, xs.max() + 1 + mx)
    y0, y1, x0, x1 = qy0 * Q, min(Hn, qy1 * Q), qx0 * Q, min(Wn, qx1 * Q)
    srcq = core_q[qy0:qy1, qx0:qx1]
    _, (jy, jx) = ndimage.distance_transform_edt(~srcq, return_indices=True)
    nearlab = labq[qy0:qy1, qx0:qx1][jy, jx]
    q0k, Tk = kt[kind]
    qq = np.full(srcq.shape, q0k); TT = np.full(srcq.shape, Tk)
    for pid, kk in prov_kinds.items():
        sel = nearlab == lab_of[pid]
        qq[sel] = kt[kk][0]; TT[sel] = kt[kk][1]
    sg = (RR.FRAC_SMOOTH_KM / (dy * Q), RR.FRAC_SMOOTH_KM / (dx * Q))
    qq = ndimage.gaussian_filter(qq, sg, mode="nearest"); TT = ndimage.gaussian_filter(TT, sg, mode="nearest")
    a0, a1 = max(y0, y0w), min(y1, y0w + H); b0, b1 = max(x0, x0w), min(x1, x0w + W)
    if a0 >= a1 or b0 >= b1:
        return qf, Tf
    YY, XX = np.meshgrid((np.arange(a0, a1) - y0 + 0.5) / Q - 0.5, (np.arange(b0, b1) - x0 + 0.5) / Q - 0.5, indexing="ij")
    qf[a0 - y0w:a1 - y0w, b0 - x0w:b1 - x0w] = ndimage.map_coordinates(qq, [YY, XX], order=1, mode="nearest")
    Tf[a0 - y0w:a1 - y0w, b0 - x0w:b1 - x0w] = ndimage.map_coordinates(TT, [YY, XX], order=1, mode="nearest")
    return qf, Tf


def region_kinds_setup(a, slug, table, ugrp, upl, UM, T_my, T_run, step, y0w, x0w):
    """v25 (--region-kinds): the per-cell pre-raise fraction and run time of the bound regions' type-2 cells by their kind.
    Returns q0 (float32, H x W; UPL_Q0[2] elsewhere), T (float32, H x W; T_my[2] elsewhere), the region cells, the cells
    that differ from v24, the cells whose tile inputs they reach (or None), the tile-signature suffix and the report."""
    H, W = ugrp.shape
    kt = parse_region_kind_set(a.region_kind_set, REGION_KIND_DISSECTION)
    B = json.loads(Path(a.region_kinds).read_text(encoding="utf-8"))
    breg = B.get("regions") or {}
    r16 = (table.get("uplands_v9") or {}).get("regions_v16") or {}
    if r16.get("regions"):
        g0 = int(r16.get("group0", REGION_G0_V21))
        idx2 = {int(r_["index"]): dict(id=r_["region"], group=int(r_["upl_group"]), kind_field=r_.get("kind")) for r_ in r16["regions"]}
        src = "the field table uplands_v9.regions_v16.regions (index -> region id; upl_group = group0 + index)"
    else:
        g0 = REGION_G0_V21
        ids_ = [k_ for k_, r_ in breg.items() if r_.get("sheet") == slug]
        idx2 = {i_: dict(id=k_, group=g0 + i_, kind_field=None) for i_, k_ in enumerate(ids_, 1)}
        src = "derived: the bindings' regions of this sheet in file order, index = position from 1, upl_group = 40000 + index (Stage C v16's enumeration)"
    q0d, Td = float(UPL_Q0[2]), float(T_my[2])
    q0c = np.full((H, W), q0d, np.float32); Tc = np.full((H, W), Td, np.float32)
    RC = UM & (upl == 2) & (ugrp >= g0)
    known = sorted({v_["group"] for v_ in idx2.values()})
    stray = np.unique(ugrp[RC & ~np.isin(ugrp, known)])
    if stray.size:
        raise SystemExit(f"REFUSED v25: region groups {stray.tolist()} of the field have no region in the mapping ({src})")
    ledger = r16.get("ledger")
    cache = {}; rows = []; warn = []; sig_parts = []
    for i_, inf_ in sorted(idx2.items()):
        rid_ = inf_["id"]
        if rid_ not in breg:
            raise SystemExit(f"REFUSED v25: region {rid_} (index {i_}) is not in {a.region_kinds}")
        br_ = breg[rid_]; kind = br_["kind"]
        if kind not in kt:
            raise SystemExit(f"REFUSED v25: {rid_}: kind {kind!r} has no dissection setting (known: {sorted(kt)})")
        if inf_["kind_field"] is not None and inf_["kind_field"] != kind:
            warn.append(f"{rid_}: the field was built with kind {inf_['kind_field']!r}, the bindings give {kind!r} (the bindings' kind is used)")
        pk = dict(br_.get("province_kinds") or {})
        for pid_, kk_ in pk.items():
            if kk_ not in kt:
                raise SystemExit(f"REFUSED v25: {rid_}: province {pid_} kind {kk_!r} has no dissection setting")
        q0k, Tk = kt[kind]
        if Tk > T_run:
            warn.append(f"{rid_}: T {Tk} Myr exceeds the run's clock (max_steps x dt = {T_run} Myr): time factor {Tk / T_run:.3f} > 1")
        cells = RC & (ugrp == inf_["group"])
        row = dict(region=rid_, index=int(i_), group=int(inf_["group"]), kind=kind, q0=q0k, T_myr=Tk, time_factor=round(Tk / T_run, 5), px=int(cells.sum()))
        if pk:
            row["province_kinds"] = {p_: dict(kind=k_, q0=kt[k_][0], T_myr=kt[k_][1]) for p_, k_ in pk.items()}
        blend_ = False
        if cells.any():
            q0c[cells] = q0k; Tc[cells] = Tk
            if pk and any(kt[k_] != (q0k, Tk) for k_ in pk.values()):
                import c1_rough_regions_v2 as RR
                provs_ = [p_ if isinstance(p_, str) else p_["id"] for p_ in br_["provinces"]]
                qf_, Tf_ = region_province_blend(slug, provs_, pk, kind, kt, ledger, y0w, x0w, H, W, cache)
                ok_ = cells & np.isfinite(qf_)
                q0c[ok_] = qf_[ok_]; Tc[ok_] = Tf_[ok_]
                blend_ = True
                row["province_blend"] = dict(px=int(ok_.sum()), frac_smooth_km=RR.FRAC_SMOOTH_KM,
                                             q0_p10_p50_p90=[round(float(np.percentile(q0c[cells], q_)), 4) for q_ in (10, 50, 90)],
                                             T_p10_p50_p90=[round(float(np.percentile(Tc[cells], q_)), 3) for q_ in (10, 50, 90)])
                del qf_, Tf_, ok_
        nd_ = cells & ((q0c != np.float32(q0d)) | (Tc != np.float32(Td)))
        row["px_non_default"] = int(nd_.sum())
        if nd_.any():
            sig_parts.append(f"{rid_}={q0k}:{Tk}" + ((":pk[" + ",".join(f"{p_}={kt[k_][0]}:{kt[k_][1]}" for p_, k_ in sorted(pk.items())) + f"]{row['province_blend']['frac_smooth_km']}") if blend_ else ""))
        rows.append(row)
        del cells, nd_
    nd = RC & ((q0c != np.float32(q0d)) | (Tc != np.float32(Td)))
    aff = None; rk_sig = ""; reach = None
    if nd.any():
        # v26: the EXACT set of cells whose tile inputs the kind settings change: the non-default cells here; the plateau
        # hills whose background or clock they change are added where those are set (the lones keep v24's, v26)
        reach = 0
        aff = nd.copy()
        rk_sig = "|rk25:" + ";".join(sorted(sig_parts))
    rep = dict(enabled=True, applied=True, bindings=str(a.region_kinds), kind_set=a.region_kind_set or None, mapping=src, group0=g0,
               table={k_: dict(q0=v_[0], T_myr=v_[1]) for k_, v_ in kt.items()}, v24_type2=dict(q0=q0d, T_myr=Td), T_run_myr=T_run,
               px=int(RC.sum()), px_non_default=int(nd.sum()), signature=rk_sig or None, signature_reach_px=reach, warnings=warn, regions=rows)
    print("v25 region kinds:", dict(mapping=src.split(" (")[0], px=rep["px"], px_non_default=rep["px_non_default"],
                                    regions=[(r_["region"], r_["kind"], r_["q0"], r_["T_myr"], r_["px"]) for r_ in rows if r_["px"]]), flush=True)
    for w_ in warn:
        print("WARNING v25:", w_, flush=True)
    return q0c, Tc, RC, nd, aff, rk_sig, rep


def hs_fixed(z, step_km, exag=1.0):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0 / exag)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return (np.clip(s, 0, 1) * 255).astype(np.uint8)


def make_tiles(dom, H, W):
    """Groups -> tiles. Returns (lab, tile_of_group, tiles[list of dict(bbox, groups)])."""
    near = ndimage.distance_transform_edt(~dom) <= GROUP_PX
    lab, n = ndimage.label(near, np.ones((3, 3), bool))
    lab = np.where(dom, lab, 0).astype(np.int32)
    objs = ndimage.find_objects(lab)
    tiles, buckets = [], {}
    tile_of_group = np.full(n + 1, -1, np.int32)
    for g, sl in enumerate(objs, 1):
        if sl is None:
            continue
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if (y1 - y0) > SMALL_PX or (x1 - x0) > SMALL_PX:
            tiles.append(dict(bbox=[y0, y1, x0, x1], groups=[g]))
        else:
            key = ((y0 + y1) // 2 // BUCKET_PX, (x0 + x1) // 2 // BUCKET_PX)
            b = buckets.setdefault(key, dict(bbox=[y0, y1, x0, x1], groups=[]))
            b["groups"].append(g)
            b["bbox"] = [min(b["bbox"][0], y0), max(b["bbox"][1], y1), min(b["bbox"][2], x0), max(b["bbox"][3], x1)]
    tiles += [buckets[k] for k in sorted(buckets)]
    for t, tl in enumerate(tiles):
        y0, y1, x0, x1 = tl["bbox"]
        tl["bbox"] = [max(0, y0 - BUFFER_PX), min(H, y1 + BUFFER_PX), max(0, x0 - BUFFER_PX), min(W, x1 + BUFFER_PX)]
        tile_of_group[tl["groups"]] = t
    return lab, tile_of_group, tiles


def _publish_durable_v50(path, writer):
    """Publish one saved artifact after same-volume flush, fsync and readback.

    A crash leaves the uniquely named .part file for diagnosis. A fresh run
    does not mistake that partial for a checkpoint or completed result.
    """
    path = Path(path)
    with tempfile.NamedTemporaryFile(mode="w+b", dir=path.parent,
                                     prefix=path.name + ".", suffix=".part", delete=False) as stream:
        temporary = Path(stream.name)
        writer(stream)
        stream.flush()
        os.fsync(stream.fileno())
    with temporary.open("rb") as stream:
        if not stream.read(1):
            raise SystemExit(f"REFUSED v50: empty saved artifact {temporary}")
    os.replace(temporary, path)


def _savez_atomic(path, **kw):
    """The existing Stage D checkpoint format with durable publication."""
    _publish_durable_v50(path, lambda stream: np.savez(stream, **kw))


_ROUTING38 = 'd8'   # v38 (R123-4): the Stage-D routing for this worker's _grow calls; set per job at the top of _tile_job


# ======================================================================================================================
# v38 EXTENSION POINT (R123-4) -- for the later, INDEPENDENT flags of the mountain-interiors (C1) and fjord-district (C2)
# builders. Follow the pattern of --routing / --erod-bands / --fit-texture-preserve, keeping each flag orthogonal:
#   * a flag that changes GROWTH: fold its field into an existing per-tile input (like --erod-bands into km) in main()
#     BEFORE the tiles are built, OR thread a scalar/mode to each worker through the job dict + a per-worker module
#     global set at the top of _tile_job (like _ROUTING38), then append a distinct '|<tag>:...' suffix to the base
#     `sig` so ONLY the affected tiles re-roll (unaffected tiles resume their checkpoints bit-for-bit);
#   * a POST-MODEL flag (like --fit-texture-preserve): apply it in main() just before the gate block and the _lem.npy
#     save, and DO NOT touch the tile signature.
# Each flag gets its own `if a.flag:` block and its own `--flag` (default off). Do NOT implement C1/C2 logic here.
# ======================================================================================================================


def _parse_erod_bands(spec):
    """v38 (tier-4): the --erod-bands SET 'rel=<kvar>;along=<km>;across=<km>' (defaults = Worker B [PROPOSED]).
    v39 (R123-4, S1, audit F104): + 'strike=domain|local' (default domain = v38 bit-exact), 'sscale=<km>'
    (default 60), 'bins=<n>' (default 12), 'cmin=<0..1>' (default 0.2) -- strike=local computes a per-pixel
    strike for multi-range sheets instead of the one domain-averaged strike."""
    cfg = dict(rel=0.9, along=28.0, across=4.5, strike='domain', sscale=60.0, bins=12, cmin=0.2)
    for part in (spec or '').split(';'):
        part = part.strip()
        if not part:
            continue
        k, v = part.split('=')
        k = k.strip()
        if k == 'strike':
            cfg[k] = v.strip()
        elif k == 'bins':
            cfg[k] = int(v)
        else:
            cfg[k] = float(v)
    return cfg


def _parse_ftp(spec):
    """v38 (tier-1): the --fit-texture-preserve SET 'env=<km>;types=<a,b,...>' (default env=10 km, upland types 1,2)."""
    cfg = dict(env=10.0, types=(1, 2))
    for part in (spec or '').split(';'):
        part = part.strip()
        if not part:
            continue
        k, v = part.split('=')
        k = k.strip()
        if k == 'types':
            cfg['types'] = tuple(int(x) for x in v.split(',') if x.strip())
        else:
            cfg[k] = float(v)
    return cfg


def erod_band_field(shape, step_km, relief, mask, slug, kvar=0.9, along_km=28.0, across_km=4.5):
    """v38 (tier-4): IRREGULAR correlated resistant/erodible bands with a geological grain (ref
    worker_B/proof_erod_bands_v1.oriented_bands): anisotropic correlated noise, long correlation ALONG the DOMAIN
    strike (structure tensor of the low-pass start relief), short across; K *= exp(kvar*band). Seed = a stable
    geographic hash of the slug (not the tile index, not per-pixel). Returns (mult float32 HxW, strike_deg, report);
    mult = 1.0 off `mask`. [PROPOSED] a single domain strike (valid for a single-range window; the integrator may
    upgrade to a per-group strike before a multi-range full-sheet rollout -- see the report)."""
    import hashlib
    H, W = shape
    s = float(step_km)
    rel = np.asarray(relief, np.float64)
    m = np.asarray(mask, bool)
    lp = ndimage.gaussian_filter(np.where(m, rel, 0.0), 10.0 / s)
    gy, gx = np.gradient(lp)
    w2 = 20.0 / s
    jxx = ndimage.gaussian_filter(gx * gx, w2); jyy = ndimage.gaussian_filter(gy * gy, w2)
    jxy = ndimage.gaussian_filter(gx * gy, w2)
    if m.any():
        th = 0.5 * np.arctan2(2.0 * float(jxy[m].mean()), float(jxx[m].mean()) - float(jyy[m].mean()))
    else:
        th = 0.0
    strike = float((np.degrees(th) + 90.0) % 180.0)        # the ridge runs across the mean gradient
    seed = int(hashlib.sha256(f"erodband2:{slug}".encode()).hexdigest()[:8], 16)   # DETERMINISTIC geographic seed
    rng = np.random.default_rng(seed)
    pad = int(np.ceil(max(along_km, across_km) / s)) + 4
    base = rng.standard_normal((H + 2 * pad, W + 2 * pad))
    rot = ndimage.rotate(base, -strike, reshape=True, order=1, mode='reflect')
    rot = ndimage.gaussian_filter(rot, (along_km / s, across_km / s))
    back = ndimage.rotate(rot, strike, reshape=True, order=1, mode='reflect')
    cy0, cx0 = back.shape[0] // 2, back.shape[1] // 2
    band = back[cy0 - H // 2: cy0 - H // 2 + H, cx0 - W // 2: cx0 - W // 2 + W]
    if band.shape != (H, W):
        band = np.resize(band, (H, W))
    sel = band[m] if m.any() else band.ravel()
    band = (band - float(sel.mean())) / (float(sel.std()) + 1e-9)
    mult = np.exp(kvar * np.clip(band, -2.5, 2.5)).astype(np.float32)
    mult = np.where(m, mult, np.float32(1.0)).astype(np.float32)
    rep = dict(seed=seed, strike_deg=round(strike, 1),
               band_from_raster_deg=round(min(strike % 90.0, 90.0 - (strike % 90.0)), 1),
               kvar=float(kvar), along_km=float(along_km), across_km=float(across_km), step_km=round(s, 4),
               px=int(m.sum()), mult_p10_p50_p90=[round(float(np.percentile(mult[m], q)), 4) for q in (10, 50, 90)] if m.any() else None,
               note="[PROPOSED] single domain strike; a multi-range sheet may need a per-group strike")
    return mult, strike, rep


def erod_band_field_v39_local(shape, step_km, dy_km, dx_km, relief, mask, slug, kvar=0.9, along_km=28.0, across_km=4.5,
                               sscale_km=60.0, bins=12, cmin=0.2):
    """v39 (R123-4, S1, audit F104): LOCAL per-pixel strike erodibility bands (ref erod_band_field's irregular
    anisotropic noise, same base noise / same along-across sigmas) -- for multi-range sheets where ONE domain-
    averaged strike (v38's erod_band_field) washes out several grains. The structure tensor of the same low-pass
    start relief is smoothed at sscale_km (NOT averaged over the whole domain): strike_local = per-pixel ridge
    orientation, coherence c = (l1-l2)/(l1+l2) in [0,1]. An oriented noise band is built once per bin angle (0,
    180/bins, ...) from the SAME base noise (rotate -> anisotropic gaussian(along_km, across_km) -> rotate back,
    exactly v38's construction); each pixel blends linearly between its two nearest bins (angles mod 180). Where
    c < cmin the blend moves toward an ISOTROPIC band (sigma = sqrt(along_km*across_km), same base noise) with
    weight (1 - c/cmin). Gradients/sigmas/angles use the sheet's own per-axis cell size (dy_km, dx_km); the
    rotate/filter pipeline (which assumes a square pixel grid, like v38's) uses the scalar step_km mean, as v38
    does. A sheet over ~40M cells computes on a grid coarsened to <= 1.5 km (never coarser than across_km/3) and
    upsamples the final multiplier bilinearly (sscale_km=60 >> 1.5 km, so the tensor is not materially affected).
    Returns (mult float32 HxW, strike_summary_deg (circular mean, a plain float for the tile signature), report);
    mult = 1.0 off `mask`. Debug per-pixel arrays are stashed on erod_band_field_v39_local._last (not JSON-safe,
    read directly by a harness; never placed in `report`)."""
    import hashlib
    import time as _time39
    H, W = shape
    s = float(step_km)
    dy = float(dy_km); dx = float(dx_km)
    t0 = _time39.perf_counter()
    rel_full = np.asarray(relief, np.float64)
    m_full = np.asarray(mask, bool)
    npx = H * W
    cstep_km = min(1.5, across_km / 3.0)
    factor = 1
    if npx > 40_000_000 and cstep_km > s:
        factor = max(1, int(round(cstep_km / s)))
    if factor > 1:
        Hc = max(1, int(round(H / factor))); Wc = max(1, int(round(W / factor)))
        zf = (Hc / H, Wc / W)
        rel = ndimage.zoom(rel_full, zf, order=1)
        m = ndimage.zoom(m_full.astype(np.float64), zf, order=1) > 0.5
        if m.shape != rel.shape:
            m = np.resize(m.astype(np.float64), rel.shape) > 0.5
        Hw, Ww = rel.shape
        dyc, dxc = dy * (H / Hw), dx * (W / Ww)
        sc = s * (H / Hw + W / Ww) / 2.0
    else:
        rel, m, dyc, dxc, sc = rel_full, m_full, dy, dx, s
        Hw, Ww = rel.shape
    t1 = _time39.perf_counter()
    lp = ndimage.gaussian_filter(np.where(m, rel, 0.0), (10.0 / dyc, 10.0 / dxc))
    gy, gx = np.gradient(lp, dyc, dxc)
    w2 = (float(sscale_km) / dyc, float(sscale_km) / dxc)
    jxx = ndimage.gaussian_filter(gx * gx, w2); jyy = ndimage.gaussian_filter(gy * gy, w2)
    jxy = ndimage.gaussian_filter(gx * gy, w2)
    th = 0.5 * np.arctan2(2.0 * jxy, jxx - jyy)
    strike_local = (np.degrees(th) + 90.0) % 180.0
    denom = jxx + jyy
    coh = np.zeros_like(denom)
    pos = denom > 1e-12
    coh[pos] = np.sqrt((jxx[pos] - jyy[pos]) ** 2 + 4.0 * jxy[pos] ** 2) / denom[pos]
    coh = np.clip(coh, 0.0, 1.0)
    del lp, gy, gx, jxx, jyy, jxy, th, denom, pos     # integrator (memory): free the tensor work arrays early
    t2 = _time39.perf_counter()
    seed = int(hashlib.sha256(f"erodband2:{slug}".encode()).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed)
    pad = int(np.ceil(max(along_km, across_km) / sc)) + 4
    base = rng.standard_normal((Hw + 2 * pad, Ww + 2 * pad))
    n_bins = max(2, int(bins))
    angles = [180.0 * i / n_bins for i in range(n_bins)]
    # integrator (memory): ONE bin at a time, accumulated with its per-pixel weight (each pixel uses only its two
    # nearest bins), instead of holding all n_bins full-size bands plus full-size index grids (18-28 GB on ET/LP).
    bin_w = 180.0 / n_bins
    idx_f = strike_local / bin_w
    i0 = (np.floor(idx_f).astype(np.int64) % n_bins).astype(np.int16)
    i1 = ((i0.astype(np.int64) + 1) % n_bins).astype(np.int16)
    frac = idx_f - np.floor(idx_f)
    del idx_f
    band_oriented = np.zeros((Hw, Ww), np.float64)
    for bi, ang in enumerate(angles):
        rot = ndimage.rotate(base, -ang, reshape=True, order=1, mode='reflect')
        rot = ndimage.gaussian_filter(rot, (along_km / sc, across_km / sc))
        back = ndimage.rotate(rot, ang, reshape=True, order=1, mode='reflect')
        del rot
        cy0, cx0 = back.shape[0] // 2, back.shape[1] // 2
        band = back[cy0 - Hw // 2: cy0 - Hw // 2 + Hw, cx0 - Ww // 2: cx0 - Ww // 2 + Ww]
        if band.shape != (Hw, Ww):
            band = np.resize(band, (Hw, Ww))
        sel0 = (i0 == bi); sel1 = (i1 == bi)
        band_oriented[sel0] += band[sel0] * (1.0 - frac[sel0])
        band_oriented[sel1] += band[sel1] * frac[sel1]
        del back, band, sel0, sel1
    del i0, i1, frac
    t3 = _time39.perf_counter()
    iso_sigma = float(np.sqrt(along_km * across_km)) / sc
    iso_full = ndimage.gaussian_filter(base, iso_sigma)
    del base
    cy0, cx0 = iso_full.shape[0] // 2, iso_full.shape[1] // 2
    iso_band = np.array(iso_full[cy0 - Hw // 2: cy0 - Hw // 2 + Hw, cx0 - Ww // 2: cx0 - Ww // 2 + Ww])
    del iso_full
    if iso_band.shape != (Hw, Ww):
        iso_band = np.resize(iso_band, (Hw, Ww))
    w_iso = np.where(coh < cmin, 1.0 - coh / max(cmin, 1e-9), 0.0)
    w_iso = np.clip(w_iso, 0.0, 1.0)
    band = band_oriented * (1.0 - w_iso) + iso_band * w_iso
    t4 = _time39.perf_counter()
    sel = band[m] if m.any() else band.ravel()
    band = (band - float(sel.mean())) / (float(sel.std()) + 1e-9)
    mult_c = np.exp(kvar * np.clip(band, -2.5, 2.5)).astype(np.float32)
    mult_c = np.where(m, mult_c, np.float32(1.0)).astype(np.float32)
    if factor > 1:
        mult = ndimage.zoom(mult_c, (H / Hw, W / Ww), order=1).astype(np.float32)
        if mult.shape != (H, W):
            mult = np.resize(mult, (H, W)).astype(np.float32)
        mult = np.where(m_full, mult, np.float32(1.0)).astype(np.float32)
    else:
        mult = mult_c
    t5 = _time39.perf_counter()
    mm = m if m.any() else np.ones_like(m, bool)
    braster = np.minimum(strike_local % 90.0, 90.0 - (strike_local % 90.0))
    strike_summary = float((np.degrees(np.arctan2(float(np.mean(np.sin(2.0 * np.radians(strike_local[mm])))),
                                                   float(np.mean(np.cos(2.0 * np.radians(strike_local[mm])))))) / 2.0) % 180.0)
    rep = dict(seed=seed, strike_mode='local', sscale_km=float(sscale_km), bins=int(n_bins), cmin=float(cmin),
               kvar=float(kvar), along_km=float(along_km), across_km=float(across_km), step_km=round(s, 4),
               dy_km=round(dy, 4), dx_km=round(dx, 4), coarsened=bool(factor > 1), coarsen_factor=int(factor),
               coarse_shape=[int(Hw), int(Ww)], px=int(m_full.sum()), strike_mean_deg=round(strike_summary, 1),
               strike_from_raster_deg_p10_p50_p90=[round(float(np.percentile(braster[mm], q)), 1) for q in (10, 50, 90)],
               coherence_p10_p50_p90=[round(float(np.percentile(coh[mm], q)), 3) for q in (10, 50, 90)],
               share_mask_c_lt_cmin=round(float((coh[mm] < cmin).mean()), 4),
               mult_p10_p50_p90=[round(float(np.percentile(mult[m_full], q)), 4) for q in (10, 50, 90)] if m_full.any() else None,
               timing_s=dict(setup=round(t1 - t0, 3), tensor=round(t2 - t1, 3), bins=round(t3 - t2, 3),
                             blend=round(t4 - t3, 3), upsample=round(t5 - t4, 3), total=round(t5 - t0, 3)),
               note="[S1/F104] per-pixel local strike (structure tensor smoothed at sscale_km, not domain-averaged); "
                    "bins-interpolated oriented noise blended toward isotropic where coherence < cmin; the "
                    "rotate/filter pipeline uses the scalar mean step for along/across sigmas (v38's own convention); "
                    "the gradient/tensor for strike+coherence uses the sheet's own per-axis dy_km/dx_km")
    erod_band_field_v39_local._last = dict(strike_local=strike_local.astype(np.float32), coherence=coh.astype(np.float32), mask=m, shape=(Hw, Ww),
                                            coarsened=bool(factor > 1), factor=int(factor), dy_km=dyc, dx_km=dxc)
    return mult, strike_summary, rep


def texture_preserving_fit(z_raw, z_fit, env_km, s):
    """v38 (tier-1; ref worker_B/repair_proofs_v1.texture_preserving_fit): keep the fitted LOW-pass envelope
    (heights / ruled relief unchanged) but restore the RAW normalised high-pass texture at the fitted local
    amplitude. A FIT-ONLY operation on the saved raw + fitted fields (no re-evolution)."""
    lp_fit = ndimage.gaussian_filter(z_fit, env_km / s)
    lp_raw = ndimage.gaussian_filter(z_raw, env_km / s)
    hp_raw = z_raw - lp_raw
    hp_fit = z_fit - ndimage.gaussian_filter(z_fit, env_km / s)
    aw = max(env_km, 12.0) / s
    amp_raw = np.sqrt(ndimage.gaussian_filter(hp_raw * hp_raw, aw)) + 1e-6
    amp_fit = np.sqrt(ndimage.gaussian_filter(hp_fit * hp_fit, aw)) + 1e-6
    return lp_fit + hp_raw * (amp_fit / amp_raw)


def _pit52_native_sample(zz, points, native_hw, axis, factor):
    """Report-only sample through the tile's existing model-to-native resample.

    Heights are working float32, as in the saved raw Stage D array. The filter
    is evaluated only when this opt-in trace is active.
    """
    Ht, Wt = native_hw
    if axis == 'rows_up':
        Hc = zz.shape[0]; fy = Hc / Ht
        b = ndimage.gaussian_filter1d(zz.astype(np.float64), 0.5 * fy, axis=0, mode='nearest')
        def at(y, x):
            q = (y + 0.5) * fy - 0.5
            q0 = int(np.clip(np.floor(q), 0, Hc - 1)); q1 = min(q0 + 1, Hc - 1)
            v = float(np.clip(q - q0, 0, 1))
            return float(np.float32(b[q0, x] * (1 - v) + b[q1, x] * v))
    elif axis == 'cols_up':
        Wc = zz.shape[1]; fx = Wc / Wt
        b = ndimage.gaussian_filter1d(zz.astype(np.float64), 0.5 * fx, axis=1, mode='nearest')
        def at(y, x):
            q = (x + 0.5) * fx - 0.5
            q0 = int(np.clip(np.floor(q), 0, Wc - 1)); q1 = min(q0 + 1, Wc - 1)
            v = float(np.clip(q - q0, 0, 1))
            return float(np.float32(b[y, q0] * (1 - v) + b[y, q1] * v))
    elif axis == 'cols_down':
        Wc = zz.shape[1]; fx = Wc / Wt
        b = zz.astype(np.float64)
        def at(y, x):
            q = (x + 0.5) * fx - 0.5
            q0 = int(np.clip(np.floor(q), 0, Wc - 1)); q1 = min(q0 + 1, Wc - 1)
            v = float(np.clip(q - q0, 0, 1))
            return float(np.float32(b[y, q0] * (1 - v) + b[y, q1] * v))
    elif axis == 'rows_down':
        Hc = zz.shape[0]; fy = Hc / Ht
        b = zz.astype(np.float64)
        def at(y, x):
            q = (y + 0.5) * fy - 0.5
            q0 = int(np.clip(np.floor(q), 0, Hc - 1)); q1 = min(q0 + 1, Hc - 1)
            v = float(np.clip(q - q0, 0, 1))
            return float(np.float32(b[q0, x] * (1 - v) + b[q1, x] * v))
    else:
        def at(y, x):
            return float(np.float32(zz[y, x]))
    return {p['id']: at(p['local_y'], p['local_x']) for p in points}


def _grow(z_in, geom_, prot_, outl_, K_, D_, U_, acc_, track_, part_path, sig, max_steps, dt, no_stop=False, pit_trace=None, prefix_steps=None):
    '''v10: engine run; big tiles in CHUNK_STEPS chunks with a partial checkpoint after each chunk.'''
    hist_ = []; done = 0; zc = z_in; stopped = None; rep_ = None
    trace_rows = [] if pit_trace is not None else None
    run_steps = max_steps if prefix_steps is None else int(prefix_steps)
    if not 1 <= run_steps <= max_steps:
        raise RuntimeError('REFUSED v53: prefix exceeds this tile planned step count')
    if part_path.exists():
        try:
            with np.load(part_path) as pp:     # v33 (2): closed at once (the open partial blocked the next chunk's os.replace and the final unlink on Windows)
                if str(pp['sig']) == sig and pp['z'].shape == z_in.shape:
                    zc = pp['z']; done = int(pp['done']); hist_ = [float(v_) for v_ in pp['hist']]
                    if pit_trace is not None:
                        if 'pit52' not in pp:
                            raise RuntimeError('REFUSED v52: partial lacks requested pit trace')
                        trace_rows = json.loads(str(pp['pit52']))
        except RuntimeError:
            raise
        except Exception:
            zc = z_in; done = 0; hist_ = []
            if pit_trace is not None:
                trace_rows = []
    chunk = CHUNK_STEPS if z_in.size >= CHUNK_MIN_CELLS else max_steps
    while done < run_steps:
        n_ = min(chunk, run_steps - done)
        flag = [False]

        def stop_(s, zz_, rec_, base=done):
            if pit_trace is not None:
                trace_rows.append(dict(step=base + s, heights_m=_pit52_native_sample(
                    zz_, pit_trace['points'], pit_trace['native_hw'], pit_trace['axis'], pit_trace['factor'])))
            if no_stop:
                return False
            hist_.append(rec_.get('crest_p99_m', 0.0))
            if base + s < 20:
                return False
            g_ = (hist_[-1] - hist_[-11]) / max(abs(hist_[-11]), 1.0) / 10.0
            if g_ < 1e-3:
                flag[0] = True
                return True
            return False
        zc, rep_ = E5.erode(zc, geom=geom_, protect=prot_, outlets=outl_, params=dict(K=K_, D=D_, n_steps=n_, dt=dt),
                            fill_mode='drain', uplift=U_, acc_crit_km2=acc_, stop=(stop_ if pit_trace is not None else (None if no_stop else stop_)), track_mask=track_, routing=_ROUTING38)   # v38 (R123-4)
        if pit_trace is not None:
            rows = rep_.get('steps', [])
            if len(rows) != len(trace_rows) - done:
                raise RuntimeError('REFUSED v52: missing per-step trace callback or pit counts')
            for tr, er in zip(trace_rows[done:], rows):
                tr['new_interior_pits'] = int(er['new_interior_pits'])
        done += int(rep_.get('lem', {}).get('steps_run') or n_)
        if flag[0]:
            stopped = done
            break
        if chunk < max_steps and done < run_steps:
            if pit_trace is None:
                _savez_atomic(part_path, z=zc, done=done, hist=np.array(hist_), sig=sig)
            else:
                _savez_atomic(part_path, z=zc, done=done, hist=np.array(hist_), sig=sig, pit52=json.dumps(trace_rows))
    rep_ = dict(rep_ or {}); rep_['lem'] = dict(steps_run=done, stopped_at=stopped)
    rep_.setdefault('seconds_warm_step', None)
    if pit_trace is not None:
        if len(trace_rows) != done or [r['step'] for r in trace_rows] != list(range(1, done + 1)):
            raise RuntimeError('REFUSED v52: incomplete or out-of-order pit trace')
        rep_['pit_trace_v52'] = trace_rows
    if part_path.exists():
        part_path.unlink()
    return zc, rep_


def _iso33_plan(bbox, origin, lat_affine, J, dl, iso_mode):
    """v33 (R106-5 follow-up): THE INVERSE ISOTROPIC RESAMPLE, planned in the main process so the tile signature carries it.
    The tile's cell aspect fiso = median |col_y| / median |col_x| over its bbox, measured exactly as _tile_job measures it
    (the same latitude affine, geom_from_affine and float32 step lengths, in row chunks: element for element the same
    values, so the same medians). v32's two paths serve fiso >= ISO_MIN (the N-S cell the coarser axis); here, when
    fiso <= ISO_INV (the E-W cell the coarser axis by >= ISO_MIN): 'fine' = the COLUMNS UP to the N-S cell length
    (Wc = round(Wt / fiso), the mirror of v9's row upsample; needs Wt >= 16), 'coarse' (or 'fine' on a tile < 16 columns
    wide) = the ROWS DOWN to the E-W cell length (Hc = round(Ht * fiso), the mirror of v8's column decimation; needs
    Ht >= 16). Returns dict(fiso, axis (None = no inverse resample: v32's paths, bit-exact), native_hw, model_hw, sig)."""
    y0, y1, x0, x1 = (int(v_) for v_ in bbox)
    y0w, x0w = origin
    c0, cy, cx = lat_affine
    dlat_km, dlon_km = dl
    Ht, Wt = y1 - y0, x1 - x0
    ay = cy * np.arange(y0 + y0w, y1 + y0w, dtype=np.float64)
    ax = cx * np.arange(x0 + x0w, x1 + x0w, dtype=np.float64)
    ly = np.empty(Ht * Wt, np.float32); lx = np.empty(Ht * Wt, np.float32)
    rs = max(1, ISO33_CHUNK_PX // max(Wt, 1))
    for r0 in range(0, Ht, rs):
        r1 = min(Ht, r0 + rs)
        g_ = E5.geom_from_affine(J, dlat_km, dlon_km, c0 + np.add.outer(ay[r0:r1], ax))
        ly[r0 * Wt:r1 * Wt] = np.hypot(g_['gyy'], g_['gxy']).ravel()
        lx[r0 * Wt:r1 * Wt] = np.hypot(g_['gyx'], g_['gxx']).ravel()
        del g_
    len_y = float(np.median(ly)); len_x = float(np.median(lx))
    del ly, lx
    fiso = len_y / max(len_x, 1e-9)
    axis = None
    Hc, Wc = Ht, Wt
    if fiso <= ISO_INV:
        if iso_mode == 'fine' and Wt >= 16:
            axis = 'cols_up'; Wc = max(8, int(round(Wt / fiso)))
        elif Ht >= 16:
            axis = 'rows_down'; Hc = max(8, int(round(Ht * fiso)))
    pl = dict(fiso=fiso, len_y_km=len_y, len_x_km=len_x, axis=axis, mode=iso_mode, native_hw=[int(Ht), int(Wt)], model_hw=[int(Hc), int(Wc)])
    pl['sig'] = ('|iso33:' + json.dumps(dict(axis=axis, mode=iso_mode, fiso=round(fiso, 6), model_hw=[int(Hc), int(Wc)]), sort_keys=True)) if axis else ''
    return pl


def _iso34_plan_azeq(bbox, origin, sg, iso_mode):
    """v34: v33's per-tile isotropic plan on an azeq sheet (Polnaria): the tile's cell aspect fiso = median |col_y| /
    median |col_x| over its bbox, measured on the adapter's per-cell frame as _tile_job measures it (float32 step
    lengths, in row chunks); a Polnaria cell is <= 3.9% anisotropic, so the tile runs natively (axis None: v32's native
    path, no signature suffix); an aspect outside (ISO_INV, ISO_MIN) is refused (the resample branches are affine-only)."""
    y0, y1, x0, x1 = (int(v_) for v_ in bbox)
    y0w, x0w = origin
    Ht, Wt = y1 - y0, x1 - x0
    ys = np.arange(y0 + y0w, y1 + y0w, dtype=np.float64); xs = np.arange(x0 + x0w, x1 + x0w, dtype=np.float64)
    ly = np.empty(Ht * Wt, np.float32); lx = np.empty(Ht * Wt, np.float32)
    rs = max(1, ISO33_CHUNK_PX // max(Wt, 1))
    for r0 in range(0, Ht, rs):
        r1 = min(Ht, r0 + rs)
        g_ = sg.geom_grid(ys[r0:r1], xs)
        ly[r0 * Wt:r1 * Wt] = np.hypot(g_['gyy'], g_['gxy']).ravel()
        lx[r0 * Wt:r1 * Wt] = np.hypot(g_['gyx'], g_['gxx']).ravel()
        del g_
    len_y = float(np.median(ly)); len_x = float(np.median(lx))
    del ly, lx
    fiso = len_y / max(len_x, 1e-9)
    if not (ISO_INV < fiso < ISO_MIN):
        raise RuntimeError(f"v34: an {sg.kind} tile {bbox} has cell aspect {fiso:.3f}: the resample branches are affine-only")
    return dict(fiso=fiso, len_y_km=len_y, len_x_km=len_x, axis=None, mode=iso_mode, native_hw=[int(Ht), int(Wt)], model_hw=[int(Ht), int(Wt)], sig='')


def _tile_job(job):
    '''v11: one group tile (v10's loop body): isotropic resample, engine run, return to the native grid, checkpoint.'''
    ts = time.perf_counter()
    ti = job['ti']; y0, y1, x0, x1 = job['bbox']; y0w, x0w = job['origin']
    c0, cy, cx = job['lat_affine']; J = job['J']; dlat_km, dlon_km = job['dl']
    zs_t, km_t, dmf_t, u_t, accf_t, own, outl_t, cls_t = (job[k] for k in ('zs', 'km', 'dmf', 'u', 'accf', 'own', 'outl', 'cls'))
    kalp, Dd, u0, acc_scale, dt, max_steps, iso_mode, sig = (job[k] for k in ('kalp', 'D', 'u0', 'acc_scale', 'dt', 'max_steps', 'iso_mode', 'sig'))
    global _ROUTING38; _ROUTING38 = job.get('routing', 'd8')   # v38 (R123-4): the routing for this worker's _grow calls
    no_stop = bool(job.get('no_stop', False))
    max_steps = int(job.get('n_steps', max_steps)); us_ = float(job.get('upl_scale', 1.0))
    prefix_steps = job.get('prefix_steps')
    if prefix_steps is not None and not 1 <= prefix_steps <= max_steps:
        raise RuntimeError('REFUSED v53: prefix exceeds tile planned step count')
    if us_ != 1.0 and job.get('ulm') is not None:
        ulm_ = job['ulm']
        km_t = np.where(ulm_, km_t * us_, km_t); dmf_t = np.where(ulm_, dmf_t * us_, dmf_t); u_t = np.where(ulm_, u_t * us_, u_t)
    work = Path(job['work']); ck = work / f'tile_{ti:04d}.npz'; part = work / f'tile_{ti:04d}_part.npz'
    sg_t = job['sg']       # v34: the sheet geometry (the ten sheets: v33's affine frame, the same operations; Polnaria: azeq)
    geom = sg_t.geom_grid(np.arange(y0 + y0w, y1 + y0w, dtype=np.float64), np.arange(x0 + x0w, x1 + x0w, dtype=np.float64))
    pt = ~own
    ot = outl_t.copy(); ot[0, :] = ot[-1, :] = ot[:, 0] = ot[:, -1] = True
    ot &= ~own | np.isin(cls_t, (0, 1, 2))
    if job.get('trunk') is not None:
        ot |= job['trunk'] & ~own             # v12: the canyon trunk river is base level for the plateau (antecedent)
    if not ot.any():
        ot[0, 0] = True
    len_y = float(np.median(np.hypot(geom['gyy'], geom['gxy']))); len_x = float(np.median(np.hypot(geom['gyx'], geom['gxx'])))
    fiso = len_y / max(len_x, 1e-9)
    if sg_t.kind != 'affine' and not (1.0 / ISO_MIN < fiso < ISO_MIN):
        raise RuntimeError(f'v34: an {sg_t.kind} tile with cell aspect {fiso:.3f} would resample; the resample branches are affine-only')
    Ht, Wt = own.shape
    pit_points = [dict(id=p['id'], global_y=p['y'], global_x=p['x'],
                       local_y=p['y'] - y0 - y0w, local_x=p['x'] - x0 - x0w)
                  for p in (job.get('pit_trace_points') or [])
                  if y0 + y0w <= p['y'] < y1 + y0w and x0 + x0w <= p['x'] < x1 + x0w]
    trace_on = job.get('pit_trace_points') is not None
    def trace52(axis, factor):
        return dict(points=pit_points, native_hw=(Ht, Wt), axis=axis, factor=factor) if trace_on else None
    inv33 = job.get('iso33'); fiso33 = None     # v33: the inverse resample planned for this tile (None: v32's paths)
    if inv33 is not None:
        assert list(inv33['native_hw']) == [Ht, Wt], f"v33: the plan's native shape {inv33['native_hw']} is not the tile's {[Ht, Wt]}"
    if fiso >= ISO_MIN and Ht >= 16 and iso_mode == 'fine':
        Hc = max(8, int(round(Ht * fiso))); fy = Hc / Ht
        yc_n = (np.arange(Hc) + 0.5) / fy - 0.5
        r0 = np.clip(np.floor(yc_n).astype(int), 0, Ht - 1); r1 = np.clip(r0 + 1, 0, Ht - 1); wr = np.clip(yc_n - r0, 0, 1)[:, None]
        rnn = np.clip(np.rint(yc_n).astype(int), 0, Ht - 1)

        def up(arr):
            b = np.asarray(arr, np.float64)
            return b[r0] * (1 - wr) + b[r1] * wr
        own_c = own[rnn]
        ot_c = ot[rnn].copy(); ot_c[0, :] = ot_c[-1, :] = ot_c[:, 0] = ot_c[:, -1] = True
        ot_c &= ~own_c | np.isin(cls_t[rnn], (0, 1, 2))
        zs_c = np.where(own_c, up(zs_t), zs_t[rnn]).astype(np.float32)
        lat_c = c0 + np.add.outer(cy * (yc_n + y0 + y0w), cx * np.arange(x0 + x0w, x1 + x0w, dtype=np.float64))
        g_c = E5.geom_from_affine(J, dlat_km, dlon_km, lat_c)
        geom_c = dict(gyy=np.ascontiguousarray(g_c['gyy'] / fy), gxy=np.ascontiguousarray(g_c['gxy'] / fy),
                      gyx=np.ascontiguousarray(g_c['gyx']), gxx=np.ascontiguousarray(g_c['gxx']),
                      area_km2=np.ascontiguousarray(np.asarray(g_c['area_km2']) / fy))
        ztc, rep = _grow(zs_c, geom_c, (~own_c).astype(np.uint8), ot_c, kalp * up(km_t), Dd * up(dmf_t),
                         u0 * np.where(own_c, up(u_t), 0.0), acc_scale * up(accf_t), own_c, part, sig, max_steps, dt, no_stop, trace52('rows_up', fiso), prefix_steps)
        yn_c = (np.arange(Ht) + 0.5) * fy - 0.5
        q0 = np.clip(np.floor(yn_c).astype(int), 0, Hc - 1); q1 = np.clip(q0 + 1, 0, Hc - 1); vq = np.clip(yn_c - q0, 0, 1)[:, None]
        zb = ndimage.gaussian_filter1d(ztc.astype(np.float64), 0.5 * fy, axis=0, mode='nearest')
        zt = (zb[q0] * (1 - vq) + zb[q1] * vq).astype(np.float32)
    elif fiso >= ISO_MIN and Wt >= 16:
        Wc = max(8, int(round(Wt / fiso))); fx = Wc / Wt
        xc_n = (np.arange(Wc) + 0.5) / fx - 0.5
        i0 = np.clip(np.floor(xc_n).astype(int), 0, Wt - 1); i1 = np.clip(i0 + 1, 0, Wt - 1); wgt = np.clip(xc_n - i0, 0, 1)
        inn = np.clip(np.rint(xc_n).astype(int), 0, Wt - 1)

        def dn(arr):
            b = ndimage.gaussian_filter1d(np.asarray(arr, np.float64), 0.5 * (1.0 / fx), axis=1, mode='nearest')
            return b[:, i0] * (1 - wgt) + b[:, i1] * wgt
        own_c = own[:, inn]
        ot_c = ot[:, inn].copy(); ot_c[0, :] = ot_c[-1, :] = ot_c[:, 0] = ot_c[:, -1] = True
        ot_c &= ~own_c | np.isin(cls_t[:, inn], (0, 1, 2))
        zs_c = np.where(own_c, dn(zs_t), zs_t[:, inn]).astype(np.float32)
        geom_c = dict(gyy=np.ascontiguousarray(geom['gyy'][:, inn]), gxy=np.ascontiguousarray(geom['gxy'][:, inn]),
                      gyx=np.ascontiguousarray(geom['gyx'][:, inn] / fx), gxx=np.ascontiguousarray(geom['gxx'][:, inn] / fx),
                      area_km2=np.ascontiguousarray(np.asarray(geom['area_km2'])[:, inn] / fx))
        ztc, rep = _grow(zs_c, geom_c, (~own_c).astype(np.uint8), ot_c, kalp * dn(km_t), Dd * dn(dmf_t),
                         u0 * np.where(own_c, dn(u_t), 0.0), acc_scale * dn(accf_t), own_c, part, sig, max_steps, dt, no_stop, trace52('cols_down', fiso), prefix_steps)
        xn_c = (np.arange(Wt) + 0.5) * fx - 0.5
        j0 = np.clip(np.floor(xn_c).astype(int), 0, Wc - 1); j1 = np.clip(j0 + 1, 0, Wc - 1); v = np.clip(xn_c - j0, 0, 1)
        ztc = ztc.astype(np.float64)
        zt = (ztc[:, j0] * (1 - v) + ztc[:, j1] * v).astype(np.float32)
    elif inv33 is not None and inv33['axis'] == 'cols_up':
        # ---- v33 (R106-5 follow-up): THE INVERSE 'fine' -- the E-W cell is the coarser axis (fiso <= ISO_INV): the COLUMNS
        # resampled UP to the N-S cell length (the mirror of the rows-up path above: linear sampling; the geometry at the
        # model columns' own latitudes with gyx / gxx and the area / fx; back by a 0.5 fx Gaussian along x and linear
        # interpolation)
        Wc = int(inv33['model_hw'][1]); fx = Wc / Wt
        xc_n = (np.arange(Wc) + 0.5) / fx - 0.5
        i0 = np.clip(np.floor(xc_n).astype(int), 0, Wt - 1); i1 = np.clip(i0 + 1, 0, Wt - 1); wgt = np.clip(xc_n - i0, 0, 1)
        inn = np.clip(np.rint(xc_n).astype(int), 0, Wt - 1)

        def upx(arr):
            b = np.asarray(arr, np.float64)
            return b[:, i0] * (1 - wgt) + b[:, i1] * wgt
        own_c = own[:, inn]
        ot_c = ot[:, inn].copy(); ot_c[0, :] = ot_c[-1, :] = ot_c[:, 0] = ot_c[:, -1] = True
        ot_c &= ~own_c | np.isin(cls_t[:, inn], (0, 1, 2))
        zs_c = np.where(own_c, upx(zs_t), zs_t[:, inn]).astype(np.float32)
        lat_c = c0 + np.add.outer(cy * np.arange(y0 + y0w, y1 + y0w, dtype=np.float64), cx * (xc_n + x0 + x0w))
        g_c = E5.geom_from_affine(J, dlat_km, dlon_km, lat_c)
        geom_c = dict(gyy=np.ascontiguousarray(g_c['gyy']), gxy=np.ascontiguousarray(g_c['gxy']),
                      gyx=np.ascontiguousarray(g_c['gyx'] / fx), gxx=np.ascontiguousarray(g_c['gxx'] / fx),
                      area_km2=np.ascontiguousarray(np.asarray(g_c['area_km2']) / fx))
        del lat_c, g_c
        ztc, rep = _grow(zs_c, geom_c, (~own_c).astype(np.uint8), ot_c, kalp * upx(km_t), Dd * upx(dmf_t),
                         u0 * np.where(own_c, upx(u_t), 0.0), acc_scale * upx(accf_t), own_c, part, sig, max_steps, dt, no_stop, trace52('cols_up', fiso), prefix_steps)
        xn_c = (np.arange(Wt) + 0.5) * fx - 0.5
        j0 = np.clip(np.floor(xn_c).astype(int), 0, Wc - 1); j1 = np.clip(j0 + 1, 0, Wc - 1); v = np.clip(xn_c - j0, 0, 1)
        zb = ndimage.gaussian_filter1d(ztc.astype(np.float64), 0.5 * fx, axis=1, mode='nearest')
        zt = (zb[:, j0] * (1 - v) + zb[:, j1] * v).astype(np.float32)
        fiso33 = float(fiso); fiso = float(inv33['fiso'])
    elif inv33 is not None and inv33['axis'] == 'rows_down':
        # ---- v33 (R106-5 follow-up): THE INVERSE 'coarse' -- the E-W cell is the coarser axis (fiso <= ISO_INV): the ROWS
        # resampled DOWN to the E-W cell length (the mirror of the columns-down path above: an anti-aliased decimation, a
        # 0.5 / fy Gaussian along y then linear sampling; the nearest rows' geometry with gyy / gxy and the area / fy; back
        # by linear interpolation along y) -- R106-5's 0.63 km isotropic Maris
        Hc = int(inv33['model_hw'][0]); fy = Hc / Ht
        yc_n = (np.arange(Hc) + 0.5) / fy - 0.5
        r0 = np.clip(np.floor(yc_n).astype(int), 0, Ht - 1); r1 = np.clip(r0 + 1, 0, Ht - 1); wr = np.clip(yc_n - r0, 0, 1)[:, None]
        rnn = np.clip(np.rint(yc_n).astype(int), 0, Ht - 1)

        def dny(arr):
            b = ndimage.gaussian_filter1d(np.asarray(arr, np.float64), 0.5 * (1.0 / fy), axis=0, mode='nearest')
            return b[r0] * (1 - wr) + b[r1] * wr
        own_c = own[rnn]
        ot_c = ot[rnn].copy(); ot_c[0, :] = ot_c[-1, :] = ot_c[:, 0] = ot_c[:, -1] = True
        ot_c &= ~own_c | np.isin(cls_t[rnn], (0, 1, 2))
        zs_c = np.where(own_c, dny(zs_t), zs_t[rnn]).astype(np.float32)
        geom_c = dict(gyy=np.ascontiguousarray(geom['gyy'][rnn] / fy), gxy=np.ascontiguousarray(geom['gxy'][rnn] / fy),
                      gyx=np.ascontiguousarray(geom['gyx'][rnn]), gxx=np.ascontiguousarray(geom['gxx'][rnn]),
                      area_km2=np.ascontiguousarray(np.asarray(geom['area_km2'])[rnn] / fy))
        ztc, rep = _grow(zs_c, geom_c, (~own_c).astype(np.uint8), ot_c, kalp * dny(km_t), Dd * dny(dmf_t),
                         u0 * np.where(own_c, dny(u_t), 0.0), acc_scale * dny(accf_t), own_c, part, sig, max_steps, dt, no_stop, trace52('rows_down', fiso), prefix_steps)
        yn_c = (np.arange(Ht) + 0.5) * fy - 0.5
        q0 = np.clip(np.floor(yn_c).astype(int), 0, Hc - 1); q1 = np.clip(q0 + 1, 0, Hc - 1); vq = np.clip(yn_c - q0, 0, 1)[:, None]
        ztc = ztc.astype(np.float64)
        zt = (ztc[q0] * (1 - vq) + ztc[q1] * vq).astype(np.float32)
        fiso33 = float(fiso); fiso = float(inv33['fiso'])
    else:
        zt, rep = _grow(zs_t, geom, pt.astype(np.uint8), ot, kalp * km_t.astype(np.float64), (Dd * dmf_t).astype(np.float64),
                        u0 * u_t.astype(np.float64), (acc_scale * accf_t).astype(np.float64), own, part, sig, max_steps, dt, no_stop, trace52('native', fiso), prefix_steps)
        fiso = 1.0 if fiso < ISO_MIN else fiso
    L = rep.get('lem', {})
    pit_meta = dict(points=pit_points, rows=rep['pit_trace_v52'],
                    final_new_interior_pits=rep.get('bed_connectivity', {}).get('new_interior_pits_final')) if trace_on else None
    meta = dict(tile=ti, bbox=[int(v) for v in (y0 + y0w, y1 + y0w, x0 + x0w, x1 + x0w)], groups=job['n_groups'],
                own_px=int(own.sum()), tile_px=int(own.size), steps=L.get('steps_run'), stopped_at=L.get('stopped_at'),
                sig=sig, no_stop=no_stop, **({'diagnostic_prefix_v53': dict(executed=int(L.get('steps_run')), planned=max_steps, incomplete=True)} if prefix_steps is not None else {}), iso_factor=round(fiso, 3), iso_mode=iso_mode, resampled=bool(fiso >= ISO_MIN and min(Ht, Wt) >= 16) or inv33 is not None,
                seconds=round(time.perf_counter() - ts, 1), warm_step=rep['seconds_warm_step'], pid=os.getpid(),
                **({'pit_trace_v52': pit_meta} if pit_meta is not None else {}),
                **({'iso33': dict(axis=inv33['axis'], mode=iso_mode, fiso_plan=round(float(inv33['fiso']), 6), fiso_job=round(float(fiso33), 6),
                                  native_hw=[int(Ht), int(Wt)], model_hw=[int(v_) for v_ in inv33['model_hw']],
                                  model_px=int(inv33['model_hw'][0]) * int(inv33['model_hw'][1]))} if inv33 is not None else {}))
    _savez_atomic(ck, z=zt, bbox=np.array([y0, y1, x0, x1]), meta=json.dumps(meta))
    return meta


S8_ = np.ones((3, 3), bool)


def _smooth01(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _grid_graph(mask, dyk, dxk, z=None, climb_w=0.0):
    """v19: the 8-neighbour graph of the mask cells (edge cost = the physical step, km); with z and climb_w an edge also
    costs climb_w x its climb (km), which makes the graph directed. Returns (csr, idx (cell index or -1), ys, xs)."""
    from scipy.sparse import csr_matrix
    ys, xs = np.nonzero(mask)
    n = ys.size
    idx = np.full(mask.shape, -1, np.int64)
    idx[ys, xs] = np.arange(n)
    Hm, Wm = mask.shape
    r_, c_, w_ = [], [], []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1), (-1, 1)):
        sy0, sy1 = max(0, -dy), Hm - max(0, dy)
        sx0, sx1 = max(0, -dx), Wm - max(0, dx)
        a_ = idx[sy0:sy1, sx0:sx1]
        b_ = idx[sy0 + dy:sy1 + dy, sx0 + dx:sx1 + dx]
        ok = (a_ >= 0) & (b_ >= 0)
        if not ok.any():
            continue
        cost = np.full(int(ok.sum()), float(np.hypot(dy * dyk, dx * dxk)))
        if z is not None and climb_w > 0:
            za = z[sy0:sy1, sx0:sx1][ok]
            zb = z[sy0 + dy:sy1 + dy, sx0 + dx:sx1 + dx][ok]
            cost = cost + climb_w * np.maximum(zb - za, 0.0) / 1000.0
        r_.append(a_[ok]); c_.append(b_[ok]); w_.append(cost)
    if not r_:
        return csr_matrix((n, n)), idx, ys, xs
    return csr_matrix((np.concatenate(w_), (np.concatenate(r_), np.concatenate(c_))), shape=(n, n)), idx, ys, xs


def _geodesic(mask, seeds, dyk, dxk):
    """v19: the geodesic distance (km) inside the mask from the seed cells (inf where unreachable)."""
    from scipy.sparse.csgraph import dijkstra
    out = np.full(mask.shape, np.inf)
    sd = seeds & mask
    if not sd.any():
        return out
    G_, idx, ys, xs = _grid_graph(mask, dyk, dxk)
    out[ys, xs] = dijkstra(G_, directed=False, indices=idx[sd], min_only=True)
    return out


def _slope_max(z, dyk, dxk):
    """v19: the steepest 8-neighbour grade (m/m) of every cell."""
    Hm, Wm = z.shape
    zp = np.pad(np.asarray(z, np.float64), 1, mode="edge")
    s = np.zeros((Hm, Wm))
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (0, -1), (-1, 0), (-1, -1), (-1, 1)):
        ln = float(np.hypot(dy * dyk, dx * dxk)) * 1000.0
        s = np.maximum(s, np.abs(zp[1 + dy:1 + dy + Hm, 1 + dx:1 + dx + Wm] - zp[1:1 + Hm, 1:1 + Wm]) / ln)
    return s


def _fill_from_edge(zi, region):
    """v19: the spill surface of `region` filled from its outer boundary (morphological reconstruction by erosion,
    iterated to convergence): depth = fill - z > 0 marks a closed depression (a crater or a moat)."""
    zi = np.asarray(zi, np.float64)
    inner = region & ndimage.binary_erosion(region, S8_)
    mk = np.where(inner, float(zi.max()) + 1e4, zi)
    for _ in range(20000):
        nw = np.where(inner, np.maximum(ndimage.grey_erosion(mk, footprint=S8_), zi), zi)
        if np.array_equal(nw, mk):
            break
        mk = nw
    return mk


def pass_geometry(cls, prot, pcol, z_rec, zs, nt, y0w, x0w):
    """v19 (ADQ-112 / R100-4, D23): the held pass complexes inside ranges and their saddle frame.

    A complex is an 8-connected group of held pass cells (classes 7 and 9, protected, not released as an upland col by
    Stage C v10+) that touches range or lone cells (its flanks) within PASS_RING_PX. Low ground = land that is not
    mountain, pass, water or an authored valley (class 8, held). A low-ground region (8-connected in the complex's bbox,
    padded PASS_PAD_PX) that touches the complex but not the bbox border is an enclosed POCKET (e.g. the margin wedge
    between the lobes of a V-shaped corridor): a pocket up to PASS_POCKET_MAX x the complex's size is ABSORBED into the
    complex (it is part of the gap between the mountain pieces; left as a margin it is either a barrier or a bypass of the
    col); larger enclosed regions and valleys act as flanks. The APPROACH contacts are the ring cells in OPEN low ground,
    grouped along the ring; the two largest groups are the two SIDES of the crossing; their APPROACH ZONES are the open
    low ground within L_app (geodesic, km) of each side's contacts, L_app = the median half-route clipped to
    PASS_APP_KM (the R91 margin growth fades toward the pass there: w_app). Inside the complex: g1, g2 = the geodesic
    distances from the two sides; the CREST (the col line, flank to flank) = |g1 - g2| <= PASS_CREST_W cells (one side
    only: the head, the cells farthest from it); gc = the distance to the crest, ga = to any approach contact,
    q = gc / (gc + ga) (0 on the crest, 1 at an approach). The CONTROL is the record height of the nearest original pass
    cell (the authored col); the crest rises from it by at most tol toward the flanks: Hc = control + tol (1 - d_mtn /
    d_mtn,max)^2, so the col (the crest cell farthest from the mountains) is exactly the record height. drop = Hc - (the
    start height of the nearest approach cell), at least PASS_GRADE_MIN x (gc + ga). One row per complex (skip = reason)."""
    H, W = cls.shape
    pc_ = pcol if pcol is not None else np.zeros((H, W), bool)
    cand = np.isin(cls, PASS_CLS) & prot & ~pc_
    lab, _ = ndimage.label(cand, S8_)
    mtn = np.isin(cls, (4, 5)); wat = np.isin(cls, (0, 1, 2)); vly = cls == 8
    low = ~mtn & ~np.isin(cls, PASS_CLS) & ~wat & ~vly
    taken = np.zeros((H, W), bool)
    rows = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        ya, yb = max(0, sl[0].start - PASS_PAD_PX), min(H, sl[0].stop + PASS_PAD_PX)
        xa, xb = max(0, sl[1].start - PASS_PAD_PX), min(W, sl[1].stop + PASS_PAD_PX)
        bs = (slice(ya, yb), slice(xa, xb))
        cx0 = lab[bs] == i
        px0 = int(cx0.sum())
        lowb = low[bs] & ~taken[bs]
        lo_lab, _ = ndimage.label(lowb, S8_)
        brd = np.zeros(cx0.shape, bool); brd[0, :] = brd[-1, :] = brd[:, 0] = brd[:, -1] = True
        open_ids = np.unique(lo_lab[brd & lowb]); open_ids = open_ids[open_ids > 0]
        ring0 = ndimage.binary_dilation(cx0, S8_, PASS_RING_PX) & ~cx0
        touch = np.unique(lo_lab[ring0 & lowb]); touch = touch[touch > 0]
        enc = [t for t in touch if t not in set(open_ids.tolist())]
        enc_sz = np.bincount(lo_lab.ravel())
        pockets = [t for t in enc if enc_sz[t] <= PASS_POCKET_MAX * px0]
        pk = np.isin(lo_lab, pockets) & (lo_lab > 0)
        cx = cx0 | pk
        px = int(cx.sum())
        ring = ndimage.binary_dilation(cx, S8_, PASS_RING_PX) & ~cx
        flank = ring & mtn[bs]
        opn = np.isin(lo_lab, open_ids) & (lo_lab > 0)
        appr = ring & opn
        la, na = ndimage.label(appr, S8_)
        sizes = np.bincount(la.ravel())[1:] if na else np.zeros(0, np.int64)
        edge_ = sl[0].start == 0 or sl[1].start == 0 or sl[0].stop == H or sl[1].stop == W
        dyk, dxk = nt.step_at((ya + yb) / 2.0 + y0w, (xa + xb) / 2.0 + x0w)     # v34: the adapter (the ten sheets: v33's arithmetic)
        skip = ("small" if px0 < PASS_MIN_PX else "no_flank" if not flank.any() else "no_approach" if na == 0
                else "window_edge" if edge_ else None)
        row = dict(id=i, px=px0, bbox=[ya + y0w, yb + y0w, xa + x0w, xb + x0w], bs=bs, cx=cx, cx0=cx0, dyk=dyk, dxk=dxk,
                   classes=sorted(int(c) for c in np.unique(cls[bs][cx0])), flank_px=int(flank.sum()), approach_px=int(appr.sum()),
                   approach_groups=[int(v) for v in sorted(sizes.tolist(), reverse=True)], skip=skip, mode=None,
                   pocket_px=int(pk.sum()), pocket_classes={int(k_): int(v_) for k_, v_ in zip(*np.unique(cls[bs][pk], return_counts=True))},
                   enclosed_not_absorbed_px=int((np.isin(lo_lab, [t for t in enc if t not in pockets]) & (lo_lab > 0)).sum()))
        rows.append(row)
        if skip:
            continue
        taken[bs] |= pk
        cl_ = 0.5 * (dyk + dxk)
        order = np.argsort(-sizes)
        s1 = la == order[0] + 1
        s2 = (la == order[1] + 1) if na >= 2 else None

        def near_(m_):
            return cx & ndimage.binary_dilation(m_, S8_, PASS_RING_PX)
        ga = _geodesic(cx, near_(appr), dyk, dxk)
        if s2 is not None:
            g1 = _geodesic(cx, near_(s1), dyk, dxk); g2 = _geodesic(cx, near_(s2), dyk, dxk)
            fin12 = np.isfinite(g1) & np.isfinite(g2)
            crest = cx & fin12 & (np.abs(np.where(fin12, g1, 0.0) - np.where(fin12, g2, 0.0)) <= PASS_CREST_W * cl_)
            row["mode"] = "two_sided"
            n1_, n2_ = near_(s1), near_(s2)
            row["crest_thickened"] = 0
            for _ in range(4):           # the crest must SEPARATE the sides inside the complex (8-connected paths slip through a
                lb_, _ = ndimage.label(cx & ~crest, S8_)   # one-cell diagonal band): thicken it (4-connected) until it does
                l1_ = np.unique(lb_[n1_ & ~crest]); l2_ = np.unique(lb_[n2_ & ~crest])
                if np.intersect1d(l1_[l1_ > 0], l2_[l2_ > 0]).size == 0:
                    break
                crest = crest | (cx & ndimage.binary_dilation(crest) & fin12 & (g1 <= g2))   # toward side 1 only: +1 cell
                row["crest_thickened"] += 1
        else:
            fin_ = cx & np.isfinite(ga)
            crest = fin_ & (ga >= float(ga[fin_].max()) - PASS_CREST_W * cl_)
            row["mode"] = "one_sided"
        if not crest.any():
            row["skip"] = "no_crest"
            continue
        gc = _geodesic(cx, crest, dyk, dxk)
        ga_ = np.where(np.isfinite(ga), ga, 0.0); gc_ = np.where(np.isfinite(gc), gc, 0.0)
        q = np.where(cx, gc_ / np.maximum(gc_ + ga_, 1e-6), 0.0)
        dfl = ndimage.distance_transform_edt(~mtn[bs], sampling=(dyk, dxk))
        dfc = float(dfl[crest].max())
        _, (iy0_, ix0_) = ndimage.distance_transform_edt(~cx0, return_indices=True)
        ctrl = np.asarray(z_rec[bs], np.float64)[iy0_, ix0_]          # the record height of the nearest ORIGINAL pass cell
        ctrl_med = float(np.median(ctrl[cx0]))
        tol = max(PASS_TOL_MIN_M, PASS_TOL_FRAC * ctrl_med)
        Hc = ctrl + tol * (1.0 - np.clip(dfl / max(dfc, 1e-6), 0.0, 1.0)) ** 2
        _, (iy_, ix_) = ndimage.distance_transform_edt(~appr, sampling=(dyk, dxk), return_indices=True)
        b_ = np.asarray(zs[bs], np.float64)[iy_, ix_]
        drop = np.maximum(Hc - b_, PASS_GRADE_MIN * (gc_ + ga_) * 1000.0)
        L_app = float(np.clip(np.median((gc_ + ga_)[cx]), PASS_APP_KM[0], PASS_APP_KM[1]))
        zones = []; zd = []; w_app = np.ones(cx.shape)
        for s_ in ((s1, s2) if s2 is not None else (s1,)):
            reg_ = np.isin(lo_lab, np.unique(lo_lab[s_])) & opn
            dz_ = _geodesic(reg_ | s_, s_, dyk, dxk)
            zn_ = (reg_ | s_) & (dz_ <= L_app)
            zones.append(zn_); zd.append(dz_)
            w_app = np.where(zn_, np.minimum(w_app, _smooth01(dz_ / L_app)), w_app)
        if len(zones) == 2:              # exclusive zones (a cell reached from both sides goes to the nearer) and a cut between
            z1_ = zones[0] & ~(zones[1] & (zd[1] < zd[0])); z2_ = zones[1] & ~z1_   # them outside the complex: a route must cross it
            cut_ = (z1_ & ndimage.binary_dilation(z2_, S8_)) | (z2_ & ndimage.binary_dilation(z1_, S8_))
            row["zones_touch_px"] = int(cut_.sum())
            zones = [z1_ & ~cut_, z2_ & ~cut_]
        cy_, cxs_ = np.nonzero(crest)
        pts = np.stack([cy_ * dyk, cxs_ * dxk], 1)
        ext = float(np.sqrt(((pts[:, None, :] - pts[None, :, :]) ** 2).sum(-1)).max()) if pts.shape[0] <= 1500 else float("nan")
        dcr_, (icy_, icx_) = ndimage.distance_transform_edt(~crest, sampling=(dyk, dxk), return_indices=True)
        row["foot"] = ~wat[bs] & (dcr_ <= PASS_FOOT_KM)                  # the proof's bypass region (around the crest ends)
        spur = np.zeros(cx.shape, bool)
        if s2 is not None:               # the crest's extension into the flanks: the medial line of the two sides through the
            ext_ = cx | (mtn[bs] & (dcr_ <= PASS_FLANK_KM))          # mountain cells near the crest (a resistant divide spur)
            g1e = _geodesic(ext_, n1_, dyk, dxk); g2e = _geodesic(ext_, n2_, dyk, dxk)
            fe_ = np.isfinite(g1e) & np.isfinite(g2e)
            dge_ = np.abs(np.where(fe_, g1e, 0.0) - np.where(fe_, g2e, 0.0))
            spur = ext_ & ~cx & fe_ & (dge_ <= PASS_CREST_W * cl_)
            spur = spur | (ext_ & ~cx & fe_ & ndimage.binary_dilation(spur) & (g1e <= g2e))   # 2 cells: blocks diagonal cuts
        row["spur"] = spur
        row["spur_floor"] = np.where(spur, Hc[icy_, icx_] + tol + PASS_SPUR_G * dcr_ * 1000.0, -np.inf)
        # v20 (R102-6): the held divide along the whole MOUNTAIN BOUNDARY of the pass system out to the foot distance: every
        # range / lone cell within PASS_RIM_PX of the complex or its zones and within PASS_FOOT_KM of the crest
        sysm_ = cx.copy()
        for z_ in zones:
            sysm_ |= z_
        rim = mtn[bs] & ~cx & (dcr_ <= PASS_RIM_KM) & ndimage.binary_dilation(sysm_, S8_, PASS_RIM_PX)
        row['rim'] = rim
        row['rim_floor'] = np.where(rim, Hc[icy_, icx_] + tol, -np.inf)
        row['dcr'] = dcr_
        row['foot30'] = ~wat[bs] & (dcr_ <= PASS_FOOT30_KM)
        row["mtn"] = mtn[bs]
        row.update(s1=s1, s2=s2, appr=appr, flank=flank, crest=crest, q=q, gc=gc_, ga=ga_, Hc=Hc, tol=tol, drop=drop, near_iy=iy_, near_ix=ix_,
                   ctrl_med=ctrl_med, ctrl_min=float(ctrl[crest].min()), ctrl_max=float(ctrl[crest].max()), crest_px=int(crest.sum()),
                   crest_extent_km=round(ext + cl_, 2), side_px=[int(s1.sum()), int(s2.sum()) if s2 is not None else 0],
                   d_flank_crest_max_km=round(dfc, 2), L_app_km=round(L_app, 1), zones=zones, w_app=w_app,
                   zone_px=[int(z_.sum()) for z_ in zones], crest_in_pocket_px=int((crest & pk).sum()))
    return rows


def pass_route_proof(z, r):
    """v19 (R100-4): the route proof of one shaped complex on a surface z (the window array). The region = the complex
    and its two approach zones. The ROUTE = the least-climb path (cost km + PASS_CLIMB_W x climb km) from the low ground
    of side 1 (zone cells at or under the zone's 25th percentile) to that of side 2, using only cells at or under the
    control + tol (Hc + tol on the complex) and only steps no steeper than PASS_ROUTE_GRADE_MAX: it exists or the proof
    fails. Measured on it: the maximum vs the control at its crest crossing, whether that maximum is the col (on the
    crest), the descent to each side, the counter-climb (descent before the col + climb after it), the steepest step.
    The BOTTLENECK = the lowest level at which the two sides connect in the region, unconstrained, and the FOOT bottleneck
    through ANY land within PASS_FOOT_KM of the crest (the flank feet included): under the control - tol means a BYPASS
    (a lower crossing than the authored col). The USABLE share of the crest = crest cells in a both-sides-connected set of
    cells <= Hc + tol with a steepest grade <= PASS_USE_SLOPE; the FLAT share (5-cell relief < PASS_FLAT_M); the flanks:
    the highest mountain cell within PASS_FOOT_KM of the crest above the col + tol. ok = route & usable & shape."""
    from scipy.sparse.csgraph import dijkstra
    bs = r["bs"]; cx = r["cx"]; dyk, dxk = r["dyk"], r["dxk"]
    zb = np.asarray(z[bs], np.float64)
    out = dict(mode=r["mode"], control_m=round(r["ctrl_med"], 1), control_min_max_m=[round(r["ctrl_min"], 1), round(r["ctrl_max"], 1)],
               tol_m=round(r["tol"], 1), crest_px=r["crest_px"], crest_extent_km=r["crest_extent_km"], L_app_km=r["L_app_km"],
               pocket_px=r["pocket_px"])
    rel5 = ndimage.maximum_filter(zb, 5) - ndimage.minimum_filter(zb, 5)
    out["flat_share_v19"] = round(float((rel5[cx] < PASS_FLAT_M).mean()), 4)          # v19: 5x5, read outside the polygon
    out["flat_share_v19_original_polygon"] = round(float((rel5[r["cx0"]] < PASS_FLAT_M).mean()), 4)
    c0_ = r["cx0"]                     # v20 (L3): the MASKED 3x3 relief over the original polygon's own cells
    mx_ = ndimage.maximum_filter(np.where(c0_, zb, -np.inf), 3); mn_ = ndimage.minimum_filter(np.where(c0_, zb, np.inf), 3)
    out["flat_share"] = round(float(((mx_ - mn_)[c0_] < PASS_FLAT_M).mean()), 4)
    out["z_p5_p50_p95"] = [round(float(np.percentile(zb[cx], q_)), 1) for q_ in (5, 50, 95)]
    out["max_over_crest_ceiling_m"] = round(float((zb - r["Hc"] - r["tol"])[cx].max()), 2)
    mtn_ring = r["flank"]
    flank_p50 = float(np.median(zb[mtn_ring])) if mtn_ring.any() else float("nan")
    if r["s2"] is None:
        out.update(route=None, ok=None, note="one-sided (a dead-end notch): no crossing to prove")
        return out, None
    z1, z2 = r["zones"]
    reg = cx | z1 | z2
    lim = np.where(cx, r["Hc"] + r["tol"], r["ctrl_med"] + r["tol"])
    src_m = z1 & (zb <= np.percentile(zb[z1], 25)); dst_m = z2 & (zb <= np.percentile(zb[z2], 25))
    def bottleneck(reg_):
        lv_ = np.unique(zb[reg_])

        def conn(L_):
            lb, _ = ndimage.label(reg_ & (zb <= L_), S8_)
            return np.intersect1d(np.unique(lb[src_m & (lb > 0)]), np.unique(lb[dst_m & (lb > 0)])).size > 0
        if not conn(lv_[-1]):
            return None
        lo, hi = 0, lv_.size - 1
        while lo < hi:
            md = (lo + hi) // 2
            if conn(lv_[md]):
                hi = md
            else:
                lo = md + 1
        return float(lv_[lo])
    L = bottleneck(reg)
    Lf = bottleneck(reg | r["foot"])          # through ANY land within PASS_FOOT_KM (the flank feet included)
    Lf30 = bottleneck(reg | r["foot30"]) if "foot30" in r else None   # v20: information only (not gated)
    out["bottleneck_foot30_m"] = round(Lf30, 1) if Lf30 is not None else None
    out["rim_px"] = int(r["rim"].sum()) if "rim" in r else None
    out["bottleneck_m"] = round(L, 1) if L is not None else None
    out["bottleneck_foot_m"] = round(Lf, 1) if Lf is not None else None
    out["bypass"] = bool(L is not None and L < r["ctrl_min"] - r["tol"])
    out["bypass_foot"] = bool(Lf is not None and Lf < r["ctrl_min"] - r["tol"])
    # the constrained route: cells <= lim, steps <= PASS_ROUTE_GRADE_MAX
    sub = reg & (zb <= lim + 0.01)
    G_, idx, ys, xs = _grid_graph(sub, dyk, dxk, zb, PASS_CLIMB_W)
    if G_.nnz:
        from scipy.sparse import csr_matrix
        Gc_ = G_.tocoo()
        a_, b_ = Gc_.row, Gc_.col
        gr_ = np.abs(zb[ys[b_], xs[b_]] - zb[ys[a_], xs[a_]]) / np.maximum(np.hypot((ys[b_] - ys[a_]) * dyk, (xs[b_] - xs[a_]) * dxk) * 1000.0, 1e-6)
        keep = gr_ <= PASS_ROUTE_GRADE_MAX
        G_ = csr_matrix((Gc_.data[keep], (a_[keep], b_[keep])), shape=G_.shape)
    src = idx[src_m & sub]; dst = idx[dst_m & sub]
    path = None
    if src.size and dst.size:
        d_, pred, _ = dijkstra(G_, directed=True, indices=src, min_only=True, return_predecessors=True)
        if np.isfinite(d_[dst]).any():
            j = int(dst[np.argmin(d_[dst])])
            path = [j]
            while pred[path[-1]] >= 0:
                path.append(int(pred[path[-1]]))
            path = path[::-1]
    slope = _slope_max(zb, dyk, dxk)
    U = reg & (zb <= lim + 0.01) & (slope <= PASS_USE_SLOPE)
    lu, _ = ndimage.label(U, S8_)
    both = np.intersect1d(np.unique(lu[src_m & U]), np.unique(lu[dst_m & U]))
    both = both[both > 0]
    usable = float((np.isin(lu, both) & r["crest"]).sum()) / max(int(r["crest"].sum()), 1)
    out["usable_crest_share"] = round(usable, 4)
    out["ok_usable"] = bool(usable >= PASS_USABLE_MIN)
    out["transverse"] = dict(flank_ring_p50_m=round(flank_p50, 1), crest_p50_m=round(float(np.median(zb[r["crest"]])), 1))
    if path is None:
        out.update(route=None, ok_route=False, ok_shape=False, ok=False,
                   note="no route from the low ground of side 1 to side 2 under the control + tol with steps <= the grade limit")
        return out, None
    py, pxx = ys[path], xs[path]
    pz = zb[py, pxx]
    k = int(np.argmax(pz))
    i1_ = int(np.argmin(pz[:k + 1])); i2_ = k + int(np.argmin(pz[k:]))   # the crossing: from the low point before the col to the one after
    out["route_trimmed_cells"] = [i1_, len(path) - 1 - i2_]
    py, pxx, pz = py[i1_:i2_ + 1], pxx[i1_:i2_ + 1], pz[i1_:i2_ + 1]
    path = path[i1_:i2_ + 1]
    k = k - i1_
    stp = np.hypot(np.diff(py) * dyk, np.diff(pxx) * dxk)
    dz = np.diff(pz)
    counter = float(-dz[:k][dz[:k] < 0].sum() + dz[k:][dz[k:] > 0].sum())
    d1, d2 = float(pz[k] - pz[0]), float(pz[k] - pz[-1])
    relief = d1 + d2
    grade = np.abs(dz) / np.maximum(stp * 1000.0, 1e-6) if dz.size else np.zeros(1)
    on_crest = r["crest"][py, pxx]
    ctrl_x = float(r["Hc"][py, pxx][on_crest].max()) if on_crest.any() else float(np.median(r["Hc"][r["crest"]]))
    col_on_crest = bool(ndimage.binary_dilation(r["crest"], S8_, 1)[py[k], pxx[k]])
    col_z = float(pz[k])
    ok_route = bool(col_z <= ctrl_x + r["tol"] + 0.01 and col_z >= ctrl_x - r["tol"] and on_crest.any()
                    and counter <= max(PASS_COUNTER_M, PASS_COUNTER_FRAC * relief) and min(d1, d2) >= PASS_SIDE_DROP_M)
    near_m = r["mtn"] & r["foot"]
    flank_max = float(zb[near_m].max()) if near_m.any() else float("nan")
    ok_shape = bool(out["flat_share"] <= PASS_FLAT_MAX and not out["bypass_foot"] and np.isfinite(flank_max) and flank_max > col_z + r["tol"])
    out["transverse"]["col_m"] = round(col_z, 1)
    out["transverse"]["flank_max_within_foot_m"] = round(flank_max, 1)
    out.update(route=dict(cells=len(path), length_km=round(float(stp.sum()), 1), max_m=round(col_z, 1), crosses_crest=bool(on_crest.any()),
                          control_at_crossing_m=round(ctrl_x, 1), max_minus_control_m=round(col_z - ctrl_x, 2),
                          col_on_crest=col_on_crest, drop_to_sides_m=[round(d1, 1), round(d2, 1)],
                          counter_climb_m=round(counter, 1), relief_m=round(relief, 1),
                          max_grade=round(float(grade.max()), 4), mean_grade=round(float(np.mean(grade)), 4)),
               ok_route=ok_route, ok_shape=ok_shape)
    out["ok"] = bool(ok_route and out["ok_usable"] and ok_shape)
    y0b, x0b = bs[0].start, bs[1].start
    return out, dict(y=(py + y0b).tolist(), x=(pxx + x0b).tolist(), z=[round(float(v), 1) for v in pz])


def pass_ramp_floor(r, route_seeds=None):
    """v24 (--pass-ramp): the GRADED APPROACH FLOOR of a shaped two-sided complex. F(x) = max over the crest cells c of
    (Hc(c) - PASS_RAMP_G x the geodesic distance from c to x, km), inside the proof's region (the complex and its two
    approach zones): every crest cell then descends to any neighbour at <= PASS_RAMP_G, and F falls at <= PASS_RAMP_G
    along every edge (one Dijkstra from a virtual top joined to each crest cell by (max Hc - Hc(c)) / PASS_RAMP_G).
    Returns (F, region); F = -inf outside the region or where the crest cannot be reached."""
    from scipy.sparse import csr_matrix, hstack, vstack
    from scipy.sparse.csgraph import dijkstra
    cx = r["cx"]; dyk, dxk = r["dyk"], r["dxk"]
    reg = cx.copy()
    for z_ in r["zones"]:
        reg |= z_
    Fl = np.full(cx.shape, -np.inf)
    cr = r["crest"] & reg
    if not cr.any():
        return Fl, reg
    G_, idx, ys, xs = _grid_graph(reg, dyk, dxk)
    n = ys.size
    ci = idx[cr]
    heights62 = np.asarray(r["Hc"], np.float64)
    if route_seeds is not None:
        # Same geodesic envelope, with monotone route points as additional seeds.
        cr = cr | route_seeds[0]
        ci = idx[cr]
        heights62 = np.where(route_seeds[0], route_seeds[1], heights62)
    hc = heights62[cr]
    off = (hc.max() - hc) / (PASS_RAMP_G * 1000.0) + 1e-9          # km (> 0: a sparse zero is no edge)
    top = csr_matrix((off, (np.zeros(ci.size, np.int64), ci)), shape=(1, n))
    Gv = vstack([hstack([G_, csr_matrix((n, 1))]), hstack([top, csr_matrix((1, 1))])]).tocsr()
    dd = dijkstra(Gv, directed=True, indices=n)[:n]
    Fl[ys, xs] = np.where(np.isfinite(dd), hc.max() - PASS_RAMP_G * 1000.0 * dd, -np.inf)
    return Fl, reg


def lone_ring(lab_l, i, sll, cls, rpx):
    """v19: (slice, footprint, ring) of lone i: the ring = land cells within rpx of the footprint, not lone, not water."""
    Hm, Wm = lab_l.shape
    ya, yb = max(0, sll[0].start - rpx - 2), min(Hm, sll[0].stop + rpx + 2)
    xa, xb = max(0, sll[1].start - rpx - 2), min(Wm, sll[1].stop + rpx + 2)
    s2 = (slice(ya, yb), slice(xa, xb))
    m = lab_l[s2] == i
    dil = ndimage.binary_dilation(m, S8_, rpx)
    ring = dil & ~m & ~np.isin(cls[s2], (0, 1, 2, 5))
    if not ring.any():
        ring = dil & ~m
    return s2, m, ring


def lone_cap(rec_top, target):
    """v19: the lone's R22 tier cap (x LONE_CAP_JIT): the lowest cap at or above its record summit / target."""
    ref = max(rec_top, target)
    for c in sorted(v * LONE_CAP_JIT for v in LONE_TIER_CAP.values()):
        if c >= ref:
            return float(c)
    return float(ref)


LONE_SMALL_PX = 5                          # v22 (A5): a speck (< 5 px, the v8 loop's threshold) is exempt from the SHAPE gate only
LONE_PASS2_TRIES = 4                       # v22 (A4): the second pass's target search (the ring re-measured after each trial)


def _lone_local_height_gate_v56(top, local_target, override=None):
    """Check the realized crest against its own local target; retain acted-on rebase."""
    target = float(local_target if override is None else override)
    return abs(float(top) - target) <= 1.0, target


def lone_checks(z, z_rec, cls, lab_l, i, sll, rpx, dyk, dxk, exclude=None, dom=None):   # v22 (A6): dom= adds the domain-only shape
    """v19 (R100-5): one lone on a surface z: summit, local base (ring median; cells in `exclude` -- the cones the lone
    rule built, a lone's own foot -- are not its surroundings), record relief, P_min, prominence, spike, crater (the
    deepest closed depression in the footprint), moat (the deepest closed depression in the 2-cell ring)."""
    s2, m, ring = lone_ring(lab_l, i, sll, cls, rpx)
    if exclude is not None and (ring & ~exclude[s2]).any():
        ring = ring & ~exclude[s2]
    zi = np.asarray(z[s2], np.float64); zr = np.asarray(z_rec[s2], np.float64)
    px = int(m.sum())
    top = float(zi[m].max())
    base = float(np.median(zi[ring])) if ring.any() else float(zi[m].min())
    rbase = float(np.median(zr[ring])) if ring.any() else float(zr[m].min())
    r_eq = float(np.sqrt(px * dyk * dxk / np.pi))
    pmin = min(LONE_PROM_M, LONE_PROM_SLOPE * r_eq * 1000.0)
    iy, ix = np.unravel_index(np.argmax(np.where(m, zi, -np.inf)), zi.shape)
    nb = zi[max(0, iy - 1):iy + 2, max(0, ix - 1):ix + 2]
    mean8 = float((nb.sum() - zi[iy, ix]) / max(nb.size - 1, 1))
    prom = top - base
    rnr = ring & (cls[s2] != 4)                  # "above its surrounding land": the ring's high ground, range cells aside
    p90 = float(np.percentile(zi[rnr if rnr.any() else ring], 90)) if ring.any() else top
    spike_m = top - mean8
    reg = ndimage.binary_dilation(m, S8_, rpx)
    fill = _fill_from_edge(zi, reg)
    dep = fill - zi
    inner = ndimage.binary_dilation(m, S8_, 2) & ~m
    crater = float(dep[m].max()) if px else 0.0
    moat = float(dep[inner].max()) if inner.any() else 0.0
    spike = bool(spike_m > max(LONE_SPIKE_M, LONE_SPIKE_FRAC * max(prom, 0.0)))
    out_ = dict(lone=int(i), y=int(s2[0].start + iy), x=int(s2[1].start + ix), px=px, top=round(top, 1), base=round(base, 1),
                prominence=round(prom, 1), p_min=round(pmin, 1), r_eq_km=round(r_eq, 2), record_top=round(float(zr[m].max()), 1),
                record_relief=round(float(zr[m].max()) - rbase, 1), spike_m=round(spike_m, 1), spike=spike,
                crater_m=round(crater, 1), moat_m=round(moat, 1), ring_p90=round(p90, 1), above_ring_p90_m=round(top - p90, 1),
                want=round(max(base + max(float(zr[m].max()) - rbase, pmin), p90 + 0.5 * pmin), 1),
                prom_ok=bool(prom >= pmin - 0.5 and top >= p90 - 0.5),
                shape_ok=bool(not spike and crater <= LONE_CRATER_M and moat <= LONE_MOAT_M))
    if dom is not None:
        # v22 (A6, option a): the shape measured over Stage D DOMAIN cells only. The spill surface is the same (every cell,
        # held ones included, still forms the rims and the region boundary); held cells are left out of the depth measure
        dm = np.asarray(dom[s2], bool)
        cd = float(dep[m & dm].max()) if (m & dm).any() else 0.0
        md = float(dep[inner & dm].max()) if (inner & dm).any() else 0.0
        hc = (m | inner) & ~dm & (dep > 0.0)
        hl = ~dm & ((m & (dep > LONE_CRATER_M)) | (inner & (dep > LONE_MOAT_M)))
        out_.update(crater_dom_m=round(cd, 1), moat_dom_m=round(md, 1),
                    shape_ok_dom=bool(not spike and cd <= LONE_CRATER_M and md <= LONE_MOAT_M),
                    held_dep_px=int(hc.sum()), held_dep_over_limit_px=int(hl.sum()))
        if hc.any():
            hy, hx = np.unravel_index(np.argmax(np.where(hc, dep, -np.inf)), dep.shape)
            out_.update(held_deepest_yx=[int(s2[0].start + hy), int(s2[1].start + hx)], held_deepest_m=round(float(dep[hy, hx]), 1),
                        held_deepest_cls=int(cls[s2][hy, hx]))
    return out_


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--field", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", default=None)
    ap.add_argument("--window", nargs=4, type=int, default=None)
    ap.add_argument("--kalp", type=float, default=1.25e-3)
    ap.add_argument("--u0", type=float, default=6e-4)
    ap.add_argument("--acc-scale", type=float, default=1.0)
    ap.add_argument("--D", type=float, default=0.3)
    ap.add_argument("--dt", type=float, default=1e5)
    ap.add_argument("--max-steps", type=int, default=600)
    ap.add_argument("--prefix-steps", type=int, default=None, help="v53 diagnostic: execute only the first N steps of each tile while retaining --max-steps clock and per-tile plan; output is incomplete")
    ap.add_argument("--tag", default="")
    ap.add_argument("--iso-mode", choices=("fine", "coarse"), default="fine", help="the isotropic tile resample: fine = to the finer axis, coarse = to the coarser axis; tiles with fiso = len_y / len_x >= ISO_MIN resample the rows up / the columns down (v9 / v8), v33: tiles with fiso <= 1 / ISO_MIN the columns up / the rows down; between them native")
    ap.add_argument('--pit-trace-point', action='append', default=None, metavar='ID:Y:X',
                    help='v52 diagnostic only: repeated unique ID and global integer row/column; report engine pits and native-working heights each step')
    ap.add_argument("--workers", type=int, default=6, help="v11: parallel tile processes (1 = sequential)")
    ap.add_argument("--upland-mode", choices=("transient", "grow"), default="transient", help="v12: raise-then-carve uplands (grow = v11)")
    ap.add_argument("--upl-t", default="", help="v12: carving time override, e.g. 1:4,2:2,3:2 (Myr by upland type)")
    ap.add_argument("--upland-steps", type=int, default=0, help="v12: steps for tiles >= 90%% upland (0 = max-steps); their upland clock is rescaled so T holds")
    ap.add_argument("--fj-warp", default="", help="v12: the large fjord-plateau distance warp KM:AMP (default off)")
    ap.add_argument("--family-rough", action="store_true", help="v12: seeded start relief for the dissected / plateau / volcanic families")
    ap.add_argument("--family-carve", nargs="*", default=[], help="CODE:ACC:DMULT[:KMULT]")
    ap.add_argument("--hard-ceiling", action="store_true", help="v13 null path: clamp at the ceiling (v12; flat summit mesas)")
    ap.add_argument("--plateau-hill-ceiling", action="store_true", help="v16 (D27): lift the plateau hills' ceiling with their start, follow the plateau fit, soft knee (off = v14)")
    ap.add_argument("--plateau-hill-base-fit", action="store_true", help="v18 (D27): rescale the plateau hills' grown relief about their per-cell plateau base to the authored hill relief (off = v16)")
    ap.add_argument("--pass-saddles", action="store_true", help="v19 (ADQ-112 / R100-4, D23): shape the held passes inside ranges as saddles, prove a route (off = v18)")
    ap.add_argument("--lone-prominence", action="store_true", help="v19 (ADQ-113 / R100-5, D24): every lone stands P_min above its local base (off = v18)")
    ap.add_argument("--lone-prominence-mode", choices=("auto", "lower"), default="auto", help="v19: auto = raise the lone (lower the upland only where a tier cap prevents it); lower = keep the lone, lower the upland")
    ap.add_argument("--lone-cone-local-ceiling", action="store_true", help="v55: cap plateau-lone cone start at each cell local ceiling (off = v54 bit-exact)")
    ap.add_argument("--lone-ceiling-trace", action="store_true", help="v57: report bounded evidence on existing guard refusal; no terrain change")
    ap.add_argument("--lone-stage-trace", action="store_true", help="v58: report preparation stages at the existing ceiling refusal")
    ap.add_argument("--lone-ceiling-review-exception", metavar="COUNT:MAX_M", help="v59: opt-in exact-count/bounded-height review exception; never terrain acceptance")
    ap.add_argument("--lone-roughness-budget", action="store_true", help="v60: reserve local ceiling headroom for family roughness on lone cells")
    ap.add_argument("--no-gorge", action="store_true", help="v13 null path: no inner gorge on the canyon trunks (v12)")
    ap.add_argument("--family-rough-v", type=int, default=1, choices=(1, 2), help="v13: family roughness version (1 = v12; 2 = no uplift variation, lithologic variation)")
    ap.add_argument("--upland-u-headroom", action="store_true", help="v21 (D28): scale the type-2 uplands' run uplift by clip((upl_peak - record) / UPL_U_HREF, UPL_U_MIN, 1) (off = v20)")
    ap.add_argument("--upland-peak-fit", action="store_true", help="v21 (D28): p99 fit of the type-2 groups' above-mean excess to the peak margin, knee / ceiling at mean + UPL_PEAK_K x margin (off = v20)")
    ap.add_argument("--pass-ramp", action="store_true", help="v24: a shaped pass whose route proof fails (no route, or the usable crest share short) takes the graded approach floor max_c(Hc(c) - PASS_RAMP_G x distance) over its complex and approach zones (raise only; off = v23)")
    ap.add_argument("--region-kinds", default=None, help="v25 (R104-3, ADQ-131 a): the rough-region bindings json; the bound regions' transient pre-raise q0 and run time T by region kind (REGION_KIND_DISSECTION; off = v24)")
    ap.add_argument("--region-kind-set", default="", help="v25: per-kind overrides KIND:Q0:T[,KIND:Q0:T...], e.g. 'hill and valley:0.45:40,rolling:0.35:45' (needs --region-kinds)")
    ap.add_argument("--fjord-detail", action="store_true", help="v28 (R104-8): multiple levels of detail in the R94 fjord upland through the landscape model: nested seeded start relief (fractions of the local pre-raise), lithologic erodibility variation, an optional lower channel-initiation area (FJD_*); the R94 fit unchanged (off = v27)")
    ap.add_argument("--fjord-detail-set", default="", help="v28: overrides 'rel=24:0.04/12:0.03/6:0.02/3:0.01;kvar=0.5;ksc=32/16/8/4;acc=0;accd=0;ufrac=1;peakfit=0;peakk=1.4;t=0' (acc 0 = the field's channel-initiation area kept; ufrac = the fjord run uplift multiplier; peakfit 1 = the fjord peak fit; v29: t = the fjord dissection time in Myr, replacing --upl-t's type-1 entry, 0 = off; needs --fjord-detail)")
    ap.add_argument("--small-cell-case", nargs="?", const="", default=None, help="v31 (R105): the small-cell case, active only when the sheet's mean cell step < SC_STEP_KM (1 km): (1) the texture-preserving envelope fit of the range components with q < rtex, (2) the hill kinds' peak margin floor (keep: the model's relief kept on v30's fallback), (3) optional erodibility variation / channel-initiation area; optional SET 'rtex=0.4;lo=12;split=soft;margin=150;hill=keep;hlo=6;gain=1;capshare=0.04;kvar=0;ksc=32/16/8/4;acc=0' (off = v30)")
    ap.add_argument("--hill-headroom", nargs="?", const="", default=None, help="v32 (R106-1, ADQ-135 a): the 'hill and valley' / 'rolling' regions fixed at source on every sheet: (1) their run uplift x clip((max(upl_peak, upl_mean + margin) - record) / href, UPL_U_MIN, 1) (with --upland-u-headroom; the tiles holding a changed cell re-roll), (2) the cells within excl km of a lone stamp left out of their fit statistics, (3) one fit for every hill-kind group: the shaped lift meeting the mean, the symmetric scale on margin' = max(upl_peak - upl_mean, margin), no adjustment passes, the knee at upl_mean + UPL_PEAK_K margin'; the small-cell case's part 2 disabled; optional SET 'margin=150;href=1000;excl=10;sloc=0' (sloc > 0 km: the symmetric scale local per sloc-km block, not the ruling's default) (off = v31)")
    ap.add_argument("--sig-field-as", default=None, help="v35 (R108-4): the base tile signature takes this field path in place of --field's (the field the archived tiles were grown on; off = v34)")
    ap.add_argument("--tile-plan", default=None, help="v35: write the per-tile plan (bbox, own px, base signature, the dependency-set input hash h_dep, the bbox hash h_bbox) to this json")
    ap.add_argument("--tile-plan-ref", default=None, help="v35: a reference plan json: a tile whose bbox, base signature and h_dep equal the reference's resumes; any other gains |in35:... and re-rolls")
    ap.add_argument("--tile-plan-strict", action="store_true", help="v35: with --tile-plan-ref, h_bbox decides (every tile whose bbox inputs changed at all re-rolls)")
    ap.add_argument("--plan-only", action="store_true", help="v35: write --tile-plan and stop before any tile runs (nothing under --out)")
    ap.add_argument("--tile-plan-splice", action="store_true", help="v37 (R108-4): per-group hashes in the plan; with --tile-plan-ref a re-rolled tile's groups whose hash equals the reference's keep the reference checkpoint's heights (off = v36)")
    ap.add_argument("--routing", choices=("d8", "dinf"), default="d8", help="v38 (R123-4, tier-3): Stage-D flow through cearoi_erosion_v7; dinf = D-infinity (Tarboton) receivers+accumulation+incision+sediment (less raster-locked drainage); off = d8 == v37 bit-exact")
    ap.add_argument("--erod-bands", nargs="?", const="", default=None, help="v38 (R123-4, tier-4): spatially correlated erodibility bands folded into the native erodibility during growth (K *= exp(kvar*band); band ALONG the domain strike, irregular, seed sha256('erodband2:'+slug)); optional SET 'rel=0.9;along=28;across=4.5;strike=domain|local;sscale=60;bins=12;cmin=0.2' (v39, R123-4 S1: strike=local is a per-pixel strike instead of one domain-averaged strike; off = v37; strike=domain == v38 bit-exact)")
    ap.add_argument("--ftp-guard", action="store_true", help="v40 (F123): with --fit-texture-preserve, leave protected cells, lones (+3 px) and passes untouched and clamp the re-fitted cells to their ceiling (off = v39)")
    ap.add_argument("--fit-texture-preserve", nargs="?", const="", default=None, help="v38 (R123-4, tier-1): post-model, restore the raw high-pass texture at the fitted envelope amplitude on the upland/fjord-upland fitted cells (heights/relief envelope unchanged); optional SET 'env=10;types=1,2' (off = v37; the tile signature is unchanged)")
    ap.add_argument("--lone-core-target", action="store_true", help="v62: fit each lone to the local target at its pre-fit model summit, retaining the existing prominence and shape rules")
    ap.add_argument("--pass-counter-ramp", action="store_true", help="v62: seed the existing grade envelope with the least raise-only monotone profile of a counter-climbing route")
    ap.add_argument("--lone-carve", nargs="+", default=[], help="v63: complete lone ID:ACC_KM2:D_MULT:K_SCALE; full sheet and dependency plan required")
    a = ap.parse_args()
    if a.lone_carve and (a.window or not (a.tile_plan_ref or a.plan_only)):
        ap.error("--lone-carve requires full sheet and --tile-plan-ref or --plan-only")
    if a.lone_core_target and not a.lone_prominence:
        ap.error("--lone-core-target requires --lone-prominence")
    if a.pass_counter_ramp and not a.pass_ramp:
        ap.error("--pass-counter-ramp requires --pass-ramp")
    if a.lone_ceiling_review_exception and not a.lone_cone_local_ceiling:
        ap.error("--lone-ceiling-review-exception requires --lone-cone-local-ceiling")
    if a.lone_roughness_budget and not (a.lone_cone_local_ceiling and a.family_rough):
        ap.error("--lone-roughness-budget requires local cone ceiling and family roughness")
    if a.prefix_steps is not None:
        if a.prefix_steps < 1 or a.prefix_steps > a.max_steps:
            raise SystemExit('REFUSED v53: prefix must be positive and no longer than --max-steps')
        if 0 < a.upland_steps < a.max_steps and a.prefix_steps > a.upland_steps:
            raise SystemExit('REFUSED v53: prefix exceeds the shorter upland tile plan')
        if a.plan_only:
            raise SystemExit('REFUSED v53: prefix cannot be combined with --plan-only')
    pit_points52 = None
    if a.pit_trace_point is not None:
        pit_points52 = []
        for item in a.pit_trace_point:
            try:
                ident, yy, xx = item.split(':')
                if not ident or any(p['id'] == ident for p in pit_points52):
                    raise ValueError('empty or duplicate ID')
                pit_points52.append(dict(id=ident, y=int(yy), x=int(xx)))
            except ValueError as exc:
                raise SystemExit('REFUSED v52: --pit-trace-point requires unique ID:Y:X') from exc
    if a.plan_only and not a.tile_plan:
        raise SystemExit("REFUSED v35: --plan-only needs --tile-plan")
    if a.tile_plan_strict and not a.tile_plan_ref:
        raise SystemExit("REFUSED v35: --tile-plan-strict needs --tile-plan-ref")
    if a.tile_plan_splice and not (a.tile_plan_ref or a.plan_only):
        raise SystemExit("REFUSED v37: --tile-plan-splice needs --tile-plan-ref (or --plan-only with --tile-plan to write a reference plan with group hashes)")
    if a.region_kind_set and not a.region_kinds:
        raise SystemExit("REFUSED v25: --region-kind-set needs --region-kinds <bindings json>")
    if a.region_kinds:
        parse_region_kind_set(a.region_kind_set, REGION_KIND_DISSECTION)     # v25: refuse a bad table before any work
    if a.fjord_detail_set and not a.fjord_detail:
        raise SystemExit("REFUSED v28: --fjord-detail-set needs --fjord-detail")
    fjd_cfg = parse_fjord_detail_set(a.fjord_detail_set) if a.fjord_detail else None     # v28: refuse a bad set before any work
    sc_cfg = parse_small_cell_set(a.small_cell_case) if a.small_cell_case is not None else None     # v31: refuse a bad set before any work
    hh_cfg = parse_hill_headroom_set(a.hill_headroom) if a.hill_headroom is not None else None     # v32: refuse a bad set before any work
    if fjd_cfg is not None and fjd_cfg['t'] > 0 and any(q_.split(':')[0].strip() == '1' for q_ in a.upl_t.split(',') if q_.strip()):
        raise SystemExit("REFUSED v29: the fjord time is given twice (--fjord-detail-set t=... and --upl-t 1:...); use one")
    slug, out = a.slug, Path(a.out)
    # v46: a review-only field is valid only on its exact global source tile.
    # Check before creating scratch or starting terrain work.
    field_table_path = Path(a.field) / f"{slug}_uplift_table.json"
    field_table_guard = json.loads(field_table_path.read_text(encoding="utf-8"))
    if "verified_native_composite_window" in field_table_guard:
        crop = field_table_guard["verified_native_composite_window"]
        reviews = field_table_guard.get("verified_native_windows")
        if (field_table_guard.get("review_only") is not True
                or field_table_guard.get("terrain_complete") is not False
                or "verified_native_window" in field_table_guard
                or not isinstance(crop, dict)
                or not isinstance(reviews, list) or len(reviews) < 2
                or crop.get("valid_only_for_exact_window") is not True
                or a.window is None or list(a.window) != crop.get("window_yxhw")):
            raise SystemExit("REFUSED v51: composite review requires exact registered crop")
        try:
            cy, cx, ch, cw = map(int, crop["window_yxhw"])
            if (ch <= 0 or cw <= 0 or cy < 0 or cx < 0
                    or list(crop["window_yxhw"]) != [cy, cx, ch, cw]):
                raise ValueError("crop dimensions")
            expected_tiles = [dict(group_number=r["group_number"],
                                   tile_id=r["tile_id"],
                                   native_bbox=r["native_bbox"])
                              for r in reviews]
            if crop["source_tiles"] != expected_tiles:
                raise ValueError("source tile registry")
            hashes = {r["field_sha256"] for r in reviews}
            if (len(hashes) != 1 or not next(iter(hashes))
                    or crop["field_sha256"] != next(iter(hashes))
                    or any(r["valid_only_for_exact_window"] is not True for r in reviews)):
                raise ValueError("source field identity")
            coverage = np.zeros((ch, cw), dtype=np.bool_)
            for r in reviews:
                y0, y1, x0, x1 = map(int, r["native_bbox"])
                if (y0 < 0 or x0 < 0 or y1 <= y0 or x1 <= x0
                        or r["window_yxhw"] != [y0, x0, y1-y0, x1-x0]):
                    raise ValueError("tile bounds")
                iy0, iy1 = max(cy, y0), min(cy+ch, y1)
                ix0, ix1 = max(cx, x0), min(cx+cw, x1)
                if iy0 >= iy1 or ix0 >= ix1:
                    raise ValueError("tile misses crop")
                piece = coverage[iy0-cy:iy1-cy, ix0-cx:ix1-cx]
                if np.any(piece):
                    raise ValueError("overlapping source tile ownership")
                piece[:] = True
            if not np.all(coverage):
                raise ValueError("unverified crop gap")
        except (KeyError, TypeError, ValueError) as exc:
            raise SystemExit("REFUSED v51: malformed composite review contract") from exc
        import hashlib as _v51_hashlib
        _v51_digest = _v51_hashlib.sha256()
        with (Path(a.field) / f"{slug}_uplift_field.npz").open("rb") as _v51_stream:
            while _v51_chunk := _v51_stream.read(1 << 20):
                _v51_digest.update(_v51_chunk)
        if _v51_digest.hexdigest() != next(iter(hashes)):
            raise SystemExit("REFUSED v51: composite review field identity changed")
    elif field_table_guard.get("review_only"):
        single = field_table_guard.get("verified_native_window")
        multiple = field_table_guard.get("verified_native_windows")
        if isinstance(single, dict) and multiple is None:
            reviews = [single]
        elif single is None and isinstance(multiple, list) and len(multiple) >= 2:
            reviews = multiple
        else:
            raise SystemExit("REFUSED v47: malformed review-only window registry")
        allowed = [r for r in reviews if isinstance(r, dict)
                   and r.get("valid_only_for_exact_window") is True
                   and a.window is not None and list(a.window) == r.get("window_yxhw")]
        if len(allowed) != 1 or any(not isinstance(r, dict)
                                    or r.get("valid_only_for_exact_window") is not True
                                    for r in reviews):
            raise SystemExit("REFUSED v47: review-only field requires one registered exact global window")
        hashes = {r.get("field_sha256") for r in reviews}
        if len(hashes) != 1 or not next(iter(hashes)):
            raise SystemExit("REFUSED v47: inconsistent review field identity")
        import hashlib as _v47_hashlib
        _v47_digest = _v47_hashlib.sha256()
        with (Path(a.field) / f"{slug}_uplift_field.npz").open("rb") as _v47_stream:
            while _v47_chunk := _v47_stream.read(1 << 20):
                _v47_digest.update(_v47_chunk)
        if _v47_digest.hexdigest() not in hashes:
            raise SystemExit("REFUSED v47: review-only field identity changed")
    elif "verified_native_window" in field_table_guard or "verified_native_windows" in field_table_guard:
        raise SystemExit("REFUSED v47: malformed review-only field marker")
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    work = Path(a.work) if a.work else out.parent / f"_work_{out.name}"
    work.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")
    Hf, Wf = F["u_shape"].shape
    if a.window:
        y0w, x0w, h, w = a.window
        y1w, x1w = min(Hf, y0w + h), min(Wf, x0w + w)
    else:
        y0w, x0w, y1w, x1w = 0, 0, Hf, Wf
    sw = (slice(y0w, y1w), slice(x0w, x1w))
    u = F["u_shape"][sw]; km = F["k_mult"][sw]
    zs = F["z_start"][sw].astype(np.float32); ceil = F["ceiling"][sw].astype(np.float64)
    lcc_aff55 = None  # v55: only actual prepared-start changes affect tile signatures
    rough_budget60 = None  # v60: opt-in reservation for lone roughness
    fam = F["family"][sw]; prot = F["protect"][sw].copy(); outl = F["outlets"][sw].copy()
    source_outlets_before_window_edge = outl.copy() if a.window else None
    accf = F["acc_crit_km2"][sw]; dmf = F["d_mult"][sw]
    upl = F["upl_type"][sw] if "upl_type" in F.files else None                      # v10: Stage C v9 upland regions
    ugrp = F["upl_group"][sw] if upl is not None else None
    umean = F["upl_mean"][sw] if upl is not None else None
    upeak = F["upl_peak"][sw] if upl is not None else None
    ltgt = F["lone_target"][sw] if "lone_target" in F.files else None
    pcol = F["pass_col"][sw] if "pass_col" in F.files else None             # v12: Stage C v10 passes released as plateau cols
    ctrunk = F["canyon_trunk"][sw] if "canyon_trunk" in F.files else None    # v12: Stage C v11 canyon trunks (base level)
    cbase = F["canyon_base"][sw] if "canyon_base" in F.files else None
    chgt = F["canyon_h"][sw] if "canyon_h" in F.files else None
    H, W = u.shape
    if a.window:
        outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
    table = json.loads((Path(a.field) / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
    part = table["inputs"]["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz")
    source_native_on = "source_cls" in F.files
    source_native_report = None
    if source_native_on:
        required_native = (
            "source_reference_m", "source_lake_id", "source_water_body_code",
            "source_water_surface_m", "source_water_bed_m", "source_water_depth_m",
            "source_water_feature_id", "source_selected_water", "source_water_island",
            "source_minimum_land_height_m", "source_support_active",
        )
        missing_native = [key for key in required_native if key not in F.files]
        if missing_native:
            raise SystemExit(f"REFUSED v45: incomplete native source field: {missing_native}")
        cls = F["source_cls"][sw]
        wet_native = F["source_selected_water"][sw]
        island_native = F["source_water_island"][sw]
        lake_native = F["source_lake_id"][sw]
        surface_native = F["source_water_surface_m"][sw]
        bed_native = F["source_water_bed_m"][sw]
        depth_native = F["source_water_depth_m"][sw]
        if a.window:
            # The saved source must contain no island outlet. Only then undo
            # the artificial all-edge outlet rule on protected island cells.
            if np.any(source_outlets_before_window_edge[island_native]):
                raise SystemExit("REFUSED v47: source island already marked as outlet")
            outl[island_native] = False
        if (cls.shape != zs.shape or wet_native.dtype != np.bool_
                or island_native.dtype != np.bool_ or np.any(wet_native & island_native)
                or np.any(~prot[wet_native | island_native])
                or np.any(outl[island_native])
                or np.any(cls[island_native] != 12)
                or np.any(lake_native[island_native] != 0)
                or not np.isfinite(surface_native[wet_native]).all()
                or not np.isfinite(bed_native[wet_native | island_native]).all()
                or not np.isfinite(depth_native[wet_native]).all()
                or np.any(np.abs(surface_native[wet_native] - bed_native[wet_native]
                                  - depth_native[wet_native]) > 1e-6)
                or np.any(np.abs(zs[wet_native].astype(np.float64)
                                  - surface_native[wet_native]) > 1e-4)):
            raise SystemExit("REFUSED v45: native source water/class/protection contract")
        source_native_report = dict(wet_cells=int(wet_native.sum()),
                                    protected_island_cells=int(island_native.sum()),
                                    distinct_lake_ids=int(np.unique(lake_native[wet_native]).size),
                                    exact_reference_in_field=True,
                                    physical_water_in_field=True,
                                    final_fit_complete=False)
    else:
        cls = P["cls"][sw]
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy")[sw].astype(np.float32)
    z_rec = SOURCE.reference_from_field(F, sw, z_rec)
    source_feature_shift = SOURCE.feature_shift_from_field(F, sw)
    source_minimum = SOURCE.minimum_from_field(F, sw)
    # v34: the sheet geometry through the adapter -- `nt` is the adapter from here on (the ten sheets delegate to their
    # NativeTransform with v33's arithmetic; c0 / cy / cx / J / dlat / dlon are its values; Polnaria: the azeq frame)
    nt = SGEO.sheet_geom(slug, Hf, Wf)
    if nt.kind == 'affine':
        c0, cy, cx = nt.c0, nt.cy, nt.cx
        WH, WW = nt.WH, nt.WW
        J = nt.J
        dlat_km, dlon_km = nt.dlat_km, nt.dlon_km
    else:
        c0 = cy = cx = J = dlat_km = dlon_km = WH = WW = None
        print('v34 sheet geometry:', nt.describe(), flush=True)
    step = float(np.mean(nt.mean_step_km()))
    sc_on = False; sc_rep = None; sc_dyx = None; sc_sig_px = None     # v31 (R105, --small-cell-case)
    if sc_cfg is not None:
        sc_dyx = tuple(float(v_) for v_ in nt.mean_step_km())
        sc_on = bool(step < SC_STEP_KM)
        sc_sig_px = (sc_cfg['lo'] / sc_dyx[0], sc_cfg['lo'] / sc_dyx[1])
        sc_rep = dict(enabled=True, active=sc_on, step_km=round(step, 4), step_yx_km=[round(v_, 4) for v_ in sc_dyx], threshold_km=SC_STEP_KM,
                      rule='active iff the sheet mean cell step (the driver step: the mean of the N-S and E-W mean steps) < SC_STEP_KM', set=sc_cfg,
                      lowpass_sigma_px_yx=[round(v_, 3) for v_ in sc_sig_px], hill_kinds=list(SC_HILL_KINDS))
        print('v31 small-cell case:', {k_: v_ for k_, v_ in sc_rep.items() if k_ != 'rule'}, flush=True)
    # v31 part 2 (D31): THE HILL-KIND HEADROOM FLOOR is ONE internal switch with its own settings; today only the small-cell
    # case sets it (R105), but it does not depend on the cell size (Arisca-Ulthwain's UA-4, 2.4 x 1.8 km cells, was flattened
    # by v30 the same way: s 0.0212), so a later switch can set sc_hill_on alone (sc_hcfg then from the SC_* constants)
    sc_hill_on = bool(sc_on and sc_cfg['hill'] != 'off' and hh_cfg is None)     # v32: --hill-headroom supersedes part 2 (the hill kinds)
    if sc_on and sc_cfg['hill'] != 'off' and hh_cfg is not None:
        sc_rep['part2'] = dict(disabled=True, mode_set=sc_cfg['hill'], superseded_by='hill_headroom_v32 (--hill-headroom, R106-1): part 2 acts on the hill kinds only, which v32 fits')
        print('v31 part 2 (hill kinds): DISABLED -- superseded by v32 --hill-headroom', flush=True)
    sc_hcfg = None; sc_hrep = None
    if sc_hill_on:
        _hs = sc_cfg if sc_cfg is not None else dict(margin=SC_MARGIN_M, hill=SC_HILL_MODE, capshare=SC_CAP_SHARE, hlo=SC_HILL_LO_KM, gain=SC_HILL_GAIN)
        sc_hcfg = dict(margin=float(_hs['margin']), hill=_hs['hill'], capshare=float(_hs['capshare']), hlo=float(_hs['hlo']), gain=float(_hs['gain']),
                       kinds=list(SC_HILL_KINDS), dyx=tuple(float(v_) for v_ in nt.mean_step_km()))
    extra = F["lem_extra"][sw] if "lem_extra" in F.files else np.zeros_like(prot)   # Stage C v6: enclosed plain holes (R91)
    dom = ~prot & (u > 0) & (np.isin(cls, DOMAIN_CLS) | extra)
    # ---- v19 (ADQ-112 / R100-4, D23): PASS SADDLES. The held pass complexes inside ranges: the crest held at the record
    # height (+ at most tol toward the flanks), the rest released on a saddle start (erosion only), the polygon capped at
    # the crest + tol; see pass_geometry. Off: nothing here runs and the tile signature is v18's.
    ps_all = None; ps_rows = None; ps_rel = None; ps_crest = None; ps_wapp = None; ps_spur = None; ps_uzone = None; ps_sig = ""
    if a.pass_saddles:
        ps_all = pass_geometry(cls, prot, pcol, z_rec, zs, nt, y0w, x0w)
        ps_rows = [r_ for r_ in ps_all if not r_["skip"]]
        if ps_rows:
            u = np.array(u, np.float32); km = np.array(km, np.float32); dmf = np.array(dmf, np.float32)
            accf = np.array(accf, np.float32); fam = np.array(fam); zs = np.array(zs, np.float32)
            prot = np.array(prot); ceil = np.array(ceil, np.float64); outl = np.array(outl)
            ps_rel = np.zeros((H, W), bool); ps_crest = np.zeros((H, W), bool); ps_wapp = np.ones((H, W)); ps_spur = np.zeros((H, W), bool)
            src_ = dom & (cls == 4)
            if not src_.any():
                src_ = dom.copy()
            _, (ny_, nx_) = ndimage.distance_transform_edt(~src_, return_indices=True)
            relp = np.zeros((H, W), np.float32)
            for wq_, sc_km in ((0.5, 12.0), (0.3, 6.0), (0.2, 3.0)):
                f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_km / step), slug, "lem_v19", "pass_start", int(sc_km), octaves=2)[sw].astype(np.float32)
                relp += wq_ * np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5)
            f_ = NZ.value_noise((Hf, Wf), max(2.0, 6.0 / step), slug, 'lem_v20', 'pass_rim', 6, octaves=2)[sw].astype(np.float64)
            rimu = np.clip(0.5 + 0.25 * (f_ - f_.mean()) / max(float(f_.std()), 1e-9), 0.0, 1.0)   # v20: the rim's seeded 0..1 undulation
            del f_
            for r_ in ps_rows:
                bs_ = r_["bs"]; cx_ = r_["cx"]; cr_ = r_["crest"]; rl_ = cx_ & ~cr_
                z0 = r_["Hc"] - r_["drop"] * _smooth01(r_["q"])
                z0 = z0 + np.minimum(PASS_START_AMP_M, PASS_START_FRAC * r_["drop"]) * _smooth01(r_["q"] / PASS_TAPER_Q) * relp[bs_]
                z0 = np.minimum(z0, r_["Hc"] - PASS_GRADE_MIN * r_["gc"] * 1000.0)
                r_["z0"] = z0; r_["rel"] = rl_
                zsb = zs[bs_]; zsb[rl_] = z0[rl_].astype(np.float32); zsb[cr_] = r_["Hc"][cr_].astype(np.float32)
                ceb = ceil[bs_]; ceb[cx_] = (r_["Hc"] + r_["tol"])[cx_]
                pb_ = prot[bs_]; pb_[rl_] = False; pb_[cr_] = True     # the crest is held (an absorbed pocket's crest cells too)
                ob_ = outl[bs_]; ob_[cx_] = False
                ub_ = u[bs_]; ub_[rl_] = PASS_U
                uy_ = ny_[bs_][rl_]; ux_ = nx_[bs_][rl_]
                for arr_ in (km, dmf, accf, fam):
                    ab_ = arr_[bs_]; ab_[rl_] = arr_[uy_, ux_]
                kb_ = km[bs_]; kb_[rl_] = kb_[rl_] * PASS_APP_K      # v20 (R102-6): the approach drop capped during the model
                ps_rel[bs_] |= rl_; ps_crest[bs_] |= cr_
                wb_ = ps_wapp[bs_]; np.minimum(wb_, r_["w_app"], out=wb_)
                sp_ = r_["spur"] & dom[bs_] & ~ps_spur[bs_] & ~ps_rel[bs_]
                sv_ = r_["spur_floor"]                                    # the divide spur into the flanks: HELD, rising from the crest
                zsb[sp_] = sv_[sp_].astype(np.float32); ceb[sp_] = sv_[sp_]; pb_[sp_] = True
                ps_spur[bs_] |= sp_
                # v20 (R102-6): the held divide along the whole mountain boundary (the rim), out to the foot distance
                rm_ = r_['rim'] & dom[bs_] & ~ps_spur[bs_] & ~ps_rel[bs_] & ~ps_crest[bs_]
                if upl is not None:
                    rm_ &= upl[bs_] == 0
                rv_ = r_['rim_floor'] + PASS_RIM_UND_M * rimu[bs_]
                zsb[rm_] = rv_[rm_].astype(np.float32); ceb[rm_] = rv_[rm_]; pb_[rm_] = True
                ps_spur[bs_] |= rm_
                r_['rim_held_px'] = int(rm_.sum())
            del ny_, nx_, relp, rimu
            dom = (dom | ps_rel) & ~ps_crest & ~ps_spur
            # the approach-side R91 margins: their uplift fades toward the pass DURING the landscape model too (w_app); at full
            # uplift they rose in front of the approaches and dammed them (sediment filled the approaches >300 m, draft test 5)
            mz_ = dom & (cls == 11) & ~ps_rel & (ps_wapp < 0.999) & ((upl == 0) if upl is not None else True)
            u[mz_] = (u[mz_] * np.maximum(ps_wapp[mz_], 1e-3)).astype(np.float32)
            ps_uzone = mz_
            ps_sig = f"|ps20:{PASS_RIM_PX}:{PASS_RIM_UND_M}:{PASS_APP_K}:{PASS_RIM_KM}:{PASS_TOL_FRAC}:{PASS_TOL_MIN_M}:{PASS_CREST_W}:{PASS_GRADE_MIN}:{PASS_START_AMP_M}:{PASS_START_FRAC}:{PASS_U}:{PASS_TAPER_Q}:{PASS_POCKET_MAX}:{PASS_FLANK_KM}:{PASS_SPUR_G}"
        print("v19 pass saddles (ADQ-112):", dict(complexes=len(ps_all), shaped=len(ps_rows), released_px=int(ps_rel.sum()) if ps_rel is not None else 0,
                                                  crest_px=int(ps_crest.sum()) if ps_crest is not None else 0,
                                                  skipped={k_: sum(1 for r_ in ps_all if r_["skip"] == k_) for k_ in sorted({str(r_["skip"]) for r_ in ps_all if r_["skip"]})}), flush=True)
    fam_over = []
    if a.family_carve:
        accf = accf.astype(np.float32).copy(); dmf = dmf.astype(np.float32).copy(); km = km.astype(np.float32).copy()
        for spec in a.family_carve:
            parts = [float(v) for v in spec.split(':')]
            code_, acc_, dm_ = int(parts[0]), parts[1], parts[2]
            kmul_ = parts[3] if len(parts) > 3 else 1.0
            sel_ = dom & (fam == code_) & np.isin(cls, (4, 5))
            accf[sel_] = acc_; dmf[sel_] = dm_; km[sel_] = km[sel_] * kmul_
            fam_over.append(dict(family=code_, acc_crit_km2=acc_, d_mult=dm_, k_scale=kmul_, px=int(sel_.sum())))
        print('family-carve overrides:', fam_over, flush=True)
    lone_carve63 = []
    if a.lone_carve:
        lab63, n63 = ndimage.label(cls == 5, np.ones((3, 3), bool))
        accf = accf.astype(np.float32).copy(); dmf = dmf.astype(np.float32).copy(); km = km.astype(np.float32).copy()
        seen63 = set()
        for spec63 in a.lone_carve:
            parts63 = spec63.split(':')
            if len(parts63) != 4:
                raise SystemExit('REFUSED v63: expected ID:ACC_KM2:D_MULT:K_SCALE')
            ident63 = int(parts63[0]); acc63, dm63, k63 = map(float, parts63[1:])
            if ident63 in seen63 or not 1 <= ident63 <= n63 or not all(np.isfinite(v) and v > 0 for v in (acc63, dm63, k63)):
                raise SystemExit('REFUSED v63: duplicate/missing lone or invalid carving operands')
            seen63.add(ident63)
            mask63 = (lab63 == ident63) & dom & ~prot
            if not mask63.any():
                raise SystemExit('REFUSED v63: selected lone has no eligible cells')
            yy63, xx63 = np.nonzero(lab63 == ident63)
            row63 = dict(lone=ident63, complete_cells=int(len(yy63)), eligible_cells=int(mask63.sum()),
                         bbox=[int(yy63.min()),int(xx63.min()),int(yy63.max()+1),int(xx63.max()+1)],
                         acc_km2=acc63, d_mult=dm63, k_scale=k63,
                         before={k:[float(v[mask63].min()),float(v[mask63].max())] for k,v in (('accf',accf),('dmf',dmf),('km',km))})
            accf[mask63] = acc63; dmf[mask63] = dm63; km[mask63] *= k63
            lone_carve63.append(row63)
        del mask63, yy63, xx63
    # ---- v12: TRANSIENT UPLANDS (R94/R95/R98: raise the surface, then carve into it) ------------------------------------
    upl_tr = None; tr_report = None; zs_fit = None; lab_l0 = None; plateau_lones = None; canyon_rep = None
    rk_q0 = None; rk_T = None; rk_cells = None; rk_nd = None; rk_aff = None; rk_sig = ''   # v25 (--region-kinds)
    rk_rep = dict(enabled=True, applied=False) if a.region_kinds else None
    rk_mt = None; rk_pre2 = None; bgp_l = None   # v26: v24's type-2 pre-raise, kept for the lones' plateau background
    phc_hills = None; phc_rep = None    # v16 (D27): the plateau hills whose ceiling was lifted
    phc_bgp = None; phc_efs = None      # v18 (D27): the per-cell base of the plateau hills (raise level + plateau fit change)
    fjd_aff = None; fjd_sig = ''; fjd_dw = None     # v28 (--fjord-detail): the changed cells, the tile signature suffix, the distance to water
    fjd_lm1 = None; fjd_t_prev = None               # v29: the plateau stamps on a fjord cell's clock; the type clock t replaced
    fjd_rep = dict(enabled=True, applied=False, set=fjd_cfg) if fjd_cfg is not None else None
    trace58_c5 = (cls == 5) if a.lone_stage_trace else None
    trace58_stages = {'initial_start': zs[trace58_c5].copy()} if a.lone_stage_trace else None
    if upl is not None and a.upland_mode == 'transient':
        u = np.array(u, np.float32); km = np.array(km, np.float32); dmf = np.array(dmf, np.float32)
        UM = dom & (upl > 0)
        upl_tr = UM
        if UM.any():
            T_run = a.max_steps * a.dt / 1e6
            zs0 = zs.copy(); zs_fit = zs0             # the fit scales about the RECORD start (the raise is part of the landscape)
            sg_ = max(1.0, UPL_BG_KM / step)
            den_ = ndimage.gaussian_filter(UM.astype(np.float32), sg_)
            ubar = ndimage.gaussian_filter(np.where(UM, u, 0.0).astype(np.float32), sg_) / np.maximum(den_, 1e-6)
            shape_ = u / np.maximum(ubar, 1e-6)
            pre = zs.copy()
            T_my = dict(UPL_T_MYR)
            for kv_ in [q_ for q_ in a.upl_t.split(',') if q_]:
                k_, v_ = kv_.split(':'); T_my[int(k_)] = float(v_)
            if fjd_cfg is not None and fjd_cfg['t'] > 0:
                fjd_t_prev = T_my.get(1)
                T_my[1] = float(fjd_cfg['t'])       # v29: the fjord dissection time from the set (the base signature keeps --upl-t)
            if a.region_kinds:
                # v25 (R104-3, ADQ-131 a): the bound regions' pre-raise q0 and run time T by region kind (per cell)
                rk_q0, rk_T, rk_cells, rk_nd, rk_aff, rk_sig, rk_rep = region_kinds_setup(a, slug, table, ugrp, upl, UM, T_my, T_run, step, y0w, x0w)
            m1 = UM & (upl == 1)
            if m1.any():
                # fjord plateau: a steep rise from the nearest water (fjords, sea, lakes) and a gentle regional dome, with
                # seeded undulation on the full sheet grid (window runs see the same noise) and the drawn stamps as massifs
                wat_ = np.isin(cls, (0, 1, 2))
                _, (wy_, wx_) = ndimage.distance_transform_edt(~wat_, return_indices=True)
                g_r = nt.geom_rows(np.arange(H) + y0w, x0w + W / 2.0, np.arange(x0w, x0w + W, dtype=np.float64))   # v34: (H, 1); azeq (H, W)
                sy_ = np.hypot(np.asarray(g_r['gyy'], np.float64), np.asarray(g_r['gxy'], np.float64))
                sx_ = np.hypot(np.asarray(g_r['gyx'], np.float64), np.asarray(g_r['gxx'], np.float64))
                Yr = np.arange(H)[:, None]
                dw_ = np.hypot((Yr - wy_) * sy_, (np.arange(W)[None, :] - wx_) * sx_)
                del wy_, wx_
                nzs_ = []
                for sc_km, amp in FJ_NOISE:
                    f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_km / step), slug, 'lem_v12', 'fjord_plateau', int(sc_km), octaves=3)[sw].astype(np.float32)
                    nzs_.append(amp * np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5))
                wbig_ = FJ_WARP_BIG if not a.fj_warp else tuple(float(v_) for v_ in a.fj_warp.split(':'))
                if wbig_[1] > 0:
                    fb_ = NZ.value_noise((Hf, Wf), max(2.0, wbig_[0] / step), slug, 'lem_v12', 'fjord_plateau_big', int(wbig_[0]), octaves=2)[sw].astype(np.float32)
                    nzs_[0] = nzs_[0] + wbig_[1] * np.clip((fb_ - fb_.mean()) / max(float(fb_.std()), 1e-9), -2.5, 2.5)
                    del fb_
                dw_ = dw_ * np.maximum(1.0 + nzs_[0], 0.2)     # the warps bend the distance (a monotone-safe undulation)
                rr_ = (1 - FJ_BETA) * (1 - np.exp(-dw_ / FJ_R_FAST_KM)) + FJ_BETA * (1 - np.exp(-dw_ / FJ_R_SLOW_KM))
                nz_ = nzs_[1]
                st_ = ndimage.gaussian_filter(np.isin(cls, (5, 6)).astype(np.float32), max(1.0, 15.0 / step))
                st_ = st_ / max(float(st_.max()), 1e-6)
                q1 = np.clip(UPL_Q0[1] * rr_ * (1.0 + nz_) + 0.05 * st_, 0.0, 1.0)
                pre[m1] = zs[m1] + np.maximum(upeak[m1] - zs[m1], 0.0) * q1[m1]
                del dw_, rr_, nz_, st_, q1
            for tcode in (2,):
                mt = UM & (upl == tcode)
                if mt.any():
                    # a light seeded undulation (12 km, 4 km) so the carved channels wander (on the smooth ramp they ran as
                    # parallel straight scratches, prototype pet4)
                    un_ = np.zeros((H, W), np.float32)
                    for sc_km, amp in ((12.0, 0.06), (4.0, 0.03)):
                        f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_km / step), slug, 'lem_v12', 'upland_rough', int(sc_km), octaves=2)[sw].astype(np.float32)
                        un_ += amp * np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5)
                    q0_ = UPL_Q0[tcode] if rk_q0 is None else rk_q0[mt]     # v25: the bound regions' pre-raise fraction by kind
                    pre[mt] = zs[mt] + np.maximum(upeak[mt] - zs[mt], 0.0) * np.clip(q0_ + UPL_QA * (shape_[mt] - 1.0) + un_[mt], 0.0, 1.0)
                    del q0_
                    if rk_aff is not None:     # v26: v24's pre-raise (UPL_Q0), for the lones' plateau background only
                        rk_mt = mt.copy()
                        rk_pre2 = zs[mt] + np.maximum(upeak[mt] - zs[mt], 0.0) * np.clip(UPL_Q0[tcode] + UPL_QA * (shape_[mt] - 1.0) + un_[mt], 0.0, 1.0)
                    del un_
            mi = UM & (upl == 3)
            if mi.any():
                gi = ugrp[mi]; ui = u[mi]
                gmax = np.zeros(int(gi.max()) + 1, np.float32); np.maximum.at(gmax, gi, ui)
                pre[mi] = zs[mi] + np.maximum(SOURCE.island_pre_target(upeak[mi], UPL_ISL_PRE, None if source_feature_shift is None else source_feature_shift[mi]) - zs[mi], 0.0) * (ui / np.maximum(gmax[gi], 1e-6))
            n_pcol = 0
            if pcol is not None:
                pc_ = UM & pcol
                pre[pc_] = zs[pc_] + (pre[pc_] - zs[pc_]) * PASS_COL_FRAC
                n_pcol = int(pc_.sum())
            zs_l26 = None
            if rk_pre2 is not None:
                pre_d = pre.copy(); pre_d[rk_mt] = rk_pre2
                if pcol is not None:
                    pc2_ = rk_mt & pcol
                    pre_d[pc2_] = zs[pc2_] + (pre_d[pc2_] - zs[pc2_]) * PASS_COL_FRAC
                zs_l26 = np.where(UM, np.maximum(zs, pre_d), zs).astype(np.float32)     # v26: v24's start
                del pre_d, rk_pre2
                rk_pre2 = None
            zs = np.where(UM, np.maximum(zs, pre), zs).astype(np.float32)
            if a.lone_stage_trace:
                trace58_stages["after_upland_raise"] = zs[trace58_c5].copy()
            # lones touching an upland stand on the plateau: the start under the stamp is at least the local plateau
            lab_l0, n_l0 = ndimage.label(cls == 5, np.ones((3, 3), bool))
            lone_up = 0; lm = np.zeros((H, W), bool); plateau_lones = None
            sl_ = max(1.0, LONE_BG_KM / step)
            num_ = ndimage.gaussian_filter(np.where(UM, zs, 0.0).astype(np.float32), sl_)
            dd_ = ndimage.gaussian_filter(UM.astype(np.float32), sl_)
            bgp = np.where(dd_ > 1e-3, num_ / np.maximum(dd_, 1e-3), zs)
            del num_, dd_
            bgp_l = bgp
            if zs_l26 is not None:     # v26: the lones stand on v24's plateau background (the type-2 pre-raise at UPL_Q0)
                num_ = ndimage.gaussian_filter(np.where(UM, zs_l26, 0.0).astype(np.float32), sl_)
                dd_ = ndimage.gaussian_filter(UM.astype(np.float32), sl_)
                bgp_l = np.where(dd_ > 1e-3, num_ / np.maximum(dd_, 1e-3), zs_l26)
                del num_, dd_, zs_l26
            if n_l0 and a.lone_roughness_budget:
                rough_budget60 = np.zeros((H, W), np.float32)
                eligible60 = dom & (cls == 5) & ~prot & ~((upl > 0) if upl is not None else False)
                if ps_rel is not None:
                    eligible60 &= ~ps_rel
                for code60, spec60 in (FAM_ROUGH if a.family_rough_v == 1 else FAM_ROUGH2).items():
                    rough_budget60[eligible60 & (fam == code60)] = np.float32(2.5 * spec60[0])
            if n_l0:
                touch = np.zeros(n_l0 + 1, bool)
                near_up = ndimage.binary_dilation(UM, np.ones((3, 3), bool), 3)
                touch[np.unique(lab_l0[near_up & (lab_l0 > 0)])] = True
                touch[0] = False
                lm = touch[lab_l0] & dom
                if lm.any():
                    local_limit60 = (np.where(np.isfinite(ceil), ceil, np.inf) - 1.0
                                     - (rough_budget60 if rough_budget60 is not None else 0.0))
                    zs = np.where(lm, np.maximum(zs, np.minimum(bgp_l, local_limit60)), zs).astype(np.float32)   # v26: bgp_l
                    # the lone stands on the plateau as its RECORD cone, from the plateau up to its target summit
                    for li_, sll_ in enumerate(ndimage.find_objects(lab_l0), 1):
                        if sll_ is None or not touch[li_]:
                            continue
                        mm_ = (lab_l0[sll_] == li_) & dom[sll_]
                        if mm_.sum() < 3:
                            continue
                        edge_ = mm_ & ~ndimage.binary_erosion(mm_)
                        zr_ = z_rec[sll_].astype(np.float64)
                        rb_ = float(np.median(zr_[edge_])) if edge_.any() else float(zr_[mm_].min()); rt_ = float(zr_[mm_].max())
                        tg_ = float((ltgt[sll_][mm_].max() if ltgt is not None else rt_))
                        shp_ = np.clip((zr_ - rb_) / max(rt_ - rb_, 1.0), 0.0, 1.0)
                        bg_ = bgp_l[sll_].astype(np.float64)     # v26: v24's background
                        cone_ = bg_ + shp_ * np.maximum(tg_ - 1.0 - bg_, 0.0)
                        zsub_ = zs[sll_]
                        if a.lone_cone_local_ceiling:  # v55: R135 is local; no global target may override a local ceiling
                            c55_ = np.asarray(ceil[sll_], np.float64)
                            reserve60_ = rough_budget60[sll_] if rough_budget60 is not None else 0.0
                            bounded55_ = np.minimum(cone_, np.where(np.isfinite(c55_), c55_ - 1.0 - reserve60_, np.inf))
                            changed55_ = mm_ & (np.maximum(zsub_, cone_) > np.maximum(zsub_, bounded55_))
                            if changed55_.any():
                                if lcc_aff55 is None:
                                    lcc_aff55 = np.zeros((H, W), bool)
                                lcc_aff55[sll_] |= changed55_
                            cone_ = bounded55_
                        zsub_[mm_] = np.maximum(zsub_[mm_], cone_[mm_]).astype(np.float32)
                    plateau_lones = touch.copy()
                    lone_up = int(touch.sum())
            if a.lone_stage_trace:
                trace58_stages["after_bounded_cone"] = zs[trace58_c5].copy()
            # plateau HILLS: hill stamps touching an upland stand on the plateau with their authored relief and share
            # its clock (outside the upland mask they grew on the fast clock and were then fitted back to their record
            # heights: kilometre-deep pits in the plateau, prototype pf2)
            lab_h0, n_h0 = ndimage.label(cls == 6, np.ones((3, 3), bool))
            n_hup = 0
            if n_h0:
                near_h = ndimage.binary_dilation(UM, np.ones((3, 3), bool), 3)
                th_ = np.zeros(n_h0 + 1, bool); th_[np.unique(lab_h0[near_h & (lab_h0 > 0)])] = True; th_[0] = False
                hm_ = th_[lab_h0] & dom & ~UM
                if hm_.any():
                    hb_ = np.asarray(ndimage.minimum(z_rec, lab_h0, np.arange(n_h0 + 1)), np.float32)
                    zs_before_ = zs.copy() if a.plateau_hill_ceiling else None
                    zs = np.where(hm_, np.maximum(zs, bgp + np.maximum(z_rec - hb_[lab_h0], 0.0)), zs).astype(np.float32)
                    if rk_aff is not None:     # v26: a plateau hill whose background the region kinds changed
                        rk_aff[hm_] |= bgp[hm_] != bgp_l[hm_]
                    if a.plateau_hill_ceiling:
                        # v16 (D27): the R19 cap (record + 100 m) rises with the start, by the same amount; the plateau hills
                        # keep their authored headroom above their raised start instead of being clamped onto the old cap
                        phc_lift_ = np.where(hm_ & np.isfinite(ceil), np.maximum(zs.astype(np.float64) - zs_before_.astype(np.float64), 0.0), 0.0)
                        ceil = ceil + phc_lift_
                        phc_hills = hm_.copy()
                        phc_bgp = np.asarray(bgp, np.float64).copy()      # v18: the per-cell plateau level under the raise
                        phc_rep = dict(px=int(hm_.sum()), components=int(th_.sum()),
                                       lift_m=dict(p50=round(float(np.median(phc_lift_[hm_])), 1), p90=round(float(np.percentile(phc_lift_[hm_], 90)), 1), max=round(float(phc_lift_[hm_].max()), 1)))
                        del phc_lift_
                    del zs_before_
                    lm = lm | hm_
                    n_hup = int(th_.sum())
                del near_h
            ft = np.ones((H, W), np.float32)
            for tcode, Tm in T_my.items():
                ft[UM & (upl == tcode)] = Tm / T_run
            if rk_T is not None:
                ft[rk_cells] = rk_T[rk_cells].astype(np.float64) / T_run     # v25: the bound regions' run time by kind (per cell)
                rk_q0 = None; rk_T = None
            if lm.any():
                # lones on a plateau run on the plateau's clock (the nearest upland cell's time), so their footprint
                # erodes with its surroundings: no moat ring at the stamp edge
                _, (ny_, nx_) = ndimage.distance_transform_edt(~UM, return_indices=True)
                ft[lm] = ft[ny_[lm], nx_[lm]]
                if fjd_cfg is not None and fjd_cfg['t'] > 0:
                    fjd_lm1 = np.zeros((H, W), bool); fjd_lm1[lm] = upl[ny_[lm], nx_[lm]] == 1     # v29: on a fjord cell's clock
                lone_lm = lm & (cls == 5)
                ft[lone_lm] = np.maximum(ft[lone_lm], LONE_T_MIN_MYR / T_run)
                if rk_aff is not None:     # v25: a plateau stamp on the clock of a non-default region-kind cell
                    hl26_ = lm & ~lone_lm     # v26: only the plateau hills take a non-default clock (the lones keep the type clock)
                    rk_aff[hl26_] |= rk_nd[ny_[hl26_], nx_[hl26_]]
                    del hl26_
                    # v26: a lone whose nearest upland cell is a non-default region cell keeps the TYPE clock (v24's value)
                    sel26_ = rk_nd[ny_[lone_lm], nx_[lone_lm]]
                    fl26_ = ft[lone_lm]
                    fl26_[sel26_] = np.maximum(np.float32(T_my[2] / T_run), np.float32(LONE_T_MIN_MYR / T_run))
                    ft[lone_lm] = fl26_
                    l26_ = np.zeros((H, W), bool); l26_[lone_lm] = sel26_
                    dbg_ = (bgp_l - bgp)[l26_] if l26_.any() else np.zeros(1)
                    rk_rep['lones_v26'] = dict(px=int(l26_.sum()), components=int(np.unique(lab_l0[l26_]).size) if l26_.any() else 0, T_myr=T_my[2],
                                               time_factor=round(float(np.float32(T_my[2] / T_run)), 5), q0_background=UPL_Q0[2],
                                               background_v24_minus_v25_m_p10_p50_p90=[round(float(np.percentile(dbg_, q_)), 1) for q_ in (10, 50, 90)])
                    print('v26 lones on the type clock:', rk_rep['lones_v26'], flush=True)
                    del sel26_, fl26_, l26_, dbg_
                del ny_, nx_
                UL = UM | lm
            else:
                UL = UM
            km = np.where(UL, km * ft, km).astype(np.float32)
            dmf = np.where(UL, dmf * ft, dmf).astype(np.float32)
            u = np.where(UL, u * UPL_U_FRAC * ft, u).astype(np.float32)
            upl_tr = UL
            if fjd_cfg is not None:
                # ---- v28 (R104-8, --fjord-detail): MULTIPLE LEVELS OF DETAIL in the R94 fjord upland, through the landscape
                # model (not noise laid on the final surface). The pre-carve plateau above is v27's; on its type-1 domain cells:
                # (a) a seeded START RELIEF at nested scales (FJD_REL: scale km, fraction of the local pre-raise zs - record
                #     start), so the plateau the network carves is not level between the valleys (D25's smooth remnants);
                # (b) LITHOLOGIC ERODIBILITY variation K x exp(kvar n), n nested at FJD_KSC km (family roughness v2's mechanism):
                #     resistant and weak ground at several scales, so the carve leaves a hierarchy of ridges and basins;
                # (c) optionally a lower channel-initiation area (acc km2, beyond accd km of the water);
                # (d) the fjord time stays --upl-t 1:NN. The noise is a km-isotropic lattice on the sheet's fjord-row mean steps,
                # so the native ~2:1 cells do not stretch it N-S. The R94 fit below (the group means per axis band, FJ_E_COMP,
                # the knee) is v27's, unchanged.
                mfd = UM & (upl == 1)
                if ps_rel is not None:
                    mfd &= ~ps_rel & ~ps_crest & ~ps_spur
                if mfd.any():
                    nr28 = (F["upl_type"] == 1).sum(axis=1).astype(np.float64)     # the sheet's fjord rows (window-independent)
                    rr28 = np.nonzero(nr28 > 0)[0]
                    g28 = nt.geom_rows(rr28.astype(np.float64), Wf / 2.0, np.arange(Wf, dtype=np.float64))   # v34: (n, 1); azeq (n, Wf)
                    sy28 = np.hypot(np.asarray(g28['gyy'], np.float64), np.asarray(g28['gxy'], np.float64))
                    sx28 = np.hypot(np.asarray(g28['gyx'], np.float64), np.asarray(g28['gxx'], np.float64))
                    if sy28.shape[1] == 1:     # the ten sheets: v33's rows weighted by their fjord cells
                        sy_ref = float(np.average(sy28[:, 0], weights=nr28[rr28])); sx_ref = float(np.average(sx28[:, 0], weights=nr28[rr28]))
                    else:                      # azeq: the mean over the fjord cells themselves
                        wf28 = F["upl_type"][rr28] == 1
                        sy_ref = float(sy28[wf28].mean()); sx_ref = float(sx28[wf28].mean())
                        del wf28
                    del nr28, rr28, g28, sy28, sx28
                    raise28 = np.maximum(zs.astype(np.float64) - zs0.astype(np.float64), 0.0)
                    rel28 = np.zeros((H, W), np.float64)
                    for sc_km, fr_ in fjd_cfg['rel']:
                        if fr_ > 0:
                            rel28 += fr_ * fjd_noise(slug, 'fjord_rel', sc_km, Hf, Wf, y0w, x0w, mfd, sy_ref, sx_ref)
                    zs_old28 = zs.astype(np.float64)
                    zs = np.where(mfd, np.maximum(zs_old28 + raise28 * rel28, zs0.astype(np.float64)), zs).astype(np.float32)
                    dz28 = zs.astype(np.float64) - zs_old28
                    kmul28 = np.ones((H, W), np.float64)
                    if fjd_cfg['kvar'] > 0 and fjd_cfg['ksc']:
                        nk28 = np.zeros((H, W), np.float64); wk28 = 0.0
                        for i_k, sc_k in enumerate(fjd_cfg['ksc']):
                            nk28 += (0.5 ** i_k) * fjd_noise(slug, 'fjord_k', sc_k, Hf, Wf, y0w, x0w, mfd, sy_ref, sx_ref)
                            wk28 += 0.25 ** i_k
                        nk28 = np.clip(nk28 / np.sqrt(wk28), -2.5, 2.5)
                        kmul28 = np.where(mfd, np.exp(fjd_cfg['kvar'] * nk28), 1.0)
                        km = (km * kmul28).astype(np.float32)
                        del nk28
                    wat28 = np.isin(cls, (0, 1, 2))
                    _, (wy28, wx28) = ndimage.distance_transform_edt(~wat28, return_indices=True)
                    gw28 = nt.geom_rows(np.arange(H) + y0w, x0w + W / 2.0, np.arange(x0w, x0w + W, dtype=np.float64))   # v34: (H, 1); azeq (H, W)
                    syw28 = np.hypot(np.asarray(gw28['gyy'], np.float64), np.asarray(gw28['gxy'], np.float64))
                    sxw28 = np.hypot(np.asarray(gw28['gyx'], np.float64), np.asarray(gw28['gxx'], np.float64))
                    fjd_dw = np.hypot((np.arange(H)[:, None] - wy28) * syw28, (np.arange(W)[None, :] - wx28) * sxw28).astype(np.float32)
                    del wat28, wy28, wx28, gw28, syw28, sxw28
                    acc28 = dict(km2=fjd_cfg['acc'], beyond_km=fjd_cfg['accd'], px=0, before_p50=None)
                    if fjd_cfg['acc'] > 0:
                        sa28 = mfd & (fjd_dw > fjd_cfg['accd'])
                        accf = np.array(accf, np.float32)
                        if sa28.any():
                            acc28['before_p50'] = round(float(np.median(accf[sa28])), 3)
                        accf[sa28] = np.float32(fjd_cfg['acc'])
                        acc28['px'] = int(sa28.sum())
                        del sa28
                    u_run28 = [round(float(np.percentile(u[mfd], q_)) * a.u0 * a.max_steps * a.dt, 1) for q_ in (10, 50, 90)]   # m over the run (v27)
                    if fjd_cfg['ufrac'] != 1.0:
                        # (e) the fjord cells' run uplift x ufrac: v27's transient uplift (u x UPL_U_FRAC x the clock) raises the
                        # uncarved remnants +500..1,200 m over the pre-raise (already 0.95 of the way to upl_peak), so the fit's
                        # knee under upl_peak crushes them onto a smooth cap (the D28 mechanism on the fjord upland, D25)
                        u = np.where(mfd, u * np.float32(fjd_cfg['ufrac']), u).astype(np.float32)
                    fjd_aff = mfd.copy()
                    t29 = None
                    if fjd_cfg['t'] > 0:
                        fjd_aff |= UM & (upl == 1)          # v29: every type-1 domain cell's clock changes (pass cells included)
                        if fjd_lm1 is not None:
                            fjd_aff |= fjd_lm1
                        t29 = dict(t_myr=fjd_cfg['t'], type_clock_replaced_myr=fjd_t_prev, type1_px=int((UM & (upl == 1)).sum()),
                                   plateau_stamps_on_fjord_clock_px=int(fjd_lm1.sum()) if fjd_lm1 is not None else 0, affected_px=int(fjd_aff.sum()))
                    fjd_sig = '|fd29:' + json.dumps({k_: v_ for k_, v_ in fjd_cfg.items() if k_ not in ('peakfit', 'peakk')}, sort_keys=True)   # the model's inputs only, t included (v29; the peak fit is post-model)

                    def _p28(v_):
                        return [round(float(np.percentile(v_, q_)), 3) for q_ in (10, 50, 90)] if v_.size else None
                    fjd_rep = dict(enabled=True, applied=True, set=fjd_cfg, px=int(mfd.sum()), ref_steps_km=[round(sy_ref, 4), round(sx_ref, 4)],
                                   raise_m_p10_p50_p90=_p28(raise28[mfd]), start_relief_m_p10_p50_p90=_p28(dz28[mfd]),
                                   start_relief_abs_m_p50_p90_max=[round(float(np.median(np.abs(dz28[mfd]))), 1), round(float(np.percentile(np.abs(dz28[mfd]), 90)), 1), round(float(np.abs(dz28[mfd]).max()), 1)],
                                   k_mult_p10_p50_p90=_p28(kmul28[mfd]), channel_initiation=acc28,
                                   run_uplift=dict(ufrac=fjd_cfg['ufrac'], v27_run_uplift_m_p10_p50_p90=u_run28), fjord_time_v29=t29, signature=fjd_sig)
                    print('v28 fjord detail (R104-8):', {k_: v_ for k_, v_ in fjd_rep.items() if k_ not in ('set', 'signature')}, flush=True)
                    del raise28, rel28, dz28, zs_old28, kmul28
            ceil = np.where(UM & np.isfinite(ceil), np.maximum(ceil, zs + 1.0), ceil)
            tr_report = dict(mode='transient', T_myr=T_my, T_run_myr=T_run, fjord_ramp_km=[FJ_R_FAST_KM, FJ_R_SLOW_KM, FJ_BETA], fjord_noise=FJ_NOISE, u_frac=UPL_U_FRAC, q0=UPL_Q0, qa=UPL_QA, island_pre=UPL_ISL_PRE,
                             lones_on_plateau=lone_up, hills_on_plateau=n_hup, pass_col_px=n_pcol, pass_col_frac=PASS_COL_FRAC)
            for tcode, tname in ((1, 'fjord'), (2, 'lone_cluster'), (3, 'island')):
                mt = UM & (upl == tcode)
                if mt.any():
                    tr_report[tname] = dict(px=int(mt.sum()), record_mean=round(float(zs0[mt].mean()), 1), precarve_mean=round(float(zs[mt].mean()), 1),
                                            target_mean=round(float(umean[mt].mean()), 1), precarve_p99=round(float(np.percentile(zs[mt], 99)), 1),
                                            target_peak_p99=round(float(np.percentile(upeak[mt], 99)), 1), time_factor=round(T_my[tcode] / T_run, 5))
            print('v12 transient uplands:', tr_report, flush=True)
            del den_, ubar, shape_, pre, ft
    if a.lone_stage_trace:
        trace58_stages["before_roughness"] = zs[trace58_c5].copy()
    # v12: FAMILY ROUGHNESS for the families without a directional fabric (the dissected ranges combed into straight D8
    # scratches on their smooth start, ET-R07): seeded 3-12 km start relief and uplift variation, full-sheet noise
    fam_rough_rep = {}
    budget_limited60 = 0
    if a.family_rough:
        zs = np.array(zs, np.float32); u = np.array(u, np.float32)
        nzr = None
        nzk = None
        for fcode, spec_fr in (FAM_ROUGH if a.family_rough_v == 1 else FAM_ROUGH2).items():
            amp_m, uvar = spec_fr[0], spec_fr[1]; kvar = spec_fr[2] if len(spec_fr) > 2 else 0.0
            mf = dom & (fam == fcode) & ~((upl > 0) if upl is not None else False)
            if ps_rel is not None:
                mf = mf & ~ps_rel          # v19: the released pass cells keep their own seeded saddle start
            if not mf.any():
                continue
            if nzr is None:
                nzr = []
                for sc_km in (12.0, 6.0, 3.0):
                    f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_km / step), slug, 'lem_v12', 'family_rough', int(sc_km), octaves=2)[sw].astype(np.float32)
                    nzr.append(np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5))
            rel_ = 0.5 * nzr[0] + 0.3 * nzr[1] + 0.2 * nzr[2]
            if a.lone_roughness_budget:
                delta60 = amp_m * rel_[mf]
                c60 = (cls[mf] == 5) & ~prot[mf] & np.isfinite(ceil[mf])
                if c60.any():
                    cap60 = np.maximum(ceil[mf][c60] - 1.0 - zs[mf][c60], 0.0)
                    before60 = delta60[c60].copy()
                    delta60[c60] = np.minimum(delta60[c60], cap60)
                    budget_limited60 += int((before60 > delta60[c60] + 1e-3).sum())
                zs[mf] = zs[mf] + delta60
            else:
                zs[mf] = zs[mf] + amp_m * rel_[mf]
            if uvar > 0:
                u[mf] = u[mf] * np.clip(1.0 + uvar * nzr[0][mf], 0.3, 2.0)
            if kvar > 0:          # v13: lithologic variation of erodibility (16/8/4 km)
                if nzk is None:
                    nzk = np.zeros((H, W), np.float32); wk_ = 0.0
                    for i_k, sc_k in enumerate((16.0, 8.0, 4.0)):
                        f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_k / step), slug, 'lem_v13', 'family_k', int(sc_k), octaves=2)[sw].astype(np.float32)
                        nzk += (0.5 ** i_k) * (f_ - f_.mean()) / max(float(f_.std()), 1e-9); wk_ += 0.25 ** i_k
                    nzk = np.clip(nzk / np.sqrt(wk_), -2.5, 2.5)
                km = np.array(km, np.float32)
                km[mf] = km[mf] * np.exp(kvar * nzk[mf])
            fam_rough_rep[int(fcode)] = dict(px=int(mf.sum()), start_amp_m=amp_m, uplift_var=uvar, k_var=kvar, version=a.family_rough_v)
        del nzr
        print('v12 family roughness:', fam_rough_rep, flush=True)
        if a.lone_roughness_budget:
            print("v60 lone roughness height budget: " + json.dumps(dict(
                reserved_cells=int((rough_budget60 > 0).sum()) if rough_budget60 is not None else 0,
                positive_relief_limited_cells=budget_limited60), sort_keys=True), flush=True)
    # ---- v21 (D28, --upland-u-headroom): the type-2 uplands' RUN UPLIFT scaled by their headroom. The lone-cluster / bound
    # region cells are pre-raised toward upl_peak and then uplifted at u x UPL_U_FRAC over their clock (25 Myr), which adds
    # several hundred metres whatever the headroom (ET's regions want +110-220 m); the mean fit then brings the surface down
    # and the knee pins its tail under the thin peak margin (D28). The uplift x clip((upl_peak - record) / UPL_U_HREF,
    # UPL_U_MIN, 1): the big uplands (>= UPL_U_HREF of headroom) keep theirs; the pass frame keeps its own.
    lcc_rep55 = None
    if a.lone_cone_local_ceiling:
        c55_mask = (cls == 5) & dom & ~prot & np.isfinite(ceil)
        c55_excess = zs[c55_mask].astype(np.float64) - ceil[c55_mask]
        n55_bad = int((c55_excess > 1e-3).sum())  # float32 height/ceiling working precision: 1 mm
        review59 = None
        if a.lone_ceiling_review_exception is not None:
            parts59 = a.lone_ceiling_review_exception.split(":")
            if len(parts59) != 2:
                raise SystemExit("REFUSED v59: review exception needs COUNT:MAX_M")
            try:
                review59 = (int(parts59[0]), float(parts59[1]))
            except ValueError:
                raise SystemExit("REFUSED v59: review exception numbers invalid")
            if review59[0] <= 0 or not np.isfinite(review59[1]) or review59[1] <= 0:
                raise SystemExit("REFUSED v59: review exception bounds invalid")
        if n55_bad:
            if a.lone_ceiling_trace:
                bad57 = np.zeros((H, W), bool)
                bad57[c55_mask] = c55_excess > 1e-3
                by57, ncomp57 = ndimage.label(cls == 5, np.ones((3, 3), bool))
                ids57 = np.unique(by57[bad57])
                boxes57 = ndimage.find_objects(by57)
                excess57 = zs[bad57].astype(np.float64) - ceil[bad57]
                ys57, xs57 = np.nonzero(bad57)
                order57 = np.argsort(excess57)[::-1][:12]
                samples57 = [dict(y=int(ys57[k] + y0w), x=int(xs57[k] + x0w),
                                  excess_m=round(float(excess57[k]), 4),
                                  component=int(by57[ys57[k], xs57[k]]),
                                  family=int(fam[ys57[k], xs57[k]])) for k in order57]
                rows57 = []
                for ident57 in ids57:
                    sl57 = boxes57[int(ident57) - 1]
                    lm57 = by57[sl57] == ident57
                    local_bad57 = bad57[sl57] & lm57
                    def crest57(surface57):
                        cy57, cx57 = np.unravel_index(
                            np.argmax(np.where(lm57, surface57[sl57], -np.inf)), lm57.shape)
                        return dict(y=int(cy57 + sl57[0].start + y0w),
                                    x=int(cx57 + sl57[1].start + x0w),
                                    above_ceiling=bool(local_bad57[cy57, cx57]))
                    rows57.append(dict(component=int(ident57), bad_cells=int(local_bad57.sum()),
                                       source_crest=crest57(z_rec), prepared_crest=crest57(zs)))
                rough57 = (dom & (fam == 5) & ~((upl > 0) if upl is not None else False))
                if ps_rel is not None:
                    rough57 &= ~ps_rel
                trace57 = dict(schema="lone-ceiling-refusal-trace-v1", bad_cells=n55_bad,
                               max_excess_m=round(float(excess57.max()), 4),
                               median_excess_m=round(float(np.median(excess57)), 4),
                               family5_overlap=int((bad57 & rough57).sum()),
                               cone_changed_overlap=int((bad57 & lcc_aff55).sum()) if lcc_aff55 is not None else 0,
                               affected_components=len(rows57), components=rows57[:40],
                               components_truncated=max(0, len(rows57) - 40), samples=samples57)
                if a.lone_stage_trace:
                    c5flat58 = np.flatnonzero(trace58_c5.ravel())
                    badflat58 = np.flatnonzero(bad57.ravel())
                    pos58 = np.searchsorted(c5flat58, badflat58)
                    if not np.array_equal(c5flat58[pos58], badflat58):
                        raise SystemExit("REFUSED v58: trace class-5 indexing mismatch")
                    names58 = list(trace58_stages) + ["after_roughness"]
                    vals58 = [trace58_stages[k][pos58].astype(np.float64) for k in trace58_stages]
                    vals58.append(zs[bad57].astype(np.float64))
                    ceiling58 = ceil[bad57].astype(np.float64)
                    def row58(mask58):
                        rows58 = []
                        for name58, v58 in zip(names58, vals58):
                            ex58 = v58[mask58] - ceiling58[mask58]
                            rows58.append(dict(stage=name58, above_cells=int((ex58 > 1e-3).sum()),
                                               max_excess_m=round(float(ex58.max()), 4),
                                               median_excess_m=round(float(np.median(ex58)), 4)))
                        jumps58 = []
                        for k58 in range(1, len(vals58)):
                            prior58, cur58 = vals58[k58 - 1][mask58], vals58[k58][mask58]
                            cc58 = ceiling58[mask58]
                            delta58 = cur58 - prior58
                            jumps58.append(dict(from_stage=names58[k58 - 1], to_stage=names58[k58],
                                                increased_cells=int((delta58 > 1e-3).sum()),
                                                decreased_cells=int((delta58 < -1e-3).sum()),
                                                newly_above_cells=int(((prior58 - cc58 <= 1e-3) &
                                                                       (cur58 - cc58 > 1e-3)).sum()),
                                                max_increase_m=round(float(delta58.max()), 4)))
                        return dict(stages=rows58, transitions=jumps58)
                    labels58 = by57[bad57]
                    trace57["stage_attribution"] = dict(
                        final_bad_cells=row58(np.ones(len(badflat58), bool)),
                        affected_components=[dict(component=int(i58), bad_cells=int((labels58 == i58).sum()),
                                                  **row58(labels58 == i58)) for i58 in ids57],
                        ceiling_basis="effective in-run ceiling at existing v55 guard; metres")
                print("v57 local-ceiling refusal trace: " + json.dumps(trace57, sort_keys=True), flush=True)
            observed_max59 = float(c55_excess.max())
            if review59 is None or n55_bad != review59[0] or observed_max59 > review59[1]:
                raise SystemExit(f"REFUSED v55: {n55_bad} lone prepared-start cells exceed local ceiling; max {observed_max59:.4f} m")
            print("v59 author-directed review exception: " + json.dumps(
                dict(observed_cells=n55_bad, observed_max_m=round(observed_max59, 4),
                     allowed_cells=review59[0], allowed_max_m=review59[1],
                     terrain_accepted=False, gis_ready=False), sort_keys=True), flush=True)
        elif review59 is not None:
            raise SystemExit("REFUSED v59: configured review exception not observed")
        lcc_rep55 = dict(enabled=True, inspected_cells=int(c55_mask.sum()),
                         changed_start_cells=int(lcc_aff55.sum()) if lcc_aff55 is not None else 0,
                         ceiling_excess_cells=n55_bad,
                         maximum_excess_m=round(float(c55_excess.max()), 4) if n55_bad else 0.0,
                         review_exception=(dict(allowed_cells=review59[0],
                             allowed_max_m=review59[1], author_review_only=True)
                             if review59 is not None else None), tolerance_m=0.001)
    hh_rep = None; hh_groups = set(); hh_excl = None; hh_uaff = None; hh_sig = ''     # v32 (R106-1, --hill-headroom)
    if hh_cfg is not None:
        # ---- v32: THE HILL KINDS (R106-1). The type-2 groups of the bound regions whose kind (v25's table) is in HH_KINDS, and
        # (2) THE LONE EXCLUSION MASK: their cells within excl km of a lone stamp (cls 5), on the sheet's mean steps, over the full
        # sheet's partition padded around the window (a window sees the full sheet's mask), plus a field mask of raised lone
        # surroundings if the field carries one (HH_LONE_MASK_KEYS)
        hh_rep = dict(enabled=True, set=hh_cfg, kinds=list(HH_KINDS), cap_k=UPL_PEAK_K, u_min=UPL_U_MIN, groups=[],
                      rule="(1) the run uplift x clip((max(upl_peak, upl_mean + margin) - record) / href, UPL_U_MIN, 1); (2) the cells within excl km "
                           "of a lone stamp out of the fit statistics; (3) the shaped lift meeting the mean, the symmetric scale s = min(1, 1 / e99') on "
                           "margin' = max(upl_peak - upl_mean, margin), no adjustment pass, no v21 p99 step, the spread at 1, the knee at tm + UPL_PEAK_K margin'")
        if rk_rep is not None and rk_rep.get('applied'):
            hh_groups = {int(r_['group']) for r_ in rk_rep['regions'] if r_.get('kind') in HH_KINDS and int(r_.get('px', 0)) > 0}
            hh_rep['regions'] = [dict(region=r_['region'], group=int(r_['group']), kind=r_['kind'], px=int(r_.get('px', 0)))
                                 for r_ in rk_rep['regions'] if r_.get('kind') in HH_KINDS]
        else:
            hh_rep['note'] = ('no --region-kinds: the kinds are unknown, v32 inactive' if not a.region_kinds else
                              'no bound-region (upland) cell in this run: v32 inactive')
        hh_rep['hill_groups'] = sorted(hh_groups)
        if hh_groups and upl is not None:
            dyx32 = tuple(float(v_) for v_ in nt.mean_step_km())
            pad32 = int(np.ceil(hh_cfg['excl'] / max(min(dyx32), 1e-6))) + 2
            ya32, yb32, xa32, xb32 = max(0, y0w - pad32), min(Hf, y1w + pad32), max(0, x0w - pad32), min(Wf, x1w + pad32)
            ln32 = (F["source_cls"][ya32:yb32, xa32:xb32] if source_native_on else P["cls"][ya32:yb32, xa32:xb32]) == 5
            hh_excl = np.zeros((H, W), bool)
            if ln32.any() and hh_cfg['excl'] > 0:
                dl32 = ndimage.distance_transform_edt(~ln32, sampling=dyx32)
                hh_excl = (dl32 <= hh_cfg['excl'])[y0w - ya32:y0w - ya32 + H, x0w - xa32:x0w - xa32 + W].copy()
                del dl32
            fk32 = [k_ for k_ in HH_LONE_MASK_KEYS if k_ in F.files]
            for k_ in fk32:
                hh_excl |= np.asarray(F[k_][sw]).astype(bool)
            hh_excl &= dom & (upl == 2) & np.isin(ugrp, sorted(hh_groups))
            hh_rep['exclusion'] = dict(km=hh_cfg['excl'], steps_yx_km=[round(v_, 4) for v_ in dyx32], lone_px_padded=int(ln32.sum()), pad_px=pad32,
                                       field_mask_keys=fk32 or None, field_mask_note=None if fk32 else f'the field carries no raised-lone-surrounding mask (looked for {list(HH_LONE_MASK_KEYS)})',
                                       excluded_px=int(hh_excl.sum()))
            del ln32
        print('v32 hill headroom (R106-1):', {k_: hh_rep.get(k_) for k_ in ('set', 'hill_groups', 'regions', 'exclusion', 'note')}, flush=True)
    uhr_rep = None
    if a.upland_u_headroom:
        uhr_rep = dict(enabled=True, href_m=UPL_U_HREF, u_min=UPL_U_MIN, px=0, groups=[])
        if upl is not None:
            mu_ = dom & (upl == 2)
            if ps_rel is not None:
                mu_ &= ~ps_rel & ~ps_crest & ~ps_spur
            if mu_.any():
                hr_ = upeak[mu_].astype(np.float64) - z_rec[mu_].astype(np.float64)
                mult_ = np.clip(hr_ / UPL_U_HREF, UPL_U_MIN, 1.0)
                if hh_cfg is not None and hh_groups:
                    # ---- v32 (1): THE HILL KINDS' RUN UPLIFT ON A REAL MARGIN -- the multiplier on the widened peak
                    # max(upl_peak, upl_mean + margin) (KT-1: headroom p50 33 m -> v21's floor 0.05; the model's net rise +14 m, then a
                    # fit that had nothing to fit); the cells whose multiplier changes re-roll their tiles ('|hh32:...')
                    hu32 = np.isin(ugrp[mu_], sorted(hh_groups))
                    if hu32.any():
                        hrw32 = np.maximum(upeak[mu_].astype(np.float64), umean[mu_].astype(np.float64) + hh_cfg['margin']) - z_rec[mu_].astype(np.float64)
                        mh32 = np.clip(hrw32 / hh_cfg['href'], UPL_U_MIN, 1.0)
                        mo32 = mult_
                        mult_ = np.where(hu32, mh32, mult_)
                        ch32 = hu32 & (mult_ != mo32)
                        if ch32.any():
                            hh_uaff = np.zeros((H, W), bool); hh_uaff[mu_] = ch32
                            hh_sig = '|hh32:' + json.dumps(dict(margin=hh_cfg['margin'], href=hh_cfg['href'], umin=UPL_U_MIN), sort_keys=True)
                        g32 = ugrp[mu_]; rows32 = []
                        for gv_ in sorted(hh_groups):
                            s_ = (g32 == gv_) & hu32
                            if not s_.any():
                                continue
                            rows32.append(dict(group=int(gv_), px=int(s_.sum()), changed_px=int((s_ & ch32).sum()),
                                               headroom_ruled_m_p10_p50_p90=[round(float(np.percentile(hr_[s_], q_)), 1) for q_ in (10, 50, 90)],
                                               headroom_widened_m_p10_p50_p90=[round(float(np.percentile(hrw32[s_], q_)), 1) for q_ in (10, 50, 90)],
                                               mult_v21_p10_p50_p90=[round(float(np.percentile(mo32[s_], q_)), 4) for q_ in (10, 50, 90)],
                                               mult_v32_p10_p50_p90=[round(float(np.percentile(mult_[s_], q_)), 4) for q_ in (10, 50, 90)]))
                        hh_rep['part1'] = dict(active=True, href_m=hh_cfg['href'], margin_m=hh_cfg['margin'], px=int(hu32.sum()), changed_px=int(ch32.sum()),
                                               signature=hh_sig or None, groups=rows32)
                        print('v32 (1) hill kinds run uplift:', [{k_: r_[k_] for k_ in ('group', 'px', 'changed_px', 'mult_v21_p10_p50_p90', 'mult_v32_p10_p50_p90')} for r_ in rows32], flush=True)
                        del hrw32, mh32, mo32, ch32, g32
                    del hu32
                u = np.array(u, np.float32)
                u[mu_] = (u[mu_].astype(np.float64) * mult_).astype(np.float32)
                g_ = ugrp[mu_]
                for gv_ in np.unique(g_):
                    s_ = g_ == gv_
                    uhr_rep['groups'].append(dict(group=int(gv_), px=int(s_.sum()), headroom_m_p50=round(float(np.median(hr_[s_])), 1),
                                                  mult_p50=round(float(np.median(mult_[s_])), 4),
                                                  mult_p10_p90=[round(float(np.percentile(mult_[s_], q_)), 4) for q_ in (10, 90)]))
                uhr_rep['px'] = int(mu_.sum())
                uhr_rep['mult_p10_p50_p90'] = [round(float(np.percentile(mult_, q_)), 4) for q_ in (10, 50, 90)]
                del hr_, mult_, g_
            del mu_
        print('v21 upland u headroom (D28):', dict(px=uhr_rep['px'], mult_p10_p50_p90=uhr_rep.get('mult_p10_p50_p90'),
                                                   group_mult_p50={r_['group']: r_['mult_p50'] for r_ in uhr_rep['groups']}), flush=True)
    else:
        print('v21 upland u headroom (D28): off', flush=True)
    if hh_rep is not None and 'part1' not in hh_rep:
        hh_rep['part1'] = dict(active=False, note=('needs --upland-u-headroom (v21): the hill kinds keep v20 uplift' if not a.upland_u_headroom else 'no hill-kind cell in the uplift set'))
    sc_aff = None; sc_sig = ''     # v31 part 3 (--small-cell-case kvar / acc > 0): the changed cells, the tile signature suffix
    if sc_on and (sc_cfg['kvar'] > 0 or sc_cfg['acc'] > 0):
        # ---- v31 PART 3: FINER DETAIL on the small cells through the landscape model, on the case's range and margin cells
        # (outside the uplands) and the bound regions' type-2 cells: (kvar) K x exp(kvar n), n nested at ksc km (v28's
        # km-isotropic cubic B-spline lattice on the sheet's mean steps: a window sees the full sheet's values); (acc) the
        # channel-initiation area lowered to acc km2 (v28's (c); only lowers). The dissected family's cells already carry
        # family roughness v2's variation (excluded from kvar) and the pass frame keeps its own. Tiles holding such a cell re-roll.
        m3 = dom & np.isin(cls, (4, 11))
        if upl is not None:
            m3 = (m3 & (upl == 0)) | (dom & (upl == 2) & (ugrp >= REGION_G0_V21))
        if ps_rel is not None:
            m3 = m3 & ~ps_rel & ~ps_crest & ~ps_spur
        fr3_ = [int(c_) for c_, v_ in FAM_ROUGH2.items() if len(v_) > 2 and v_[2] > 0] if (a.family_rough and a.family_rough_v == 2) else []
        if m3.any():
            p3_ = dict(kvar=sc_cfg['kvar'], ksc=sc_cfg['ksc'], acc=sc_cfg['acc'], px=int(m3.sum()))
            if sc_cfg['kvar'] > 0:
                mk3 = m3 & ~np.isin(fam, fr3_) if fr3_ else m3
                nk3 = np.zeros((H, W), np.float64); wk3 = 0.0
                for i_k, sc_k in enumerate(sc_cfg['ksc']):
                    nk3 += (0.5 ** i_k) * fjd_noise(slug, 'sc31_k', sc_k, Hf, Wf, y0w, x0w, mk3, sc_dyx[0], sc_dyx[1])
                    wk3 += 0.25 ** i_k
                nk3 = np.clip(nk3 / np.sqrt(wk3), -2.5, 2.5)
                km3 = np.where(mk3, np.exp(sc_cfg['kvar'] * nk3), 1.0)
                km = (np.asarray(km, np.float32) * km3).astype(np.float32)
                p3_.update(kvar_px=int(mk3.sum()), excluded_families=fr3_,
                           k_mult_p10_p50_p90=[round(float(np.percentile(km3[mk3], q_)), 3) for q_ in (10, 50, 90)] if mk3.any() else None,
                           noise='fjd_noise (v28 lattice), seed (FJD_SEED, lem_v28, slug, sc31_k, scale m)')
                del nk3, km3, mk3
            if sc_cfg['acc'] > 0:
                accf = np.array(accf, np.float32)
                p3_['acc_before_km2_p10_p50_p90'] = [round(float(np.percentile(accf[m3], q_)), 3) for q_ in (10, 50, 90)]
                accf[m3] = np.minimum(accf[m3], np.float32(sc_cfg['acc']))
            sc_aff = m3.copy()
            sc_sig = '|sc31:' + json.dumps(dict(kvar=sc_cfg['kvar'], ksc=sc_cfg['ksc'], acc=sc_cfg['acc']), sort_keys=True)
            p3_['signature'] = sc_sig
            sc_rep['kvar_v31'] = p3_
            print('v31 part 3 (finer detail):', {k_: v_ for k_, v_ in p3_.items() if k_ not in ('signature', 'noise')}, flush=True)
        del m3
    lab, tog, tiles = make_tiles(dom, H, W)
    print(f"domain {int(dom.sum())} px ({dom.mean():.3f} of the sheet) in {int(lab.max())} groups -> {len(tiles)} tiles; "
          f"tile px total {sum((t['bbox'][1] - t['bbox'][0]) * (t['bbox'][3] - t['bbox'][2]) for t in tiles)}", flush=True)
    z = zs.copy()
    ledger = []
    sig = f"{(Path(a.sig_field_as) if a.sig_field_as else Path(a.field)).resolve()}|{a.kalp}|{a.u0}|{a.D}|{a.acc_scale}|{a.dt}|{a.max_steps}|{ISO_MIN}|{y0w},{x0w}|{a.iso_mode}|{sorted(a.family_carve)}|upl:{a.upland_mode}:{a.upl_t}:{a.upland_steps}:{a.fj_warp}{('|fr:%d' % a.family_rough_v) if a.family_rough else ''}"
    if a.prefix_steps is not None:
        sig += f'|prefix53:{a.prefix_steps}:incomplete'
    if a.lone_roughness_budget:
        sig += '|lrb61:height'
    # v55 appends its signature only on a tile whose prepared-start input changed.
    if pit_points52 is not None:
        if a.window is None or any(not (y0w <= p['y'] < y0w + H and x0w <= p['x'] < x0w + W) for p in pit_points52):
            raise SystemExit('REFUSED v52: trace points must lie in the explicit window')
        sig += '|pit52:' + json.dumps(pit_points52, sort_keys=True)
    if a.upland_u_headroom:
        sig = sig + f'|uh21:{UPL_U_HREF}:{UPL_U_MIN}'     # v21 (D28): the uplift differs, so do the tiles
    eb_rep = None       # v38 (R123-4, tier-4): erod-bands folded into the native erodibility km (applied during growth)
    if a.erod_bands is not None:
        eb_cfg = _parse_erod_bands(a.erod_bands)
        eb_mask = dom.copy()     # the growth domain (rough country); its strike orients the bands
        if eb_cfg.get('strike', 'domain') == 'local':
            eb_dy_km, eb_dx_km = (float(v_) for v_ in nt.mean_step_km())   # v39 (S1, F104): the sheet's per-axis cell size
            eb_mult, eb_strike, eb_rep = erod_band_field_v39_local(km.shape, step, eb_dy_km, eb_dx_km, zs, eb_mask, slug,
                                                                    eb_cfg['rel'], eb_cfg['along'], eb_cfg['across'],
                                                                    eb_cfg['sscale'], int(eb_cfg['bins']), eb_cfg['cmin'])
            eb_sig_cfg = eb_cfg
        else:
            eb_mult, eb_strike, eb_rep = erod_band_field(km.shape, step, zs, eb_mask, slug, eb_cfg['rel'], eb_cfg['along'], eb_cfg['across'])
            eb_sig_cfg = dict(rel=eb_cfg['rel'], along=eb_cfg['along'], across=eb_cfg['across'])   # v39: domain path's signature text == v38's exactly
            if 'norm' in eb_cfg:
                eb_sig_cfg = dict(eb_sig_cfg, norm=eb_cfg['norm'])                                   # v41: the norm key enters the signature
        if float(eb_cfg.get('norm', 0.0)) > 0 and eb_mask.any():
            # v41 (F123): the multiplier's mean over the band mask is ~exp(kvar^2/2) (1.50 at kvar 0.9); divide it out
            eb_mean41 = float(np.asarray(eb_mult, np.float64)[eb_mask].mean())
            eb_mult = np.where(eb_mask, eb_mult / np.float32(eb_mean41), eb_mult).astype(np.float32)
            eb_rep = dict(eb_rep, norm_v41=dict(mean_before=round(eb_mean41, 4),
                                                mean_after=round(float(np.asarray(eb_mult, np.float64)[eb_mask].mean()), 4)))
        km = (np.asarray(km, np.float32) * eb_mult).astype(np.float32)
        sig = sig + '|eb38:' + json.dumps(dict(cfg=eb_sig_cfg, strike=round(float(eb_strike), 1)), sort_keys=True)
        print('v38 erod-bands (R123-4):', eb_rep, flush=True)
    if a.routing != 'd8':
        sig = sig + f'|rt38:{a.routing}'     # v38: dinf grows a different skeleton -> every grown tile re-rolls
    ps_mod = (ps_rel | ps_crest | ps_spur | ps_uzone) if ps_rel is not None else None

    # v33 (R106-5 follow-up): THE INVERSE isotropic resample planned per tile (the aspect measured as _tile_job measures it);
    # a tile that takes it gains '|iso33:{axis, mode, fiso, model_hw}' in its signature (a native run's checkpoint or partial is
    # never resumed by a resampled run, nor one mode's by the other's); every other tile keeps v32's signature and path
    iso33_plan = [(_iso33_plan(t_['bbox'], (y0w, x0w), (c0, cy, cx), J, (dlat_km, dlon_km), a.iso_mode) if nt.kind == 'affine'
                   else _iso34_plan_azeq(t_['bbox'], (y0w, x0w), nt, a.iso_mode)) for t_ in tiles]     # v34: an azeq sheet plans on the adapter
    iso33_inv = [ti_ for ti_, p_ in enumerate(iso33_plan) if p_['axis']]
    fis33 = np.array([p_['fiso'] for p_ in iso33_plan]) if iso33_plan else np.ones(1)
    print(f'v33 isotropic plan: {len(tiles)} tiles, fiso min/p50/max {fis33.min():.3f}/{np.median(fis33):.3f}/{fis33.max():.3f}; '
          f'v32 paths (fiso >= {ISO_MIN}) {int((fis33 >= ISO_MIN).sum())}, native {int(((fis33 < ISO_MIN) & (fis33 > ISO_INV)).sum())}, '
          f'INVERSE (fiso <= {ISO_INV:.3f}) {len(iso33_inv)} (--iso-mode {a.iso_mode})', flush=True)
    iso33_rep = None
    if iso33_inv:
        rows33 = [dict(tile=int(ti_), bbox=[int(v_) for v_ in tiles[ti_]['bbox']], fiso=round(iso33_plan[ti_]['fiso'], 4),
                       len_yx_km=[round(iso33_plan[ti_]['len_y_km'], 4), round(iso33_plan[ti_]['len_x_km'], 4)], axis=iso33_plan[ti_]['axis'],
                       native_hw=iso33_plan[ti_]['native_hw'], model_hw=iso33_plan[ti_]['model_hw'],
                       native_px=int(np.prod(iso33_plan[ti_]['native_hw'])), model_px=int(np.prod(iso33_plan[ti_]['model_hw'])))
                  for ti_ in iso33_inv]
        iso33_rep = dict(rule="v33: a tile whose E-W cell is the coarser axis by >= ISO_MIN (fiso = len_y / len_x <= ISO_INV) takes the inverse "
                              "resample: 'coarse' = the rows down to the E-W cell length (Hc = round(Ht fiso); a 0.5 / fy Gaussian along y then "
                              "linear sampling; back by linear interpolation along y), 'fine' = the columns up to the N-S cell length "
                              "(Wc = round(Wt / fiso); back by a 0.5 fx Gaussian along x and linear interpolation); signature '|iso33:...'",
                         iso_min=ISO_MIN, iso_inv=ISO_INV, mode=a.iso_mode, tiles=len(tiles), tiles_inverse=len(iso33_inv),
                         native_px=int(sum(r_['native_px'] for r_ in rows33)), model_px=int(sum(r_['model_px'] for r_ in rows33)), rows=rows33[:500])
        for r_ in rows33[:20]:
            print('  v33 inverse tile', {k_: r_[k_] for k_ in ('tile', 'fiso', 'axis', 'native_hw', 'model_hw', 'native_px', 'model_px')}, flush=True)

    def sig_of(ti_):
        '''v19: a tile whose bbox holds a released or crest pass cell has new inputs (start, domain, fields): its signature
        gains ps_sig; every other tile keeps v18's signature (and resumes). Off: always v18's.'''
        y0_, y1_, x0_, x1_ = tiles[ti_]['bbox']
        s_ = sig if ps_mod is None else (sig + ps_sig if ps_mod[y0_:y1_, x0_:x1_].any() else sig)
        if rk_aff is not None and rk_aff[y0_:y1_, x0_:x1_].any():
            s_ = s_ + rk_sig      # v25: a tile whose start or clock a non-default region-kind setting reaches re-rolls
        if fjd_aff is not None and fjd_aff[y0_:y1_, x0_:x1_].any():
            s_ = s_ + fjd_sig     # v28/v29: a tile holding a fjord cell (or a plateau stamp on its clock) the detail changed re-rolls (the rest keep v27's signature)
        if sc_aff is not None and sc_aff[y0_:y1_, x0_:x1_].any():
            s_ = s_ + sc_sig      # v31 part 3: a tile holding a cell whose erodibility the case varied re-rolls (the rest resume)
        if hh_uaff is not None and hh_uaff[y0_:y1_, x0_:x1_].any():
            s_ = s_ + hh_sig      # v32 (1): a tile holding a hill-kind cell whose run uplift the widened peak changed re-rolls (the rest resume)
        if lcc_aff55 is not None and lcc_aff55[y0_:y1_, x0_:x1_].any():
            s_ = s_ + '|lcc55:local'
        if iso33_plan[ti_]['axis']:
            s_ = s_ + iso33_plan[ti_]['sig']     # v33: the inverse resample (axis, mode, fiso, model shape): never resumes a native or other-mode tile
        return s_
    if a.lone_carve:
        for row63 in lone_carve63:
            mask63 = (lab63 == row63['lone']) & dom & ~prot
            row63['effective'] = {k:[float(v[mask63].min()),float(v[mask63].max())] for k,v in (('accf',accf),('dmf',dmf),('km',km))}
        del lab63, mask63
    # ---- v35 (R108-4): THE TILE PLAN. Per tile an input hash over its DEPENDENCY SET (the own cells, the non-seed cells
    # 8-connected to them -- a seed (water, the bbox border, a canyon trunk) ends the engine's flood, receivers and
    # diffusion -- dilated by the resample stencil), + the full bbox of dmf (the substeps follow max(D) over the tile).
    # With a reference plan, a tile whose bbox, base signature and h_dep equal the reference's resumes; the rest re-roll.
    tp35_rep = None; in35 = [''] * len(tiles); splice37 = {}   # v37: re-rolled tile -> its spliced groups
    if a.tile_plan or a.tile_plan_ref or a.plan_only:
        import hashlib as _h35
        t35 = time.perf_counter()
        arrs35 = (('zs', zs), ('km', km), ('u', u), ('accf', accf), ('outl', outl), ('cls', cls), ('trunk', ctrunk), ('upl_tr', upl_tr))
        rows35 = []
        for ti_, t_ in enumerate(tiles):
            y0_, y1_, x0_, x1_ = (int(v_) for v_ in t_['bbox'])
            sl_ = (slice(y0_, y1_), slice(x0_, x1_))
            own_ = (tog[lab[sl_]] == ti_) & (lab[sl_] > 0)
            seed_ = np.array(outl[sl_], bool)
            seed_[0, :] = seed_[-1, :] = seed_[:, 0] = seed_[:, -1] = True
            seed_ &= ~own_ | np.isin(cls[sl_], (0, 1, 2))
            if ctrunk is not None:
                seed_ |= np.asarray(ctrunk[sl_], bool) & ~own_
            lab_, _n35 = ndimage.label(~seed_, np.ones((3, 3), bool))
            hit_ = np.unique(lab_[own_ & ~seed_]); hit_ = hit_[hit_ > 0]
            conn_ = np.isin(lab_, hit_) | own_
            f_ = float(iso33_plan[ti_]['fiso'])
            r_ = max(4, int(np.ceil(2.0 * max(f_, 1.0 / max(f_, 1e-9)))) + 2)
            dep_ = ndimage.binary_dilation(conn_, np.ones((3, 3), bool), iterations=r_)
            h_ = _h35.sha256(); hb_ = _h35.sha256()
            h_.update(json.dumps(dict(bbox=[y0_, y1_, x0_, x1_], r=r_, iso=iso33_plan[ti_]['sig']), sort_keys=True).encode())
            h_.update(np.packbits(own_).tobytes()); h_.update(np.packbits(dep_).tobytes())
            hb_.update(np.packbits(own_).tobytes())
            for nm_, arr_ in arrs35:
                if arr_ is None:
                    h_.update(nm_.encode() + b':none'); hb_.update(nm_.encode() + b':none')
                    continue
                ab_ = np.ascontiguousarray(np.asarray(arr_[sl_]))
                v_ = np.ascontiguousarray(ab_[dep_])
                h_.update(nm_.encode() + str(v_.dtype).encode()); h_.update(v_.tobytes())
                hb_.update(nm_.encode() + str(ab_.dtype).encode()); hb_.update(ab_.tobytes())
            db_ = np.ascontiguousarray(np.asarray(dmf[sl_]))
            h_.update(b'dmf' + str(db_.dtype).encode()); h_.update(db_.tobytes())
            hb_.update(b'dmf' + str(db_.dtype).encode()); hb_.update(db_.tobytes())
            grp37 = None
            if a.tile_plan_splice:   # v37: per GROUP of the tile, the v35 hash over the group's own dependency set (+ dmf there)
                grp37 = {}
                for g37 in tiles[ti_]['groups']:
                    og37 = lab[sl_] == g37
                    hg37 = np.unique(lab_[og37 & ~seed_]); hg37 = hg37[hg37 > 0]
                    dg37 = ndimage.binary_dilation(np.isin(lab_, hg37) | og37, np.ones((3, 3), bool), iterations=r_)
                    h37 = _h35.sha256()
                    h37.update(json.dumps(dict(bbox=[y0_, y1_, x0_, x1_], r=r_, iso=iso33_plan[ti_]['sig'], group=int(g37)), sort_keys=True).encode())
                    h37.update(np.packbits(og37).tobytes()); h37.update(np.packbits(dg37).tobytes())
                    for nm_, arr_ in arrs35 + (('dmf', dmf),):
                        if arr_ is None:
                            h37.update(nm_.encode() + b':none')
                            continue
                        v_ = np.ascontiguousarray(np.asarray(arr_[sl_])[dg37])
                        h37.update(nm_.encode() + str(v_.dtype).encode()); h37.update(v_.tobytes())
                    grp37[str(int(g37))] = dict(px=int(og37.sum()), h=h37.hexdigest())
                    del og37, dg37
            rows35.append(dict(tile=ti_, bbox=[y0_, y1_, x0_, x1_], own_px=int(own_.sum()), dep_px=int(dep_.sum()), r_px=r_, fiso=round(f_, 6),
                               d_max=float(db_.max()) if db_.size else None, h_dep=h_.hexdigest(), h_bbox=hb_.hexdigest(), sig=sig_of(ti_),
                               **({'groups': grp37} if grp37 is not None else {})))
            del own_, seed_, lab_, conn_, dep_, db_
        rer35 = []; same35 = []; bbox35 = []; miss35 = []
        if a.tile_plan_ref:
            ref35 = {int(q_['tile']): q_ for q_ in json.loads(Path(a.tile_plan_ref).read_text(encoding='utf-8'))['tiles']}
            key35 = 'h_bbox' if a.tile_plan_strict else 'h_dep'
            for r_ in rows35:
                q_ = ref35.get(r_['tile'])
                if q_ is None:
                    miss35.append(r_['tile'])
                ok_ = q_ is not None and list(q_['bbox']) == r_['bbox'] and q_['sig'] == r_['sig'] and q_[key35] == r_[key35]
                if ok_:
                    same35.append(r_['tile'])
                    if q_['h_bbox'] != r_['h_bbox']:
                        bbox35.append(r_['tile'])
                else:
                    in35[r_['tile']] = '|in35:' + r_['h_dep'][:16]
                    rer35.append(r_['tile'])
            if a.tile_plan_splice:   # v37: keep the reference checkpoint of every re-rolled tile with a group to splice
                import shutil as _sh37
                for t37 in rer35:
                    q_ = ref35.get(t37); r_ = rows35[t37]
                    if q_ is None or 'groups' not in q_ or 'groups' not in r_ or list(q_['bbox']) != r_['bbox']:
                        continue
                    gs37 = [g_ for g_, e_ in r_['groups'].items() if q_['groups'].get(g_) == e_]
                    if not gs37:
                        continue
                    ck37 = work / f'tile_{t37:04d}.npz'; rk37 = work / f'tile_{t37:04d}_ref35.npz'
                    if not rk37.exists():
                        ok37 = False
                        if ck37.exists():
                            with np.load(ck37) as d_:
                                ok37 = [int(v_) for v_ in d_['bbox']] == r_['bbox'] and json.loads(str(d_['meta'])).get('sig') == q_['sig']
                        if not ok37:
                            raise SystemExit(f"REFUSED v37: tile {t37}: no reference checkpoint (tile_{t37:04d}.npz under the reference signature) to splice its unchanged groups {gs37} from")
                        _sh37.copyfile(ck37, rk37)
                    splice37[t37] = [int(g_) for g_ in gs37]
        tp35_rep = dict(rule="v35: per tile sha256 over the dependency set (own cells + non-seed cells 8-connected to them, dilated by r px) of zs/km/u/accf/outl/cls/trunk/upl_tr + the full bbox of dmf (h_dep); "
                             "a tile whose bbox, base signature and h_dep (h_bbox with --tile-plan-strict) equal the reference plan's resumes, any other gains |in35:<h_dep[:16]> and re-rolls",
                        limit="the priority-flood heap's order among exactly equal keys can depend on changed cells outside the dependency set (an eps-level fill difference at a tie); --tile-plan-strict re-rolls every tile whose bbox changed",
                        sig_field_as=(str(Path(a.sig_field_as).resolve()) if a.sig_field_as else None), plan=a.tile_plan, ref=a.tile_plan_ref, strict=bool(a.tile_plan_strict),
                        tiles=len(tiles), rerolled=rer35, resumed_inputs_same=len(same35), resumed_bbox_changed_outside_dependency=bbox35, ref_missing=miss35,
                        seconds=round(time.perf_counter() - t35, 1), rows=rows35)
        if a.tile_plan_splice:
            tp35_rep['splice_v37'] = dict(rule="v37: in a re-rolled tile, a group whose own-dependency-set hash and px equal the reference plan's keeps the reference checkpoint's heights (tile_NNNN_ref35.npz); the changed groups take the new run's",
                                          planned={str(k_): v_ for k_, v_ in splice37.items()})
        if a.tile_plan:
            Path(a.tile_plan).parent.mkdir(parents=True, exist_ok=True)
            Path(a.tile_plan).write_text(json.dumps(dict(producer=Path(__file__).name, slug=slug, field=str(Path(a.field).resolve()), sig_base=sig,
                                                        sig_field_as=tp35_rep['sig_field_as'], tiles=rows35), indent=1), encoding='utf-8')
        print('v35 tile plan:', {k_: v_ for k_, v_ in tp35_rep.items() if k_ not in ('rows', 'rule', 'limit')}, flush=True)
        if a.plan_only:
            print(f'v35 plan only: {len(tiles)} tiles planned -> {a.tile_plan}; nothing run, nothing written under --out', flush=True)
            return
        sig_of35 = sig_of

        def sig_of(ti_):
            """v35: the base signature + |in35:... for a tile the plan re-rolls (else the base signature: it resumes)."""
            return sig_of35(ti_) + in35[ti_]
    # v11: the tiles run in parallel worker processes (--workers). Each tile is independent (exact under the group tiling),
    # writes its own checkpoint, and a broken pool (a host crash) is rebuilt with its unfinished tiles resubmitted.
    todo = []
    for ti, tl in enumerate(tiles):
        y0, y1, x0, x1 = tl['bbox']
        ck = work / f'tile_{ti:04d}.npz'
        if ck.exists():
            try:
                with np.load(ck) as d_:     # v33 (2): closed at once (an open handle made a re-rolled tile's os.replace fail on Windows, WinError 5)
                    ok33_ = tuple(d_['bbox']) == (y0, y1, x0, x1) and json.loads(str(d_['meta'])).get('sig', sig) == sig_of(ti)   # v19: per tile
                if ok33_:
                    continue
            except Exception:
                pass
        todo.append(ti)
    geo_job = dict(origin=(y0w, x0w), lat_affine=(c0, cy, cx), J=J, dl=(dlat_km, dlon_km), sg=nt, kalp=a.kalp, D=a.D, u0=a.u0,
                   acc_scale=a.acc_scale, dt=a.dt, max_steps=a.max_steps, iso_mode=a.iso_mode, sig=sig, routing=a.routing, work=str(work),
                   pit_trace_points=pit_points52, prefix_steps=a.prefix_steps)   # v38 (R123-4): routing per worker

    def tile_steps(ti, sl, own):
        '''v12: a tile that is >= 90% upland runs --upland-steps with its upland clock rescaled (T holds).'''
        if upl_tr is None or a.upland_steps <= 0 or a.upland_steps >= a.max_steps or not own.any():
            return dict(n_steps=a.max_steps, upl_scale=1.0, ulm=None)
        fr_ = float((upl_tr[sl] & own).sum()) / float(own.sum())
        if fr_ < 0.9:
            return dict(n_steps=a.max_steps, upl_scale=1.0, ulm=None)
        return dict(n_steps=a.upland_steps, upl_scale=a.max_steps / a.upland_steps, ulm=np.ascontiguousarray(upl_tr[sl]))

    def make_job(ti):
        y0, y1, x0, x1 = tiles[ti]['bbox']
        sl = (slice(y0, y1), slice(x0, x1))
        own = (tog[lab[sl]] == ti) & (lab[sl] > 0)
        return dict(geo_job, ti=ti, bbox=(y0, y1, x0, x1), n_groups=len(tiles[ti]['groups']), own=own, sig=sig_of(ti), iso33=(iso33_plan[ti] if iso33_plan[ti]['axis'] else None),
                    zs=np.ascontiguousarray(zs[sl]), km=np.ascontiguousarray(km[sl]), dmf=np.ascontiguousarray(dmf[sl]),
                    u=np.ascontiguousarray(u[sl]), accf=np.ascontiguousarray(accf[sl]), outl=np.ascontiguousarray(outl[sl]),
                    cls=np.ascontiguousarray(cls[sl]), no_stop=bool(upl_tr is not None and (upl_tr[sl] & own).any()),
                    trunk=(np.ascontiguousarray(ctrunk[sl]) if ctrunk is not None and ctrunk[sl].any() else None),
                    **tile_steps(ti, sl, own))

    def size_of(ti):
        y0, y1, x0, x1 = tiles[ti]['bbox']
        return (y1 - y0) * (x1 - x0)
    if rk_rep is not None and rk_rep.get('applied') and rk_nd is not None:
        # v26 (report): the tiles the kind settings re-roll (rk_aff: the non-default region cells and the plateau hills whose
        # background or clock they change, anywhere in a tile's bbox) against the tiles whose bbox holds a non-default region cell
        t_aff_ = [ti for ti, t_ in enumerate(tiles) if rk_aff is not None and rk_aff[t_['bbox'][0]:t_['bbox'][1], t_['bbox'][2]:t_['bbox'][3]].any()]
        t_nd_ = [ti for ti, t_ in enumerate(tiles) if rk_nd[t_['bbox'][0]:t_['bbox'][1], t_['bbox'][2]:t_['bbox'][3]].any()]
        rk_rep['tiles_v26'] = dict(tiles=len(tiles), rerolled=len(t_aff_), holding_non_default=len(t_nd_),
                                   rerolled_without_non_default=sorted(set(t_aff_) - set(t_nd_)), holding_but_not_rerolled=sorted(set(t_nd_) - set(t_aff_)))
        print('v26 tiles:', {k_: v_ for k_, v_ in rk_rep['tiles_v26'].items()}, flush=True)
    if hh_rep is not None:
        # v32 (report): the tiles whose signature the flag changes (a hill-kind cell whose multiplier changed in the bbox)
        t_hh32 = [ti for ti, t_ in enumerate(tiles) if hh_uaff is not None and hh_uaff[t_['bbox'][0]:t_['bbox'][1], t_['bbox'][2]:t_['bbox'][3]].any()]
        hh_rep['tiles_v32'] = dict(tiles=len(tiles), rerolled=len(t_hh32), rerolled_tiles=t_hh32[:500],
                                   rerolled_bbox_px=int(sum(size_of(ti) for ti in t_hh32)), all_bbox_px=int(sum(size_of(ti) for ti in range(len(tiles)))),
                                   rerolled_own_px=int(sum(int(((tog[lab[tiles[ti]['bbox'][0]:tiles[ti]['bbox'][1], tiles[ti]['bbox'][2]:tiles[ti]['bbox'][3]]] == ti)
                                                                & (lab[tiles[ti]['bbox'][0]:tiles[ti]['bbox'][1], tiles[ti]['bbox'][2]:tiles[ti]['bbox'][3]] > 0)).sum()) for ti in t_hh32)),
                                   signature=hh_sig or None, to_run_now=len(todo))
        print('v32 tiles:', {k_: v_ for k_, v_ in hh_rep['tiles_v32'].items() if k_ != 'rerolled_tiles'}, 'rerolled', t_hh32[:60], flush=True)
    todo.sort(key=lambda ti: -size_of(ti))
    print(f'tiles to run {len(todo)} of {len(tiles)} (the rest resume from checkpoints); workers {a.workers}', flush=True)

    def note(meta):
        if meta['own_px'] > 20000 or meta['tile'] % 25 == 0:
            print(f"  tile {meta['tile'] + 1}/{len(tiles)}: {meta['own_px']} own px in {meta['tile_px']}, steps {meta['steps']}, "
                  f"{meta['seconds']} s (elapsed {time.perf_counter() - t0:.0f} s)", flush=True)
    pool_breaks = 0
    if a.workers <= 1:
        for ti in todo:
            note(_tile_job(make_job(ti)))
    else:
        pending = list(todo)
        while pending:
            try:
                with ProcessPoolExecutor(max_workers=a.workers) as ex:
                    queue = list(pending); running = {}
                    while queue or running:
                        while queue and len(running) < 2 * a.workers:
                            ti = queue.pop(0)
                            running[ex.submit(_tile_job, make_job(ti))] = ti
                        done_, _ = wait(list(running), return_when=FIRST_COMPLETED)
                        for f_ in done_:
                            ti = running.pop(f_)
                            note(f_.result())
                            pending.remove(ti)
            except BrokenProcessPool as e_:
                pool_breaks += 1
                print(f'  worker pool broke ({pool_breaks}): {e_!r}; {len(pending)} tiles resubmitted', flush=True)
                if pool_breaks > 12:
                    raise
    for ti, tl in enumerate(tiles):
        y0, y1, x0, x1 = tl['bbox']
        sl = (slice(y0, y1), slice(x0, x1))
        own = (tog[lab[sl]] == ti) & (lab[sl] > 0)
        d_ = np.load(work / f'tile_{ti:04d}.npz')
        z[sl][own] = d_['z'][own]
        ledger.append(json.loads(str(d_['meta'])))
    if splice37:   # v37: the re-rolled tiles' unchanged groups take the reference checkpoint's heights (their inputs equal the reference's)
        sp37 = []
        for t37, gl37 in sorted(splice37.items()):
            y037, y137, x037, x137 = tiles[t37]['bbox']; sl37 = (slice(y037, y137), slice(x037, x137))
            with np.load(work / f'tile_{t37:04d}_ref35.npz') as d37:
                assert [int(v_) for v_ in d37['bbox']] == [y037, y137, x037, x137], f"v37: tile {t37}: the reference checkpoint's bbox"
                zr37 = np.array(d37['z'])
            zt37 = z[sl37]; n37 = 0; dm37 = 0.0
            for g37 in gl37:
                mg37 = lab[sl37] == g37
                if mg37.any():
                    dm37 = max(dm37, float(np.abs(zt37[mg37].astype(np.float64) - zr37[mg37].astype(np.float64)).max()))
                zt37[mg37] = zr37[mg37]; n37 += int(mg37.sum())
            sp37.append(dict(tile=int(t37), groups=gl37, px=n37, max_abs_change_undone_m=round(dm37, 3)))
            del zr37
        tp35_rep['splice_v37']['applied'] = sp37
        print('v37 splice:', sp37, flush=True)
    t_grow = time.perf_counter() - t0
    z_raw = z.copy()                                   # v12: the landscape model before the fits
    zz = z.astype(np.float64)
    # ---- per-range rescale to the envelope; margins with their nearest range; lones to their record summit
    scale_rec = []
    lab_r, n_r = ndimage.label(cls == 4, np.ones((3, 3), bool))
    r_of = np.ones(n_r + 1)
    sc_rlo = np.full(n_r + 1, np.nan); sc_rhi = np.full(n_r + 1, np.nan); sc_comp_rows = []     # v31 part 1: the case components' (r_lo, r_hi)
    sc_pre31 = {}; sc_glo31 = None
    if sc_on and n_r:
        # ---- v31 PART 1 pre-pass: the case components (the loop's own test, q < rtex) and ONE broad surface for them and their
        # R91 margins -- the masked low-pass of the growth (components about their base, margins about their own start) over
        # their union, so a component and its margins share the broad part across their contact (fitted apart, the
        # component's edge and the margin beside it took different broad heights: a seam of ~500 m p50 on the W1 window)
        for i, slr in enumerate(ndimage.find_objects(lab_r), 1):
            if slr is None:
                continue
            m = (lab_r[slr] == i) & ~prot[slr] & dom[slr]
            if m.sum() < 50:
                continue
            cap_i = ceil[slr][m]; fin = np.isfinite(cap_i)
            if not fin.any():
                continue
            target = float(np.median(cap_i[fin])); bl = float(zs[slr][m].min()); ach = float(np.percentile(zz[slr][m], 99))
            if (ach - bl) < 0.10 * (target - bl):
                continue
            if (target - bl) / max(ach - bl, 1.0) < sc_cfg['rtex']:
                sc_pre31[i] = (bl, slr)
        if sc_pre31:
            Gf31 = np.zeros((H, W)); Mf31 = np.zeros((H, W), bool)
            for i, (bl, slr) in sc_pre31.items():
                m = (lab_r[slr] == i) & ~prot[slr] & dom[slr]
                gv_ = Gf31[slr]; gv_[m] = np.maximum(zz[slr][m] - bl, 0.0)
                mv_ = Mf31[slr]; mv_[m] = True
            mg31 = dom & (cls == 11) & ((upl == 0) if upl is not None else True)     # v30's margin set (below)
            if ps_rel is not None:
                mg31 = mg31 & ~ps_rel & ~ps_crest
            if mg31.any():
                _, (iy31, ix31) = ndimage.distance_transform_edt(lab_r == 0, return_indices=True)
                cm_ = mg31 & np.isin(lab_r[iy31, ix31], sorted(sc_pre31))
                Gf31[cm_] = np.maximum(zz[cm_] - zs[cm_].astype(np.float64), 0.0); Mf31[cm_] = True
                del iy31, ix31, cm_
            ys31, xs31 = np.nonzero(Mf31)
            a031, a131, b031, b131 = int(ys31.min()), int(ys31.max()) + 1, int(xs31.min()), int(xs31.max()) + 1
            sc_glo31 = (a031, b031, sc_lowpass(Gf31[a031:a131, b031:b131], Mf31[a031:a131, b031:b131], sc_sig_px))
            del Gf31, Mf31, mg31, ys31, xs31
    for i, slr in enumerate(ndimage.find_objects(lab_r), 1):
        if slr is None:
            continue
        m = (lab_r[slr] == i) & ~prot[slr] & dom[slr]
        if m.sum() < 50:
            continue
        cap_i = ceil[slr][m]; fin = np.isfinite(cap_i)
        if not fin.any():
            continue
        target = float(np.median(cap_i[fin])); bl = float(zs[slr][m].min())
        zi = zz[slr]
        ach = float(np.percentile(zi[m], 99))
        if (ach - bl) < 0.10 * (target - bl):
            scale_rec.append(dict(comp=i, px=int(m.sum()), base=round(bl), p99_free=round(ach), envelope=round(target), scale=None,
                                  flag="free relief < 10% of target: unscaled"))
            continue
        r = float(np.clip((target - bl) / max(ach - bl, 1.0), 0.2, 5.0))
        q31 = (target - bl) / max(ach - bl, 1.0)
        if sc_on and q31 < sc_cfg['rtex']:
            # ---- v31 PART 1 (D30): THE TEXTURE-PRESERVING ENVELOPE FIT (the broad part scaled to the envelope, the texture kept)
            assert i in sc_pre31, f'v31: component {i} is a case component but not in the pre-pass'
            glo31_ = sc_glo31[2][slr[0].start - sc_glo31[0]:slr[0].stop - sc_glo31[0], slr[1].start - sc_glo31[1]:slr[1].stop - sc_glo31[1]][m]
            rl31, rh31, row31 = sc_tex_fit(zi, m, bl, target, q31, sc_sig_px, sc_cfg, glo_m=glo31_)
            sc_rlo[i] = rl31; sc_rhi[i] = rh31
            sc_comp_rows.append(dict(comp=i, px=int(m.sum()), base=round(bl), p99_free=round(ach), envelope=round(target), v30_scale=round(r, 3), **row31))
        else:
            zi[m] = bl + np.maximum(zi[m] - bl, 0.0) * r + np.minimum(zi[m] - bl, 0.0)
        r_of[i] = r
        scale_rec.append(dict(comp=i, px=int(m.sum()), base=round(bl), p99_free=round(ach), envelope=round(target), scale=round(r, 3)))
    marg = dom & (cls == 11) & ((upl == 0) if upl is not None else True)
    ps_marg = None
    if ps_rel is not None:
        marg = marg & ~ps_rel & ~ps_crest       # v19: the absorbed pocket cells take the pass fit, not the margin rescale
    marg_scale = None
    if marg.any() and n_r:
        _, (iy, ix) = ndimage.distance_transform_edt(lab_r == 0, return_indices=True)
        rn = r_of[lab_r[iy[marg], ix[marg]]]
        nc31 = lab_r[iy[marg], ix[marg]] if (sc_on and bool(np.isfinite(sc_rlo).any())) else None     # v31: the nearest range component
        del iy, ix
        if ps_wapp is not None:
            wm_ = ps_wapp[marg]
            gr_ = np.maximum(zz[marg] - zs[marg], 0.0)
            ps_marg = dict(px_faded=int((wm_ < 0.999).sum()), w_p10_p50=[round(float(np.percentile(wm_[wm_ < 0.999], q_)), 3) for q_ in (10, 50)] if (wm_ < 0.999).any() else None,
                           growth_removed_m_p50_p90=[round(float(np.percentile((gr_ * rn * (1.0 - wm_))[wm_ < 0.999], q_)), 1) for q_ in (50, 90)] if (wm_ < 0.999).any() else None)
            rn = rn * wm_                        # v19 (ADQ-112): the margin growth fades toward a pass on its approach sides
            del wm_, gr_
        zm31 = zz[marg].copy() if nc31 is not None else None     # v31: the margins' grown surface before the rescale
        zz[marg] = zs[marg] + np.maximum(zz[marg] - zs[marg], 0.0) * rn + np.minimum(zz[marg] - zs[marg], 0.0)
        if nc31 is not None:
            # ---- v31 PART 1: the R91 margins of a CASE component take its split (r_lo, r_hi per cell) about their own start, the
            # broad part from the pre-pass's union low-pass (shared with the component), both parts faded toward a pass (v19's
            # ps_wapp); the rest: v30's
            cmv31 = np.isfinite(sc_rlo[nc31])
            if cmv31.any():
                ym31, xm31 = np.nonzero(marg)
                yc31, xc31 = ym31[cmv31], xm31[cmv31]
                zsv31 = zs[marg][cmv31].astype(np.float64); zpv31 = zm31[cmv31]
                gv31 = np.maximum(zpv31 - zsv31, 0.0); nv31 = np.minimum(zpv31 - zsv31, 0.0)
                glo31 = sc_glo31[2][yc31 - sc_glo31[0], xc31 - sc_glo31[1]]
                rl31_ = sc_rlo[nc31[cmv31]]; rh31_ = sc_rhi[nc31[cmv31]]
                cp31 = sc_split_apply(gv31, glo31, gv31 - glo31, rl31_, rh31_, sc_cfg['split'])
                w31 = ps_wapp[marg][cmv31] if ps_wapp is not None else 1.0
                zmv31 = zz[marg]; zmv31[cmv31] = zsv31 + w31 * cp31 + nv31; zz[marg] = zmv31
                sc_rep['part1_margins'] = dict(px=int(cmv31.sum()), components=int(np.unique(nc31[cmv31]).size),
                                               r_lo_p10_p50_p90=[round(float(np.percentile(rl31_, q_)), 4) for q_ in (10, 50, 90)],
                                               r_hi_p50=round(float(np.median(rh31_)), 4),
                                               growth_kept_m_p50_p90=[round(float(np.percentile(w31 * cp31, q_)), 1) for q_ in (50, 90)],
                                               faded_px=int((np.asarray(w31) < 0.999).sum()) if ps_wapp is not None else 0)
                del ym31, xm31, yc31, xc31, zsv31, zpv31, gv31, nv31, glo31, rl31_, rh31_, cp31, w31, zmv31
            del cmv31
        del zm31
        marg_scale = dict(p10=round(float(np.percentile(rn, 10)), 3), p50=round(float(np.median(rn)), 3), p90=round(float(np.percentile(rn, 90)), 3))
    # ---- v10: UPLAND REGIONS (R94 fjord coasts, R95 lone clusters, R98 islands): fit each group to its target ----------
    # fjord / lone-cluster groups: the group MEAN meets the mean of upl_mean; islands: the group p99 meets upl_peak. The
    # per-group scale factors are smoothed across groups (15 km) so the fjord bands leave no seams; then a SOFT KNEE brings
    # every cell under upl_peak (from 80% of the span upward: rounded summits, never a flat cap); two corrective passes
    # re-meet the means the knee lowered. Linear about the start (exact for n = 1).
    upl_report = None
    upf_rep = None                      # v21 (D28): --upland-peak-fit
    isl27_rep = None                    # v27: --upland-peak-fit on the island (type-3) groups
    fit30_rep = None                    # v30: the type-2 low-headroom fallback
    if upl is not None:
        U = dom & (upl > 0)
        if U.any():
            gid = ugrp[U]; tyu = upl[U]
            zu = zz[U].astype(np.float64); zsu = (zs_fit if zs_fit is not None else zs)[U].astype(np.float64)   # v12
            tm = umean[U].astype(np.float64); tp = upeak[U].astype(np.float64)
            if upl_tr is not None:   # v12: the fjord mean pre-compensated for Stage E (FJ_E_COMP), the knee still caps at the ruled heights
                tm = np.where(tyu == 1, np.minimum(tm * FJ_E_COMP, 0.97 * tp), tm)
            sc_hm31 = None; sc_tpr31 = None; sc_hg31 = {}     # v31 part 2 (D31): the hill kinds' peak margin floor (switch: sc_hill_on)
            if sc_hill_on:
                sc_hg31 = {int(r_['group']): r_ for r_ in ((rk_rep or {}).get('regions') or []) if r_.get('kind') in sc_hcfg['kinds']}
                if sc_hg31:
                    sc_hm31 = (tyu == 2) & np.isin(gid, sorted(sc_hg31))
                    if sc_hm31.any():
                        sc_tpr31 = tp.copy()
                        tp = np.where(sc_hm31, np.maximum(tp, tm + sc_hcfg['margin']), tp)     # upl_peak' (the hill-kind cells only)
                    else:
                        sc_hm31 = None
                sc_hrep = dict(switch='sc_hill_on (set by the small-cell case)', mode=sc_hcfg['hill'], margin_floor_m=sc_hcfg['margin'], kinds=sc_hcfg['kinds'],
                               cap_k=UPL_PEAK_K, hlo_km=sc_hcfg['hlo'], gain=sc_hcfg['gain'], capshare=sc_hcfg['capshare'],
                               hill_groups=sorted(sc_hg31), px=int(sc_hm31.sum()) if sc_hm31 is not None else 0, groups=[],
                               note=None if rk_rep is not None else 'no --region-kinds: the kinds are unknown, part 2 inactive')
                if sc_rep is not None:
                    sc_rep['part2'] = sc_hrep
            order_ = np.argsort(gid, kind="stable")
            gs_, st_, ct_ = np.unique(gid[order_], return_index=True, return_counts=True)
            sig_u = max(1.0, 15.0 / step)
            den_u = ndimage.gaussian_filter(U.astype(np.float32), sig_u)

            def spread(vals):
                rc_ = np.zeros((H, W), np.float32); rc_[U] = vals[np.searchsorted(gs_, gid)]
                num_ = ndimage.gaussian_filter(rc_, sig_u)
                return np.where(den_u > 1e-6, num_ / np.maximum(den_u, 1e-6), 1.0)[U]

            def knee(v, zsv, cap):
                k0 = zsv + 0.8 * (cap - zsv)
                span = np.maximum(cap - k0, 1e-3)
                return np.where(v > k0, k0 + span * np.tanh((v - k0) / span), v)
            r_g = np.ones(gs_.size)
            for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                idx = order_[s0:s0 + c0_]
                if tyu[idx[0]] == 4:                      # v12: canyon plateaus keep their explicit plateau
                    r_g[j] = 1.0; continue
                if tyu[idx[0]] == 3:
                    base = float(np.percentile(zsu[idx], 5)); ach = float(np.percentile(zu[idx], 99)); tgt = float(tp[idx].max())
                    r_g[j] = (tgt - base) / max(ach - base, 1.0)
                else:
                    r_g[j] = (tm[idx].mean() - zsu[idx].mean()) / max(zu[idx].mean() - zsu[idx].mean(), 1.0)
            # ---- v30: THE LOW-HEADROOM FALLBACK. A type-2 group whose mean-fit scale r_g exceeds UPL_SCALE_MAX is not scaled
            # (Kethara KE-2: the model's net rise -8 m, r_g 104 -> clip 20, the relief x 20, the cap pinned on 42%): a SHAPED
            # additive lift z_l = z + lambda (upl_mean - start)+ meets its mean with the model's relief unscaled; 'symmetric': the
            # relief around the target then scaled to the peak margin, z = upl_mean + s (z_l - upl_mean), s = min(1, 1 / e99)
            # (the mean kept), the knee below; 'v21': z_l, then v21's p99 step and adj passes. The group enters the spread at 1.
            fb_g = np.array([bool(tyu[order_[s0]] == 2 and r_g[j] > UPL_SCALE_MAX) for j, s0 in enumerate(st_)], bool)
            fbs30 = fb_g if UPL_FALLBACK_MODE == "symmetric" else np.zeros_like(fb_g)
            fit30_rep = dict(scale_max=UPL_SCALE_MAX, mode=UPL_FALLBACK_MODE, groups=[])
            rg_raw30 = r_g.copy()
            fb30 = None; zfb30 = None; fbs_on30 = False
            if fb_g.any():
                fb30 = fb_g[np.searchsorted(gs_, gid)]
                fbs_on30 = bool(fbs30.any())
                zfb30 = zu.copy()
            for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                idx = order_[s0:s0 + c0_]
                if tyu[idx[0]] != 2:
                    continue
                row30 = dict(group=int(gs_[j]), px=int(c0_), r_g=round(float(rg_raw30[j]), 3), fallback=bool(fb_g[j]))
                if fb_g[j]:
                    rise_ = np.maximum(tm[idx] - zsu[idx], 0.0)
                    lam_ = float((tm[idx].mean() - zu[idx].mean()) / max(float(rise_.mean()), 1e-6))
                    zl_ = zu[idx] + lam_ * rise_
                    mgj_ = np.maximum(tp[idx] - tm[idx], 1e-3)
                    ab_ = zl_ > tm[idx]
                    el_ = float(np.percentile(((zl_ - tm[idx]) / mgj_)[ab_], 99)) if ab_.any() else 0.0
                    s_ = (min(1.0, 1.0 / el_) if el_ > 0.0 else 1.0) if fbs30[j] else 1.0
                    zfb30[idx] = tm[idx] + s_ * (zl_ - tm[idx]) if fbs30[j] else zl_
                    lf_ = lam_ * rise_
                    row30.update(net_model_rise_m=round(float(zu[idx].mean() - zsu[idx].mean()), 1), lam=round(lam_, 4),
                                 lift_m_mean=round(float(lf_.mean()), 1), lift_m_p10_p50_p90=[round(float(np.percentile(lf_, q_)), 1) for q_ in (10, 50, 90)],
                                 e99_lift=round(el_, 3), s=round(s_, 4),
                                 rel_err_before=round(abs(float(zu[idx].mean()) - float(tm[idx].mean())) / max(float(tm[idx].mean()), 1.0), 4))
                    del rise_, zl_, mgj_, ab_, lf_
                fit30_rep['groups'].append(row30)
            sc_keep31 = None; sc_zk31 = None; sc_rows31 = {}
            if sc_hm31 is not None:
                # ---- v31 PART 2 (D31): every hill-kind group is fitted on the widened margin (upl_peak' above); with hill = keep a
                # group that takes v30's symmetric fallback is refitted with the model's relief KEPT (sc_keep_fit) -- its values
                # replace v30's (and the knees applied to v30's fallback surface) just before the fit's report rows
                clsU31 = cls[U]; yU31, xU31 = np.nonzero(U)
                for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                    idx = order_[s0:s0 + c0_]
                    if not sc_hm31[idx[0]]:
                        continue
                    mr_ = sc_tpr31[idx] - tm[idx]; mw_ = tp[idx] - tm[idx]
                    row_ = dict(group=int(gs_[j]), region=sc_hg31[int(gs_[j])].get('region'), kind=sc_hg31[int(gs_[j])].get('kind'), px=int(c0_),
                                fallback_v30=bool(fb_g[j]), r_g=round(float(rg_raw30[j]), 3),
                                margin_ruled_m_p10_p50_p90=[round(float(np.percentile(mr_, q_)), 1) for q_ in (10, 50, 90)],
                                margin_widened_m_p10_p50_p90=[round(float(np.percentile(mw_, q_)), 1) for q_ in (10, 50, 90)],
                                widened_share=round(float((mw_ > mr_ + 1e-9).mean()), 4))
                    if fb_g[j] and fbs30[j] and sc_hcfg['hill'] == 'keep':
                        zk_, inf_ = sc_keep_fit(zu[idx], zsu[idx], tm[idx], tp[idx], UPL_PEAK_K, sc_hcfg['capshare'], sc_hcfg['gain'], clsU31[idx] == 6,
                                                yU31[idx], xU31[idx], (sc_hcfg['hlo'] / sc_hcfg['dyx'][0], sc_hcfg['hlo'] / sc_hcfg['dyx'][1]))
                        if sc_keep31 is None:
                            sc_keep31 = np.zeros(gid.size, bool); sc_zk31 = np.zeros(gid.size)
                        sc_keep31[idx] = True; sc_zk31[idx] = zk_
                        row_.update(fit=f"keep: the model's local relief (its departure from the ruled mean above a {sc_hcfg['hlo']:g} km low-pass) x gain on upl_mean, under the rational soft cap toward tm + UPL_PEAK_K (tp' - tm), the mean met by a constant", **inf_)
                        del zk_
                    elif fb_g[j]:
                        row_.update(fit="floor: v30's symmetric fallback on the widened margin")
                    else:
                        row_.update(fit="floor: v10 / v21 on the widened margin")
                    sc_rows31[j] = row_
                print('v31 part 2 (hill kinds):', [{k_: r_.get(k_) for k_ in ('group', 'region', 'px', 'fallback_v30', 'margin_ruled_m_p10_p50_p90', 'gain', 'c_m', 'within5_cap_all', 'within5_cap_hills')}
                                                   for r_ in sc_rows31.values()], flush=True)
            hh_gU = None; hh_exU = None; hh_rows32 = {}; hh_yx32 = None     # v32 (3): the hill-kind groups' cells (U order), their exclusion, the rows
            if hh_cfg is not None and hh_groups:
                # ---- v32 (3): ONE FIT FOR EVERY HILL-KIND GROUP, whatever its r_g (R106-1): v30's shaped additive lift
                # z_l = z + lambda (upl_mean - start)+ meeting the group mean, then the symmetric scale about the mean
                # z = tm + s (z_l - tm), s = min(1, 1 / e99'), e99' = the p99 of (z_l - tm) / margin' over the cells above the
                # mean, margin' = max(upl_peak - upl_mean, margin) per cell; (2) the cells within excl km of a lone stamp are left
                # out of lambda's means and of e99' (they take the same transform: no seam). The groups then take v30's
                # symmetric-fallback path: no adjustment pass, no v21 p99 step, the 15-km spread at 1; the knee at
                # tm + UPL_PEAK_K margin' (the widened peak tp' below; the final override) and the ceiling lifted to it
                hh_gv = np.array([bool(tyu[order_[s0]] == 2 and int(gs_[j]) in hh_groups) for j, s0 in enumerate(st_)], bool)
                if hh_gv.any():
                    hh_exU = hh_excl[U] if hh_excl is not None else np.zeros(gid.size, bool)
                    if zfb30 is None:
                        zfb30 = zu.copy()
                    rkg32 = {int(r_['group']): r_ for r_ in ((rk_rep or {}).get('regions') or [])}
                    p1g32 = {int(r_['group']): r_ for r_ in ((hh_rep.get('part1') or {}).get('groups') or [])}
                    for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                        if not hh_gv[j]:
                            continue
                        idx = order_[s0:s0 + c0_]
                        tmj = tm[idx]; zuj = zu[idx]; zsj = zsu[idx]
                        ex_ = hh_exU[idx]; ne_ = ~ex_; all_ = False
                        if int(ne_.sum()) < HH_MIN_PX:
                            ne_ = np.ones(idx.size, bool); all_ = True
                        rise_ = np.maximum(tmj - zsj, 0.0)
                        lam_ = float((tmj[ne_].mean() - zuj[ne_].mean()) / max(float(rise_[ne_].mean()), 1e-6))
                        zl_ = zuj + lam_ * rise_
                        mr_ = tp[idx] - tmj
                        mw_ = np.maximum(mr_, hh_cfg['margin'])
                        ab_ = (zl_ > tmj) & ne_
                        e99_ = float(np.percentile(((zl_ - tmj) / mw_)[ab_], 99)) if ab_.any() else 0.0
                        s_ = min(1.0, 1.0 / e99_) if e99_ > 0.0 else 1.0
                        loc32 = None
                        if hh_cfg['sloc'] > 0.0 and ab_.any():
                            # (3) option sloc: THE SYMMETRIC SCALE LOCAL (hh_local_s), lambda re-met for it (the kept cells' mean exact)
                            if hh_yx32 is None:
                                hh_yx32 = np.nonzero(U)
                            dys_, dxs_ = (float(v_) for v_ in nt.mean_step_km())
                            By_, Bx_ = max(2, int(round(hh_cfg['sloc'] / dys_))), max(2, int(round(hh_cfg['sloc'] / dxs_)))
                            yyj_ = hh_yx32[0][idx] + y0w; xxj_ = hh_yx32[1][idx] + x0w
                            lam0_ = lam_
                            for _ in range(HH_SLOC_ITER):
                                sc_, li_ = hh_local_s((zl_ - tmj) / mw_, ab_, yyj_, xxj_, By_, Bx_, s_)
                                lam_ = float((sc_[ne_] * (tmj[ne_] - zuj[ne_])).sum() / max(float((sc_[ne_] * rise_[ne_]).sum()), 1e-6))
                                zl_ = zuj + lam_ * rise_; ab_ = (zl_ > tmj) & ne_
                            zfb30[idx] = tmj + sc_ * (zl_ - tmj)
                            loc32 = dict(sloc_km=hh_cfg['sloc'], lam_group=round(lam0_, 4), s_group=round(s_, 4), iterations=HH_SLOC_ITER,
                                         s_cell_p10_p50_p90=[round(float(np.percentile(sc_, q_)), 4) for q_ in (10, 50, 90)], **li_)
                            del sc_, yyj_, xxj_
                        else:
                            zfb30[idx] = tmj + s_ * (zl_ - tmj)
                        tp[idx] = tmj + mw_          # the widened peak tp' = max(upl_peak, upl_mean + margin): v21's cap and ceiling lift
                        g_ = int(gs_[j]); rk_ = rkg32.get(g_, {}); p1_ = p1g32.get(g_, {})
                        lf_ = lam_ * rise_
                        hh_rows32[j] = dict(group=g_, region=rk_.get('region'), kind=rk_.get('kind'), px=int(c0_), excluded_px=int(ex_.sum()),
                                            excluded_share=round(float(ex_.mean()), 4), stats_over_all_cells=all_,
                                            r_g_v30=round(float(rg_raw30[j]), 3), v30_fallback=bool(fb_g[j]),
                                            margin_ruled_m_p10_p50_p90=[round(float(np.percentile(mr_, q_)), 1) for q_ in (10, 50, 90)],
                                            margin_widened_m_p10_p50_p90=[round(float(np.percentile(mw_, q_)), 1) for q_ in (10, 50, 90)],
                                            widened_share=round(float((mw_ > mr_ + 1e-9).mean()), 4),
                                            uplift_mult_v21_p10_p50_p90=p1_.get('mult_v21_p10_p50_p90'), uplift_mult_v32_p10_p50_p90=p1_.get('mult_v32_p10_p50_p90'),
                                            net_model_rise_m=round(float(zuj[ne_].mean() - zsj[ne_].mean()), 1),
                                            rel_err_model=round(abs(float(zuj[ne_].mean()) - float(tmj[ne_].mean())) / max(float(tmj[ne_].mean()), 1.0), 4),
                                            lam=round(lam_, 4), lift_m_p10_p50_p90=[round(float(np.percentile(lf_, q_)), 1) for q_ in (10, 50, 90)],
                                            e99_prime=round(e99_, 3), s=round(s_, 4),
                                            model_excess_over_margin_p50_p90=[round(float(np.percentile(((zl_ - tmj) / mw_)[ab_], q_)), 3) for q_ in (50, 90)] if ab_.any() else None,
                                            scale=('local: ' + json.dumps(loc32)) if loc32 is not None else 'one s for the group (R106-1)')
                        del tmj, zuj, zsj, ex_, ne_, rise_, zl_, mr_, mw_, ab_, lf_
                    hh_gU = hh_gv[np.searchsorted(gs_, gid)]
                    for row30 in fit30_rep['groups']:
                        if int(row30['group']) in hh_groups:
                            row30['superseded_by_v32'] = True
                    fb_g = fb_g | hh_gv; fbs30 = fbs30 | hh_gv     # v30's symmetric-fallback path: no adj pass, no v21 p99 step, spread at 1
                    fb30 = fb_g[np.searchsorted(gs_, gid)]; fbs_on30 = bool(fbs30.any())
                    print('v32 (3) hill-kind fit:', [{k_: r_[k_] for k_ in ('group', 'region', 'px', 'excluded_px', 'r_g_v30', 'lam', 'e99_prime', 's')} for r_ in hh_rows32.values()], flush=True)
            r_g = np.clip(r_g, 0.02, 20.0)
            if fb_g.any():
                r_g[fb_g] = 1.0     # v30: the fallback groups' effective scale (no x 20 bleed into their neighbours)
                print('v30 low-headroom fallback:', [{k_: r_[k_] for k_ in ('group', 'px', 'r_g', 'lam', 'lift_m_mean', 'e99_lift', 's')}
                                                     for r_ in fit30_rep['groups'] if r_['fallback']], flush=True)
            rs = spread(r_g)
            zfit30 = zsu + np.maximum(zu - zsu, 0.0) * rs + np.minimum(zu - zsu, 0.0)
            if fb30 is not None:
                zfit30 = np.where(fb30, zfb30, zfit30)
            zu2 = knee(zfit30, zsu, tp)
            del zfit30
            for _ in range(2):
                adj = np.ones(gs_.size)
                for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                    idx = order_[s0:s0 + c0_]
                    if tyu[idx[0]] in (3, 4) or fbs30[j]:     # v30: the symmetric fallback keeps its mean
                        continue
                    b_ = zsu[idx].mean()
                    adj[j] = np.clip((tm[idx].mean() - b_) / max(zu2[idx].mean() - b_, 1.0), 0.5, 2.0)
                ra = spread(adj)
                zu2 = knee(zsu + np.maximum(zu2 - zsu, 0.0) * ra + np.minimum(zu2 - zsu, 0.0), zsu, tp)
                if fbs_on30:
                    zu2 = np.where(fb30 & fbs30[np.searchsorted(gs_, gid)], knee(zfb30, zsu, tp), zu2)     # v30: no neighbour adj bleed
            # ---- v21 (D28, --upland-peak-fit): THE P99 FIT of the type-2 groups (lone clusters, bound regions). v10 meets the
            # group MEAN, the model's dissection stands far above the thin peak margin (tp - tm) and the knee under tp pinned
            # about half of the region cells within 5 m of it (a smooth cap). From the mean fit BEFORE any knee: per group
            # e99 = the p99 of (z - tm) / (tp - tm) over its cells above tm; e99 > 1 scales the above-mean excess by 1 / e99
            # (the factor spread 15 km, as r_g); the mean is re-met by v10's two adj passes, their knee capping at
            # tm + UPL_PEAK_K (tp - tm); the ceiling of those cells is lifted to that cap. Types 1, 3, 4: v20's result.
            if a.upland_peak_fit:
                t2 = tyu == 2
                upf_rep = dict(enabled=True, k=UPL_PEAK_K, px=int(t2.sum()), per_type={}, groups=[])
                if t2.any():
                    zb = zsu + np.maximum(zu - zsu, 0.0) * rs + np.minimum(zu - zsu, 0.0)     # the mean fit, no knee
                    if fb30 is not None:
                        zb = np.where(fb30, zfb30, zb)     # v30: the fallback groups' lifted (and, symmetric, margin-scaled) surface
                    mg21 = np.maximum(tp - tm, 1e-3)
                    capp = tm + UPL_PEAK_K * (tp - tm)
                    f_g = np.ones(gs_.size); rows21 = {}
                    for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                        idx = order_[s0:s0 + c0_]
                        if tyu[idx[0]] != 2 or fbs30[j]:     # v30: the symmetric fallback is already scaled to the margin
                            continue
                        ab_ = idx[zb[idx] > tm[idx]]
                        e99_ = float(np.percentile((zb[ab_] - tm[ab_]) / mg21[ab_], 99)) if ab_.size else 0.0
                        if e99_ > 1.0:
                            f_g[j] = 1.0 / e99_
                        rows21[j] = dict(group=int(gs_[j]), px=int(c0_), e99_before=round(e99_, 3), factor=round(float(f_g[j]), 4),
                                         rel_err_before=round(abs(float(zb[idx].mean()) - float(tm[idx].mean())) / max(float(tm[idx].mean()), 1.0), 4))
                    fs21 = spread(f_g)
                    zb = np.where(t2 & (zb > tm), tm + (zb - tm) * fs21, zb)
                    for _ in range(2):
                        adj = np.ones(gs_.size)
                        for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                            idx = order_[s0:s0 + c0_]
                            if tyu[idx[0]] != 2 or fbs30[j]:     # v30
                                continue
                            b_ = zsu[idx].mean()
                            adj[j] = np.clip((tm[idx].mean() - b_) / max(zb[idx].mean() - b_, 1.0), 0.5, 2.0)
                        ra = spread(adj)
                        zb = knee(zsu + np.maximum(zb - zsu, 0.0) * ra + np.minimum(zb - zsu, 0.0), zsu, capp)
                    if fbs_on30:
                        zb = np.where(fb30 & fbs30[np.searchsorted(gs_, gid)], knee(zfb30, zsu, capp), zb)     # v30: the knee at v21's cap
                    zu2 = np.where(t2, zb, zu2)
                    cU_ = ceil[U]; cU_[t2] = np.maximum(cU_[t2], capp[t2]); ceil[U] = cU_
                    for tcode, tname in ((1, 'fjord'), (2, 'lone_cluster'), (3, 'island')):
                        er_, ea_ = [], []
                        for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                            idx = order_[s0:s0 + c0_]
                            if tyu[idx[0]] != tcode:
                                continue
                            er_.append(abs(float(zu2[idx].mean()) - float(tm[idx].mean())) / max(float(tm[idx].mean()), 1.0))
                            ab_ = idx[zu2[idx] > tm[idx]]
                            ea_.append(float(np.percentile((zu2[ab_] - tm[ab_]) / mg21[ab_], 99)) if ab_.size else 0.0)
                            if j in rows21:
                                rows21[j].update(rel_err_after=round(er_[-1], 4), e99_after=round(ea_[-1], 3),
                                                 within5_field_peak_fit=round(float((zu2[idx] >= tp[idx] - 5.0).mean()), 4),
                                                 within5_cap_fit=round(float((zu2[idx] >= capp[idx] - 5.0).mean()), 4))
                        if er_:
                            upf_rep['per_type'][tname] = dict(groups=len(er_), rel_err_mean_p50=round(float(np.median(er_)), 4), rel_err_mean_max=round(float(np.max(er_)), 4),
                                                              e99_after_p50=round(float(np.median(ea_)), 3), e99_after_max=round(float(np.max(ea_)), 3))
                    if 'lone_cluster' in upf_rep['per_type'] and rows21:
                        eb_ = [r_['e99_before'] for r_ in rows21.values()]
                        upf_rep['per_type']['lone_cluster'].update(e99_before_p50=round(float(np.median(eb_)), 3), e99_before_max=round(float(np.max(eb_)), 3))
                    upf_rep['groups'] = [rows21[j] for j in sorted(rows21)]
                    del zb, mg21, capp, f_g, fs21
                # ---- v27 (--upland-peak-fit): THE ISLAND PEAK FIT. v10 scales each island group so that its p99 meets the level
                # L = max(upl_peak) (base = p5 of the start) and caps every cell with a tanh knee under its own upl_peak from 80% of
                # the span: the uncarved plateau top sat on a smooth cap at ~0.92 L. The scale is kept; the knee's cap becomes the
                # cell's upl_peak + (capL - L), capL = L + UPL_ISL_K (L - base), <= UPL_ISL_MAX_M, <= a higher drawn stamp's own
                # target (lone_target / a range's ceiling) touching the island, >= L; the ceiling of those cells is lifted to it.
                t3 = tyu == 3
                if t3.any():
                    isl27_rep = dict(enabled=True, k=UPL_ISL_K, max_m=UPL_ISL_MAX_M, px=int(t3.sum()), groups=[])
                    zb3 = zsu + np.maximum(zu - zsu, 0.0) * rs + np.minimum(zu - zsu, 0.0)     # v10's p99-to-level scale, no knee
                    cap3 = tp.copy()
                    yU27, xU27 = np.nonzero(U)
                    st_lab27, n_st27 = ndimage.label(np.isin(cls, (4, 5)), np.ones((3, 3), bool))
                    st_top27 = None
                    if n_st27:
                        tgt27 = np.where(cls == 5, ltgt if ltgt is not None else z_rec, np.where(np.isfinite(ceil), ceil, -np.inf)).astype(np.float64)
                        st_top27 = np.asarray(ndimage.maximum(np.where(np.isin(cls, (4, 5)), tgt27, -np.inf), st_lab27, np.arange(n_st27 + 1)), np.float64)
                        del tgt27
                    rows27 = {}
                    for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                        idx = order_[s0:s0 + c0_]
                        if tyu[idx[0]] != 3:
                            continue
                        L27 = float(tp[idx].max()); b27 = float(np.percentile(zsu[idx], 5))
                        capL = min(L27 + UPL_ISL_K * max(L27 - b27, 0.0), UPL_ISL_MAX_M)
                        S27 = None
                        if st_top27 is not None:
                            ys_, xs_ = yU27[idx], xU27[idx]
                            a0_, a1_ = max(0, int(ys_.min()) - 3), min(H, int(ys_.max()) + 4); b0_, b1_ = max(0, int(xs_.min()) - 3), min(W, int(xs_.max()) + 4)
                            gm_ = np.zeros((a1_ - a0_, b1_ - b0_), bool); gm_[ys_ - a0_, xs_ - b0_] = True
                            gm_ = ndimage.binary_dilation(gm_, np.ones((3, 3), bool), 2)
                            ls_ = np.unique(st_lab27[a0_:a1_, b0_:b1_][gm_]); ls_ = ls_[ls_ > 0]
                            if ls_.size:
                                S27 = float(st_top27[ls_].max())
                                if np.isfinite(S27) and S27 > L27:
                                    capL = min(capL, S27)
                            del gm_
                        capL = max(capL, L27)
                        cap3[idx] = tp[idx] + (capL - L27)
                        rows27[j] = dict(group=int(gs_[j]), px=int(c0_), level_m=round(L27, 1), base_m=round(b27, 1), cap_m=round(capL, 1),
                                         stamp_target_m=round(S27, 1) if S27 is not None and np.isfinite(S27) else None,
                                         p99_before=round(float(np.percentile(zu2[idx], 99)), 1),
                                         within5_field_peak_before=round(float((zu2[idx] >= tp[idx] - 5.0).mean()), 4),
                                         above_level_before=round(float((zu2[idx] > L27 + 0.5).mean()), 4))
                    zk3 = knee(zb3, zsu, cap3)
                    zu2 = np.where(t3, zk3, zu2)
                    cU_ = ceil[U]; cU_[t3] = np.maximum(cU_[t3], cap3[t3]); ceil[U] = cU_
                    for j, r27 in rows27.items():
                        idx = order_[st_[j]:st_[j] + ct_[j]]
                        L27 = r27['level_m']
                        r27.update(p99_after=round(float(np.percentile(zu2[idx], 99)), 1), max_after=round(float(zu2[idx].max()), 1),
                                   within5_field_peak_after=round(float((zu2[idx] >= tp[idx] - 5.0).mean()), 4),
                                   within5_new_ceiling_after=round(float((zu2[idx] >= cap3[idx] - 5.0).mean()), 4),
                                   above_level_after=round(float((zu2[idx] > tp[idx].max() + 0.5).mean()), 4))
                    isl27_rep['groups'] = [rows27[j] for j in sorted(rows27)]
                    print('v27 island peak fit:', [{k_: r_[k_] for k_ in ('group', 'level_m', 'cap_m', 'p99_before', 'p99_after', 'within5_field_peak_before', 'within5_field_peak_after', 'above_level_after')}
                                                   for r_ in isl27_rep['groups'][:12]], ('... %d groups' % len(rows27)) if len(rows27) > 12 else '', flush=True)
                    del zb3, cap3, zk3, yU27, xU27, st_lab27
            if fjd_cfg is not None and fjd_cfg['peakfit'] > 0 and (tyu == 1).any():
                # ---- v28 (--fjord-detail, peakfit=1): THE FJORD PEAK FIT (v21's D28 fit on the type-1 groups). v10 meets each fjord
                # group's MEAN (x FJ_E_COMP) and caps every cell with a tanh knee under upl_peak from 80% of the span record ->
                # peak; the fjord mean itself sits at ~0.8 of that span, so the whole above-mean half of the upland -- the
                # uncarved remnants, grown far above upl_peak by the transient uplift -- is crushed onto a smooth cap (D25; the
                # model's raw surface has no smooth cells). From the mean fit BEFORE any knee: per group e99 = the p99 of
                # (z - tm) / (tp - tm) over its cells above tm; e99 > 1 scales the above-mean excess by 1 / e99 (the factor spread
                # 15 km, as r_g); the mean is re-met by v10's two adj passes, their knee capping at tm + peakk (tp - tm); the
                # ceiling of those cells is lifted to that cap. The group means (the R94 profile) are re-met exactly as v10's.
                t1f = tyu == 1
                zb1 = zsu + np.maximum(zu - zsu, 0.0) * rs + np.minimum(zu - zsu, 0.0)     # v10's mean fit, no knee
                mg1 = np.maximum(tp - tm, 1e-3)
                cap1 = tm + fjd_cfg['peakk'] * (tp - tm)
                f1 = np.ones(gs_.size); rows28 = {}
                for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                    idx = order_[s0:s0 + c0_]
                    if tyu[idx[0]] != 1:
                        continue
                    ab_ = idx[zb1[idx] > tm[idx]]
                    e99_ = float(np.percentile((zb1[ab_] - tm[ab_]) / mg1[ab_], 99)) if ab_.size else 0.0
                    if e99_ > 1.0:
                        f1[j] = 1.0 / e99_
                    rows28[j] = dict(group=int(gs_[j]), px=int(c0_), e99_before=round(e99_, 3), factor=round(float(f1[j]), 4),
                                     p99_v27=round(float(np.percentile(zu2[idx], 99)), 1), peak_p99=round(float(np.percentile(tp[idx], 99)), 1),
                                     within5_peak_v27=round(float((zu2[idx] >= tp[idx] - 5.0).mean()), 4))
                fs1 = spread(f1)
                zb1 = np.where(t1f & (zb1 > tm), tm + (zb1 - tm) * fs1, zb1)
                for _ in range(2):
                    adj = np.ones(gs_.size)
                    for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                        idx = order_[s0:s0 + c0_]
                        if tyu[idx[0]] != 1:
                            continue
                        b_ = zsu[idx].mean()
                        adj[j] = np.clip((tm[idx].mean() - b_) / max(zb1[idx].mean() - b_, 1.0), 0.5, 2.0)
                    ra = spread(adj)
                    zb1 = knee(zsu + np.maximum(zb1 - zsu, 0.0) * ra + np.minimum(zb1 - zsu, 0.0), zsu, cap1)
                zu2 = np.where(t1f, zb1, zu2)
                cU_ = ceil[U]; cU_[t1f] = np.maximum(cU_[t1f], cap1[t1f]); ceil[U] = cU_
                for j, r_ in rows28.items():
                    idx = order_[st_[j]:st_[j] + ct_[j]]
                    ab_ = idx[zu2[idx] > tm[idx]]
                    r_.update(rel_err_mean_after=round(abs(float(zu2[idx].mean()) - float(tm[idx].mean())) / max(float(tm[idx].mean()), 1.0), 4),
                              e99_after=round(float(np.percentile((zu2[ab_] - tm[ab_]) / mg1[ab_], 99)), 3) if ab_.size else 0.0,
                              p99_after=round(float(np.percentile(zu2[idx], 99)), 1), within5_cap_after=round(float((zu2[idx] >= cap1[idx] - 5.0).mean()), 4))
                fjd_rep['peak_fit'] = dict(k=fjd_cfg['peakk'], groups=[rows28[j] for j in sorted(rows28)])
                print('v28 fjord peak fit:', [{k_: r_[k_] for k_ in ('group', 'px', 'e99_before', 'factor', 'p99_v27', 'p99_after', 'peak_p99', 'rel_err_mean_after')} for r_ in fjd_rep['peak_fit']['groups'][:10]], flush=True)
                del zb1, mg1, cap1, f1, fs1
            if sc_hm31 is not None:
                if sc_keep31 is not None:
                    zu2 = np.where(sc_keep31, sc_zk31, zu2)     # v31 part 2: the kept-relief fit (it carries its own soft cap)
                cap31 = tm + UPL_PEAK_K * (tp - tm) if a.upland_peak_fit else tp.copy()
                if sc_keep31 is not None:
                    cap31 = np.where(sc_keep31, tm + UPL_PEAK_K * (tp - tm), cap31)
                cU_ = ceil[U]; cU_[sc_hm31] = np.maximum(cU_[sc_hm31], cap31[sc_hm31]); ceil[U] = cU_     # the ceiling lifted to the case cap
                for j, row_ in sc_rows31.items():
                    idx = order_[st_[j]:st_[j] + ct_[j]]
                    mw_ = np.maximum(tp[idx] - tm[idx], 1e-3); ab_ = zu2[idx] > tm[idx]
                    row_.update(rel_err_mean=round(abs(float(zu2[idx].mean()) - float(tm[idx].mean())) / max(float(tm[idx].mean()), 1.0), 5),
                                e99_widened=round(float(np.percentile(((zu2[idx] - tm[idx]) / mw_)[ab_], 99)), 3) if ab_.any() else None,
                                within5_case_cap=round(float((zu2[idx] >= cap31[idx] - 5.0).mean()), 4),
                                within5_ceiling=round(float((zu2[idx] >= cU_[idx] - 5.0).mean()), 4),
                                above_ruled_peak_share=round(float((zu2[idx] > sc_tpr31[idx] + 0.01).mean()), 4))
                sc_hrep['groups'] = [sc_rows31[j] for j in sorted(sc_rows31)]
                print('v31 part 2 fit:', [{k_: r_.get(k_) for k_ in ('group', 'fit', 'rel_err_mean', 'e99_widened', 'within5_case_cap', 'within5_ceiling')}
                                          for r_ in sc_hrep['groups']], flush=True)
                del cap31
            if hh_gU is not None:
                # ---- v32 (3): the hill-kind groups' fitted surface under the knee at tm + UPL_PEAK_K margin' (== v21's cap with
                # --upland-peak-fit: then this line changes nothing), the ceiling lifted to it
                caphh32 = tm + UPL_PEAK_K * (tp - tm)
                zu2 = np.where(hh_gU, knee(zfb30, zsu, caphh32), zu2)
                cU_ = ceil[U]; cU_[hh_gU] = np.maximum(cU_[hh_gU], caphh32[hh_gU]); ceil[U] = cU_
                for j, row_ in hh_rows32.items():
                    idx = order_[st_[j]:st_[j] + ct_[j]]
                    ne_ = np.ones(idx.size, bool) if row_['stats_over_all_cells'] else ~hh_exU[idx]
                    mw_ = np.maximum(tp[idx] - tm[idx], 1e-3); zv_ = zu2[idx]; tv_ = tm[idx]; ab_ = (zv_ > tv_) & ne_
                    at_ = zv_ >= caphh32[idx] - 5.0
                    row_['fit'] = dict(rel_err_mean_all=round(abs(float(zv_.mean()) - float(tv_.mean())) / max(float(tv_.mean()), 1.0), 5),
                                       rel_err_mean_kept=round(abs(float(zv_[ne_].mean()) - float(tv_[ne_].mean())) / max(float(tv_[ne_].mean()), 1.0), 5),
                                       e99_after_kept=round(float(np.percentile(((zv_ - tv_) / mw_)[ab_], 99)), 3) if ab_.any() else None,
                                       within5_cap_all=round(float(at_.mean()), 4), within5_cap_kept=round(float(at_[ne_].mean()), 4),
                                       within5_cap_excluded=round(float(at_[~ne_].mean()), 4) if (~ne_).any() else None,
                                       within5_ceiling=round(float((zv_ >= cU_[idx] - 5.0).mean()), 4),
                                       above_ruled_peak_share=round(float((zv_ > upeak[U][idx] + 0.01).mean()), 4))
                    del ne_, mw_, zv_, tv_, ab_, at_
                hh_rep['groups'] = [hh_rows32[j] for j in sorted(hh_rows32)]
                print('v32 (3) hill-kind fit (at the fit):', [dict(group=r_['group'], **r_['fit']) for r_ in hh_rep['groups']], flush=True)
                del caphh32
            if fit30_rep is not None and fb30 is not None:
                cfin30 = ceil[U]
                for row30 in fit30_rep['groups']:
                    if not row30['fallback']:
                        continue
                    j = int(np.searchsorted(gs_, row30['group']))
                    idx = order_[st_[j]:st_[j] + ct_[j]]
                    mgj_ = np.maximum(tp[idx] - tm[idx], 1e-3); ab_ = zu2[idx] > tm[idx]
                    row30.update(rel_err_after=round(abs(float(zu2[idx].mean()) - float(tm[idx].mean())) / max(float(tm[idx].mean()), 1.0), 4),
                                 e99_after=round(float(np.percentile(((zu2[idx] - tm[idx]) / mgj_)[ab_], 99)), 3) if ab_.any() else None,
                                 within5_cap_fit=round(float((zu2[idx] >= np.where(np.isfinite(cfin30[idx]), cfin30[idx], np.inf) - 5.0).mean()), 4),
                                 within5_field_peak_fit=round(float((zu2[idx] >= tp[idx] - 5.0).mean()), 4))
                print('v30 fallback fit:', [{k_: r_.get(k_) for k_ in ('group', 'rel_err_before', 'rel_err_after', 'e99_after', 'within5_cap_fit', 'within5_field_peak_fit')}
                                            for r_ in fit30_rep['groups'] if r_['fallback']], flush=True)
                del cfin30
            zz[U] = zu2
            if upl_tr is not None:
                # v12: plateau stamps (lones and hills touching an upland) take the plateau's own height change,
                # added (a multiplicative fit about their low record start dropped their flanks by up to 2 km)
                LM = upl_tr & ~U & dom
                if LM.any():
                    dzu = zu - zsu; eff = zu2 - zu
                    ef_ = np.zeros((H, W), np.float32); ef_[U] = eff
                    wt_ = np.zeros((H, W), np.float32); wt_[U] = 1.0
                    sg2 = max(1.0, LONE_BG_KM / step)
                    efs = ndimage.gaussian_filter(ef_, sg2) / np.maximum(ndimage.gaussian_filter(wt_, sg2), 1e-6)
                    zz[LM] = zz[LM] + efs[LM]
                    if a.plateau_hill_ceiling and phc_hills is not None:
                        # v16 (D27): the plateau hills' ceiling follows the plateau's fitted height change, as their surface just did
                        LMh_ = LM & phc_hills & np.isfinite(ceil)
                        if a.plateau_hill_base_fit:
                            phc_efs = np.zeros((H, W), np.float64); phc_efs[LM] = efs[LM]     # v18
                        if LMh_.any():
                            ceil[LMh_] = ceil[LMh_] + efs[LMh_].astype(np.float64)
                            phc_rep['fit_follow_m'] = dict(px=int(LMh_.sum()), p50=round(float(np.median(efs[LMh_])), 1), p10=round(float(np.percentile(efs[LMh_], 10)), 1), p90=round(float(np.percentile(efs[LMh_], 90)), 1))
                        del LMh_
                    del dzu, eff, ef_, wt_, efs
            if cbase is not None and chgt is not None and (U & (upl == 4) & (chgt > 0)).any():     # v36: only with strata cells
                # v12: STRATA BENCHES on the canyon plateaus: flat-lying layers make benches a function of elevation;
                # the plateau top (q = 1) and the trunk floor are unchanged, the walls take STRATA_N steps
                C4 = U & (upl == 4) & (chgt > 0)
                q_ = np.clip((zz[C4] - cbase[C4]) / np.maximum(chgt[C4], 1.0), 0.0, 1.0)
                t_ = q_ * STRATA_N; fl_ = np.floor(t_); fr_ = t_ - fl_
                sm_ = np.clip((fr_ - (1.0 - STRATA_RISE)) / STRATA_RISE, 0.0, 1.0); sm_ = sm_ * sm_ * (3 - 2 * sm_)
                qb_ = np.minimum((fl_ + sm_) / STRATA_N, 1.0)
                zz[C4] = cbase[C4] + chgt[C4] * ((1.0 - STRATA_BLEND) * q_ + STRATA_BLEND * qb_)
                cv4 = np.maximum(zs[C4] - z_raw[C4], 0.0)
                canyon_rep = dict(px=int(C4.sum()), carved_m=dict(p50=round(float(np.median(cv4)), 1), p90=round(float(np.percentile(cv4, 90)), 1),
                                  max=round(float(cv4.max()), 1)), share_carved_gt_300m=round(float((cv4 > 300).mean()), 4),
                                  strata=dict(n=STRATA_N, rise=STRATA_RISE, blend=STRATA_BLEND))
                print('v12 canyon plateaus:', canyon_rep, flush=True)
                # v13: THE INNER GORGE (R99; defect D18). The landscape model carves the side canyons down to the trunk, but
                # the trunk is a held course one cell wide: at 1.9 km the systems read as raised tablelands with no trench
                # (the S12 review against the Colorado Plateau ETOPO at the same km/px, where the Grand Canyon is a sinuous
                # band 2-6 px wide). After the fit and the benches each trunk is cut into a GORGE: the floor on the trunk's
                # graded profile; a half-width of GORGE_KW km per km of depth (the Grand Canyon: ~16 km rim to rim at 1.8 km),
                # clipped to GORGE_W; a stepped wall (an inner gorge, a sloped platform, two cliff bands, the rim slope;
                # GORGE_KNOTS, monotone) whose bench positions wander +-8% (x2.5 sd) along the course; up to the local rim, the
                # uncarved plateau start smoothed over the plateau cells. It only lowers, and only plateau cells.
                gorge_rep = None
                if ctrunk is not None and ctrunk.any() and not a.no_gorge:
                    from scipy.interpolate import PchipInterpolator
                    dyk_, dxk_ = nt.mean_step_km()
                    near_ = ndimage.binary_dilation(C4, iterations=int(np.ceil(GORGE_W[1] / min(dyk_, dxk_))) + 2)
                    trk_ = ctrunk & near_
                    if trk_.any():
                        dtr_, (iyt_, ixt_) = ndimage.distance_transform_edt(~trk_, sampling=(dyk_, dxk_), return_indices=True)
                        zfl_ = zz[iyt_, ixt_]
                        del iyt_, ixt_
                        sgr_ = max(1.0, 6.0 / step)
                        wr_ = ndimage.gaussian_filter(C4.astype(np.float32), sgr_)
                        rim_ = ndimage.gaussian_filter(np.where(C4, zs, 0.0).astype(np.float32), sgr_) / np.maximum(wr_, 1e-6)
                        dep_ = np.maximum(rim_ - zfl_, 0.0)
                        wg_ = np.clip(GORGE_KW * dep_ / 1000.0, GORGE_W[0], GORGE_W[1])
                        nb_ = NZ.value_noise((Hf, Wf), max(2.0, 25.0 / step), slug, 'lem_v13', 'gorge_bench', octaves=2)[sw].astype(np.float64)
                        nb_ = np.clip((nb_ - nb_.mean()) / max(float(nb_.std()), 1e-9), -2.5, 2.5)
                        fpr_ = PchipInterpolator(np.array([k_[0] for k_ in GORGE_KNOTS]), np.array([k_[1] for k_ in GORGE_KNOTS]))
                        t_g = np.clip(dtr_ / np.maximum(wg_, 1e-3) * (1.0 + 0.08 * nb_), 0.0, 1.0)
                        gz_ = zfl_ + dep_ * fpr_(t_g)
                        G_ = C4 & (dtr_ < wg_ * 1.25)
                        low_ = G_ & (gz_ < zz)
                        lw_ = (zz - gz_)[low_]
                        zz[low_] = gz_[low_]
                        gorge_rep = dict(trunk_px=int(trk_.sum()), corridor_px=int(G_.sum()), lowered_px=int(low_.sum()),
                                         depth_m_p50_max=[round(float(np.median(dep_[trk_ | G_])), 1), round(float(dep_[G_].max()), 1)] if G_.any() else None,
                                         halfwidth_km_p10_p50_p90=[round(float(np.percentile(wg_[G_], q)), 2) for q in (10, 50, 90)] if G_.any() else None,
                                         lowered_m_p50_p90_max=[round(float(np.median(lw_)), 1), round(float(np.percentile(lw_, 90)), 1), round(float(lw_.max()), 1)] if lw_.size else None,
                                         kw_km_per_km=GORGE_KW, w_clip_km=GORGE_W, knots=GORGE_KNOTS)
                        print('v13 inner gorge:', gorge_rep, flush=True)
                        del dtr_, zfl_, wr_, rim_, dep_, wg_, nb_, t_g, gz_, G_, low_
                if canyon_rep is not None:
                    canyon_rep['gorge_v13'] = gorge_rep
            upl_report = {}
            for tcode, tname in ((1, "fjord"), (2, "lone_cluster"), (3, "island")):
                mm = tyu == tcode
                if not mm.any():
                    continue
                errs, over = [], 0
                for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                    idx = order_[s0:s0 + c0_]
                    if tyu[idx[0]] != tcode:
                        continue
                    if tcode == 3:
                        errs.append(abs(float(np.percentile(zu2[idx], 99)) - float(tp[idx].max())) / max(float(tp[idx].max()), 1.0))
                    else:
                        errs.append(abs(zu2[idx].mean() - tm[idx].mean()) / max(tm[idx].mean(), 1.0))
                over = int((zu2[mm] > tp[mm] + 0.01).sum())
                upl_report[tname] = dict(px=int(mm.sum()), groups=int(len(errs)), rel_err_p50=round(float(np.median(errs)), 4) if errs else None,
                                         rel_err_p95=round(float(np.percentile(errs, 95)), 4) if errs else None, cells_over_peak=over,
                                         scale_p10_p50_p90=[round(float(np.percentile(rs[mm], q)), 3) for q in (10, 50, 90)])
            print("v10 uplands:", upl_report, flush=True)
            del zu, zsu, tm, tp, zu2, rs, den_u
    lab_l, n_l = ndimage.label(cls == 5, np.ones((3, 3), bool))
    lobj = ndimage.find_objects(lab_l)
    n_sec = 0
    n_low23 = [0]      # v23 (F46): plateau lones lowered to their target by the multiplicative fit
    # ---- v19 (ADQ-113 / R100-5, D24): LONE PROMINENCE. Every lone is fitted AFTER the hills (deferred, below). A lone whose
    # target stands less than P_min above its local base (the ring median of the fitted surface) or under the ring's p90
    # (its high ground, range cells aside) takes a new target max(base + max(record relief, P_min), p90 + P_min / 2),
    # capped by its tier cap; the part a cap prevents (or all of it, --lone-prominence-mode lower) is taken by lowering
    # the upland around it.
    lp_on = bool(a.lone_prominence)
    lp_rows = {}; lp_lower = []; lp_done = np.zeros((H, W), bool) if lp_on else None
    lp_rpx = max(2, int(round(LONE_RING_KM / step)))

    def lp_step(i_):
        sl_ = lobj[i_ - 1]
        return nt.step_at((sl_[0].start + sl_[0].stop) / 2.0 + y0w, (sl_[1].start + sl_[1].stop) / 2.0 + x0w)     # v34: the adapter

    def lone_centred_cone(i_, sll_, m_, top_):
        """v20 (L8): a lone the rule re-based is built as a cone centred on the stamp core, carrying the model's own
        incisions, when the raise exceeds its modelled relief (its summit above the stamp's edge median; the R102-6 wording)
        OR its modelled summit lies more than LONE_CORE_OFF x r_eq off the core (the tilted ridge the wording was meant to
        catch: on LP 148 and ET 16 the raise does NOT exceed the modelled relief -- agent_A's v20 probe). False = the v8-v14 fit."""
        row_ = lp_rows[i_]
        base_ = float(row_["base_fit"])
        dyk_, dxk_ = lp_step(i_)
        px_ = int(m_.sum()); r_eq_ = float(np.sqrt(px_ * dyk_ * dxk_ / np.pi))
        r_c = r_eq_ + max(LONE_SKIRT_CELLS * 0.5 * (dyk_ + dxk_), LONE_SKIRT_FRAC * r_eq_)
        pad_ = int(np.ceil(r_c / min(dyk_, dxk_))) + 3
        ya_, yb_ = max(0, sll_[0].start - pad_), min(H, sll_[0].stop + pad_)
        xa_, xb_ = max(0, sll_[1].start - pad_), min(W, sll_[1].stop + pad_)
        s3_ = (slice(ya_, yb_), slice(xa_, xb_))
        mm_ = (lab_l[s3_] == i_) & ~prot[s3_]
        de_ = ndimage.distance_transform_edt(mm_, sampling=(dyk_, dxk_))
        ys_, xs_ = np.nonzero(mm_ & (de_ >= LONE_CORE_FRAC * float(de_.max())))
        yc_, xc_ = np.nonzero(mm_)
        cy0_, cx0_ = float(yc_.mean()), float(xc_.mean())
        k_ = int(np.argmin(np.hypot((ys_ - cy0_) * dyk_, (xs_ - cx0_) * dxk_)))
        cy_, cx_ = int(ys_[k_]), int(xs_[k_])
        zb_ = zz[s3_]
        ed_ = mm_ & ~ndimage.binary_erosion(mm_)
        bl_ = float(np.median(zb_[ed_])) if ed_.any() else float(zb_[mm_].min())
        ach_ = float(zb_[mm_].max())
        rel_mod = max(ach_ - bl_, 0.0)
        ty_, tx_ = np.unravel_index(np.argmax(np.where(mm_, zb_, -np.inf)), mm_.shape)
        off_ = float(np.hypot((ty_ - cy_) * dyk_, (tx_ - cx_) * dxk_))
        row_["centred_cone_test"] = dict(raise_m=round(top_ - ach_, 1), modelled_relief_m=round(rel_mod, 1), modelled_summit_off_core_km=round(off_, 1),
                                         r_eq_km=round(r_eq_, 2), raise_exceeds_relief=bool(top_ - ach_ > rel_mod), off_core=bool(off_ > LONE_CORE_OFF * r_eq_))
        if not (top_ - ach_ > rel_mod or off_ > LONE_CORE_OFF * r_eq_):
            return False
        Yc_, Xc_ = np.mgrid[0:mm_.shape[0], 0:mm_.shape[1]]
        d_ = np.hypot((Yc_ - cy_) * dyk_, (Xc_ - cx_) * dxk_)
        T_ = base_ + (top_ - base_) * np.clip(1.0 - d_ / max(r_c, 1e-6), 0.0, 1.0) ** 1.5
        inc_ =np.clip(zb_ - ndimage.gaussian_filter(zb_, 1.5), -LONE_INC_FRAC * (top_ - base_), 0.0)   # the model's incisions only
        tgt_ = T_ + inc_
        tgt_[cy_, cx_] = top_
        skirt_ = (d_ < r_c) & dom[s3_] & ~(lab_l[s3_] > 0)
        if ps_rel is not None:
            skirt_ &= ~ps_rel[s3_] & ~ps_crest[s3_] & ~ps_spur[s3_]
        up_ = mm_ | (skirt_ & (tgt_ > zb_))
        z_old_ = zb_.copy()
        zb_[up_] = tgt_[up_]
        # the carried incisions must drain: closed depressions inside the rebuilt cone are filled to their spill level
        # (draft 3: craters of 6.8 m on LP 148 and 118.1 m on ET 16 where a model valley was cut off by the raised skirt)
        fz_ = _fill_from_edge(zb_, ndimage.binary_dilation(up_, S8_, 2))
        zb_[up_] = np.maximum(zb_[up_], fz_[up_])
        rz_ = (zb_ - z_old_)[up_]
        tgt_ = zb_.copy()
        cb_ = ceil[s3_]; cb_[up_] = np.maximum(cb_[up_], tgt_[up_])
        ld_ = lp_done[s3_]; ld_[up_] = True
        row_["centred_cone"] = dict(core_yx=[int(ya_ + cy_ + y0w), int(xa_ + cx_ + x0w)], r_cone_km=round(r_c, 2), modelled_relief_m=round(rel_mod, 1),
                                    raise_m=round(top_ - ach_, 1), modelled_summit_off_core_km=round(off_, 1), lone_px=int(mm_.sum()), skirt_px=int((up_ & ~mm_).sum()),
                                    changed_m_p50_min_max=[round(float(np.median(rz_)), 1), round(float(rz_.min()), 1), round(float(rz_.max()), 1)])
        return True

    def lp_rebase(i_, sll_, top_):
        s2_, mm_, _ = lone_ring(lab_l, i_, sll_, cls, lp_rpx)
        dyk_, dxk_ = lp_step(i_)
        ck_ = lone_checks(zz, z_rec, cls, lab_l, i_, sll_, lp_rpx, dyk_, dxk_, exclude=lp_done)
        base_, pmin_, rtop_, p90_ = ck_["base"], ck_["p_min"], ck_["record_top"], ck_["ring_p90"]
        row_ = dict(lone=int(i_), px=ck_["px"], target_old=round(top_, 1), base_fit=base_, ring_p90_fit=p90_, record_relief=ck_["record_relief"], p_min=pmin_)
        if top_ >= base_ + pmin_ - 0.5 and top_ >= p90_ - 0.5:
            row_["action"] = "none"
            lp_rows[i_] = row_
            return top_
        want_ = ck_["want"]              # max(base + max(record relief, P_min), ring p90 + P_min / 2)
        cap_ = lone_cap(rtop_, top_)
        new_ = top_ if a.lone_prominence_mode == "lower" else min(want_, cap_)
        dl_ = want_ - new_
        row_.update(action=("raise" if dl_ <= 0.5 else ("raise+lower" if new_ > top_ + 0.5 else "lower")), target_new=round(new_, 1),
                    target_new_exact=float(new_), tier_cap=round(cap_, 1), lower_m=round(max(dl_, 0.0), 1))
        if dl_ > 0.5:
            lp_lower.append((i_, dl_))
        if new_ > top_:
            cb_ = ceil[s2_]; cb_[mm_] = np.maximum(cb_[mm_], new_)     # the lone's ceiling IS its target: re-based with it
        lp_rows[i_] = row_
        return new_
    def lone_fit(i, sll, m, top):
        '''v19: the v8-v14 lone fit to its target `top` (the loop body of v18, verbatim)'''
        nonlocal n_sec
        zi = zz[sll]
        plat_ = upl_tr is not None and bool(upl_tr[sll][m].any())
        if plat_:   # v12: a plateau lone: additive summit correction, nil at its footprint edge, exact at the summit
            ed_ = m & ~ndimage.binary_erosion(m)
            bl = float(np.median(zi[ed_])) if ed_.any() else float(zi[m].min()); ach = float(zi[m].max())
            if lp_on and top < ach - 0.5 and ach - bl > 1.0:
                # v23 (F46): LOWERED to its target -> a multiplicative fit about the edge level (the additive form
                # below, made for raising, lifts interior cells above the target when the raw summit exceeds it;
                # the ceiling clamp then flattens them into a mesa of tied tops: ET lone 25 on the v22 check)
                r23_ = (top - bl) / (ach - bl)
                zi[m] = np.where(zi[m] > bl, bl + (zi[m] - bl) * r23_, zi[m])
                n_low23[0] += 1
            else:
                q_ = np.clip((zi[m] - bl) / max(ach - bl, 1.0), 0.0, 1.0)
                zi[m] = zi[m] + (top - ach) * q_ ** 1.5
            bl = ach = 0.0     # no multiplicative rescale below
        else:
            bl = float(zs[sll][m].min()); ach = float(zi[m].max())
        if ach - bl > 1.0:
            rl = float(np.clip((top - bl) / (ach - bl), HILL_CLIP[0], 5.0))   # lones: the free relief can exceed 5x the record (family acc)
            zi[m] = bl + np.maximum(zi[m] - bl, 0.0) * rl + np.minimum(zi[m] - bl, 0.0)
        if ach - bl > 1.0 or plat_:
            # v8: one summit per lone (R22): secondary tops within SUMMIT_BAND_M of the top and > SUMMIT_SEP_KM away are lowered
            # (v14: plateau lones too -- they skip the linear rescale above)
            t_ = float(zi[m].max())
            iy_, ix_ = np.unravel_index(np.argmax(np.where(m, zi, -np.inf)), zi.shape)
            yy_, xx_ = np.nonzero(m & (zi >= t_ - SUMMIT_BAND_M))
            far_ = np.hypot(yy_ - iy_, xx_ - ix_) * step > SUMMIT_SEP_KM
            if far_.any():
                zi[yy_[far_], xx_[far_]] = t_ - SUMMIT_BAND_M
                n_sec += int(far_.sum())
    lp_deferred = []
    core_targets62 = []
    for i, sll in enumerate(lobj, 1):
        if sll is None:
            continue
        m = (lab_l[sll] == i) & ~prot[sll]
        if m.sum() < 5:
            continue
        top = float(ltgt[sll][m].max()) if ltgt is not None else float(z_rec[sll][m].max())   # v10: R94-raised summits
        if lp_on:
            lp_deferred.append((i, top))          # v19 (ADQ-113): fitted after the hills, on its ring's final heights
            continue
        lone_fit(i, sll, m, top)
    # hills (R19: variance on the local mean): each hill component's grown relief is rescaled so its p99 meets the
    # component's record p99 (the authored hill height), about the component start; then the hill cap (record + 100)
    lab_h, n_h = ndimage.label((cls == 6) & dom & ((upl == 0) if upl is not None else True) & ((~upl_tr) if upl_tr is not None else True), np.ones((3, 3), bool))   # v12: not the plateau hills
    hill_scale = []
    for i, slh in enumerate(ndimage.find_objects(lab_h), 1):
        if slh is None:
            continue
        m = lab_h[slh] == i
        if m.sum() < 5:
            continue
        zi = zz[slh]
        bl = float(zs[slh][m].min()); tgt = float(np.percentile(z_rec[slh][m], 99)); ach = float(np.percentile(zi[m], 99))
        if ach - bl > 1.0 and tgt > bl:
            r = float(np.clip((tgt - bl) / (ach - bl), HILL_CLIP[0], HILL_CLIP[1]))
            zi[m] = bl + np.maximum(zi[m] - bl, 0.0) * r + np.minimum(zi[m] - bl, 0.0)
            hill_scale.append(r)
    # v18 (D27, third step): the PLATEAU hills are rescaled about a PER-CELL base -- the plateau level of the raise (bgp)
    # plus the plateau fit's change (efs) -- so that each component's p99 relief above the base meets the stamp's authored
    # relief (record p99 - record minimum); cells below the base are untouched (the ordinary-hill rule on the plateau)
    phb_rep = None
    if a.plateau_hill_ceiling and a.plateau_hill_base_fit and phc_hills is not None and phc_bgp is not None:
        base_ = phc_bgp + (phc_efs if phc_efs is not None else 0.0)
        lab_ph, n_ph = ndimage.label(phc_hills & dom, np.ones((3, 3), bool))
        phb_scale = []; phb_rel = []; phb_grown = []
        for i, slp in enumerate(ndimage.find_objects(lab_ph), 1):
            if slp is None:
                continue
            m = lab_ph[slp] == i
            if m.sum() < 5:
                continue
            zi = zz[slp]; bi = base_[slp]
            grown = float(np.percentile((zi - bi)[m], 99))
            rel_rec = float(np.percentile(z_rec[slp][m], 99) - z_rec[slp][m].min())
            if grown > 1.0 and rel_rec > 1.0:
                r = float(np.clip(rel_rec / grown, HILL_CLIP[0], HILL_CLIP[1]))
                zi[m] = np.where(zi[m] > bi[m], bi[m] + (zi[m] - bi[m]) * r, zi[m])
                phb_scale.append(r); phb_rel.append(rel_rec); phb_grown.append(grown)
        phb_rep = dict(components=int(n_ph), fitted=len(phb_scale),
                       scale_p10_p50_p90=[round(float(np.percentile(phb_scale, q)), 3) for q in (10, 50, 90)] if phb_scale else None,
                       grown_relief_m_p10_p50_p90=[round(float(np.percentile(phb_grown, q)), 1) for q in (10, 50, 90)] if phb_grown else None,
                       authored_relief_m_p10_p50_p90=[round(float(np.percentile(phb_rel, q)), 1) for q in (10, 50, 90)] if phb_rel else None)
        print('v18 plateau-hill base fit (D27):', phb_rep, flush=True)
        del base_
    # v19 (ADQ-112 / R100-4, D23): THE PASS FIT. The approaches were carved by the landscape model from the saddle start
    # (erosion only). The model's change is rescaled linearly about the start so the carving p90 meets min(PASS_GULLY_M,
    # PASS_GULLY_FRAC x the drop p50) (shallow gullies, spurs and benches, not a notch), faded to nil at the crest over
    # PASS_TAPER_Q of the half-route; the far end follows the side's FITTED surface (the change of the nearest approach cell
    # since its start, blended in by smoothstep(q): continuity at the polygon edge); every approach cell stays
    # PASS_GRADE_MIN below its crest.
    ps_fit = []
    if ps_rows:
        for r_ in ps_rows:
            bs_ = r_["bs"]; rl_ = r_["rel"]
            if not rl_.any():
                continue
            z0 = r_["z0"]; zb_ = zz[bs_]
            carve_ = np.maximum(z0 - zb_, 0.0); dep_ = np.maximum(zb_ - z0, 0.0)
            w_ = _smooth01(r_["q"] / PASS_TAPER_Q)
            wc_ = (w_ * carve_)[rl_]
            dt_ = min(PASS_GULLY_M, PASS_GULLY_FRAC * float(np.median(r_["drop"][rl_])))
            p90_ = float(np.percentile(wc_, 90))
            rk_ = float(np.clip(dt_ / max(p90_, 1.0), PASS_FIT_CLIP[0], PASS_FIT_CLIP[1]))
            iy_, ix_ = r_["near_iy"], r_["near_ix"]
            e_ = zb_[iy_, ix_] - zs[bs_].astype(np.float64)[iy_, ix_]
            # a LINEAR rescale of the model's change about the saddle start (carving and deposits alike: the hill rule, R19,
            # about the start), faded to nil at the crest; the far end follows the side's fitted surface
            wd_ = (w_ * dep_)[rl_]
            pd90_ = float(np.percentile(wd_, 90)) if wd_.size else 0.0
            rkd_ = min(rk_, dt_ / max(pd90_, 1.0))            # v20: the deposits scaled to the target too (<= rk)
            new_ = z0 + w_ * (rk_ * np.minimum(zb_ - z0, 0.0) + rkd_ * np.maximum(zb_ - z0, 0.0)) + e_ * _smooth01(r_["q"])
            new_ = np.minimum(new_, r_["Hc"] - PASS_GRADE_MIN * r_["gc"] * 1000.0)
            zb_[rl_] = new_[rl_]
            # the DIVIDE INTO THE FLANKS: the released approaches lower the base level beside the flanks, and the landscape
            # model cut the flank feet next to the crest ends below the col (a way round the pass, the draft tests). The
            # crest's extension (the spur) is HELD in the model at crest + tol + PASS_SPUR_G x distance; this floor on any spur
            # cell left in the domain only guards (0 cells expected; reported)
            ff_ = r_["spur_floor"]
            cb_ = np.where(np.isfinite(ceil[bs_]), ceil[bs_], np.inf)
            fm_ = dom[bs_] & np.isfinite(ff_) & (zb_ < ff_)
            fok_ = fm_ & (cb_ >= ff_)
            fr_ = (ff_ - zb_)[fok_]
            zb_[fok_] = ff_[fok_]
            ps_fit.append(dict(id=r_["id"], raw_carve_p90_m=round(p90_, 1), target_m=round(dt_, 1), scale=round(rk_, 3), deposit_scale_v20=round(rkd_, 3),
                               spur_px=int(r_["spur"].sum()), spur_floor_px=int(fok_.sum()),
                               spur_floor_raise_m_p50_max=[round(float(np.median(fr_)), 1), round(float(fr_.max()), 1)] if fr_.size else None,
                               spur_floor_capped_px=int((fm_ & ~fok_).sum()),
                               drop_p50_m=round(float(np.median(r_["drop"][rl_])), 1), deposit_p90_m=round(float(np.percentile(dep_[rl_], 90)), 1),
                               side_shift_m_p10_p50_p90=[round(float(np.percentile(e_[rl_], q_)), 1) for q_ in (10, 50, 90)]))
        print("v19 pass fit (ADQ-112):", ps_fit, flush=True)
    # v19 (ADQ-113 / R100-5, D24): the LOWERING (a capped raise, or --lone-prominence-mode lower): the upland cells around
    # the lone dip by the missing prominence, fully to LONE_RING_KM and fading over max(LONE_LOWER_KM, 3 r_eq) along a
    # seeded warped distance (no circle); never below the record; the lone itself is then rebuilt as the cone to its target
    # (no pedestal step), or reported infeasible. Then the CONES: every lone (any size) still under P_min or with a spike summit takes a
    # cone -- base + (summit - base)(1 - d/r_c)^1.5 out to r_c = r_eq + max(2 cells, r_eq/2) -- that only raises domain
    # cells (no moat, no crater, no single-cell spike); their ceilings are lifted to the cone and the knee skips them.
    lp_rep_fit = None
    if lp_on:
        # the DEFERRED lones: the target is decided on the ring's final heights (the hills fitted), then the v8-v14 fit
        for i_, top_ in lp_deferred:
            sll_ = lobj[i_ - 1]
            m_ = (lab_l[sll_] == i_) & ~prot[sll_]
            if a.lone_core_target:
                if ltgt is None:
                    raise SystemExit("REFUSED v62: local lone target field missing")
                cy62, cx62 = np.unravel_index(np.argmax(np.where(m_, zz[sll_], -np.inf)), m_.shape)
                local62 = float(ltgt[sll_][cy62, cx62])
                if not np.isfinite(local62):
                    raise SystemExit("REFUSED v62: nonfinite core target")
                core_targets62.append(dict(lone=int(i_), y=int(sll_[0].start + cy62 + y0w), x=int(sll_[1].start + cx62 + x0w),
                    component_target_m=float(top_), core_target_m=local62, model_height_m=float(zz[sll_][cy62, cx62]),
                    source_height_m=float(z_rec[sll_][cy62, cx62]), source_peak_m=float(z_rec[sll_][m_].max())))
                top_ = local62
            new_ = lp_rebase(i_, sll_, top_)
            if new_ > top_ + 0.5 and lone_centred_cone(i_, sll_, m_, new_):     # v20 (L8): the cone centred on the stamp core
                continue
            lone_fit(i_, sll_, m_, new_)
        # the lones the v8 loop skipped (< 5 px): a capped raise (auto) or the lower mode also takes the lowering
        for i_, sll_ in enumerate(lobj, 1):
            if sll_ is None or i_ in lp_rows:
                continue
            dyk_, dxk_ = lp_step(i_)
            ck_ = lone_checks(zz, z_rec, cls, lab_l, i_, sll_, lp_rpx, dyk_, dxk_)
            if ck_["prom_ok"]:
                continue
            want_ = ck_["want"]
            cap_ = lone_cap(ck_["record_top"], ck_["top"])
            dl_ = (want_ - ck_["top"]) if a.lone_prominence_mode == "lower" else (want_ - cap_)
            if dl_ > 0.5:
                lp_rows[i_] = dict(lone=int(i_), px=ck_["px"], target_old=ck_["top"], base_fit=ck_["base"], record_relief=ck_["record_relief"],
                                   p_min=ck_["p_min"], action="lower", tier_cap=round(cap_, 1), lower_m=round(dl_, 1))
                lp_lower.append((i_, dl_))
        lowered_ = []
        if lp_lower:
            nzw_ = NZ.value_noise((Hf, Wf), max(2.0, 6.0 / step), slug, "lem_v19", "lone_lower", octaves=2)[sw].astype(np.float64)
            nzw_ = np.clip((nzw_ - nzw_.mean()) / max(float(nzw_.std()), 1e-9), -2.5, 2.5)
            lone_any_ = cls == 5
            for (i_, dl_) in lp_lower:
                sll_ = lobj[i_ - 1]
                dyk_, dxk_ = lp_step(i_)
                px_ = int((lab_l[sll_] == i_).sum()); r_eq_ = float(np.sqrt(px_ * dyk_ * dxk_ / np.pi))
                R_ = max(LONE_LOWER_KM, 3.0 * r_eq_)
                pad_ = int(np.ceil(1.3 * R_ / min(dyk_, dxk_))) + 2
                ya_, yb_ = max(0, sll_[0].start - pad_), min(H, sll_[0].stop + pad_)
                xa_, xb_ = max(0, sll_[1].start - pad_), min(W, sll_[1].stop + pad_)
                s3_ = (slice(ya_, yb_), slice(xa_, xb_))
                mm_ = lab_l[s3_] == i_
                d_ = ndimage.distance_transform_edt(~mm_, sampling=(dyk_, dxk_)) * (1.0 + 0.2 * nzw_[s3_])
                w_ = 1.0 - _smooth01((d_ - LONE_RING_KM) / max(R_ - LONE_RING_KM, 1e-6))
                cells_ = (upl_tr[s3_] if upl_tr is not None else np.zeros_like(mm_)) & dom[s3_] & ~lone_any_[s3_] & (w_ > 0)
                if ps_rel is not None:
                    cells_ &= ~ps_rel[s3_] & ~ps_crest[s3_]
                zb_ = zz[s3_]
                before_ = zb_[cells_].copy()
                zb_[cells_] = np.maximum(zb_[cells_] - dl_ * w_[cells_], z_rec[s3_][cells_].astype(np.float64))
                got_ = before_ - zb_[cells_]            # (the lone itself is rebuilt as a cone to its target below)
                lowered_.append(dict(lone=int(i_), wanted_m=round(dl_, 1), radius_km=round(R_, 1), cells=int(cells_.sum()),
                                     lowered_m_p50_max=[round(float(np.median(got_)), 1), round(float(got_.max()), 1)] if got_.size else None,
                                     floor_limited_px=int((before_ - dl_ * w_[cells_] < z_rec[s3_][cells_]).sum())))
                lp_rows[i_]["lowering"] = lowered_[-1]
            del nzw_
        coned_ = []
        lone_any_ = cls == 5
        lp_top_fix = []; lp_second = []          # v22: the single-top fixes (A1) and the second pass (A4)

        def lp_cone_win(sll_, r_c, dyk_, dxk_):
            # v22: the cone's window: v20's pad plus the ring, so the fill region (A3) lies inside it
            pad_ = int(np.ceil(r_c / min(dyk_, dxk_))) + lp_rpx + 4
            ya_, yb_ = max(0, sll_[0].start - pad_), min(H, sll_[0].stop + pad_)
            xa_, xb_ = max(0, sll_[1].start - pad_), min(W, sll_[1].stop + pad_)
            return (slice(ya_, yb_), slice(xa_, xb_))

        def lp_fill(s3_, mm_, up_, z_pre=None):
            # v22 (A3): the closed depressions of the footprint, its 2-cell ring and the raised cells filled to their spill
            # level. The spill surface is taken over the footprint dilated by the check's own ring (lone_checks fills over
            # that region; a smaller one leaves depressions spilling across its 2-cell boundary) plus the raised cells
            # dilated by 2. Only domain cells, not other lones, not pass cells, are raised; the rest is reported (blocked,
            # with its depth before the cone when z_pre is given: a held plain pit the cone did not make)
            zb_ = zz[s3_]; dm_ = dom[s3_]
            ring2_ = ndimage.binary_dilation(mm_, S8_, 2)
            reg_ = ndimage.binary_dilation(mm_, S8_, lp_rpx) | ndimage.binary_dilation(up_, S8_, 2)
            own_ = dm_ & (mm_ | ~lone_any_[s3_])
            if ps_rel is not None:
                own_ &= ~ps_rel[s3_] & ~ps_crest[s3_]
            fz_ = _fill_from_edge(zb_, reg_)
            dep_ = fz_ - zb_
            fset_ = (ring2_ | up_) & own_
            fl_ = fset_ & (dep_ > 1e-6)
            blk_ = (ring2_ | up_) & ~fset_ & (dep_ > 1e-6)
            fd_ = dep_[fl_]
            zb_[fl_] = fz_[fl_]
            cb_ = ceil[s3_]; cb_[fl_] = np.maximum(cb_[fl_], zb_[fl_])
            ld_ = lp_done[s3_]; ld_[fl_] = True
            rec_ = dict(px=int(fl_.sum()), depth_m_p50_max=[round(float(np.median(fd_)), 1), round(float(fd_.max()), 1)] if fd_.size else None,
                        blocked_px=int(blk_.sum()), blocked_depth_max_m=round(float(dep_[blk_].max()), 1) if blk_.any() else None)
            if blk_.any() and z_pre is not None:
                rec_["blocked_depth_before_cone_max_m"] = round(float((_fill_from_edge(z_pre, reg_) - z_pre)[blk_].max()), 1)
            return fl_, rec_

        def lp_cone(i_, sll_, ck_, top_c, lowered_lone, dyk_, dxk_, reason_):
            # v22 (A1-A3): the cone of the CONES loop (and of the second pass): base + (top - base)(1 - d/r_c)^1.5 out to
            # r_c = r_eq + max(2 cells, r_eq/2), only raising domain cells (the footprint forced for a lowered lone), now
            # (A1) apexed on the current summit unless its top exceeds every footprint cell (then the stamp core, v20),
            # (A2) carrying the model's incisions, (A3) with the depressions filled, and (A1) one top asserted
            r_eq_ = ck_["r_eq_km"]
            r_c = r_eq_ + max(LONE_SKIRT_CELLS * 0.5 * (dyk_ + dxk_), LONE_SKIRT_FRAC * r_eq_)
            s3_ = lp_cone_win(sll_, r_c, dyk_, dxk_)
            mm_ = lab_l[s3_] == i_
            zb_ = zz[s3_]; dm_ = dom[s3_]
            cur_top = float(zb_[mm_].max())
            cand_ = mm_ & dm_
            if not cand_.any():
                cand_ = mm_
            if top_c > cur_top + 0.5:            # a raise above every existing footprint cell: the stamp core (v20)
                dcore_ = ndimage.distance_transform_edt(mm_)
                cy_, cx_ = np.unravel_index(np.argmax(np.where(mm_, dcore_ + 1e-3 * zb_, -np.inf)), mm_.shape)
                apex_ = "core"
            else:                                # a spike cone or a capped raise: the current summit cell
                cy_, cx_ = np.unravel_index(np.argmax(np.where(cand_, zb_, -np.inf)), mm_.shape)
                apex_ = "summit"
            base_ = ck_["base"]
            rel_ = max(top_c - base_, 0.0)
            Yc_, Xc_ = np.mgrid[0:mm_.shape[0], 0:mm_.shape[1]]
            d_ = np.hypot((Yc_ - cy_) * dyk_, (Xc_ - cx_) * dxk_)
            T_ = base_ + (top_c - base_) * np.clip(1.0 - d_ / max(r_c, 1e-6), 0.0, 1.0) ** 1.5
            inc_ = np.clip(zb_ - ndimage.gaussian_filter(zb_, 1.5), -LONE_INC_FRAC * rel_, 0.0)   # (A2) the model's incisions only
            cells_ = (d_ < r_c) & dm_ & (mm_ | ~lone_any_[s3_])
            if ps_rel is not None:
                cells_ &= ~ps_rel[s3_] & ~ps_crest[s3_]
            # (A2) the apex's 8 neighbours carry their incisions only down to 0.8 x the spike limit (the frozen test)
            ya3_, yb3_, xa3_, xb3_ = max(0, cy_ - 1), min(mm_.shape[0], cy_ + 2), max(0, cx_ - 1), min(mm_.shape[1], cx_ + 2)
            nbm_ = np.ones((yb3_ - ya3_, xb3_ - xa3_), bool); nbm_[cy_ - ya3_, cx_ - xa3_] = False
            T3_, i3_, z3_, c3_ = T_[ya3_:yb3_, xa3_:xb3_], inc_[ya3_:yb3_, xa3_:xb3_], zb_[ya3_:yb3_, xa3_:xb3_], cells_[ya3_:yb3_, xa3_:xb3_]
            lim_ = 0.8 * max(LONE_SPIKE_M, LONE_SPIKE_FRAC * rel_)
            n3_ = int(nbm_.sum())
            v0_ = np.where(c3_ & (T3_ > z3_), T3_, z3_)[nbm_]                 # the neighbours with the cone, incisions aside
            dv_ = np.where(c3_ & (T3_ + i3_ > z3_), T3_ + i3_, z3_)[nbm_] - v0_   # ... what the incisions take off them (<= 0)
            s_inc = 1.0
            if n3_ and dv_.sum() < 0.0:
                s_inc = float(np.clip((v0_.sum() - n3_ * (top_c - lim_)) / -dv_.sum(), 0.0, 1.0))
                i3_[nbm_] = i3_[nbm_] * s_inc
            tgt_ = T_ + inc_
            tgt_[cy_, cx_] = top_c                                            # the apex exact
            up_ = cells_ & (tgt_ > zb_)
            if lowered_lone:             # the lone is rebuilt as the cone to its target (its cells above the cone come down too)
                up_ = up_ | (cells_ & mm_)
            if dm_[cy_, cx_]:
                up_[cy_, cx_] = True
            rz_ = (tgt_ - zb_)[up_]
            z_old_ = zb_.copy()
            zb_[up_] = tgt_[up_]
            cb_ = ceil[s3_]; cb_[up_] = np.maximum(cb_[up_], tgt_[up_])
            ld_ = lp_done[s3_]; ld_[up_] = True
            fl_, frec_ = lp_fill(s3_, mm_, up_, z_pre=z_old_)                  # (A3)
            # (A1) ONE TOP: any other footprint / changed cell within 0.5 m of the apex comes down to apex - SUMMIT_BAND_M
            ap_ = float(zb_[cy_, cx_])
            near_ = (mm_ | up_ | fl_) & (zb_ > ap_ - 0.5)
            near_[cy_, cx_] = False
            fix_ = near_ & dm_ & (zb_ <= ap_ + 0.5)
            hi_ = near_ & ~fix_
            if fix_.any():
                lw_ = zb_[fix_] - (ap_ - SUMMIT_BAND_M)
                zb_[fix_] = ap_ - SUMMIT_BAND_M
                ld_[fix_] = True
                lp_top_fix.append(dict(lone=int(i_), px=int(fix_.sum()), lowered_m_max=round(float(lw_.max()), 2), unfixable_px=int(hi_.sum())))
            elif hi_.any():
                lp_top_fix.append(dict(lone=int(i_), px=0, lowered_m_max=0.0, unfixable_px=int(hi_.sum())))
            return dict(lone=int(i_), reason=reason_, apex=apex_, apex_yx=[int(s3_[0].start + cy_ + y0w), int(s3_[1].start + cx_ + x0w)],
                        top_m=round(top_c, 1), base_m=base_, r_cone_km=round(r_c, 2), raised_px=int(up_.sum()),
                        raised_m_p50_max=[round(float(np.median(rz_)), 1), round(float(rz_.max()), 1)] if rz_.size else None,
                        apex_nb_incision_scale=round(s_inc, 3), fill=frec_, single_top_fix_px=int(fix_.sum()))

        for i_, sll_ in enumerate(lobj, 1):
            if sll_ is None:
                continue
            dyk_, dxk_ = lp_step(i_)
            ck_ = lone_checks(zz, z_rec, cls, lab_l, i_, sll_, lp_rpx, dyk_, dxk_, exclude=lp_done)
            lowered_lone = "lowering" in lp_rows.get(i_, {})
            if ck_["prom_ok"] and not ck_["spike"] and not lowered_lone:
                continue
            row_ = lp_rows.setdefault(i_, dict(lone=int(i_), px=ck_["px"], target_old=ck_["top"], base_fit=ck_["base"],
                                                record_relief=ck_["record_relief"], p_min=ck_["p_min"], action="none"))
            if lowered_lone:
                top_c = row_.get("target_new_exact", row_["target_old"])   # lower mode / capped: the lone keeps its (capped) target
                if top_c <= ck_["base"] + 1.0:
                    row_["lower_infeasible"] = dict(target_m=round(top_c, 1), base_after_lowering_m=ck_["base"],
                                                    note="the upland cannot be lowered below the record: the lone stays under its surroundings")
                    continue
            elif ck_["prom_ok"]:
                top_c = ck_["top"]                               # a spike: keep the summit, widen the footprint
            else:
                want_ = ck_["want"]
                top_c = min(want_, lone_cap(ck_["record_top"], row_.get("target_new_exact", ck_["top"])))
                top_c = max(top_c, ck_["top"])
            coned_.append(lp_cone(i_, sll_, ck_, top_c, lowered_lone, dyk_, dxk_, "prominence" if not ck_["prom_ok"] else "spike"))
            row_["cone"] = coned_[-1]
            if "target_new_exact" not in row_ or top_c > row_["target_new_exact"]:
                row_["target_new_exact"] = float(top_c); row_["target_new"] = round(top_c, 1)
        # v22 (A4): the SECOND PASS. Every lone re-checked after all cones (the same exclusion). A lone whose prominence now
        # fails takes max(base + P_min, ring p90) + 1 m (capped by its tier cap, never below its top) and its cone is rebuilt
        # once (A1-A3); the cone's own cells leave the ring, so the target is searched: a trial that still fails is undone and
        # the target raised by the shortfall (<= LONE_PASS2_TRIES trials). An acted lone (not a speck) whose crater / moat
        # fails (domain cells, A6) after the later cones is re-filled (A3 alone).
        for i_, sll_ in enumerate(lobj, 1):
            if sll_ is None:
                continue
            dyk_, dxk_ = lp_step(i_)
            ck_ = lone_checks(zz, z_rec, cls, lab_l, i_, sll_, lp_rpx, dyk_, dxk_, exclude=lp_done, dom=dom)
            row_ = lp_rows.get(i_, {})
            if "lower_infeasible" in row_:
                continue
            if ck_["prom_ok"]:
                acted_ = row_.get("action") not in (None, "none") or "cone" in row_ or "lowering" in row_
                if acted_ and ck_["px"] >= LONE_SMALL_PX and (ck_["crater_dom_m"] > LONE_CRATER_M or ck_["moat_dom_m"] > LONE_MOAT_M):
                    s3_ = lp_cone_win(sll_, 0.0, dyk_, dxk_)
                    _, frec_ = lp_fill(s3_, lab_l[s3_] == i_, np.zeros(lab_l[s3_].shape, bool))
                    lp_second.append(dict(lone=int(i_), action="refill", crater_m=ck_["crater_m"], moat_m=ck_["moat_m"], crater_dom_m=ck_["crater_dom_m"],
                                          moat_dom_m=ck_["moat_dom_m"], fill=frec_))
                    row_["second_pass"] = lp_second[-1]
                continue
            row_ = lp_rows.setdefault(i_, dict(lone=int(i_), px=ck_["px"], target_old=ck_["top"], base_fit=ck_["base"],
                                                record_relief=ck_["record_relief"], p_min=ck_["p_min"], action="none"))
            cap_ = lone_cap(ck_["record_top"], row_.get("target_new_exact", ck_["top"]))
            t_ = max(min(max(ck_["base"] + ck_["p_min"], ck_["ring_p90"]) + 1.0, cap_), ck_["top"])
            r_c_ = ck_["r_eq_km"] + max(LONE_SKIRT_CELLS * 0.5 * (dyk_ + dxk_), LONE_SKIRT_FRAC * ck_["r_eq_km"])
            s3_ = lp_cone_win(sll_, r_c_, dyk_, dxk_)
            keep_ = (zz[s3_].copy(), ceil[s3_].copy(), lp_done[s3_].copy())
            nfix_ = len(lp_top_fix)
            trials_ = []
            for k_ in range(LONE_PASS2_TRIES):
                if k_:
                    zz[s3_] = keep_[0]; ceil[s3_] = keep_[1]; lp_done[s3_] = keep_[2]
                    del lp_top_fix[nfix_:]
                rec_ = lp_cone(i_, sll_, ck_, t_, "lowering" in row_, dyk_, dxk_, "second_pass")
                c2_ = lone_checks(zz, z_rec, cls, lab_l, i_, sll_, lp_rpx, dyk_, dxk_, exclude=lp_done)
                trials_.append(dict(target_m=round(t_, 1), base_m=c2_["base"], prominence=c2_["prominence"], ring_p90=c2_["ring_p90"],
                                    prom_ok=c2_["prom_ok"], shape_ok=c2_["shape_ok"]))
                if c2_["prom_ok"] or t_ >= cap_ - 0.5:
                    break
                t_ = min(max(t_ + (c2_["p_min"] - c2_["prominence"]), c2_["ring_p90"]) + 1.0, cap_)
            lp_second.append(dict(lone=int(i_), action="rebuild", before=dict(top=ck_["top"], base=ck_["base"], prominence=ck_["prominence"],
                                                                                p_min=ck_["p_min"], ring_p90=ck_["ring_p90"]), trials=trials_, cone=rec_))
            row_["second_pass"] = lp_second[-1]
            if "target_new_exact" not in row_ or t_ > row_["target_new_exact"]:
                row_["target_new_exact"] = float(t_); row_["target_new"] = round(t_, 1)
        lp_rep_fit = dict(deferred=len(lp_deferred), lowered=lowered_, coned=len(coned_), second_pass=lp_second, single_top_fixes=lp_top_fix)
        print("v22 lone cones:", dict(coned=len(coned_), second_pass=[(r_["lone"], r_["action"]) for r_ in lp_second], single_top_fixes=len(lp_top_fix)), flush=True)
        print("v19 lone prominence (ADQ-113):", dict(rebased=sum(1 for r_ in lp_rows.values() if r_.get("action") not in (None, "none")),
                                                     lowered=len(lowered_), coned=len(coned_)), flush=True)
    # v13: a SOFT CEILING. The envelope fit maps the p99 of the free relief to the range ceiling, and the clamp below
    # held the top 1% of every range flat on it (white summit mesas), and ~9% of hill cells flat on the R19 cap. Cells
    # within a band of their ceiling now approach it on a tanh knee; the clamp below only guards.
    knee_rep = None
    if not a.hard_ceiling:
        knee_rep = {}
        fin_c = np.isfinite(ceil)
        nup = ((upl == 0) if upl is not None else np.ones_like(dom)) & ((~upl_tr) if upl_tr is not None else np.ones_like(dom))
        for kc, (bmax, bfrac) in CEIL_KNEE.items():
            mk = dom & (cls == kc) & fin_c & nup
            if kc == 6 and a.plateau_hill_ceiling and phc_hills is not None:
                mk = mk | (dom & phc_hills & fin_c)     # v16 (D27): the plateau hills take the hill knee, not the guard clamp alone
            if lp_done is not None:
                mk = mk & ~lp_done               # v19 (ADQ-113): the cone cells keep their height (ceiling lifted to it)
            if ps_rel is not None:
                mk = mk & ~ps_rel                # v19 (ADQ-112): the pass cells are fitted by the pass fit (ceiling = crest + tol)
            if not mk.any():
                continue
            c_ = ceil[mk]; v_ = zz[mk]; s_ = zs[mk].astype(np.float64)
            band = np.clip(bfrac * (c_ - s_), 1.0, bmax)
            k0 = c_ - band
            hi = v_ > k0
            zz[mk] = np.where(hi, k0 + band * np.tanh((v_ - k0) / band), v_)
            knee_rep[int(kc)] = dict(px=int(mk.sum()), in_band=int(hi.sum()), band_m_p50=round(float(np.median(band)), 1),
                                     over_before=int((v_ >= c_ - 5.0).sum()))
        print('v13 soft ceiling:', knee_rep, flush=True)
    zz = np.minimum(zz, np.where(np.isfinite(ceil), ceil, np.inf))
    z = zz.astype(np.float32)
    z[~dom] = zs[~dom]
    fl_ = np.minimum(zs[dom], 1.0)                     # floor: min(start, 1 m) ...
    cd_ = ceil[dom]
    fl_ = np.where(np.isfinite(cd_), np.minimum(fl_, cd_), fl_).astype(np.float32)   # ... never above the ceiling (Riftlands hills sit below sea level)
    z[dom] = np.maximum(z[dom], fl_)
    # v24 (--pass-ramp; LP complex 14 of mountain_lem_20260926_v7_lp): THE GRADED APPROACH. A shaped two-sided complex whose
    # route proof fails on this surface (no route under the control + tol with steps <= the grade limit, or the usable
    # crest share short) takes the graded approach floor (pass_ramp_floor): the domain cells of its complex and approach
    # zones under max_c(Hc(c) - PASS_RAMP_G x distance) are RAISED to it (released cells kept PASS_GRADE_MIN below their
    # crest, every cell at or under the proof's limit); the crest, the held cells and every cell above the floor are
    # untouched; a zone cell's ceiling lower than the floor is lifted to it (reported). The proof is not touched (ADQ-119);
    # a complex the proof already passes is left bit-exact. Post-model: the tile signature is v23's.
    pr_rep = None; ps_ramp = None
    if a.pass_ramp and ps_rows:
        pr_rep = dict(constants=dict(ramp_g=PASS_RAMP_G, route_grade_max=PASS_ROUTE_GRADE_MAX), complexes=[])
        ps_ramp = np.zeros((H, W), np.float32)
        for r_ in ps_rows:
            if r_["s2"] is None:
                continue
            p0_, path62 = pass_route_proof(z, r_)
            rt62 = p0_.get("route")
            counter62 = bool(a.pass_counter_ramp and rt62 and
                rt62["counter_climb_m"] > max(PASS_COUNTER_M, PASS_COUNTER_FRAC * rt62["relief_m"]))
            if p0_.get("route") is not None and p0_.get("ok_usable") and not counter62:
                continue
            seeds62 = None
            if counter62:
                bs62 = r_["bs"]
                py62 = np.asarray(path62["y"]) - bs62[0].start; px62 = np.asarray(path62["x"]) - bs62[1].start
                pz62 = z[bs62][py62, px62].astype(np.float64); k62 = int(np.argmax(pz62))
                mono62 = np.r_[np.maximum.accumulate(pz62[:k62+1]), np.maximum.accumulate(pz62[k62:][::-1])[::-1][1:]]
                sm62 = np.zeros(r_["cx"].shape, bool); sh62 = r_["Hc"].copy()
                sm62[py62, px62] = True; sh62[py62, px62] = mono62
                seeds62 = (sm62, sh62)
            Fl_, reg_ = pass_ramp_floor(r_, route_seeds=seeds62)
            bs_ = r_["bs"]; zb_ = z[bs_]; cb_ = ceil[bs_]
            lim_ = np.where(r_["cx"], r_["Hc"] + r_["tol"], r_["ctrl_med"] + r_["tol"])
            nv_ = np.minimum(np.minimum(Fl_, np.where(r_["cx"], r_["Hc"] - PASS_GRADE_MIN * r_["gc"] * 1000.0, np.inf)), lim_)
            md_ = reg_ & dom[bs_] & ~prot[bs_] & ~r_["crest"] & np.isfinite(nv_) & (zb_.astype(np.float64) < nv_)
            fill_ = (nv_ - zb_.astype(np.float64))[md_]
            lift_ = md_ & np.isfinite(cb_) & (cb_ < nv_)
            cb_[lift_] = nv_[lift_]
            zb_[md_] = nv_[md_].astype(np.float32)
            rb_ = ps_ramp[bs_]; rb_[md_] = fill_.astype(np.float32)
            p1_, _ = pass_route_proof(z, r_)
            pr_rep["complexes"].append(dict(
                id=r_["id"], bbox=r_["bbox"],
                before=dict(route=p0_.get("route") is not None, ok=p0_.get("ok"), usable_crest_share=p0_.get("usable_crest_share"), note=p0_.get("note")),
                raised_px=int(md_.sum()), raised_complex_px=int((md_ & r_["cx"]).sum()), raised_zone_px=int((md_ & ~r_["cx"]).sum()),
                fill_m_p50_p90_max=[round(float(np.percentile(fill_, 50)), 1), round(float(np.percentile(fill_, 90)), 1), round(float(fill_.max()), 1)] if fill_.size else None,
                ceiling_lifted_px=int(lift_.sum()),
                after=dict(ok=p1_.get("ok"), ok_route=p1_.get("ok_route"), ok_usable=p1_.get("ok_usable"), ok_shape=p1_.get("ok_shape"),
                           usable_crest_share=p1_.get("usable_crest_share"), max_grade=(p1_.get("route") or {}).get("max_grade"))))
        print("v24 pass ramp:", pr_rep["complexes"], flush=True)
    ftp_rep = None      # v38 (R123-4, tier-1): texture-preserving re-fit (post-model; the tile signature is unchanged)
    if a.fit_texture_preserve is not None:
        ftp_cfg = _parse_ftp(a.fit_texture_preserve)
        ftp_mask = (dom & np.isin(upl, np.array(ftp_cfg['types']))) if upl is not None else dom.copy()
        ftp_guard_px40 = None
        if getattr(a, "ftp_guard", False):
            # v40 (F123): never re-texture protected cells, lones (+3 px) or passes; the result is clamped to the ceiling below
            keep40 = prot.astype(bool) | ndimage.binary_dilation(cls == 5, iterations=3) | np.isin(cls, (7, 9))
            ftp_guard_px40 = int((ftp_mask & keep40).sum())
            ftp_mask = ftp_mask & ~keep40
        if ftp_mask.any():
            s_ftp = float(step)
            z_old_ftp = z.copy()
            z_tp = texture_preserving_fit(z_raw.astype(np.float64), z.astype(np.float64), float(ftp_cfg['env']), s_ftp)
            z = np.where(ftp_mask, z_tp.astype(np.float32), z).astype(np.float32)
            if getattr(a, "ftp_guard", False):
                fin40 = ftp_mask & np.isfinite(ceil)
                over40 = fin40 & (z > ceil.astype(np.float32))
                z = np.where(over40, ceil.astype(np.float32), z).astype(np.float32)
                ftp_guard_px40 = dict(excluded_px=ftp_guard_px40, clamped_to_ceiling_px=int(over40.sum()))
            lpf = ndimage.gaussian_filter(z_old_ftp.astype(np.float64), float(ftp_cfg['env']) / s_ftp)
            lpn = ndimage.gaussian_filter(z.astype(np.float64), float(ftp_cfg['env']) / s_ftp)
            ftp_rep = dict(cfg=dict(env=ftp_cfg['env'], types=list(ftp_cfg['types'])), px=int(ftp_mask.sum()), guard_v40=ftp_guard_px40,
                           envelope_mean_abs_err_m=round(float(np.mean(np.abs((lpf - lpn)[ftp_mask]))), 3),
                           mean_abs_change_m=round(float(np.mean(np.abs((z.astype(np.float64) - z_old_ftp.astype(np.float64))[ftp_mask]))), 2))
            print('v38 fit-texture-preserve (R123-4):', ftp_rep, flush=True)
    z, source_floor_report = SOURCE.enforce_minimum(z, source_minimum)
    if source_floor_report:
        print('source shore minimum:', source_floor_report, flush=True)
    # ---- gates and metrics
    g = {}
    if source_minimum is not None:
        finite_source_floor = np.isfinite(source_minimum)
        g['source_minimum_respected'] = bool((z[finite_source_floor] >= source_minimum[finite_source_floor]).all())
    g["protection_bit_exact"] = bool(np.array_equal(z[prot], zs[prot]))
    g["held_bit_exact"] = bool(np.array_equal(z[~dom], zs[~dom]))
    fin = np.isfinite(ceil)
    g["ceiling_zero_exceedance"] = bool((z[fin] <= ceil[fin].astype(np.float32) + 1e-3).all())
    atc = []
    for i, slr in enumerate(ndimage.find_objects(lab_r), 1):
        if slr is None:
            continue
        m = (lab_r[slr] == i) & ~prot[slr] & fin[slr]
        if m.sum() < 200:
            continue
        sh = float((z[slr][m] >= ceil[slr][m] - 5.0).mean())
        atc.append(dict(comp=i, px=int(m.sum()), at_ceiling_share=round(sh, 4)))
    g["at_ceiling_share_lt_5pct"] = all(r_["at_ceiling_share"] < 0.05 for r_ in atc)
    summit_bad, summit_list = 0, []
    tref_field43 = ltgt if ltgt is not None else z_rec     # v43 (R135): the SAME field key v41 already loads;
                                                            # Stage C v25 re-derives it post-raise -- read per pixel
    cluster_tie_exempt43 = 0
    for i, sll in enumerate(lobj, 1):
        if sll is None:
            continue
        m = (lab_l[sll] == i) & ~prot[sll]
        if m.sum() < 20:
            continue
        zi = z[sll]
        top = float(zi[m].max())
        near_m43 = m & (zi >= top - 0.5)
        ty_, tx_ = np.nonzero(near_m43)
        iy_, ix_ = np.unravel_index(np.argmax(np.where(m, zi, -np.inf)), zi.shape)
        spread_km = float(np.max(np.hypot(ty_ - iy_, tx_ - ix_))) * step if ty_.size else 0.0
        local_target56 = float(tref_field43[sll][iy_, ix_])
        override56 = lp_rows.get(i, {}).get('target_new_exact') if lp_on else None
        local_ok56, tref = _lone_local_height_gate_v56(top, local_target56, override56)
        # v43 (R135-1): a wide spread alone is no longer an automatic failure -- v25's --stamp-base-rise is LOCAL
        # (radius=10 km [PROPOSED]), so one connected cls==5 component can legitimately carry a non-uniform
        # ceiling/lone_target across its own footprint, or merge separate massifs by incidental 8-connectivity.
        # Several distinct near-top summits tied within 0.5 m of each other are NOT a defect if EVERY tied pixel
        # sits within the gate's existing 1 m tolerance of ITS OWN local target (tref_field43, read per pixel, no
        # rise reconstructed); only a tied pixel genuinely off its own target beyond tolerance still fails. The
        # tight-single-peak case (spread_km<=5, the common case) is UNCHANGED -- same two conditions, same
        # precedence as v41, bit-identical result.
        reason43 = None
        if spread_km > 5.0:
            near_top43 = zi[near_m43].astype(np.float64)
            near_tref43 = tref_field43[sll][near_m43].astype(np.float64)
            off_own_target43 = np.abs(near_top43 - near_tref43) > 1.0
            bad = bool(off_own_target43.any())
            reason43 = 'cluster_tie_off_own_target' if bad else 'cluster_tie_at_own_targets'
            if not bad:
                cluster_tie_exempt43 += 1
        else:
            bad = not local_ok56
            reason43 = 'height_off_local_target_v56' if bad else 'ok'
        summit_bad += int(bad)
        if bad:
            summit_list.append(dict(lone=i, y=int(sll[0].start + iy_ + y0w), x=int(sll[1].start + ix_ + x0w), top=round(top, 1),
                                    record=round(float(z_rec[sll][m].max()), 1), spread_km=round(spread_km, 1),
                                    target_used_m=round(tref, 1), reason_v43=reason43))
    g["one_summit_per_lone"] = summit_bad == 0
    if cluster_tie_exempt43:
        print('v43 one-summit-per-lone (R135): cluster ties exempted (all tied pixels at their own target):',
              cluster_tie_exempt43, 'still bad:', summit_bad, flush=True)
    # v19 (R100-4): the ROUTE PROOF of every shaped pass complex (flag on only), and (R100-5) the LONE CHECKS of every lone
    ps_rep = None; ps_routes = None
    if a.pass_saddles:
        ps_rep = dict(constants=dict(tol_frac=PASS_TOL_FRAC, tol_min_m=PASS_TOL_MIN_M, crest_w_cells=PASS_CREST_W, grade_min=PASS_GRADE_MIN,
                                     start_amp=[PASS_START_AMP_M, PASS_START_FRAC], u=PASS_U, gully=[PASS_GULLY_M, PASS_GULLY_FRAC], fit_clip=PASS_FIT_CLIP,
                                     taper_q=PASS_TAPER_Q, climb_w=PASS_CLIMB_W, route_grade_max=PASS_ROUTE_GRADE_MAX, use_slope=PASS_USE_SLOPE,
                                     usable_min=PASS_USABLE_MIN, counter=[PASS_COUNTER_M, PASS_COUNTER_FRAC], side_drop_m=PASS_SIDE_DROP_M,
                                     flat=[PASS_FLAT_M, PASS_FLAT_MAX], min_px=PASS_MIN_PX, pad_px=PASS_PAD_PX, pocket_max=PASS_POCKET_MAX,
                                     app_km=PASS_APP_KM, rim_px=PASS_RIM_PX, rim_km=PASS_RIM_KM, rim_und_m=PASS_RIM_UND_M, app_k=PASS_APP_K, foot_km=PASS_FOOT_KM, flat_test='masked 3x3 on the original polygon (v20)'), fit=ps_fit, margin_fade=ps_marg, complexes=[])
        ps_routes = []
        for r_ in (ps_all or []):
            ent_ = {k_: r_[k_] for k_ in ("id", "px", "bbox", "classes", "flank_px", "approach_px", "approach_groups", "skip", "mode",
                                          "pocket_px", "pocket_classes", "enclosed_not_absorbed_px")}
            if not r_["skip"]:
                pr_, path_ = pass_route_proof(z, r_)
                ent_.update(pr_)
                for k_ in ("side_px", "d_flank_crest_max_km", "zone_px", "crest_in_pocket_px", "rim_held_px"):
                    ent_[k_] = r_.get(k_)
                if path_ is not None:
                    ps_routes.append(dict(id=r_["id"], origin_window_yx=[y0w, x0w], **path_))   # y/x in window coordinates
            ps_rep["complexes"].append(ent_)
        shaped_ = [c_ for c_ in ps_rep["complexes"] if not c_["skip"]]
        ps_rep["summary"] = dict(complexes=len(ps_rep["complexes"]), shaped=len(shaped_), proven=sum(1 for c_ in shaped_ if c_.get("ok")),
                                 one_sided=sum(1 for c_ in shaped_ if c_.get("mode") == "one_sided"),
                                 skipped={k_: sum(1 for c_ in ps_rep["complexes"] if c_["skip"] == k_) for k_ in sorted({str(c_["skip"]) for c_ in ps_rep["complexes"] if c_["skip"]})})
        g["pass_route_proof"] = all(c_.get("ok") is not False for c_ in shaped_)
        print("v19 pass route proof (ADQ-112):", ps_rep["summary"], flush=True)
    lp_rep = None
    if lp_on:
        chk_ = []
        for i_, sll_ in enumerate(lobj, 1):
            if sll_ is None:
                continue
            dyk_, dxk_ = lp_step(i_)
            c_ = lone_checks(z, z_rec, cls, lab_l, i_, sll_, lp_rpx, dyk_, dxk_, exclude=lp_done, dom=dom)   # v22 (A6): + the domain-only shape
            c_["y"] += y0w; c_["x"] += x0w
            c_["rule"] = {k_: v_ for k_, v_ in lp_rows.get(i_, {}).items() if k_ != "target_new_exact"}
            c_["acted"] = bool(c_["rule"].get("action") not in (None, "none") or "cone" in c_["rule"] or "lowering" in c_["rule"] or "second_pass" in c_["rule"])
            if "held_deepest_yx" in c_:
                c_["held_deepest_yx"][0] += y0w; c_["held_deepest_yx"][1] += x0w
            chk_.append(c_)
        g["lone_prominence"] = all(c_["prom_ok"] for c_ in chk_)                         # every lone
        g["lone_no_spike_crater_moat"] = all(c_["shape_ok_dom"] for c_ in chk_ if c_["acted"] and c_["px"] >= LONE_SMALL_PX)   # v22 (A5, A6): every lone the rule shaped, specks aside; domain cells only
        lp_rep = dict(constants=dict(ring_km=LONE_RING_KM, ring_px=lp_rpx, prom_m=LONE_PROM_M, prom_slope=LONE_PROM_SLOPE, tier_caps=LONE_TIER_CAP,
                                     cap_jitter=LONE_CAP_JIT, skirt=[LONE_SKIRT_CELLS, LONE_SKIRT_FRAC], lower_km=LONE_LOWER_KM,
                                     spike=[LONE_SPIKE_M, LONE_SPIKE_FRAC], crater_m=LONE_CRATER_M, moat_m=LONE_MOAT_M, mode=a.lone_prominence_mode),
                      lones=len(chk_), prominence_fail=sum(1 for c_ in chk_ if not c_["prom_ok"]),
                      shape_fail_acted=sum(1 for c_ in chk_ if c_["acted"] and not c_["shape_ok"]),
                      shape_fail_untouched=sum(1 for c_ in chk_ if not c_["acted"] and not c_["shape_ok"]),
                      acted=[c_ for c_ in chk_ if c_["acted"]],
                      failing=[c_ for c_ in chk_ if not c_["prom_ok"] or (c_["acted"] and not c_["shape_ok"])],
                      untouched_shape_findings=[{k_: c_[k_] for k_ in ("lone", "y", "x", "px", "top", "prominence", "spike_m", "crater_m", "moat_m")}
                                                for c_ in chk_ if not c_["acted"] and not c_["shape_ok"]],
                      fit=lp_rep_fit, all_rows=chk_,
                      version="v22 (agent_A2): loop cones apexed on the current summit unless the target exceeds every footprint cell; one top asserted; the model's incisions carried; footprint / 2-cell ring / raised cells filled to their spill level; a second pass (re-check, rebuild on a prominence failure, re-fill); specks exempt from the shape gate only; the shape gate over Stage D domain cells only (option a: held-cell depressions reported under held_depressions)",
                      speck_px_lt=LONE_SMALL_PX,
                      shape_gate_measure="crater_dom_m / moat_dom_m: closed depressions in Stage D domain cells only (the spill surface over every cell)",
                      speck_shape_findings=[c_ for c_ in chk_ if c_["acted"] and c_["px"] < LONE_SMALL_PX and not c_["shape_ok"]],
                      shape_fail_acted_non_speck=sum(1 for c_ in chk_ if c_["acted"] and c_["px"] >= LONE_SMALL_PX and not c_["shape_ok_dom"]),
                      held_depressions=[{k_: c_.get(k_) for k_ in ("lone", "y", "x", "px", "crater_m", "moat_m", "crater_dom_m", "moat_dom_m", "held_dep_px",
                                                                    "held_dep_over_limit_px", "held_deepest_yx", "held_deepest_m", "held_deepest_cls")}
                                        for c_ in chk_ if c_["acted"] and not c_["shape_ok"] and c_["shape_ok_dom"]],
                      second_pass=lp_rep_fit.get("second_pass") if lp_rep_fit else None,
                      single_top_fixes=lp_rep_fit.get("single_top_fixes") if lp_rep_fit else None)
        print("v19 lone checks (ADQ-113):", {k_: lp_rep[k_] for k_ in ("lones", "prominence_fail", "shape_fail_acted", "shape_fail_untouched")}, "acted", len(lp_rep["acted"]), flush=True)
    geom_full = nt.geom_grid(np.arange(y0w, y1w, dtype=np.float64), np.arange(x0w, x1w, dtype=np.float64))     # v34: the adapter
    net, _ = F5.network_stats(z, geom_full, outl, 40.0)
    del geom_full
    g["outlet_connected"] = net["outlet_connected_frac"] >= 0.999
    anchors = json.loads(ANCH.read_text(encoding="utf-8"))
    sc = min(DA.SCALES_KM, key=lambda s_: abs(s_ - step))
    mtm = np.isin(cls, (4, 5)) & dom
    fam_bands = {}
    n30 = max(3, int(round(30.0 / step)) | 1)
    clo_new = ndimage.grey_closing(z, size=(n30, n30)).astype(np.float64) - z
    clo_rec = ndimage.grey_closing(z_rec, size=(n30, n30)).astype(np.float64) - z_rec
    for code, win in FAM_ANCHOR.items():
        m = mtm & (fam == code)
        if m.sum() < 2000:
            continue
        b_new = F5.band_rms(z, step, BANDS, m); b_rec = F5.band_rms(z_rec, step, BANDS, m)
        b_anc = anchors["windows"][win]["scales"][str(sc)]["relief_core"]["band_rms_m"]
        fam_bands[win] = {k: dict(record=round(b_rec[k], 1), lem=round(b_new[k], 1), earth=b_anc.get(k),
                                  lem_over_earth=round(b_new[k] / b_anc[k], 2) if b_anc.get(k) else None) for k in b_new}
        h_anc = anchors["windows"][win]["scales"][str(sc)]["relief_core"].get("hull_deficit_30km_m")
        h_new, h_rec = float(clo_new[m].mean()), float(clo_rec[m].mean())
        fam_bands[win]["hull_deficit_30km"] = dict(record=round(h_rec, 1), lem=round(h_new, 1), earth=h_anc,
                                                   lem_over_earth=round(h_new / h_anc, 2) if h_anc else None)
        fam_bands[win]["px"] = int(m.sum())
    del clo_new, clo_rec
    mbands = {}
    hm = dom & (cls == 6) & fin
    g_hill_atc = round(float((z[hm] >= ceil[hm] - 5.0).mean()), 4) if hm.any() else None
    if phc_rep is not None and phc_hills is not None:
        ph_ = phc_hills & dom & np.isfinite(ceil)
        phc_rep['final'] = dict(px=int(ph_.sum()), on_cap_0p5m=int((z[ph_] >= ceil[ph_].astype(np.float32) - 0.5).sum()),
                                within_5m_share=round(float((z[ph_] >= ceil[ph_].astype(np.float32) - 5.0).mean()), 4) if ph_.any() else None)
        print('v16 plateau-hill ceiling (D27):', phc_rep, flush=True)
    for nm, mm in (("margins_R91", marg), ("hills", dom & (cls == 6))):
        if mm.sum() > 2000:
            mbands[nm] = dict(px=int(mm.sum()), record=F5.band_rms(z_rec, step, BANDS, mm), lem=F5.band_rms(z, step, BANDS, mm),
                              mean_rise_m=round(float((z[mm] - z_rec[mm]).mean()), 1))
    bpx = max(4, int(round(64.0 / step)))
    dz = np.where(dom, z.astype(np.float64) - z_rec, 0.0)
    bm = ndimage.uniform_filter(dz, bpx)
    rngm = (cls == 4) & dom
    carve_rep = None
    if upl_tr is not None and upl_tr.any():
        cv_ = np.maximum(zs - z_raw, 0.0)[upl_tr]
        carve_rep = dict(carved_m=dict(p50=round(float(np.median(cv_)), 1), p90=round(float(np.percentile(cv_, 90)), 1),
                                      p99=round(float(np.percentile(cv_, 99)), 1), max=round(float(cv_.max()), 1)),
                         share_gt_100m=round(float((cv_ > 100).mean()), 4), share_gt_500m=round(float((cv_ > 500).mean()), 4),
                         share_gt_1000m=round(float((cv_ > 1000).mean()), 4), mean_start=round(float(zs[upl_tr].mean()), 1),
                         mean_lem=round(float(z_raw[upl_tr].mean()), 1), mean_final=round(float(z[upl_tr].mean()), 1))
        print('v12 upland carve:', carve_rep, flush=True)
    # v21 (D28): the upland measures on the FINAL surface, per type, the bound regions (upl_group >= REGION_G0_V21) and
    # their hill cells: the share within 5 m of the field's upl_peak and of the driver's own ceiling, the pooled mean error
    # against the field's upl_mean (fjords fit to FJ_E_COMP x it), the e99 of (z - upl_mean) / (upl_peak - upl_mean) over
    # the cells above the mean. Read-only: computed with the flags off too (the v20 reading).
    upf_final = None
    if upl is not None and (dom & (upl > 0)).any():
        Uf_ = dom & (upl > 0)
        zf_ = z[Uf_].astype(np.float64); tpf_ = upeak[Uf_].astype(np.float64); tmf_ = umean[Uf_].astype(np.float64)
        cf_ = np.where(np.isfinite(ceil[Uf_]), ceil[Uf_], np.inf); tyf_ = upl[Uf_]; gf_ = ugrp[Uf_]; clf_ = cls[Uf_]

        def _upf_sh(sel_):
            if not sel_.any():
                return None
            mg_ = np.maximum(tpf_[sel_] - tmf_[sel_], 1e-3); ab_ = zf_[sel_] > tmf_[sel_]
            return dict(px=int(sel_.sum()), within5_field_peak=round(float((zf_[sel_] >= tpf_[sel_] - 5.0).mean()), 4),
                        within5_ceiling=round(float((zf_[sel_] >= cf_[sel_] - 5.0).mean()), 4),
                        mean_rel_err=round(abs(float(zf_[sel_].mean()) - float(tmf_[sel_].mean())) / max(float(tmf_[sel_].mean()), 1.0), 4),
                        e99=round(float(np.percentile(((zf_[sel_] - tmf_[sel_]) / mg_)[ab_], 99)), 3) if ab_.any() else None)
        upf_final = {}
        for tcode, tname in ((1, 'fjord'), (2, 'lone_cluster'), (3, 'island'), (4, 'canyon')):
            r_ = _upf_sh(tyf_ == tcode)
            if r_ is not None:
                upf_final[tname] = r_
        for nm_, sel_ in (('regions', (tyf_ == 2) & (gf_ >= REGION_G0_V21)), ('region_hills', (tyf_ == 2) & (gf_ >= REGION_G0_V21) & (clf_ == 6))):
            r_ = _upf_sh(sel_)
            if r_ is not None:
                upf_final[nm_] = r_
        upf_final['groups'] = [dict(group=int(gv_), **_upf_sh((tyf_ == 2) & (gf_ == gv_))) for gv_ in np.unique(gf_[tyf_ == 2])]
        del Uf_, zf_, tpf_, tmf_, cf_, tyf_, gf_, clf_
    if upf_rep is None:
        upf_rep = dict(enabled=bool(a.upland_peak_fit))
    upf_rep['final'] = upf_final
    if uhr_rep is None:
        uhr_rep = dict(enabled=False)
    print('v21 upland peak fit (D28):', dict(enabled=upf_rep['enabled'], per_type=upf_rep.get('per_type'),
                                             final={k_: v_ for k_, v_ in (upf_final or {}).items() if k_ != 'groups'}), flush=True)
    if rk_rep is not None and rk_rep.get('applied'):
        # v25: the final surface per bound region (read-only): cells and hill cells -- the mean error against upl_mean,
        # the e99 of (z - upl_mean) / (upl_peak - upl_mean) above the mean, within 5 m of the driver's ceiling / of upl_peak
        for row_ in rk_rep['regions']:
            sel_ = dom & (upl == 2) & (ugrp == row_['group'])
            if not sel_.any():
                continue
            fin25_ = {}
            for nm_, s2_ in (('cells', sel_), ('hills', sel_ & (cls == 6))):
                if not s2_.any():
                    continue
                zf_ = z[s2_].astype(np.float64); tm_ = umean[s2_].astype(np.float64); tp_ = upeak[s2_].astype(np.float64)
                cf_ = np.where(np.isfinite(ceil[s2_]), ceil[s2_], np.inf); mg_ = np.maximum(tp_ - tm_, 1e-3); ab_ = zf_ > tm_
                fin25_[nm_] = dict(px=int(s2_.sum()), mean_rel_err=round(abs(float(zf_.mean()) - float(tm_.mean())) / max(float(tm_.mean()), 1.0), 4),
                                   e99=round(float(np.percentile(((zf_ - tm_) / mg_)[ab_], 99)), 3) if ab_.any() else None,
                                   within5_ceiling=round(float((zf_ >= cf_ - 5.0).mean()), 4), within5_field_peak=round(float((zf_ >= tp_ - 5.0).mean()), 4))
            row_['final'] = fin25_
        print('v25 region kinds (final):', {r_['region']: r_.get('final') for r_ in rk_rep['regions'] if r_.get('final')}, flush=True)
    if sc_rep is not None:
        # v31: the case on the FINAL Stage D surface (read-only): the tiles' own cell steps (evidence of the trigger), part 1 per
        # component (the share within 5 m of the ceiling, the hypsometry (mean - base) / (envelope - base), the share within
        # 50 m of the base, the bands), part 2 per hill group (the 5-cell and ~9 km relief over its plain and hill cells, the
        # smooth share), part 3's tiles
        ts31 = []
        for t_ in tiles:
            yc_, xc_ = (t_['bbox'][0] + t_['bbox'][1]) / 2.0 + y0w, (t_['bbox'][2] + t_['bbox'][3]) / 2.0 + x0w
            ts31.append(float(np.mean([float(v_) for v_ in nt.step_at(yc_, xc_)])))     # v34: the adapter
        sc_rep['tile_steps_km'] = dict(tiles=len(ts31), min=round(min(ts31), 4) if ts31 else None, p50=round(float(np.median(ts31)), 4) if ts31 else None,
                                       max=round(max(ts31), 4) if ts31 else None, below_threshold=int(sum(1 for v_ in ts31 if v_ < SC_STEP_KM)),
                                       note='evidence only: the decision is the sheet step')
        if sc_on:
            sc_rep['part1'] = dict(rtex=sc_cfg['rtex'], lo_km=sc_cfg['lo'], split=sc_cfg['split'], components=len(sc_comp_rows),
                                   px=int(sum(r_['px'] for r_ in sc_comp_rows)), v30_floored=int(sum(1 for r_ in sc_comp_rows if r_['v30_scale'] <= 0.2)),
                                   plain_unfloored=int(sum(1 for r_ in sc_comp_rows if r_['mode'] == 'plain_unfloored')), rows=sc_comp_rows,
                                   margins=sc_rep.pop('part1_margins', None))
            fin31 = {}
            objs31 = ndimage.find_objects(lab_r)
            pad31 = int(np.ceil(max(b_[1] for b_ in BANDS) / step)) + 4     # >= the band filters' reach: the bbox bands == the full grid's
            for r_ in sc_comp_rows:
                sl_ = objs31[r_['comp'] - 1]
                m_ = (lab_r[sl_] == r_['comp']) & ~prot[sl_] & dom[sl_]
                zc_ = z[sl_][m_].astype(np.float64); fc_ = np.isfinite(ceil[sl_][m_])
                e_ = dict(at_ceiling=round(float((zc_[fc_] >= ceil[sl_][m_][fc_] - 5.0).mean()), 4) if fc_.any() else None,
                          hyps=round((float(zc_.mean()) - r_['base']) / max(r_['envelope'] - r_['base'], 1.0), 3),
                          near_base_50m=round(float((zc_ < r_['base'] + 50.0).mean()), 4), mean_m=round(float(zc_.mean()), 1))
                if r_['px'] >= 2000:
                    y0b_, y1b_ = max(0, sl_[0].start - pad31), min(H, sl_[0].stop + pad31)
                    x0b_, x1b_ = max(0, sl_[1].start - pad31), min(W, sl_[1].stop + pad31)
                    mb_ = np.zeros((y1b_ - y0b_, x1b_ - x0b_), bool)
                    mb_[sl_[0].start - y0b_:sl_[0].stop - y0b_, sl_[1].start - x0b_:sl_[1].stop - x0b_] = m_
                    b_ = F5.band_rms(z[y0b_:y1b_, x0b_:x1b_], step, BANDS, mb_)
                    e_['bands_m'] = {k_: round(v_, 1) for k_, v_ in b_.items()}
                fin31[r_['comp']] = e_
            sc_rep['part1']['final'] = fin31
            ac_ = [(r_['px'], fin31[r_['comp']]['at_ceiling']) for r_ in sc_comp_rows if fin31[r_['comp']]['at_ceiling'] is not None]
            sc_rep['part1']['at_ceiling_px_weighted'] = round(sum(p_ * s_ for p_, s_ in ac_) / max(sum(p_ for p_, _ in ac_), 1), 4) if ac_ else None
            print('v31 part 1:', {k_: v_ for k_, v_ in sc_rep['part1'].items() if k_ not in ('rows', 'final', 'margins')}, flush=True)
            if sc_aff is not None:
                sc_rep['kvar_v31']['tiles'] = dict(tiles=len(tiles), rerolled=int(sum(1 for t_ in tiles if sc_aff[t_['bbox'][0]:t_['bbox'][1], t_['bbox'][2]:t_['bbox'][3]].any())))
    if sc_hrep is not None and sc_hrep.get('groups'):
        # v31 part 2 on the FINAL surface (read-only): per hill-kind group the 5-cell and ~9 km relief over its plain and hill
        # cells and their smooth share (5-cell relief < 10 m)
        r5_31 = ndimage.maximum_filter(z, 5).astype(np.float64) - ndimage.minimum_filter(z, 5).astype(np.float64)
        n9_ = max(5, int(round(9.0 / step)) | 1)
        r9_31 = ndimage.maximum_filter(z, n9_).astype(np.float64) - ndimage.minimum_filter(z, n9_).astype(np.float64)
        for row_ in sc_hrep['groups']:
            sel_ = dom & (upl == 2) & (ugrp == row_['group'])
            fr_ = {}
            for nm_, s_ in (('plain', sel_ & ~np.isin(cls, (4, 5, 6, 11))), ('hills', sel_ & (cls == 6))):
                if s_.any():
                    fr_[nm_] = dict(px=int(s_.sum()), relief_5cell_m_p10_p50_p90=[round(float(np.percentile(r5_31[s_], q_)), 1) for q_ in (10, 50, 90)],
                                    relief_9km_m_p50=round(float(np.median(r9_31[s_])), 1), window_9km_cells=n9_,
                                    smooth_share_lt_10m=round(float((r5_31[s_] < 10.0).mean()), 4))
            row_['final'] = fr_
        print('v31 part 2 (final):', {r_['group']: r_.get('final') for r_ in sc_hrep['groups']}, flush=True)
        del r5_31, r9_31
    if hh_rep is not None and hh_rep.get('groups'):
        # v32 on the FINAL Stage D surface (read-only), per hill-kind group: the mean error (every cell / the kept cells), the
        # shares within 5 m of the cap tm + UPL_PEAK_K margin' and of the final ceiling, the 5-cell and ~9 km relief and the
        # smooth share (5-cell relief < 10 m) over its plain (non-hill, non-stamp, kept), hill and excluded cells, the texture
        # coherence over its kept cells, and the 4-neighbour step across the excluded / kept boundary against the kept cells'
        r5_32 = ndimage.maximum_filter(z, 5).astype(np.float64) - ndimage.minimum_filter(z, 5).astype(np.float64)
        n9_32 = max(5, int(round(9.0 / step)) | 1)
        r9_32 = ndimage.maximum_filter(z, n9_32).astype(np.float64) - ndimage.minimum_filter(z, n9_32).astype(np.float64)
        for row_ in hh_rep['groups']:
            sel_ = dom & (upl == 2) & (ugrp == row_['group'])
            if not sel_.any():
                continue
            ex_ = (sel_ & hh_excl) if hh_excl is not None else np.zeros((H, W), bool)
            kp_ = sel_ & ~ex_
            if row_['stats_over_all_cells']:
                kp_ = sel_.copy()
            zf_ = z[sel_].astype(np.float64); tmf_ = umean[sel_].astype(np.float64); tpf_ = upeak[sel_].astype(np.float64)
            capf_ = tmf_ + UPL_PEAK_K * np.maximum(tpf_ - tmf_, hh_cfg['margin'])
            cf_ = np.where(np.isfinite(ceil[sel_]), ceil[sel_], np.inf)
            kpv_ = kp_[sel_]
            atc_ = zf_ >= capf_ - 5.0
            fr_ = dict(px=int(sel_.sum()), kept_px=int(kp_.sum()), excluded_px=int(ex_.sum()),
                       mean_m=round(float(zf_.mean()), 1), ruled_mean_m=round(float(tmf_.mean()), 1),
                       rel_err_mean_all=round(abs(float(zf_.mean()) - float(tmf_.mean())) / max(float(tmf_.mean()), 1.0), 5),
                       rel_err_mean_kept=round(abs(float(zf_[kpv_].mean()) - float(tmf_[kpv_].mean())) / max(float(tmf_[kpv_].mean()), 1.0), 5) if kpv_.any() else None,
                       within5_cap_all=round(float(atc_.mean()), 4), within5_cap_kept=round(float(atc_[kpv_].mean()), 4) if kpv_.any() else None,
                       within05_cap_all=round(float((zf_ >= capf_ - 0.5).mean()), 4),
                       within5_ceiling_all=round(float((zf_ >= cf_ - 5.0).mean()), 4),
                       above_ruled_peak_share=round(float((zf_ > tpf_ + 0.01).mean()), 4), window_9km_cells=n9_32)
            for nm_, s_ in (('plain', kp_ & ~np.isin(cls, (4, 5, 6, 11))), ('hills', kp_ & (cls == 6)), ('excluded', ex_)):
                if s_.any():
                    fr_[nm_] = dict(px=int(s_.sum()), relief_5cell_m_p10_p50_p90=[round(float(np.percentile(r5_32[s_], q_)), 1) for q_ in (10, 50, 90)],
                                    relief_9km_m_p50=round(float(np.median(r9_32[s_])), 1), smooth_share_lt_10m=round(float((r5_32[s_] < 10.0).mean()), 4))
            ys_, xs_ = np.nonzero(kp_)
            if ys_.size:
                a0_, a1_, b0_, b1_ = int(ys_.min()), int(ys_.max()) + 1, int(xs_.min()), int(xs_.max()) + 1
                dyk_, dxk_ = nt.step_at((a0_ + a1_) / 2.0 + y0w, (b0_ + b1_) / 2.0 + x0w)     # v34: the adapter
                fr_['coherence'] = hh_coherence(z[a0_:a1_, b0_:b1_], kp_[a0_:a1_, b0_:b1_], dyk_, dxk_)
            if ex_.any() and not row_['stats_over_all_cells']:
                ys_, xs_ = np.nonzero(sel_)
                bb_ = (slice(int(ys_.min()), int(ys_.max()) + 1), slice(int(xs_.min()), int(xs_.max()) + 1))
                zb_ = z[bb_].astype(np.float64); eb_ = ex_[bb_]; kb_ = kp_[bb_]
                st32 = []
                for ax_ in (0, 1):
                    za_ = np.diff(zb_, axis=ax_)
                    s0_ = [slice(None), slice(None)]; s1_ = [slice(None), slice(None)]
                    s0_[ax_] = slice(0, -1); s1_[ax_] = slice(1, None)
                    e0_, e1_ = eb_[tuple(s0_)], eb_[tuple(s1_)]; k0_, k1_ = kb_[tuple(s0_)], kb_[tuple(s1_)]
                    st32.append((np.abs(za_[(e0_ & k1_) | (k0_ & e1_)]), np.abs(za_[k0_ & k1_])))
                    del za_, e0_, e1_, k0_, k1_
                del zb_, eb_, kb_
                acr_ = np.concatenate([a_ for a_, _ in st32]); kpp_ = np.concatenate([b_ for _, b_ in st32])
                fr_['seam_step_m'] = dict(across_px_pairs=int(acr_.size), across_p50_p90=[round(float(np.percentile(acr_, q_)), 1) for q_ in (50, 90)] if acr_.size else None,
                                          kept_p50_p90=[round(float(np.percentile(kpp_, q_)), 1) for q_ in (50, 90)] if kpp_.size else None)
                del st32, acr_, kpp_
            row_['final'] = fr_
        print('v32 hill-kind groups (final):', {r_['group']: {k_: r_.get('final', {}).get(k_) for k_ in ('rel_err_mean_all', 'rel_err_mean_kept', 'within5_cap_all', 'within5_ceiling_all', 'plain', 'coherence')} for r_ in hh_rep['groups']}, flush=True)
        del r5_32, r9_32
    if fjd_rep is not None and fjd_rep.get('applied'):
        # v28: the fjord upland on the FINAL Stage D surface: the D27-style smooth share (5x5 relief < 10 m), the 5-cell relief
        # and the carve (start - model) over the type-1 domain cells and their interior (> 30 km from the water); the tiles
        mf28 = dom & (upl == 1)
        r5_28 = ndimage.maximum_filter(z, 5).astype(np.float64) - ndimage.minimum_filter(z, 5).astype(np.float64)
        cv28 = zs.astype(np.float64) - z_raw.astype(np.float64)
        fin28 = {}
        for nm_, s_ in (('fjord', mf28), ('interior_gt30km', mf28 & (fjd_dw > 30.0))):
            if s_.any():
                fin28[nm_] = dict(px=int(s_.sum()), smooth_share_lt_10m=round(float((r5_28[s_] < 10.0).mean()), 4),
                                  relief_5cell_m_p10_p50_p90=[round(float(np.percentile(r5_28[s_], q_)), 1) for q_ in (10, 50, 90)],
                                  carved_m_p50_p90=[round(float(np.percentile(cv28[s_], q_)), 1) for q_ in (50, 90)],
                                  mean_m=round(float(z[s_].astype(np.float64).mean()), 1))
        fjd_rep['final'] = fin28
        fjd_rep['tiles_v28'] = dict(tiles=len(tiles), rerolled=int(sum(1 for t_ in tiles if fjd_aff[t_['bbox'][0]:t_['bbox'][1], t_['bbox'][2]:t_['bbox'][3]].any())))
        print('v28 fjord detail (final):', fin28, fjd_rep['tiles_v28'], flush=True)
        del mf28, r5_28, cv28
    # v48: an empty mountain domain is a valid held-land case only when all
    # saved terrain and source-bank targets survive exactly and every gate is green.
    no_growth_v48 = None
    if not ledger:
        if dom.any() or tiles or not np.array_equal(z, zs) or not np.array_equal(z_raw, zs) or not all(g.values()):
            raise SystemExit("REFUSED v48: empty tile ledger without exact held terrain and green gates")
        bank_count_v48 = None
        bank_cast_max_v49 = None
        if "source_bank_active" in F.files:
            bank_mask_v48 = F["source_bank_active"][sw]
            if "source_design_target_m" not in F.files:
                raise SystemExit("REFUSED v49: source bank has no design target")
            bank_target64_v49 = F["source_design_target_m"][sw][bank_mask_v48]
            bank_start64_v49 = F["z_start"][sw][bank_mask_v48]
            bank_target32_v49 = bank_target64_v49.astype(np.float32)
            if (not np.isfinite(bank_target64_v49).all()
                    or not np.isfinite(bank_target32_v49).all()
                    or not np.array_equal(bank_start64_v49, bank_target64_v49)
                    or not np.array_equal(z[bank_mask_v48], bank_target32_v49)):
                raise SystemExit("REFUSED v49: no-growth bank differs from verified source at working precision")
            bank_count_v48 = int(bank_mask_v48.sum())
            bank_cast_max_v49 = (float(np.max(np.abs(bank_target64_v49 - bank_target32_v49.astype(np.float64))))
                                 if bank_target64_v49.size else 0.0)
        field_digest_v48 = hashlib.sha256()
        with (Path(a.field) / f"{slug}_uplift_field.npz").open("rb") as stream_v48:
            for chunk_v48 in iter(lambda: stream_v48.read(1 << 20), b""):
                field_digest_v48.update(chunk_v48)
        no_growth_v48 = dict(reason="no eligible mountain-growth cells", field_sha256=field_digest_v48.hexdigest(),
                             source_height_bit_exact=True,
                             bank_target_working_bit_exact=(bank_count_v48 is not None),
                             bank_target_cast_max_abs_m=bank_cast_max_v49,
                             bank_cells=bank_count_v48, window_yxhw=[y0w, x0w, H, W])
        steps_v48 = dict(p50=0.0, max=0, capped=0)
    else:
        steps_v48 = dict(p50=float(np.median([t_["steps"] for t_ in ledger])),
                         max=int(max(t_["steps"] for t_ in ledger)),
                         capped=int(sum(1 for t_ in ledger if t_["stopped_at"] is None)))
    report = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()), tag=a.tag,
                  authority="ADQ-98 GO; the author 2026-09-25 ('build full sheet ... and all'); R84-2, R85, R90, R91",
                  field=Path(a.field).name, partition=part, window=[y0w, x0w, y1w - y0w, x1w - x0w], step_km=round(step, 4),
                  **({'sheet_geom_v34': nt.describe()} if nt.kind != 'affine' else {}),
                  **({'sheet_geom_v36': nt.describe()} if getattr(nt, 'frame_kind', None) == 'latlon' else {}),
                  params=dict(kalp=a.kalp, u0=a.u0, acc_scale=a.acc_scale, D_alpine=a.D, dt=a.dt, max_steps=a.max_steps,
                              iso_min=ISO_MIN, iso_mode=a.iso_mode, family_carve=fam_over, hill_clip=HILL_CLIP, group_px=GROUP_PX, buffer_px=BUFFER_PX, small_px=SMALL_PX, bucket_px=BUCKET_PX,
                              domain_classes=DOMAIN_CLS, held="everything outside the domain (plains = Stage F)"),
                  domain_px=int(dom.sum()), groups=int(lab.max()), tiles=len(tiles),
                  steps=steps_v48,
                  **({'diagnostic_prefix_v53': dict(incomplete=True, executed_steps=a.prefix_steps, planned_max_steps=a.max_steps, acceptance='not_assessed')} if a.prefix_steps is not None else {}),
                  seconds=dict(grow=round(t_grow, 1), total=round(time.perf_counter() - t0, 1)),
                  rescale=scale_rec, margin_rescale=marg_scale,
                  hill_rescale=dict(n=len(hill_scale), p10=round(float(np.percentile(hill_scale, 10)), 3), p50=round(float(np.median(hill_scale)), 3), p90=round(float(np.percentile(hill_scale, 90)), 3)) if hill_scale else None, at_ceiling=atc, lone_summit_violations=summit_bad,
                  lone_summit_list=summit_list[:50], network=net,
                  family_bands_vs_earth=fam_bands, anchor_scale_km=sc, margin_hill_bands=mbands,
                  block64_mean_change_m=dict(p50=round(float(np.percentile(bm[mtm], 50)), 1) if mtm.any() else None,
                                             min=round(float(bm[mtm].min()), 1) if mtm.any() else None),
                  range_mean_m=dict(record=round(float(z_rec[rngm].mean()), 1), lem=round(float(z[rngm].mean()), 1)) if rngm.any() else None,
                  hill_at_cap_share=g_hill_atc, plateau_hill_ceiling_v16=phc_rep, plateau_hill_base_fit_v18=phb_rep, pass_saddles_v19=ps_rep, **({'pass_ramp_v24': pr_rep} if a.pass_ramp else {}), lone_prominence_v19=lp_rep, **({'lone_cone_local_ceiling_v55': lcc_rep55} if lcc_rep55 is not None else {}), soft_ceiling_v13=knee_rep, uplands_v10=upl_report, upland_transient_v12=tr_report, upland_carve_v12=carve_rep, canyon_plateaus_v12=canyon_rep, family_roughness_v12=fam_rough_rep, parallel_v11=dict(workers=a.workers, pool_breaks=pool_breaks), lone_secondary_tops_lowered=n_sec, plateau_lone_lowered_v23=n_low23[0], upland_u_headroom_v21=uhr_rep, upland_peak_fit_v21=upf_rep, **({'upland_fit_v30': fit30_rep} if fit30_rep is not None else {}), **({'region_kinds_v25': rk_rep} if a.region_kinds else {}), **({'island_peak_fit_v27': isl27_rep} if isl27_rep is not None else {}), **({'fjord_detail_v28': fjd_rep} if fjd_rep is not None else {}), **({'small_cell_case_v31': sc_rep} if sc_rep is not None else {}), **({'hill_floor_v31': sc_hrep} if (sc_hrep is not None and sc_rep is None) else {}), **({'hill_headroom_v32': hh_rep} if hh_rep is not None else {}), **({'iso_inverse_v33': iso33_rep} if iso33_rep is not None else {}), **({'tile_plan_v35': tp35_rep} if tp35_rep is not None else {}), routing_v38=a.routing, **({'erod_bands_v38': eb_rep} if eb_rep is not None else {}), **({'fit_texture_preserve_v38': ftp_rep} if ftp_rep is not None else {}), gates=g, all_green=all(g.values()) and a.prefix_steps is None and not (lcc_rep55 and lcc_rep55["review_exception"]),
                  **({"lone_roughness_budget_v60": dict(enabled=True, reserved_cells=int((rough_budget60 > 0).sum()) if rough_budget60 is not None else 0, positive_relief_limited_cells=budget_limited60)} if a.lone_roughness_budget else {}), tile_ledger=ledger)
    if a.lone_carve:
        report["lone_carve_v63"] = dict(rows=lone_carve63, reuse_rule="full-source dependency hashes; no signature waiver")
    if a.lone_core_target:
        report["lone_core_target_v62"] = dict(enabled=True, rows=core_targets62)
    if a.pass_counter_ramp:
        report["pass_counter_ramp_v62"] = dict(enabled=True, proof_changed=False, grade=PASS_RAMP_G)
    if pit_points52 is not None:
        report['pit_trace_v52'] = dict(points=pit_points52, tiles=[
            dict(tile=t['tile'], bbox=t['bbox'], **t['pit_trace_v52']) for t in ledger])
    if no_growth_v48 is not None:
        report['no_growth_v49'] = no_growth_v48
    if source_floor_report:
        report['source_shore_minimum'] = source_floor_report
    if source_native_report is not None:
        report['verified_native_source_v45'] = source_native_report
    out.mkdir(parents=True)
    _publish_durable_v50(out / f"{slug}_lem.npy", lambda stream: np.save(stream, z, allow_pickle=False))
    _publish_durable_v50(out / f"{slug}_lem_domain.npy", lambda stream: np.save(stream, dom, allow_pickle=False))
    _publish_durable_v50(out / f"{slug}_lem_start.npy", lambda stream: np.save(stream, zs, allow_pickle=False))
    _publish_durable_v50(out / f"{slug}_lem_raw.npy", lambda stream: np.save(stream, z_raw, allow_pickle=False))
    if ps_routes is not None:
        _publish_durable_v50(out / 'pass_routes_v19.json', lambda stream: stream.write(json.dumps(ps_routes).encode('utf-8')))
        if ps_rel is not None:
            _publish_durable_v50(out / 'pass_frame_v19.npz',
                                 lambda stream: np.savez_compressed(stream, released=ps_rel, crest=ps_crest))
    if ps_ramp is not None:
        _publish_durable_v50(out / 'pass_ramp_v24.npz',
                             lambda stream: np.savez_compressed(stream, fill=ps_ramp))
    f4 = max(1, int(np.ceil(max(H, W) / 1400)))
    zr4 = z_rec[::f4, ::f4]; z4 = z[::f4, ::f4]
    A_, B_ = hs_fixed(zr4, step * f4), hs_fixed(z4, step * f4)
    wat = np.isin(cls[::f4, ::f4], (0, 1, 2))
    tiles_im = []
    for im in (A_, B_):
        rgb = np.stack([im] * 3, -1); rgb[wat] = (150, 180, 210); tiles_im.append(rgb)
    cv = Image.new("RGB", (2 * tiles_im[0].shape[1] + 10, tiles_im[0].shape[0] + 40), (240, 240, 240)); d = ImageDraw.Draw(cv)
    d.text((6, 6), f"Stage D full sheet {slug} {a.tag}: record | LEM (fixed light, 1/{f4}); gates {'GREEN' if report['all_green'] else g}", fill=(10, 10, 10))
    cv.paste(Image.fromarray(tiles_im[0]), (0, 40)); cv.paste(Image.fromarray(tiles_im[1]), (tiles_im[0].shape[1] + 10, 40))
    _publish_durable_v50(out / f"{slug}_lem_sheet_plate.png", lambda stream: cv.save(stream, format="PNG"))
    # Publish the report last; a directory with incomplete member files cannot
    # be mistaken for a reported Stage D result. Independent gates still decide acceptance.
    _publish_durable_v50(out / "report.json", lambda stream: stream.write(json.dumps(report, indent=1).encode('utf-8')))
    print(json.dumps({k: report[k] for k in ("domain_px", "groups", "tiles", "steps", "seconds", "gates", "range_mean_m", "margin_rescale",
                                               "block64_mean_change_m")}, indent=0))
    print(json.dumps(fam_bands, indent=0)[:2500])



def repair_saved_fit_floor():
    """Reapply the existing pre-fit bound after fitting, without erosion growth.
    The bound is min(prepared start, 1 m, finite ceiling), in the original FTP
    mask with its original guard. This is the bound already defined in main;
    no datum, new terrain formula or new water identity is introduced.
    """
    import argparse,hashlib,json,os
    import l3_source_support_v15 as NATIVE
    ap=argparse.ArgumentParser()
    ap.add_argument('--repair-fit-floor',action='store_true')
    for key in ('slug','field','lem','input-heights','out'):ap.add_argument('--'+key,required=True)
    ap.add_argument('--fit-texture-preserve',default='env=10;types=1,2')
    ap.add_argument('--ftp-guard',action='store_true')
    ap.add_argument('--expected-repair-cells',required=True,type=int)
    a=ap.parse_args();out=Path(a.out);assert not out.exists()
    def digest(p):
        h=hashlib.sha256()
        with Path(p).open('rb') as f:
            for chunk in iter(lambda:f.read(8*1024*1024),b''):h.update(chunk)
        return h.hexdigest()
    lem=Path(a.lem);field=Path(a.field)/f'{a.slug}_uplift_field.npz'
    paths=[Path(a.input_heights),field,lem/f'{a.slug}_lem_start.npy',lem/f'{a.slug}_lem_raw.npy',lem/f'{a.slug}_lem_domain.npy',lem/'report.json',lem/'pass_routes_v19.json',lem/'pass_frame_v19.npz']
    identities={str(p):digest(p) for p in paths}
    incoming=np.load(a.input_heights,mmap_mode='r');prepared=np.load(paths[2],mmap_mode='r');domain=np.load(paths[4],mmap_mode='r')
    with np.load(field) as f:
        native=NATIVE.native_downstream_field(f,np.s_[:,:],incoming)
        cls=native['cls'];ceiling=f['ceiling'];upl=f['upl_type'] if 'upl_type' in f else None;protect=f['protect']
    cfg=_parse_ftp(a.fit_texture_preserve)
    mask=(domain&np.isin(upl,np.array(cfg['types']))) if upl is not None else domain.copy()
    if a.ftp_guard:mask &= ~(protect|ndimage.binary_dilation(cls==5,iterations=3)|np.isin(cls,(7,9)))
    lower=np.minimum(prepared,1.)
    lower=np.where(np.isfinite(ceiling),np.minimum(lower,ceiling),lower).astype(np.float32)
    changed=mask&(incoming<lower)
    assert int(changed.sum())==a.expected_repair_cells,'Repair scope differs from approved measured scope'
    hard=native['held'].copy()
    for route in json.loads((lem/'pass_routes_v19.json').read_text()):hard[route['y'],route['x']]=True
    with np.load(lem/'pass_frame_v19.npz') as f:hard|=f['crest']|f['released']
    assert not (changed&hard).any(),'Existing lower bound would change a held control'
    z=np.array(incoming,copy=True);z[changed]=lower[changed]
    gates=NATIVE.check_native_downstream(native,incoming,z)
    gates.update(only_raising=bool(np.all(z>=incoming)),only_existing_fit_bound=bool(np.array_equal(z[changed],lower[changed])),
        outside_scope_exact=bool(np.array_equal(z[~changed],incoming[~changed])),hard_controls_exact=bool(np.array_equal(z[hard],incoming[hard])))
    assert all(gates.values())
    yy,xx=np.where(changed);report=dict(producer=Path(__file__).name,scope='post-fit-existing-bound-only',slug=a.slug,
        input_hashes=identities,erosion_recomputed=False,expected_cells=a.expected_repair_cells,changed_cells=int(changed.sum()),
        bbox=[int(yy.min()),int(xx.min()),int(yy.max()+1),int(xx.max()+1)],max_raise_m=float((z[changed]-incoming[changed]).max()),
        changed_flat_sha256=hashlib.sha256(np.flatnonzero(changed).astype('<i8').tobytes()).hexdigest(),
        rule='Original pre-fit min(prepared_start,1m,finite_ceiling) bound in original FTP mask after fit',gates=gates)
    assert all(digest(p)==h for p,h in identities.items()),'Input changed during repair'
    out.mkdir(parents=True)
    with (out/f'{a.slug}_elev_fit_floor.npy').open('xb') as f:np.save(f,z);f.flush();os.fsync(f.fileno())
    with (out/'fit_floor_report.json').open('x',encoding='utf8') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(report),flush=True)

if __name__ == "__main__":
    import sys
    if "--repair-fit-floor" in sys.argv: repair_saved_fit_floor()
    else: main()
