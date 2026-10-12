#!/usr/bin/env python3
"""
l3_glacial_v10.py (2026-10-09, builder cearoi-builder-sonnet5; R146-3 ordered fix) -- v9 + ONE change,
the per-feature npz key contract. v9 keys a control pair's dense centreline arrays by KIND ONLY
("trunk_centre_y"/"trunk_centre_x"/"trunk_centre_frac", or "trib_*"), so a control json listing more than
one feature of the same kind sharing one npz silently gives EVERY same-kind feature the SAME centreline
(latent since v5; never hit because every one of the 9,406 per-feature KT re-carve runs used a
single-feature control). v10: each feature's dense arrays may instead be stored under FID-PREFIXED keys,
"{id}__centre_y" / "{id}__centre_x" / "{id}__centre_frac" -- read in preference to the per-kind keys when
present. The per-kind keys remain the FALLBACK, used exactly as v9 used them, but ONLY when safe (at most
one feature of that kind in the whole control); if the fid-keyed arrays are absent AND more than one
feature of that kind shares the control, v10 REFUSES (SystemExit) rather than silently colliding -- the
exact v9 failure mode this patch exists to close, named explicitly in the error.
NULL PROOFS (see null_proof_v10.py, run against this file): (i) an OLD-STYLE single-feature pair (the
exact npz/json shape every one of the 9,406 completed per-feature runs used) produces byte-identical
z/touched arrays AND an identical control_carve_report.json to the installed, unmodified v9, for the same
inputs; (ii) a NEW-STYLE (fid-keyed) control with exactly ONE feature produces byte-identical output to
the SAME feature run old-style. Nothing else -- datum logic, width/depth interpolation, sculpt-domain
admission, the monotonicity pass, the U-trough profiler, the report schema -- is touched; v10's report
schema string is UNCHANGED from v9's ("cearoi_s13_control_carve_report_v3"), since nothing in the report
shape changed, only how the dense arrays are found.
l3_glacial_v9.py (2026-10-06, builder_GV8; the coordinator's completion round on v8 -- flags 1/2/3 from the v8
report, addressed together) -- v8 + three further opt-ins, all gated behind "datum": "receiving" (a feature
with no "datum" field, or "datum": "design", is UNCHANGED from v8/v7 in every one of these three):
(1) PER-STATION DEPTH: a station may now carry an optional "depth_m" alongside its existing "width_km". When
EVERY station of a receiving-datum feature carries "depth_m", the absolute floor target is interpolated per
dense point EXACTLY like width (np.interp on frac): ftarget = receiving_level_m - depth_dense, replacing v8's
single feature-wide scalar. A feature missing any station depth_m keeps v8's scalar behaviour exactly
(floor_depth_m_below_local_upland, constant). The backgrade itself (R136-2: 5 m per 8-15 km) is NOT computed
here -- it is a control-authoring concern (see builder_GV8/build_controls.py for how the acceptance/migration
fixtures' station depth_m values were derived from each feature's own r136_2c.backgrade_rate_m_per_km); this
producer only ever interpolates whatever depth_m values the control gives it, the same way it already
interpolated width_km.
(2) SCULPT-DOMAIN ADMISSION FOR THE CONTROL ONLY: v8 (and v7, v5) require `ctrl_trunk &= sculpt`, the SAME
domain used by the native glacial pass -- which routinely excludes a drawn stroke's own mouth (the shore/lake
surface itself is not Stage-D mountain `dom`), so the authored depth at the mouth can be computed exactly
(builder_GV8's v8 report showed LP_trunk_771 hitting -35.2 m bit-for-bit) and still never reach the raster.
v9 widens the domain used for `ctrl_trunk` ONLY (the native trunk/the rest of `sculpt` is completely
untouched) to `sculpt | (ctrl_extra_domain & ~prot & ~lone_top)`, where `ctrl_extra_domain` is built PER
RECEIVING-DATUM FEATURE, strictly local to that feature's own dense centreline: for every dense point whose
baseline zD is at or below `receiving_level_m + mouth_admit_margin_m` ([PROPOSED] control-set key, default
5 m -- the "shore fringe"), a disk of that point's own interpolated width is stamped into `ctrl_extra_domain`.
KEPT exclusions (never overridden): `prot` (frozen/protected cells), `lone_top` (lone summit tops), every
OTHER feature's geometry (each feature stamps only around its own dense points) and every OTHER water body
(the stamp is geometrically local -- a narrow, width-sized disk around points that are already on this one
feature's own authored stroke, per R136-1's shoreline-termination rule -- not a lookup against a lake/sea ID
raster, which this scope does not build; flagged as an assumption, not a proof). OVERRIDDEN exclusions
(only inside an admitted disk, only for this feature's own `ctrl_trunk`): the `dom` / class-8,9 / fjord-
district-plain-12 membership tests that `sculpt` otherwise requires.
(3) MOUTH-ZONE RCAP OVERRIDE, A [PROPOSED] FLAG, OFF BY DEFAULT: --control-set authored_floor_zone_km=N (0 =
off = v8 behaviour exactly). For a trunk_valley feature only, within N km of arc length from its own mouth
(frac=0, using the feature's own "length_km_measured" if present -- silently inapplicable without it,
flagged not forced), `control_rcap x relief10` is replaced by +inf for the floor-target computation alone
(both the initial cap and the later monotonicity cap_allow): the authored absolute depth may be reached in
full there even where the relief cap would otherwise have bound it. The U-trough WALL PROFILER
(`_v7_profile`, below) is completely unchanged -- it only ever consumes whatever floor value it is given, the
same way it always has; this flag changes no shape-of-the-walls code, only how deep the floor itself is
allowed to go in the authored mouth zone. The integrator/author choose the value (or leave it off) by eye.
(5) control_carve_report.json's schema bumps to "cearoi_s13_control_carve_report_v3" (the two new additive
keys, both omitted when unused exactly like v8's datum_summary: "v9_mouth_domain_admitted_px" and nothing
else structural changes). NULL PATHS: v9 == v8 == v7 bit-exact on the z/touched arrays whenever --control is
omitted, or given with no "datum" field anywhere -- PROVEN, not assumed (see the acceptance report). The
control_carve_report.json's "schema" string always reads v3 now (an intentional, documented exception to
byte-exactness on that one file, per item 5 above), exactly as v8's own "producer"/"generation" fields were
never claimed byte-identical either.
l3_glacial_v8.py (2026-10-05, builder_GV8; R136-2 datum fix, builder_RET Finding B) -- v7 + one opt-in per-feature
control field: a feature with "datum": "receiving" and a numeric "receiving_level_m" now targets its floor
ABSOLUTE: ftarget = receiving_level_m - floor_depth_m_below_local_upland (the SAME scalar depth v7 always read;
only the datum it is read FROM changes -- constant per feature, as v7's own scalar already was), instead of
v7's local_upland_D (a 30 km gaussian on zD) - fdepth. R136-2 (the author, 2026-10-05): "a feature meets its
receiving water AT that water's level at the junction" -- sea 0.0 m, a lake's sampled surface for lake-draining,
a channel's local stepped level for channel-bank. v7's smoothed-upland datum is equivalent near low-relief sea
coasts but puts a lake-draining target ABOVE ground in a mountain-ringed basin (LP_trunk_771: the author's own
84.5 m lake level minus its 119.7 m design depth = -35.2 m, never approached by v7 -- builder_RET's Finding B).
Every other v7 mechanism is UNCHANGED: the relief cap (control_rcap x relief10 -- engine physics, builder_RET's
Finding A, NOT touched or weakened here), the pointwise-min combine with the native trunk, the per-feature
monotone running minimum, width stations, the elementwise z=min(...) combine. A feature with no "datum" key
(or "datum": "design") reads EXACTLY as v7 did -- per-station depth (backgrading along the reach) stays OUT
OF SCOPE, matching v7's existing one-scalar-per-feature contract (R136-2's 5 m per 8-15 km backgrade is not
implemented here; flagged for the author/integrator, not invented). Per-feature receiving-datum use is
recorded in control_carve_report.json's new, ADDITIVE "datum_summary" key, present only when at least one
feature in the run actually used "datum": "receiving" -- every other key of the schema v2 report is produced
by code paths byte-identical to v7's. NULL PATHS (both proven bit-exact on a real window, not assumed):
(1) --control given, no feature has a "datum" field -- byte-identical z/touched arrays AND byte-identical
report.json/control_carve_report.json to v7 (datum_summary never added, because it is never populated);
(2) no --control at all -- v7/v5 bit-exact (this patch touches nothing outside the `if a.control:` block).
Divides are still not handled here (Stage C's z_target matter, per the plan).
l3_glacial_v7.py (2026-10-04, builder_G7; S13 plan r2 Sec4.1c -- the ONE fix round on v6's three gaps) -- v5 + one
opt-in: --control <control_design.npz> [--control-set "k=v;..."]. v7 keeps v6's mechanism (the control graph's
trunk+tributary centrelines join the glaciated-trunk carving) but fixes three things v6's acceptance run found:
(1) the U-trough profiler now runs TWICE -- native trunk only, control trunk only -- and the two surfaces are
combined by a POINTWISE MIN (not a pre-profile trunk/floor merge), so a control cell with a shallow target can
no longer erase a deeper native carve nearby; (2) control trunk floors get their OWN relief cap, --control-set
control_rcap [PROPOSED 0.7], separate from v5's native 0.35/fjord_rcap cap; (3) the capped control floor is
made monotone (a running minimum) along each control feature's own downstream direction, bounded by
--control-set mono_max_extra_m [PROPOSED 50], with any residual uphill step reported, not hidden. v5's own
U-trough profiler, overdeepening-relief cap, hanging-tributary behaviour, cirques, infill and gates otherwise
run completely UNCHANGED. Divides are NOT handled here (Stage C's z_target matter, per the plan). Writes
<out>/control_carve_report.json (schema v2) when --control is given. Without --control every line of v5 runs
unchanged -- the null path is v5 bit-exact (proven on a real window, not assumed; neither `trunk` nor `deep`,
v5's own native arrays, is ever reassigned by this patch).
l3_glacial_v5.py (2026-10-01, agent_K; Stage H, R112-2 / ADQ-162) -- v4 + three opt-in world-island options: --ice-limit-band
LO,HI (a seeded terminus per glacier inside the band; no carving below it), --troughs follow (troughs widen the existing
valleys), --cirques open (amphitheatres at the heads of existing valleys, open downslope, varied, coalescing). With none of
them every sheet == v4.
l3_glacial_v4.py (2026-10-01, agent_K; Stage H) -- v3 with the districts loader v2 (+ the sparse generation v11 that
carries the world-island sheets); every other sheet == v3.
l3_glacial_v3.py (2026-09-29, agent_J) -- v2 with the sheet geometry through cearoi_s12_sheet_geom_v1 (the window's frame and
the mean steps from the adapter), so Polnaria (the azeq sheet) runs; the ten sheets == v2 bit-exact.

l3_glacial_v2.py -- v1 with the fjord-family trough geometry as parameters (--fjord-w0/-wmax/-g0/-gmax/-rcap; the
fjord calibration, R93-1) and the created (not total) depth on the trough-lake candidates.

l3_glacial_v1.py -- Stage E, the glacial pass (architecture §E; ADQ-83 (a) accepted in R85: glacial sculpture where the
district is flagged glacial OR the range crest sits above the local snowline; scope re-read after climate pass 3).
Declared as LANDFORM GEOMETRY, not ice physics; every number is a candidate judged on the plates.

    python l3_glacial_v1.py --slug lp --field <Stage C dir> --lem <Stage D dir> --out <new dir>

1. SOURCES (ice accumulation areas), inside the sculpt domain (the Stage D domain + unprotected valley/pass-corridor
   cells + unprotected plain cells of fjord-coast district blocks, so fjord troughs reach the coast):
     - the R33-1 glacial overlay blocks (glacial_overlay_20260920_v1: LP's selected cold-latitude chunks + E038);
     - the fjord (8) and old-glaciated (17) families;
     - the snowline proxy (PROVISIONAL until pass 3): L8 p2d peak SWE >= SWE_G mm on the Stage D surface's mountain cells.
2. GLACIATED TRUNKS: on the Stage D surface's D8 network, cells whose ice-source catchment acc_g >= A_G0 km2 and whose
   catchment is at least half ice source (valley glaciers descend from the sources until the share falls below 1/2).
3. OVERDEEPENING: trunk floors lowered by min(G_MAX, G0 (acc_g / A_G0)^0.3), never more than 35% of the local 10-km relief.
4. U-TROUGHS: every cell within the half-width w = W0 (acc_g / A_G0)^0.3 km (<= W_MAX) of its nearest trunk cell is
   re-profiled toward the trunk floor f: z' = f + (z - f) * max(0, (t - FF) / (1 - FF)), t = d / w (flat floor FF w,
   walls steepening to the trough shoulder, continuous at t = 1); only lowering. Tributary troughs are not regraded to the
   deepened trunk, so they HANG where the trunk was overdeepened.
5. CIRQUES at the trunk heads at or above CIRQUE_MIN_M: bowls of radius R_C km, floor D_C m (+-3% seeded) below the head, z' = h + (z - h) (d / R_C)^2.
   Arêtes are below the native pixel (~2 km) and are not drawn (declared).
6. INFILL: the closed basins the pass creates (overdeepenings, cirque tarns) are filled to their sills (sediment flats;
   capped at the pre-pass height); their footprints are listed as TROUGH-LAKE CANDIDATES for the author (new water bodies
   are the author's call, R84-4 spirit) -- not added to the partition.
7. Protected cells, lone summits (the 0.5-m top set) and every cell outside the sculpt domain are bit-exact.
Outputs <slug>_glacial.npy (heights), <slug>_glacial_touched.npy (bool), candidates.json, report.json, plate.
v7 (--control given) additionally writes control_carve_report.json (schema v2: per-feature and per-station
relief-cap bindings, monotonicity corrections and residual uphill steps, corridor cell counts, the Gap #1
pointwise-min cell counts).
"""
import argparse
import json
import time
from datetime import date
from pathlib import Path
import sys as _carrand_sys
_carrand_sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "v3_new_world/modeling/scripts"))

