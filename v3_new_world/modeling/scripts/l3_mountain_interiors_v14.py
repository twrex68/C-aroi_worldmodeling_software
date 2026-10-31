# REUSE CHECK: v13 preserves accepted carved-domain ownership with the existing exemption/taper; see pinned patcher.
# REUSE CHECK: opt-in native ownership in installed interior operations; see make_mountain_interiors_v12.py.
#!/usr/bin/env python3
r"""l3_mountain_interiors_v11.py (Builder I11, 2026-10-03) -- v10 + two precise fixes (the integrator's defects 1
and 2, on the et_interiors_v10.png plate):
  1. --outlet-fill-basin-mask: v10's --outlet-mode floorfill/valley FILL (in _outlet_spill) flooded the basin
     below L only inside the outlet's own --outlet-margin-km crop window, so a basin bigger than the crop was
     cut off at the window edge -- a straight boundary between two fill levels (ET's deepest-outlet basin,
     report_yx 6179,3719, panel c4). The FILL region is the connected component of the INTEGRITY BASINS
     RASTER that contains the sink, intersected with (Z < L) -- never the raw below-L flood, which was found
     (on real ET data, during this build) to cross into the surrounding lowlands past any one basin when a
     window-growing approach was tried first. Value 2 (sanctioned) and value 3 (unresolved) are labelled
     SEPARATELY, 8-connected, exactly as read_basins() does -- never merged. Falls back to v10's crop-
     clipped flood (counted) if the sink is not inside any component. The NOTCH carve keeps using the
     original crop, unchanged. Per basin: the component's area, the fill area (<= the component's area),
     whether the component exceeded the old crop, and the fallback flag. Off (default) = v10's crop-
     clipped fill, bit-exact.
  2. --fill-texture AMP_M: v10's FILL sets every flooded cell to L minus a 0.3 m/km gradient -- a flat plain
     that wipes the pass-A hill texture (panel c5: a flat ~2,900 m plateau ~300 km long), against R121-2's
     "raised plains with some hill character". After each basin's own fill, adds the SAME band-limited
     (4-20 km DoG) isotropic noise pass A's --interior-hill-texture uses, with the seed salted PER BASIN
     (its own sink yx) instead of per-sheet; targets a local 5 km std of AMP/2 on the filled cells; fades to
     0 over 10 km at the fill's own edge and within 5 km of this basin's own carved thalweg; never raises a
     filled cell above L + AMP, and never lowers one into a pit more than AMP/2 below its 10 km neighbourhood
     mean. Off (default, AMP<=0) = v10's flat gradient fill, bit-exact.
Both flags default OFF => v11 is bit-exact to v10.

l3_mountain_interiors_v10.py (the integrator, 2026-10-03) -- v9 + --outlet-mode floorfill (audit F116): the basin
fills only to its R123-1 crest-scaled floor band (never to the col), and a graded valley (pace --outlet-pace-m-per-km)
crosses the col and stops where the original ground falls below it. Without floorfill => v9 bit-exact.

l3_mountain_interiors_v9.py (Builder I9, 2026-10-03) -- v8 + two precise fixes (the integrator's
defects 1 and 2, on builder_I8's outputs):
  1. --outlet-mode spill (+ --outlet-max-notch-m N, runbook value 500): v8's basin_outlets() always carves a
     LINEAR thalweg from the basin floor to the far target, so a low basin behind a high rim gets a nearly
     flat trench cut through whole ranges (ET: 20/49 outlets > 1,500 m cut, 7 > 2,500 m, max 4,676 m, paths to
     1,121 km; LP: 15/35 > 1,500 m, paths to 2,187 km). 'spill' instead: (a) S = the path's own barrier height
     (the maximum ORIGINAL height along it, up to the first cell below the floor -- the col); (b) the notch
     level L = max(floor, S - N); (c) FILLS the basin's depression below L (flood-filled from the sink, never
     crossing water/exempt cells) up to L minus a gentle 0.3 m/km drainage gradient toward the col (a MAXIMUM:
     it only raises a cell, texture above the fill survives); (d) carves only a shallow NOTCH through the col
     with the existing cross-section (the floor half-width, --outlet-side-deg, the slope limit), thalweg FLAT
     at L from the sink through the col (the basin side is already near L from the fill) and descending
     downstream of the col at max(2 m/km, the natural terrain's own per-segment descent), stopping at the
     first path cell past the col where the natural (uncarved) terrain is already below the thalweg (natural
     drainage takes over from there). mode=linear (the default) => bit-exact to v8.
  2. --pass-flank-min F: v8's pass_plains() lifts every drawn pass corridor unconditionally, so a corridor
     with LOW land on BOTH sides (opening to lowland at both ends, not R117-7's "col between high ridges") can
     still be raised into a welt (ET row 3577: 430-930 m lowland either side raised to ~2,000 m). F is the
     share of the corridor's 1-cell outer LAND boundary that must be RANGE/LONE (cls 4/5; MARGIN 11 does not
     count) for the corridor to get the pass-plain lift at all; below F it is left untouched (the interior
     rules apply to it like any other land). 0 (the default) => bit-exact to v8 (every corridor lifted).
Both new flags default to the v8-equivalent (outlet-mode=linear, pass-flank-min=0) => v9 is bit-exact to v8.

l3_mountain_interiors_v8.py (Builder I8, 2026-10-03) -- v7 + two precise fixes (integrator review of
builder_I7's ET pass A output):
  1. --lift-remap: interior_floor()'s deficit-fill lift raised EVERY applied cell (including RANGE/LONE mountain
     cells near the interior boundary, within --blend-km) by w x ctaper x deficit regardless of how high the
     cell already stood -- on ET, 24.5% of RANGE/LONE cells rose more than 100 m, 1.5% more than 1,000 m, max
     2,910 m. This remaps the lift by clamp((crest - Z) / (crest - vfloor), 0, 1), where crest (C) is the SAME
     flanking-ridge p90 field the floor target uses and vfloor (V) is the SAME regional low percentile: a cell
     at V gets the full deficit, a cell AT OR ABOVE C gets none, in between proportionally less. R121-2: a
     MINIMUM for basin floors, not an uplift of ranges.
  2. --pass-open-grade S: pass_plains() raised every corridor cell to a base/saddle target with only a narrow
     inward taper, so a corridor edge facing low non-mountain land climbed 1,500 m+ in ~10 km (a mesa). This
     marks each corridor's "open" edge cells (a non-corridor, non-mountain land neighbour more than 150 m below
     the corridor's own local target), builds the in-corridor distance to the nearest open edge (d_open, km) and
     the (10-km-smoothed) lowland height just outside it (Z_open_edge), and caps the corridor's target (and its
     base floor) at Z_open_edge + S x 1000 x d_open -- a ramp instead of a step. Edges against mountains are
     unaffected.
Both flags default OFF => v8 is bit-exact to v7.

l3_mountain_interiors_v7.py (Builder I7, 2026-10-03) -- v6 + three precise fixes (integrator review of
the v6 plate, audit F109 follow-up):
  1. --outlet-path-smooth KM: the basin_outlets() Dijkstra path only steps 4-connected, so an unsmoothed thalweg
     is a stepped trench with right-angle bends. Smooths the path's (y,x) in physical units (a Gaussian along
     the path, sigma=KM, endpoints fixed), re-samples at about one cell of spacing, and land-snaps interior
     points; the carved cross-section (_carve_path) is unchanged, it just receives the smoothed path.
  2. --interior-hill-texture AMP_M: on raised interior cells (lift > 50 m) where the base was a smooth sediment
     fill (5 km-window std(Z) < AMP_M/2), adds band-limited isotropic noise (4-20 km wavelengths, a DoG of a
     stable sha256-seeded field), scaled to about AMP_M/2 local std, faded to 0 at the interior edge
     (--blend-km), never below 0.97x the enforced floor. Runs in PASS A, before raise_interior_lakes(). The
     "within 5 km of any outlet thalweg" fade cannot be computed in PASS A (no outlets exist yet) -- it is
     applied as a second step inside basin_outlets() (PASS B), which recomputes the SAME interior mask from its
     own inputs and locally re-smooths texture within 5 km of each just-carved thalweg. Both flags travel in the
     SAME CLI arg set used for pass A and pass B (as every other rule-switch here already does), so no new
     plumbing is needed between the two passes.
  3. The outlet re-pass is a PIPELINE change only (no new code): run pass B a second time, reading the FIRST
     pass B's own integrity report, to catch basins only revealed as closed once the first pass's outlets were
     carved.
All new flags default OFF => v7 is bit-exact to v6.

l3_mountain_interiors_v6.py (Builder I6, 2026-10-03) -- v5 + --outlet-sanctioned-mtn (audit F109): the
integrity producer's own SANCTIONED basins (raster value 2) were invisible to the outlet-candidate list (only
`after.worst` and the UNRESOLVED value 3 were read) so an in-mountain sanctioned basin never got an outlet
(R117-9). The flag takes value-2 components ALONE, 8-connected, area >= basin-min-km2, that pass the same
in-mountain test as every other candidate; a component > 50,000 km2 is reported (oversize_sanctioned) and
skipped; a lowland sanctioned basin stays untouched (ADQ-109). Off => v5 bit-exact.

l3_mountain_interiors_v5.py (the integrator, 2026-10-02) -- v4 + --lake-r12-orig (audit F109): with
--lake-r12-delta, R12 is re-applied as the original lake levels were set (12-px ring; never above the shore):
new surface = min(old + ring-mean rise, ring min after - 2 m). Off => v4 bit-exact.

l3_mountain_interiors_v4.py (Builder I4, 2026-10-02) -- v3 + the integrator's second fix round (R123-4).

v3 fixes five v2 defects, each behind a new flag (all default OFF / v2's constant => bit-exact to v2):
  1. --outlet-to-sea: v2's outlet target was LAND-only lower by a fixed drop; it missed low-floor basins and
     mislabelled them "sanctioned (R117-8)". v3 targets OCEAN too, scales the drop to the floor, widens the
     search up to x4, and reports any basin >= basin-min-km2 still unoutleted (gate outlets_complete) -- and
     derives the candidate list from the integrity basins raster when the report's worst[] list looks truncated.
  2. --outlet-side-deg DEG: graded side walls (not a vertical-walled gorge) rising at DEG from the outlet
     cross-section's floor edge until they meet the original surface; never raises ground.
  3. --floor-soft-band FRAC / --vfloor-pct P: the regional valley-floor percentile is now a parameter (v2
     hard-coded 25); below the floor minimum the lift is a smooth tanh compression (texture preserved), not a
     hard np.maximum clamp, so nothing sits more than FRAC x floor below the target and channels stay continuous.
  4. --lake-r12-all: re-applies R12 to EVERY authored lake whose shore-ring land mean rose > lake-r12-drop,
     not only ones already classed "embedded" -- except lakes > 10,000 km2, reported as conflicts.
  5. --riftlands-l8 <L8 dir>: builds the Riftlands (L8 dest_kind==3) / LP Sil-crater exemption inside the
     producer itself (as l3_drainage_integrity_v5.py does), replacing the hand-built LP mask.

v4 fixes six v3 defects found in review, each behind a new flag (all default OFF => bit-exact to v3):
  1. --stable-seed: v2/v3 seeded the pass-plains noise with abs(hash(a.slug)), salted per-process by
     PYTHONHASHSEED; this uses a stable sha256 digest of the slug instead, so the pass noise is bit-
     identical across repeated runs with no env var needed.
  2. --lake-r12-delta: v3's --lake-r12-all re-set a raised lake to (ring mean AFTER) - 35 m, re-deriving
     an ABSOLUTE level from the wrong-radius ring; R12 is linear, so the correct re-set keeps the SAME
     ring both times: new_surface = old_surface + (ring mean after - ring mean before). Applies where
     the ring rose > 10 m; lakes > 10,000 km2 are reported as conflicts, not changed. Also adds
     CONTAINMENT: every raised lake's immediate (1-cell) shore is raised to >= surface + 1 m where it
     would otherwise be submerged.
  3. --floor-crest-cap FRAC: caps the enforced interior floor at FRAC x the local crest field (R117-7
     mirror), so a basin's floor target can never exceed the ridges that enclose it.
  4. --outlet-fill-spill (+ --spill-margin-m): when a closed basin has no path to the sea or lower
     exterior even widened, fills it to its SPILL level (the lowest reachable lake surface or exterior
     land, + margin) as a sediment plain, then carves the outlet from that raised floor toward the
     water body or land reached.
  5. --outlet-slope-limit DEG: inside each outlet corridor (the cells the carve changed, dilated by 3
     cells), iteratively LOWERS (never raises) any cell whose slope to a lower neighbour exceeds DEG,
     physical units, until none does or 200 iterations pass.
  6. A per-cell floor report (not a gate): interior.below_floor_share (cells below 0.97 x the enforced
     local floor) and interior.tapered_share (cells where the blend/no-wall taper w x ctaper < 0.9), so
     the per-component floor_target_m (an unweighted mean of the untapered target) is no longer read
     on its own.

THE ORIGINAL v2 DOCSTRING (unchanged, for reference) FOLLOWS:

l3_mountain_interiors_v2.py (Builder C2, 2026-10-02) -- THE MOUNTAIN-INTERIORS TREATMENT, production rebuild.

v2 rebuilds Worker MI's v1 against the integrator's review (R123-4 / audit F103):

  1. THE INTERIOR DEFINITION is MI's mountain-share rule ("mountain share >= thresh within --mf-radius-km (30 km)"),
     which the author reviewed on the extent plates and ACCEPTED, with PER-SHEET thresholds (coordinator, R123):
     Ela Tarem 0.35, LP 0.35, Alturasia 0.45, every other sheet 0.45. The threshold is --mf-thresh and is recorded in
     the run config. At 0.35 (ET, LP) the extent includes broad rings around mountain clusters: those rings are raised
     as foothill plains that BLEND into the mountains (item 2), not as terraces.
  2. THE LIFT BLENDS THE MASSIF UP (not a hard pedestal). v1 added a flat pedestal inside the basin and tapered it to 0
     only in non-mountain land, so the surrounding mountain FOOT did not rise -> crisp blocks. v2 raises the basin with
     a relief-preserving pedestal AND then lifts the surrounding mountain lower slopes up to a decaying floor-level
     envelope -- Z <- max(Z, floor_target x decay(distance out)) over --blend-km. A max of the terrain with a monotone
     decaying cone RAISES only the low cells and NEVER makes a reverse-grade pit. The exit valley (the basin's lowest
     drainage saddle) is excluded from the raise so it keeps descending (R121-2).
  3. THE OUTLET IS A GRADED VALLEY (not a one-cell gorge). v1's outlet was a thin corridor weak for deep basins. v2
     carves a U/parabolic valley of --outlet-w-km half-width with a monotone-descending thalweg from the raised basin
     floor to the exterior, banks graded; it may cut as deep as the authored valley needs (clamped at the original
     surface, never raising). At most --keep-endorheic (default 1) large basins per sheet stay endorheic, chosen from
     L8's own water balance (inflow runoff vs PET evaporation over the basin), the rest get outlets (R117-9).

Author answers realised:
  - R123-1: the floor band is the crest p90 within --ridge-dilate-km (40 km); 1,250 m (crest <= 3,000) -> 3,000 m
    (crest >= 4,500), smooth between.
  - R123-2: an authored lake inside a raised interior whose surface falls below the new floor RISES with its basin and
    is re-set by R12 (surface = surrounding-land mean - 35 m). Lake identity is unchanged.
  - R123-3 / exemptions: the Farhold group is exempt entirely; so are the fjord districts (--fjord-mask), the rift
    class, every lake (unless it is a raised interior lake, R123-2), authored water, and any --exempt-mask (repeatable;
    for LP: the L8 Riftlands catchment dest_kind 3 UNION the Sil crater windows; for Alturasia: the one large western
    low basin the author left low -- if it is closed it is Alturasia's single allowed endorheic basin, its water
    balance reported from L8 runoff / AET with --l8).

Runs AFTER Stage F (plains / spike / collapse / clip) and BEFORE drainage integrity; it REUSES the saved surface (the
Stage D texture is never re-grown). Every option OFF => the output is bit-for-bit the input (--dry proves it).

Two-pass chain per sheet:
   ... plains F -> [spike/collapse/clip]
   -> THIS (--interior-floor --pass-plains)      [PASS A: shape the interiors and passes]
   -> drainage integrity                          [detect the raised closed basins]
   -> THIS (--basin-outlets --basin-report <A>)   [PASS B: carve outlets from the raised report]
   -> drainage integrity                          [finalise]
The order is required: the raise changes which basins are closed, so outlets are read from the RAISED-surface report.

PROJECT honours the CEAROI_PROJECT env override (QA v4 convention) so the file runs from a workspace path and, once
installed under scripts/, from there unchanged. READ-ONLY on rf1 except the --out dir. numpy only; no heredocs. One
process, < 6 GB. Geometry via cearoi_s12_sheet_geom_v3 (rotated / azeq sheets and the Stage H group).
"""
from __future__ import annotations
import argparse, hashlib, heapq, json, os, sys, time
from pathlib import Path
import numpy as np
from scipy import ndimage

PROJECT = Path(os.environ.get("CEAROI_PROJECT", str(Path(__file__).resolve().parents[3])))
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
import cearoi_s12_sheet_geom_v3 as G3  # noqa: E402

VERSION = "l3_mountain_interiors_v11"

# partition cls codes (l3_range_promote_v1 convention)
OCEAN, FJORDC, LAKEC, CHAN, RANGE, LONE, HILL, PASS_A, VALLEY, PASS_C, RIFT, MARGIN, PLAIN = range(13)
WATER_CLS = (OCEAN, FJORDC, LAKEC, CHAN)
MTN_CLS = (RANGE, LONE)
PASS_CLS = (PASS_A, PASS_C)
INTERIOR_CLS = (VALLEY, PASS_C)                       # classes that are interior by definition (R7 "enclosed gaps")
MTN_FAMILY = (1, 2, 3, 4, 5, 10, 11, 16, 17, 18)      # Stage C mountain families (not fjord=8 / rocky_coast=9)
HARD_EXEMPT_SLUGS = ("farhold_group",)                # R123-3: the Farhold shields are authored low (R45)

