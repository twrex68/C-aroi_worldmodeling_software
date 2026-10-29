# REUSE CHECK: v35 extends v34 native selector with opt-in v14 missing-bed lift; see pinned patcher.
#!/usr/bin/env python3
# REUSE CHECK: Searched code inventory, generation registry, scripts, and latest handoff.
# Closest: source-support v13 assembles verified Carry tiles; Stage C v33 selects them;
# Stage D v50 guards review windows. This extends Stage C v33's registration only.
"""
l3_uplift_field_v25.py -- v24 with the SAME --stamp-base-rise flag, its CAP SEMANTICS CHANGED
(builder_D47V25, R135-1/D47 "option 3", AUTHOR_RULINGS_2026-10-05_R135.md; plan r2 Sec 4.1f): the
only cap is the planetary limit HARD_CAP_M = 8,424.0 m (gravity relief ceiling x1.10 illiriac,
CEAROI_V3_CONSTANTS.md 'Relief ceiling (v3)'); ceiling_new = min(ceiling_old + rise, 8424.0) --
the summit rises WITH the base (v24 froze the ceiling at its pre-fix value and only let the base
rise, compressing the relief -- REJECTED, "do not squash ranges"); lone_target re-derived from the
risen ceiling exactly as v24 did; zs rises by the SAME delta actually applied to the ceiling (post
hard-cap-clip), so relief/prominence (R100-5) is kept exactly even where the hard cap binds. R22
tiers / range-type ceilings / the island contract are NOT reintroduced as caps. `margin` (same SET
key) no longer compresses anything -- [PROPOSED] repurposed as a near-cap reporting threshold only.
Per-component report adds cap_bind (expected ~0; reported exactly when it binds, with the forgone
metres) and the R135-1(4) habitability note (area newly pushed above [PROPOSED] 2,500 m / 3,000 m,
the R112 ice-line band, per component with a >30%-of-area flag, and by 5-degree latitude band).
Flag off = v24 bit-for-bit = v23 bit-for-bit.

l3_uplift_field_v24.py -- v23 + ONE new default-OFF flag (builder_D47FIX, R129/D47, the author's
stamp-moat ruling 2026-10-04; plan r2 Sec 4.1e): --stamp-base-rise [SET] -- a new pass, just before the
final savez, after every upland group's ceiling/upl_mean/upl_peak are final: every stamp cell (rng_c |
lone_c) within `radius` km [PROPOSED 10] of a non-stamp, non-water upl_type != 0 cell inherits that
neighbour's base-rise = max(ceiling - z_rec, 0) (EDT nearest + a `smooth` km [PROPOSED 5] gaussian
blur), added to its zs and (R22-cap-clipped; see the docstring / build report for the exact reading)
its ceiling and lone_target; where the risen zs would land within `margin` m [PROPOSED 100] of its own
cap the applied rise compresses so the margin is kept (a safe no-regression floor, never lowers a
cell). Per stamp component: cells risen, median/max rise, cap-bind and margin-compressed counts; a
stamp with no upland neighbour in reach is left untouched and counted. Flag off = v23 bit-for-bit.

l3_uplift_field_v23.py -- v22 + THREE independent default-OFF flags (Builder C23, R123-4, the medium
update, S2): --support-taper <km> (tier-2 support/taper, R121-1: a bounded SDF-smooth taper on the R99
canyon-plateau support and the island-plateau-contract core, R121-3 plateau-core-guarded at 40%% of the
plateau's own local half-width, clipped to its own domain and never past protect/water/another upland);
--family-warp AMP_KM[,WAVELENGTH_KM] (D40/F107: a smooth seeded displacement warps the LOOKUP into the
district block-grid family fallback `dfam` -> `dfam_bg`, used only in the family formula's non-mountain
branch and the R91 margin's `dmf`, so that raster-locked edge becomes organic; every drawn range/lone/
hill stamp keeps its ruled family exactly); --family-blend-km S (D40/F107: gaussian-blends
acc_crit_km2/d_mult/k_mult/z_start across the (warped) boundary, off every protect/stamp/upland cell,
which the patcher asserts stays bit-exact). All three off = v22 bit-for-bit.

l3_uplift_field_v22.py -- v21 + --island-contract-plain-pin <json> (agent_M, 2026-10-01; R108-4): the kept-plain set of
v20's plain share fixed to a candidate field's (its report's plain_kept list), so correcting a few inventory rows changes
no other island's treatment; the rule's own pick is reported beside the pin. Off = v21 bit-for-bit.

l3_uplift_field_v21.py -- v20 with the sheet geometry through cearoi_s12_sheet_geom_v1 (agent_J, 2026-09-29): Polnaria runs on
its fitted azeq frame (per-cell step lengths; the island centroid's cell; azeq lat/lon); the ten sheets == v20 bit-for-bit.

l3_uplift_field_v20.py -- v19 + --island-contract-plain-share S: a seeded share of the contract bodies (stratified by size
bin and texture, largest remainder) keeps v17's island recipe ("leave 20-25% as lower detail lower relief similar to
v17", the author 2026-09-27); + --island-contract-region-taper: the contract core keeps the coast offset from a bound
region and its membership falls to it (no plateau wall on a region's fringe). Both off = v19 bit-for-bit.

l3_uplift_field_v19.py -- v18 with the bound rough-country regions keeping precedence over the island contract: the
contract runs after the region path and builds each island on the cells no region took (its core kept off them);
the region cells are bit-exact with a run without the contract. Off = v18 = v17 bit-for-bit.

l3_uplift_field_v18.py -- v17 + THE ISLAND PLATEAU CONTRACT (--island-contract <inventory.json>; R100-3 / R101-3, ADQ-111 a):
every eligible inventory island (not an authored exception, islet, lake island or world-only island) is one type-3 fit
group with a plateau level (the inventory top +-3%, under its class and 3,000 m), a core of its blocks covering its cover
target, a shoulder to the coast and its texture class (busy / medium / low) in the carving fields; the 150,000 km2
exclusion retired for them. Off = v17 bit-for-bit.

l3_uplift_field_v17.py -- v16 with the region memberships from c1_rough_regions_v2 (a running minimum: any number of
provinces; no sentinel pinholes beside water blocks). Identical to v16 on ET and LP.

l3_uplift_field_v16.py -- v15 + the BOUND ROUGH-COUNTRY REGIONS (--regions; R100-2, R101-1): continuous region
memberships (geodesic, seeded irregular fade, max over provinces) as one lone-cluster fit group per region.

l3_uplift_field_v15.py -- v14 with a regional apron around the canyon plateaus (--canyon-apron) and enclosed
margin valleys up to --hole-max-margin-km2 joining the enclosed holes (no radial starbursts).

l3_uplift_field_v14.py -- v13 with a 2,000 m cap on the peaks of islands that carry no drawn mountain stamps.

l3_uplift_field_v13.py -- v11 with the R99 canyon systems rebuilt for the review: an entrenched-meander trunk
course (the driver cuts the gorge), a more organic outline and escarpment, a rough start and a varied caprock; and
R98 islands with size-scaled peaks and seeded highland centres.

l3_uplift_field_v11.py -- v10 + the R99 CANYON PLATEAUS (upland type 4, --canyons large,medium): organic asymmetric
plateaus crossed by antecedent trunk rivers held as base level; the driver carves the side canyons (fields
canyon_trunk, canyon_base, canyon_h).

l3_uplift_field_v10.py -- v9 with authored passes inside raised uplands released as plateau cols
(--release-upland-passes; field pass_col) and authored special-geology islands excluded from the R98 recipe.

l3_uplift_field_v9.py -- v8 + the UPLAND REGIONS: fjord coasts (R94, --fjord-regions), lone clusters (R95,
--lone-uplands) and islands (R98, --island-uplands); fields upl_type / upl_group / upl_mean / upl_peak / lone_target.

l3_uplift_field_v8.py -- v7 with channel-initiation areas >= 10 km2 for dissected, volcanic and hill ground, and the
enclosed-gap funnel filled by normalized Gaussian interpolation (no square closing, no rings) (R93-1).

l3_uplift_field_v7.py -- v6 with seeded noise on the foothill/hinterland uplift ramps, start roughness on the
margins and the foothill channel area 12 km2 (the v6 LP sheet run combed the planar foothill ramps into parallel E-W
channels).

l3_uplift_field_v6.py -- v5 + R91: circle margins (class 11) become foothills / hinterland from the nearest
range and the district, released from protection (the margin bit only); lones take their family's channel-initiation
area (acc 0 combed the lones on the anisotropic high-latitude grid).

l3_uplift_field_v5.py -- v4 with the diffusion multipliers CALIBRATED by the ADQ-96 sweep (alpine base D 0.3:
himalayan x2.7, Andean x2.3; others unchanged).

l3_uplift_field_v4.py -- v3 with the polar flattening (R8, R15-4, R6-1) applied to the range ceilings, and
sheet-tag atlas ids for promoted ranges.

l3_uplift_field_v3.py -- v2 + promoted ranges (--ranges, --extra promotion.json) and the Kethara-type fjord
zone (--fjord-zone: lone/hill stamps in the zone take the fjord family; intensity stored as fjord_intensity).

l3_uplift_field_v2.py -- Stage C v2 (derivation 46 §v2; R89 + the author's carving direction of 2026-09-25):
v1's uplift / start / ceiling / protect fields, with

 1. FAMILY PER RANGE FROM THE RULING (range_types_ruled_v2): each circled range takes its ruled type; its lone and hill
    pixels take the family of the nearest range (v1's district rule where no range lies within LONE_REACH_KM).
 2. FRONTS from the ruled bearings, for every type that has one (collision: thrust front on the downgoing side with the
    hinterland shelf behind; Andean: crest shifted toward the trench, steep front; rift shoulder: escarpment facing the
    rift; alpine with a front: a mild asymmetry). t = 0 on the back side, 1 on the front side, per range.
 3. CARVING THAT VARIES BY MOUNTAIN TYPE (the author: "make sure there are some different random seeds and directions and
    that you vary channel carving and dendritic nature slightly by mountain TYPE"):
      acc_crit_km2  channel-initiation area per pixel (valley spacing / how dendritic): CARVE[family][0]; lones 0 (they
                    incise freely: acc > 0 made them mesas, R88 sweep); hills HILL_ACC
      d_mult        hillslope diffusivity multiplier per pixel (rounded vs sharp): CARVE[family][1]
      k_mult        v1's family erodibility x (1 + amp * n), n = unit noise SEEDED PER RANGE (keys slug, 'carve', range id)
                    and STRETCHED along that range's valley direction: across the range axis for transverse-valley types
                    (himalayan, Andean, rift, alpine), along it for trellis; amp and stretch = CARVE[family][2:4].
    Every number is a candidate judged on the Stage D plates against Stage A.

    python l3_uplift_field_v2.py --slug lp --part <partition dir> --ruled <range_types_ruled dir> --atlas <range_atlas dir> --out <dir>
Outputs <slug>_uplift_field.npz (v1's fields + acc_crit_km2, d_mult), <slug>_uplift_table.json, plate.
"""
import argparse
import hashlib
import json
import os
import sys
from datetime import date
from pathlib import Path

import numpy as np
import l3_source_support_v1 as SOURCE
import l3_source_support_v9 as NATIVE_SOURCE
import l3_source_support_v12 as WINDOW_SOURCE
import l3_source_support_v13 as MULTI_WINDOW_SOURCE
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_districts_loader_v1 as DL
import cearoi_noise_v1 as NZ
import cearoi_render_v1 as RD
import cearoi_seeds_v1 as SS
import cearoi_sheet_geom_v2 as SG
import cearoi_native_geom_v1 as G9
import cearoi_erosion_v6 as E9
import cearoi_metric_v1 as M9
import cearoi_s12_sheet_geom_v1 as SGEO21   # v21: the sheet geometry adapter (Polnaria's azeq frame; the ten sheets' NativeTransform)

PROJECT = Path(os.environ["CEAROI_PROJECT"]) if os.environ.get("CEAROI_PROJECT") else Path(__file__).resolve().parents[3]   # v24: CEAROI_PROJECT override (this codebase's own convention; see make_uplift_field_v24.py)
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SEED = 20260918
SHEET_TAG = {"lp": "LP", "ela_tarem": "ET", "alturasia": "AL", "arisca_ulthwain": "AU", "kal_torith": "KT", "kal_ushar": "KU", "karas_guran": "KG", "kethara": "KE", "maris": "MA", "polnaria": "PO", "sironia": "SI"}
BLOCK = 96
LONE_REACH_KM = 400.0
FAMILY_NAME = {1: "alpine", 2: "trellis", 3: "dissected", 4: "rift_shoulder", 5: "plateau", 8: "fjord", 9: "rocky_coast",
               10: "himalayan", 11: "andean", 16: "basin_range", 17: "old_glaciated", 18: "volcanic"}
MOUNTAIN_FAMILY_CODES = tuple(FAMILY_NAME)
# family: (acc_crit km2, D multiplier, K-noise amplitude, stretch, valley direction 'across'|'along'|'none', K multiplier)
CARVE = {1: (10.0, 1.0, 0.15, 3.0, "across", 1.0),
         10: (14.0, 2.7, 0.25, 4.0, "across", 1.0),   # d_mult calibrated (ADQ-96): effective D 0.8 at alpine 0.3
         11: (8.0, 2.3, 0.20, 3.0, "across", 1.0),    # d_mult calibrated (ADQ-96): effective D ~0.7
         3: (10.0, 1.6, 0.05, 1.5, "none", 3.0),   # v8: acc 6 -> 10 (R93-1)
         4: (12.0, 1.0, 0.20, 3.0, "across", 1.0),
         5: (16.0, 0.6, 0.10, 2.0, "none", 1.0),
         2: (12.0, 1.0, 0.50, 6.0, "along", 0.7),
         16: (20.0, 1.2, 0.30, 4.0, "along", 1.0),
         8: (10.0, 1.0, 0.15, 3.0, "across", 1.0),
         9: (10.0, 1.0, 0.10, 2.0, "none", 1.0),
         17: (12.0, 1.3, 0.10, 2.0, "none", 0.8),
         18: (10.0, 0.8, 0.00, 1.0, "none", 0.5)}   # v8: acc 6 -> 10 (R93-1)
HILL_ACC, HILL_D, HILL_K = 10.0, 1.3, 2.0   # v8: acc 6 -> 10 (R93-1)
NOISE_WL_KM = 20.0
FJ_MEAN, FJ_PEAK = (2000.0, 1500.0, 700.0), (2500.0, 2000.0, 1000.0)   # R94: centre, |t| = 1/3, ends
LC_SIGMA_KM, LC_THR, LC_THR_HI, LC_RANGE_KM, LC_REACH_KM, LC_ACC = 25.0, 0.06, 0.20, 80.0, 60.0, 12.0   # R95
LC_MEAN_FRAC, LC_PEAK_FRAC = 0.25, 0.45   # R95: of the way from the plain base to the local lone summits
ISL_PEAK_CAP_NOSTAMP = 2000.0   # v14: the island peak cap where no mountain is drawn
CANYON_APRON_W = 0.6               # v15: the canyon apron fades over this x R beyond the rim
ISL_MAX_KM2, ISL_MIN_PX = 150000.0, 12   # R98
PASS_NEAR_PX = 6                           # v10: a pass within this many px of an upland is released as a col
ISL_MATCH_KM = 60.0                         # v10: gazetteer match radius beyond the island's own radius
GAZ = RF / 'island_gazetteer_authored_v2.json'
REGION_GROUP0, REGION_LOBE_AMP, REGION_K_SECTOR = 40000, 0.2, 0.2   # v16: region fit groups (30000+ = canyons); 60 km lobe and erodibility-sector variation
LONE_PROM_MIN16 = 100.0   # v16 (R100-5 on the region path): a lone touching a region stands at least this far above the region's ring peak
# v18 (R100-3 / R101-3, ADQ-111 a): THE ISLAND PLATEAU CONTRACT (--island-contract); every number a pilot design choice
ISL18_GROUP0 = 25000                        # contract island fit groups = 25000 + the inventory body id (v17's islands: 20000 + its own label)
ISL18_MAX_M, ISL18_JIT = 3000.0, 0.03       # R100-3: the plateau maximum; R23-1: +-3% on the inventory's plateau top, mirrored under the class
ISL18_SH_FRAC, ISL18_SH_KM = 0.25, (6.0, 30.0)   # the shoulder: 0.25 x the island's equivalent radius, clipped (km) (the regions' 20 km shoulder, scaled)
ISL18_CORE_MAX = 0.70                       # the core never takes more than 70% of the island's contract cells: a stamp-heavy island (Odar Set,
                                            # Farin) keeps a shoulder to the coast (at 0.85 the LP-R07 plateau met the sea in a ~2 km cliff all round)
ISL18_CORE_MIN = 0.05                       # core pieces under 5% of the core area are dropped (no satellite specks); the kept pieces grow back to the area
ISL18_BLEND = 2.0                           # block levels blend by exp(-2 x (d2 - d2_min)) of the blocks' elliptical distances (no straight step)
ISL18_HB = (0.88, 1.0)                      # secondary blocks stand a seeded 0.88-1.0 x the level (R100-3: blocks vary in relative height)
ISL18_LOW = (0.08, 0.16)                    # the coastal lowland: a seeded share of the plateau raise (with the R98 variety)
ISL18_COAST_PX = 1.5                        # the coastal taper: >= 1.5 cells or 0.35 x the shoulder
ISL18_LAKE_SHARE = 0.5                      # a body whose 2-cell water ring is > 50% lake is a lake island (v17's treatment unless --island-contract-lake-islands)
# texture class (the inventory's busy / medium / low; R100-3: busy = more coherent landform systems -- plateau breakup, rim
# complexity, canyon branches -- never white noise): k = (k_edge + (k_core - k_edge) x S) x exp(k_amp x n16/8/4km) with S the plateau
# membership (a resistant plateau top as the R99 caprock, a softer rim and lowland); acc likewise (km2); u_amp = the one-sided plateau
# undulation of u_shape (24/10/4 km, crests held at +0.5 sd); dm = diffusivity; rimv = the shoulder width's variation along the rim;
# warp = the block outline warp; surv = the plateau share expected to survive the carving. Calibrated on driver v24 windows (agent_F,
# ET 6 / ET 115 / LP 223, Q6 line): the 5-cell relief of the surviving core / the level ~0.2 busy, ~0.13 medium, ~0.08 low (ETOPO at
# ~1.9 km: Colorado Plateau 212-266 m, Iceland 281 m, Tibet 219 m); the lone-cluster level (--lc-k 3) dissected the plateau away
# the core is designed at the cover target / surv (never below the target, never above ISL18_DESIGN_MAX of the island)
ISL18_TEX = {"busy": dict(k_core=1.0, k_edge=1.8, k_amp=0.30, u_amp=0.10, acc_core=10.0, acc_edge=8.0, dm=0.9, rimv=1.0, warp=0.35, surv=0.60),
             "medium": dict(k_core=0.85, k_edge=1.4, k_amp=0.20, u_amp=0.06, acc_core=10.0, acc_edge=10.0, dm=1.0, rimv=0.6, warp=0.25, surv=0.72),
             "low": dict(k_core=0.6, k_edge=1.1, k_amp=0.10, u_amp=0.04, acc_core=12.0, acc_edge=12.0, dm=1.2, rimv=0.3, warp=0.15, surv=0.82)}
ISL18_DESIGN_MAX = 0.60                     # the designed plateau province never exceeds 60% of the island (R100-3's upper bound)
ISL18_LREF, ISL18_LBETA, ISL18_LCLIP = 1800.0, 0.35, (0.75, 1.3)   # k x clip((1,800 m / level)^0.35): the same texture class carves a 2,357 m
                                            # plateau ~1.3-2x deeper (relative) than a 1,712 m one at equal k (agent_F windows); R100-3: busy / medium / low is
                                            # feature abundance, independent of plateau height


def blocks_to_px(blk, H, W):
    a = np.kron(blk, np.ones((BLOCK, BLOCK), blk.dtype))
    return np.pad(a, ((0, max(0, H - a.shape[0])), (0, max(0, W - a.shape[1]))), mode="edge")[:H, :W]


def smoothstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def comp_norm(z13, mask):
    """p (dome 0..1) and q (edge distance 0..1) over one mask."""
    ys, xs = np.nonzero(mask)
    lo, hi = float(z13[mask].min()), float(z13[mask].max())
    p = np.clip((z13[mask] - lo) / max(hi - lo, 1.0), 0, 1)
    dt = ndimage.distance_transform_edt(mask)[mask]
    q = np.clip(dt / max(dt.max(), 1.0), 0, 1)
    return ys, xs, p, q, lo


def comp_norm_filled(z13, mask, fill):
    """v6: comp_norm with the edge distance q measured on mask | fill (enclosed brush gaps are not range edges)."""
    ys, xs = np.nonzero(mask)
    lo, hi = float(z13[mask].min()), float(z13[mask].max())
    p = np.clip((z13[mask] - lo) / max(hi - lo, 1.0), 0, 1)
    dt = ndimage.distance_transform_edt(mask | fill)[mask]
    q = np.clip(dt / max(dt.max(), 1.0), 0, 1)
    return ys, xs, p, q, lo


def asym_peak(t, peak, w_back, w_front):
    w = np.where(t < peak, w_back, w_front)
    return np.exp(-((t - peak) / w) ** 2)


def aniso_noise(shape, bearing_deg, wl_px, stretch, rng):
    """Unit-std noise elongated along map bearing `bearing_deg` (0 = north/up, 90 = east/right) by `stretch`."""
    H, W = shape
    pad = int(3 * wl_px) + 8
    base = ndimage.gaussian_filter(rng.standard_normal((H + 2 * pad, W + 2 * pad)).astype(np.float32), max(wl_px / 4, 0.8))
    b = np.radians(bearing_deg)
    ey, ex = -np.cos(b), np.sin(b)                     # unit vector of the bearing in native (y down, x right)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    Y -= H / 2; X -= W / 2
    along = Y * ey + X * ex; across = -Y * ex + X * ey
    yy = across + H / 2 + pad; xx = along / stretch + W / 2 + pad
    f = ndimage.map_coordinates(base, [yy, xx], order=1, mode="reflect")
    return (f - f.mean()) / max(float(f.std()), 1e-9)