_carrand_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import carrand_receiving_seals_v3 as RECEIVING_SEALS
import carrand_control_pack_v1 as CONTROL_PACK

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_s12_sheet_geom_v1 as SGEO     # v3: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)
import cearoi_seeds_v1 as SS

import os as _os
PROJECT = Path(_os.environ["CEAROI_PROJECT"]) if _os.environ.get("CEAROI_PROJECT") else Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SEED = 20260918
BLOCK = 96
SWE_G = 1000.0         # mm peak SWE: the provisional snowline proxy (pass 3 re-reads the scope)
A_G0 = 25.0            # km2 ice catchment for a glaciated trunk
G0, G_MAX = 60.0, 350.0
W0, W_MAX = 2.0, 9.0   # km half-width
FF = 0.3
R_C, D_C = 2.5, 110.0  # km, m
CIRQUE_MIN_M = 500.0   # cirques only at heads at or above this height (declared)
# v5 (R112-2), used only by the opt-in options
TAPER_M = 400.0                         # the deepening / width taper above a glacier's terminus (m)
TF_MIN, TF_K = 10.0, 1.5                # --troughs follow: deepening <= TF_MIN + TF_K x the valley's own depth (m)
TF_VD_MIN = 12.0                        # --troughs follow: a trunk cell is glaciated only in a valley >= 12 m deep (within 1 cell)
TF_MIN_CELLS = 8                        # --troughs follow: ... and in a continuous valley piece of >= 8 trunk cells
CQ_VD_MIN, CQ_ABOVE_T = 25.0, 300.0     # --cirques open: a head with a valley >= 25 m deep nearby, >= 300 m above its terminus
CQ_R_KM, CQ_D_M, CQ_R_UP = (4.0, 7.0), (60.0, 160.0), 0.5
CQ_N = 16                               # --cirques open (without --troughs follow): the longest glaciers that carry an amphitheatre
TF_N = 16                               # --troughs follow: the longest glaciers kept whole (head to terminus); their heads carry the amphitheatres
CQ_VD_WALK, CQ_UP_KM = 10.0, 15.0      # --cirques open: walk up the valley from the trunk head while it is >= 10 m deep, <= 15 km


def blocks_to_px(blk, H, W):
    a = np.kron(blk, np.ones((BLOCK, BLOCK), blk.dtype))
    return np.pad(a, ((0, max(0, H - a.shape[0])), (0, max(0, W - a.shape[1]))), mode="edge")[:H, :W]