# ---- [PROPOSED] defaults (all overridable on the CLI) --------------------------------------------
D_MF_RADIUS_KM = 30.0                                 # the "embedded in mountains" neighbourhood radius (MI, accepted)
D_MF_THRESH = 0.45                                    # per-sheet: ET 0.35, LP 0.35, else 0.45 (set via --mf-thresh)
D_FLOOR_LO, D_FLOOR_HI = 1250.0, 3000.0               # R123-1 band centres (1,000-1,500 and 2,500-3,500)
D_RIDGE_LO, D_RIDGE_HI = 3000.0, 4500.0               # R123-1: crest p90 over which the floor scales LO->HI
D_RIDGE_PCT = 90.0                                    # R123-1: the flanking-ridge CREST = this percentile of rim mtns
D_RIDGE_DILATE_KM = 40.0                              # R123-1: sample the crest within this radius of the basin
D_BLEND_KM = 20.0                                     # the deficit-fill fades to 0 over this band outside the interior
D_COAST_TAPER_KM = 20.0                               # the lift fades to 0 within this of the ocean (R117-7: no sea wall)
D_MIN_INTERIOR_KM2 = 200.0                            # a reporting floor (the fill itself is a smooth field, not per-comp)
D_PASS_BASE_FRAC, D_PASS_SADDLE_FRAC = 0.70, 0.80     # R117-7 example proportions
D_PASS_VAR_M = 90.0                                   # +- seeded variance on a high plain (R19 character)
D_PASS_EDGE_TAPER_KM = 10.0                           # a pass grades to its neighbours over this band
D_BASIN_MIN_KM2 = 1000.0                              # R117-9: a closed mountain basin over this gets an outlet
D_OUTLET_W_KM = 4.0                                   # the carved outlet valley's half-width (a cross-section, not a gorge)
D_OUTLET_DROP_MIN = 150.0                             # the outlet must reach exterior land at least this far below the floor
D_OUTLET_BANK_SLOPE = 0.04                            # the outlet bank rise away from the thalweg (m per m ~ 4%)
D_OUTLET_MARGIN_KM = 160.0                            # crop margin around a basin for the Dijkstra reach
D_OUTLET_MAX_CUT = 2500.0                             # the deepest the authored outlet valley may cut (safety)
D_LAKE_R12_DROP = 35.0                                # R12 / R123-2: lake surface = surrounding-land mean - this
D_VFLOOR_PCT = 25.0                                   # [v3] the regional valley-floor percentile (v2 hard-coded 25)
D_FLOOR_SOFT_BAND = 0.0                               # [v3] soft-compress below the floor min by at most this x floor (0 = v2 hard clamp)
D_OUTLET_SIDE_DEG = 0.0                               # [v3] graded side-wall angle beyond the half-width (0 = v2's abrupt wall)
D_OUTLET_SEA_DROP_FRAC = 0.5                          # [v3] --outlet-to-sea: drop = min(outlet_drop_min, this x floor)
D_OUTLET_WIDEN_MAX = 4                                # [v3] --outlet-to-sea: widen the search margin by x2 up to this many times
D_LAKE_RING_RISE_MIN = 10.0                           # [v4] --lake-r12-delta: re-set a lake whose ring rose more than this (m)
D_FLOOR_CREST_CAP = 0.0                               # [v4] --floor-crest-cap: cap the floor target at this x local crest (0 = off)
D_SPILL_MARGIN_M = 5.0                                # [v4] --outlet-fill-spill: fill to the spill level + this margin
D_OUTLET_SLOPE_LIMIT_DEG = 0.0                        # [v4] --outlet-slope-limit: lower corridor cells steeper than this (0 = off)
D_OVERSIZE_SANCTIONED_KM2 = 50000.0                   # [v6] --outlet-sanctioned-mtn: a value-2 component over this is reported, not processed
D_OUTLET_PATH_SMOOTH_KM = 0.0                         # [v7] --outlet-path-smooth: Gaussian-smooth the Dijkstra path before the carve (0 = off, v6 raw path)
D_INTERIOR_HILL_TEXTURE_M = 0.0                       # [v7] --interior-hill-texture: band-limited hill noise on flat raised interior floors (0 = off)
D_TEXTURE_WL_LO_KM = 4.0                              # [v7] the DoG band's short wavelength (km)
D_TEXTURE_WL_HI_KM = 20.0                             # [v7] the DoG band's long wavelength (km)
D_TEXTURE_FLAT_STD_FRAC = 0.5                         # [v7] texture triggers where 5 km std(Z) < this x AMP_M; also the target local std
D_TEXTURE_DEFADE_KM = 5.0                             # [v7] re-smooth any texture within this of a just-carved outlet thalweg (PASS B)
D_PASS_OPEN_GRADE = 0.0                               # [v8] --pass-open-grade: cap a pass corridor's target ramp slope from an open lowland edge (0 = off)
D_OUTLET_MAX_NOTCH_M = 500.0                          # [v9] --outlet-mode spill: cap the notch cut at S (the path's own barrier height) minus this many metres
D_PASS_FLANK_MIN = 0.0                                # [v9] --pass-flank-min: a pass corridor needs at least this RANGE/LONE share on its outer land boundary to get the pass-plain lift (0 = off)
D_FILL_TEXTURE_M = 0.0                                # [v11] --fill-texture: hill texture (4-20 km DoG) on each basin's FILLED cells, target 5 km std = AMP/2 (0 = off)
SEED = 20260918