def _parse_support_taper(spec):
    """v23 (R121-1/R121-3): '--support-taper' takes a bare km value (argparse already gives us a float; this
    helper exists only so a 'km=<val>' SET-string spelling also works)."""
    if spec is None:
        return 0.0
    s = str(spec).strip()
    if not s:
        return 8.0
    if "=" in s:
        s = s.split("=", 1)[1]
    return float(s) if s else 8.0


def _sdf_taper_mask(mask, taper_km, dy_km, dx_km, clip=None):
    """v23 (R121-1, tier-2 support/taper; ref worker_B/repair_proofs_v1.boundary_normal_lock): the SDF-smooth proxy
    -- a signed distance field of `mask`, gaussian-smoothed by `taper_km` (km, isotropic in the local sampling),
    re-thresholded at 0. A bounded morphological taper: it does not move the boundary more than ~taper_km, and it
    de-locks an axis-aligned edge without needing to detect the lock first (a flag-off / taper_km<=0 run is a no-op).
    `clip`, if given, bounds the result so it never grows past the plateau's own crop/eligible domain."""
    if taper_km <= 0 or not mask.any():
        return mask.copy(), 0
    d_in = ndimage.distance_transform_edt(mask, sampling=(dy_km, dx_km))
    d_out = ndimage.distance_transform_edt(~mask, sampling=(dy_km, dx_km))
    sdf = d_in - d_out
    s_ = 0.5 * (dy_km + dx_km)
    sdf_s = ndimage.gaussian_filter(sdf, taper_km / max(s_, 1e-6))
    new_mask = sdf_s > 0.0
    if clip is not None:
        new_mask = new_mask & clip
    return new_mask, int((new_mask != mask).sum())


def _plateau_guard_km(mask, dy_km, dx_km, frac=0.4):
    """v23 (R121-3, the plateau-core guard): the taper may use at most `frac` of the plateau's own local
    half-width -- the MEDIAN interior distance-transform value of the untapered mask (so one thin spur does not
    set the bound for the whole plateau, and a small plateau's core is barely touched)."""
    if not mask.any():
        return 0.0, 0.0
    d_in = ndimage.distance_transform_edt(mask, sampling=(dy_km, dx_km))
    half_w = float(np.median(d_in[mask]))
    return frac * half_w, half_w


def _parse_family_warp(spec):
    """v23 (D40/F107): '--family-warp AMP_KM[,WAVELENGTH_KM]' (defaults 25 km amplitude, 120 km correlation
    length, when the flag is given with no value or a partial value)."""
    parts = [p.strip() for p in str(spec or "").split(",") if p.strip()]
    amp = float(parts[0]) if len(parts) > 0 and parts[0] else 25.0
    wl = float(parts[1]) if len(parts) > 1 and parts[1] else 120.0
    return amp, wl


def _family_warp_field(H, W, dy_km, dx_km, amp_km, wl_km, slug):
    """v23 (D40/F107): a smooth random displacement field (DETERMINISTIC geographic seed
    sha256('famwarp:'+slug), never hash()/a tile index; physical km units) used to WARP the family label LOOKUP
    before the per-family parameters are assigned, so a raster/block-grid-exact family boundary (the district
    fallback `dfam`; D40) becomes organic. amp_km: displacement amplitude; wl_km: its correlation length."""
    seed = int(hashlib.sha256(f"famwarp:{slug}".encode()).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed)
    s_ = max(dy_km, dx_km)
    sig_px = max(wl_km / s_ / 2.0, 1.0)
    pad = int(np.ceil(3 * sig_px)) + 8
    by = rng.standard_normal((H + 2 * pad, W + 2 * pad))
    bx = rng.standard_normal((H + 2 * pad, W + 2 * pad))
    by = ndimage.gaussian_filter(by, sig_px)[pad:pad + H, pad:pad + W]
    bx = ndimage.gaussian_filter(bx, sig_px)[pad:pad + H, pad:pad + W]
    by = (by - by.mean()) / max(float(by.std()), 1e-9) * amp_km
    bx = (bx - bx.mean()) / max(float(bx.std()), 1e-9) * amp_km
    return by.astype(np.float32), bx.astype(np.float32)