def network(z, geom, outlets, w=None):
    H, W = z.shape
    gyy = np.ascontiguousarray(geom["gyy"], np.float32).ravel(); gxy = np.ascontiguousarray(geom["gxy"], np.float32).ravel()
    gyx = np.ascontiguousarray(geom["gyx"], np.float32).ravel(); gxx = np.ascontiguousarray(geom["gxx"], np.float32).ravel()
    area = np.ascontiguousarray(geom["area_km2"], np.float64).ravel()
    seeds = np.ascontiguousarray(outlets)
    zf = E5.fill_epsilon(z.astype(np.float64), seeds, 1e-4, np.ones(8, np.float64), False)
    recv, dist = E5.steepest_receivers(zf, seeds.ravel(), gyy, gxy, gyx, gxx, H, W, False)
    order = np.argsort(zf, kind="stable").astype(np.int32)
    acc = np.zeros(H * W, np.float64)
    E5.accumulate_area(order, recv, area, acc)
    accg = None
    if w is not None:
        accg = np.zeros(H * W, np.float64)
        E5.accumulate_area(order, recv, area * w.ravel(), accg)
        accg = accg.reshape(H, W)
    return zf, recv, acc.reshape(H, W), accg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--field", required=True)
    ap.add_argument("--lem", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fjord-w0", type=float, default=W0)
    ap.add_argument("--fjord-wmax", type=float, default=W_MAX)
    ap.add_argument("--fjord-g0", type=float, default=G0)
    ap.add_argument("--fjord-gmax", type=float, default=G_MAX)
    ap.add_argument("--fjord-rcap", type=float, default=0.35)
    ap.add_argument("--ice-limit-band", default="", help="v5: LO,HI m -- a seeded terminus per glacier inside the band; no carving below it")
    ap.add_argument("--troughs", default="v1", choices=("v1", "follow"), help="v5: follow = troughs widen the existing valleys")
    ap.add_argument("--cirques", default="v1", choices=("v1", "open"), help="v5: open = amphitheatres at existing valley heads, open downslope")
    ap.add_argument("--control", default="", help="v7: path to a control_design.npz (plan Sec4.1c) -- its trunk+tributary centrelines join the glaciated trunk network via a post-profile pointwise min; without it, v5 bit-exact")
    ap.add_argument("--control-set", default="", help="v7: PROPOSED tuning keys, semicolon-separated, e.g. depth_mode=design;dmax_frac=1.0;wmax_frac=1.0;control_rcap=0.7;mono_max_extra_m=50")
    ap.add_argument("--receiving-bed-contract", action="store_true", help="Preserve receiving-datum submerged floors and admitted control domains; off retains v10.")
    ap.add_argument("--control-width-convention", choices=("legacy_radius", "full_width"), default="legacy_radius", help="Current physical widths require full_width; legacy_radius preserves older control interpretation.")
    ap.add_argument("--receiving-seal-contract", default=None, help="Exact opt-in receiving-only migration; requires matching source fields and control pack.")
    a = ap.parse_args()
    if a.receiving_seal_contract and (not a.receiving_bed_contract or a.control_width_convention != "full_width" or not a.control):
        raise SystemExit("REFUSED: seal migration requires receiving beds, full widths and exact control pack")
    slug, out = a.slug, Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    t0 = time.perf_counter()
    F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")
    lemrep = json.loads((Path(a.lem) / "report.json").read_text(encoding="utf-8"))
    y0w, x0w, hw, ww = lemrep["window"]
    sw = (slice(y0w, y0w + hw), slice(x0w, x0w + ww))
    prot, outl, fam = F["protect"][sw], F["outlets"][sw].copy(), F["family"][sw]
    part = lemrep["partition"]
    cls_f = np.load(RF / part / f"{slug}_partition.npz")["cls"]
    Hf, Wf = cls_f.shape
    cls = cls_f[sw]
    if (hw, ww) != (Hf, Wf):
        outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
    zD = np.load(Path(a.lem) / f"{slug}_lem.npy").astype(np.float64)
    dom = np.load(Path(a.lem) / f"{slug}_lem_domain.npy")
    H, W = zD.shape
    nt = SGEO.sheet_geom(slug, Hf, Wf)     # v3: the adapter (the ten sheets: v2's NativeTransform arithmetic; Polnaria: azeq)
    geom = nt.geom_grid(np.arange(y0w, y0w + H, dtype=np.float64), np.arange(x0w, x0w + W, dtype=np.float64))
    dy, dx = nt.mean_step_km(); step = 0.5 * (dy + dx)
    gyy_l = np.hypot(np.asarray(geom['gyy'], np.float64), np.asarray(geom['gxy'], np.float64))   # local N-S cell length (km)
    gxx_l = np.hypot(np.asarray(geom['gyx'], np.float64), np.asarray(geom['gxx'], np.float64))   # local E-W cell length (km)
    import cearoi_districts_loader_v2 as DL     # v4: + the Stage H generation v11 (sparse; every other sheet == v3)
    dfam = blocks_to_px(DL.load_districts(slug, purpose="terrain")["district"].astype(np.uint8), Hf, Wf)[sw]
    gpath = RF / "glacial_overlay_20260920_v1" / f"{slug}_glacial.npz"
    gflag = blocks_to_px(np.load(gpath)["glacial"].astype(np.uint8), Hf, Wf)[sw].astype(bool) if gpath.exists() else np.zeros((H, W), bool)
    swe = np.asarray(np.load(RF / f"l8_routing_20260924_v16_p2d_{slug}/{slug}_l8.npz", mmap_mode="r")["swe_peak_mm"][sw], np.float32)
    swe = np.nan_to_num(swe, nan=0.0)
    # ---- 1 sculpt domain and ice sources
    sculpt = (dom | (np.isin(cls, (8, 9)) & ~prot) | ((dfam == 8) & (cls == 12) & ~prot)) & ~prot
    lone_top = np.zeros((H, W), bool)
    lab_l, n_l = ndimage.label(cls == 5, np.ones((3, 3), bool))
    for i, sl in enumerate(ndimage.find_objects(lab_l), 1):
        if sl is None:
            continue
        m = lab_l[sl] == i
        zi = zD[sl]; top = zi[m].max()
        lone_top[sl] |= m & (zi >= top - 0.5)
    sculpt &= ~lone_top
    seal_release, seal_contract = RECEIVING_SEALS.from_fields(F, sw, cls, prot, lone_top, (y0w, x0w), a.receiving_seal_contract, a.control)
    src_flag = gflag & sculpt
    src_fam = np.isin(fam, (8, 17)) & sculpt
    src_swe = (swe >= SWE_G) & dom
    src = src_flag | src_fam | src_swe
    # ---- 2 glaciated trunks
    zf, recv, acc, accg = network(zD, geom, outl, src.astype(np.float64))
    trunk = sculpt & (accg >= A_G0) & (accg >= 0.5 * acc)
    v5 = dict(ice_limit_band=a.ice_limit_band or None, troughs=a.troughs, cirques=a.cirques)
    Tcell = None
    if a.ice_limit_band:                         # v5: a terminus per glacier (a tree of trunk cells, keyed by its lowest cell)
        lo_, hi_ = (float(v_) for v_ in a.ice_limit_band.split(","))
        rrv = recv.ravel(); trv = trunk.ravel(); zfr = np.asarray(zf).ravel()
        tid = np.nonzero(trv)[0]
        term = np.full(H * W, -1, np.int64)
        for i_ in tid[np.argsort(zfr[tid], kind="stable")]:       # downstream first
            r_ = rrv[i_]
            term[i_] = term[r_] if (r_ >= 0 and trv[r_]) else i_
        uniq = np.unique(term[tid])
        Tv = np.array([float(SS.rng(SEED, slug, "glacial_v5", "terminus", int(u_ // W), int(u_ % W)).uniform(lo_, hi_)) for u_ in uniq])
        Tm = np.full(H * W, np.inf); Tm[tid] = Tv[np.searchsorted(uniq, term[tid])]
        Tcell = Tm.reshape(H, W)
        n0 = int(trunk.sum())
        trunk = trunk & (zD >= Tcell)
        v5.update(glaciers=int(uniq.size), terminus_m_p10_p50_p90=[round(float(np.percentile(Tv, q_)), 1) for q_ in (10, 50, 90)] if uniq.size else None,
                  trunk_px_before_limit=n0, trunk_px_after_limit=int(trunk.sum()))
    rr = recv.ravel()
    tr = trunk.ravel()
    has_td = np.zeros(H * W, bool)
    idx = np.nonzero(tr & (rr >= 0))[0]
    has_td[rr[idx]] = True
    heads = trunk & ~has_td.reshape(H, W)
    # ---- 3 overdeepening (relative to the local 10-km relief)
    n10 = max(3, int(round(10.0 / step)) | 1)
    relief10 = ndimage.maximum_filter(zD, size=n10) - zD
    ratio = np.clip(accg / A_G0, 1.0, None)
    fjf = np.isin(fam, (8, 17))                                    # v2: fjord / old-glaciated trunks take the fjord set
    g0c = np.where(fjf, a.fjord_g0, G0); gmc = np.where(fjf, a.fjord_gmax, G_MAX); rcc = np.where(fjf, a.fjord_rcap, 0.35)
    deep = np.where(trunk, np.minimum(np.minimum(gmc, g0c * ratio ** 0.3), rcc * relief10), 0.0)
    del g0c, gmc, rcc
    vd = None
    if a.troughs == "follow" or a.cirques == "open":     # v5: the valleys' own depth (grey closing over a 3-cell disc)
        yy_, xx_ = np.mgrid[-3:4, -3:4]
        vd = ndimage.grey_closing(zD, footprint=(yy_ ** 2 + xx_ ** 2) <= 9) - zD
        vd[ndimage.binary_dilation(prot, iterations=2)] = 0.0       # a held hollow (a pit crater, the caldera) is no valley
    main_heads = []
    if a.troughs == "follow":
        # the glaciated trunk = (1) the TF_N LONGEST glaciers, whole (continuous U-troughs from the head to the terminus), and
        # (2) elsewhere only trunk cells IN an existing valley (>= TF_VD_MIN deep, in pieces >= TF_MIN_CELLS): on a barely cut
        # shield the rest of the D8 trunk net is straight radial lines a trough would comb, and short pieces read as dents
        n_t0 = int(trunk.sum()); trr = trunk.ravel()
        has_td = np.zeros(H * W, bool); idx = np.nonzero(trr & (rr >= 0))[0]; has_td[rr[idx]] = True
        glen = []
        for y0_, x0_ in zip(*np.nonzero(trunk & ~has_td.reshape(H, W))):
            c_ = y0_ * W + x0_; path = []
            while c_ >= 0 and trr[c_] and len(path) < 10 * H:
                path.append(c_); c_ = rr[c_]
            glen.append((len(path), int(y0_), int(x0_), path))
        glen.sort(key=lambda t_: (-t_[0], t_[1], t_[2]))
        mainm = np.zeros(H * W, bool)
        for n_, y0_, x0_, path in glen[:TF_N]:
            mainm[path] = True; main_heads.append((y0_, x0_))
        vall = trunk & (ndimage.maximum_filter(vd, size=3) >= TF_VD_MIN)
        lab_t, n_t = ndimage.label(vall, np.ones((3, 3), bool))
        if n_t:
            szt = np.bincount(lab_t.ravel()); keep = szt >= TF_MIN_CELLS; keep[0] = False
            vall = keep[lab_t]
        del lab_t
        trunk = vall | mainm.reshape(H, W)
        deep = np.where(trunk, np.minimum(deep, TF_MIN + TF_K * vd), 0.0)
        v5.update(trunk_px_before_valley_rule=n_t0, trunk_px_main_glaciers=int(mainm.sum()), trunk_px_valley_pieces=int(vall.sum()),
                  trunk_px_glaciated=int(trunk.sum()), main_glaciers=len(main_heads))
        has_td = np.zeros(H * W, bool); idx = np.nonzero(trunk.ravel() & (rr >= 0))[0]; has_td[rr[idx]] = True
        heads = trunk & ~has_td.reshape(H, W)
    taper = None
    if Tcell is not None:
        taper = np.where(np.isfinite(Tcell), np.clip((zD - Tcell) / TAPER_M, 0.0, 1.0), 1.0)
        taper = taper * taper * (3.0 - 2.0 * taper)
        deep = deep * taper
    # ---- v7 control-graph build (plan r2 Sec4.1c) -- builds ctrl_trunk/floor_ctrl/ctrl_wkm_full for the SEPARATE
    # control-only profiler call below; v5's own `trunk`/`deep` (native) are never reassigned by this block.
    v7ctrl = None
    _v7_feat_dense = {}
    _v7_feat_stations = {}
    ctrl_trunk = np.zeros((H, W), bool)
    receiving_px = np.zeros((H, W), bool)
    receiving_affected = np.zeros((H, W), bool)
    receiving_only = None
    sculpt_ctrl = sculpt.copy()
    floor_ctrl = None
    ctrl_wkm_full = None
    cdesign_feat_floor = {}
    if a.control:
        ctrl_path = Path(a.control)
        cdz, cdesign, complete_control_pack = CONTROL_PACK.open_control(ctrl_path)
        json_path = ctrl_path if complete_control_pack else ctrl_path.with_suffix(".json")
        cset = {}
        for kv in (a.control_set or "").split(";"):
            kv = kv.strip()
            if not kv:
                continue
            k_, v_ = kv.split("=", 1)
            cset[k_.strip()] = v_.strip()
        depth_mode = cset.get("depth_mode", "design")
        if depth_mode != "design":
            raise SystemExit(f"REFUSED: --control-set depth_mode={depth_mode!r} is not implemented ([PROPOSED] contract: only 'design' is built)")
        dmax_frac = float(cset.get("dmax_frac", "1.0"))
        wmax_frac = float(cset.get("wmax_frac", "1.0"))
        control_rcap = float(cset.get("control_rcap", "0.7"))           # v7 item 2: the control-only relief cap
        mono_max_extra_m = float(cset.get("mono_max_extra_m", "50"))    # v7 item 3: the monotonicity-correction ceiling
        authored_floor_zone_km = float(cset.get("authored_floor_zone_km", "0"))   # v9 item 3: [PROPOSED] OFF (0) by default
        mouth_admit_margin_m = float(cset.get("mouth_admit_margin_m", "5"))       # v9 item 2: [PROPOSED] shore-fringe margin above receiving_level_m
        # [PROPOSED] v7's narrow control contract (unchanged from v6): one trunk_valley + one tributary_valley feature,
        # matched to the npz's trunk_*/trib_* dense arrays by this fixed map; divide_segment is skipped (divides stay
        # Stage C's z_target matter, plan Sec4.1b/4.1c).
        KIND_TO_NPZ_PREFIX = {"trunk_valley": "trunk", "tributary_valley": "trib"}
        # [PROPOSED] downstream-walk direction per kind, for the v7 monotonicity rule: the dense arrays are stored in
        # INCREASING frac order by construction (frac=0 first). A trunk_valley's frac=0 station is its MOUTH
        # (downstream-most, per control_design.json's own station labels) -> downstream = DECREASING index. A
        # tributary_valley's frac=1 station is its JUNCTION (where it meets the trunk, its own downstream-most point)
        # -> downstream = INCREASING index. Fixed per-kind rule, same narrow contract as the kind map above.
        DOWNSTREAM_REVERSED = {"trunk_valley": True, "tributary_valley": False}
        sigma_px = 30.0 / step   # [PROPOSED] reuse the driver's own UPL_BG_KM = 30 km background scale, on zD (Stage D / pre-carve), not z_start
        local_upland_D = ndimage.gaussian_filter(zD, sigma=sigma_px, mode="nearest")
        cap_field = control_rcap * relief10   # v7 item 2: control's OWN cap, NOT v5's native rcc (fjord 0.5 / else 0.35)
        if a.receiving_seal_contract and (wmax_frac != 1.0 or dmax_frac != 1.0):
            raise SystemExit("REFUSED: seal migration controls require unchanged physical widths/depths")
        ctrl_feat_id = np.zeros((H, W), np.uint8)
        floor_sum = np.zeros((H, W), np.float64); floor_cnt = np.zeros((H, W), np.int32)
        wkm_sum = np.zeros((H, W), np.float64); wkm_cnt = np.zeros((H, W), np.int32)
        feats_seen = []
        feat_reports = {}
        datum_summary = {}   # v8: only ever populated for datum='receiving' features -- stays {} (and is
                             # therefore omitted below) on every v7-equivalent run, for report byte-exactness
        ctrl_extra_domain = np.zeros((H, W), bool)   # v9 item 2: additive-only control-domain admission, per receiving-datum feature
        from collections import Counter as _Counter_v10   # v10: per-kind feature counts for the npz-key fallback safety check
        _kind_counts_v10 = _Counter_v10(f_.get("kind") for f_ in cdesign["features"])
        for feat in cdesign["features"]:
            kind = feat.get("kind")
            if kind not in KIND_TO_NPZ_PREFIX:
                continue
            fid = feat["id"]; prefix = KIND_TO_NPZ_PREFIX[kind]
            _k_y, _k_x, _k_f = f"{fid}__centre_y", f"{fid}__centre_x", f"{fid}__centre_frac"   # v10: fid-prefixed keys
            if _k_y in cdz.files:
                cy = np.asarray(cdz[_k_y], np.float64) - y0w
                cx = np.asarray(cdz[_k_x], np.float64) - x0w
                cf = np.asarray(cdz[_k_f], np.float64)
            else:
                if _kind_counts_v10.get(kind, 0) > 1:
                    raise SystemExit(f"REFUSED: feature {fid!r} (kind={kind!r}) has no fid-prefixed npz keys "
                                     f"({_k_y!r}) and {_kind_counts_v10[kind]} features of this control share "
                                     f"kind {kind!r} -- the old per-KIND npz keys ('{prefix}_centre_y') would "
                                     f"silently give every one of them the SAME centreline (the v9 latent bug "
                                     f"v10 exists to close). Write this control's npz with write_pair v3 "
                                     f"(fid-prefixed keys) instead of the single-feature prefix-keyed form.")
                cy = np.asarray(cdz[f"{prefix}_centre_y"], np.float64) - y0w   # v9 fallback: safe, <=1 feature of this kind
                cx = np.asarray(cdz[f"{prefix}_centre_x"], np.float64) - x0w
                cf = np.asarray(cdz[f"{prefix}_centre_frac"], np.float64)
            if complete_control_pack:
                CONTROL_PACK.require_supported_centres(cy, cx, (H, W), fid)
            st = feat["stations"]
            st_frac = np.array([s_["frac"] for s_ in st], np.float64)
            st_w = np.array([s_["width_km"] for s_ in st], np.float64)
            order = np.argsort(st_frac)
            w_dense = np.interp(cf, st_frac[order], st_w[order]) * wmax_frac
            if a.control_width_convention == "full_width":
                w_dense = w_dense * 0.5
            fdepth = float(feat["floor_depth_m_below_local_upland"]) * dmax_frac
            cdesign_feat_floor[fid] = fdepth
            code = 1 if prefix == "trunk" else 2
            n_dense = len(cf)
            iy_ = np.clip(np.round(cy).astype(np.int64), 0, H - 1)
            ix_ = np.clip(np.round(cx).astype(np.int64), 0, W - 1)
            upl_here = local_upland_D[iy_, ix_]
            zD_here = zD[iy_, ix_]
            datum_mode = feat.get("datum", "design")                     # v8: [PROPOSED] per-feature receiving-level datum (R136-2)
            in_zone = np.zeros(n_dense, bool)   # v9 item 3: the mouth-zone rcap-override mask, default OFF (stays all-False unless the flag fires)
            if datum_mode == "receiving":
                if "receiving_level_m" not in feat:
                    raise SystemExit(f"REFUSED: feature {fid!r} has datum='receiving' but no receiving_level_m")
                receiving_level_m = float(feat["receiving_level_m"])
                has_station_depth = all("depth_m" in s_ for s_ in st)    # v9 item 1: [PROPOSED] per-station depth, receiving mode only
                if has_station_depth:
                    st_d = np.array([s_["depth_m"] for s_ in st], np.float64)
                    depth_dense = np.interp(cf, st_frac[order], st_d[order]) * dmax_frac   # v9: interpolated exactly like width
                    ftarget_raw = receiving_level_m - depth_dense                          # v9: ABSOLUTE target, now varying per dense point
                else:
                    ftarget_raw = np.full(n_dense, receiving_level_m - fdepth, np.float64)   # v8: ABSOLUTE target, constant per feature
                datum_summary[fid] = dict(mode="receiving", receiving_level_m=receiving_level_m, design_floor_depth_m=fdepth,
                                           ftarget_m=round(float(receiving_level_m - fdepth), 1), per_station_depth=bool(has_station_depth))
                # ---- v9 item 2: admit THIS feature's own shore-fringe/below-water corridor; see the module docstring
                # for exactly which `sculpt` exclusions this overrides and which it keeps.
                admit_here = zD_here <= (receiving_level_m + mouth_admit_margin_m)
                if admit_here.any():
                    Yg_a, Xg_a = np.indices((H, W))
                    for k_ in np.nonzero(admit_here)[0]:
                        ry_, rx_ = float(gyy_l[iy_[k_], ix_[k_]]), float(gxx_l[iy_[k_], ix_[k_]])
                        rk_ = max(float(w_dense[k_]), 0.1)
                        rp_ = int(np.ceil(rk_ / min(ry_, rx_))) + 1
                        ya_, yb_ = max(0, iy_[k_] - rp_), min(H, iy_[k_] + rp_ + 1)
                        xa_, xb_ = max(0, ix_[k_] - rp_), min(W, ix_[k_] + rp_ + 1)
                        dloc = np.hypot((Yg_a[ya_:yb_, xa_:xb_] - iy_[k_]) * ry_, (Xg_a[ya_:yb_, xa_:xb_] - ix_[k_]) * rx_)
                        ctrl_extra_domain[ya_:yb_, xa_:xb_] |= dloc <= rk_
                    del Yg_a, Xg_a
                # ---- v9 item 3: [PROPOSED] OFF by default; see the module docstring.
                if authored_floor_zone_km > 0 and kind == "trunk_valley":
                    total_km = feat.get("length_km_measured")
                    if total_km:
                        in_zone = (cf * float(total_km)) <= authored_floor_zone_km
            elif datum_mode == "design":
                receiving_level_m = None
                ftarget_raw = upl_here - fdepth                          # v7 behaviour, byte-for-byte unchanged (per dense point, local upland)
            else:
                raise SystemExit(f"REFUSED: feature {fid!r} has unknown datum={datum_mode!r} (only 'design'/'receiving' are built)")
            deep_raw = np.maximum(zD_here - ftarget_raw, 0.0)                     # only ever lowers (per dense point)
            cap_here = cap_field[iy_, ix_]
            cap_bound_raw = deep_raw > (cap_here + 1e-6)                          # v7 item 2
            cap_here_eff = np.where(in_zone, np.inf, cap_here)                    # v9 item 3: mouth-zone override (walls unaffected downstream)
            deep_capped = np.minimum(deep_raw, cap_here_eff)
            floor_capped = zD_here - deep_capped
            # ---- v7 item 3: monotone imposed bed, running minimum of FLOOR in the feature's OWN downstream order ----
            idx_all = np.arange(n_dense)
            ds_order = idx_all[::-1] if DOWNSTREAM_REVERSED[kind] else idx_all
            floor_mono = floor_capped.copy()
            run_min = np.inf
            for k_ in ds_order:
                if floor_capped[k_] < run_min:
                    run_min = floor_capped[k_]
                floor_mono[k_] = run_min
            extra_m = floor_capped - floor_mono                                    # >= 0: monotonicity's extra lowering
            deep_mono = zD_here - floor_mono
            cap_allow = cap_here_eff + mono_max_extra_m   # v9 item 3: use the SAME zone-aware cap as the initial capping stage
            mono_bound_hit = deep_mono > (cap_allow + 1e-6)
            deep_final = np.minimum(deep_mono, cap_allow)
            floor_final = zD_here - deep_final
            seq = floor_final[ds_order]                      # walking downstream: should be non-increasing
            step_diff = np.diff(seq)
            residual_uphill_n = int((step_diff > 0.01).sum())
            residual_uphill_max_m = round(float(step_diff.max()), 2) if step_diff.size else 0.0
            if datum_mode == "receiving":
                receiving_px[iy_, ix_] = True
            np.add.at(floor_sum, (iy_, ix_), floor_final)
            np.add.at(floor_cnt, (iy_, ix_), 1)
            np.add.at(wkm_sum, (iy_, ix_), w_dense)
            np.add.at(wkm_cnt, (iy_, ix_), 1)
            ctrl_feat_id[iy_, ix_] = code
            ctrl_trunk[iy_, ix_] = True
            feats_seen.append(fid)
            _v7_feat_dense[fid] = dict(cy=cy, cx=cx, cf=cf, floor_final=floor_final, extra_m=extra_m,
                                        cap_bound_raw=cap_bound_raw, mono_bound_hit=mono_bound_hit)
            _v7_feat_stations[fid] = st
            mono_touched = extra_m > 0.01
            feat_reports[fid] = dict(
                kind=kind, n_dense=n_dense, design_floor_depth_m=fdepth,
                relief_cap_bind_dense_pts=int(cap_bound_raw.sum()),
                mono_deepened_dense_pts=int(mono_touched.sum()),
                mono_extra_m_p50=round(float(np.median(extra_m[mono_touched])), 2) if mono_touched.any() else 0.0,
                mono_extra_m_max=round(float(extra_m.max()), 2),
                mono_bound_hit_dense_pts=int(mono_bound_hit.sum()),
                residual_uphill_steps=residual_uphill_n, residual_uphill_max_m=residual_uphill_max_m,
                # [PROPOSED] coarse order-of-magnitude volume estimate ("report that volume separately"): extra depth x
                # the station-interpolated width x the per-sample arc length (feature length / dense-point count); a
                # rectangular-prism approximation along the centreline, not a true cross-section integral.
                mono_extra_volume_km3_approx=round(float(np.sum(extra_m * w_dense) * (feat.get("length_km_measured", 0.0) / max(n_dense, 1)) / 1000.0), 6),
            )
        cdz.close()
        sculpt_ctrl = (RECEIVING_SEALS.admitted_domain(sculpt, ctrl_extra_domain, prot, lone_top, seal_release, ctrl_trunk, receiving_px, wkm_sum / np.maximum(wkm_cnt, 1), gyy_l, gxx_l)
                       if a.receiving_seal_contract else sculpt | (ctrl_extra_domain & ~prot & ~lone_top))   # v9 item 2: control-only widened domain (additive; never overrides protect/lone-top)
        ctrl_trunk &= sculpt_ctrl
        ctrl_feat_id[~ctrl_trunk] = 0
        floor_cnt_s = np.maximum(floor_cnt, 1); wkm_cnt_s = np.maximum(wkm_cnt, 1)
        ctrl_floor_avg = floor_sum / floor_cnt_s          # per-pixel average of the FINAL (capped + mono-bounded) dense floors
        ctrl_wkm_full = wkm_sum / wkm_cnt_s
        floor_ctrl = np.where(ctrl_trunk, ctrl_floor_avg, np.nan)
        floor_ctrl = np.where(ctrl_trunk & (floor_ctrl < 1.0) & ~(receiving_px & bool(a.receiving_bed_contract)), np.minimum(zD, 1.0), floor_ctrl)   # same small-value clamp v5 applies to its own floor
        deep_ctrl_report = np.where(ctrl_trunk, np.maximum(zD - floor_ctrl, 0.0), 0.0)
        cap_bind_px_approx = ctrl_trunk & (deep_ctrl_report > cap_field + 1e-6)   # approximate (post pixel-averaging); the dense/station counts above are exact
        v7ctrl = dict(
            schema="cearoi_s13_control_carve_report_v3",
            control_npz=ctrl_path.name, control_json=json_path.name, features=feats_seen,
            depth_mode=depth_mode, dmax_frac=dmax_frac, wmax_frac=wmax_frac, control_rcap=control_rcap,
            mono_max_extra_m=mono_max_extra_m, local_upland_sigma_km=30.0,
            ctrl_trunk_px=int(ctrl_trunk.sum()),
            ctrl_trunk_px_by_feature={"trunk": int((ctrl_feat_id == 1).sum()), "tributary": int((ctrl_feat_id == 2).sum())},
            relief_cap_bind_px_approx=int(cap_bind_px_approx.sum()),
            by_feature=feat_reports,
        )
        if a.control_width_convention != "legacy_radius":
            v7ctrl["control_width_convention"] = a.control_width_convention
            v7ctrl["profile_radius_fraction_of_station_width"] = 0.5
        if datum_summary:          # v8: additive-only -- omitted entirely when no feature used receiving datum
            v7ctrl["datum_summary"] = datum_summary
        v9_admit_px = int((ctrl_extra_domain & ~prot & ~lone_top & ~sculpt).sum())   # v9 item 2: additive-only -- omitted when 0
        if v9_admit_px:
            v7ctrl["v9_mouth_domain_admitted_px"] = v9_admit_px
    floor = np.where(trunk, zD - deep, np.nan)
    floor = np.where(trunk & (floor < 1.0), np.minimum(zD, 1.0), floor)
    # ---- 4 U-troughs
    def _v7_profile(trunk_, floor_, wkm_field_, domain_=None):
        # the SAME per-cell nearest-trunk profiling v5 has always run (lines unchanged, only renamed to locals),
        # generalized to take its own trunk/floor/width fields as parameters so v7 can run it twice (native-only,
        # control-only) and combine by pointwise min (plan r2 Sec4.1c item 1 -- the Gap #1 fix: POST-PROFILE min,
        # not a pre-profile floor/trunk merge). Always only-lowering relative to zD, by construction.
        profile_domain = sculpt if domain_ is None else domain_
        z_ = zD.copy()
        if trunk_.any():
            _, (iy_p, ix_p) = ndimage.distance_transform_edt(~trunk_, sampling=(float(np.median(gyy_l)), float(np.median(gxx_l))), return_indices=True)
            Yg_p, Xg_p = np.indices((H, W))
            dist_p = np.hypot((Yg_p - iy_p) * gyy_l, (Xg_p - ix_p) * gxx_l)            # local metric (km)
            del Yg_p, Xg_p
            wn_p = wkm_field_[iy_p, ix_p]
            near_p = profile_domain & (dist_p < wn_p)
            ny_p, nx_p = np.nonzero(near_p)
            f_p = floor_[iy_p[ny_p, nx_p], ix_p[ny_p, nx_p]]
            t_p = dist_p[ny_p, nx_p] / wn_p[ny_p, nx_p]
            zc_p = z_[ny_p, nx_p]
            prof_p = np.clip((t_p - FF) / (1.0 - FF), 0.0, 1.0)
            zn_p = np.where(zc_p > f_p, f_p + (zc_p - f_p) * prof_p, zc_p)
            z_[ny_p, nx_p] = np.minimum(zc_p, zn_p)
            z_[trunk_] = np.minimum(z_[trunk_], floor_[trunk_])
            del dist_p, iy_p, ix_p, wn_p
        return z_
    wkm = np.where(fjf, np.minimum(a.fjord_wmax, a.fjord_w0 * ratio ** 0.3), np.minimum(W_MAX, W0 * ratio ** 0.3))
    if taper is not None:
        wkm = wkm * (0.4 + 0.6 * taper)              # v5: the trough narrows to its terminus
    z = _v7_profile(trunk, floor, wkm)
    if v7ctrl is not None:
        z_ctrl_only = _v7_profile(ctrl_trunk, floor_ctrl, ctrl_wkm_full, sculpt_ctrl if a.receiving_bed_contract else None)
        if a.receiving_bed_contract:
            receiving_only = _v7_profile(ctrl_trunk & receiving_px, floor_ctrl, ctrl_wkm_full, sculpt_ctrl)
            receiving_affected = (receiving_only < zD) & sculpt_ctrl
        v7ctrl["gap1_pointwise_min_cells_native_deeper_kept"] = int((z_ctrl_only > z + 1e-6).sum())
        v7ctrl["gap1_pointwise_min_cells_control_deeper_taken"] = int((z_ctrl_only < z - 1e-6).sum())
        z = np.minimum(z, z_ctrl_only)
    if v7ctrl is not None:
        if ctrl_trunk.any():
            _, (ciy, cix) = ndimage.distance_transform_edt(~ctrl_trunk, sampling=(float(np.median(gyy_l)), float(np.median(gxx_l))), return_indices=True)
            Yg_c, Xg_c = np.indices((H, W))
            cdist = np.hypot((Yg_c - ciy) * gyy_l, (Xg_c - cix) * gxx_l)
            del Yg_c, Xg_c
            cwn = ctrl_wkm_full[ciy, cix]
            ctrl_corridor = sculpt & (cdist < cwn)
            nearest_feat = ctrl_feat_id[ciy, cix]
            v7ctrl["corridor_px"] = int(ctrl_corridor.sum())
            v7ctrl["corridor_px_by_feature"] = {"trunk": int((ctrl_corridor & (nearest_feat == 1)).sum()),
                                                 "tributary": int((ctrl_corridor & (nearest_feat == 2)).sum())}
            v7ctrl["corridor_lowered_px"] = int((ctrl_corridor & (z < zD - 1e-6)).sum())
            del ciy, cix, cdist, cwn, nearest_feat
        else:
            v7ctrl["corridor_px"] = 0
            v7ctrl["corridor_px_by_feature"] = {"trunk": 0, "tributary": 0}
            v7ctrl["corridor_lowered_px"] = 0
        stations_out = {}
        for fid_, dense_ in _v7_feat_dense.items():
            for st_ in _v7_feat_stations[fid_]:
                j_ = int(np.argmin(np.abs(dense_["cf"] - st_["frac"])))
                sy_, sx_ = int(round(dense_["cy"][j_])), int(round(dense_["cx"][j_]))
                sy_ = min(max(sy_, 0), H - 1); sx_ = min(max(sx_, 0), W - 1)
                fl_ = float(floor_ctrl[sy_, sx_])
                stations_out[f"{fid_}:{st_['label']}"] = dict(
                    frac=st_["frac"], y_local=sy_, x_local=sx_,
                    design_width_km=st_["width_km"], imposed_width_km=round(float(ctrl_wkm_full[sy_, sx_]), 3),
                    design_floor_depth_m=cdesign_feat_floor.get(fid_),
                    floor_final_dense_m=round(float(dense_["floor_final"][j_]), 1),
                    mono_extra_m=round(float(dense_["extra_m"][j_]), 2),
                    cap_bound_raw=bool(dense_["cap_bound_raw"][j_]),
                    mono_bound_hit=bool(dense_["mono_bound_hit"][j_]),
                    imposed_floor_px_m=(round(fl_, 1) if np.isfinite(fl_) else None),
                    pre_carve_z_m=round(float(zD[sy_, sx_]), 1), local_upland_D_m=round(float(local_upland_D[sy_, sx_]), 1),
                )
        v7ctrl["stations"] = stations_out
    # ---- 5 cirques at the heads
    if a.cirques == "open":                      # v5: amphitheatres at the heads of existing valleys, open downslope
        hv = heads & (ndimage.maximum_filter(vd, size=5) >= CQ_VD_MIN) & (z >= CIRQUE_MIN_M)
        if Tcell is not None:
            hv &= zD >= Tcell + CQ_ABOVE_T
        z0c = z.copy(); low = np.zeros((H, W))
        rngc = SS.rng(SEED, slug, "glacial_v5", "cirques")
        zlo = float(a.ice_limit_band.split(",")[1]) if a.ice_limit_band else CIRQUE_MIN_M
        cq = []
        # the VALLEY head above each trunk head: walk up the main stem (the donor draining most) while the valley stays
        # >= CQ_VD_WALK deep, at most CQ_UP_KM -- the amphitheatre sits where the existing valley begins
        accr = acc.ravel(); don = np.nonzero(rr >= 0)[0]
        o_ = np.lexsort((accr[don], rr[don])); last = np.r_[rr[don][o_][1:] != rr[don][o_][:-1], True]
        mainup = np.full(H * W, -1, np.int64); mainup[rr[don][o_][last]] = don[o_][last]
        vdr = vd.ravel(); seen_h = set()
        starts = []
        # only the longest glaciers carry an amphitheatre (their heads high on the cone, so they coalesce there): many small
        # ones on a barely cut shield read as isolated dents. With --troughs follow: the TF_N main glaciers' heads; else the
        # CQ_N longest of the heads with a valley
        if main_heads:
            cands = [(y0_, x0_) for (y0_, x0_) in main_heads if (Tcell is None or zD[y0_, x0_] >= Tcell[y0_, x0_] + CQ_ABOVE_T)]
        else:
            trr = trunk.ravel(); glen = []
            for y0_, x0_ in zip(*np.nonzero(hv)):
                c_ = y0_ * W + x0_; n_ = 0
                while c_ >= 0 and trr[c_] and n_ < 10 * H:
                    c_ = rr[c_]; n_ += 1
                glen.append((n_, int(y0_), int(x0_)))
            glen.sort(key=lambda t_: (-t_[0], t_[1], t_[2]))
            cands = [(y0_, x0_) for _, y0_, x0_ in glen[:CQ_N]]
        for y0_, x0_ in cands:
            c_ = y0_ * W + x0_; walked = 0.0
            while walked < CQ_UP_KM:
                u_ = mainup[c_]
                if u_ < 0 or vdr[u_] < CQ_VD_WALK or not sculpt.ravel()[u_]:
                    break
                walked += float(np.hypot((u_ // W - c_ // W) * gyy_l[y0_, x0_], (u_ % W - c_ % W) * gxx_l[y0_, x0_])); c_ = int(u_)
            if c_ not in seen_h:
                seen_h.add(c_); starts.append((c_ // W, c_ % W))
        for y, x in starts:
            c_ = y * W + x
            for _ in range(4):
                if rr[c_] < 0:
                    break
                c_ = rr[c_]
            vy_, vx_ = (c_ // W - y) * gyy_l[y, x], (c_ % W - x) * gxx_l[y, x]
            nrm = float(np.hypot(vy_, vx_))
            Rk = float(rngc.uniform(*CQ_R_KM)) * (1.0 + CQ_R_UP * float(np.clip((zD[y, x] - zlo) / 2000.0, 0.0, 1.0)))
            Dq = float(rngc.uniform(*CQ_D_M))
            if nrm <= 0:
                continue
            uy, ux = vy_ / nrm, vx_ / nrm
            rp = int(np.ceil(1.6 * Rk / float(min(gyy_l[y, x], gxx_l[y, x])))) + 1
            ya, yb, xa, xb = max(0, y - rp), min(H, y + rp + 1), max(0, x - rp), min(W, x + rp + 1)
            yy, xx = np.mgrid[ya:yb, xa:xb]
            py, px = (yy - y) * gyy_l[y, x], (xx - x) * gxx_l[y, x]
            d_ = np.hypot(py, px)
            # the amphitheatre is the head's own CATCHMENT within R (its rim the drainage divides: neighbouring
            # amphitheatres meet in aretes), deepest at the head; it opens down the valley (the spout fades 1.5 R down it)
            gi = (yy * W + xx).ravel(); rl = rr[gi]
            inn = np.zeros(gi.size, bool); inn[(gi == y * W + x)] = True
            pos = {int(g_): k_ for k_, g_ in enumerate(gi)}
            rk_ = np.array([pos.get(int(r_), -1) for r_ in rl])
            for _ in range(4 * rp):
                grow = ~inn & (rk_ >= 0) & inn[np.maximum(rk_, 0)] & (d_.ravel() <= Rk)
                if not grow.any():
                    break
                inn |= grow
            inn = inn.reshape(d_.shape)
            u = py * uy + px * ux; v = -py * ux + px * uy                    # along (downslope) / across, from the head
            bowl = np.where(inn, np.clip(1.0 - (d_ / Rk) ** 2, 0.0, 1.0), 0.0)
            spout = np.where(u > 0.0, np.clip(1.0 - (v / (0.6 * Rk)) ** 2, 0.0, 1.0) * np.clip(1.0 - u / (1.5 * Rk), 0.0, 1.0), 0.0)
            L = Dq * np.maximum(bowl, spout)
            ok = sculpt[ya:yb, xa:xb]
            sl_ = low[ya:yb, xa:xb]; sl_[ok] = np.maximum(sl_[ok], L[ok])
            cq.append((Rk, Dq))
        z = np.minimum(z, z0c - low)
        v5.update(cirques_cut=len(cq), cirque_r_km_p10_p50_p90=[round(float(np.percentile([c_[0] for c_ in cq], q_)), 2) for q_ in (10, 50, 90)] if cq else None,
                  cirque_depth_m_p10_p50_p90=[round(float(np.percentile([c_[1] for c_ in cq], q_)), 1) for q_ in (10, 50, 90)] if cq else None,
                  heads=int(heads.sum()), heads_with_valley=int(hv.sum()), valley_heads=len(starts))
    hy, hx = np.nonzero(heads & (z >= CIRQUE_MIN_M) & (a.cirques == "v1"))
    rng = SS.rng(SEED, slug, "glacial_v1", "cirques")
    rpx = int(np.ceil(R_C / float(gxx_l.min()))) + 1
    for y, x in zip(hy, hx):
        dc = D_C * float(rng.uniform(0.97, 1.03))
        h = max(z[y, x] - dc, min(float(z[y, x]), 1.0))
        ya, yb, xa, xb = max(0, y - rpx), min(H, y + rpx + 1), max(0, x - rpx), min(W, x + rpx + 1)
        yy, xx = np.mgrid[ya:yb, xa:xb]
        d = np.hypot((yy - y) * gyy_l[y, x], (xx - x) * gxx_l[y, x]) / R_C
        sub = z[ya:yb, xa:xb]; ok = (d < 1.0) & sculpt[ya:yb, xa:xb] & (sub > h)
        sub[ok] = np.minimum(sub[ok], h + (sub[ok] - h) * d[ok] ** 2)
    # ---- 6 infill the created closed basins (to the sill, capped at the pre-pass height); list candidates
    z = np.maximum(z, np.minimum(zD, 1.0))
    changed = z < zD - 1e-6
    zfill = np.asarray(E5.fill_epsilon(z, np.ascontiguousarray(outl), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)
    zfill0 = np.asarray(E5.fill_epsilon(zD, np.ascontiguousarray(outl), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)
    basin = changed & ((zfill - z) > (zfill0 - zD) + 0.5)
    created = np.where(basin, (zfill - z) - (zfill0 - zD), 0.0)   # v2: the created depth
    del zfill0
    zb = np.where(basin, np.minimum(zfill, zD), z)
    lab_b, n_b = ndimage.label(basin, np.ones((3, 3), bool))
    cand = []
    if n_b:
        area_km2 = np.asarray(geom["area_km2"], np.float64)
        dep = created
        for i, sl in enumerate(ndimage.find_objects(lab_b), 1):
            m = lab_b[sl] == i
            A = float(area_km2[sl][m].sum())
            if A < 20.0:
                continue
            yy, xx = np.nonzero(m)
            cand.append(dict(id=len(cand) + 1, y=int(sl[0].start + yy.mean()), x=int(sl[1].start + xx.mean()), area_km2=round(A, 1),
                             max_depth_m=round(float(dep[sl][m].max()), 1), sill_m=round(float(zfill[sl][m].max()), 1)))
        cand.sort(key=lambda c_: -c_["area_km2"])
    z = zb
    output_domain = (sculpt | sculpt_ctrl) if a.receiving_bed_contract else sculpt
    if a.receiving_bed_contract and receiving_only is not None:
        z[receiving_affected] = np.minimum(z[receiving_affected], receiving_only[receiving_affected])
        z[seal_release] = receiving_only[seal_release]
    z[~output_domain] = zD[~output_domain]
    z32 = z.astype(np.float32)
    touched = z32 != zD.astype(np.float32)
    # ---- gates
    g = dict(protection_bit_exact=bool(np.array_equal(z32[prot & ~seal_release], zD.astype(np.float32)[prot & ~seal_release])),
             outside_domain_bit_exact=bool(np.array_equal(z32[~output_domain], zD.astype(np.float32)[~output_domain])),
             only_lowering=bool((z32 <= zD.astype(np.float32) + 1e-3).all()),
             lone_summits_kept=bool(np.array_equal(z32[lone_top], zD.astype(np.float32)[lone_top])),
             land_above_sea=bool((z32[touched] >= np.minimum(zD.astype(np.float32)[touched], 1.0) - 1e-3).all()) if touched.any() else True)
    if a.receiving_bed_contract:
        unruled = touched & ~receiving_affected
        g["land_above_sea"] = bool((z32[unruled] >= np.minimum(zD.astype(np.float32)[unruled], 1.0) - 1e-3).all())
        g["receiving_profile_not_filled"] = bool((z32[receiving_affected] <= receiving_only[receiving_affected].astype(np.float32) + 1e-3).all()) if receiving_only is not None else True
    if a.receiving_seal_contract:
        g["receiving_seal_cells_carved"] = bool(receiving_affected[seal_release].all())
        g["receiving_seal_only_receiving_cut"] = bool(receiving_only is not None and np.array_equal(z32[seal_release], receiving_only[seal_release].astype(np.float32)))
    bpx = max(4, int(round(64.0 / step)))
    dz = np.where(touched, z - zD, 0.0)
    bm = ndimage.uniform_filter(dz, bpx)
    rep = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()),
               authority="ADQ-83 (a) (R85); the author 2026-09-25 'build full sheet ... and all'; architecture §E",
               window=[y0w, x0w, hw, ww], inputs=dict(field=Path(a.field).name, lem=Path(a.lem).name, partition=part, glacial_overlay=gpath.parent.name if gpath.exists() else None,
                           l8=f"l8_routing_20260924_v16_p2d_{slug}"),
               params=dict(SWE_G_mm=SWE_G, A_G0_km2=A_G0, G0_m=G0, G_MAX_m=G_MAX, W0_km=W0, W_MAX_km=W_MAX, fjord_families=[8, 17], fjord_w0_km=a.fjord_w0, fjord_wmax_km=a.fjord_wmax, fjord_g0_m=a.fjord_g0, fjord_gmax_m=a.fjord_gmax, fjord_relief_cap=a.fjord_rcap, FF=FF, R_C_km=R_C, D_C_m=D_C,
                           relief_cap="0.35 x local 10-km relief", seeds=[slug, "glacial_v1", "cirques"]),
               sources_px=dict(overlay=int(src_flag.sum()), family_fjord_oldglac=int(src_fam.sum()), snowline_swe=int(src_swe.sum()), total=int(src.sum())),
               trunk_px=int(trunk.sum()), trunk_km=round(float(trunk.sum() * step), 1), heads=int(heads.sum()),
               deepening_m=dict(p50=round(float(np.median(deep[trunk])), 1), max=round(float(deep[trunk].max()), 1)) if trunk.any() else None,
               touched_px=int(touched.sum()), lowered_m=dict(p50=round(float(np.median(-dz[touched])), 1), p99=round(float(np.percentile(-dz[touched], 99)), 1)) if touched.any() else None,
               infilled_px=int(basin.sum()), trough_lake_candidates=len(cand),
               block64_mean_change_m=dict(min=round(float(bm.min()), 1)),
               gates=g, all_green=all(g.values()), seconds=round(time.perf_counter() - t0, 1))
    if a.ice_limit_band or a.troughs != "v1" or a.cirques != "v1":
        v5.update(TAPER_M=TAPER_M, TF_MIN=TF_MIN, TF_K=TF_K, TF_VD_MIN=TF_VD_MIN, TF_MIN_CELLS=TF_MIN_CELLS, CQ_VD_MIN=CQ_VD_MIN, CQ_ABOVE_T=CQ_ABOVE_T, CQ_R_KM=list(CQ_R_KM), CQ_D_M=list(CQ_D_M), CQ_R_UP=CQ_R_UP, CQ_VD_WALK=CQ_VD_WALK, CQ_UP_KM=CQ_UP_KM, CQ_N=CQ_N, TF_N=TF_N,
                  lowest_touched_m=round(float(zD[touched].min()), 1) if touched.any() else None)
        rep["v5"] = v5
    if v7ctrl is not None:
        rep["v7"] = v7ctrl
    out.mkdir(parents=True)
    np.save(out / f"{slug}_glacial.npy", z32)
    np.save(out / f"{slug}_glacial_touched.npy", touched)
    (out / "trough_lake_candidates.json").write_text(json.dumps(dict(slug=slug, note="closed basins created by the glacial pass, INFILLED to their sills in this generation; each is a trough-lake candidate for the author's word (R84-4: the drawing decides water)", candidates=cand), indent=1), encoding="utf-8")
    (out / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    if v7ctrl is not None:
        (out / "control_carve_report.json").write_text(json.dumps(v7ctrl, indent=1), encoding="utf-8")
    # plate: the densest glacial 600-px crop, before | after | lowering
    if touched.any():
        k = max(1, int(round(60.0 / step)))
        dens = ndimage.uniform_filter(touched.astype(np.float32), k)
        cy_, cx_ = np.unravel_index(np.argmax(dens), dens.shape)
        C = 600
        y0 = int(np.clip(cy_ - C // 2, 0, max(0, H - C))); x0 = int(np.clip(cx_ - C // 2, 0, max(0, W - C)))
        s = (slice(y0, y0 + C), slice(x0, x0 + C))

        def hs(zz):
            gy, gx = np.gradient(zz.astype(np.float64), step * 1000.0)
            a_, h_ = np.radians(315.0), np.radians(45.0)
            v = (np.sin(h_) + np.cos(h_) * (gx * np.cos(a_) - gy * np.sin(a_))) / np.sqrt(1 + gx ** 2 + gy ** 2)
            return (np.clip(v, 0, 1) * 255).astype(np.uint8)
        low = np.clip(-dz[s] / 300.0, 0, 1)
        L3 = np.stack([255 * np.ones_like(low), 255 * (1 - low), 255 * (1 - low)], -1).astype(np.uint8)
        cv = Image.new("RGB", (3 * (C + 8), C + 40), (240, 240, 240)); d = ImageDraw.Draw(cv)
        d.text((6, 6), f"Stage E {slug} at y{y0} x{x0}: Stage D | glacial pass | lowering (0-300 m); trunks {rep['trunk_km']} km, "
                       f"heads {rep['heads']}, candidates {len(cand)}; gates {'GREEN' if rep['all_green'] else g}", fill=(10, 10, 10))
        for i_, im in enumerate((hs(zD[s]), hs(z[s]))):
            cv.paste(Image.fromarray(im).convert("RGB"), (i_ * (C + 8), 40))
        cv.paste(Image.fromarray(L3), (2 * (C + 8), 40))
        cv.save(out / f"{slug}_glacial_plate.png")
    print(json.dumps({k: rep[k] for k in ("sources_px", "trunk_km", "heads", "deepening_m", "touched_px", "lowered_m", "infilled_px",
                                           "trough_lake_candidates", "gates", "seconds")}, indent=0))


if __name__ == "__main__":
    main()