def sha_file(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def sha_arr(a):
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()


def load_npz(path, keys):
    out = {}
    with np.load(path, allow_pickle=True) as z:
        for k in keys:
            if k in z.files:
                out[k] = z[k]
    return out


def floor_target(ridge_m, lo, hi, rlo, rhi):
    t = np.clip((np.asarray(ridge_m, np.float64) - rlo) / (rhi - rlo), 0.0, 1.0)
    return lo + t * (hi - lo)


def cell_km_grid(slug, H, W, step=64):
    """km-per-cell (sqrt of the per-cell area) on the native grid, sampled coarse and block-upsampled."""
    geo = G3.sheet_geom(slug, H=H, W=W)
    ys = np.arange(0, H, step); xs = np.arange(0, W, step)
    YY, XX = np.meshgrid(ys, xs, indexing="ij")
    _, _, a = geo.forward_cells(YY.ravel().astype(float), XX.ravel().astype(float))
    a = np.asarray(a, np.float64).reshape(YY.shape)
    fy = np.clip((np.arange(H) / step).astype(int), 0, a.shape[0] - 1)
    fx = np.clip((np.arange(W) / step).astype(int), 0, a.shape[1] - 1)
    return np.sqrt(np.clip(a[np.ix_(fy, fx)], 1e-6, None)).astype(np.float32)


def build_masks(cls, lake_id, land_final, family, ceiling, Z):
    water = np.isin(cls, WATER_CLS) | (lake_id > 0)
    land = land_final.astype(bool) if land_final is not None else ~water
    land &= (Z > 0.5)
    mtn_drawn = np.isin(cls, MTN_CLS) & land
    if mtn_drawn.sum() < 0.002 * max(1, land.sum()):
        mtn = np.isin(family, MTN_FAMILY) & (ceiling >= 2000.0) & land
        mode = "family&ceiling>=2000"
    else:
        mtn = mtn_drawn
        mode = "partition cls range|lone"
    return water, land, mtn, mode


# ===================================================================================================================
def share_interior(mtn, land, water, exempt, cls, med_km, args, report):
    """THE INTERIOR (MI's rule, author-accepted): non-mountain land whose --mf-radius-km (30 km) neighbourhood is at
    least --mf-thresh mountain (per-sheet: ET/LP 0.35, else 0.45). Plus the R7 enclosed valley / pass_c classes, minus
    the pass cells (--pass-plains' job). Returns (interior, mtn_frac) so the basin stage can reuse mtn_frac."""
    r_mf = max(1, int(round(args.mf_radius_km / med_km)))
    mtn_frac = ndimage.uniform_filter(mtn.astype(np.float32), size=2 * r_mf + 1, mode="nearest")
    interior = land & ~mtn & ~water & (mtn_frac >= args.mf_thresh) & ~exempt
    interior |= (np.isin(cls, INTERIOR_CLS) & land & ~water & ~exempt)
    interior &= ~np.isin(cls, PASS_CLS)
    report["interior_def"] = dict(rule="mountain_share >= thresh within radius (MI, accepted)",
                                  mf_thresh=args.mf_thresh, mf_radius_km=args.mf_radius_km)
    return interior, mtn_frac


# ===================================================================================================================
def _coarse_stat(Z, mask, pct, scale_km, med_km, samples=4.0):
    """A regional percentile of Z over `mask`, on a COARSE grid (fast), block-upsampled to full res. Non-mask coarse
    cells take their nearest mask cell's value so the statistic is defined everywhere. Used for the flanking CREST
    (p90 of mountain Z) and the regional VALLEY FLOOR (a low percentile of land Z)."""
    H, W = Z.shape
    step = max(1, int(round(scale_km / max(samples, 1e-6) / max(med_km, 1e-6))))
    Zc = Z[::step, ::step]
    Mc = mask[::step, ::step]
    if Mc.any() and not Mc.all():
        _, (iy, ix) = ndimage.distance_transform_edt(~Mc, return_indices=True)
        Zf = Zc[iy, ix]
    else:
        Zf = Zc
    rad = max(1, int(round(scale_km / (max(med_km, 1e-6) * step))))
    out = ndimage.percentile_filter(Zf.astype(np.float32), percentile=pct, size=2 * rad + 1, mode="nearest")
    fy = np.clip((np.arange(H) / step).astype(int), 0, out.shape[0] - 1)
    fx = np.clip((np.arange(W) / step).astype(int), 0, out.shape[1] - 1)
    up = out[np.ix_(fy, fx)].astype(np.float64)
    if step > 1:   # smooth away the nearest-block upsample edges (a blocky coarse field would step the lift)
        up = ndimage.gaussian_filter(up, (0.75 * step, 0.75 * step), mode="nearest")
    return up


def interior_floor(Z_in, cls, land, mtn, water, exempt, interior, no_wall, a_cell, med_km, dy, dx, args, report):
    """R121-2 / R123-1: lift the interior to the crest-scaled floor MINIMUM as a smooth DEFICIT-FILL, not a pedestal.

    The lift of a cell = w_interior x coast_taper x max(0, floor_target(crest) - valley_floor), where valley_floor is
    the REGIONAL low percentile of Z. So: a low basin floor rises to the target; the basin's own hills ride up with it
    (R19 variance preserved: the texture is added back on top of the lifted base); the surrounding massif foot rises a
    little (its regional base is higher -> a smaller deficit) and the mountains above are untouched (deficit -> 0); the
    lift fades over --blend-km (no pedestal edge) and to 0 within --coast-taper-km of the ocean (R117-7: the interior
    change never touches the coasts the bathymetry joins). A through-valley descends out of the range naturally -- its
    lift fades as it leaves the mountain neighbourhood -- so exit valleys keep descending (R121-2); truly closed basins
    are detected by the next integrity pass and get outlet valleys in PASS B (R117-9)."""
    Z = Z_in.astype(np.float64)
    H, W = Z.shape
    if not interior.any():
        report["interior"] = dict(n=0, raised_km2=0.0, max_lift_m=0.0, largest=[])
        return Z_in.copy()
    blend_px = max(1, int(round(args.blend_km / med_km)))
    coast_px = max(1, int(round(args.coast_taper_km / med_km)))
    band_thresh = (args.ridge_lo + args.ridge_hi) / 2.0
    # ---- the flanking CREST field (R123-1: p90 of mountain Z within ridge_dilate_km) and the floor target ----------
    crest = _coarse_stat(Z, mtn, args.ridge_pct, args.ridge_dilate_km, med_km)
    ft_field = floor_target(crest, args.floor_lo, args.floor_hi, args.ridge_lo, args.ridge_hi)
    ft_field_precap = ft_field
    if args.floor_crest_cap > 0:
        # [v4] R117-7 mirror: an interior floor TARGET must not exceed its enclosing ridges -- cap it at
        # floor_crest_cap x the same local crest field (an LP component with crest p90 1,118 m got a
        # 1,250 m target before this cap).
        ft_field = np.minimum(ft_field, args.floor_crest_cap * crest)
    # ---- the regional VALLEY FLOOR (a low percentile of land Z) ----------------------------------------------------
    vfloor = _coarse_stat(Z, land, args.vfloor_pct, args.blend_km, med_km)  # [v3] was hard-coded 25.0
    # ---- w_interior: 1 on the interior, smoothstep -> 0 over blend_km outward (into the mountains AND the plain) ----
    d_from_int = ndimage.distance_transform_edt(~interior, sampling=(dy, dx))
    w = 1.0 - _smoothstep(np.clip(d_from_int / max(args.blend_km, 1e-6), 0.0, 1.0))
    # ---- NO-WALL taper: the lift fades to 0 within coast_taper_km of the ocean AND of any "stay-low" exempt feature
    # (the Alturasia low basin, the Riftlands, the Sil craters, the fjord districts). This grades a raised interior
    # DOWN into those features with no wall at their edge (R117-7; coordinator), and keeps the low basin's rim low.
    if no_wall.any():
        d_nw = ndimage.distance_transform_edt(~no_wall, sampling=(dy, dx))
        ctaper = _smoothstep(np.clip(d_nw / max(args.coast_taper_km, 1e-6), 0.0, 1.0))
    else:
        ctaper = np.ones((H, W))
    deficit = np.maximum(0.0, ft_field - vfloor)
    if args.lift_remap:
        # [v8] R121-2: the floor is a MINIMUM for basin floors, not an uplift of ranges -- remap the lift by
        # clamp((crest - Z) / (crest - vfloor), 0, 1) so a cell AT OR ABOVE the local crest field gets none of
        # the deficit-fill lift (full deficit at the regional low V, proportionally less approaching the crest
        # C, zero at or above it); C and V are the SAME crest/vfloor fields the floor target itself uses.
        remap = np.clip((crest - Z) / np.maximum(crest - vfloor, 1e-6), 0.0, 1.0)
        lift = (w * ctaper * deficit * remap).astype(np.float64)
        lift_remap_cells = int(((remap < 0.999) & (w * ctaper * deficit > 1.0)).sum())
    else:
        lift = (w * ctaper * deficit).astype(np.float64)              # the smooth blended lift (relief preserved)
        lift_remap_cells = 0
    Z1 = Z + lift
    # R121-2 "no lower than": clamp the residual low cells up to the tapered floor minimum. max() with a smooth,
    # monotone-decaying field never makes a pit; it only raises the deepest sub-floor cells (the basin floor) to the
    # target, leaving all relief above untouched -- a minimum, not a flattening.
    floor_min = ft_field * w * ctaper
    if args.floor_soft_band > 0:
        # [v3] below the floor minimum: a smooth tanh compression, not a hard clamp -- nothing sits more than
        # floor_soft_band x floor_min BELOW the target, and the approach is continuous (channels stay connected),
        # instead of every sub-floor cell being flattened to one exact level (the v2 defect).
        band = np.maximum(args.floor_soft_band * np.maximum(floor_min, 1.0), 1e-6)
        below = Z1 < floor_min
        comp = floor_min - band * np.tanh(np.clip((floor_min - Z1) / band, 0.0, 50.0))
        Zout_f = np.where(below, comp, Z1)
    else:
        Zout_f = np.maximum(Z1, floor_min)                                        # v2: hard clamp
    if hasattr(args,"_native_minimum"):
        Zout_f = np.maximum(Zout_f,args._native_minimum)
    applied = land & ~exempt
    Zout = np.where(applied, Zout_f, Z).astype(np.float32)
    lift = np.where(applied, Zout - Z, 0.0)
    # ---- report (per large interior component) --------------------------------------------------------------------
    lab, n = ndimage.label(interior)
    areas = ndimage.sum(a_cell, lab, np.arange(1, n + 1)) if n else np.zeros(0)
    recs = []
    raised_km2 = float(a_cell[(lift > 1.0) & interior].sum())
    for i in range(1, n + 1):
        if areas[i - 1] < 1000:
            continue
        m = lab == i
        cr = float(np.mean(crest[m]))
        ft_pre_m = round(float(np.mean(ft_field_precap[m])), 1)
        ft_post_m = round(float(np.mean(ft_field[m])), 1)
        recs.append(dict(area_km2=round(float(areas[i - 1]), 0), ridge_crest_m=round(cr, 1),
                         floor_p05_before_m=round(float(np.percentile(Z[m], 5)), 1),
                         floor_p05_after_m=round(float(np.percentile(Zout[m], 5)), 1),
                         floor_target_m=ft_post_m, floor_target_precap_m=ft_pre_m,
                         cap_changed=bool(ft_pre_m - ft_post_m > 0.5),
                         mean_lift_m=round(float(np.mean(lift[m])), 1),
                         band="high" if cr >= band_thresh else "normal"))
    recs.sort(key=lambda d: -d["mean_lift_m"])
    # [v3] texture measurement on the raised cells (5 km-window std of Z before/after) + the floor-pinned share
    raised_mask = (lift > 1.0) & interior
    tex_rad_px = max(1, int(round(5.0 / max(med_km, 1e-6))))
    tex_report = dict(window_km=5.0)
    if raised_mask.any():
        def _local_std(F, size):
            m1 = ndimage.uniform_filter(F, size=size, mode="nearest")
            m2 = ndimage.uniform_filter(F * F, size=size, mode="nearest")
            return np.sqrt(np.clip(m2 - m1 * m1, 0.0, None))
        win = 2 * tex_rad_px + 1
        std_before = _local_std(Z, win)      # fast vectorized local std (uniform_filter, not generic_filter)
        std_after = _local_std(Zout, win)
        tex_report["std_before_p50_m"] = round(float(np.percentile(std_before[raised_mask], 50)), 2)
        tex_report["std_after_p50_m"] = round(float(np.percentile(std_after[raised_mask], 50)), 2)
        tex_report["std_ratio_p50"] = round(tex_report["std_after_p50_m"] / max(tex_report["std_before_p50_m"], 1e-6), 3)
        tex_report["floor_pinned_share"] = round(float((np.abs(Zout[raised_mask] - floor_min[raised_mask]) < 0.05).sum())
                                                 / max(1, int(raised_mask.sum())), 4)
    # [v4] a per-cell floor report (not a gate): how much of the interior sits below the ENFORCED local
    # floor (should be ~0 by construction) and how much was blend/no-wall TAPERED (w x ctaper < 0.9), so
    # the per-component floor_target_m (an unweighted mean of the untapered target) is not read alone.
    wct = w * ctaper
    n_interior_px = max(1, int(interior.sum()))
    below_floor_share = round(float((interior & (Zout < 0.97 * floor_min)).sum()) / n_interior_px, 4)
    tapered_share = round(float((interior & (wct < 0.9)).sum()) / n_interior_px, 4)
    cap_cells_changed = int((((ft_field_precap - ft_field) > 0.5) & interior).sum()) if args.floor_crest_cap > 0 else 0
    cap_components_changed = int(sum(1 for r in recs if r.get("cap_changed"))) if args.floor_crest_cap > 0 else 0
    report["interior"] = dict(n=int(n), n_ge_min=int((areas >= args.min_interior_km2).sum()),
                              raised_km2=round(raised_km2, 0), max_lift_m=round(float(lift.max()), 1),
                              blend_km=args.blend_km, coast_taper_km=args.coast_taper_km, largest=recs[:25],
                              texture=tex_report, below_floor_share=below_floor_share, tapered_share=tapered_share)
    report["floor_crest_cap"] = dict(frac=args.floor_crest_cap, cells_changed=cap_cells_changed,
                                     components_changed=cap_components_changed)
    report["lift_remap"] = dict(applied=bool(args.lift_remap), cells_remapped=lift_remap_cells)
    return Zout, floor_min       # [v7] floor_min returned so --interior-hill-texture can clamp to 0.97x it


def raise_interior_lakes(Z, Z_pre, mtn_frac, cls, land, lake_id, interior, a_cell, med_km, args, report, lake_r12_all=False,
                         lake_r12_delta=False):
    """R123-2: an authored lake that is INSIDE a raised mountain interior and whose surface fell below the surrounding
    raised land rises with its basin, re-set by R12 (surface = mean of the surrounding RAISED land - 35 m); lake
    identity is unchanged. A lake counts as 'interior' only when it is embedded in mountains (its own mean mountain-
    fraction >= --mf-thresh) AND most of its shore ring sits in the raised interior -- so a large inland sea is NOT
    raised (it is reported as a conflict for the author, R121-2). Returns the set of lake cells changed."""
    changed = np.zeros(Z.shape, bool)
    raised = []; conflicts = []; all_lakes = []
    tot_shore_raised = 0; tot_shore_max_raise = 0.0
    if lake_id is None or int(lake_id.max()) == 0:
        report["interior_lakes"] = dict(n_raised=0, raised=raised, conflicts=conflicts, all_lakes=all_lakes)
        return changed
    rim_px = max(1, int(round(args.ridge_dilate_km / med_km)))
    for li in range(1, int(lake_id.max()) + 1):
        if li in getattr(args,"_native_fixed_lakes",set()):
            all_lakes.append(dict(id=int(li),native_authored_level_retained=True))
            continue
        lm = (lake_id == li)
        if not lm.any():
            continue
        ys, xs = np.where(lm)
        ya = max(0, ys.min() - rim_px); yb = min(Z.shape[0], ys.max() + rim_px + 1)
        xa = max(0, xs.min() - rim_px); xb = min(Z.shape[1], xs.max() + rim_px + 1)
        lml = (lake_id[ya:yb, xa:xb] == li)
        embedded = float(np.mean(mtn_frac[ya:yb, xa:xb][lml]))        # how much of the lake is inside mountains
        ring = ndimage.binary_dilation(lml, iterations=rim_px) & ~lml
        landl = land[ya:yb, xa:xb] & ~lml
        ring_land = ring & landl
        if not ring_land.any():
            continue
        surf = float(np.median(Z_pre[ya:yb, xa:xb][lml]))
        new_mean = float(np.mean(Z[ya:yb, xa:xb][ring_land]))        # the RAISED surrounding-land mean
        ring_int_share = float((ring_land & interior[ya:yb, xa:xb]).sum()) / max(1, int(ring_land.sum()))
        # a lake is an INTERIOR lake when MOST of it sits in a high-mountain neighbourhood (its mean mountain-fraction
        # >= the sheet's interior threshold). A mountain-ringed lake's shore is itself mostly MOUNTAIN, so the ring's
        # "interior" (non-mountain) share is low -- it is reported for info, NOT used as a gate (that wrongly excluded
        # the author's Maris lakes 1/4/6, R123-2). A large open inland sea has a low mean mountain-fraction -> excluded.
        # [v3] --lake-r12-all: the shore-ring land mean itself (not the lake) is the test -- R12 applies to EVERY
        # authored lake whose shore rose, not only ones already classed 'embedded in mountains' (the v2 defect:
        # Maris lakes 2/3 at embedded 0.43/0.42 stayed low while their shores rose). Lakes over 10,000 km2 are
        # reported as conflicts instead (too large to be a mountain-interior feature).
        old_shore_mean = float(np.mean(Z_pre[ya:yb, xa:xb][ring_land]))
        shore_rise = new_mean - old_shore_mean
        area_km2_ = float(a_cell[lm].sum())
        # [v4] --lake-r12-delta: R12 is LINEAR, so the correct re-set keeps the SAME ring both times:
        # new_surface = old_surface + (ring mean AFTER - ring mean BEFORE), not (ring mean AFTER - 35 m) --
        # the v3 rule re-derives an ABSOLUTE level from the wrong-radius ring instead of propagating the
        # ring's own rise onto the lake's own prior surface (Maris lake 1: ring +528 m but the lake +1,345 m).
        r12o_rec = None
        if lake_r12_delta and getattr(args, "lake_r12_orig", False):
            # [v5] --lake-r12-orig: the ORIGINAL R12 ring (l3_heights_v12_v1: 12-px 8-connected, no water/channels)
            ring12 = (ndimage.binary_dilation(lml, structure=np.ones((3, 3), bool), iterations=12) & ~lml & landl
                      & ~np.isin(cls[ya:yb, xa:xb], WATER_CLS))
            if ring12.any():
                old_shore_mean = float(np.mean(Z_pre[ya:yb, xa:xb][ring12]))
                new_mean = float(np.mean(Z[ya:yb, xa:xb][ring12]))
                shore_rise = new_mean - old_shore_mean
                ring_min_after = float(np.min(Z[ya:yb, xa:xb][ring12]))
                r12o_rec = dict(ring_px=12, ring_mean_before_m=round(old_shore_mean, 1),
                                ring_mean_after_m=round(new_mean, 1), ring_min_after_m=round(ring_min_after, 1))
        if lake_r12_delta:
            new_surf = surf + shore_rise
            if r12o_rec is not None:
                # [v5] R12's joint constraint: a lake never stands above its own shoreline (ring min - 2 m)
                r12o_rec["capped_by_shore"] = bool(new_surf > r12o_rec["ring_min_after_m"] - 2.0)
                new_surf = min(new_surf, ring_min_after - 2.0)
            is_interior_lake = shore_rise > D_LAKE_RING_RISE_MIN and area_km2_ <= 10000.0
            too_big = shore_rise > D_LAKE_RING_RISE_MIN and area_km2_ > 10000.0
        elif lake_r12_all:
            new_surf = new_mean - args.lake_r12_drop
            is_interior_lake = shore_rise > args.lake_r12_drop and area_km2_ <= 10000.0
            too_big = shore_rise > args.lake_r12_drop and area_km2_ > 10000.0
        else:
            new_surf = new_mean - args.lake_r12_drop
            is_interior_lake = (embedded >= args.mf_thresh)                        # v2 rule
            too_big = False
        rec = dict(lake_id=int(li), old_surface_m=round(surf, 1), new_surface_m=round(new_surf, 1),
                   surrounding_mean_m=round(new_mean, 1), embedded_mtn_frac=round(embedded, 2),
                   ring_interior_share=round(ring_int_share, 2), area_km2=round(float(a_cell[lm].sum()), 0),
                   yx=[int(ys.mean()), int(xs.mean())])
        rec["shore_rise_m"] = round(shore_rise, 1)
        if r12o_rec is not None:
            rec["r12_orig"] = r12o_rec
        all_lakes.append(dict(rec))    # [v4] report EVERY authored lake: old/new surface, ring rise, area
        if new_surf <= surf + 1.0 and not too_big:
            continue                                                  # the surrounding land did not rise above it
        if is_interior_lake:
            Z[ya:yb, xa:xb][lml] = new_surf
            changed[ya:yb, xa:xb] |= lml
            if lake_r12_delta:
                # [v4] CONTAINMENT (part of the --lake-r12-delta fix, off otherwise -- v3's own rule never
                # touched the shore): the lake's immediate shore (the 1-cell land ring) must stand >= 1 m
                # above the new surface; raise exactly the shore cells that fall short, by no more than needed.
                shore1 = ndimage.binary_dilation(lml, iterations=1) & ~lml & landl
                short = shore1 & (Z[ya:yb, xa:xb] < new_surf + 1.0)
                if hasattr(args,"_native_held"):
                    short &= ~args._native_held[ya:yb,xa:xb]
                n_short = int(short.sum())
                shore_max_raise = 0.0
                if n_short:
                    raise_to = new_surf + 1.0
                    shore_max_raise = float((raise_to - Z[ya:yb, xa:xb][short]).max())
                    Z[ya:yb, xa:xb][short] = raise_to
                    changed[ya:yb, xa:xb] |= short
                rec["shore_cells_raised"] = n_short
                rec["shore_max_raise_m"] = round(shore_max_raise, 2)
                tot_shore_raised += n_short
                tot_shore_max_raise = max(tot_shore_max_raise, shore_max_raise)
            raised.append(rec)
        elif too_big:
            rec["note"] = "shore rose but lake > 10,000 km2: reported, not raised (R121-2)"
            conflicts.append(rec)
        else:
            rec["note"] = "surrounding rose but NOT an interior lake (large/open body): reported, not raised (R121-2)"
            conflicts.append(rec)
    rule = ("R12 delta [v4]: surf = old surf + (ring mean after - ring mean before), same ring" if lake_r12_delta
            else "R12: surf = raised surrounding-land mean - 35 m")
    report["interior_lakes"] = dict(n_raised=len(raised), rule=rule, raised=raised, conflicts=conflicts,
                                    all_lakes=all_lakes,
                                    containment=dict(total_shore_cells_raised=tot_shore_raised,
                                                     max_shore_raise_m=round(tot_shore_max_raise, 2)))
    return changed


# ===================================================================================================================
def pass_plains(Z, cls, land, mtn, a_cell, med_km, args, report, rng):
    """R117-7: each drawn pass area becomes a smooth raised high plain (base ~0.70 x / saddle ~0.80 x the flanking
    ridge mean), clearly above the plains it joins and below the mountains, grading to its neighbours (no step)."""
    pmask = np.isin(cls, PASS_CLS) & land
    if not pmask.any():
        report["passes"] = dict(n=0, listed=[])
        return Z.copy(), np.zeros(Z.shape, bool)
    out = Z.astype(np.float64).copy()
    lab, n = ndimage.label(pmask)
    slices = ndimage.find_objects(lab)
    rim_px = max(1, int(round(args.ridge_dilate_km / med_km)))
    edge_px = max(1, int(round(args.pass_edge_taper_km / med_km)))
    touched = np.zeros(Z.shape, bool)
    recs = []
    pad = rim_px + edge_px + 2
    for i in range(1, n + 1):
        sl = slices[i - 1]
        if sl is None:
            continue
        ya = max(0, sl[0].start - pad); yb = min(Z.shape[0], sl[0].stop + pad)
        xa = max(0, sl[1].start - pad); xb = min(Z.shape[1], sl[1].stop + pad)
        mloc = (lab[ya:yb, xa:xb] == i)
        Zl = out[ya:yb, xa:xb]; mtnl = mtn[ya:yb, xa:xb]; al = a_cell[ya:yb, xa:xb]
        if al[mloc].sum() < 50:
            continue
        flank_share = None
        if args.pass_flank_min > 0:
            # [v9] R117-7: a true pass has mountains along its SIDES, not just high ends -- a corridor whose
            # outer 1-cell LAND boundary is mostly NOT range/lone (low land at both sides, high only at the
            # ends) gets NO pass-plain lift; it is left to the interior rules like any other land.
            landl0 = land[ya:yb, xa:xb]; clsl0 = cls[ya:yb, xa:xb]
            boundary = ndimage.binary_dilation(mloc, iterations=1) & ~mloc & landl0
            flank_land_n = int(boundary.sum())
            flank_mtn_n = int((boundary & np.isin(clsl0, [RANGE, LONE])).sum())
            flank_share = round(flank_mtn_n / flank_land_n, 3) if flank_land_n > 0 else 0.0
            if flank_share < args.pass_flank_min:
                recs.append(dict(id=int(i), area_km2=round(float(al[mloc].sum()), 0), flank_share=flank_share,
                                 lifted=False))
                continue
        rim = ndimage.binary_dilation(mloc, iterations=rim_px) & mtnl
        ridge = float(np.mean(Zl[rim])) if rim.any() else float(np.mean(Zl[mloc]))
        base, saddle = args.pass_base_frac * ridge, args.pass_saddle_frac * ridge
        d_in = ndimage.distance_transform_edt(mloc)          # deep inside -> the saddle; the pass edge -> the base
        sp = np.clip(d_in / max(1.0, 1.5 * edge_px), 0.0, 1.0)
        target = base + (saddle - base) * sp
        base_field = np.full(Zl.shape, base, np.float64)
        open_edge = None; cap_applied_m = 0.0; edge_len_km = 0.0
        if args.pass_open_grade > 0:
            # [v8] --pass-open-grade: an "open" edge cell is a corridor cell with a non-corridor, NON-mountain
            # land neighbour more than 150 m below THIS cell's own local target; cap the target (and the base
            # floor) at Z_open_edge + S x 1000 x d_open_km (d_open: in-corridor distance to the nearest open
            # edge, km; Z_open_edge: the lowland just outside that edge, 10-km-smoothed along it), so the plain
            # ramps UP from the lowland at slope S instead of stepping to the base fraction. Edges against
            # mountains (no open neighbour) are unaffected -- base_field stays the plain scalar there.
            landl = land[ya:yb, xa:xb]
            nonmtn_land = landl & ~mloc & ~mtnl
            OFFS8 = ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))
            open_edge_m = np.zeros(mloc.shape, bool)
            outside_val = np.full(mloc.shape, np.inf)
            for oy_, ox_ in OFFS8:
                sh_mask = np.zeros(mloc.shape, bool); sh_Z = np.full(mloc.shape, np.inf)
                ys0, ys1 = max(0, -oy_), mloc.shape[0] - max(0, oy_)
                xs0, xs1 = max(0, -ox_), mloc.shape[1] - max(0, ox_)
                yd0, yd1 = max(0, oy_), mloc.shape[0] - max(0, -oy_)
                xd0, xd1 = max(0, ox_), mloc.shape[1] - max(0, -ox_)
                sh_mask[yd0:yd1, xd0:xd1] = nonmtn_land[ys0:ys1, xs0:xs1]
                sh_Z[yd0:yd1, xd0:xd1] = Zl[ys0:ys1, xs0:xs1]
                cond = mloc & sh_mask & ((target - sh_Z) > 150.0)
                open_edge_m |= cond
                outside_val = np.where(cond, np.minimum(outside_val, sh_Z), outside_val)
            if open_edge_m.any():
                edge_len_km = round(float(open_edge_m.sum()) * med_km, 1)
                sigma_px = max(1.0, 10.0 / med_km)
                have_val = open_edge_m & np.isfinite(outside_val)
                vals = np.where(have_val, outside_val, 0.0)
                wts = have_val.astype(np.float64)
                num = ndimage.gaussian_filter(vals, sigma=sigma_px, mode="nearest")
                den = ndimage.gaussian_filter(wts, sigma=sigma_px, mode="nearest")
                smoothed = np.where(den > 1e-9, num / den, vals)
                _, (iy_, ix_) = ndimage.distance_transform_edt(~open_edge_m, return_indices=True)
                d_open_km = ndimage.distance_transform_edt(~open_edge_m) * med_km
                z_open_edge = smoothed[iy_, ix_]
                cap = z_open_edge + args.pass_open_grade * 1000.0 * d_open_km
                base_field = np.minimum(base_field, cap)
                target_precap = target
                target = np.minimum(target, cap)
                cap_applied_m = float(np.max((target_precap - target)[mloc])) if mloc.any() else 0.0
                open_edge = open_edge_m
        noise = rng.standard_normal(Zl.shape).astype(np.float32)
        noise = ndimage.gaussian_filter(noise, sigma=max(1.0, edge_px / 2))
        sd = noise[mloc].std()
        noise = noise / max(1e-6, sd) * args.pass_var_m
        newz = target + noise
        wedge = np.clip(d_in / max(1.0, edge_px), 0.0, 1.0)
        wedge = wedge * wedge * (3 - 2 * wedge)              # grade to neighbours over edge_px (no step)
        nz = wedge * newz + (1 - wedge) * np.maximum(Zl, np.minimum(Zl, base_field))
        nz = np.maximum(nz, Zl * (1 - wedge) + base_field * wedge - args.pass_var_m)   # base is a MINIMUM above the plains
        writable = mloc
        if hasattr(args,"_native_held"):
            writable = mloc & ~args._native_held[ya:yb,xa:xb]
            nz = np.maximum(nz,args._native_minimum[ya:yb,xa:xb])
        Zl[writable] = nz[writable]
        out[ya:yb, xa:xb] = Zl
        touched[ya:yb, xa:xb] |= writable
        open_rec = None
        if open_edge is not None:
            gy_, gx_ = np.gradient(Zl, med_km * 1000.0, med_km * 1000.0)
            slope_after = np.hypot(gy_, gx_)
            open_rec = dict(open_edge_km=edge_len_km, max_cap_applied_m=round(cap_applied_m, 1),
                            max_slope_at_open_edge_after=round(float(np.max(slope_after[open_edge])), 4))
        rec = dict(id=int(i), area_km2=round(float(al[mloc].sum()), 0), ridge_mean_m=round(ridge, 1),
                  base_m=round(base, 1), saddle_m=round(saddle, 1),
                  now_p10=round(float(np.percentile(Zl[mloc], 10)), 1),
                  now_max=round(float(Zl[mloc].max()), 1))
        if open_rec is not None:
            rec.update(open_rec)
        if flank_share is not None:
            rec["flank_share"] = flank_share
            rec["lifted"] = True
        recs.append(rec)
    recs.sort(key=lambda d: -d["area_km2"])
    report["passes"] = dict(n=len(recs), listed=recs[:40])
    if args.pass_flank_min > 0:
        report["passes"]["flank_min"] = args.pass_flank_min
        report["passes"]["n_flank_blocked"] = int(sum(1 for r in recs if r.get("lifted") is False))
        report["passes"]["km2_flank_blocked"] = round(
            sum(r["area_km2"] for r in recs if r.get("lifted") is False), 0)
    return out.astype(np.float32), touched


# ===================================================================================================================
def _smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _descend_to_sink(Zc, landc, y, x, max_steps=100000):
    """Gradient-descend from (y,x) over 8-neighbours to the basin's local minimum (its true floor). The integrity
    report point is representative, not the deepest cell; this walks downhill to the sink."""
    H, W = Zc.shape
    cy, cx = int(y), int(x)
    for _ in range(max_steps):
        best = Zc[cy, cx]; by, bx = cy, cx
        for dy_ in (-1, 0, 1):
            for dx_ in (-1, 0, 1):
                ny, nx = cy + dy_, cx + dx_
                if 0 <= ny < H and 0 <= nx < W and landc[ny, nx] and Zc[ny, nx] < best:
                    best = Zc[ny, nx]; by, bx = ny, nx
        if by == cy and bx == cx:
            break
        cy, cx = by, bx
    return cy, cx