def parse_stamp_base_rise_set(spec):
    """v25 (R135-1/D47 'option 3', builder_D47V25): --stamp-base-rise [SET]: 'radius=10;smooth=5;margin=100'
    over SBR_RADIUS_KM, SBR_SMOOTH_KM, SBR_MARGIN_M (unchanged keys from v24; all [PROPOSED]; margin is now a
    near-cap reporting threshold only -- see the build report / module docstring for the reasoning)."""
    cfg = dict(radius_km=10.0, smooth_km=5.0, margin_m=100.0)
    KEY = {"radius": "radius_km", "smooth": "smooth_km", "margin": "margin_m"}
    for item in [s_.strip() for s_ in (spec or "").split(";") if s_.strip()]:
        k_, eq_, v_ = item.partition("=")
        k_ = k_.strip(); v_ = v_.strip()
        try:
            if not eq_:
                raise ValueError("no '='")
            if k_ not in KEY:
                raise ValueError("unknown key")
            cfg[KEY[k_]] = float(v_)
        except ValueError as e_:
            raise SystemExit(f"REFUSED v25: --stamp-base-rise item {item!r}: {e_} (keys radius, smooth, margin)")
    if cfg["radius_km"] <= 0.0 or cfg["smooth_km"] < 0.0 or cfg["margin_m"] < 0.0:
        raise SystemExit(f"REFUSED v25: radius > 0 km, smooth >= 0 km, margin >= 0 m (got {cfg})")
    return cfg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--part", required=True)
    ap.add_argument("--ruled")
    ap.add_argument("--atlas")
    ap.add_argument("--out", required=True)
    ap.add_argument("--ranges", default=None)
    ap.add_argument("--extra", nargs="*", default=[])
    ap.add_argument("--fjord-zone", default=None)
    ap.add_argument("--fjord-regions", default=None)
    ap.add_argument("--lone-uplands", action="store_true")
    ap.add_argument("--island-uplands", action="store_true")
    ap.add_argument("--release-upland-passes", action="store_true", help="v10: passes inside uplands become plateau cols")
    ap.add_argument("--canyons", default="", help="v11: R99 canyon plateaus, e.g. large,medium")
    ap.add_argument("--canyon-apron", type=float, default=0.0, help="v15: regional apron at the escarpment foot, share of the plateau height (0 = v14)")
    ap.add_argument("--hole-max-margin-km2", type=float, default=1000.0, help="v15: enclosed margin valleys up to this size join the enclosed holes (1000 = v14)")
    ap.add_argument("--lc-sigma-km", type=float, default=LC_SIGMA_KM, help="v13: R95 lone-cluster membership scale (km; v11 25)")
    ap.add_argument("--lc-k", type=float, default=1.5, help="v13: R95 lone-cluster upland erodibility (v11 1.5)")
    ap.add_argument("--regions", default=None, help="v16: bound rough-country regions (R100-2, R101-1), a bindings JSON (none = v15)")
    ap.add_argument("--regions-ledger", default=None, help="v16: the locator ledger the bindings name (default rf1/rough_country_locator_20260926_v1)")
    ap.add_argument("--region-env-sigma-km", type=float, default=0.0, help="v16: a regional summit level over each region (km; 0 = the local lone-and-hill envelope)")
    ap.add_argument("--island-contract", default=None, help="v18 (R100-3 / R101-3, ADQ-111 a): the island inventory JSON (c1_island_inventory_v2); every eligible island takes the plateau contract (none = v17)")
    ap.add_argument("--island-contract-lake-islands", action="store_true", help="v18: the lake islands (ring > 50%% lake) take the contract too (default: v17 treatment)")
    ap.add_argument("--island-contract-keep-fjord", action="store_true", help="v18: keep the R94 fjord-region cells (type 1) of a contract island (default: the contract takes them, as v17's island loop)")
    ap.add_argument("--island-contract-plain-share", type=float, default=0.0, help="v20: a seeded share of the contract bodies keeps v17's island recipe (the author 2026-09-27: leave 20-25%% lower detail, lower relief; 0 = v19)")
    ap.add_argument("--island-contract-region-taper", action="store_true", help="v20: the contract core keeps the coast offset from a bound region and its membership falls to the region over it (off = v19)")
    ap.add_argument("--island-contract-plain-pin", default=None, help="v22 (R108-4): the kept-plain set fixed to a candidate's: a Stage C report (<slug>_uplift_table.json) or {slug: [rows]} / {bodies: [rows]} / [rows] with body + gazetteer_id (+ px); needs --island-contract-plain-share > 0 (off = v21)")
    ap.add_argument("--support-taper", type=float, default=0.0, help="v23 (R121-1/R121-3, tier-2): a bounded SDF taper (km) on the canyon-outline/caprock support and the plateau/rough (island-contract core) support edges, capped at 40%% of the plateau's own local half-width (the R121-3 plateau-core guard); never past protect/water/another upland (0 = off, v22 bit-exact)")
    ap.add_argument("--family-warp", default=None, help="v23 (D40/F107): warp the family label LOOKUP (the district block-grid fallback, dfam) by a smooth seeded displacement field before the per-family parameters are assigned, so its raster-locked boundary becomes organic; 'AMP_KM[,WAVELENGTH_KM]' (default 25,120; off = v22 bit-exact)")
    ap.add_argument("--family-blend-km", type=float, default=0.0, help="v23 (D40/F107): gaussian-blend (km) the per-cell acc_crit_km2/d_mult/k_mult/z_start fields across family boundaries, off every drawn stamp/protect cell and every designed upland (asserted bit-exact there); 0 = off, v22 bit-exact")
    ap.add_argument("--stamp-base-rise", nargs="?", const="", default=None, help="v25 (R135-1/D47 'option 3', builder_D47V25): every stamp cell (rng_c|lone_c) within radius km of a non-stamp non-water upl_type!=0 cell inherits that neighbour's base-rise (EDT nearest + gaussian smooth), added to zs AND ceiling/lone_target by the SAME applied delta (relief/prominence kept exactly); the ONLY cap is the planetary limit 8,424 m -- R22/range-type/island-contract caps NOT reintroduced; optional SET 'radius=10;smooth=5;margin=100' (margin now a near-cap reporting threshold only; off = v24 = v23 bit-exact)")
    ap.add_argument("--source-support", action="append", default=[], help="Optional registered native window support pack; repeat for disjoint windows, requires downstream carry")
    ap.add_argument("--verified-native-source", default=None, help="Exact verified native Stage C source contract; opt-in import, no regeneration")
    ap.add_argument("--verified-native-window", default=None, help="review-only verified GROUP:TILE window; requires source and base field")
    ap.add_argument("--verified-native-windows", action="append", default=[], help="repeat GROUP:TILE for one shared review-only field; at least two disjoint tiles")
    ap.add_argument("--verified-native-crop", nargs=4, type=int, metavar=("Y", "X", "H", "W"), default=None, help="one review crop completely covered by selected verified tiles")
    ap.add_argument("--base-field", default=None, help="previous full Stage C field for review-window context")
    ap.add_argument("--base-field-sha256", default=None, help="exact base NPZ digest for review-window context")
    ap.add_argument("--max-window-output-bytes", type=int, default=None, help="required output cap for a review-window field")
    ap.add_argument("--stamp-bed-completion", default=None,
                    help="hash-bound pre-erosion missing-bed lift; full native derivative only")
    a = ap.parse_args()
    if a.stamp_bed_completion and (not a.verified_native_source or
                                  a.verified_native_window or a.verified_native_windows):
        raise SystemExit("REFUSED: bed completion requires full verified native import")
    if a.verified_native_crop is not None and not a.verified_native_windows:
        raise SystemExit("REFUSED v34: crop requires multiple verified tiles")
    if a.verified_native_window is not None and a.verified_native_windows:
        raise SystemExit("REFUSED v33: choose single or multi review windows")
    has_window = a.verified_native_window is not None or bool(a.verified_native_windows)
    if has_window and a.verified_native_source is None:
        raise SystemExit("REFUSED v33: review windows need verified native source")
    if not has_window and (a.base_field or a.base_field_sha256 or a.max_window_output_bytes is not None):
        raise SystemExit("REFUSED v33: review-window flags without selected window")
    if a.verified_native_source is not None:
        # This selected source already contains the approved Stage C fields.
        # Reject every producer-tuning flag instead of silently ignoring it.
        allowed_native = {"--slug", "--part", "--out", "--verified-native-source",
                          "--verified-native-window", "--verified-native-windows", "--verified-native-crop", "--base-field", "--base-field-sha256",
                          "--max-window-output-bytes", "--stamp-bed-completion"}
        unexpected_native = [value for value in sys.argv[1:]
                             if value.startswith("--") and value not in allowed_native]
        if unexpected_native:
            raise SystemExit(f"REFUSED v27: source import cannot ignore producer flags: {unexpected_native}")
        root = PROJECT.resolve()
        profile = Path(a.verified_native_source).resolve()
        if not profile.is_relative_to(root) or not profile.is_file():
            raise SystemExit("REFUSED v27: source profile outside project or missing")
        cfg = json.loads(profile.read_text(encoding="utf-8"))
        if (cfg.get("schema") != "verified-native-stage-c-source-contract-v1"
                or cfg.get("sheet") != a.slug
                or cfg.get("claims", {}).get("approved_source_retained") is not True
                or cfg.get("claims", {}).get("terrain_complete") is not False):
            raise SystemExit("REFUSED v27: verified native source contract")
        def checked(ref):
            path = (root / ref["path"]).resolve()
            if not path.is_relative_to(root) or not path.is_file():
                raise SystemExit("REFUSED v27: source input outside project or missing")
            if NATIVE_SOURCE._identity(path) != ref["sha256"]:
                raise SystemExit("REFUSED v27: source input identity changed")
            return path
        for ref in (cfg["adapter"], cfg["assembler"]):
            checked(ref)
        if checked(cfg["assembler"]) != Path(NATIVE_SOURCE.__file__).resolve():
            raise SystemExit("REFUSED v27: active source assembler differs from contract")
        part_file = checked(cfg["legacy_inputs"]["partition"])
        ref_file = checked(cfg["legacy_inputs"]["reference"])
        if Path(a.part).resolve() != part_file.parent:
            raise SystemExit("REFUSED v27: partition directory differs from verified source")
        rollout = checked(cfg["rollout"])
        reader = NATIVE_SOURCE.VerifiedNativeSource(root, rollout, cfg["rollout"]["sha256"])
        out = Path(a.out).resolve()
        if not out.is_relative_to(root):
            raise SystemExit("REFUSED v28: native output outside project")
        if a.verified_native_windows:
            if (len(a.verified_native_windows) < 2 or not a.base_field
                    or not a.base_field_sha256
                    or a.max_window_output_bytes is None or a.max_window_output_bytes <= 0):
                raise SystemExit("REFUSED v33: multi-window field needs >=2 tiles, pinned base and output limit")
            base_dir = Path(a.base_field).resolve()
            base_npz = base_dir / f"{a.slug}_uplift_field.npz"
            base_table = base_dir / f"{a.slug}_uplift_table.json"
            if (not base_dir.is_relative_to(root) or not base_npz.is_file()
                    or not base_table.is_file()
                    or NATIVE_SOURCE._identity(base_npz) != a.base_field_sha256):
                raise SystemExit("REFUSED v33: base Stage C field identity")
            baseline = json.loads(base_table.read_text(encoding="utf-8"))
            if (baseline.get("inputs", {}).get("partition") != part_file.parent.name
                    or baseline.get("review_only_source_window")
                    or baseline.get("verified_native_window")
                    or baseline.get("verified_native_windows")):
                raise SystemExit("REFUSED v33: invalid multi-window base table")
            selections = []
            for selected in a.verified_native_windows:
                try:
                    group_text, tile_id = selected.split(":", 1)
                    group_number = int(group_text)
                    if group_number < 0 or not tile_id:
                        raise ValueError("invalid group or tile")
                except ValueError as exc:
                    raise SystemExit("REFUSED v33: expected GROUP:TILE") from exc
                selections.append((group_number, tile_id))
            crop_record = None
            if a.verified_native_crop is not None:
                cy, cx, ch, cw = a.verified_native_crop
                shape_y, shape_x = map(int, cfg["native_shape_yx"])
                if (cy < 0 or cx < 0 or ch <= 0 or cw <= 0
                        or cy + ch > shape_y or cx + cw > shape_x):
                    raise SystemExit("REFUSED v34: crop outside native sheet")
                coverage = np.zeros((ch, cw), dtype=np.bool_)
                source_tiles = []
                for group_number, tile_id in selections:
                    _, box = reader.read(group_number, tile_id, [cfg["native_roles"]["class"]])
                    y0, y1, x0, x1 = box
                    iy0, iy1 = max(cy, y0), min(cy + ch, y1)
                    ix0, ix1 = max(cx, x0), min(cx + cw, x1)
                    if iy0 >= iy1 or ix0 >= ix1:
                        raise SystemExit("REFUSED v34: selected tile misses crop")
                    sub = coverage[iy0 - cy:iy1 - cy, ix0 - cx:ix1 - cx]
                    if np.any(sub):
                        raise SystemExit("REFUSED v34: overlapping crop ownership")
                    sub[:] = True
                    source_tiles.append(dict(group_number=group_number,
                                             tile_id=tile_id, native_bbox=list(box)))
                if not np.all(coverage):
                    raise SystemExit("REFUSED v34: unverified gap inside crop")
                crop_record = dict(window_yxhw=[cy, cx, ch, cw],
                                   source_tiles=source_tiles,
                                   valid_only_for_exact_window=True)
            work_windows = out.parent / f"_work_{out.name}_verified_windows"
            with np.load(part_file, allow_pickle=False) as partition:
                legacy_reference = np.load(ref_file, mmap_mode="r")
                multi_import = MULTI_WINDOW_SOURCE.assemble_verified_native_windows_field(
                    reader, cfg, partition, legacy_reference, base_npz, work_windows,
                    out / f"{a.slug}_uplift_field.npz", selections,
                    a.max_window_output_bytes)
            report = dict(producer=Path(__file__).name, slug=a.slug,
                          generation=out.name, date=str(date.today()),
                          inputs=dict(partition=part_file.parent.name,
                                      verified_native_profile=str(profile.relative_to(root)),
                                      verified_native_profile_sha256=NATIVE_SOURCE._identity(profile),
                                      base_field=str(base_npz.relative_to(root)),
                                      base_field_sha256=a.base_field_sha256),
                          verified_native_windows=multi_import["windows"],
                          verified_native_windows_summary={key: multi_import[key] for key in
                              ("schema", "field_sha256", "field_bytes", "seconds",
                               "source_pre_fit", "terrain_complete", "valid_only_for_registered_windows")},
                          source_pre_fit=True, review_only=True,
                          grown_raw_overlaid=False, whole_fits_complete=False,
                          terrain_complete=False)
            if crop_record is not None:
                crop_record["field_sha256"] = multi_import["field_sha256"]
                report["verified_native_composite_window"] = crop_record
            temporary = out / f"{a.slug}_uplift_table.json.tmp"
            with temporary.open("w", encoding="utf-8") as stream:
                json.dump(report, stream, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, out / f"{a.slug}_uplift_table.json")
            print("v33 verified native review windows:",
                  [(entry["group_number"], entry["tile_id"], entry["window_yxhw"])
                   for entry in multi_import["windows"]],
                  "field_bytes", multi_import["field_bytes"], flush=True)
            return
        if a.verified_native_window is not None:
            if (not a.base_field or not a.base_field_sha256
                    or a.max_window_output_bytes is None or a.max_window_output_bytes <= 0):
                raise SystemExit("REFUSED v30: window needs pinned base field and output limit")
            base_dir = Path(a.base_field).resolve()
            base_npz = base_dir / f"{a.slug}_uplift_field.npz"
            base_table = base_dir / f"{a.slug}_uplift_table.json"
            if (not base_dir.is_relative_to(root) or not base_npz.is_file()
                    or not base_table.is_file()
                    or NATIVE_SOURCE._identity(base_npz) != a.base_field_sha256):
                raise SystemExit("REFUSED v30: base Stage C field identity")
            baseline = json.loads(base_table.read_text(encoding="utf-8"))
            if (baseline.get("inputs", {}).get("partition") != part_file.parent.name
                    or baseline.get("review_only_source_window")
                    or baseline.get("verified_native_window")):
                raise SystemExit("REFUSED v30: invalid review-window base table")
            try:
                group_text, tile_id = a.verified_native_window.split(":", 1)
                group_number = int(group_text)
                if not tile_id:
                    raise ValueError("empty tile ID")
            except ValueError as exc:
                raise SystemExit("REFUSED v30: expected GROUP:TILE") from exc
            work_window = out.parent / f"_work_{out.name}_verified_window"
            with np.load(part_file, allow_pickle=False) as partition:
                legacy_reference = np.load(ref_file, mmap_mode="r")
                window_import = WINDOW_SOURCE.assemble_verified_native_window_field(
                    reader, cfg, partition, legacy_reference, base_npz, work_window,
                    out / f"{a.slug}_uplift_field.npz", group_number, tile_id,
                    a.max_window_output_bytes)
            report = dict(producer=Path(__file__).name, slug=a.slug,
                          generation=out.name, date=str(date.today()),
                          inputs=dict(partition=part_file.parent.name,
                                      verified_native_profile=str(profile.relative_to(root)),
                                      verified_native_profile_sha256=NATIVE_SOURCE._identity(profile),
                                      base_field=str(base_npz.relative_to(root)),
                                      base_field_sha256=a.base_field_sha256),
                          verified_native_window=window_import,
                          source_pre_fit=True, review_only=True,
                          grown_raw_overlaid=False, whole_fits_complete=False,
                          terrain_complete=False)
            temporary = out / f"{a.slug}_uplift_table.json.tmp"
            with temporary.open("w", encoding="utf-8") as stream:
                json.dump(report, stream, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, out / f"{a.slug}_uplift_table.json")
            print("v30 verified native review window:",
                  {key: window_import[key] for key in
                   ("group_number", "tile_id", "window_yxhw", "field_bytes")},
                  flush=True)
            return
        completion = None
        assembler = NATIVE_SOURCE
        if a.stamp_bed_completion:
            import l3_source_support_v14 as assembler
            completion_path = Path(a.stamp_bed_completion).resolve()
            if not completion_path.is_relative_to(root):
                raise SystemExit("REFUSED: bed completion config outside project")
            completion = json.loads(completion_path.read_text(encoding="utf-8"))
            if (completion.get("schema") != "stamp-bed-completion-config-v1"
                    or completion.get("source_profile_sha256") != NATIVE_SOURCE._identity(profile)
                    or checked(completion["assembler"]) != Path(assembler.__file__).resolve()):
                raise SystemExit("REFUSED: bed completion source/producer binding")
            completion["project_root"] = str(root)
            completion["config_sha256"] = NATIVE_SOURCE._identity(completion_path)
        work = out.parent / f"_work_{out.name}_verified_native"
        retained_retry = NATIVE_SOURCE.prepare_verified_native_retry(
            root, work, out, f"{a.slug}_uplift_field.npz",
            f"{a.slug}_uplift_table.json", NATIVE_SOURCE._identity(profile),
            Path(__file__).name)
        with np.load(part_file, allow_pickle=False) as partition:
            legacy_reference = np.load(ref_file, mmap_mode="r")
            if completion is None:
                source_import = NATIVE_SOURCE.assemble_verified_native_field(
                    reader, cfg, partition, legacy_reference, work,
                    out / f"{a.slug}_uplift_field.npz")
            else:
                source_import = assembler.assemble_verified_native_field(
                    reader, cfg, partition, legacy_reference, work,
                    out / f"{a.slug}_uplift_field.npz", bed_completion=completion)
                source_import["effective_source_derivative"] = dict(
                    kind="missing-stamp-bed-lift-before-erosion",
                    raw_native_source_unchanged=True,
                    config_sha256=completion["config_sha256"],
                    receipt="stamp_bed_completion.json",
                    receipt_sha256=NATIVE_SOURCE._identity(out / "stamp_bed_completion.json"),
                    design_target_semantics="raw bank/source target retained; unfixed lone constraints use lifted ceiling/lone_target")
        report = dict(producer=Path(__file__).name, slug=a.slug, generation=out.name,
                      date=str(date.today()), inputs=dict(partition=part_file.parent.name,
                      verified_native_profile=str(profile.relative_to(root)),
                      verified_native_profile_sha256=NATIVE_SOURCE._identity(profile)),
                      retained_retry_archive=(str(retained_retry.relative_to(root)) if retained_retry else None),
                      verified_native_import=source_import,
                      source_pre_fit=True, grown_raw_overlaid=False,
                      whole_fits_complete=False, terrain_complete=False)
        temporary = out / f"{a.slug}_uplift_table.json.tmp"
        with temporary.open("w", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, out / f"{a.slug}_uplift_table.json")
        print("v27 verified native source imported:",
              {key: source_import[key] for key in ("tiles", "cells", "wet_cells", "island_cells", "seconds")}, flush=True)
        return
    if not a.ruled or not a.atlas:
        ap.error("--ruled and --atlas are required without --verified-native-source")
    if a.island_contract_plain_pin and not (a.island_contract and a.island_contract_plain_share > 0):
        raise SystemExit("REFUSED v22: --island-contract-plain-pin needs --island-contract and --island-contract-plain-share > 0")
    slug, part, out = a.slug, Path(a.part), Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    P = np.load(part / f"{slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    z_rec = np.load(part / f"{slug}_elev_feathered.npy").astype(np.float32)
    H, W = cls.shape
    dy, dx = SG.sheet_geom(slug).mean_step_km()
    px = 0.5 * (dy + dx)
    h13 = RF / {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(slug, "heights_v13_20260920_v3")
    z13 = np.load(h13 / f"{slug}_elev_v13.npy").astype(np.float32)
    aux = np.load(h13 / f"{slug}_elev_v13_aux.npz")
    v13rep = json.loads((h13 / f"{slug}_elev_v13.json").read_text(encoding="utf-8"))
    rdir = Path(a.ranges) if a.ranges else RF / "ranges_20260918_v3"
    owner = np.load(rdir / f"{slug}_ranges.npz")["owner"]
    extra = []
    for e_ in a.extra:
        extra += json.loads(Path(e_).read_text(encoding="utf-8"))["ranges"]
    ruled = {r["range_id"]: r for r in json.loads((Path(a.ruled) / "range_types_ruled.json").read_text(encoding="utf-8"))["ranges"]
             if r["sheet"] == slug}
    geo = {r["range_id"]: r for r in json.loads((Path(a.atlas) / "range_atlas.json").read_text(encoding="utf-8"))["sheets"][slug]["ranges"]}
    for r_ in extra:
        ruled[r_["range_id"]] = dict(range_id=r_["range_id"], atlas_id=f"{SHEET_TAG[slug]}-R{r_['range_id']:02d}", type=r_["type"],
                                     family_code=r_["family_code"], front_bearing_deg=r_["front_bearing_deg"], provisional=False)
        geo[r_["range_id"]] = dict(axis_bearing_deg=r_["axis_bearing_deg"])
    rng_c, lone_c, hill_c = cls == 4, cls == 5, cls == 6
    mtn_all = rng_c | lone_c | hill_c
    protect = ((aux["protect"] & np.uint8(0xBF)) > 0) | np.isin(cls, (0, 1, 2, 3)) | (lake_id > 0)   # R91: margin bit (64) released
    outlets = np.isin(cls, (0, 1, 2)); outlets[0, :] = outlets[-1, :] = outlets[:, 0] = outlets[:, -1] = True
    outlets &= ~(protect & ~np.isin(cls, (0, 1, 2)))
    # ---- families: ruled per range; lones/hills from the nearest range (district fallback beyond LONE_REACH_KM)
    fam_rng = np.zeros((H, W), np.uint8)
    for rid, r in ruled.items():
        fam_rng[(owner == rid) & rng_c] = r["family_code"]
    have = fam_rng > 0
    d_r, (iy, ix) = ndimage.distance_transform_edt(~have, sampling=(dy, dx), return_indices=True)
    fam_near = fam_rng[iy, ix]
    rid_near = np.where(have, owner, 0)[iy, ix]
    del iy, ix
    dl = DL.load_districts(slug, purpose="terrain")
    dblk = dl["district"].astype(np.uint8)
    dfam = blocks_to_px(dblk, H, W)
    fw_rep = None; dfam_bg = dfam   # v23 (D40/F107): dfam_bg is dfam unless --family-warp (off = v22 bit-exact)
    if a.family_warp:
        fw_amp, fw_wl = _parse_family_warp(a.family_warp)
        fw_dy_, fw_dx_ = _family_warp_field(H, W, dy, dx, fw_amp, fw_wl, slug)
        fw_yy, fw_xx = np.mgrid[0:H, 0:W]
        fw_sy = np.clip(np.rint(fw_yy + fw_dy_ / dy), 0, H - 1).astype(np.intp)
        fw_sx = np.clip(np.rint(fw_xx + fw_dx_ / dx), 0, W - 1).astype(np.intp)
        dfam_bg = dfam[fw_sy, fw_sx]
        fw_rep = dict(amp_km=fw_amp, wl_km=fw_wl, changed_px=int((dfam_bg != dfam).sum()),
                      changed_share=round(float((dfam_bg != dfam).mean()), 4))
        print("v23 family-warp (D40/F107):", fw_rep, flush=True)
        del fw_yy, fw_xx, fw_sy, fw_sx, fw_dy_, fw_dx_
    fallback = np.where(np.isin(dfam, MOUNTAIN_FAMILY_CODES), dfam, 1).astype(np.uint8)
    family = np.where(rng_c, fam_rng, np.where(mtn_all & (d_r <= LONE_REACH_KM), fam_near, np.where(mtn_all, fallback, dfam_bg))).astype(np.uint8)
    family[rng_c & (fam_rng == 0)] = fallback[rng_c & (fam_rng == 0)]          # circled ranges without a ruled row
    glacial = blocks_to_px(dl["glacial"].astype(np.uint8), H, W).astype(bool)
    fjord_int = np.zeros((H, W), np.float32)
    if a.fjord_zone:
        fz = np.load(a.fjord_zone); q_ = int(fz["q"])
        zq = np.kron(fz["zone"].astype(np.uint8), np.ones((q_, q_), np.uint8))[:H, :W].astype(bool)
        iq = np.kron(fz["intensity"].astype(np.float32), np.ones((q_, q_), np.float32))[:H, :W]
        zq = np.pad(zq, ((0, H - zq.shape[0]), (0, W - zq.shape[1]))); iq = np.pad(iq, ((0, H - iq.shape[0]), (0, W - iq.shape[1])))
        family[(lone_c | hill_c) & zq] = 8
        fjord_int = np.where(zq, iq, 0).astype(np.float32)
    # ---- v6 (window tests 6-7): ENCLOSED HOLES found first -- the range dome must not treat brush gaps as range edges
    HOLE_MAX_KM2 = 1000.0
    mstage = np.isin(cls, (4, 5, 6))
    hc = np.isin(cls, (11, 12)) & ~protect & (lake_id == 0)
    labh, nh = ndimage.label(hc, np.ones((3, 3), bool))
    bad = ~(mstage | hc | (protect & ~np.isin(cls, (0, 1, 2)))) | np.isin(cls, (0, 1, 2)) | (lake_id > 0)
    touch_ids = np.unique(labh[ndimage.binary_dilation(bad, np.ones((3, 3), bool)) & hc])
    cell_km2 = float(dy * dx)
    sizes_h = np.bincount(labh.ravel(), minlength=nh + 1)[1:] * cell_km2
    frac11_ = np.asarray(ndimage.mean((cls == 11).astype(np.float32), labh, np.arange(1, nh + 1))) if nh else np.zeros(0)   # v15
    ok_size_ = (sizes_h <= HOLE_MAX_KM2) | ((sizes_h <= a.hole_max_margin_km2) & (frac11_ >= 0.9))
    enc_ids = np.setdiff1d(np.arange(1, nh + 1)[ok_size_], touch_ids)
    hole_enc = np.isin(labh, enc_ids) & (labh > 0)
    del labh, bad
    z13c = ndimage.grey_closing(z13, size=(9, 9))     # brush-gap dips of the v13 range heights filled for the dome prior
    # ---- uplift shapes per range (with fronts), lones, hills
    u = np.zeros((H, W), np.float32); k = np.ones((H, W), np.float32)
    acc = np.zeros((H, W), np.float32); dm = np.ones((H, W), np.float32)
    table = []
    for rid in sorted(set(np.unique(owner[rng_c]).tolist()) - {0}):
        m = (owner == rid) & rng_c
        if m.sum() < 20:
            continue
        code = int(np.bincount(family[m]).argmax())
        ys, xs, p, q, lo = comp_norm_filled(z13c, m, hole_enc)   # v6
        rr = ruled.get(rid, {}); front = rr.get("front_bearing_deg")
        if front is not None:
            b = np.radians(front); fy, fx = -np.cos(b), np.sin(b)
            proj = ys * fy + xs * fx
            t = (proj - proj.min()) / max(proj.max() - proj.min(), 1.0)
        else:
            t = None
        if code in (1, 8, 9):
            s = 0.15 + 0.85 * p ** 1.5
            if code == 9:
                s = 0.5 * s
            if t is not None:
                s = 0.5 * s + 0.5 * asym_peak(t, 0.6, 0.35, 0.2) * smoothstep(q / 0.08)
        elif code == 10:
            s = ((0.6 + 0.4 * np.exp(-((t - 0.8) / 0.12) ** 2)) if t is not None
                 else (0.6 + 0.4 * np.exp(-((q - 0.2) / 0.12) ** 2))) * smoothstep(q / 0.08)
        elif code == 11:
            s = (asym_peak(t, 0.65, 0.35, 0.18) * smoothstep(q / 0.08)) if t is not None else q ** 1.2
        elif code == 4:
            s = (asym_peak(t, 0.85, 0.5, 0.1) * smoothstep(q / 0.08)) if t is not None else 0.15 + 0.85 * p
        elif code == 3:
            s = 0.4 + 0.6 * p ** 0.7
        elif code == 17:
            s = 0.3 + 0.7 * p ** 1.2
        elif code == 18:
            s = 0.1 + 0.9 * p
        elif code == 5:
            s = np.minimum(p, 0.7) / 0.7
        else:
            s = 0.15 + 0.85 * p
        u[ys, xs] = s
        cv = CARVE.get(code, CARVE[1])
        acc[ys, xs] = cv[0]; dm[ys, xs] = cv[1]; k[ys, xs] = cv[5]
        if code == 5:
            k[ys, xs] = np.where(p > 0.7, 0.5, np.where(p > 0.3, 2.0, 1.0))
        # per-range seeded anisotropic erodibility (different seed AND direction per range)
        if cv[2] > 0:
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            axis = float(geo.get(rid, {}).get("axis_bearing_deg", 0.0))
            bear = {"across": axis + 90.0, "along": axis}.get(cv[4], axis)
            nz = aniso_noise((y1 - y0, x1 - x0), bear, NOISE_WL_KM / px, cv[3] if cv[4] != "none" else 1.0,
                             SS.rng(SEED, slug, "uplift_field_v2", "carve", int(rid)))
            k[ys, xs] *= (1.0 + cv[2] * np.clip(nz[ys - y0, xs - x0], -2, 2)).astype(np.float32)
        table.append(dict(range_id=int(rid), atlas_id=rr.get("atlas_id"), family=FAMILY_NAME.get(code, str(code)), code=code,
                          front_bearing_deg=front, provisional=rr.get("provisional"), px=int(m.sum()),
                          acc_crit_km2=cv[0], d_mult=cv[1], k_noise_amp=cv[2], valley_dir=cv[4],
                          seed=SS.feature_seed(SEED, slug, "uplift_field_v2", "carve", int(rid))))
    lab_l, n_l = ndimage.label(lone_c, np.ones((3, 3), bool))
    if n_l:
        lo_l = ndimage.minimum(z13, lab_l, np.arange(n_l + 1)); hi_l = ndimage.maximum(z13, lab_l, np.arange(n_l + 1))
        pl = np.clip((z13[lone_c] - lo_l[lab_l[lone_c]]) / np.maximum(hi_l[lab_l[lone_c]] - lo_l[lab_l[lone_c]], 1.0), 0, 1)
        u[lone_c] = 0.15 + 0.85 * pl ** 1.5
        acc[lone_c] = np.array([CARVE.get(int(c), CARVE[1])[0] for c in range(256)], np.float32)[family[lone_c]]   # v6: family area (no combing)
        dm[lone_c] = np.array([CARVE.get(int(c), CARVE[1])[1] for c in range(256)], np.float32)[family[lone_c]]
    lab_h, n_h = ndimage.label(hill_c, np.ones((3, 3), bool))
    if n_h:
        lo_h = ndimage.minimum(z13, lab_h, np.arange(n_h + 1)); hi_h = ndimage.maximum(z13, lab_h, np.arange(n_h + 1))
        ph = np.clip((z13[hill_c] - lo_h[lab_h[hill_c]]) / np.maximum(hi_h[lab_h[hill_c]] - lo_h[lab_h[hill_c]], 1.0), 0, 1)
        u[hill_c] = 0.3 * (0.15 + 0.85 * ph)
        acc[hill_c] = HILL_ACC; dm[hill_c] = HILL_D; k[hill_c] = HILL_K
    # sheet-scale fabric (v1) on alpine / fjord / himalayan / andean
    st = np.load(RF / f"opstruct_20260920_v1/{slug}_struct.npz", allow_pickle=True)
    fab = NZ.value_noise((H, W), 12.0 / px, slug, "uplift_field_v2", "fabric", octaves=3).astype(np.float32)
    fab = (fab - fab.mean()) / max(float(fab.std()), 1e-9)
    coh = np.clip(blocks_to_px(st["coherence"].astype(np.float32), H, W), 0, 1)
    fm = mtn_all & np.isin(family, (1, 8, 10, 11))
    u[fm] *= (1.0 + 0.12 * np.clip(fab[fm], -2, 2) * (0.5 + 0.5 * coh[fm]))
    u = np.clip(u, 0, None); u[protect] = 0.0; k[protect] = 1.0; acc[protect] = 0.0; dm[protect] = 1.0
    # low start and ceilings (v1)
    zs = z_rec.copy()
    noise5 = 5.0 * NZ.value_noise((H, W), 3.0, slug, "uplift_field_v2", "seed", octaves=2).astype(np.float32)
    for mask in (rng_c, lone_c, hill_c):
        lab, n = ndimage.label(mask, np.ones((3, 3), bool))
        if not n:
            continue
        lo = ndimage.minimum(z13, lab, np.arange(n + 1))
        mm = mask & ~protect
        base = lo[lab[mm]].astype(np.float32)
        zs[mm] = base + 0.12 * (z13[mm] - base) + noise5[mm]
    ceiling = np.full((H, W), np.inf, np.float32)
    for rid_s, e in v13rep.get("envelopes", {}).items():
        ceiling[(owner == int(rid_s)) & rng_c] = np.float32(e)
    for r_ in extra:
        ceiling[(owner == r_["range_id"]) & rng_c] = np.float32(r_["envelope_m"])
    # polar flattening on the range ceilings (as v13 applied it to every height)
    if slug == "polnaria":
        taper = np.float32(0.80)
        ceiling[rng_c] *= taper
    else:
        yy_, xx_ = np.nonzero(rng_c)
        la_, _ = SG.sheet_geom(slug).latlon(yy_.astype(np.float64), xx_.astype(np.float64))
        tp_ = (1.0 - 0.15 * np.clip((la_ - 55.0) / (84.9 - 55.0), 0, 1) - 0.15 * np.clip((-la_ - 60.0) / (75.0 - 60.0), 0, 1))
        ceiling[yy_, xx_] = (ceiling[yy_, xx_] * tp_).astype(np.float32)
    if n_l:
        top = ndimage.maximum(z_rec, lab_l, np.arange(n_l + 1)).astype(np.float32)
        ceiling[lone_c] = top[lab_l[lone_c]]
    ceiling[hill_c] = z_rec[hill_c] + 100.0
    unowned = rng_c & ~np.isfinite(ceiling); ceiling[unowned] = z_rec[unowned]
    # v6: no land start below min(record, 0.5 m) (the v13 base of coastal stamps can sit below sea level after the Stage G feather)
    land_ = ~np.isin(cls, (0, 1, 2)) & (lake_id == 0) & ~protect
    zs = np.where(land_ & (zs < np.minimum(z_rec, 0.5)), np.minimum(z_rec, 0.5), zs).astype(np.float32)
    # ---- R91: circle margins (class 11) = foothills / hinterland from the nearest range + the district.
    # ENCLOSED HOLES (window test 6): small land holes (margin or plain classes, <= HOLE_MAX_KM2) whose ring touches only
    # mountain-stage ground (range/lone/hill) or protected land are brush spacing inside a range ("open ground inside the
    # circles", R91): they continue the range -- 0.85 x its smoothed uplift and erodibility, its carving and ceiling -- and
    # join the Stage D domain (field lem_extra). Held at plain height they became square pits that drainage converged on.
    marg = ((cls == 11) & ~protect) | hole_enc
    lem_extra = hole_enc & (cls == 12)
    n_hint = 0; n_enc = int(hole_enc.sum())
    if marg.any() and rng_c.any():
        d_m, (jy, jx) = ndimage.distance_transform_edt(~rng_c, sampling=(dy, dx), return_indices=True)
        my, mx = np.nonzero(marg)
        ny, nx = jy[my, mx], jx[my, mx]; dd = d_m[my, mx].astype(np.float64)
        del jy, jx, d_m
        n_own = owner[ny, nx]; n_fam = family[ny, nx]; n_ceil = ceiling[ny, nx].astype(np.float64)
        enc = hole_enc[my, mx]
        back = np.zeros(my.shape, bool)
        own_r = np.where(rng_c, owner, 0)
        for rid in np.unique(n_own):
            rr = ruled.get(int(rid), {})
            if rr.get("family_code") != 10 or rr.get("front_bearing_deg") is None:
                continue
            cy_, cx_ = ndimage.center_of_mass(own_r == rid)
            b_ = np.radians(rr["front_bearing_deg"]); fy_, fx_ = -np.cos(b_), np.sin(b_)
            sel = n_own == rid
            back[sel] = ((my[sel] - cy_) * fy_ + (mx[sel] - cx_) * fx_) < 0
        dmf = dfam_bg[my, mx]   # v23 (D40): the (possibly warped) background family, so the hint switch de-locks too
        hint = (back | (dmf == 5)) & ~enc
        base_m = z_rec[my, mx].astype(np.float64)
        uu = np.where(hint, 0.5 * (1.0 - smoothstep(dd / 150.0)), 0.3 * np.exp(-dd / 25.0))
        uu = np.where(dmf == 13, 0.5 * uu, uu)
        nzm = NZ.value_noise((H, W), 12.0 / px, slug, 'uplift_field_v7', 'margin', octaves=3).astype(np.float32)
        nzm = (nzm - nzm.mean()) / max(float(nzm.std()), 1e-9)
        nm_ = np.clip(nzm[my, mx], -2, 2)
        del nzm
        nz6 = NZ.value_noise((H, W), 6.0 / px, slug, 'uplift_field_v7', 'margin_start', octaves=2).astype(np.float32)
        nz6 = (nz6 - nz6.mean()) / max(float(nz6.std()), 1e-9)
        uu = uu * np.where(hint, 1.0 + 0.30 * nm_, 1.0 + 0.50 * nm_)   # v7: break the planar ramps
        uu = np.clip(uu, 0.0, None)
        u[my, mx] = uu.astype(np.float32)
        k[my, mx] = np.where(hint, 0.5, 2.0); acc[my, mx] = np.where(hint, 16.0, 12.0); dm[my, mx] = np.where(hint, 1.0, 1.3)
        frac = np.where(hint, 0.6, 0.35)
        cap = np.where(np.isfinite(n_ceil), base_m + frac * (n_ceil - base_m), base_m + 300.0)
        ceiling[my, mx] = np.maximum(cap, base_m + 50.0).astype(np.float32)
        zs[my, mx] = (base_m + noise5[my, mx] + 15.0 * np.clip(nz6[my, mx], -2, 2)).astype(np.float32)   # v7: start roughness
        family[my, mx] = n_fam
        n_hint = int(hint.sum())
        if enc.any():
            rw = rng_c.astype(np.float32)
            den = ndimage.gaussian_filter(rw, 4.0)
            u_s = ndimage.gaussian_filter(np.where(rng_c, u, 0.0).astype(np.float32), 4.0) / np.maximum(den, 1e-6)
            k_s = ndimage.gaussian_filter(np.where(rng_c, k, 0.0).astype(np.float32), 4.0) / np.maximum(den, 1e-6)
            ey, ex = my[enc], mx[enc]; ry, rx = ny[enc], nx[enc]
            u[ey, ex] = (0.85 * np.where(den[ey, ex] > 1e-3, u_s[ey, ex], u[ry, rx])).astype(np.float32)
            k[ey, ex] = np.where(den[ey, ex] > 1e-3, k_s[ey, ex], k[ry, rx]).astype(np.float32)
            acc[ey, ex] = acc[ry, rx]; dm[ey, ex] = dm[ry, rx]
            ceiling[ey, ex] = np.where(np.isfinite(n_ceil[enc]), n_ceil[enc], ceiling[ey, ex]).astype(np.float32)
            del u_s, k_s, den, rw
            # the v13 range heights dip ~20 px around each brush gap, so the dome prior makes a FUNNEL whose smooth
            # floor D8 draws as straight radiating lines (window test 8). Fill the dip: a 49-px closing of the uplift
            # over range + holes, faded out over FUNNEL_PX from the holes, only ever raising; the hole itself 0.85x.
            FUNNEL_PX, FILL_SIGMA_PX = 24, 10.0   # v8: rounded fill (R93-1)
            dh = ndimage.distance_transform_edt(~hole_enc)
            zone = (dh <= FUNNEL_PX) & (rng_c | hole_enc)
            outer = rng_c & (dh > FUNNEL_PX)
            num = ndimage.gaussian_filter(np.where(outer, u, 0.0).astype(np.float32), FILL_SIGMA_PX)
            den = ndimage.gaussian_filter(outer.astype(np.float32), FILL_SIGMA_PX)
            ui = np.where(den > 1e-3, num / np.maximum(den, 1e-6), u).astype(np.float32)
            tgt = np.where(hole_enc, 0.85 * ui, ui)
            wz = smoothstep(1.0 - dh / FUNNEL_PX)
            u[zone] = (u[zone] + wz[zone] * np.maximum(tgt[zone] - u[zone], 0.0)).astype(np.float32)
            del dh, num, den, ui, tgt, wz, zone, outer
    margin_rep = dict(margin_px=int(((cls == 11) & ~protect).sum()), enclosed_hole_px=n_enc, enclosed_plain_px=int(lem_extra.sum()),
                      enclosed_holes=int(len(enc_ids)), hole_max_km2=HOLE_MAX_KM2, hinterland_px=n_hint,
                      foothill_px=int(marg.sum()) - n_hint - n_enc)
    print("R91 margins:", margin_rep)
    # ---- v9 UPLAND REGIONS (R94 fjord coasts, R95 lone clusters, R98 islands) ------------------------------------
    # Upland cells join the Stage D domain (lem_extra) with their own uplift/carving; the driver (v10) fits each group to
    # its target (fjord / lone-cluster: the MEAN; islands: the PEAK) and brings the high points under upl_peak with a
    # soft knee. Lones keep one summit at lone_target (the record summit, raised to the local fjord height in fjord
    # regions, R94).
    upl_type = np.zeros((H, W), np.uint8); upl_group = np.zeros((H, W), np.int32)
    upl_mean = np.zeros((H, W), np.float32); upl_peak = np.zeros((H, W), np.float32)
    lone_target = np.where(lone_c, ceiling, 0.0).astype(np.float32)
    water_ = np.isin(cls, (0, 1, 2)) | (lake_id > 0)
    land_ = ~water_
    free_ = land_ & ~protect & ~rng_c & ~lone_c
    upl_rep = dict()
    # v21: the sheet geometry through the adapter: the ten sheets' per-ROW step lengths at the centre column exactly as v20
    # computed them (the same operations; kept (H, 1) for broadcasting), Polnaria's per CELL on its azeq frame ((H, W))
    nt9 = SGEO21.sheet_geom(slug, H, W)
    g_r9 = nt9.geom_rows(np.arange(H, dtype=np.float64), W / 2.0, np.arange(W, dtype=np.float64))
    gyy9 = np.hypot(np.asarray(g_r9["gyy"], np.float64), np.asarray(g_r9["gxy"], np.float64))
    gxx9 = np.hypot(np.asarray(g_r9["gyx"], np.float64), np.asarray(g_r9["gxx"], np.float64))
    del g_r9
    _, (wy9, wx9) = ndimage.distance_transform_edt(~water_, return_indices=True)
    Yg9 = np.arange(H)[:, None]
    dwat = np.hypot((Yg9 - wy9) * gyy9, (np.arange(W)[None, :] - wx9) * gxx9).astype(np.float32)   # v21: gyy9 / gxx9 (H, 1) or (H, W)
    del wy9, wx9
    lone_top9 = ndimage.maximum(z_rec, lab_l, np.arange(n_l + 1)).astype(np.float32) if n_l else np.zeros(1, np.float32)
    ic17_skip = []   # v18: v17 island components left to the contract

    def unit_noise(scale_km, *keys, octaves=3):
        f_ = NZ.value_noise((H, W), max(2.0, scale_km / px), slug, "uplift_field_v9", *keys, octaves=octaves).astype(np.float32)
        return np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5)

    # (1) R94 fjord uplands: the ruled profile along each region's long axis, the Norway coastal ramp, the inland taper
    if a.fjord_regions:
        FR = np.load(Path(a.fjord_regions) / f"{slug}_fjord_regions.npz")
        reg9, tt9, ww9 = FR["region"], FR["t"].astype(np.float32), FR["w"].astype(np.float32)
        fj = (reg9 > 0) & free_ & np.isin(cls, (6, 8, 9, 11, 12))
        from scipy.interpolate import PchipInterpolator
        pm_ = PchipInterpolator([0.0, 1.0 / 3.0, 1.0], [FJ_MEAN[0], FJ_MEAN[1], FJ_MEAN[2]])
        pp_ = PchipInterpolator([0.0, 1.0 / 3.0, 1.0], [FJ_PEAK[0], FJ_PEAK[1], FJ_PEAK[2]])
        at9 = np.abs(tt9)
        Mv = pm_(at9).astype(np.float32); Pv = pp_(at9).astype(np.float32)
        cr = (np.interp(dwat, [0, 1, 3.5, 7.5, 15, 30], [30, 110, 427, 653, 914, 1165]) / 1165.0).astype(np.float32)
        n1 = unit_noise(25.0, "fjord")
        st_ = ndimage.gaussian_filter((lone_c | hill_c).astype(np.float32), 15.0 / px)
        st_ = st_ / max(float(st_.max()), 1e-6)
        u_f = ww9 * cr * (0.8 + 0.2 * n1) + 0.25 * ww9 * st_
        kn = unit_noise(20.0, "fjord_k")
        u[fj] = u_f[fj]; k[fj] = (CARVE[8][5] * (1.0 + 0.15 * kn))[fj]; acc[fj] = CARVE[8][0]; dm[fj] = CARVE[8][1]
        family[fj] = 8
        zs[fj] = (z_rec + noise5)[fj]
        band9 = np.clip(((tt9 + 1.0) / 2.0 * 32).astype(np.int32), 0, 31)
        upl_type[fj] = 1; upl_group[fj] = (reg9.astype(np.int32) * 64 + band9)[fj]
        upl_mean[fj] = (ww9 * Mv + (1.0 - ww9) * z_rec)[fj]
        upl_peak[fj] = np.maximum(ww9 * Pv + (1.0 - ww9) * (z_rec + 100.0), z_rec + 50.0)[fj]
        ceiling[fj] = upl_peak[fj]
        # lones inside fjord regions: one summit at max(record summit, the local fjord height) (R94: the drawn stamps are the heights)
        raised = 0
        if n_l:
            lf_ids = np.unique(lab_l[lone_c & (reg9 > 0)])
            pl_ = ndimage.maximum(ww9 * Pv, lab_l, lf_ids) if lf_ids.size else []
            for li, pv in zip(lf_ids, np.atleast_1d(pl_)):
                if li == 0:
                    continue
                tgt = max(float(lone_top9[li]), float(pv))
                if tgt > float(lone_top9[li]) + 1.0:
                    raised += 1
                mm = lab_l == li
                lone_target[mm] = tgt; ceiling[mm] = tgt
        upl_rep["fjord"] = dict(px=int(fj.sum()), regions=int(reg9.max()), lones_raised_to_fjord_height=raised,
                                profile=dict(mean_m=list(FJ_MEAN), peak_m=list(FJ_PEAK), at_abs_t=[0, 1 / 3, 1]))
        del Mv, Pv, cr, n1, st_, u_f, kn, at9
    # (2) R95 lone-cluster uplands: organic membership around lone groups (and lone-to-range bridges)
    if a.lone_uplands and n_l:
        d_lone = ndimage.distance_transform_edt(~lone_c) * px
        seed_m = lone_c | (rng_c & (d_lone <= LC_RANGE_KM))
        mem = ndimage.gaussian_filter(seed_m.astype(np.float32), a.lc_sigma_km / px)   # v13: --lc-sigma-km
        cand = (mem > LC_THR) & land_
        labc, nc = ndimage.label(cand, np.ones((3, 3), bool))
        if nc:
            pr = np.unique(np.stack([labc[lone_c], lab_l[lone_c]]), axis=1)
            pr = pr[:, pr[0] > 0]
            nl_c = np.bincount(pr[0], minlength=nc + 1)
            d_rng = ndimage.distance_transform_edt(~rng_c) * px if rng_c.any() else np.full((H, W), 1e9, np.float32)
            near_r = np.asarray(ndimage.minimum(d_rng, labc, np.arange(nc + 1))) <= LC_RANGE_KM
            ok_ids = np.nonzero((nl_c >= 2) | ((nl_c >= 1) & near_r))[0]
            ok_ids = ok_ids[ok_ids > 0]
            lc = np.isin(labc, ok_ids) & free_ & np.isin(cls, (6, 8, 9, 12)) & (upl_type == 0)
            # the local lone summit envelope (60 km reach, smoothed 20 km)
            topmap = np.where(lone_c, lone_top9[lab_l], 0.0).astype(np.float32)
            rpx = max(3, int(round(LC_REACH_KM / px)) | 1)
            env = ndimage.maximum_filter(topmap, size=rpx)
            envs = ndimage.gaussian_filter(env, 20.0 / px)
            wq = smoothstep((mem - LC_THR) / (LC_THR_HI - LC_THR))
            B_ = z_rec
            rel_ = np.maximum(envs - B_, 0.0)
            n2 = unit_noise(18.0, "lonecluster")
            memn = mem / max(float(mem[lc].max()) if lc.any() else 1.0, 1e-6)
            u_l = wq * (0.7 + 0.3 * n2) + 0.3 * memn
            _, (ly, lx) = ndimage.distance_transform_edt(~lone_c, return_indices=True)
            u[lc] = u_l[lc]; k[lc] = a.lc_k * (1.0 + 0.15 * n2[lc]); acc[lc] = LC_ACC; dm[lc] = 1.0   # v13: --lc-k
            family[lc] = family[ly[lc], lx[lc]]
            del ly, lx
            zs[lc] = (z_rec + noise5)[lc]
            upl_type[lc] = 2; upl_group[lc] = 10000 + labc[lc]
            upl_mean[lc] = (B_ + wq * LC_MEAN_FRAC * rel_)[lc]
            upl_peak[lc] = np.maximum(B_ + wq * LC_PEAK_FRAC * rel_, B_ + 30.0)[lc]
            ceiling[lc] = upl_peak[lc]
            upl_rep["lone_cluster"] = dict(px=int(lc.sum()), clusters=int(ok_ids.size), sigma_km=a.lc_sigma_km, k=a.lc_k, thr=LC_THR,
                                           mean_frac=LC_MEAN_FRAC, peak_frac=LC_PEAK_FRAC, range_reach_km=LC_RANGE_KM)
            del mem, cand, labc, topmap, env, envs, wq, rel_, n2, memn, u_l, d_rng
        del d_lone, seed_m
    # ---- v18: the ISLAND INVENTORY on this partition (--island-contract; R100-3 / R101-3) ----------------------------
    # The inventory's bodies are relabelled with its own rule (channels are water there, land in v17's island loop) and
    # matched row by row (id, px, bbox, centroid); the contract bodies are the eligible, matched, non-lake ones.
    ic18 = None; icm18 = None; lab18 = None; objs18 = None
    if a.island_contract:
        INV18 = json.loads(Path(a.island_contract).read_text(encoding="utf-8"))
        rows18 = [r_ for r_ in INV18["islands"] if r_.get("sheet") == slug and r_.get("body") is not None]
        inv_part18 = ((INV18.get("inputs") or {}).get("partitions") or {}).get(slug)
        geo18 = SG.sheet_geom(slug)
        area_row18 = None if slug == "polnaria" else np.asarray(geo18.area_km2(np.arange(H), np.full(H, W / 2.0)), np.float64)

        def area_sl18(sl_):
            if area_row18 is not None:
                return np.repeat(area_row18[sl_[0]][:, None], sl_[1].stop - sl_[1].start, axis=1)
            yy_, xx_ = np.mgrid[sl_[0], sl_[1]]
            return np.asarray(geo18.area_km2(yy_, xx_), np.float64)
        land18 = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)      # c1_island_inventory_v1.py:144
        lab18, n18 = ndimage.label(land18, np.ones((3, 3), bool))
        objs18 = ndimage.find_objects(lab18)
        st18 = {}
        for j_, sl_ in enumerate(objs18, 1):
            if sl_ is None:
                continue
            mj_ = lab18[sl_] == j_
            rc_ = mj_.sum(1).astype(np.float64); cc_ = mj_.sum(0).astype(np.float64); pj_ = max(float(rc_.sum()), 1.0)
            km2_ = float((rc_ * area_row18[sl_[0]]).sum()) if area_row18 is not None else float(area_sl18(sl_)[mj_].sum())
            st18[j_] = dict(px=int(rc_.sum()), km2=km2_, cy=float((rc_ * np.arange(sl_[0].start, sl_[0].stop)).sum() / pj_),
                            cx=float((cc_ * np.arange(sl_[1].start, sl_[1].stop)).sum() / pj_), bbox=[sl_[0].start, sl_[1].start, sl_[0].stop, sl_[1].stop])
            del mj_, rc_, cc_
        main18 = max(st18, key=lambda j_: st18[j_]["km2"]) if st18 else 0
        matched18 = {}; unm_rows18 = []; fallback18 = []
        for r_ in rows18:
            b_ = int(r_["body"]); s_ = st18.get(b_)
            if (s_ is not None and b_ != main18 and s_["px"] == r_["px"] and s_["bbox"] == list(r_["bbox_yxyx"])
                    and np.hypot(s_["cy"] - r_["centroid_yx"][0], s_["cx"] - r_["centroid_yx"][1]) <= 1.0):
                matched18[b_] = r_; continue
            cyr_, cxr_ = r_["centroid_yx"]; best_ = None
            for j_, s_ in st18.items():
                if j_ == main18 or j_ in matched18:
                    continue
                y0_, x0_, y1_, x1_ = s_["bbox"]
                if not (y0_ <= cyr_ < y1_ and x0_ <= cxr_ < x1_) or abs(s_["px"] - r_["px"]) > 0.05 * max(r_["px"], 1):
                    continue
                d_ = float(np.hypot(s_["cy"] - cyr_, s_["cx"] - cxr_))
                if best_ is None or d_ < best_[1]:
                    best_ = (j_, d_)
            if best_ is None:
                unm_rows18.append(dict(body=b_, gazetteer_id=r_.get("gazetteer_id"), name=r_.get("name"), px=r_["px"], eligible=r_.get("eligible")))
            else:
                matched18[best_[0]] = r_; fallback18.append(dict(row_body=b_, body=best_[0], centroid_d_px=round(best_[1], 2)))
        unm_bodies18 = [dict(body=j_, px=s_["px"], km2=round(s_["km2"], 1), cyx=[round(s_["cy"]), round(s_["cx"])]) for j_, s_ in st18.items()
                        if j_ != main18 and j_ not in matched18]
        contract18 = []; lake18 = []; excl18 = dict(not_eligible=0, authored_exception=0, lake_island=0)
        for b_, r_ in sorted(matched18.items()):
            if not r_.get("eligible"):
                excl18["authored_exception" if r_.get("authored_exception") else "not_eligible"] += 1
                continue
            sl_ = objs18[b_ - 1]
            sl2_ = (slice(max(0, sl_[0].start - 3), min(H, sl_[0].stop + 3)), slice(max(0, sl_[1].start - 3), min(W, sl_[1].stop + 3)))
            mb_ = lab18[sl2_] == b_
            ring_ = ndimage.binary_dilation(mb_, np.ones((3, 3), bool), 2) & ~mb_ & ~land18[sl2_]
            lk_ = (lake_id[sl2_][ring_] > 0) | (cls[sl2_][ring_] == 2)
            lsh_ = float(lk_.mean()) if lk_.size else 0.0
            if lsh_ > ISL18_LAKE_SHARE:
                lids_ = np.unique(lake_id[sl2_][ring_][lake_id[sl2_][ring_] > 0]).tolist()
                lake18.append(dict(body=b_, gazetteer_id=r_.get("gazetteer_id"), name=r_.get("name"), area_km2=r_.get("area_km2"), lake_ids=[int(v_) for v_ in lids_],
                                   ring_lake_share=round(lsh_, 3), contract=bool(a.island_contract_lake_islands)))
                if not a.island_contract_lake_islands:
                    excl18["lake_island"] += 1
                    continue
            contract18.append((b_, r_))
        # ---- v20 (the author 2026-09-27: "leave 20-25% as lower detail lower relief similar to v17"): a seeded share of the
        # contract bodies keeps v17's island recipe (v17's island loop builds them; their cells bit-identical to a v17 run)
        plain20 = set(); plain20_rep = None
        if a.island_contract_plain_share > 0 and contract18:
            water20 = np.isin(cls, (0, 1, 2)) | (lake_id > 0)                       # v17's island labelling (channels are land)
            lab20, n20 = ndimage.label(~water20, np.ones((3, 3), bool))
            cnt20 = np.bincount(lab20.ravel(), minlength=n20 + 1)
            main20 = int(np.argmax(cnt20[1:]) + 1) if n20 else 0
            objs20 = ndimage.find_objects(lab20)
            ckm20 = float(dy * dx)                                                  # v17's measure: px x the mean cell area
            # the bound regions' reach (v19: a region keeps the island cells it takes; a plain-kept island would be v17's type 3
            # before the region path and hold them against it): the union of the region supports, computed as the region path
            # computes them (c1_rough_regions_v2.membership; the region path recomputes the same memberships later)
            sup20 = None
            if a.regions:
                import c1_rough_provinces_v1 as RP20
                import c1_rough_regions_v2 as RR20
                RB20 = RR20.load_bindings(a.regions, slug, a.regions_ledger)
                if RB20["regions"]:
                    PV20 = RP20.recompute(slug, a.regions_ledger)
                    wat20r = water_ | (cls == 3)
                    sup20 = np.zeros((H, W), bool)
                    for reg_ in RB20["regions"]:
                        R_ = RR20.membership(slug, PV20, reg_, wat20r, lake_id > 0, RB20["kinds"])
                        y0_, y1_, x0_, x1_ = R_["bbox"]
                        sup20[y0_:y1_, x0_:x1_] |= R_["m"] > RR20.M_MIN
                        del R_
                    sup20 &= free_ & np.isin(cls, (6, 8, 9, 12)) & (upl_type != 1)
                    del PV20
            lakes20 = {e_["body"] for e_ in lake18}
            pool20 = []; out20 = []
            for b_, r_ in contract18:
                sl_ = objs18[b_ - 1]; mb_ = lab18[sl_] == b_
                comps_ = np.unique(lab20[sl_][mb_]); comps_ = comps_[comps_ > 0]
                why_ = None; c_ = int(comps_[0]) if comps_.size == 1 else None
                if r_.get("override_note") or "R101-3" in str(r_.get("status", "")) or b_ in lakes20:
                    why_ = "R101-3 override / note or a lake island (mid mountain islands; the Carrand lake islands, ruled into the contract)"
                elif c_ is None or c_ == main20:
                    why_ = "not one separate v17 island component"
                elif cnt20[c_] * ckm20 >= ISL_MAX_KM2 or cnt20[c_] * ckm20 < ISL_MIN_PX * ckm20:
                    why_ = "v17's island loop does not build it (>= ISL_MAX_KM2 or < ISL_MIN_PX by v17's measure)"
                else:
                    oc_ = objs20[c_ - 1]
                    bs_ = np.unique(lab18[oc_][lab20[oc_] == c_]); bs_ = bs_[bs_ > 0]
                    if bs_.size != 1:
                        why_ = "its v17 component holds other inventory bodies"
                    elif a.island_contract_keep_fjord and bool((upl_type[sl_][mb_] == 1).any()):
                        why_ = "carries R94 fjord cells (keep-fjord: v17's recipe would overwrite them)"
                    elif sup20 is not None and bool(sup20[sl_][mb_].any()):
                        why_ = "a bound region reaches it (v19: the region keeps those cells; v17's recipe would take them first)"
                    elif int((mb_ & free_[sl_] & np.isin(cls[sl_], (6, 8, 9, 11, 12))).sum()) < 3:
                        why_ = "fewer than 3 island cells (v17's loop builds nothing)"
                dr_ = float(SS.rng(SEED, "island_contract_plain_v20", *[str(k_) for k_ in (r_.get("seed_key") or ["body", b_])]).random())
                ent_ = dict(body=b_, gazetteer_id=r_.get("gazetteer_id"), name=r_.get("name"), size_bin=r_.get("size_bin"), plateau_class_m=r_.get("plateau_class_m"),
                            texture=r_.get("feature_category"), area_km2=r_.get("area_km2"), draw=round(dr_, 6), v17_component=c_)
                if why_:
                    out20.append(dict(body=b_, name=r_.get("name"), size_bin=r_.get("size_bin"), why=why_))
                else:
                    pool20.append(ent_)
            N20 = len(contract18)
            nt20 = min(int(np.floor(a.island_contract_plain_share * N20 + 0.5)), len(pool20))
            strata20 = {}
            for e_ in pool20:
                strata20.setdefault((str(e_["size_bin"]), str(e_["texture"])), []).append(e_)
            keys20 = sorted(strata20)
            w20 = np.array([nt20 * len(strata20[k_]) / max(len(pool20), 1) for k_ in keys20], np.float64)
            q20 = np.floor(w20).astype(int)
            for j_ in sorted(range(len(keys20)), key=lambda j_: (-(w20[j_] - q20[j_]), keys20[j_]))[:nt20 - int(q20.sum())]:
                q20[j_] += 1
            kept20 = []
            for k_, q_ in zip(keys20, q20):
                kept20 += sorted(strata20[k_], key=lambda e_: (e_["draw"], e_["body"]))[:int(q_)]
            plain20 = {e_["body"] for e_ in kept20}
            pin22_rep = None
            if a.island_contract_plain_pin:   # v22 (R108-4): the kept-plain set fixed to a candidate's; the rule's pick reported beside it
                pj22 = json.loads(Path(a.island_contract_plain_pin).read_text(encoding="utf-8"))
                if isinstance(pj22, dict) and "uplands_v9" in pj22:     # a Stage C report: the candidate field's own record
                    if pj22.get("slug") not in (None, slug):
                        raise SystemExit(f"REFUSED v22: the pin is {pj22.get('slug')}'s report, not {slug}'s")
                    pp22 = (pj22.get("inputs") or {}).get("partition")
                    if pp22 not in (None, part.name):
                        raise SystemExit(f"REFUSED v22: the pin's partition {pp22} is not --part {part.name}")
                    pins22 = pj22["uplands_v9"]["island_contract_v18"]["plain_kept"]["list"]
                elif isinstance(pj22, dict):
                    pins22 = pj22[slug] if slug in pj22 else pj22["bodies"]
                else:
                    pins22 = pj22
                pool22 = {e_["body"]: e_ for e_ in pool20}
                kept22 = []; bad22 = []
                for p_ in pins22:
                    e_ = pool22.get(int(p_["body"]))
                    if e_ is None or p_.get("gazetteer_id") != e_["gazetteer_id"] or (p_.get("px") is not None and int(p_["px"]) != int(st18[e_["body"]]["px"])):
                        bad22.append(dict(body=int(p_["body"]), gazetteer_id=p_.get("gazetteer_id"), in_pool=e_ is not None))
                    elif e_ not in kept22:
                        kept22.append(e_)
                if bad22:
                    raise SystemExit(f"REFUSED v22: pinned bodies not in this run's plain pool (or another body there): {bad22}")
                rule22 = {e_["body"] for e_ in kept20}; pin22 = {e_["body"] for e_ in kept22}
                brief22 = lambda e_: dict(body=e_["body"], gazetteer_id=e_["gazetteer_id"], name=e_["name"], size_bin=e_["size_bin"], texture=e_["texture"], draw=e_["draw"])
                pin22_rep = dict(source=str(a.island_contract_plain_pin), rule_target=nt20, rule_kept=sorted(rule22), pinned=sorted(pin22), same=(rule22 == pin22),
                                 rule_only=[brief22(e_) for e_ in kept20 if e_["body"] not in pin22], pin_only=[brief22(e_) for e_ in kept22 if e_["body"] not in rule22],
                                 note="v22: the kept-plain set is the pinned set; the strata / target above are the rule's")
                kept20 = kept22
                plain20 = {e_["body"] for e_ in kept20}
                print("v22 plain pin:", {k_: v_ for k_, v_ in pin22_rep.items() if k_ != "source"}, flush=True)
            del sup20
            contract18 = [(b_, r_) for b_, r_ in contract18 if b_ not in plain20]
            plain20_rep = dict(share=a.island_contract_plain_share, contract_bodies_before=N20, target=nt20, count=len(kept20),
                               share_kept=round(len(kept20) / max(N20, 1), 4), pool=len(pool20), not_in_pool=out20,
                               strata={"%s/%s" % k_: dict(pool=len(strata20[k_]), kept=int(q_)) for k_, q_ in zip(keys20, q20)},
                               seed_keys=["island_contract_plain_v20", "<the inventory row's seed_key>"],
                               list=sorted(kept20, key=lambda e_: -float(e_["area_km2"] or 0)))
            if pin22_rep is not None:
                plain20_rep["pin_v22"] = pin22_rep
        icm18 = np.isin(lab18, [b_ for b_, _ in contract18]) if contract18 else np.zeros((H, W), bool)
        ic18 = dict(contract=contract18, st=st18, main=main18, area_sl=area_sl18,
                    rep=dict(inventory=str(a.island_contract), inventory_partition=inv_part18, part=part.name, partition_same=(inv_part18 == part.name),
                             inventory_rows=len(rows18), bodies_on_partition=len(st18) - (1 if st18 else 0), matched=len(matched18),
                             matched_by_fallback=fallback18, unmatched_inventory_rows=unm_rows18, unmatched_partition_bodies=unm_bodies18,
                             excluded=excl18, lake_islands=lake18, contract_bodies=len(contract18),
                             method="relabel with the inventory's rule (c1_island_inventory_v1.py:144-145) on --part; row = body id with equal px, bbox and centroid <= 1 px; fallback: the body whose bbox holds the row centroid, nearest centroid, px within 5%"))
        if plain20_rep is not None:
            ic18["rep"]["plain_kept"] = plain20_rep
        if inv_part18 != part.name:
            print(f"WARNING v18: the inventory's partition {inv_part18} is not --part {part.name}", flush=True)
        print("v18 island inventory:", {k_: v_ for k_, v_ in ic18["rep"].items() if k_ not in ("lake_islands", "unmatched_partition_bodies")},
              "unmatched partition bodies:", len(unm_bodies18), flush=True)
    # (3) R98 island uplands: a seeded character per island (only a few flat), the peak capped by size
    if a.island_uplands:
        lab_land, n_land = ndimage.label(land_, np.ones((3, 3), bool))
        cell_km2 = float(dy * dx)
        sizes = np.bincount(lab_land.ravel(), minlength=n_land + 1).astype(np.float64) * cell_km2
        main_id = int(np.argmax(sizes[1:]) + 1) if n_land else 0
        ic_hit18 = (np.bincount(lab_land[icm18], minlength=n_land + 1) > 0) if icm18 is not None else None   # v18
        if ic_hit18 is not None:
            objs17_18 = ndimage.find_objects(lab_land)
            for i18 in np.nonzero(ic_hit18)[0].tolist():
                sl18_ = objs17_18[i18 - 1]
                bs18 = np.unique(lab18[sl18_][lab_land[sl18_] == i18]); bs18 = [int(v_) for v_ in bs18 if v_ > 0]
                ic17_skip.append(dict(v17_component=int(i18), v17_km2=round(float(sizes[i18]), 1), bodies=bs18,
                                      v17_status=('main' if i18 == main_id else ('>= ISL_MAX_KM2 (v17 measure)' if sizes[i18] >= ISL_MAX_KM2 else ('< ISL_MIN_PX' if sizes[i18] < ISL_MIN_PX * cell_km2 else 'v17 island group ' + str(20000 + int(i18)))))))
        isl = []
        isl_authored = []
        spec_ = []
        if GAZ.exists():
            for it_ in json.loads(GAZ.read_text(encoding='utf-8'))['islands']:
                lg_ = it_.get('ledger') or {}
                if it_.get('special_geology') and lg_.get('lat') is not None:
                    spec_.append((float(lg_['lat']), float(lg_['lon']), it_['id'], it_.get('name'), it_['special_geology']))
        chars = (("flat", 0.10, 20.0, 60.0), ("rolling", 0.45, 100.0, 400.0), ("hilly", 0.80, 300.0, 900.0), ("rugged", 1.01, 700.0, 2000.0))
        for i, sl in enumerate(ndimage.find_objects(lab_land), 1):
            if sl is None or i == main_id or sizes[i] >= ISL_MAX_KM2 or sizes[i] < ISL_MIN_PX * cell_km2:
                continue
            if ic_hit18 is not None and ic_hit18[i]:   # v18: the island contract builds this island
                continue
            m = lab_land[sl] == i
            if spec_:
                cy_i, cx_i = ndimage.center_of_mass(m)
                la_i, lo_i = nt9.latlon(cy_i + sl[0].start, cx_i + sl[1].start)
                r_i = float(np.sqrt(sizes[i] / np.pi))
                hit_ = None
                for sla, slo, sid, snm, sgeo in spec_:
                    dkm = 111.2 * float(np.hypot(la_i - sla, ((lo_i - slo + 180.0) % 360.0 - 180.0) * np.cos(np.radians(0.5 * (la_i + sla)))))
                    if dkm <= r_i + ISL_MATCH_KM:
                        hit_ = (sid, snm, sgeo, round(dkm, 1)); break
                if hit_ is not None:
                    isl_authored.append(dict(island=i, area_km2=round(float(sizes[i]), 1), gazetteer_id=hit_[0], name=hit_[1], geology=hit_[2], match_km=hit_[3]))
                    continue
            rng_i = SS.rng(SEED, slug, "uplift_field_v9", "island", int(sl[0].start), int(sl[1].start))
            rv = float(rng_i.random())
            name, _, lo_, hi_ = next(c_ for c_ in chars if rv < c_[1])
            peak = float(rng_i.uniform(lo_, hi_))
            if name != 'flat':   # v13: larger islands stand higher (Iceland, Britain, Hokkaido, Tasmania: 1-2.5 km peaks)
                peak *= float(np.clip((sizes[i] / 5000.0) ** 0.25, 1.0, 2.2))
            peak = max(20.0, min(peak, 55.0 * float(np.sqrt(sizes[i]))))
            stamp_top = float(z_rec[sl][m & (lone_c[sl] | rng_c[sl])].max()) if (m & (lone_c[sl] | rng_c[sl])).any() else None
            if stamp_top is not None:
                peak = max(20.0, min(peak, 0.6 * stamp_top))
            else:                 # v14: no drawn mountains -> hills and highlands, not major peaks (R98)
                peak = min(peak, ISL_PEAK_CAP_NOSTAMP)
            cells = m & free_[sl] & np.isin(cls[sl], (6, 8, 9, 11, 12))
            if cells.sum() < 3:
                continue
            dco = ndimage.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]
            dn_ = (dco / max(float(dco.max()), 1.0)) ** 0.6
            ys_, xs_ = np.nonzero(m)
            Yc = ys_ - ys_.mean(); Xc = xs_ - xs_.mean()
            cov = np.cov(np.vstack([Yc, Xc])) if ys_.size > 2 else np.eye(2)
            ev, evec = np.linalg.eigh(cov)
            e2 = evec[:, np.argmin(ev)]
            across = np.zeros(m.shape, np.float32)
            across[ys_, xs_] = np.abs(Yc * e2[0] + Xc * e2[1])
            half = max(float(across[m].max()), 1.0)
            ridge = np.clip(1.0 - across / half, 0.0, 1.0)
            n3 = NZ.value_noise(m.shape, max(2.0, 8.0 / px), slug, "uplift_field_v9", "island_n", int(sl[0].start), int(sl[1].start), octaves=3)
            n3 = np.clip((n3 - n3.mean()) / max(float(n3.std()), 1e-9), -2.5, 2.5)
            u_i = (0.7 * dn_ + 0.3 * ridge) * (0.75 + 0.25 * n3)
            if name != 'flat' and m.sum() >= 60:   # v13: 1-5 seeded HIGHLAND CENTRES over a lowered coastal dome (R98 variety)
                R_is = float(np.sqrt(sizes[i] / np.pi))
                n_c = int(min(5, 1 + sizes[i] // 20000.0))
                inner = np.argwhere(m & (dn_ > 0.35))
                if inner.size:
                    Yb_, Xb_ = np.mgrid[0:m.shape[0], 0:m.shape[1]]
                    bumps = np.zeros(m.shape, np.float64)
                    for _c in range(n_c):
                        cy_b, cx_b = inner[int(rng_i.integers(len(inner)))]
                        rc_b = float(rng_i.uniform(0.2, 0.45)) * R_is
                        ac_b = float(rng_i.uniform(0.55, 1.0))
                        d2_b = ((Yb_ - cy_b) * dy) ** 2 + ((Xb_ - cx_b) * dx) ** 2
                        bumps = np.maximum(bumps, ac_b * np.exp(-0.5 * d2_b / rc_b ** 2))
                    u_i = np.maximum(0.55 * u_i, bumps * (0.8 + 0.2 * n3) * np.clip(dn_ / 0.15, 0.0, 1.0))
                    del Yb_, Xb_, bumps, d2_b
            sub_u = u[sl]; sub_u[cells] = u_i[cells]
            sub_k = k[sl]; sub_k[cells] = 1.0; sub_a = acc[sl]; sub_a[cells] = 10.0; sub_d = dm[sl]; sub_d[cells] = 1.0
            sub_f = family[sl]; sub_f[cells] = 1
            sub_z = zs[sl]; sub_z[cells] = (z_rec[sl] + noise5[sl])[cells]
            sub_t = upl_type[sl]; sub_t[cells] = 3
            sub_g = upl_group[sl]; sub_g[cells] = 20000 + i
            sub_p = upl_peak[sl]; sub_p[cells] = np.maximum(peak, z_rec[sl][cells] + 5.0)
            sub_c = ceiling[sl]; sub_c[cells] = sub_p[cells]
            isl.append(dict(island=i, area_km2=round(float(sizes[i]), 1), character=name, peak_m=round(peak, 1),
                            stamp_top_m=round(stamp_top, 1) if stamp_top is not None else None, cells=int(cells.sum())))
        upl_rep["islands"] = dict(n=len(isl), by_character={c_[0]: sum(1 for r_ in isl if r_["character"] == c_[0]) for c_ in chars},
                                  max_km2=ISL_MAX_KM2, min_px=ISL_MIN_PX, list=isl[:400], authored_excluded=isl_authored)
    # ---- v13: R99 CANYON PLATEAUS (upland type 4), carved by the landscape model around an ANTECEDENT trunk river ------
    # The author: "carve two random canyon systems, one medium, one large in the northern plains of ela tarem". A canyon
    # needs a plateau to cut into and a river that crosses it (the Grand Canyon: the Colorado crosses the plateau it cut).
    # v11 built the plateau and its side canyons; the S12 review (2026-09-26) found the systems read as raised tablelands
    # ("cookies") with no trunk gorge: the trunk was a gently waving line (bends of 110-340 km) one cell wide. v13:
    #  - the trunk course is an ENTRENCHED-MEANDER course: its direction is band-passed noise around a 35-70 km bend length
    #    (irregular bends of varying size, no self-crossing) on two slow large bends (sinuosity ~1.3-1.6), run exactly from
    #    the inflow to the outflow; the driver (v13) cuts the inner gorge along it after the fits;
    #  - a more organic outline (more lobes, a stronger warp) and an escarpment whose width varies along the rim (sharp
    #    cliffs in places, broad ramps in others) instead of one even ring;
    #  - a seeded multi-scale start relief on the plateau (12/6/3 km, 2.5% of its height), so the ramps do not carry
    #    straight D8 consequents (the F26 / F19 smooth-ramp failure);
    #  - a caprock with lithologic variation (erodibility x exp(0.35 n), 16/8/4 km), so the side canyons are uneven.
    support_taper_reports = []   # v23 (R121-1/R121-3): tier-2 support/taper reports (canyon + island-contract core)
    canyon_trunk = np.zeros((H, W), bool)
    canyon_base = np.zeros((H, W), np.float32)
    canyon_h = np.zeros((H, W), np.float32)
    canyon_rep = []

    def unit_multi(shape_, scales_km, *keys):
        acc_ = np.zeros(shape_, np.float64); wt_ = 0.0
        for i_, sc_ in enumerate(scales_km):
            f_ = NZ.value_noise(shape_, max(2.0, sc_ / px), slug, "uplift_field_v13", *keys, i_, octaves=2)
            f_ = (f_ - f_.mean()) / max(float(f_.std()), 1e-9)
            w_ = 0.5 ** i_
            acc_ += w_ * f_; wt_ += w_ * w_
        return np.clip(acc_ / np.sqrt(wt_), -2.5, 2.5)

    def meander_course(p0_km, p1_km, rng_, lam_km=(35.0, 70.0), omega=(0.85, 1.25), n=6000, max_dev_km=1e9):
        """An entrenched-meander course from p0 to p1 (km, (y, x)): band-passed direction noise + slow bends; it stays within
        max_dev_km of the chord (it must cross the plateau, not skirt it) and never crosses itself."""
        p0_ = np.asarray(p0_km, float); p1_ = np.asarray(p1_km, float)
        L_ = float(np.hypot(*(p1_ - p0_)))
        s_ = np.linspace(0.0, 1.0, n)
        om_scale = 1.0; big_scale = 1.0
        for _try in range(16):
            f0_ = L_ / rng_.uniform(*lam_km)
            Fq = np.fft.rfft(rng_.standard_normal(n)); fq = np.fft.rfftfreq(n, d=1.0 / n)
            gq = np.exp(-0.5 * (np.log(np.maximum(fq, 1e-9) / f0_) / 0.45) ** 2); gq[0] = 0.0
            thb = np.fft.irfft(Fq * gq, n)
            thb = thb / max(float(thb.std()), 1e-9) * rng_.uniform(*omega) * 0.70 * om_scale
            big_ = big_scale * (0.55 * np.sin(2 * np.pi * rng_.uniform(0.5, 1.0) * s_ + rng_.uniform(0, 2 * np.pi))
                    + 0.30 * np.sin(2 * np.pi * rng_.uniform(1.2, 2.0) * s_ + rng_.uniform(0, 2 * np.pi)))
            th_ = thb + big_
            ds_ = s_[1] - s_[0]
            pts = np.zeros((n, 2)); pts[1:, 0] = np.cumsum(np.sin(th_[1:]) * ds_); pts[1:, 1] = np.cumsum(np.cos(th_[1:]) * ds_)
            chord = pts[-1] - pts[0]
            a_gen = np.arctan2(chord[0], chord[1]); a_tgt = np.arctan2(*(p1_ - p0_))
            sc_ = L_ / max(float(np.hypot(*chord)), 1e-9)
            best_q = None
            for sgn in (1.0, -1.0):
                c_, sn_ = np.cos(a_tgt - a_gen), sgn * np.sin(a_tgt - a_gen)
                Rm = np.array([[c_, sn_], [-sn_, c_]])
                q_ = (pts - pts[0]) @ Rm.T * sc_
                if best_q is None or np.hypot(*(q_[-1] - (p1_ - p0_))) < np.hypot(*(best_q[-1] - (p1_ - p0_))):
                    best_q = q_
            crs = p0_[None, :] + best_q
            # no self-crossing: points more than 20 km apart along the course stay > 3 km apart
            arc = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(crs, axis=0).T))])
            sub = np.arange(0, n, 8)
            dd_ = np.hypot(crs[sub, 0][:, None] - crs[sub, 0][None, :], crs[sub, 1][:, None] - crs[sub, 1][None, :])
            far_arc = np.abs(arc[sub][:, None] - arc[sub][None, :]) > 20.0
            ch_ = (p1_ - p0_) / max(L_, 1e-9)
            dev_ = np.abs((crs[:, 0] - p0_[0]) * ch_[1] - (crs[:, 1] - p0_[1]) * ch_[0])
            ok_cross = not (far_arc & (dd_ < 3.0)).any(); ok_dev = float(dev_.max()) <= max_dev_km
            if ok_cross and ok_dev:
                return crs, round(float(arc[-1] / L_), 3)
            if not ok_cross:
                om_scale *= 0.9
            if not ok_dev:
                big_scale *= 0.8
        return crs, round(float(arc[-1] / L_), 3)

    if a.canyons:
        kinds_ = [k_.strip() for k_ in a.canyons.split(",") if k_.strip()]
        spec_c = {"large": (170.0, 1800.0), "medium": (85.0, 1000.0)}
        landF = land_
        rowsF = np.nonzero(landF.any(axis=1))[0]
        ylim = rowsF.min() + (rowsF.max() - rowsF.min()) / 3.0
        qs = 8
        pq = ((cls == 12) & ~protect)[::qs, ::qs].astype(np.float32)
        rngC = SS.rng(SEED, slug, "uplift_field_v11", "canyons")          # v11's site draw (the same sites)
        rngM = SS.rng(SEED, slug, "uplift_field_v13", "canyon_course")   # v13: the courses
        taken = []
        for kind in kinds_:
            R_km, H_p = spec_c[kind]
            rq = R_km / (qs * px)
            frac = ndimage.uniform_filter(pq, size=max(3, int(2 * 1.3 * rq + 1)))
            ok = (frac > 0.85) & (pq > 0) & ((np.arange(pq.shape[0]) * qs)[:, None] < ylim)
            for (ty0, tx0, tR) in taken:
                yy_q, xx_q = np.mgrid[0:pq.shape[0], 0:pq.shape[1]]
                ok &= np.hypot((yy_q * qs - ty0) * dy, (xx_q * qs - tx0) * dx) > 1.3 * (tR + R_km)
            cand = np.argwhere(ok)
            if not cand.size:
                canyon_rep.append(dict(kind=kind, placed=False, reason="no open plain site of that size in the northern third"))
                continue
            cyF, cxF = (cand[int(rngC.integers(len(cand)))] * qs).tolist()
            taken.append((cyF, cxF, R_km))
            rp = int(np.ceil(1.6 * R_km / min(dy, dx)))
            ya, yb, xa, xb = max(0, cyF - rp), min(H, cyF + rp + 1), max(0, cxF - rp), min(W, cxF + rp + 1)
            Ys, Xs = np.mgrid[ya:yb, xa:xb]
            ddy, ddx = (Ys - cyF) * dy, (Xs - cxF) * dx
            dkm = np.hypot(ddy, ddx); ang = np.arctan2(ddy, ddx)
            base_ = z_rec[ya:yb, xa:xb].astype(np.float64)
            # the river's direction: from the higher plain to the lower (sample the record at +-1.4 R along 16 bearings)
            best = None
            for th in np.linspace(0, np.pi, 16, endpoint=False):
                p_in = (int(np.clip(cyF - 1.4 * R_km / dy * np.sin(th), 0, H - 1)), int(np.clip(cxF - 1.4 * R_km / dx * np.cos(th), 0, W - 1)))
                p_out = (int(np.clip(cyF + 1.4 * R_km / dy * np.sin(th), 0, H - 1)), int(np.clip(cxF + 1.4 * R_km / dx * np.cos(th), 0, W - 1)))
                if not (land_[p_in] and land_[p_out]):
                    continue
                for pi_, po_, thd in ((p_in, p_out, th), (p_out, p_in, th + np.pi)):
                    drop = float(z_rec[pi_]) - float(z_rec[po_])
                    if best is None or drop > best[0]:
                        best = (drop, pi_, po_, thd)
            if best is None:
                canyon_rep.append(dict(kind=kind, placed=False, reason="no land crossing through the site"))
                continue
            _, p_in, p_out, th_flow = best
            th_flow += float(rngC.uniform(-0.25, 0.25))
            # organic outline (v13: more lobes, a stronger warp)
            ks_ = np.arange(2, 10); ph_ = rngC.uniform(0, 2 * np.pi, ks_.size); am_ = rngC.uniform(0.05, 0.13, ks_.size) / ks_ ** 0.3
            R_eff = R_km * (1.0 + sum(am_[i_] * np.sin(ks_[i_] * ang + ph_[i_]) for i_ in range(ks_.size)))
            nwarp = NZ.value_noise(dkm.shape, max(2.0, 0.45 * R_km / px), slug, "uplift_field_v11", "canyon_warp", kind, octaves=3)
            nwarp = np.clip((nwarp - nwarp.mean()) / max(float(nwarp.std()), 1e-9), -2.5, 2.5)
            dw_ = dkm * (1.0 + 0.18 * nwarp)
            # asymmetric rim: a gentle backslope toward the inflow side, escarpments elsewhere; v13: the escarpment width
            # varies along the rim (0.5-1.5 x) so cliffs and ramps alternate
            face = np.cos(ang - (th_flow + np.pi))              # +1 toward the inflow side
            kr_ = np.arange(2, 7); phr_ = rngM.uniform(0, 2 * np.pi, kr_.size); amr_ = rngM.uniform(0.5, 1.0, kr_.size) / kr_ ** 0.5
            nr_ = sum(amr_[i_] * np.sin(kr_[i_] * ang + phr_[i_]) for i_ in range(kr_.size))
            nr_ = (nr_ - nr_.min()) / max(float(nr_.max() - nr_.min()), 1e-9)
            w_rim = R_km * (0.06 + 0.44 * np.clip(face, 0.0, 1.0) ** 2) * (0.5 + 1.0 * nr_)
            rim = smoothstep((R_eff - dw_) / np.maximum(w_rim, 1.0))
            tilt = 1.0 - 0.10 * (0.5 + 0.5 * np.cos(ang - th_flow)) * np.clip(dkm / R_km, 0, 1)
            nm_ = NZ.value_noise(dkm.shape, max(2.0, 30.0 / px), slug, "uplift_field_v11", "canyon_mesa", kind, octaves=2)
            nm_ = np.clip((nm_ - nm_.mean()) / max(float(nm_.std()), 1e-9), -2.5, 2.5)
            plat = H_p * rim * tilt * (1.0 + 0.03 * nm_)
            # v13: seeded multi-scale start relief (12/6/3 km), 2.5% of the plateau height, faded in with the rim
            plat = plat + 0.025 * H_p * rim * unit_multi(dkm.shape, (12.0, 6.0, 3.0), "canyon_rough", kind)
            apron_zone = np.zeros(dkm.shape, bool)
            if a.canyon_apron > 0:   # v15: the plains rise gently into the plateau's foot (D21), rough like the plateau
                d_out = np.maximum(dw_ - R_eff, 0.0)
                ap_ = a.canyon_apron * H_p * (1.0 - smoothstep(d_out / (CANYON_APRON_W * R_km))) * (1.0 - rim) * (1.0 + 0.10 * nm_)
                ap_ = ap_ + 0.025 * H_p * (1.0 - rim) * (ap_ > 1.0) * unit_multi(dkm.shape, (12.0, 6.0, 3.0), "canyon_apron", kind)
                apron_zone = (ap_ > plat) & (ap_ > 5.0)
                plat = np.maximum(plat, ap_)
            sub_ok = (cls[ya:yb, xa:xb] == 12) & ~protect[ya:yb, xa:xb] & land_[ya:yb, xa:xb] & (upl_type[ya:yb, xa:xb] == 0)
            if icm18 is not None:   # v19: the contract runs after the canyons now; its islands stay theirs (as v18)
                sub_ok &= ~icm18[ya:yb, xa:xb]
            cells = sub_ok & (plat > 5.0)
            # the trunk (v13): an entrenched-meander course from the inflow to the outflow, graded plain to plain
            P0k = (p_in[0] * dy, p_in[1] * dx); P1k = (p_out[0] * dy, p_out[1] * dx)
            crs_km, sinu = meander_course(P0k, P1k, rngM, max_dev_km=0.35 * R_km)
            py_ = np.clip(np.rint(crs_km[:, 0] / dy).astype(int), 0, H - 1); px_ = np.clip(np.rint(crs_km[:, 1] / dx).astype(int), 0, W - 1)
            keep = np.ones(py_.size, bool); keep[1:] = (py_[1:] != py_[:-1]) | (px_[1:] != px_[:-1])
            py_, px_ = py_[keep], px_[keep]
            # 8-connect the course
            yy_l, xx_l = [py_[0]], [px_[0]]
            for j_ in range(1, py_.size):
                y_a, x_a = yy_l[-1], xx_l[-1]
                while (y_a, x_a) != (py_[j_], px_[j_]):
                    y_a += int(np.sign(py_[j_] - y_a)); x_a += int(np.sign(px_[j_] - x_a))
                    yy_l.append(y_a); xx_l.append(x_a)
            ty_, tx_ = np.array(yy_l), np.array(xx_l)
            onl = land_[ty_, tx_] & ~protect[ty_, tx_]
            ty_, tx_ = ty_[onl], tx_[onl]
            z_in, z_out = float(z_rec[p_in]), float(z_rec[p_out])
            z_out = min(z_out, z_in - 20.0)
            prof = z_in + (z_out - z_in) * np.linspace(0, 1, ty_.size)
            # the plateau dips gently toward its river (the drainage converges on the canyon, as the Kaibab and Coconino
            # plateaus drain to the Colorado): 12% of the plateau height at the trunk, fading over 0.45 R
            tr_loc = np.zeros(dkm.shape, bool); d_tr = np.full(dkm.shape, 1e9)
            iny = (ty_ >= ya) & (ty_ < yb) & (tx_ >= xa) & (tx_ < xb)
            tr_loc[ty_[iny] - ya, tx_[iny] - xa] = True
            if tr_loc.any():
                d_tr = ndimage.distance_transform_edt(~tr_loc, sampling=(dy, dx))
                plat = plat * (1.0 - 0.12 * np.exp(-d_tr / (0.45 * R_km)))
                cells = sub_ok & (plat > 5.0)
            canyon_trunk[ty_, tx_] = True
            zs[ty_, tx_] = prof.astype(np.float32)
            protect[ty_, tx_] = True
            # the plateau as an upland (type 4): its start IS the plateau; the driver carves it (no fit)
            sub_cells = np.zeros((H, W), bool); sub_cells[ya:yb, xa:xb] = cells
            sub_cells &= ~canyon_trunk
            if a.support_taper > 0:   # v23 (R121-1/R121-3): the canyon-outline/caprock support taper, plateau-core guarded
                st_clip = np.zeros((H, W), bool); st_clip[ya:yb, xa:xb] = True
                st_guard_km, st_half_w = _plateau_guard_km(sub_cells, dy, dx)
                st_eff_km = min(a.support_taper, st_guard_km)
                sub_cells, st_chg = _sdf_taper_mask(sub_cells, st_eff_km, dy, dx, clip=st_clip)
                sub_cells &= ~canyon_trunk & ~protect & land_ & (upl_type == 0)
                support_taper_reports.append(dict(site="canyon", kind=kind, nominal_km=a.support_taper,
                                                   half_width_km=round(st_half_w, 2), guard_km=round(st_guard_km, 2),
                                                   eff_km=round(st_eff_km, 3), changed_px=st_chg))
                del st_clip
            zpl = np.zeros((H, W), np.float32); zpl[ya:yb, xa:xb] = (base_ + plat).astype(np.float32)
            upl_type[sub_cells] = 4; upl_group[sub_cells] = 30000 + len(canyon_rep)
            upl_mean[sub_cells] = zpl[sub_cells]; upl_peak[sub_cells] = zpl[sub_cells] + 60.0
            ceiling[sub_cells] = upl_peak[sub_cells]
            zs[sub_cells] = zpl[sub_cells]
            # a resistant caprock (the Kaibab / Coconino role): erodibility 0.5 on the open plateau, rising to 1.5 at the
            # trunk, and sparse channel heads (24 km2); v13: x exp(0.35 n) lithologic variation (16/8/4 km)
            d_tr_full = np.full((H, W), 1e9, np.float32)
            if tr_loc.any():
                d_tr_full[ya:yb, xa:xb] = d_tr.astype(np.float32)
            kc_ = 0.5 + 1.0 * np.exp(-d_tr_full / (0.22 * R_km))
            kvar = np.ones((H, W), np.float32)
            kvar[ya:yb, xa:xb] = np.exp(0.35 * unit_multi(dkm.shape, (16.0, 8.0, 4.0), "canyon_caprock", kind)).astype(np.float32)
            kc_ = kc_ * kvar
            if apron_zone.any():   # v15: the apron is softer than the caprock
                sub_k_ = kc_[ya:yb, xa:xb]
                sub_k_[apron_zone] = np.maximum(sub_k_[apron_zone], kvar[ya:yb, xa:xb][apron_zone])
            family[sub_cells] = 5; acc[sub_cells] = 24.0; dm[sub_cells] = CARVE[5][1]; k[sub_cells] = kc_[sub_cells]
            del d_tr_full, kc_, kvar
            u[sub_cells] = 0.4
            canyon_base[sub_cells] = z_rec[sub_cells]; canyon_h[sub_cells] = H_p
            canyon_rep.append(dict(kind=kind, placed=True, centre_yx=[int(cyF), int(cxF)], radius_km=R_km, plateau_m=H_p,
                                   plateau_px=int(sub_cells.sum()), trunk_px=int(ty_.size), inflow_yx=[int(p_in[0]), int(p_in[1])],
                                   outflow_yx=[int(p_out[0]), int(p_out[1])], trunk_floor_m=[round(z_in, 1), round(z_out, 1)],
                                   trunk_length_km=round(float(np.sum(np.hypot(np.diff(ty_) * dy, np.diff(tx_) * dx))), 1),
                                   course_sinuosity=sinu, apron_px=int(apron_zone.sum()), apron_frac=a.canyon_apron, backslope_toward_deg=round(float(np.degrees(th_flow + np.pi)) % 360.0, 1)))
            del Ys, Xs, ddy, ddx, dkm, ang, base_, R_eff, nwarp, dw_, face, w_rim, rim, tilt, nm_, plat, zpl
        upl_rep["canyons_R99"] = canyon_rep
    # ---- v16: the BOUND ROUGH-COUNTRY REGIONS (R100-2, ADQ-110; R101-1) ------------------------------------------------
    # Each bound region is ONE continuous membership field (c1_rough_regions_v1: the provinces' cores, a shoulder, a seeded
    # irregular geodesic fade over land, the max over its provinces, lakes tapered) and ONE fit group (REGION_GROUP0 +
    # index). Targets: v15's lone-cluster rule (the mean and peak a fraction of the way from the plain to the local summit
    # envelope) on a lone-AND-hill envelope, with the region kind's fractions; the whole rise (so its relief) times the
    # membership. A v15 lone-cluster cell inside a region joins the region's group and its targets hand over by the
    # membership (m x region + (1 - m) x v15 where v15 is higher: a convex blend, never a sum). Canyon plateaus (type 4),
    # fjord (1) and island (3) uplands, protected cells, lake buffers, passes and canyon trunks are never region cells.
    # v19: with --island-contract the contract islands are not type 3 yet (the contract runs after this path): a region
    # takes their cells by its own rule and the contract builds the rest of each island.
    region_m = None; region_id = None
    if a.regions:
        import time as _t16
        import c1_rough_provinces_v1 as RP16
        import c1_rough_regions_v2 as RR16   # v17
        t16 = _t16.perf_counter()
        RB16 = RR16.load_bindings(a.regions, slug, a.regions_ledger)
        rrep = dict(bindings=RB16["source"], ledger=RB16["ledger"], constants=RR16.constants(), kinds_used={k_: list(v_) for k_, v_ in RB16["kinds"].items()},
                    group0=REGION_GROUP0, lobe_amp=REGION_LOBE_AMP, k_sector=REGION_K_SECTOR, env_sigma_km=a.region_env_sigma_km, regions=[])
        if RB16["regions"]:
            PV16 = RP16.recompute(slug, a.regions_ledger)
            rrep["province_check"] = dict(max_rel_err=PV16["max_rel_err"], same_method=PV16["same_method"], partition=PV16["partition"],
                                          part_arg=part.name, method=PV16["method"])
            if PV16["partition"] != part.name:
                print(f"WARNING v16: the locator partition {PV16['partition']} is not --part {part.name}", flush=True)
            if PV16["max_rel_err"] > 0.005 or not PV16["same_method"]:
                raise SystemExit(f"REFUSED v16: the recomputed provinces do not match the ledger (max rel err {PV16['max_rel_err']})")
            water16 = water_ | (cls == 3)
            region_m = np.zeros((H, W), np.float32); region_id = np.zeros((H, W), np.int16)
            fm16 = np.zeros((H, W), np.float32); fp16 = np.zeros((H, W), np.float32); tf16 = np.ones((H, W), np.float32)
            n_over16 = 0
            for ri, reg in enumerate(RB16["regions"], 1):
                R_ = RR16.membership(slug, PV16, reg, water16, lake_id > 0, RB16["kinds"])
                y0_, y1_, x0_, x1_ = R_["bbox"]
                sub_m = region_m[y0_:y1_, x0_:x1_]; sub_i = region_id[y0_:y1_, x0_:x1_]
                n_over16 += int(((sub_m > RR16.M_MIN) & (R_["m"] > RR16.M_MIN)).sum())
                better = R_["m"] > sub_m
                sub_m[better] = R_["m"][better]; sub_i[better] = ri
                fm16[y0_:y1_, x0_:x1_][better] = R_["fm"][better]; fp16[y0_:y1_, x0_:x1_][better] = R_["fp"][better]
                tf16[y0_:y1_, x0_:x1_][better] = R_["tf"][better]
                rrep["regions"].append(dict(R_["stats"], index=ri, upl_group=REGION_GROUP0 + ri))
                del R_, better, sub_m, sub_i
            supp16 = region_m > RR16.M_MIN
            # the summit envelope: lone AND hill summits within LC_REACH_KM, smoothed 20 km (v15: lone summits only)
            lab_h16, n_h16 = ndimage.label(hill_c, np.ones((3, 3), bool))
            htop16 = ndimage.maximum(z_rec, lab_h16, np.arange(n_h16 + 1)).astype(np.float32) if n_h16 else np.zeros(1, np.float32)
            top16 = np.where(lone_c, lone_top9[lab_l] if n_l else 0.0, np.where(hill_c, htop16[lab_h16], 0.0)).astype(np.float32)
            del lab_h16
            rpx16 = max(3, int(round(LC_REACH_KM / px)) | 1)
            env16 = ndimage.gaussian_filter(ndimage.maximum_filter(top16, size=rpx16), 20.0 / px).astype(np.float32)
            del top16
            env16 = np.maximum(env16, z_rec)   # the ground where no summit is in reach: the local rise is unchanged, the regional option averages ground, not zero
            if a.region_env_sigma_km > 0:
                # option: a REGIONAL summit level (the envelope averaged over the regions' support), so hill-only ground
                # between lone groups rises with its region; the local envelope is kept where it is higher
                sg16 = a.region_env_sigma_km / px
                num16 = ndimage.gaussian_filter(np.where(supp16, env16, 0.0).astype(np.float32), sg16)
                den16 = ndimage.gaussian_filter(supp16.astype(np.float32), sg16)
                env16 = np.where(supp16 & (den16 > 1e-3), np.maximum(env16, num16 / np.maximum(den16, 1e-3)), env16).astype(np.float32)
                del num16, den16
            rel16 = np.maximum(env16 - z_rec, 0.0)
            g16 = np.clip(1.0 + REGION_LOBE_AMP * unit_noise(60.0, "region_lobes"), 0.5, 1.5)
            n216 = unit_noise(18.0, "region_k")
            nsec16 = unit_noise(60.0, "region_sector")
            tm16 = z_rec + region_m * fm16 * rel16 * g16 * tf16          # tf16: the optional regional tilt (bindings)
            tp16 = z_rec + np.maximum(region_m * fp16 * rel16 * g16 * tf16, 30.0 * region_m)
            u16 = np.clip(region_m * (1.0 + 0.3 * n216 + 0.3 * (g16 - 1.0)), 0.0, None)
            k16 = a.lc_k * (1.0 + 0.15 * n216) * np.exp(REGION_K_SECTOR * nsec16)
            RC16 = supp16 & free_ & ~protect & ~canyon_trunk & np.isin(cls, (6, 8, 9, 12)) & np.isin(upl_type, (0, 2))
            ov16 = RC16 & (upl_type == 2)
            v15_groups16 = np.unique(upl_group[ov16]).tolist() if ov16.any() else []
            w15 = np.where(ov16, 1.0 - region_m, 0.0)
            tm16 = tm16 + w15 * np.maximum(upl_mean - tm16, 0.0)
            tp16 = tp16 + w15 * np.maximum(upl_peak - tp16, 0.0)
            u16 = u16 + w15 * np.maximum(u - u16, 0.0)
            k16 = np.where(ov16, region_m * k16 + (1.0 - region_m) * k, k16)
            _, (ly16, lx16) = ndimage.distance_transform_edt(~lone_c, return_indices=True)
            u[RC16] = u16[RC16]; k[RC16] = k16[RC16]; acc[RC16] = LC_ACC; dm[RC16] = 1.0
            family[RC16] = family[ly16[RC16], lx16[RC16]]
            del ly16, lx16
            zs[RC16] = (z_rec + noise5)[RC16]
            new16 = RC16 & (upl_type == 0)
            upl_type[RC16] = 2
            upl_group[RC16] = REGION_GROUP0 + region_id[RC16].astype(np.int32)
            upl_mean[RC16] = tm16[RC16]
            upl_peak[RC16] = np.maximum(np.maximum(tp16, tm16 + 1.0), z_rec + noise5 + 1.0)[RC16]   # never below the start (the knee needs headroom)
            ceiling[RC16] = upl_peak[RC16]
            # R100-5 (ADQ-113), on the region path only: a lone touching a region stands ON and ABOVE it. The default of
            # the ruling: carry the lone's record relief (record summit - the median record height of its edge) above its
            # new local base (the p90 of the region's peak target on a 3-px ring) wherever the record summit would stand
            # less than LONE_PROM_MIN16 above that ring; every raised lone is reported (old / new summit, base, relief).
            lones16 = []
            if n_l:
                near16 = ndimage.binary_dilation(RC16, np.ones((3, 3), bool), 3)
                ids16 = np.unique(lab_l[near16 & lone_c]); ids16 = ids16[ids16 > 0]
                objs16 = ndimage.find_objects(lab_l)
                n_chk16 = 0
                for li in ids16:
                    s0_ = objs16[li - 1]
                    sl_ = (slice(max(0, s0_[0].start - 4), min(H, s0_[0].stop + 4)), slice(max(0, s0_[1].start - 4), min(W, s0_[1].stop + 4)))
                    mm_ = lab_l[sl_] == li
                    ring_ = ndimage.binary_dilation(mm_, np.ones((3, 3), bool), 3) & ~mm_ & RC16[sl_]
                    if not ring_.any():
                        continue
                    n_chk16 += 1
                    pr_ = float(np.percentile(upl_peak[sl_][ring_], 90))
                    T_ = float(lone_target[sl_][mm_].max())
                    ed_ = mm_ & ~ndimage.binary_erosion(mm_)
                    rb_ = float(np.median(z_rec[sl_][ed_])) if ed_.any() else float(z_rec[sl_][mm_].min())
                    rl_ = max(float(z_rec[sl_][mm_].max()) - rb_, 0.0)
                    if T_ < pr_ + LONE_PROM_MIN16:
                        new_ = pr_ + max(rl_, LONE_PROM_MIN16)
                        lt_ = lone_target[sl_]; lt_[mm_] = new_
                        ce_ = ceiling[sl_]; ce_[mm_] = new_
                        cy_, cx_ = ndimage.center_of_mass(mm_)
                        lones16.append(dict(lone=int(li), yx=[int(sl_[0].start + cy_), int(sl_[1].start + cx_)], px=int(mm_.sum()), region=int(np.bincount(region_id[sl_][ring_]).argmax()),
                                            old_summit_m=round(T_, 1), ring_peak_p90_m=round(pr_, 1), record_relief_m=round(rl_, 1), new_summit_m=round(new_, 1),
                                            prominence_over_ring_m=round(new_ - pr_, 1)))
                rrep["lones_R100_5"] = dict(checked=n_chk16, raised=len(lones16), prom_min_m=LONE_PROM_MIN16, list=lones16)
            cell16 = float(dy * dx)
            rise16 = (tm16 - z_rec)[RC16]; prise16 = (tp16 - z_rec)[RC16]
            kept15 = (upl_type == 2) & (upl_group < REGION_GROUP0) & (upl_group >= 10000) & (upl_group < 20000)
            for rr_ in rrep["regions"]:
                mr_ = RC16 & (region_id == rr_["index"])
                rr_["cells"] = int(mr_.sum()); rr_["cells_km2"] = round(float(mr_.sum()) * cell16)
                if mr_.any():
                    rr_["mean_rise_m_p10_50_90"] = [round(float(v_), 1) for v_ in np.percentile((tm16 - z_rec)[mr_], (10, 50, 90))]
                    rr_["peak_rise_m_p10_50_90_max"] = [round(float(v_), 1) for v_ in np.percentile((tp16 - z_rec)[mr_], (10, 50, 90))] + [round(float((tp16 - z_rec)[mr_].max()), 1)]
                    rr_["target_mean_m"] = round(float(tm16[mr_].mean()), 1)
                    rr_["plain_cells"] = int((mr_ & (cls == 12)).sum()); rr_["hill_cells"] = int((mr_ & (cls == 6)).sum())
            rrep.update(cells=int(RC16.sum()), cells_km2=round(float(RC16.sum()) * cell16), new_upland_cells=int(new16.sum()),
                        v15_lone_cluster_cells_taken=int(ov16.sum()), v15_groups_touched=[int(g_) for g_ in v15_groups16],
                        v15_lone_cluster_cells_kept=int(kept15.sum()), region_region_overlap_px=n_over16,
                        mean_rise_m_p10_50_90=[round(float(v_), 1) for v_ in np.percentile(rise16, (10, 50, 90))] if rise16.size else None,
                        peak_rise_m_p10_50_90=[round(float(v_), 1) for v_ in np.percentile(prise16, (10, 50, 90))] if prise16.size else None,
                        seconds=round(_t16.perf_counter() - t16, 1))
            del supp16, env16, rel16, g16, n216, nsec16, tm16, tp16, u16, k16, RC16, ov16, w15, new16, fm16, fp16, tf16, rise16, prise16, kept15
        upl_rep["regions_v16"] = rrep
        print("v16 regions:", {k_: v_ for k_, v_ in rrep.items() if k_ not in ("regions", "constants", "kinds_used")}, flush=True)
        for rr_ in rrep["regions"]:
            print("  ", {k_: v_ for k_, v_ in rr_.items() if k_ not in ("province_km2_ledger", "labels")}, flush=True)
    # ---- v18: THE ISLAND PLATEAU CONTRACT (R100-3 / R101-3, ADQ-111 a; --island-contract) --------------------------
    # v19: run AFTER the region path; the bound regions keep every island cell they took (R100-2 precedence), the canyon
    # plateaus theirs; the contract builds the rest of each island and keeps its core off the region cells.
    # One fit group per eligible island (upland type 3, ISL18_GROUP0 + the inventory body id): the plateau LEVEL (the
    # inventory's top x a seeded +-3%, under the class and 3,000 m), a CORE of the inventory's blocks covering its cover
    # target of the dry-land area, a SHOULDER to the coast, a coastal lowland; the TEXTURE class sets the carving.
    # The driver (type 3) pre-raises 0.85 upl_peak x u / max(u), carves for its island clock and fits the group p99 to
    # max(upl_peak), each cell under its own upl_peak by the knee.
    if ic18 is not None:
        import time as _t18
        t18 = _t18.perf_counter()

        def isl_noise18(shape_, scales_km, pxl_, *keys):
            acc_ = np.zeros(shape_, np.float64); wt_ = 0.0
            for i_, sc_ in enumerate(scales_km):
                f_ = NZ.value_noise(shape_, max(2.0, sc_ / pxl_), slug, "uplift_field_v18", *keys, i_, octaves=2)
                f_ = (f_ - f_.mean()) / max(float(f_.std()), 1e-9)
                w_ = 0.5 ** i_
                acc_ += w_ * f_; wt_ += w_ * w_
            return np.clip(acc_ / np.sqrt(wt_), -2.5, 2.5)
        ic_rows = []; ic_skip = []
        for b_, r_ in ic18["contract"]:
            sl0 = objs18[b_ - 1]
            sl = (slice(max(0, sl0[0].start - 1), min(H, sl0[0].stop + 1)), slice(max(0, sl0[1].start - 1), min(W, sl0[1].stop + 1)))
            m = lab18[sl] == b_
            ar = ic18["area_sl"](sl)
            A_i = float(ar[m].sum())
            cy0 = int(round(ic18["st"][b_]["cy"]))
            cx9_ = int(round(ic18["st"][b_]["cx"])) if gyy9.shape[1] > 1 else 0     # v21: the centroid's azeq cell (the ten sheets: its row, as v20)
            dyl, dxl = float(gyy9[cy0, cx9_]), float(gxx9[cy0, cx9_]); pxl = 0.5 * (dyl + dxl)
            cells = m & free_[sl] & np.isin(cls[sl], (6, 8, 9, 11, 12))
            reg19 = m & (upl_type[sl] == 2) & (upl_group[sl] >= REGION_GROUP0)          # v19: the region cells on this island
            cells &= ~reg19 & ~protect[sl] & (upl_type[sl] != 4)                         # v19: not the regions', a canyon's or a trunk's
            if a.island_contract_keep_fjord:
                cells &= upl_type[sl] != 1
            key_ = [str(k_) for k_ in (r_.get("seed_key") or ["body", b_])]
            if int(cells.sum()) < 3:
                ic_skip.append(dict(body=b_, gazetteer_id=r_.get("gazetteer_id"), name=r_.get("name"), px=int(m.sum()),
                                    reason="< 3 contract cells: %d region, %d protected, %d range / lone stamp, %d kept fjord (of %d)" % (
                                        int(reg19.sum()), int((m & protect[sl]).sum()), int((m & (rng_c[sl] | lone_c[sl])).sum()),
                                        int((m & (upl_type[sl] == 1)).sum()) if a.island_contract_keep_fjord else 0, int(m.sum()))))
                continue
            rng18 = SS.rng(SEED, slug, "uplift_field_v18", "island_contract", *key_)
            cls_m = float(r_["plateau_class_m"]); L0 = float(r_["plateau_top_proposed_m"])
            L = L0 * (1.0 + float(rng18.uniform(-ISL18_JIT, ISL18_JIT)))
            if L > cls_m:
                L = 2.0 * cls_m - L
            L = min(L, ISL18_MAX_M)
            cover = float(r_["plateau_cover_target"]); nb = max(1, int(r_.get("plateau_blocks") or 1))
            tex = r_.get("feature_category") or "medium"
            TX = ISL18_TEX[tex]
            dco = ndimage.distance_transform_edt(np.pad(m, 1), sampling=(dyl, dxl))[1:-1, 1:-1]
            dmax = max(float(dco[m].max()), 1e-3)
            R_i = float(np.sqrt(A_i / np.pi))
            W_s = float(np.clip(ISL18_SH_FRAC * R_i, ISL18_SH_KM[0], ISL18_SH_KM[1]))
            W_off = min(0.5 * W_s, 0.3 * dmax)
            ys_, xs_ = np.nonzero(m)
            cv_ = np.cov(np.vstack([(ys_ - ys_.mean()) * dyl, (xs_ - xs_.mean()) * dxl])) if ys_.size > 2 else np.eye(2)
            ev_, evec_ = np.linalg.eigh(cv_)
            phi0 = float(np.arctan2(evec_[0, np.argmax(ev_)], evec_[1, np.argmax(ev_)]))
            # block centres: the first drawn by interiority, the others far from the placed ones (seeded among the best 10%)
            cand = cells & (dco >= max(W_off, float(np.percentile(dco[cells], 60))))
            if not cand.any():
                cand = cells
            cyx = np.argwhere(cand); dcv = dco[cand].astype(np.float64)
            wts = dcv ** 2 + 1e-9
            centres = [cyx[int(rng18.choice(len(cyx), p=wts / wts.sum()))]]
            for _ in range(1, nb):
                dmin_ = np.min([np.hypot((cyx[:, 0] - c_[0]) * dyl, (cyx[:, 1] - c_[1]) * dxl) for c_ in centres], axis=0)
                sc_ = dmin_ * (dcv / dmax)
                top_ = np.argsort(-sc_, kind="stable")[:max(1, len(sc_) // 10)]
                centres.append(cyx[int(top_[int(rng18.integers(len(top_)))])])
            wb = rng18.uniform(0.6, 1.4, nb); wb = np.sort(wb / wb.sum())[::-1]
            asp = rng18.uniform(1.0, 2.2, nb)
            ang = phi0 + np.radians(rng18.normal(0.0, 25.0, nb))
            hb = np.ones(nb); hb[1:] = rng18.uniform(ISL18_HB[0], ISL18_HB[1], nb - 1)
            A_core = float(np.clip(cover / TX["surv"], cover, ISL18_DESIGN_MAX)) * A_i    # the designed province: the target over the texture's expected survival, <= 60%
            nw = isl_noise18(m.shape, (max(8.0, 0.3 * R_i),), pxl, "warp", *key_)
            Yg = np.arange(m.shape[0], dtype=np.float64)[:, None]; Xg = np.arange(m.shape[1], dtype=np.float64)[None, :]
            de2 = np.zeros((nb,) + m.shape, np.float64)
            for j_ in range(nb):
                rb_ = float(np.sqrt(wb[j_] * A_core * 1.3 / np.pi))
                dyk_ = (Yg - centres[j_][0]) * dyl; dxk_ = (Xg - centres[j_][1]) * dxl
                ey_, ex_ = np.sin(ang[j_]), np.cos(ang[j_])
                al_ = dyk_ * ey_ + dxk_ * ex_; ac_ = -dyk_ * ex_ + dxk_ * ey_
                de2[j_] = (np.hypot(al_ / (rb_ * np.sqrt(asp[j_])), ac_ * np.sqrt(asp[j_]) / rb_) * np.maximum(1.0 + TX["warp"] * nw, 0.3)) ** 2
            dmin2 = de2.min(0)
            score = np.exp(-0.5 * dmin2) * smoothstep(dco / max(2.0 * W_off, 1e-3))
            dreg19 = ndimage.distance_transform_edt(~reg19, sampling=(dyl, dxl)) if reg19.any() else None
            if dreg19 is not None:   # v19: the core keeps off the region cells as off the coast
                score = score * smoothstep(dreg19 / max(2.0 * W_off, 1e-3))
            wbl = np.exp(-ISL18_BLEND * (de2 - dmin2[None]))                     # the block levels blend (no straight step between blocks)
            hcell = (wbl * hb[:, None, None]).sum(0) / wbl.sum(0)
            del de2, dmin2, wbl, nw, Yg, Xg
            A_tgt = min(A_core, ISL18_CORE_MAX * float(ar[cells].sum()))
            if a.island_contract_region_taper and dreg19 is not None:   # v20: no core within the coast offset of a region
                A_tgt = min(A_tgt, float(ar[cells & (dreg19 >= W_off)].sum()))
            sv_ = score[cells]; av_ = ar[cells]
            o_ = np.argsort(-sv_, kind="stable"); cum_ = np.cumsum(av_[o_])
            thr_ = sv_[o_[min(int(np.searchsorted(cum_, A_tgt)), len(o_) - 1)]]
            core = cells & (score >= thr_)
            # no satellite specks: core pieces under ISL18_CORE_MIN of the core area are dropped and the kept pieces grow
            # (the best-scoring ring cells first) until the area is met again
            labc_, nc_ = ndimage.label(core, np.ones((3, 3), bool))
            n_drop = 0
            if nc_ > 1:
                acs_ = np.bincount(labc_[core], weights=ar[core], minlength=nc_ + 1)
                keep_ = acs_ >= ISL18_CORE_MIN * max(float(acs_.sum()), 1e-9); keep_[0] = False
                keep_[int(np.argmax(acs_[1:])) + 1] = True
                n_drop = int(nc_ - keep_.sum())
                if n_drop:
                    core = keep_[labc_] & core
                    for _g in range(400):
                        need_ = A_tgt - float(ar[core].sum())
                        if need_ <= 0:
                            break
                        ring_ = ndimage.binary_dilation(core, np.ones((3, 3), bool)) & cells & ~core
                        if not ring_.any():
                            break
                        ry_, rx_ = np.nonzero(ring_)
                        o2_ = np.argsort(-score[ry_, rx_], kind="stable")
                        c2_ = np.cumsum(ar[ry_, rx_][o2_])
                        n2_ = min(int(np.searchsorted(c2_, need_)) + 1, o2_.size)
                        core[ry_[o2_[:n2_]], rx_[o2_[:n2_]]] = True
            del labc_
            if a.support_taper > 0:   # v23 (R121-1/R121-3): the plateau/rough support taper, plateau-core guarded
                st_guard_km2, st_half_w2 = _plateau_guard_km(core, dyl, dxl)
                st_eff_km2 = min(a.support_taper, st_guard_km2)
                core, st_chg2 = _sdf_taper_mask(core, st_eff_km2, dyl, dxl, clip=cells)
                support_taper_reports.append(dict(site="island_core", body=int(b_), nominal_km=a.support_taper,
                                                   half_width_km=round(st_half_w2, 2), guard_km=round(st_guard_km2, 2),
                                                   eff_km=round(st_eff_km2, 3), changed_px=st_chg2))
            n_blk = int(ndimage.label(core, np.ones((3, 3), bool))[1])
            # the shoulder (varied along the rim), the coastal lowland, the coastal taper
            dcore = ndimage.distance_transform_edt(~core, sampling=(dyl, dxl))
            nr = isl_noise18(m.shape, (max(10.0, 0.4 * R_i),), pxl, "rim", *key_)
            Wsx = W_s * (1.0 - 0.5 * TX["rimv"] + TX["rimv"] * np.clip(0.5 + nr / 5.0, 0.0, 1.0))
            S = 1.0 - smoothstep(dcore / np.maximum(Wsx, 1e-3))
            if a.island_contract_region_taper and dreg19 is not None:   # v20: the plateau falls to a region as to the coast
                S = S * smoothstep(dreg19 / max(W_off, 1e-3))
            lowf = float(rng18.uniform(ISL18_LOW[0], ISL18_LOW[1]))
            nl_ = isl_noise18(m.shape, (12.0,), pxl, "lowland", *key_)
            low = lowf * smoothstep(dco / max(2.0 * pxl, 0.5 * W_s)) * (0.8 + 0.2 * nl_)
            Wc = max(ISL18_COAST_PX * pxl, 0.35 * W_s)
            T_ = smoothstep(dco / Wc)
            ub = np.maximum(hcell * S, low) * T_
            nu = isl_noise18(m.shape, (24.0, 10.0, 4.0), pxl, "undulation", *key_)
            u_i = np.clip(ub * (1.0 + TX["u_amp"] * np.minimum(nu, 0.5) * S), 1e-3, None)
            nk = isl_noise18(m.shape, (16.0, 8.0, 4.0), pxl, "lithology", *key_)
            kl_ = float(np.clip((ISL18_LREF / max(L, 1.0)) ** ISL18_LBETA, ISL18_LCLIP[0], ISL18_LCLIP[1]))   # the texture independent of the plateau height (R100-3)
            k_i = kl_ * (TX["k_edge"] + (TX["k_core"] - TX["k_edge"]) * S) * np.exp(TX["k_amp"] * nk)   # a resistant plateau top (the R99 caprock precedent), softer rim and lowland
            acc_i = TX["acc_edge"] + (TX["acc_core"] - TX["acc_edge"]) * S
            Lc = L * hcell
            zr_ = z_rec[sl].astype(np.float64)
            mem_ = np.clip(ub / np.maximum(hcell, 1e-6), 0.0, 1.0)
            tm_ = zr_ + np.maximum(Lc - zr_, 0.0) * mem_
            tp_ = np.maximum(Lc, zr_ + 5.0)
            prev_t = upl_type[sl][cells]
            took = dict(fjord=int((prev_t == 1).sum()), lone_cluster=int((prev_t == 2).sum()), other_upland=int(((prev_t > 2)).sum()))
            su = u[sl]; su[cells] = u_i[cells].astype(np.float32)
            sk = k[sl]; sk[cells] = k_i[cells].astype(np.float32)
            sa = acc[sl]; sa[cells] = acc_i[cells].astype(np.float32)
            sd = dm[sl]; sd[cells] = TX["dm"]
            sf = family[sl]; sf[cells] = 1
            sz = zs[sl]; sz[cells] = (z_rec[sl] + noise5[sl])[cells]
            st_ = upl_type[sl]; st_[cells] = 3
            sg_ = upl_group[sl]; sg_[cells] = ISL18_GROUP0 + b_
            sm_ = upl_mean[sl]; sm_[cells] = tm_[cells].astype(np.float32)
            sp_ = upl_peak[sl]; sp_[cells] = tp_[cells].astype(np.float32)
            sc2 = ceiling[sl]; sc2[cells] = sp_[cells]
            ac_cells = float(ar[cells].sum()); ac_core = float(ar[core].sum())
            stamp_px = int((m & (rng_c[sl] | lone_c[sl])).sum())
            rid19 = sorted(set(np.unique(upl_group[sl][reg19]).tolist())) if reg19.any() else []
            cyc, cxc = [int(round(v_)) for v_ in (ic18["st"][b_]["cy"], ic18["st"][b_]["cx"])]
            ic_rows.append(dict(body=b_, gazetteer_id=r_.get("gazetteer_id"), name=r_.get("name"), size_bin=r_.get("size_bin"), area_km2=round(A_i, 1),
                                area_km2_inventory=r_.get("area_km2"), px=int(m.sum()), cells=int(cells.sum()), stamp_px=stamp_px, texture=tex,
                                plateau_class_m=cls_m, top_inventory_m=L0, level_m=round(L, 1), block_levels_m=[round(L * float(h_), 1) for h_ in hb],
                                cover_target=cover, cover_designed=round(ac_core / A_i, 3), cover_designed_of_cells=round(ac_core / max(ac_cells, 1e-9), 3),
                                core_design_share=round(A_core / A_i, 3), core_capped=bool(A_tgt < A_core - 1e-6), blocks=nb, core_components=n_blk, core_specks_dropped=n_drop,
                                centres_yx=[[int(c_[0] + sl[0].start), int(c_[1] + sl[1].start)] for c_ in centres],
                                shoulder_km=round(W_s, 1), off_coast_km=round(W_off, 1), coast_taper_km=round(Wc, 1), lowland_frac=round(lowf, 3),
                                k_core=TX["k_core"], k_edge=TX["k_edge"], k_level_factor=round(kl_, 3), k_amp=TX["k_amp"], u_amp=TX["u_amp"], acc_core_km2=TX["acc_core"], acc_edge_km2=TX["acc_edge"], d_mult=TX["dm"], survival_assumed=TX["surv"],
                                upl_group=ISL18_GROUP0 + b_, took_upland_cells=took, centroid_yx=[cyc, cxc],
                                region_px=int(reg19.sum()), regions=[int(g_) - REGION_GROUP0 for g_ in rid19],
                                bbox_yxyx=[sl0[0].start, sl0[1].start, sl0[0].stop, sl0[1].stop], override_note=r_.get("override_note"),
                                seed_keys=[slug, "uplift_field_v18", "island_contract"] + key_))
            del dco, score, core, dcore, nr, Wsx, S, nl_, low, T_, hcell, ub, nu, u_i, nk, k_i, acc_i, Lc, zr_, mem_, tm_, tp_, ar, m, cells
        cnt_ = {t_: sum(1 for r_ in ic_rows if r_["texture"] == t_) for t_ in ("busy", "medium", "low")}
        nn_ = max(len(ic_rows), 1)
        lv_ = np.array([r_["level_m"] for r_ in ic_rows]) if ic_rows else np.zeros(1)
        cvd_ = np.array([r_["cover_designed"] for r_ in ic_rows]) if ic_rows else np.zeros(1)
        lm_ = [r_ for r_ in ic_rows if r_["size_bin"] in ("large", "massive")]
        if ic18["rep"].get("plain_kept"):   # v20: the plain-kept bodies as v17's island loop built them
            for e_ in ic18["rep"]["plain_kept"]["list"]:
                sl_ = objs18[e_["body"] - 1]; mb_ = lab18[sl_] == e_["body"]
                e_["v17_island_cells"] = int((mb_ & (upl_type[sl_] == 3) & (upl_group[sl_] == 20000 + int(e_["v17_component"]))).sum())
                e_["px"] = int(mb_.sum())
        icon_rep = dict(ic18["rep"], constants=dict(group0=ISL18_GROUP0, max_m=ISL18_MAX_M, jitter=ISL18_JIT, shoulder_frac=ISL18_SH_FRAC, shoulder_km=list(ISL18_SH_KM),
                                                    core_max=ISL18_CORE_MAX, core_min=ISL18_CORE_MIN, design_max=ISL18_DESIGN_MAX, k_level=[ISL18_LREF, ISL18_LBETA, list(ISL18_LCLIP)], block_blend=ISL18_BLEND, block_levels=list(ISL18_HB), lowland=list(ISL18_LOW), coast_px=ISL18_COAST_PX,
                                                    lake_share=ISL18_LAKE_SHARE, texture=ISL18_TEX, lc_k=a.lc_k),
                        keep_fjord=bool(a.island_contract_keep_fjord), lake_islands_included=bool(a.island_contract_lake_islands),
                        built=len(ic_rows), skipped=ic_skip, texture_count=cnt_, texture_share={t_: round(c_ / nn_, 3) for t_, c_ in cnt_.items()},
                        texture_area_share={t_: round(sum(r_["area_km2"] for r_ in ic_rows if r_["texture"] == t_) / max(sum(r_["area_km2"] for r_ in ic_rows), 1e-9), 3) for t_ in cnt_},
                        level_m_min_p50_max=[round(float(lv_.min()), 1), round(float(np.median(lv_)), 1), round(float(lv_.max()), 1)],
                        cover_designed_min_p50_max=[round(float(cvd_.min()), 3), round(float(np.median(cvd_)), 3), round(float(cvd_.max()), 3)],
                        large_massive_by_class={str(int(c_)): sum(1 for r_ in lm_ if r_["plateau_class_m"] == c_) for c_ in sorted({r_["plateau_class_m"] for r_ in lm_})},
                        cells=int(sum(r_["cells"] for r_ in ic_rows)), took_fjord_cells=int(sum(r_["took_upland_cells"]["fjord"] for r_ in ic_rows)),
                        took_lone_cluster_cells=int(sum(r_["took_upland_cells"]["lone_cluster"] for r_ in ic_rows)),
                        region_taper_v20=bool(a.island_contract_region_taper), v17_components_skipped=ic17_skip, seconds=round(_t18.perf_counter() - t18, 1), list=ic_rows)
        icon_rep["regions_first_v19"] = dict(order="v17 islands (contract islands skipped) -> canyons -> regions -> contract -> pass cols",
                                             region_cells_on_contract_islands=int(sum(r_["region_px"] for r_ in ic_rows)),
                                             islands_with_regions=[(r_["body"], r_["name"], r_["region_px"], r_["regions"]) for r_ in ic_rows if r_["region_px"]])
        upl_rep["island_contract_v18"] = icon_rep
        print("v18 island contract:", {k_: v_ for k_, v_ in icon_rep.items() if k_ not in ("list", "constants", "lake_islands", "unmatched_partition_bodies", "v17_components_skipped", "plain_kept")}, flush=True)
        if icon_rep.get("plain_kept"):
            print("v20 plain kept:", {k_: v_ for k_, v_ in icon_rep["plain_kept"].items() if k_ not in ("list", "not_in_pool")}, flush=True)
    # ---- v10: passes inside raised uplands become plateau cols (R94/R95 consequence; ADQ)
    pass_col = np.zeros((H, W), bool)
    if a.release_upland_passes and (upl_type > 0).any():
        upm_ = upl_type > 0
        near_ = ndimage.binary_dilation(upm_, np.ones((3, 3), bool), PASS_NEAR_PX)
        lab_p, n_p = ndimage.label(cls == 7, np.ones((3, 3), bool))
        ids_ = np.unique(lab_p[near_ & (lab_p > 0)])
        ids_ = ids_[ids_ > 0]
        if ids_.size:
            pc_ = np.isin(lab_p, ids_)
            _, (ny_, nx_) = ndimage.distance_transform_edt(~upm_, return_indices=True)
            for arr_ in (u, k, acc, dm, family, upl_type, upl_group, upl_mean, upl_peak, ceiling):
                arr_[pc_] = arr_[ny_[pc_], nx_[pc_]]
            zs[pc_] = (z_rec + noise5)[pc_]
            protect[pc_] = False
            outlets[pc_] = False
            pass_col = pc_
            del ny_, nx_
        upl_rep['passes_released_as_cols'] = dict(px=int(pass_col.sum()), components=int(ids_.size), near_px=PASS_NEAR_PX,
                                                  note='R94/R95 consequence: a pass inside a raised upland is a col on the plateau (R15-8); ADQ')
    upl_all = (upl_type > 0)
    lem_extra = lem_extra | upl_all
    u[upl_all] = np.clip(u[upl_all], 1e-4, None)
    upl_rep["upland_px"] = int(upl_all.sum())
    print("v9 uplands:", {k_: (v_ if not isinstance(v_, dict) else {kk: vv for kk, vv in v_.items() if kk != "list"}) for k_, v_ in upl_rep.items()})
    fb_rep = None
    if a.family_blend_km > 0:   # v23 (D40/F107): blend the per-cell param fields across the (warped) family
        blend_mask = (~protect) & (~mtn_all) & (upl_type == 0)   # never across stamps / lones / lakes / coast / uplands
        s_bl = 0.5 * (dy + dx); sg_bl = a.family_blend_km / max(s_bl, 1e-6)
        fb_before = dict(acc=acc.copy(), dm=dm.copy(), k=k.copy(), zs=zs.copy())
        for fld in (acc, dm, k, zs):
            blur = ndimage.gaussian_filter(fld.astype(np.float64), sg_bl)
            fld[:] = np.where(blend_mask, blur, fld).astype(fld.dtype)
        prot_chk = protect | mtn_all | (upl_type > 0)
        if not (np.array_equal(acc[prot_chk], fb_before["acc"][prot_chk]) and np.array_equal(dm[prot_chk], fb_before["dm"][prot_chk])
                and np.array_equal(k[prot_chk], fb_before["k"][prot_chk]) and np.array_equal(zs[prot_chk], fb_before["zs"][prot_chk])):
            raise SystemExit("REFUSED v23: the family blend touched a protected / authored / upland cell")
        fb_rep = dict(km=a.family_blend_km, sigma_px=round(sg_bl, 3), blend_px=int(blend_mask.sum()),
                      mean_abs_change=dict(acc_crit_km2=round(float(np.mean(np.abs(acc[blend_mask] - fb_before["acc"][blend_mask]))), 4) if blend_mask.any() else None,
                                           d_mult=round(float(np.mean(np.abs(dm[blend_mask] - fb_before["dm"][blend_mask]))), 4) if blend_mask.any() else None,
                                           k_mult=round(float(np.mean(np.abs(k[blend_mask] - fb_before["k"][blend_mask]))), 4) if blend_mask.any() else None,
                                           z_start_m=round(float(np.mean(np.abs(zs[blend_mask] - fb_before["zs"][blend_mask]))), 3) if blend_mask.any() else None))
        print("v23 family-blend (D40/F107):", {k_: v_ for k_, v_ in fb_rep.items()}, flush=True)
        del fb_before
    sbr_rep = None
    if a.stamp_base_rise is not None:   # v24 (R129/D47, builder_D47FIX): off = v23 bit-exact (this whole block never runs)
        sbr_cfg = parse_stamp_base_rise_set(a.stamp_base_rise)
        sbr_stamp = rng_c | lone_c
        sbr_upland_src = (upl_type != 0) & (~sbr_stamp) & (~water_)
        if not sbr_stamp.any():
            sbr_rep = dict(enabled=True, config=sbr_cfg, note="no range/lone stamp cells on this sheet", components=[])
        elif not sbr_upland_src.any():
            sbr_rep = dict(enabled=True, config=sbr_cfg, components=[], stamp_px=int(sbr_stamp.sum()),
                           touched_px=0, untouched_px=int(sbr_stamp.sum()),
                           note="no upl_type!=0 cell on this sheet (no --fjord-regions/--lone-uplands/--island-uplands/--regions/--island-contract upland was built on it) -- every stamp left bit-exact")
        else:
            sbr_dist_km, (sbr_jy, sbr_jx) = ndimage.distance_transform_edt(~sbr_upland_src, sampling=(dy, dx), return_indices=True)
            sbr_rise_src = np.zeros((H, W), np.float64)
            sbr_rise_src[sbr_upland_src] = np.maximum(ceiling[sbr_upland_src].astype(np.float64) - z_rec[sbr_upland_src].astype(np.float64), 0.0)
            sbr_rise_nn = sbr_rise_src[sbr_jy, sbr_jx]
            sbr_s = 0.5 * (dy + dx)
            sbr_sigma_px = sbr_cfg["smooth_km"] / max(sbr_s, 1e-6)
            sbr_rise_smooth = ndimage.gaussian_filter(sbr_rise_nn, sbr_sigma_px)
            sbr_near = sbr_stamp & (sbr_dist_km <= sbr_cfg["radius_km"])
            sbr_far = sbr_stamp & ~sbr_near
            sbr_rise_nom = np.where(sbr_near, np.maximum(sbr_rise_smooth, 0.0), 0.0)
            HARD_CAP_M = 8424.0   # R135-1 ("option 3"): the ONLY cap -- the planetary limit (gravity relief ceiling x1.10 illiriac; CEAROI_V3_CONSTANTS.md "Relief ceiling (v3)", author-locked 2026-09-16). R22 tiers / range-type ceilings / the island contract are NOT reintroduced as caps (R135-1 p2).
            sbr_zs_old = zs.astype(np.float64)
            sbr_ceil_old = ceiling.astype(np.float64)
            sbr_ceil_new = np.where(sbr_ceil_old >= HARD_CAP_M, sbr_ceil_old, np.minimum(sbr_ceil_old + sbr_rise_nom, HARD_CAP_M))   # never lowers a cell already at/above the hard cap
            sbr_applied = sbr_ceil_new - sbr_ceil_old   # R135-1 p3: the SAME delta (post hard-cap-clip) raises the base AND the summit -- relief/prominence (R100-5) is never squashed by this pass; only the planetary limit can reduce the realized rise below nominal
            sbr_zs_new = np.minimum(sbr_zs_old + sbr_applied, HARD_CAP_M)   # safety clip only -- zs_old <= ceiling_old already (pre-existing invariant) makes this a no-op in practice
            sbr_margin = sbr_cfg["margin_m"]
            sbr_cap_bind = sbr_near & (sbr_rise_nom > 1e-6) & (sbr_applied < sbr_rise_nom - 1e-6)   # R135-1 p4: the planetary limit actually binding (expected rare; reported exactly, not silently absorbed)
            sbr_forgone = np.where(sbr_cap_bind, sbr_rise_nom - sbr_applied, 0.0)   # metres of nominal rise NOT realized because 8,424 m bound
            sbr_near_cap = sbr_near & (sbr_rise_nom > 1e-6) & ((HARD_CAP_M - sbr_ceil_new) <= sbr_margin) & ~sbr_cap_bind   # [PROPOSED] reading of "margin" under R135-1: v24's margin-COMPRESSION mechanism is retired (no second, lower cap); margin now only flags cells risen to within margin_m of 8,424 m (informational, not a gate)
            zs = np.where(sbr_stamp, sbr_zs_new, zs).astype(np.float32)
            ceiling = np.where(sbr_stamp, sbr_ceil_new, ceiling).astype(np.float32)
            lone_target = np.where(lone_c, ceiling, lone_target).astype(np.float32)
            sbr_risen_mask = sbr_applied > 1e-6
            sbr_above25_before = sbr_ceil_old >= 2500.0; sbr_above25_after = sbr_ceil_new >= 2500.0   # R135-1(4)/R112 habitability note: [PROPOSED] 2,500 m / 3,000 m ice-line reading, measured on this stage's TARGET field (ceiling) -- the driver's final carved surface may differ
            sbr_above30_before = sbr_ceil_old >= 3000.0; sbr_above30_after = sbr_ceil_new >= 3000.0
            sbr_newly25 = sbr_risen_mask & sbr_above25_after & ~sbr_above25_before
            sbr_newly30 = sbr_risen_mask & sbr_above30_after & ~sbr_above30_before
            sbr_lab, sbr_n = ndimage.label(sbr_stamp, np.ones((3, 3), bool))
            sbr_ids = np.arange(1, sbr_n + 1)
            sbr_size_c = ndimage.sum(np.ones((H, W), np.uint8), sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_far_c = ndimage.sum(sbr_far, sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_risen_c = ndimage.sum(sbr_risen_mask, sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_capbind_c = ndimage.sum(sbr_cap_bind, sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_nearcap_c = ndimage.sum(sbr_near_cap, sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_newly25_c = ndimage.sum(sbr_newly25, sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_newly30_c = ndimage.sum(sbr_newly30, sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_total30after_c = ndimage.sum(sbr_above30_after, sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_lab_r = sbr_lab[sbr_risen_mask]; sbr_val_r = sbr_applied[sbr_risen_mask]
            sbr_order = np.argsort(sbr_lab_r, kind="stable")
            sbr_lab_rs = sbr_lab_r[sbr_order]; sbr_val_rs = sbr_val_r[sbr_order]
            sbr_lo = np.searchsorted(sbr_lab_rs, sbr_ids); sbr_hi = np.searchsorted(sbr_lab_rs, sbr_ids, side="right")
            sbr_yy, sbr_xx = np.nonzero(sbr_stamp)
            sbr_lat_vals, _ = SG.sheet_geom(slug).latlon(sbr_yy.astype(np.float64), sbr_xx.astype(np.float64))
            sbr_lat = np.full((H, W), np.nan, np.float64); sbr_lat[sbr_yy, sbr_xx] = sbr_lat_vals
            sbr_components = []
            for sbr_i, sbr_cid in enumerate(sbr_ids):
                sbr_vals = sbr_val_rs[sbr_lo[sbr_i]:sbr_hi[sbr_i]]
                sbr_cy, sbr_cx = ndimage.center_of_mass(sbr_lab == sbr_cid)
                sbr_cmask = sbr_lab == sbr_cid
                sbr_csize = float(sbr_size_c[sbr_i]) if sbr_size_c.size else 0.0
                sbr_lat_c = sbr_lat[sbr_cmask]; sbr_lat_c = sbr_lat_c[np.isfinite(sbr_lat_c)]
                sbr_components.append(dict(comp_id=int(sbr_cid), size_px=int(sbr_size_c[sbr_i]),
                    near_upland_px=int(sbr_size_c[sbr_i] - sbr_far_c[sbr_i]), far_no_neighbor_px=int(sbr_far_c[sbr_i]),
                    risen_px=int(sbr_risen_c[sbr_i]), median_rise_m=round(float(np.median(sbr_vals)), 2) if sbr_vals.size else 0.0,
                    max_rise_m=round(float(np.max(sbr_vals)), 2) if sbr_vals.size else 0.0,
                    cap_bind_px=int(sbr_capbind_c[sbr_i]), near_cap_px=int(sbr_nearcap_c[sbr_i]),
                    newly_above_2500m_px=int(sbr_newly25_c[sbr_i]), newly_above_2500m_share=round(float(sbr_newly25_c[sbr_i]) / sbr_csize, 4) if sbr_csize else 0.0,
                    newly_above_3000m_px=int(sbr_newly30_c[sbr_i]), newly_above_3000m_share=round(float(sbr_newly30_c[sbr_i]) / sbr_csize, 4) if sbr_csize else 0.0,
                    total_above_3000m_after_share=round(float(sbr_total30after_c[sbr_i]) / sbr_csize, 4) if sbr_csize else 0.0,
                    ice_line_flag=bool(sbr_csize and (float(sbr_newly30_c[sbr_i]) / sbr_csize) > 0.30),
                    lat_deg_mean=round(float(np.mean(sbr_lat_c)), 3) if sbr_lat_c.size else None,
                    lat_deg_min_max=[round(float(sbr_lat_c.min()), 3), round(float(sbr_lat_c.max()), 3)] if sbr_lat_c.size else None,
                    centroid_yx=[round(float(sbr_cy), 1), round(float(sbr_cx), 1)]))
            sbr_n_touched = int((sbr_risen_c > 0).sum()); sbr_n_untouched = int(sbr_n - sbr_n_touched)
            sbr_band_rep = []
            if sbr_risen_mask.any():
                sbr_lat_r = sbr_lat[sbr_risen_mask]; sbr_fin = np.isfinite(sbr_lat_r)
                if sbr_fin.any():
                    sbr_band_id = np.floor(sbr_lat_r[sbr_fin] / 5.0).astype(np.int64)
                    sbr_n25_r = sbr_newly25[sbr_risen_mask][sbr_fin]; sbr_n30_r = sbr_newly30[sbr_risen_mask][sbr_fin]
                    for sbr_b in sorted(set(sbr_band_id.tolist())):
                        sbr_bm = sbr_band_id == sbr_b
                        sbr_band_rep.append(dict(lat_band_deg=[int(sbr_b * 5), int(sbr_b * 5 + 5)], risen_px=int(sbr_bm.sum()),
                                                  newly_above_2500m_px=int(sbr_n25_r[sbr_bm].sum()),
                                                  newly_above_3000m_px=int(sbr_n30_r[sbr_bm].sum())))
            sbr_rep = dict(enabled=True, config=sbr_cfg, stamp_components=int(sbr_n), stamp_px=int(sbr_stamp.sum()),
                           near_upland_px=int(sbr_near.sum()), far_no_neighbor_px=int(sbr_far.sum()),
                           components_touched=sbr_n_touched, components_untouched_no_neighbor=sbr_n_untouched,
                           risen_px_total=int(sbr_risen_mask.sum()),
                           cap_bind_px_total=int(sbr_cap_bind.sum()),
                           cap_bind_components_total=int((sbr_capbind_c > 0).sum()) if sbr_n else 0,
                           cap_bind_forgone_m_median=round(float(np.median(sbr_forgone[sbr_cap_bind])), 2) if sbr_cap_bind.any() else 0.0,
                           cap_bind_forgone_m_max=round(float(np.max(sbr_forgone)), 2) if sbr_forgone.size else 0.0,
                           near_cap_px_total=int(sbr_near_cap.sum()),
                           median_rise_m_overall=round(float(np.median(sbr_applied[sbr_risen_mask])), 2) if sbr_risen_mask.any() else 0.0,
                           max_rise_m_overall=round(float(np.max(sbr_applied[sbr_risen_mask])), 2) if sbr_risen_mask.any() else 0.0,   # masked by sbr_risen_mask: sbr_applied is NaN at the ~58M non-stamp cells where the pre-existing ceiling sentinel is +inf (inf - inf), harmless there (never written to zs/ceiling/lone_target, which are all np.where(sbr_stamp, ...)-gated) but unmasked np.max would propagate the NaN into this one report field
                           newly_above_2500m_px_total=int(sbr_newly25.sum()), newly_above_3000m_px_total=int(sbr_newly30.sum()),
                           mean_px_area_km2=round(float(dy * dx), 4),
                           habitability_by_lat_band=sbr_band_rep,
                           cap_reading="R135-1 (\'option 3\', 2026-10-05): the ONLY cap is the planetary limit HARD_CAP_M = 8,424.0 m (gravity relief ceiling "
                                       "x1.10 illiriac; CEAROI_V3_CONSTANTS.md \'Relief ceiling (v3)\', author-locked 2026-09-16); ceiling_new = min(ceiling_old "
                                       "+ rise, 8424.0); lone_target is re-derived from the updated ceiling (tracks it exactly at every lone_c cell, as v24 "
                                       "already relied on); the SAME applied delta (post hard-cap-clip) raises zs, so relief/prominence (R100-5) is kept "
                                       "exactly even where the hard cap binds -- only the hard cap itself can reduce the realized rise below nominal "
                                       "(reported as cap_bind, expected near-zero on this sheet). R22 tiers / range-type ceilings / the island contract "
                                       "are NOT reintroduced as caps (R135-1 p2). [PROPOSED] \'margin\' no longer compresses anything -- v24\'s margin-below-"
                                       "the-old-cap compression is exactly the kind of extra cap R135-1 rejects; margin now only flags near_cap_px "
                                       "(risen within margin_m of 8,424 m without yet binding it), informational, not a gate. Habitability figures are "
                                       "measured on this stage\'s TARGET field (ceiling), not the driver\'s final carved surface; see the driver\'s own "
                                       "report for realized elevations.",
                           components=sbr_components)
            del sbr_dist_km, sbr_jy, sbr_jx, sbr_rise_src, sbr_rise_nn, sbr_rise_smooth, sbr_near, sbr_far, sbr_rise_nom
            del sbr_zs_old, sbr_ceil_old, sbr_ceil_new, sbr_applied, sbr_zs_new, sbr_margin, sbr_cap_bind, sbr_forgone, sbr_near_cap
            del sbr_risen_mask, sbr_above25_before, sbr_above25_after, sbr_above30_before, sbr_above30_after, sbr_newly25, sbr_newly30
            del sbr_lab, sbr_size_c, sbr_far_c, sbr_risen_c, sbr_capbind_c, sbr_nearcap_c, sbr_newly25_c, sbr_newly30_c, sbr_total30after_c
            del sbr_lab_r, sbr_val_r, sbr_order, sbr_lab_rs, sbr_val_rs, sbr_lo, sbr_hi, sbr_yy, sbr_xx, sbr_lat_vals, sbr_lat, sbr_band_rep
        print("v25 stamp-base-rise (D47/R135-1):", {k_: v_ for k_, v_ in sbr_rep.items() if k_ != "components"}, flush=True)
    del dwat
    out.mkdir(parents=True)
    extra16 = dict(region_m=region_m, region_id=region_id) if region_m is not None else {}   # v16: only with --regions
    source_fields = dict(u_shape=u, k_mult=k, z_start=zs, ceiling=ceiling, family=family,
                        protect=protect, outlets=outlets, glacial=glacial, acc_crit_km2=acc, d_mult=dm, fjord_intensity=fjord_int, lem_extra=lem_extra,
                        upl_type=upl_type, upl_group=upl_group, upl_mean=upl_mean, upl_peak=upl_peak, lone_target=lone_target, pass_col=pass_col, canyon_trunk=canyon_trunk, canyon_base=canyon_base, canyon_h=canyon_h, **extra16)
    source_report = []
    for manifest in a.source_support:
        source_support = SOURCE.load_pack(manifest, cls.shape)
        source_fields, report = SOURCE.rebase_stage_c(source_fields, z_rec, cls, source_support)
        source_report.append(report)
    if source_report:
        source_fields.pop("source_reference_m", None)  # rebuilt exactly from compact carry markers by consumers
    zs = source_fields["z_start"]
    np.savez_compressed(out / f"{slug}_uplift_field.npz", **source_fields)
    rep = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()),
               authority="R89 (ruled types + fronts); the author 2026-09-25 (carving varies by type, per-range seeds and directions); R85",
               inputs=dict(partition=part.name, ruled=Path(a.ruled).name, atlas=Path(a.atlas).name, v13=h13.name, ranges=rdir.name, extra=[str(e) for e in a.extra], fjord_zone=a.fjord_zone),
               carve_table=CARVE, hills=dict(acc=HILL_ACC, d=HILL_D, k=HILL_K), lone_acc="family CARVE area (v6)", noise_wl_km=NOISE_WL_KM,
               lone_reach_km=LONE_REACH_KM, seeds=dict(project=SEED, schema=SS.SEED_SCHEMA, keys=[slug, "uplift_field_v2", "carve", "<range id>"]),
               margins_R91=margin_rep, uplands_v9=upl_rep, counts=dict(range_px=int(rng_c.sum()), lone_px=int(lone_c.sum()), hill_px=int(hill_c.sum()),
                           family_px={FAMILY_NAME.get(int(f), str(int(f))): int(c) for f, c in zip(*np.unique(family[mtn_all], return_counts=True))}),
               ranges=table)
    rep["support_taper_v23"] = dict(nominal_km=a.support_taper, guard_frac=0.4, list=support_taper_reports) if a.support_taper > 0 else None
    rep["family_warp_v23"] = fw_rep
    rep["family_blend_v23"] = fb_rep
    rep["stamp_base_rise_v25"] = sbr_rep
    if source_report: rep["source_support"] = source_report
    (out / f"{slug}_uplift_table.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    f = max(1, int(np.ceil(max(H, W) / 900))); s = (slice(0, H, f), slice(0, W, f))
    def gray(v, lo_, hi_):
        g = np.clip((v - lo_) / max(hi_ - lo_, 1e-9), 0, 1); return (np.stack([g] * 3, -1) * 255).astype(np.uint8)
    pal = np.random.default_rng(1).integers(40, 230, (256, 3)).astype(np.uint8); pal[0] = (235, 235, 235)
    tiles = [("family", pal[np.where(mtn_all, family, 0)[s]]), ("u_shape", gray(u[s], 0, 1.1)),
             ("k_mult (log2; per-range seeded, directional)", gray(np.log2(np.maximum(k[s], 0.1)), -1.5, 2.0)),
             ("acc_crit km2 (0..20)", gray(acc[s], 0, 20)), ("d_mult (0.5..1.7)", gray(dm[s], 0.5, 1.7)),
             ("z_start", RD.render(zs[s], px * f, cls[s], lake_id[s]))]
    th_, tw_ = tiles[0][1].shape[:2]
    canvas = Image.new("RGB", (3 * (tw_ + 8), 2 * (th_ + 22) + 30), (250, 250, 250)); d = ImageDraw.Draw(canvas)
    d.text((6, 6), f"Stage C v2 {slug}: ruled families + fronts; carving varies by type (acc, D, directional K per range)", fill=(10, 10, 10))
    for i, (lab_, im) in enumerate(tiles):
        r_, c_ = divmod(i, 3); x0, y0 = c_ * (tw_ + 8), 30 + r_ * (th_ + 22)
        canvas.paste(Image.fromarray(im), (x0, y0 + 18)); d.text((x0 + 4, y0 + 3), lab_, fill=(10, 10, 10))
    canvas.save(out / f"{slug}_uplift_field_plate.png")
    print(json.dumps(rep["counts"])); print(len(table), "ranges")


if __name__ == "__main__":
    main()