def _dijkstra_saddle(Zc, start_mask, target_mask, cap_px=None):
    """Least-'barrier' path from any start cell to any target cell: minimise the maximum elevation seen along the path
    (a lowest-saddle route). Returns the path cell list (y,x) in the crop, or None. cap_px bounds the search radius
    from the start bounding box (keeps the heap small on large crops)."""
    H, W = Zc.shape
    cost = np.full((H, W), np.inf, np.float64)
    prev = np.full(H * W, -1, np.int64)
    pq = []
    ys, xs = np.where(start_mask)
    if ys.size == 0:
        return None
    if cap_px is not None:
        ylo = max(0, int(ys.min()) - cap_px); yhi = min(H, int(ys.max()) + cap_px + 1)
        xlo = max(0, int(xs.min()) - cap_px); xhi = min(W, int(xs.max()) + cap_px + 1)
    else:
        ylo, yhi, xlo, xhi = 0, H, 0, W
    for y, x in zip(ys, xs):
        c = float(Zc[y, x])
        if c < cost[y, x]:
            cost[y, x] = c
            heapq.heappush(pq, (c, y * W + x))
    hit = None
    while pq:
        c, idx = heapq.heappop(pq)
        y, x = idx // W, idx % W
        if c > cost[y, x]:
            continue
        if target_mask[y, x]:
            hit = idx
            break
        for dy_, dx_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy_, x + dx_
            if ylo <= ny < yhi and xlo <= nx < xhi:
                nc = c if Zc[ny, nx] <= c else float(Zc[ny, nx])
                if nc < cost[ny, nx]:
                    cost[ny, nx] = nc
                    prev[ny * W + nx] = idx
                    heapq.heappush(pq, (nc, ny * W + nx))
    if hit is None:
        return None
    path = []
    idx = hit
    while idx >= 0:
        path.append((idx // W, idx % W))
        idx = prev[idx]
    return path[::-1]


def _local_std_km(F, med_km, win_km):
    """[v7] fast vectorized local std of F over a win_km window (uniform_filter, not generic_filter)."""
    rad_px = max(1, int(round(win_km / max(med_km, 1e-6))))
    size = 2 * rad_px + 1
    m1 = ndimage.uniform_filter(F.astype(np.float64), size=size, mode="nearest")
    m2 = ndimage.uniform_filter(F.astype(np.float64) ** 2, size=size, mode="nearest")
    return np.sqrt(np.clip(m2 - m1 * m1, 0.0, None))


def _turn_angle_stats(path, med_km, dy, dx, bin_km=5.0, stride_km=5.0):
    """[v7] the path's max turning angle per bin_km of arc length: at each vertex of a DOWNSAMPLED copy of the
    path (about stride_km apart), the angle (deg, 0=straight, 180=reversal) between the incoming and outgoing
    segment vectors (physical units); binned by arc-length position into bin_km-wide bins, summed per bin, and
    the MAX bin total reported. The downsampling matters: ANY non-axis-aligned line on a 4-connected pixel
    grid alternates single-pixel E/S (etc) steps (a Bresenham staircase) that would otherwise swamp the
    reading with a raster artifact unrelated to the real, tens-of-km-scale right-angle bends this measures.
    Applied identically before/after smoothing, so the comparison is fair."""
    stride = max(1, int(round(stride_km / max(med_km, 1e-6))))
    pts = path[::stride]
    if pts[-1] != path[-1]:
        pts = list(pts) + [path[-1]]
    n = len(pts)
    if n < 3:
        return 0.0
    Y = np.array([p[0] for p in pts], np.float64) * dy
    X = np.array([p[1] for p in pts], np.float64) * dx
    seg = np.stack([np.diff(Y), np.diff(X)], axis=1)
    s = np.concatenate([[0.0], np.cumsum(np.hypot(seg[:, 0], seg[:, 1]))])
    v1 = seg[:-1]; v2 = seg[1:]
    n1 = np.hypot(v1[:, 0], v1[:, 1]); n2 = np.hypot(v2[:, 0], v2[:, 1])
    ok = (n1 > 1e-9) & (n2 > 1e-9)
    dot = (v1[:, 0] * v2[:, 0] + v1[:, 1] * v2[:, 1])
    cosang = np.zeros(v1.shape[0])
    cosang[ok] = np.clip(dot[ok] / (n1[ok] * n2[ok]), -1.0, 1.0)
    ang_deg = np.degrees(np.arccos(cosang))
    s_mid = s[1:-1]
    if ang_deg.size == 0 or s[-1] <= 0:
        return 0.0
    nbins = max(1, int(np.ceil(s[-1] / bin_km)))
    binned = np.zeros(nbins)
    idx = np.clip((s_mid / bin_km).astype(int), 0, nbins - 1)
    for i_, a_ in zip(idx, ang_deg):
        binned[i_] += a_
    return float(binned.max()) if binned.size else 0.0


def smooth_outlet_path(path, med_km, dy, dx, sigma_km, landc):
    """[v7] --outlet-path-smooth: the raw Dijkstra path (4-connected steps -- a stepped trench with right-angle
    bends) is smoothed in physical units before the cross-section is stamped: a Gaussian along the path (sigma
    = sigma_km, endpoints FIXED at the original sink and target), re-sampled at about one cell of spacing, with
    off-land interior points snapped to the nearest land cell (distance_transform_edt). The thalweg stays
    strictly descending because _carve_path interpolates it by the new path's own cumulative arc length, which
    is non-decreasing by construction; exact-duplicate consecutive points (possible after smoothing a sharp
    bend) are removed so no flat step remains. Returns (new_path, report_dict); on a degenerate input (too
    short / zero arc length) returns the ORIGINAL path unchanged with report_dict=None."""
    n0 = len(path)
    turn_before = _turn_angle_stats(path, med_km, dy, dx)
    if sigma_km <= 0 or n0 < 3:
        return path, None
    Y0 = np.array([p[0] for p in path], np.float64)
    X0 = np.array([p[1] for p in path], np.float64)
    sigma_px = max(sigma_km / max(med_km, 1e-6), 1e-6)
    Ys = ndimage.gaussian_filter1d(Y0, sigma=sigma_px, mode="nearest")
    Xs = ndimage.gaussian_filter1d(X0, sigma=sigma_px, mode="nearest")
    Ys[0], Xs[0] = Y0[0], X0[0]
    Ys[-1], Xs[-1] = Y0[-1], X0[-1]
    seg = np.stack([np.diff(Ys) * dy, np.diff(Xs) * dx], axis=1)
    s = np.concatenate([[0.0], np.cumsum(np.hypot(seg[:, 0], seg[:, 1]))])
    total = float(s[-1])
    if total <= 1e-6:
        return path, None
    n_new = max(2, int(round(total / max(med_km, 1e-6))) + 1)
    targets = np.linspace(0.0, total, n_new)
    Yr = np.interp(targets, s, Ys)
    Xr = np.interp(targets, s, Xs)
    H, W = landc.shape
    Yi = np.clip(np.round(Yr).astype(np.int64), 0, H - 1)
    Xi = np.clip(np.round(Xr).astype(np.int64), 0, W - 1)
    Yi[0], Xi[0] = path[0]
    Yi[-1], Xi[-1] = path[-1]
    n_snapped = 0
    if not landc.all():
        _, (iy_land, ix_land) = ndimage.distance_transform_edt(~landc, return_indices=True)
        for i_ in range(1, n_new - 1):
            if not landc[Yi[i_], Xi[i_]]:
                Yi[i_], Xi[i_] = iy_land[Yi[i_], Xi[i_]], ix_land[Yi[i_], Xi[i_]]
                n_snapped += 1
    new_path = []
    for yy, xx in zip(Yi.tolist(), Xi.tolist()):
        if not new_path or (yy, xx) != new_path[-1]:
            new_path.append((yy, xx))
    if len(new_path) < 2:
        return path, None
    turn_after = _turn_angle_stats(new_path, med_km, dy, dx)
    rec = dict(sigma_km=sigma_km, n_cells_before=n0, n_cells_after=len(new_path), land_snapped=n_snapped,
              max_turn_deg_per_5km_before=round(turn_before, 1), max_turn_deg_per_5km_after=round(turn_after, 1))
    return new_path, rec


def add_interior_hill_texture(Z, Z_pre, interior, land, lake_id, floor_min, a_cell, med_km, dy, dx, slug, args, report):
    """[v7] --interior-hill-texture AMP_M (R121-2 "raised plains with some hill character", R19 variance about
    100 m): on raised interior cells (lift = Z - Z_pre > 50 m) where the base was a smooth sediment fill (5
    km-window std(Z) < AMP_M/2), adds band-limited isotropic noise (a difference-of-Gaussians band-pass of a
    stable sha256-seeded field, short/long cutoff D_TEXTURE_WL_LO_KM / D_TEXTURE_WL_HI_KM = 4/20 km) scaled so
    its own 5 km-window std reaches about AMP_M/2 on the flat cells; faded to 0 over --blend-km at the interior
    edge (the same smoothstep distance-to-interior taper interior_floor uses) and set to exactly 0 on lake
    cells (R123-2 lakes rise with R12, not with texture) -- the interior mask already excludes every other
    exempt / protected cell, so no second mask is needed there; never lets a textured cell fall below 0.97x
    the enforced floor. The "within 5 km of an outlet thalweg" fade is NOT possible here (pass A has no outlet
    info yet) -- it is applied later, in basin_outlets() / PASS B, by _defade_texture_near_thalweg()."""
    amp = float(args.interior_hill_texture)
    lift = Z - Z_pre
    raised_mask = interior & land & (lift > 50.0)
    rep = dict(applied_m=amp, wavelengths_km=[D_TEXTURE_WL_LO_KM, D_TEXTURE_WL_HI_KM], cells_textured=0)
    if amp <= 0 or not raised_mask.any():
        report["interior_hill_texture"] = rep
        return Z
    std5_pre = _local_std_km(Z, med_km, 5.0)
    flat_mask = raised_mask & (std5_pre < amp * D_TEXTURE_FLAT_STD_FRAC)
    texture_mask = flat_mask & (lake_id <= 0)
    floor_pinned_v6 = float((raised_mask & (np.abs(Z - floor_min) < 1.0)).sum()) / max(1, int(raised_mask.sum()))
    if not texture_mask.any():
        rep["floor_pinned_share_v6"] = round(floor_pinned_v6, 4)
        rep["floor_pinned_share_v7"] = round(floor_pinned_v6, 4)
        report["interior_hill_texture"] = rep
        return Z
    seed = int(hashlib.sha256(("interiorhills:" + slug).encode()).hexdigest()[:8], 16)
    rng2 = np.random.default_rng(seed)
    base_noise = rng2.standard_normal(Z.shape).astype(np.float32)
    g_lo = ndimage.gaussian_filter(base_noise, sigma=max(D_TEXTURE_WL_LO_KM / max(med_km, 1e-6), 1e-6))
    g_hi = ndimage.gaussian_filter(base_noise, sigma=max(D_TEXTURE_WL_HI_KM / max(med_km, 1e-6), 1e-6))
    band = (g_lo - g_hi).astype(np.float64)
    band -= band[texture_mask].mean()
    bstd = band[texture_mask].std()
    if bstd > 1e-9:
        band /= bstd
    band_std5 = _local_std_km(band, med_km, 5.0)
    med_band_std5 = float(np.median(band_std5[texture_mask])) if texture_mask.any() else 0.0
    # [v7] PER-PIXEL (not one sheet-wide scalar) normalization: a difference-of-Gaussians band-pass carries real
    # low-frequency content near its 20 km cutoff, so a single global scale (amp/2 over the MEDIAN local std)
    # let some basins -- wherever the band's own local variability happened to run low, so a big global scale was
    # needed to bring the TYPICAL cell up to amp/2 -- inherit a much larger low-frequency swing elsewhere (a
   # 300+ m excursion was measured on a flat ET sediment fill with amp=100 before this fix). Scaling PER PIXEL by
    # that pixel's own local std keeps every textured cell's 5 km neighbourhood close to the SAME target
    # (amp x D_TEXTURE_FLAT_STD_FRAC), and a hard clip at 2x amp is kept as a safety bound regardless.
    scale_field = (amp * D_TEXTURE_FLAT_STD_FRAC) / np.maximum(band_std5, 0.15 * max(med_band_std5, 1e-6))
    texture_field = band * scale_field
    d_from_int = ndimage.distance_transform_edt(~interior, sampling=(dy, dx))
    w_edge = 1.0 - _smoothstep(np.clip(d_from_int / max(args.blend_km, 1e-6), 0.0, 1.0))
    delta = np.clip(texture_field * w_edge, -2.0 * amp, 2.0 * amp)
    Z2 = Z.copy()
    Z2[texture_mask] = Z[texture_mask] + delta[texture_mask]
    Z2[texture_mask] = np.maximum(Z2[texture_mask], 0.97 * floor_min[texture_mask])
    std5_post = _local_std_km(Z2, med_km, 5.0)
    floor_pinned_v7 = float((raised_mask & (np.abs(Z2 - floor_min) < 1.0)).sum()) / max(1, int(raised_mask.sum()))

    def _pct(arr_):
        return dict(p10=round(float(np.percentile(arr_, 10)), 2), p50=round(float(np.percentile(arr_, 50)), 2),
                   p90=round(float(np.percentile(arr_, 90)), 2))
    rep.update(cells_textured=int(texture_mask.sum()), seed=seed,
              std_5km_before_m=_pct(std5_pre[raised_mask]), std_5km_after_m=_pct(std5_post[raised_mask]),
              floor_pinned_share_v6=round(floor_pinned_v6, 4), floor_pinned_share_v7=round(floor_pinned_v7, 4))
    report["interior_hill_texture"] = rep
    return Z2.astype(np.float32)


def _defade_texture_near_thalweg(Zc, path, interior_c, landc, med_km, dy, dx, defade_km=D_TEXTURE_DEFADE_KM):
    """[v7] the --interior-hill-texture "within 5 km of any outlet thalweg" fade: run from basin_outlets() AFTER
    a path's own cross-section carve, on the SAME crop. Builds a distance-to-path field (EDT), fades a local
    smoothing (sigma about the texture band's long wavelength) from full weight at the thalweg to 0 at
    defade_km, and blends it in only on interior land cells (the corridor's own carved cells are already set
    by _carve_path and are left alone here -- this only smooths the fringe the cross-section did not directly
    touch)."""
    if not path or not interior_c.any():
        return 0, 0.0
    H, W = Zc.shape
    path_mask = np.zeros((H, W), bool)
    for py, px in path:
        if 0 <= py < H and 0 <= px < W:
            path_mask[py, px] = True
    if not path_mask.any():
        return 0, 0.0
    dist_km = ndimage.distance_transform_edt(~path_mask, sampling=(dy, dx))
    fade = 1.0 - _smoothstep(np.clip(dist_km / max(defade_km, 1e-6), 0.0, 1.0))
    apply_mask = interior_c & landc & (fade > 0.01) & ~path_mask
    if not apply_mask.any():
        return 0, 0.0
    sigma_px = max(D_TEXTURE_WL_HI_KM / max(med_km, 1e-6) / 2.0, 1.0)
    Zsmooth = ndimage.gaussian_filter(Zc, sigma=sigma_px, mode="nearest")
    before = Zc[apply_mask].copy()
    blended = fade[apply_mask] * Zsmooth[apply_mask] + (1.0 - fade[apply_mask]) * Zc[apply_mask]
    Zc[apply_mask] = blended
    max_change = float(np.abs(blended - before).max()) if before.size else 0.0
    return int(apply_mask.sum()), round(max_change, 3)


def basin_outlets(Z_in, land, mtn, a_cell, med_km, dy, dx, args, report, basins, keep_sinks, sea_mask=None,
                  basins_raster=None, lake_id=None, interior=None, exempt=None):
    """R117-9: carve a GRADED VALLEY outlet (a U/parabolic cross-section of outlet_w_km half-width, a monotone
    descending thalweg) for each in-mountain closed basin >= basin_min_km2, EXCEPT the <=keep_endorheic sinks in
    keep_sinks. The valley may cut as deep as it needs (clamped at the original surface: never raises), capped at
    outlet_max_cut for safety."""
    Z = Z_in.astype(np.float64).copy()
    H, W = Z.shape
    cand = [b for b in basins if b.get("area_km2", 0) >= args.basin_min_km2 and b.get("in_mountain", True)]
    cand.sort(key=lambda b: -b["area_km2"])
    mg = max(2, int(round(args.outlet_margin_km / med_km)))
    half = max(1, int(round(args.outlet_w_km / med_km)))
    # [v3] --outlet-side-deg: size the crop wide enough for graded side walls to reach the deepest plausible cut
    if args.outlet_side_deg > 0:
        tan_deg = float(np.tan(np.radians(args.outlet_side_deg)))
        side_reach_km = (args.outlet_max_cut / max(tan_deg, 1e-6)) / 1000.0
        side_half_km = args.outlet_w_km + side_reach_km   # [v3] the physical radius cutoff (km) -- NOT a pixel count
        side_half = max(half, int(round(side_half_km / med_km)))  # the PIXEL half-width for the box slice bounds
    else:
        tan_deg = 0.0; side_half = half; side_half_km = args.outlet_w_km
    carved = []; skipped = []; unoutleted = []; filled = []
    basin_lab_full = None
    if args.outlet_fill_spill and basins_raster is not None:
        # basins_raster: 1 Riftlands sub-basin, 2 endorheic basin (the INTEGRITY producer's OWN sanctioning,
        # a separate mechanism from our --keep-endorheic choice here), 3 unresolved -- any of the three is
        # a closed depression whose extent we must exclude from the fill-spill target search
        basin_lab_full, _n_basin_lab = ndimage.label(basins_raster > 0)
    # [v11] fix 1 (the integrator's bounded rule): the FILL stays INSIDE the integrity pass's own basin
    # component, never the raw below-L flood (which can cross into the surrounding lowlands past any one
    # basin -- found on real ET data when a window-growing approach was tried first). Value 2 (sanctioned)
    # and value 3 (unresolved) are labelled SEPARATELY, 8-connected, exactly as read_basins() does -- never
    # merged together. Read ONCE on the full sheet, before the per-basin loop.
    lab_v2_full = lab_v3_full = None
    slices_v2 = slices_v3 = None
    if args.outlet_fill_basin_mask and basins_raster is not None:
        lab_v2_full, _n_v2 = ndimage.label(basins_raster == 2, structure=np.ones((3, 3), bool))
        lab_v3_full, _n_v3 = ndimage.label(basins_raster == 3, structure=np.ones((3, 3), bool))
        slices_v2 = ndimage.find_objects(lab_v2_full)
        slices_v3 = ndimage.find_objects(lab_v3_full)

    def _carve_path(Zc_, landc_, path_, floor_, tgt_z_, thal_override=None):
        """[v4] shared graded-valley carve (factored out of the per-basin loop so --outlet-fill-spill can
        reuse it): descends the thalweg monotonically from floor_ to tgt_z_ along path_, with graded banks
        / side walls exactly as the normal outlet carve. [v9] thal_override, if given, is a per-path-cell
        thalweg (same length as path_, physical units) used VERBATIM instead of the floor_->tgt_z_ linear
        interpolation -- --outlet-mode spill's own ratchet profile; every existing call site passes None
        (bit-exact to v8)."""
        npath_ = len(path_)
        if args.outlet_side_deg > 0:
            relief_b = float(np.max(Zc_[landc_])) - floor_ if landc_.any() else 0.0
            side_reach_km_b = max(side_reach_km, 1.2 * relief_b / max(tan_deg, 1e-6) / 1000.0)
            side_half_km_b = args.outlet_w_km + side_reach_km_b
            side_half_b = max(half, int(round(side_half_km_b / med_km)))
        else:
            side_half_km_b = side_half_km; side_half_b = side_half
        dists_ = [0.0]
        for kk in range(1, npath_):
            py, px = path_[kk]; qy, qx = path_[kk - 1]
            dists_.append(dists_[-1] + float(np.hypot((py - qy) * dy, (px - qx) * dx)))
        total_ = max(dists_[-1], 1e-6)
        max_r_cut_km_ = 0.0
        max_side_deg_measured_ = 0.0
        touched_ = np.zeros(Zc_.shape, bool)   # [v4] exactly the cells THIS carve actually lowered
        for kk, (py, px) in enumerate(path_):
            thal = thal_override[kk] if thal_override is not None else \
                   floor_ + (tgt_z_ - floor_) * (dists_[kk] / total_)
            hw = side_half_b if args.outlet_side_deg > 0 else half
            y1 = max(0, py - hw); y2 = min(Zc_.shape[0], py + hw + 1)
            x1 = max(0, px - hw); x2 = min(Zc_.shape[1], px + hw + 1)
            yy, xx = np.meshgrid(np.arange(y1, y2), np.arange(x1, x2), indexing="ij")
            r_km = np.hypot((yy - py) * dy, (xx - px) * dx)
            sub = Zc_[y1:y2, x1:x2]
            if args.outlet_side_deg > 0:
                edge_level = thal + args.outlet_bank_slope * args.outlet_w_km * 1000.0
                side_m = np.maximum(0.0, (r_km - args.outlet_w_km) * 1000.0)
                lvl = np.where(r_km <= args.outlet_w_km, thal + args.outlet_bank_slope * r_km * 1000.0,
                              edge_level + side_m * tan_deg)
                within = (r_km <= side_half_km_b) & landc_[y1:y2, x1:x2]
            else:
                lvl = thal + args.outlet_bank_slope * r_km * 1000.0
                within = (r_km <= args.outlet_w_km) & landc_[y1:y2, x1:x2]
            cut_here = within & (sub > lvl)
            newsub = np.where(cut_here, np.maximum(lvl, sub - args.outlet_max_cut), sub)
            final_local = np.minimum(sub, newsub)
            if hasattr(args,"_native_minimum"):
                final_local = np.maximum(final_local,args._native_minimum[ya+y1:ya+y2,xa+x1:xa+x2])
            if cut_here.any():
                touched_[y1:y2, x1:x2] |= cut_here
                max_r_cut_km_ = max(max_r_cut_km_, float(r_km[cut_here].max()))
                if args.outlet_side_deg > 0:
                    uncapped = cut_here & (r_km > args.outlet_w_km) & (np.abs(final_local - lvl) < 1.0)
                    if uncapped.any() and final_local.shape[0] > 2 and final_local.shape[1] > 2:
                        gy_, gx_ = np.gradient(final_local, dy * 1000.0, dx * 1000.0)
                        deg_field = np.degrees(np.arctan(np.hypot(gy_, gx_)))
                        inner = np.zeros_like(uncapped); inner[1:-1, 1:-1] = True
                        um = uncapped & inner
                        if um.any():
                            max_side_deg_measured_ = max(max_side_deg_measured_, float(np.percentile(deg_field[um], 95)))
            Zc_[y1:y2, x1:x2] = final_local
        return npath_, total_, max_r_cut_km_, max_side_deg_measured_, touched_

    def _outlet_spill(Zc_, Zorigc_, landc_, exemptc_, acellc_, path_, floor_):
        """[v9] --outlet-mode spill (R117-9 / R121-2): replaces the straight-line floor_->target thalweg with
        a FILL + NOTCH pair, so a low basin behind a high rim no longer gets a deep linear gorge cut through
        the whole range.
          (a) S = the maximum ORIGINAL (pre-carve) height along path_ (the col: the single highest path cell
              -- path_ is a minimax/lowest-barrier route, so this IS the true barrier height it must cross;
              the spec's "up to the first cell lower than the floor" is the common case, but a path that
              dips through an intermediate, even-lower saddle before the true high barrier needs the GLOBAL
              argmax, not the first sub-floor cell, or a later taller crossing gets mistaken for "downstream"
              of a false col and ratchet-carved far too deep -- found and fixed in this builder's own v9
              proof run, see the build report).
          (b) L = max(floor_, S - args.outlet_max_notch_m): the notch level.
          (c) FILL: the connected depression below L, flood-filled from the sink (8-connected, never crossing
              water, exempt cells, or the crop boundary), rises to L minus a gentle 0.3 m/km drainage gradient
              toward the col -- a MAXIMUM (it only raises a cell, never lowers one, so texture above the fill
              level survives).
          (d) NOTCH: carve path_'s existing cross-section (reusing _carve_path) with a thalweg that is FLAT at
              L from the sink through the col (the basin side is already filled near L by step c, so this
              leg is normally a no-op cut) and, ONLY DOWNSTREAM of the col, the LOWER of a straight 2 m/km
              pace line from L and the terrain's own NET drop from the col (orig_h[col] - orig_h[k])
              subtracted from L -- i.e. the terrain's own profile shifted down by the SAME (S - L) notch
              depth cut at the col, wherever that net drop is gentler than the pace line; this bounds the
              downstream cut to at most max(S - L, a local rise above the pace line) regardless of path
              length (a per-SEGMENT ratchet -- summing every downhill step with no credit for the matching
              uphill ones -- was tried first and blew up past 10,000 m on a winding multi-hundred-km ET
              outlet; this net-drop form does not, see the build report). Carving stops at the first path
              cell past the col whose natural (uncarved) height is already below the thalweg there (natural
              drainage takes over from that point).
        Returns (carve_stats, info): carve_stats is exactly what _carve_path returns (so --outlet-slope-limit
        / the caller's measurement code needs no change); info carries the new per-basin report fields."""
        npath_s = len(path_)
        orig_h = [float(Zorigc_[p]) for p in path_]
        k_col = int(np.argmax(orig_h))
        S = orig_h[k_col]
        T_b = None
        if args.outlet_mode in ("floorfill", "valley"):
            # [v10] R121-2 / R123-1 set the FILL: the basin's crest-scaled floor band, never the col
            reg_src = (Zorigc_ < S) & landc_ & ~exemptc_
            lab_r, _n_r = ndimage.label(reg_src, structure=np.ones((3, 3), bool))
            s_lab = int(lab_r[path_[0][0], path_[0][1]])
            if s_lab > 0:
                reg_ = lab_r == s_lab
                ring_ = (ndimage.binary_dilation(reg_, iterations=max(1, int(round(args.ridge_dilate_km / med_km))))
                         & ~reg_ & landc_)
                rim_p = float(np.percentile(Zorigc_[ring_], args.ridge_pct)) if ring_.any() else S
            else:
                rim_p = S
            T_b = float(floor_target(rim_p, args.floor_lo, args.floor_hi, args.ridge_lo, args.ridge_hi))
            # [v10] valley: fill only where needed so the cut through the col is at most --outlet-max-notch-m
            L = max(floor_, S - args.outlet_max_notch_m) if args.outlet_mode == "valley" else min(max(floor_, T_b), S - 1.0)
        else:
            L = max(floor_, S - args.outlet_max_notch_m)
        col_y, col_x = path_[k_col]
        # ---- (c) FILL: the connected depression below L, flooded from the sink, never crossing water/exempt --
        flood_src = (Zc_ < L) & landc_ & ~exemptc_
        lab_f, _n_f = ndimage.label(flood_src, structure=np.ones((3, 3), bool))
        sy0, sx0 = path_[0]
        sink_lab = int(lab_f[sy0, sx0])
        fill_area_km2 = fill_vol_km3 = max_raise_m = 0.0
        basin_mask_component_area_km2 = 0.0
        basin_mask_exceeded_old_crop = False
        basin_mask_fallback = False
        raise_here = np.zeros(Zc_.shape, bool)
        Zw, landw, exemptw, acellw = Zc_, landc_, exemptc_, acellc_
        wya, wyb, wxa, wxb = ya, yb, xa, xb
        col_y_w, col_x_w = col_y, col_x
        if sink_lab > 0:
            flood_mask = lab_f == sink_lab
            use_mask_fill = False
            if (args.outlet_fill_basin_mask and args.outlet_mode in ("floorfill", "valley")
                    and lab_v2_full is not None):
                # [v11] fix 1: the fill stays INSIDE the integrity pass's own basin component (never the raw
                # below-L flood). Check value-2 then value-3 at the sink's full-sheet position (never merged).
                gy0_, gx0_ = int(sy0 + ya), int(sx0 + xa)
                comp_id = 0; lab_src = None; sl = None
                v2id = int(lab_v2_full[gy0_, gx0_])
                if v2id > 0:
                    comp_id, lab_src, sl = v2id, lab_v2_full, slices_v2[v2id - 1]
                else:
                    v3id = int(lab_v3_full[gy0_, gx0_])
                    if v3id > 0:
                        comp_id, lab_src, sl = v3id, lab_v3_full, slices_v3[v3id - 1]
                if comp_id > 0:
                    ysl, xsl = sl
                    bya = max(0, ysl.start - 2); byb = min(H, ysl.stop + 2)
                    bxa = max(0, xsl.start - 2); bxb = min(W, xsl.stop + 2)
                    comp_mask_w = lab_src[bya:byb, bxa:bxb] == comp_id
                    basin_mask_component_area_km2 = float(a_cell[bya:byb, bxa:bxb][comp_mask_w].sum())
                    basin_mask_exceeded_old_crop = bool(bya < ya or byb > yb or bxa < xa or bxb > xb)
                    wya, wyb, wxa, wxb = bya, byb, bxa, bxb
                    Zw = Z[wya:wyb, wxa:wxb]
                    landw = land[wya:wyb, wxa:wxb]
                    exemptw = exempt[wya:wyb, wxa:wxb] if exempt is not None else np.zeros(Zw.shape, bool)
                    acellw = a_cell[wya:wyb, wxa:wxb]
                    col_y_w, col_x_w = col_y + ya - wya, col_x + xa - wxa
                    flood_mask = comp_mask_w
                    use_mask_fill = True
                else:
                    basin_mask_fallback = True
            yy_, xx_ = np.meshgrid(np.arange(Zw.shape[0]), np.arange(Zw.shape[1]), indexing="ij")
            d_col_km = np.hypot((yy_ - col_y_w) * dy, (xx_ - col_x_w) * dx)
            fill_target = L - 0.3 * d_col_km
            if use_mask_fill:
                raise_here = flood_mask & landw & ~exemptw & (Zw < L) & (fill_target > Zw)
            else:
                raise_here = flood_mask & (fill_target > Zw)
            if raise_here.any():
                delta = fill_target[raise_here] - Zw[raise_here]
                fill_area_km2 = float(acellw[raise_here].sum())
                fill_vol_km3 = float((delta / 1000.0 * acellw[raise_here]).sum())
                max_raise_m = float(delta.max())
                Zw[raise_here] = fill_target[raise_here]
        # ---- (d) NOTCH: flat at L through the col; downstream of the col the thalweg is the LOWER of (i) a
        # straight 2 m/km pace line from L and (ii) the natural terrain's own NET drop from the col (orig_h at
        # the col minus orig_h[k]) subtracted from L -- i.e. the terrain's own profile, shifted down by the
        # SAME (S - L) notch depth cut at the col, wherever that net drop is gentler than the pace line. This
        # keeps the cut depth bounded by max(S - L, local rise above the pace line) at every point -- a per-
        # SEGMENT ratchet (sum every downhill step, never crediting an uphill one) was tried first and blew up
        # on a winding path with repeated dip/rise terrain (summed EVERY local drop with no credit for the
        # matching rises, 10,000+ m on ET's longest outlets); this net-drop-from-the-col form is bounded by
        # construction and was verified not to regress v8's worst case (see the build report).
        dists_s = [0.0]
        for k in range(1, npath_s):
            py, px = path_[k]; qy, qx = path_[k - 1]
            dists_s.append(dists_s[-1] + float(np.hypot((py - qy) * dy, (px - qx) * dx)))
        thal_s = [L] * npath_s
        for k in range(k_col + 1, npath_s):
            dist_km = dists_s[k] - dists_s[k_col]
            if args.outlet_mode in ("floorfill", "valley"):
                thal_s[k] = max(L - float(args.outlet_pace) * dist_km, orig_h[-1])   # [v10] pace line, never below the target
                continue
            pace_line = L - 2.0 * dist_km
            natural_shifted = orig_h[k] - (S - L)
            thal_s[k] = min(pace_line, natural_shifted)
        stop_k = npath_s
        for k in range(k_col + 1, npath_s):
            if orig_h[k] < thal_s[k] or (args.outlet_mode in ("floorfill", "valley") and orig_h[k] <= thal_s[k]):
                stop_k = k
                break
        carve_path = path_[:stop_k]
        thal_use = thal_s[:stop_k]
        notch_depth_m = max([orig_h[k] - thal_s[k] for k in range(k_col + 1)] + [0.0])
        carved_km = dists_s[stop_k - 1] if stop_k > 0 else 0.0
        tgt_ref = thal_use[-1] if thal_use else L
        carve_stats = _carve_path(Zc_, landc_, carve_path, L, tgt_ref, thal_override=thal_use)
        fill_tex_rec = None
        if args.fill_texture > 0 and raise_here.any():
            # [v11] fix 2: the filled plain is otherwise a featureless gradient -- add the SAME band-limited
            # (4-20 km DoG) isotropic hill texture as pass A's --interior-hill-texture, seed salted PER BASIN
            # (the sink's own full-sheet yx), target local 5 km std = AMP/2, faded to 0 over 10 km at the fill
            # edge and within 5 km of THIS basin's own carved thalweg; clamped so no filled cell goes above
            # L + AMP or into a pit more than AMP/2 below its 10 km neighbourhood mean.
            amp_t = float(args.fill_texture)
            seed_t = int(hashlib.sha256(f"interiorhills:{args.slug}:outlet:{gsy}_{gsx}".encode()).hexdigest()[:8], 16)
            rng_t = np.random.default_rng(seed_t)
            base_t = rng_t.standard_normal(Zw.shape).astype(np.float32)
            glo_t = ndimage.gaussian_filter(base_t, sigma=max(D_TEXTURE_WL_LO_KM / max(med_km, 1e-6), 1e-6))
            ghi_t = ndimage.gaussian_filter(base_t, sigma=max(D_TEXTURE_WL_HI_KM / max(med_km, 1e-6), 1e-6))
            band_t = (glo_t - ghi_t).astype(np.float64)
            band_t -= band_t[raise_here].mean()
            bstd_t = band_t[raise_here].std()
            if bstd_t > 1e-9:
                band_t /= bstd_t
            std5_t = _local_std_km(band_t, med_km, 5.0)
            med_std5_t = float(np.median(std5_t[raise_here]))
            scale_t = (amp_t * D_TEXTURE_FLAT_STD_FRAC) / np.maximum(std5_t, 0.15 * max(med_std5_t, 1e-6))
            delta_t = np.clip(band_t * scale_t, -2.0 * amp_t, 2.0 * amp_t)
            d_edge_km = ndimage.distance_transform_edt(raise_here, sampling=(dy, dx))
            w_edge_t = _smoothstep(np.clip(d_edge_km / 10.0, 0.0, 1.0))
            path_mask_w = np.zeros(Zw.shape, bool)
            for py_t, px_t in carve_path:
                pyw_t, pxw_t = py_t + ya - wya, px_t + xa - wxa
                if 0 <= pyw_t < Zw.shape[0] and 0 <= pxw_t < Zw.shape[1]:
                    path_mask_w[pyw_t, pxw_t] = True
            if path_mask_w.any():
                d_thal_km = ndimage.distance_transform_edt(~path_mask_w, sampling=(dy, dx))
                w_thal_t = _smoothstep(np.clip(d_thal_km / 5.0, 0.0, 1.0))
            else:
                w_thal_t = np.ones(Zw.shape)
            nbr10_px = max(1, int(round(10.0 / max(med_km, 1e-6))))
            nbr_mean10_t = ndimage.uniform_filter(Zw, size=nbr10_px, mode="nearest")   # pre-texture baseline
            std5_before_t = _local_std_km(Zw, med_km, 5.0)
            Zw[raise_here] = Zw[raise_here] + (delta_t * w_edge_t * w_thal_t)[raise_here]
            Zw[raise_here] = np.minimum(Zw[raise_here], L + amp_t)
            Zw[raise_here] = np.maximum(Zw[raise_here], (nbr_mean10_t - amp_t / 2.0)[raise_here])
            std5_after_t = _local_std_km(Zw, med_km, 5.0)
            def _pct_t(arr_):
                return dict(p10=round(float(np.percentile(arr_, 10)), 2), p50=round(float(np.percentile(arr_, 50)), 2),
                           p90=round(float(np.percentile(arr_, 90)), 2))
            fill_tex_rec = dict(amp_m=amp_t, seed=seed_t, cells_textured=int(raise_here.sum()),
                                std_5km_before_m=_pct_t(std5_before_t[raise_here]),
                                std_5km_after_m=_pct_t(std5_after_t[raise_here]))
        info = dict(S_m=round(S, 1), L_m=round(L, 1), col_yx=[int(col_y), int(col_x)],
                   T_b_m=(round(T_b, 1) if T_b is not None else None),
                   fill_area_km2=round(fill_area_km2, 0), fill_volume_km3=round(fill_vol_km3, 4),
                   fill_max_raise_m=round(max_raise_m, 1), notch_depth_m=round(notch_depth_m, 1),
                   carved_path_km=round(carved_km, 1), carve_path_cells=int(stop_k),
                   notch_end_m=round(tgt_ref, 1))
        if args.outlet_fill_basin_mask:
            info["basin_mask_component_area_km2"] = round(basin_mask_component_area_km2, 0)
            info["basin_mask_exceeded_old_crop"] = bool(basin_mask_exceeded_old_crop)
            info["basin_mask_fallback"] = bool(basin_mask_fallback)
        if fill_tex_rec is not None:
            info["fill_texture"] = fill_tex_rec
        return carve_stats, info

    def _enforce_slope_corridor(Zc_, touched_, landc_, deg_limit, max_iter=200):
        """[v4] --outlet-slope-limit, run PER OUTLET right after its own carve: inside the corridor
        (exactly the cells THIS carve changed, dilated by 3 cells), iteratively LOWER (never raise) any
        cell whose slope to a lower neighbour exceeds deg_limit (physical units) until none does or
        max_iter passes. Mutates Zc_ in place (a view into Z). Returns (iterations, cells_lowered,
        max_lower_m, max_slope_after_deg)."""
        corridor = ndimage.binary_dilation(touched_, iterations=3) & landc_
        offsets = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
        if not corridor.any():
            return 0, 0, 0.0, 0.0
        tan_lim = float(np.tan(np.radians(deg_limit)))
        hh, ww = Zc_.shape
        n_lowered_total = 0
        max_lower_m = 0.0
        it_ = 0
        for it_ in range(1, max_iter + 1):
            newZ = Zc_.copy()
            any_change = False
            for oy_, ox_ in offsets:
                dist_m = float(np.hypot(oy_ * dy, ox_ * dx)) * 1000.0
                if dist_m <= 0:
                    continue
                maxdiff = dist_m * tan_lim
                shifted = np.full((hh, ww), np.nan)
                ys0, ys1 = max(0, -oy_), hh - max(0, oy_)
                xs0, xs1 = max(0, -ox_), ww - max(0, ox_)
                yd0, yd1 = max(0, oy_), hh - max(0, -oy_)
                xd0, xd1 = max(0, ox_), ww - max(0, -ox_)
                shifted[yd0:yd1, xd0:xd1] = Zc_[ys0:ys1, xs0:xs1]
                excess = corridor & ~np.isnan(shifted) & (shifted < Zc_) & ((Zc_ - shifted) > maxdiff)
                if excess.any():
                    cap = shifted + maxdiff
                    if hasattr(args,"_native_minimum"):
                        cap = np.maximum(cap,args._native_minimum[ya:yb,xa:xb])
                    newZ = np.where(excess, np.minimum(newZ, cap), newZ)
                    any_change = True
            moved = corridor & (newZ < Zc_ - 1e-6)
            if moved.any():
                n_lowered_total += int(moved.sum())
                max_lower_m = max(max_lower_m, float((Zc_ - newZ)[moved].max()))
            Zc_[...] = newZ
            if not any_change:
                break
        max_slope_after = 0.0
        for oy_, ox_ in offsets:
            dist_m = float(np.hypot(oy_ * dy, ox_ * dx)) * 1000.0
            if dist_m <= 0:
                continue
            shifted = np.full((hh, ww), np.nan)
            ys0, ys1 = max(0, -oy_), hh - max(0, oy_)
            xs0, xs1 = max(0, -ox_), ww - max(0, ox_)
            yd0, yd1 = max(0, oy_), hh - max(0, -oy_)
            xd0, xd1 = max(0, ox_), ww - max(0, -ox_)
            shifted[yd0:yd1, xd0:xd1] = Zc_[ys0:ys1, xs0:xs1]
            m = corridor & ~np.isnan(shifted) & (shifted < Zc_)
            if m.any():
                deg = np.degrees(np.arctan((Zc_[m] - shifted[m]) / dist_m))
                max_slope_after = max(max_slope_after, float(deg.max()))
        return it_, n_lowered_total, round(max_lower_m, 1), round(max_slope_after, 1)

    for b in cand:
        y0, x0 = int(b["y"]), int(b["x"])
        if (y0, x0) in keep_sinks:
            continue
        ya = max(0, y0 - mg); yb = min(H, y0 + mg); xa = max(0, x0 - mg); xb = min(W, x0 + mg)
        Zc = Z[ya:yb, xa:xb]
        landc = land[ya:yb, xa:xb]
        yl, xl = y0 - ya, x0 - xa
        # the report (y,x) is representative, not the sink: gradient-descend to the basin's true local minimum (floor)
        sy, sx = _descend_to_sink(Zc, landc, yl, xl)
        floor = float(Zc[sy, sx])
        start = np.zeros(Zc.shape, bool); start[sy, sx] = True   # a single-cell start: the sink
        # target = any land LOWER than the floor by drop_min; the lowest-barrier path to the nearest one crosses the
        # basin's true SPILL saddle (so carving the path to a descending profile opens the basin toward lower ground)
        gsy, gsx = int(sy + ya), int(sx + xa)
        if args.outlet_to_sea:
            # [v3] the target includes the OCEAN (any reach) and widens the land-only drop as the floor needs:
            # a low-floor basin cannot be asked to find exterior land 150 m below a floor that is itself near 0.
            drop = min(args.outlet_drop_min, 0.5 * max(floor, 1.0))
            seac = sea_mask[ya:yb, xa:xb] if sea_mask is not None else np.zeros(Zc.shape, bool)
            target = seac | (landc & (Zc < floor - drop))
            tries = 0; mg_cur = mg; ya_cur, yb_cur, xa_cur, xb_cur = ya, yb, xa, xb; Zc_cur, landc_cur = Zc, landc
            path = None
            while tries < D_OUTLET_WIDEN_MAX:
                if target.any():
                    cap_px_ = mg_cur if tries == 0 else None
                    path = _dijkstra_saddle(Zc_cur, start, target, cap_px=cap_px_)
                if path or tries == D_OUTLET_WIDEN_MAX - 1:
                    break
                tries += 1; mg_cur *= 2
                ya_cur = max(0, y0 - mg_cur); yb_cur = min(H, y0 + mg_cur)
                xa_cur = max(0, x0 - mg_cur); xb_cur = min(W, x0 + mg_cur)
                Zc_cur = Z[ya_cur:yb_cur, xa_cur:xb_cur]; landc_cur = land[ya_cur:yb_cur, xa_cur:xb_cur]
                seac_cur = sea_mask[ya_cur:yb_cur, xa_cur:xb_cur] if sea_mask is not None else np.zeros(Zc_cur.shape, bool)
                target = seac_cur | (landc_cur & (Zc_cur < floor - drop))
                start = np.zeros(Zc_cur.shape, bool); start[sy + ya - ya_cur, sx + xa - xa_cur] = True
            if ya_cur != ya or yb_cur != yb or xa_cur != xa or xb_cur != xb:
                ya, yb, xa, xb = ya_cur, yb_cur, xa_cur, xb_cur; Zc, landc = Zc_cur, landc_cur
                sy, sx = int(np.where(start)[0][0]), int(np.where(start)[1][0])  # re-express the sink in the final crop
            if not path:
                filled_rec = None
                if args.outlet_fill_spill and basin_lab_full is not None:
                    # [v4] --outlet-fill-spill: no path to the sea or lower exterior even widened -- the
                    # basin sits below its only nearby water body (e.g. a great lake) so nothing qualifies
                    # as a "lower" target. Find the NEAREST (lowest-barrier, via the same minimax search
                    # as a normal outlet -- NOT a global elevation argmin, which would jump to an unrelated
                    # distant low point) reachable lake, sea, or exterior land BELOW this basin's own
                    # floor; fill the basin to that target's level + spill_margin_m as a sediment plain,
                    # then carve the outlet from that raised floor toward it.
                    blab_id = int(basin_lab_full[gsy, gsx])
                    if blab_id > 0:
                        this_basin_crop = (basin_lab_full[ya:yb, xa:xb] == blab_id)
                        lake_crop = (lake_id[ya:yb, xa:xb] > 0) if lake_id is not None else np.zeros(Zc.shape, bool)
                        sea_crop = sea_mask[ya:yb, xa:xb] if sea_mask is not None else np.zeros(Zc.shape, bool)
                        cand_mask = (~this_basin_crop) & (lake_crop | sea_crop | (landc & (Zc < floor)))
                        start2 = np.zeros(Zc.shape, bool); start2[sy, sx] = True
                        path2 = _dijkstra_saddle(Zc, start2, cand_mask, cap_px=None) if cand_mask.any() else None
                        if path2:
                            if args.outlet_path_smooth > 0:
                                path2, smooth_rec2 = smooth_outlet_path(path2, med_km, dy, dx,
                                                                        args.outlet_path_smooth, landc)
                            else:
                                smooth_rec2 = None
                            ty, tx = path2[-1]
                            target_level = float(Zc[ty, tx])
                            spill_level = target_level + args.spill_margin_m
                            fillm = this_basin_crop & (Zc < spill_level)
                            if fillm.any():
                                depth_m = spill_level - Zc[fillm]
                                fill_area_km2 = float(a_cell[ya:yb, xa:xb][fillm].sum())
                                fill_vol_km3 = float((depth_m / 1000.0 * a_cell[ya:yb, xa:xb][fillm]).sum())
                                max_raise = float(depth_m.max())
                                Zc[fillm] = spill_level
                                # the carve reuses the SAME path2 (found pre-fill): it overwrites the
                                # thalweg by interpolated level regardless of the path cells' prior
                                # elevation, so re-routing after the fill is unnecessary (path2 is
                                # already known truthy from the check above)
                                if path2:
                                    npath2, total2, _mrc2, mside2, touched2 = _carve_path(Zc, landc, path2,
                                                                                          spill_level, target_level)
                                    filled_rec = dict(yx=[gsy, gsx], area_km2=round(b["area_km2"], 0),
                                                      floor_m=round(floor, 1), spill_level_m=round(spill_level, 1),
                                                      target_level_m=round(target_level, 1),
                                                      fill_area_km2=round(fill_area_km2, 0),
                                                      fill_volume_km3=round(fill_vol_km3, 3),
                                                      max_raise_m=round(max_raise, 1),
                                                      outlet_path_cells=int(npath2), outlet_path_km=round(total2, 1),
                                                      max_side_slope_deg_measured=round(mside2, 1))
                                    if args.outlet_slope_limit > 0:
                                        sl_it2, sl_n2, sl_maxlow2, sl_after2 = _enforce_slope_corridor(
                                            Zc, touched2, landc, args.outlet_slope_limit)
                                        filled_rec["slope_limit_iterations"] = sl_it2
                                        filled_rec["slope_limit_cells_lowered"] = sl_n2
                                        filled_rec["slope_limit_max_lower_m"] = sl_maxlow2
                                        filled_rec["max_side_slope_deg_after"] = sl_after2
                                    if smooth_rec2 is not None:
                                        filled_rec["path_smooth"] = smooth_rec2
                                    if args.interior_hill_texture > 0 and interior is not None and interior.any():
                                        defade_n2, defade_max2 = _defade_texture_near_thalweg(
                                            Zc, path2, interior[ya:yb, xa:xb], landc, med_km, dy, dx)
                                        if defade_n2:
                                            filled_rec["texture_defade_cells"] = defade_n2
                                            filled_rec["texture_defade_max_change_m"] = defade_max2
                if filled_rec is not None:
                    Z[ya:yb, xa:xb] = Zc
                    filled.append(filled_rec)
                    continue
                area_ok = b["area_km2"] >= args.basin_min_km2
                is_exempt_basin = (gsy, gsx) in keep_sinks
                rec = dict(yx=[gsy, gsx], area_km2=round(b["area_km2"], 0), floor_m=round(floor, 1),
                          reason="no path to ocean or lower exterior found (even widened x%d)" % (2 ** tries))
                skipped.append(rec)
                if area_ok and not is_exempt_basin:
                    unoutleted.append(rec)
                continue
        else:
            target = landc & (Zc < floor - args.outlet_drop_min)                  # v2 rule
            if not target.any():
                # fully enclosed deep intermontane basin, no lower ground in reach (R117-8)
                skipped.append(dict(yx=[gsy, gsx], area_km2=round(b["area_km2"], 0), floor_m=round(floor, 1),
                                    reason="no lower exterior in reach"))
                continue
            path = _dijkstra_saddle(Zc, start, target, cap_px=mg)
            if not path:
                skipped.append(dict(yx=[gsy, gsx], area_km2=round(b["area_km2"], 0), reason="no path"))
                continue
        if args.outlet_path_smooth > 0:
            path, smooth_rec = smooth_outlet_path(path, med_km, dy, dx, args.outlet_path_smooth, landc)
        else:
            smooth_rec = None
        spill_info = None
        if args.outlet_mode in ("spill", "floorfill", "valley"):
            exemptc = exempt[ya:yb, xa:xb] if exempt is not None else np.zeros(Zc.shape, bool)
            (npath, total, max_r_cut_km, max_side_deg_measured, touched), spill_info = _outlet_spill(
                Zc, Z_in[ya:yb, xa:xb], landc, exemptc, a_cell[ya:yb, xa:xb], path, floor)
            tgt_z = spill_info["notch_end_m"]
        else:
            tgt_z = float(Zc[path[-1]])
            npath, total, max_r_cut_km, max_side_deg_measured, touched = _carve_path(Zc, landc, path, floor, tgt_z)
        rim_cut = float((Z_in[ya:yb, xa:xb] - Zc).max())
        if args.interior_hill_texture > 0 and interior is not None and interior.any():
            defade_n, defade_max = _defade_texture_near_thalweg(Zc, path, interior[ya:yb, xa:xb], landc, med_km, dy, dx)
        else:
            defade_n, defade_max = 0, 0.0
        Z[ya:yb, xa:xb] = Zc
        crec = dict(yx=[gsy, gsx], report_yx=[y0, x0], area_km2=round(b["area_km2"], 0),
                   floor_m=round(floor, 1), outlet_to_m=round(tgt_z, 1), rim_cut_m=round(rim_cut, 1),
                   path_cells=int(npath), path_km=round(total, 1), half_width_km=round(args.outlet_w_km, 1))
        if spill_info is not None:
            crec.update(spill_info)
        if args.outlet_side_deg > 0:
            crec["side_deg_design"] = round(args.outlet_side_deg, 1)
            crec["max_side_slope_deg_measured"] = round(max_side_deg_measured, 1)
            crec["top_width_km"] = round(2.0 * max_r_cut_km, 2)
        if args.outlet_slope_limit > 0:
            sl_it, sl_n, sl_maxlow, sl_after = _enforce_slope_corridor(Zc, touched, landc, args.outlet_slope_limit)
            crec["slope_limit_iterations"] = sl_it
            crec["slope_limit_cells_lowered"] = sl_n
            crec["slope_limit_max_lower_m"] = sl_maxlow
            crec["max_side_slope_deg_after"] = sl_after
        if smooth_rec is not None:
            crec["path_smooth"] = smooth_rec
        if defade_n:
            crec["texture_defade_cells"] = defade_n
            crec["texture_defade_max_change_m"] = defade_max
        carved.append(crec)
    gate_outlets_complete = (len(unoutleted) == 0)
    report["basin_outlets"] = dict(n_candidates=len(cand), n_carved=len(carved), n_kept_endorheic=len(keep_sinks),
                                   carved=carved[:30], skipped=skipped[:20], filled=filled[:20])
    if args.outlet_to_sea:
        report["basin_outlets"]["unoutleted"] = unoutleted
        report["basin_outlets"]["outlets_complete"] = gate_outlets_complete
        if args.outlet_side_deg > 0:
            sides = [c.get("max_side_slope_deg_measured", 0.0) for c in carved] + \
                    [f.get("max_side_slope_deg_measured", 0.0) for f in filled]
            report["basin_outlets"]["max_side_slope_deg_overall"] = round(max(sides), 1) if sides else 0.0
            report["basin_outlets"]["side_slope_gate_ok"] = bool(not sides or max(sides) <= args.outlet_side_deg + 2.0)
        if args.outlet_slope_limit > 0:
            # [v4] --outlet-slope-limit was enforced PER OUTLET, right after each one's own carve (on
            # exactly the cells it changed -- see _enforce_slope_corridor); this is the sheet-wide summary.
            recs_sl = carved + filled
            afters = [r_.get("max_side_slope_deg_after", 0.0) for r_ in recs_sl]
            lowered = [r_.get("slope_limit_cells_lowered", 0) for r_ in recs_sl]
            maxlow = [r_.get("slope_limit_max_lower_m", 0.0) for r_ in recs_sl]
            report["basin_outlets"]["outlet_slope_limit"] = dict(
                deg_limit=args.outlet_slope_limit, n_outlets=len(recs_sl),
                total_cells_lowered=int(sum(lowered)), max_lower_m=round(max(maxlow), 1) if maxlow else 0.0,
                max_slope_after_deg_overall=round(max(afters), 1) if afters else 0.0,
                gate_ok=bool(not afters or max(afters) <= args.outlet_slope_limit + 2.0))
    if args.outlet_path_smooth > 0:
        # [v7] the path-smoothing summary: turning angle before/after (max over any 5 km arc-length bin) and
        # the max side slope measured on the smoothed cross-sections, gated at 32 deg (looser than the
        # --outlet-slope-limit 30 deg enforcement, to allow for corner measurement noise).
        recs_ps = [c.get("path_smooth") for c in carved if c.get("path_smooth")] + \
                  [f.get("path_smooth") for f in filled if f.get("path_smooth")]
        turns_before = [r_["max_turn_deg_per_5km_before"] for r_ in recs_ps]
        turns_after = [r_["max_turn_deg_per_5km_after"] for r_ in recs_ps]
        sides_ps = [c.get("max_side_slope_deg_measured", 0.0) for c in carved] + \
                   [f.get("max_side_slope_deg_measured", 0.0) for f in filled]
        report["basin_outlets"]["path_smooth"] = dict(
            sigma_km=args.outlet_path_smooth, n_outlets=len(recs_ps),
            max_turn_deg_per_5km_before=round(max(turns_before), 1) if turns_before else 0.0,
            max_turn_deg_per_5km_after=round(max(turns_after), 1) if turns_after else 0.0,
            max_side_slope_deg_overall=round(max(sides_ps), 1) if sides_ps else 0.0,
            side_slope_gate_32_ok=bool(not sides_ps or max(sides_ps) <= 32.0))
    if args.interior_hill_texture > 0:
        defd = [c.get("texture_defade_cells", 0) for c in carved] + [f.get("texture_defade_cells", 0) for f in filled]
        defm = [c.get("texture_defade_max_change_m", 0.0) for c in carved] + \
               [f.get("texture_defade_max_change_m", 0.0) for f in filled]
        report["basin_outlets"]["texture_defade"] = dict(
            defade_km=D_TEXTURE_DEFADE_KM, total_cells=int(sum(defd)),
            max_change_m=round(max(defm), 2) if defm else 0.0)
    if args.outlet_mode in ("spill", "floorfill", "valley"):
        # [v9] the sheet-wide spill/notch summary + its own gate (notch depth <= outlet_max_notch_m + 50 m)
        notch_depths = [c.get("notch_depth_m", 0.0) for c in carved]
        carved_kms = [c.get("carved_path_km", 0.0) for c in carved]
        report["basin_outlets"]["spill"] = dict(
            outlet_max_notch_m=args.outlet_max_notch_m, n_outlets=len(carved),
            max_notch_depth_m=round(max(notch_depths), 1) if notch_depths else 0.0,
            notch_gate_ok=bool(not notch_depths or max(notch_depths) <= args.outlet_max_notch_m + 50.0),
            max_carved_path_km=round(max(carved_kms), 1) if carved_kms else 0.0,
            total_fill_area_km2=round(sum(c.get("fill_area_km2", 0.0) for c in carved), 0),
            total_fill_volume_km3=round(sum(c.get("fill_volume_km3", 0.0) for c in carved), 4))
    if args.outlet_fill_basin_mask:
        comp_areas_ = [c.get("basin_mask_component_area_km2", 0.0) for c in carved]
        exceeded_ = [c.get("basin_mask_exceeded_old_crop", False) for c in carved]
        fallback_ = [c.get("basin_mask_fallback", False) for c in carved]
        report["basin_outlets"]["fill_basin_mask"] = dict(
            n_basins=len(carved), n_exceeded_old_crop=int(sum(1 for e in exceeded_ if e)),
            n_fallback=int(sum(1 for f in fallback_ if f)),
            max_component_area_km2=round(max(comp_areas_), 0) if comp_areas_ else 0.0)
    if args.fill_texture > 0:
        tex_ = [c.get("fill_texture") for c in carved if c.get("fill_texture")]
        report["basin_outlets"]["fill_texture_summary"] = dict(
            amp_m=args.fill_texture, n_basins_textured=len(tex_),
            total_cells_textured=int(sum(t["cells_textured"] for t in tex_)))
    return Z.astype(np.float32)


# ===================================================================================================================
def read_basins(basin_report_dir, mtn_frac, mf_thresh, exempt, H, W, oy=0, ox=0, min_km2=500.0,
                derive_full=False, area_cell=None, Z_for_derive=None, report=None, cls=None,
                derive_sanctioned_mtn=False, oversize_km2=D_OVERSIZE_SANCTIONED_KM2):
    d = json.loads((Path(basin_report_dir) / "integrity.json").read_text(encoding="utf-8"))
    worst = d.get("after", {}).get("worst", []) or []
    out = []
    seen_yx = []
    for w in worst:
        if float(w.get("area_km2", 0)) < min_km2:
            continue
        y, x = int(w["y"]) - oy, int(w["x"]) - ox
        if not (0 <= y < H and 0 <= x < W):
            continue
        if exempt[y, x]:
            continue
        inmtn = float(mtn_frac[y, x]) >= mf_thresh or w.get("cls") in (RANGE, LONE, VALLEY, PASS_C, MARGIN)
        out.append(dict(y=y, x=x, area_km2=float(w.get("area_km2", 0)), dest_kind=w.get("dest_kind"),
                        in_mountain=bool(inmtn)))
        seen_yx.append((y, x))
    # [v3] --outlet-to-sea: the JSON worst[] list is the top-40-by-VOLUME residual depressions (the producer
    # script truncates there) -- a broad, shallow raised-interior basin can rank below 40th by volume despite
    # area >= basin_min_km2 and so never appear. Cross-check against the saved basins raster (value 3 ==
    # UNRESOLVED) and add any component >= min_km2 whose representative point is not already covered.
    n_derived_added = 0
    if derive_full:
        bpath = Path(basin_report_dir).glob("*_integrity_basins.npy")
        bfile = next(bpath, None)
        if bfile is not None and area_cell is not None and Z_for_derive is not None:
            braw = np.load(bfile)
            if braw.shape == (H, W) or (oy == 0 and ox == 0 and braw.shape == (H, W)):
                lab, n = ndimage.label(braw == 3)
                if n:
                    areas = ndimage.sum(area_cell, lab, np.arange(1, n + 1))
                    for i in range(1, n + 1):
                        if areas[i - 1] < min_km2:
                            continue
                        m = lab == i
                        ys_, xs_ = np.where(m)
                        already = any(m[sy_, sx_] for sy_, sx_ in seen_yx if 0 <= sy_ < H and 0 <= sx_ < W)
                        if already:
                            continue
                        zm = Z_for_derive[m]
                        j = int(np.argmin(zm))
                        y, x = int(ys_[j]), int(xs_[j])
                        if exempt[y, x]:
                            continue
                        inmtn = float(mtn_frac[y, x]) >= mf_thresh
                        out.append(dict(y=y, x=x, area_km2=round(float(areas[i - 1]), 0), dest_kind=None,
                                        in_mountain=bool(inmtn)))
                        n_derived_added += 1
        if report is not None:
            report["basin_list_check"] = dict(worst_list_len=len(worst), worst_list_truncated_at_40=len(worst) >= 40,
                                              derived_added=n_derived_added)
    # [v6] --outlet-sanctioned-mtn (audit F109): the integrity producer's own SANCTIONED basins (raster value
    # 2) are invisible to the two paths above (the `after.worst` list and the UNRESOLVED value-3 derive) so an
    # in-mountain sanctioned basin never gets an outlet even though R117-9 asks one for every closed basin over
    # 1,000 km2 in mountains (at most one kept endorheic per sheet). This takes the value-2 components ALONE,
    # 8-connected (never merged with value 3 -- that merge was tried and produced one 120,075-px blob), area >=
    # min_km2, tested in-mountain the SAME way as every other candidate here (mtn_frac at the component's
    # LOWEST cell >= mf_thresh, or the partition class there is RANGE/LONE/VALLEY/PASS_C/MARGIN). A component
    # over oversize_km2 is reported under oversize_sanctioned and skipped. A lowland sanctioned basin (fails
    # the in-mountain test) is left untouched (ADQ-109) -- simply not added as a candidate.
    n_sanctioned_mtn = 0
    n_sanctioned_lowland = 0
    oversize_sanctioned = []
    sanctioned_yx = []
    if derive_sanctioned_mtn:
        bpath2 = Path(basin_report_dir).glob("*_integrity_basins.npy")
        bfile2 = next(bpath2, None)
        if bfile2 is not None and area_cell is not None and Z_for_derive is not None:
            braw2 = np.load(bfile2)
            if braw2.shape == (H, W):
                lab2, n2 = ndimage.label(braw2 == 2, structure=np.ones((3, 3), bool))
                if n2:
                    areas2 = ndimage.sum(area_cell, lab2, np.arange(1, n2 + 1))
                    for i in range(1, n2 + 1):
                        a_km2 = float(areas2[i - 1])
                        if a_km2 < min_km2:
                            continue
                        m2 = lab2 == i
                        ys2, xs2 = np.where(m2)
                        j2 = int(np.argmin(Z_for_derive[m2]))
                        y2, x2 = int(ys2[j2]), int(xs2[j2])
                        if a_km2 > oversize_km2:
                            oversize_sanctioned.append(dict(yx=[y2, x2], area_km2=round(a_km2, 0),
                                                            reason="> %d km2, not processed" % int(oversize_km2)))
                            continue
                        if exempt[y2, x2]:
                            continue
                        already2 = any(m2[sy_, sx_] for sy_, sx_ in seen_yx if 0 <= sy_ < H and 0 <= sx_ < W)
                        if already2:
                            continue
                        cls_here = int(cls[y2, x2]) if cls is not None else -1
                        inmtn2 = (float(mtn_frac[y2, x2]) >= mf_thresh) or (cls_here in (RANGE, LONE, VALLEY, PASS_C, MARGIN))
                        if not inmtn2:
                            n_sanctioned_lowland += 1
                            continue
                        out.append(dict(y=y2, x=x2, area_km2=round(a_km2, 0), dest_kind=None, in_mountain=True,
                                        sanctioned_mtn=True))
                        n_sanctioned_mtn += 1
                        sanctioned_yx.append([y2, x2])
        if report is not None:
            if "basin_list_check" not in report:
                report["basin_list_check"] = dict(worst_list_len=len(worst), worst_list_truncated_at_40=len(worst) >= 40,
                                                  derived_added=n_derived_added)
            report["basin_list_check"]["sanctioned_mtn_candidates"] = n_sanctioned_mtn
            report["basin_list_check"]["sanctioned_mtn_lowland_skipped"] = n_sanctioned_lowland
            report["basin_list_check"]["sanctioned_mtn_yx"] = sanctioned_yx
            report["basin_list_check"]["oversize_sanctioned"] = oversize_sanctioned
    return out


def endorheic_balance(basins, l8_dir, slug, land, a_cell, dy, dx, keep_n, report):
    """Choose <= keep_n large basins to stay endorheic, using L8's own water balance: a basin may stay endorheic when
    its annual inflow can be evaporated over a lake no larger than the basin floor (inflow_mm <= PET over the basin);
    otherwise it would overflow and needs an outlet. Prefer the basins L8 already marks endorheic / terminal and that
    have the best (lowest) inflow/PET ratio. Returns a set of (y,x) sinks to keep; reports the balance."""
    keep = set(); rows = []
    cand = [b for b in basins if b.get("in_mountain", True)]
    l8 = None
    if l8_dir:
        p = Path(l8_dir)
        fs = list(p.glob("*_l8.npz"))
        if fs:
            l8 = np.load(fs[0], allow_pickle=True)
    if l8 is not None and "runoff_mm_yr" in l8.files:
        runoff = np.asarray(l8["runoff_mm_yr"], np.float64)
        pet = np.asarray(l8["pet_mm_yr"], np.float64) if "pet_mm_yr" in l8.files else None
        dest = np.asarray(l8["dest_kind"]).ravel() if "dest_kind" in l8.files else None
        if runoff.shape == land.shape:
            for b in cand:
                y, x = int(b["y"]), int(b["x"])
                # a coarse basin window ~ sqrt(area) half-width around the sink
                r = max(3, int(round(np.sqrt(max(b["area_km2"], 1.0)) / max(np.sqrt(dy * dx), 1e-6) / 2)))
                ya = max(0, y - r); yb = min(land.shape[0], y + r); xa = max(0, x - r); xb = min(land.shape[1], x + r)
                lm = land[ya:yb, xa:xb]
                inflow_mm = float(np.mean(runoff[ya:yb, xa:xb][lm])) if lm.any() else 0.0
                pet_mm = float(np.mean(pet[ya:yb, xa:xb][lm])) if (pet is not None and lm.any()) else np.nan
                ratio = (inflow_mm / pet_mm) if (pet_mm and pet_mm > 0) else np.inf
                l8_endo = None
                if dest is not None:
                    idx = y * land.shape[1] + x
                    l8_endo = int(dest[idx]) if 0 <= idx < dest.size else None
                rows.append(dict(yx=[y, x], area_km2=round(b["area_km2"], 0), inflow_mm_yr=round(inflow_mm, 1),
                                 pet_mm_yr=(round(pet_mm, 1) if pet_mm == pet_mm else None),
                                 inflow_over_pet=(round(ratio, 3) if np.isfinite(ratio) else None),
                                 l8_dest_kind=l8_endo, can_be_endorheic=bool(ratio <= 1.0)))
            # prefer balanced (ratio<=1) basins that L8 marks endorheic, largest first
            ok = [r for r in rows if r["can_be_endorheic"]]
            ok.sort(key=lambda r: (0 if r.get("l8_dest_kind") == 2 else 1, r.get("inflow_over_pet") or 9e9, -r["area_km2"]))
            for r in ok[:keep_n]:
                keep.add((r["yx"][0], r["yx"][1]))
        else:
            report["endorheic_note"] = f"L8 shape {runoff.shape} != sheet {land.shape}; fell back to largest endorheic"
    if not keep:
        # fallback: keep the largest L8-endorheic (dest_kind 2) basin, else the largest candidate
        endo = [b for b in cand if b.get("dest_kind") in (2, "endorheic")]
        endo.sort(key=lambda b: -b["area_km2"])
        for b in (endo[:keep_n] if endo else sorted(cand, key=lambda b: -b["area_km2"])[:keep_n]):
            keep.add((int(b["y"]), int(b["x"])))
    report["endorheic"] = dict(keep_n=keep_n, kept=[list(k) for k in keep], balance=rows[:30],
                               method="L8 runoff vs PET over basin (inflow/PET<=1 => may stay endorheic)")
    return keep


def exempt_mask_balance(mask, l8_dir, land, a_cell):
    """R117-9: report the water balance of an exempt low basin (Alturasia's one allowed endorheic basin): its annual
    inflow (runoff over the basin) against the evaporation capacity (PET over the basin), from L8. A terminal lake is
    stable (no excessive salt lake) when the inflow can be evaporated over a lake no larger than the basin."""
    p = Path(l8_dir)
    fs = list(p.glob("*_l8.npz"))
    if not fs:
        return dict(note="no L8 npz in --l8 dir")
    with np.load(fs[0], allow_pickle=True) as z:
        if "runoff_mm_yr" not in z.files or z["runoff_mm_yr"].shape != land.shape:
            return dict(note="L8 runoff missing or shape mismatch")
        runoff = np.asarray(z["runoff_mm_yr"], np.float64)
        pet = np.asarray(z["pet_mm_yr"], np.float64) if "pet_mm_yr" in z.files else None
        aet = np.asarray(z["aet_mm_yr"], np.float64) if "aet_mm_yr" in z.files else None
    m = mask & land
    if not m.any():
        return dict(note="exempt mask has no land")
    area_km2 = float(a_cell[m].sum())
    inflow_m3 = float((runoff[m] / 1000.0 * (a_cell[m] * 1e6)).sum())        # mm/yr -> m/yr x m2
    mean_runoff = float(np.mean(runoff[m]))
    mean_pet = float(np.mean(pet[m])) if pet is not None else None
    mean_aet = float(np.mean(aet[m])) if aet is not None else None
    ratio = (mean_runoff / mean_pet) if (mean_pet and mean_pet > 0) else None
    return dict(area_km2=round(area_km2, 0), inflow_m3_per_yr=round(inflow_m3, 0),
                mean_runoff_mm_yr=round(mean_runoff, 1),
                mean_pet_mm_yr=(round(mean_pet, 1) if mean_pet is not None else None),
                mean_aet_mm_yr=(round(mean_aet, 1) if mean_aet is not None else None),
                inflow_over_pet=(round(ratio, 3) if ratio is not None else None),
                stable_terminal_lake=bool(ratio is not None and ratio <= 1.0),
                note="inflow/PET <= 1 => inflow can be evaporated within the basin: no excessive salt lake (R117-9)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--heights", required=True)
    ap.add_argument("--partition", required=True)
    ap.add_argument("--field", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fjord-mask", help="npz of fjord-district masks keyed by slug (EXEMPT): fjord_districts_*")
    ap.add_argument("--exempt-mask", action="append", default=[],
                    help="extra .npy/.npz bool exemption (repeatable). LP: Riftlands dest_kind 3 UNION Sil windows; "
                         "Alturasia: the one western low basin. An .npz is read by slug key or its first array.")
    ap.add_argument("--origin", type=int, nargs=2, default=None, help="window (y0 x0) if --heights is a crop")
    ap.add_argument("--l8", help="an L8 routing dir (runoff/PET/dest_kind) for the endorheic balance (--basin-outlets)")
    ap.add_argument("--riftlands-l8", help="[v3] an L8 routing dir: builds the Riftlands (dest_kind==3) + LP Sil-crater "
                    "exemption inside the producer, as l3_drainage_integrity_v5.py does; unions into --exempt-mask")
    # rule switches (all OFF => bit-exact)
    ap.add_argument("--interior-floor", action="store_true")
    ap.add_argument("--pass-plains", action="store_true")
    ap.add_argument("--basin-outlets", action="store_true")
    ap.add_argument("--outlet-to-sea", action="store_true",
                    help="[v3] outlet target includes OCEAN + a floor-scaled drop; widens search to x4; reports "
                         "unoutleted basins >= basin-min-km2 (gate outlets_complete); derives the basin list from "
                         "the integrity basins raster when the JSON worst[] list looks truncated")
    ap.add_argument("--outlet-side-deg", type=float, default=D_OUTLET_SIDE_DEG,
                    help="[v3] graded side-wall angle beyond the half-width (0 = v2's abrupt wall)")
    ap.add_argument("--outlet-pace-m-per-km", dest="outlet_pace", type=float, default=1.5,
                    help="[v10] --outlet-mode floorfill: the valley thalweg's descent downstream of the col (m per km)")
    ap.add_argument("--outlet-mode", choices=["linear", "spill", "floorfill", "valley"], default="linear",
                    help="[v9] 'linear' = v8's straight-line thalweg from the basin floor to the target "
                         "(unchanged, the default). 'spill' = R117-9/R121-2: fill the basin to a notch level "
                         "L just below the path's own barrier height S (L = max(floor, S - "
                         "outlet-max-notch-m)) and carve only a shallow notch through the col, instead of a "
                         "deep linear gorge")
    ap.add_argument("--outlet-max-notch-m", type=float, default=D_OUTLET_MAX_NOTCH_M,
                    help="[v9] --outlet-mode spill: the notch is cut no deeper than (the path's own original "
                         "barrier height S) minus this many metres, floored at the basin's own floor")
    ap.add_argument("--outlet-fill-basin-mask", action="store_true",
                    help="[v11] fix 1 (bounded): in --outlet-mode floorfill/valley, the FILL stays inside the "
                         "connected component of the integrity basins raster (value 2 or value 3, labelled "
                         "SEPARATELY, 8-connected, never merged) that contains the sink, intersected with "
                         "Z < L -- never the raw below-L flood, which can cross into the lowlands past any "
                         "one basin. Falls back to v10's crop-clipped fill (and is counted) if the sink is "
                         "not inside any component. Off = v10's crop-clipped fill.")
    ap.add_argument("--fill-texture", type=float, default=D_FILL_TEXTURE_M,
                    help="[v11] fix 2: add the SAME band-limited (4-20 km DoG) isotropic hill texture as "
                         "--interior-hill-texture to each basin's FILLED cells (target 5 km std = AMP/2, "
                         "seed salted per basin's sink yx), faded to 0 over 10 km at the fill edge and "
                         "within 5 km of the carved thalweg; never above L+AMP, never into a pit more than "
                         "AMP/2 below the 10 km neighbourhood mean (0 = off, v10's featureless gradient fill)")
    ap.add_argument("--floor-soft-band", type=float, default=D_FLOOR_SOFT_BAND,
                    help="[v3] soft-compress below the floor minimum by at most this fraction of the floor (0 = v2 hard clamp)")
    ap.add_argument("--vfloor-pct", type=float, default=D_VFLOOR_PCT,
                    help="[v3] the regional valley-floor percentile (v2 hard-coded 25)")
    ap.add_argument("--lake-r12-all", action="store_true",
                    help="[v3] re-apply R12 to EVERY lake whose shore-ring land mean rose > lake-r12-drop (except > 10,000 km2)")
    ap.add_argument("--lake-r12-orig", action="store_true",
                    help="[v5] with --lake-r12-delta: the ORIGINAL R12 ring (12-px 8-connected, no water/channels) and "
                         "its joint constraint: surface = min(old + ring-mean rise, ring min - 2 m); never lowered "
                         "(default off = v4)")
    ap.add_argument("--lake-r12-delta", action="store_true",
                    help="[v4] re-set a raised lake by DELTA (new_surface = old_surface + ring-mean-after - "
                         "ring-mean-before, the SAME ring both times -- R12 is linear) instead of v3's "
                         "(ring-mean-after - 35 m); applies where the ring rose > 10 m; lakes > 10,000 km2 "
                         "are reported as conflicts, not changed")
    ap.add_argument("--floor-crest-cap", type=float, default=D_FLOOR_CREST_CAP,
                    help="[v4] cap the enforced interior floor at this fraction of the local crest field (0 = off)")
    ap.add_argument("--lift-remap", action="store_true",
                    help="[v8] remap the interior-floor lift by clamp((crest - Z) / (crest - vfloor), 0, 1) so a "
                         "cell at or above the local crest field gets none of the deficit-fill lift (fixes the "
                         "lift raising RANGE/LONE cells near the interior boundary -- R121-2 is a MINIMUM for "
                         "basin floors, not an uplift of ranges); off = v7 (every applied cell gets the full "
                         "w x ctaper x deficit)")
    ap.add_argument("--outlet-fill-spill", action="store_true",
                    help="[v4] when a closed basin has no path to the sea or lower exterior even widened, fill it "
                         "to its spill level (nearest reachable lake surface or exterior land, + spill-margin-m) "
                         "as a sediment plain, then carve the outlet toward that water body or land")
    ap.add_argument("--spill-margin-m", type=float, default=D_SPILL_MARGIN_M,
                    help="[v4] --outlet-fill-spill: fill to the spill level plus this margin")
    ap.add_argument("--outlet-slope-limit", type=float, default=D_OUTLET_SLOPE_LIMIT_DEG,
                    help="[v4] inside each carved outlet corridor, iteratively LOWER (never raise) any cell "
                         "whose slope to a lower neighbour exceeds this many degrees (0 = off)")
    ap.add_argument("--outlet-sanctioned-mtn", action="store_true",
                    help="[v6] ALSO take the integrity producer's own SANCTIONED basins (raster value 2, "
                         "taken ALONE, 8-connected -- never merged with value 3 unresolved) as outlet "
                         "candidates when area >= basin-min-km2 and they pass the same in-mountain test as "
                         "every other candidate (R117-9, audit F109); a component > 50,000 km2 is reported "
                         "under oversize_sanctioned and skipped; a lowland sanctioned basin stays untouched "
                         "(ADQ-109)")
    ap.add_argument("--outlet-path-smooth", type=float, default=D_OUTLET_PATH_SMOOTH_KM,
                    help="[v7] Gaussian-smooth the outlet Dijkstra path (sigma, km; physical units; endpoints "
                         "fixed) before the cross-section carve, re-sampled at about 1 cell spacing, "
                         "land-snapped (0 = off, the v6 raw stepped path)")
    ap.add_argument("--interior-hill-texture", type=float, default=D_INTERIOR_HILL_TEXTURE_M,
                    help="[v7] add band-limited (4-20 km) isotropic hill noise, amplitude AMP_M, to raised "
                         "interior cells whose base was a smooth sediment fill (5 km std(Z) < AMP_M/2); faded "
                         "at the interior edge, zero on lakes, never below 0.97x the enforced floor; a second "
                         "pass-B step re-smooths it within 5 km of any carved outlet thalweg (0 = off)")
    ap.add_argument("--basin-report", help="a drainage-integrity dir to read raised closed basins from")
    ap.add_argument("--keep-endorheic", type=int, default=1)
    # [PROPOSED] calibration
    ap.add_argument("--floor-lo", type=float, default=D_FLOOR_LO)
    ap.add_argument("--floor-hi", type=float, default=D_FLOOR_HI)
    ap.add_argument("--ridge-lo", type=float, default=D_RIDGE_LO)
    ap.add_argument("--ridge-hi", type=float, default=D_RIDGE_HI)
    ap.add_argument("--ridge-pct", type=float, default=D_RIDGE_PCT)
    ap.add_argument("--ridge-dilate-km", type=float, default=D_RIDGE_DILATE_KM)
    ap.add_argument("--blend-km", type=float, default=D_BLEND_KM)
    ap.add_argument("--coast-taper-km", type=float, default=D_COAST_TAPER_KM)
    ap.add_argument("--min-interior-km2", type=float, default=D_MIN_INTERIOR_KM2)
    ap.add_argument("--pass-base-frac", type=float, default=D_PASS_BASE_FRAC)
    ap.add_argument("--pass-saddle-frac", type=float, default=D_PASS_SADDLE_FRAC)
    ap.add_argument("--pass-var-m", type=float, default=D_PASS_VAR_M)
    ap.add_argument("--pass-edge-taper-km", type=float, default=D_PASS_EDGE_TAPER_KM)
    ap.add_argument("--pass-open-grade", type=float, default=D_PASS_OPEN_GRADE,
                    help="[v8] cap a pass corridor's target at Z_open_edge + this slope x 1000 x d_open_km, "
                         "where an 'open' edge cell is a corridor cell with a non-corridor non-mountain land "
                         "neighbour more than 150 m below the corridor's local target; grades the plain UP from "
                         "the lowland at this slope instead of stepping to the base fraction (0 = off, v7's "
                         "abrupt base step)")
    ap.add_argument("--pass-flank-min", type=float, default=D_PASS_FLANK_MIN,
                    help="[v9] a pass corridor's flank share = the fraction of its 1-cell outer LAND boundary "
                         "that is RANGE/LONE (MARGIN does not count); below this fraction the corridor gets "
                         "NO pass-plain lift at all (left to the interior rules like any other land) -- a "
                         "true pass has mountains along its SIDES, not just high ends (0 = off, v8's "
                         "unconditional lift)")
    ap.add_argument("--basin-min-km2", type=float, default=D_BASIN_MIN_KM2)
    ap.add_argument("--outlet-w-km", type=float, default=D_OUTLET_W_KM)
    ap.add_argument("--outlet-drop-min", type=float, default=D_OUTLET_DROP_MIN,
                    help="the outlet must reach exterior land at least this far below the basin floor (else sanctioned)")
    ap.add_argument("--outlet-bank-slope", type=float, default=D_OUTLET_BANK_SLOPE)
    ap.add_argument("--outlet-margin-km", type=float, default=D_OUTLET_MARGIN_KM)
    ap.add_argument("--outlet-max-cut", type=float, default=D_OUTLET_MAX_CUT)
    ap.add_argument("--lake-r12-drop", type=float, default=D_LAKE_R12_DROP)
    ap.add_argument("--mf-radius-km", type=float, default=D_MF_RADIUS_KM, help="interior / in-mountain neighbourhood radius")
    ap.add_argument("--mf-thresh", type=float, default=D_MF_THRESH, help="per-sheet interior share: ET/LP 0.35, else 0.45")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--stable-seed", action="store_true",
                    help="[v4] seed the pass-plains noise with a stable sha256 digest of the slug instead of "
                         "hash(a.slug) (PYTHONHASHSEED-salted); proves bit-identical across repeated runs")
    ap.add_argument("--dry", action="store_true", help="prove the null path: write nothing but the proof")
    ap.add_argument("--native-source", action="store_true")
    ap.add_argument("--preserve-source-routes",action="store_true")
    ap.add_argument("--lem", help="Verified source metadata for held passes")
    ap.add_argument("--preserve-carved-domain",action="store_true",
                    help="Keep the verified carved mountain domain out of later floor uplift")
    a = ap.parse_args()
    if a.preserve_carved_domain and not a.native_source:
        raise ValueError("Carved-domain preservation requires native source and verified metadata")

    t0 = time.time()
    outdir = Path(a.out); outdir.mkdir(parents=True, exist_ok=True)
    Zpath = Path(a.heights)
    Z_in = np.load(Zpath).astype(np.float32)
    in_sha = sha_arr(Z_in)
    H, W = Z_in.shape
    y0, x0 = (a.origin if a.origin else (0, 0))

    partd = Path(a.partition); pnpz = next(partd.glob("*_partition.npz"))
    pk = load_npz(pnpz, ["cls", "lake_id", "land_final"])
    fieldd = Path(a.field); cnpz = next(fieldd.glob("*_uplift_field.npz"))
    ck = load_npz(cnpz, ["family", "ceiling", "fjord_intensity"])

    def crop(arr):
        return arr[y0:y0 + H, x0:x0 + W] if arr is not None and arr.shape != (H, W) else arr
    cls = crop(pk["cls"]).astype(np.uint8)
    lake_id = crop(pk.get("lake_id", np.zeros((H, W), np.int32)))
    land_final = crop(pk.get("land_final"))
    family = crop(ck.get("family", np.zeros((H, W), np.uint8)))
    ceiling = crop(ck.get("ceiling", np.zeros((H, W), np.float32)))
    fjord_int = crop(ck.get("fjord_intensity", np.zeros((H, W), np.float32)))

    native = None
    if a.native_source:
        import l3_source_support_v16 as NATIVE
        if not a.lem: raise ValueError("Native interiors require verified pass metadata")
        with np.load(cnpz) as field:
            native = NATIVE.native_downstream_field(field, np.s_[y0:y0+H,x0:x0+W], Z_in)
            if a.preserve_source_routes:
                NATIVE.bind_native_routes(native,field,np.s_[y0:y0+H,x0:x0+W],Z_in,a.slug,(y0,x0))
        cls, lake_id = native["cls"], native["lake"]
        hard = native["held"].copy()
        routes = Path(a.lem)/"pass_routes_v19.json"
        if routes.exists():
            for r in json.loads(routes.read_text(encoding="utf8")):
                yy,xx=np.asarray(r["y"])-y0,np.asarray(r["x"])-x0
                take=(yy>=0)&(yy<H)&(xx>=0)&(xx<W);hard[yy[take],xx[take]]=True
        frame = Path(a.lem)/"pass_frame_v19.npz"
        if frame.exists():
            with np.load(frame) as f: hard |= crop(f["crest"] | f["released"])
        a._native_held=hard; a._native_minimum=native["minimum"]
        a._native_fixed_lakes=set(int(i) for i in np.unique(lake_id[hard]) if i>0)
        native["held"]=hard
    full_shape = pk["cls"].shape
    cell_km = cell_km_grid(a.slug, full_shape[0], full_shape[1])[y0:y0 + H, x0:x0 + W]
    med_km = float(np.median(cell_km[land_final.astype(bool)])) if land_final is not None and land_final.any() else float(np.median(cell_km))
    area = cell_km.astype(np.float64) ** 2
    # physical cell steps (km) for the EDT sampling (approx: the median per-axis step)
    dy = med_km; dx = med_km

    water, land, mtn, mtn_mode = build_masks(cls, lake_id, land_final, family, ceiling, Z_in)

    if native is not None:
        water |= native["water"]
        land &= ~water
        mtn &= land
    # exemptions (R123-3 / R121-2)
    hard_exempt = a.slug in HARD_EXEMPT_SLUGS
    exempt = (fjord_int > 0) | np.isin(cls, [RIFT]) | (lake_id > 0)
    if a.fjord_mask and Path(a.fjord_mask).exists():
        with np.load(a.fjord_mask, allow_pickle=True) as fz:
            if a.slug in fz.files and fz[a.slug].shape == full_shape:
                exempt |= (crop(fz[a.slug]) > 0)
    extra_exempt = np.zeros((H, W), bool)      # the --exempt-mask union (reported for the water balance)
    for emp in (a.exempt_mask or []):
        if not Path(emp).exists():
            raise SystemExit(f"REFUSED: --exempt-mask not found: {emp}")
        p = Path(emp)
        if p.suffix == ".npz":
            with np.load(p, allow_pickle=True) as ez:
                # prefer the author's full outline: 'raw' (whole circled basin) over 'snapped' (foot ring only); then slug
                key = "raw" if "raw" in ez.files else (a.slug if a.slug in ez.files else ez.files[0])
                em = ez[key]
        else:
            em = np.load(p)
        em = em.astype(bool)
        if em.shape == full_shape:
            em = crop(em)
        if em.shape != (H, W):
            raise SystemExit(f"REFUSED: --exempt-mask {emp} shape {em.shape} != sheet {(H, W)}")
        extra_exempt |= em
    exempt |= extra_exempt

    # [v3] --riftlands-l8: build the Riftlands (L8 dest_kind==3) / LP Sil-crater exemption inside the producer,
    # exactly as l3_drainage_integrity_v5.py does (its lines ~270-298), instead of a hand-built mask file.
    rl_mask = np.zeros((H, W), bool)
    if a.riftlands_l8:
        p8 = Path(a.riftlands_l8)
        fs8 = list(p8.glob("*_l8.npz"))
        if not fs8:
            raise SystemExit(f"REFUSED: --riftlands-l8 dir has no *_l8.npz: {a.riftlands_l8}")
        with np.load(fs8[0], allow_pickle=True) as z8:
            dk8 = crop(np.asarray(z8["dest_kind"])) if z8["dest_kind"].shape == full_shape else np.asarray(z8["dest_kind"])
        rl_mask |= (dk8 == 3)
        if a.slug == "lp":
            import cearoi_sheet_geom_v2 as SG2  # noqa: E402
            cj = json.loads(SG2.elev_path("lp").with_suffix(".json").read_text(encoding="utf-8"))
            for c8 in cj.get("craters", []):
                ya8, xa8, yb8, xb8 = c8["window"]
                ya8r, yb8r = ya8 - y0, yb8 - y0; xa8r, xb8r = xa8 - x0, xb8 - x0
                if yb8r >= 0 and xb8r >= 0 and ya8r < H and xa8r < W:
                    rl_mask[max(ya8r, 0):min(yb8r + 1, H), max(xa8r, 0):min(xb8r + 1, W)] = True
        exempt |= rl_mask

    if a.stable_seed:
        # [v4] a stable digest instead of hash(a.slug), which is salted per-process by PYTHONHASHSEED:
        # this makes the pass-plains noise field (and nothing else) bit-identical across repeated runs
        # with no env var needed.
        slug_seed = int(hashlib.sha256(f"interiors:{a.slug}".encode()).hexdigest()[:8], 16)
    else:
        slug_seed = abs(hash(a.slug)) % 100000
    rng = np.random.default_rng(a.seed + slug_seed)
    if a.riftlands_l8:
        report_rl = dict(px=int(rl_mask.sum()), km2=round(float(area[rl_mask].sum()), 0))
    report = dict(version=VERSION, slug=a.slug, heights_in=str(Zpath), in_sha256=in_sha, mtn_mask_mode=mtn_mode,
                  median_land_cell_km=round(med_km, 3), hard_exempt=hard_exempt,
                  options=dict(interior_floor=a.interior_floor, pass_plains=a.pass_plains,
                               basin_outlets=a.basin_outlets),
                  params={k: getattr(a, k) for k in ("mf_thresh", "mf_radius_km", "floor_lo", "floor_hi", "ridge_lo",
                          "ridge_hi", "ridge_pct", "ridge_dilate_km", "blend_km", "basin_min_km2", "outlet_w_km",
                          "keep_endorheic", "lake_r12_drop", "outlet_mode", "outlet_max_notch_m",
                          "pass_flank_min", "outlet_fill_basin_mask", "fill_texture")})

    if a.riftlands_l8:
        report["riftlands_l8_exempt"] = report_rl
    Z = Z_in.copy()
    interior = np.zeros((H, W), bool)
    lake_changed = np.zeros((H, W), bool)
    if (a.interior_floor or a.pass_plains or a.basin_outlets) and hard_exempt:
        report["note"] = "hard-exempt sheet (Farhold): no interior change applied"

    # the "no-wall" features: a raised interior must grade DOWN into these (no wall at their edge): the ocean, the
    # Riftlands, the Sil craters, the fjord districts, and the Alturasia low basin (the stay-low exempt masks); NOT
    # the ordinary lakes (R123-2 raises a qualifying interior lake with its basin instead).
    no_wall = np.isin(cls, [OCEAN]) | ((exempt & ~(lake_id > 0)))
    if native is not None:
        no_wall |= native["water"]
        exempt |= native["held"]
        if a.preserve_carved_domain:
            carved = crop(np.load(Path(a.lem)/f"{a.slug}_lem_domain.npy",mmap_mode="r")) & (cls != 8)
            # Use the existing exemption and its existing no-wall taper BEFORE
            # computing the floor; never restore low cells behind a raised rim.
            exempt |= carved
            no_wall |= carved
    if a.interior_floor and not hard_exempt:
        interior, mtn_frac_i = share_interior(mtn, land, water, exempt, cls, med_km, a, report)
        Z, floor_min_arr = interior_floor(Z, cls, land, mtn, water, exempt, interior, no_wall, area, med_km, dy, dx, a, report)
        if a.interior_hill_texture > 0:
            # [v7] --interior-hill-texture: PASS A, BEFORE the lakes are set (R121-2 order)
            Z = add_interior_hill_texture(Z, Z_in, interior, land, lake_id, floor_min_arr, area, med_km, dy, dx,
                                          a.slug, a, report)
        lake_changed = raise_interior_lakes(Z, Z_in, mtn_frac_i, cls, land, lake_id, interior, area, med_km, a, report,
                                            lake_r12_all=a.lake_r12_all, lake_r12_delta=a.lake_r12_delta)
    if a.pass_plains and not hard_exempt:
        Z, _pt = pass_plains(Z, cls, land, mtn, area, med_km, a, report, rng)
    if a.basin_outlets and not hard_exempt:
        if not a.basin_report:
            raise SystemExit("REFUSED: --basin-outlets needs --basin-report DIR")
        r_mf = max(1, int(round(a.mf_radius_km / med_km)))
        mtn_frac = ndimage.uniform_filter(mtn.astype(np.float32), size=2 * r_mf + 1, mode="nearest")
        basins = read_basins(a.basin_report, mtn_frac, a.mf_thresh, exempt, H, W, oy=y0, ox=x0,
                            derive_full=a.outlet_to_sea, area_cell=area, Z_for_derive=Z, report=report,
                            cls=cls, derive_sanctioned_mtn=a.outlet_sanctioned_mtn)
        keep = endorheic_balance(basins, a.l8, a.slug, land, area, dy, dx, a.keep_endorheic, report)
        sea_mask = np.isin(cls, [OCEAN]) if a.outlet_to_sea else None
        basins_raster = None
        if a.outlet_fill_spill or a.outlet_fill_basin_mask:
            bfile = next(Path(a.basin_report).glob("*_integrity_basins.npy"), None)
            if bfile is not None:
                braw = np.load(bfile)
                if braw.shape == full_shape:
                    basins_raster = crop(braw)
                elif braw.shape == (H, W):
                    basins_raster = braw
        # [v7] --interior-hill-texture's PASS-B defade needs the interior mask; recompute it here (from this
        # run's own inputs) when PASS A did not already build it (pass A and pass B are separate processes).
        interior_bo = interior
        if a.interior_hill_texture > 0 and not interior_bo.any():
            interior_bo, _ = share_interior(mtn, land, water, exempt, cls, med_km, a, {})
        operation_land = land & ~native["held"] if native is not None else land
        Z = basin_outlets(Z, operation_land, mtn, area, med_km, dy, dx, a, report, basins, keep, sea_mask=sea_mask,
                          basins_raster=basins_raster, lake_id=lake_id, interior=interior_bo, exempt=exempt)
    # report the water balance of the exempt low basin(s) (e.g. Alturasia's one endorheic basin, R117-9)
    if a.l8 and extra_exempt.any():
        report["exempt_basin_balance"] = exempt_mask_balance(extra_exempt, a.l8, land, area)

    # protections: never change water / exempt cells' heights EXCEPT the R123-2 raised interior lakes
    protect = (water | exempt) & ~lake_changed
    Z[protect] = Z_in[protect]

    if native is not None:
        report["native_source"] = native["summary"]
        if a.preserve_source_routes: report["prescribed_routes"]=native["route_report"]
        report["native_source_gates"] = NATIVE.check_native_downstream(native,Z_in,Z)
        report["native_fixed_lakes"] = sorted(a._native_fixed_lakes)
        if a.preserve_carved_domain:
            report["carved_domain"] = dict(cells=int(carved.sum()),pass_class_excluded=8,
                unchanged=bool(np.array_equal(Z[carved],Z_in[carved])),
                boundary_rule="existing no-wall taper before floor application")
            if not report["carved_domain"]["unchanged"]:
                raise ValueError("Carved mountain domain changed")
    out_sha = sha_arr(Z)
    null = not (a.interior_floor or a.pass_plains or a.basin_outlets)
    report["out_sha256"] = out_sha
    report["null_bit_exact"] = bool(out_sha == in_sha)
    report["changed_cells"] = int((Z != Z_in).sum())
    report["seconds"] = round(time.time() - t0, 1)

    if null and out_sha != in_sha:
        raise SystemExit(f"FAIL null path not bit-exact: {in_sha} != {out_sha}")

    if not a.dry:
        np.save(outdir / f"{a.slug}_elev_interiors.npy", Z)
        np.savez_compressed(outdir / f"{a.slug}_interiors_aux.npz",
                            liftfield=(Z - Z_in).astype(np.float32),
                            interior=interior.astype(np.uint8))
    (outdir / "interiors_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"[{a.slug}] null={null} bit_exact={report['null_bit_exact']} changed={report['changed_cells']:,} "
          f"interior_raised={report.get('interior', {}).get('raised_km2', 0):,}km2 "
          f"lakes_raised={report.get('interior_lakes', {}).get('n_raised', 0)} "
          f"passes={report.get('passes', {}).get('n', 0)} "
          f"outlets={report.get('basin_outlets', {}).get('n_carved', 0)} "
          f"endorheic={report.get('basin_outlets', {}).get('n_kept_endorheic', 0)} {report['seconds']}s")


if __name__ == "__main__":
    main()
