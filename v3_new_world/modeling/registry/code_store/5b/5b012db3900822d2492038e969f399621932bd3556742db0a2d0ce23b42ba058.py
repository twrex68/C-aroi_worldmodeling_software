# REUSE CHECK: publication-only qualification guard and parent kernels; see make_seam_grade_v13.py.
# REUSE CHECK: complete input support for existing fallback; see make_seam_grade_v12.py.
# REUSE CHECK: actual input descent, no false flat-terminal success; see make_seam_grade_v11.py.
# REUSE CHECK: v10 repairs the existing breach numerical descent; see make_seam_grade_v10.py.
# REUSE CHECK: v9 carries native source minima into existing v8 bounds before drainage; see make_seam_grade_v9.py.
# REUSE CHECK: v8 extends installed v7 source ownership and repaired-height input; see parent-pinned make_seam_grade_v8.py.
#!/usr/bin/env python3
"""
l3_seam_grade_v7.py -- v6 + ONE new default-OFF flag (builder_D47FIX, R129/D47, the author's
stamp-moat ruling 2026-10-04; plan r2 Sec 4.1e): --stamp-upland-seam [SET] -- grades the stamp
(cls 4/5)-to-upland(upl_type != 0) boundary: a self-contained pass (NOT threaded through
grade_cluster's full ramp-placement orchestration -- see the module docstring for why and what
that means) that reuses this file's own smoothstep blend shape and steps_scan/Tmat extreme-share
methodology; the stamp side is never modified; reported separately in
rep["stamp_upland_seam_v7"], never folded into gates["extreme_share_graded_classes_le_0p15"].
Flag off = v6 bit-for-bit.

l3_seam_grade_v6.py (Builder C2, 2026-10-02) -- v5 + THREE default-off blocks: (1) --plateau-core-guard FRAC
(R121-3 / ADQ-138 a): cap the ramp WIDTH per guarded plateau unit so the inward reach a = (a/w) x w AND the lowering
band TOP_FRAC x w0 each take at most FRAC of the plateau's local width (a/w stays >= 1/3; the per-unit cap is written
for B's --support-taper). (2) --range-apron FRAC (ADQ-137 a): a modest range-front apron via --apron-frac (D34's
Polnaria circles take the same foothill apron). (3) --join-destripe (Worker B): a slope-following foot line replacing
the raster-seeded lobed envelope. All off (guard 0, apron None, no join-destripe) => v5 BIT-EXACT. Installable from a
workspace path via CEAROI_PROJECT.
l3_seam_grade_v5.py (2026-10-01, agent_K; Stage H) -- v4 + (1) R106-4 once on authored cliffs: coast / water-facing-seam
cells within 2 cells of the layout's own cliff arcs (partition key `cliff`, world islands only) are not re-graded by the
R106-4 pass; (2) `dry_or_null_bit_exact` compares the cells outside the R106-4 water patches. A partition without `cliff`
(the eleven sheets) is served exactly as v4.
l3_seam_grade_v4.py (2026-09-29, agent_J) -- v3 with the sheet geometry through cearoi_s12_sheet_geom_v1: the mean cell
steps and the ramp zones' engine frame from the adapter, so Polnaria (the azeq sheet) runs; the ten sheets == v3 bit-exact.

l3_seam_grade_v3.py -- v2 with the integrator's third iteration (2026-09-29, after the v2 review; v1 and v2 stay the
record; everything not named here is v2's):

 1. THE ADAPTIVE RAMP POSITION per graded seam. v2's placement (a = w/3 inside, 2w/3 outside, the foot raised with its
    ceiling lifted) stands where the ramp's outward reach ((1 - a/w) + RAMP_FADE) x w x (1 + W_VAR) fits within
    FOOT_ROOM x min(room, river): room = km straight out to water (or an R99 canyon trunk), river = km straight out to the
    first RIVER -- an input channel draining >= RIVER_KM2 (1000 km2, --river-km2) whose flow does not point outward
    (cos(flow, the outward normal) < 0.5: a river along the foot or toward it, which the raised foot would DAM; the
    drainage is the input's own, a priority-flood fill + steepest descent over the whole sheet). Else the ramp SHIFTS
    INWARD by the shortfall, its width (the grade) kept: a/w = 1 + RAMP_FADE - FOOT_ROOM x min / ((1 + W_VAR) w0), at most
    SHIFT_MAX = 0.8 (--shift-max; v1's cut-back reached 0.86 w everywhere the ceiling capped); where the water is still
    within reach at 0.8 w the ramp narrows too (v2's fallback, no new sea cliff). The shift is held along the seam (a/w =
    max(a/w, its 15 km along-seam mean)) and smoothed over 10 km in the cluster. Per graded stretch (contiguous graded seam
    cells of a unit) the report gives the case (in place / shifted for the water / shifted for a river), the shift (km),
    a/w, w, the river and room distances and the stretch's extreme share after (ramp_placement.stretches); per seam cell
    in <slug>_seam_cells.npz (placement_case, shift_km, river_km, a_over_w, narrowed, valley_seam).
    Why: under v2 the outward ramp dammed the river the input's LEM had carved along almost every escarpment foot, the
    drainage repair re-cut it, and the trench stayed between the plateau and its ramp (Enidar 0.52 / 0.53, Pantal S
    0.217); rivers >= 250 km2 lie within the outward reach of 79-95% of Pantal's / Enidar's graded seam.
 2. The shifted zone (deeper than v2's band, w0/3) LOWERS ONLY -- the cut-back rounds the plateau edge, the valleys cut
    into it keep their floors (blended over half a band); raising them there filled SI-2b's dome valleys by 1.6 km in
    straight-edged patches.
 3. --keep-share defaults to 0.10 (the author's lower bound): the kept-sharp part of a class's extreme share ~0.06-0.10.
 4. VALLEY SEAMS (Majoranas): a graded seam whose outward land rises again >= VALLEY_RIM (0.5) x the drop above the foot
    within the v2 ramp's outward part lies in a valley between two uplands. There (only), a feature-side valley within
    the v2 band that the full ramp would raise >= 50 m above its base-limited target takes v1's fill -- only when no river
    (>= RIVER_KM2) runs in it or on its rim; the counts are reported (ramp_placement.valley_fill); --no-valley-fill off.
    (Tested: the fill changes the class shares by < 0.001; applied everywhere it raised SI-2b's valleys in patches.)

v2's docstring follows.

l3_seam_grade_v2.py -- v1 with the integrator's two revisions (2026-09-29, after the v1 review; v1 stays the record):

 1. INTERIOR JOINS GRADE OUTWARD, never into the plateau: the ramp spans -w/3 .. +2w/3 about the seam always (v1 moved
    it up to 0.86 w inward -- a cut-back -- where the foot's field ceiling capped it); the feature's own edge changes only
    within w/3 of the seam (the blend fades out INSIDE w/3). Where the lower unit's field ceiling caps the foot (Pantal:
    SI-2b's ~300 m), the CEILING of those foot cells is LIFTED to the ramp (as the driver's v24 pass ramp lifts its zone
    cells' ceiling); the lifts are recorded per cell (<slug>_seam_ceiling_lift.npz) and per unit, and no cell ever stands
    above its (lifted) ceiling. Per contract island the plateau cover (the share of the island's land at >= 0.85 x the
    contract level) is reported before / after beside the inventory's cover target (R100-3: 30-60%).
 2. WATER-FACING PATCHES (R106-4) BITE LESS: the natural median grade G_nat (the Colorado Plateau escarpments' 10-90%
    grade, ~0.069) sets them -- a gentle grade of width D / G_nat (~22 km for 1,500 m; v1 used ~55 km) -- and half the
    patches (seeded, alternating) are CANYONS: a graded valley 2-6 km wide cut through the cliff, its floor rising
    inland at G_nat from the water to the plateau, narrowing toward a dendritic head (2-3 seeded tributaries, some forked,
    rising at 1.5 G_nat). A canyon patch counts its mouth width toward the cliff's 5% / 10% share. Per cliff: the forms
    and widths.
 3. --apron-frac defaults to 0: range fronts are MEASURED, not graded (ADQ-137 is the author's); their class is reported
    under measured_not_graded. The per-class gate covers only the classes the run actually grades (>= 1 graded unit);
    classes with nothing over the keep budget are reported under not_graded_below_keep.
 4. A plateau's outward ramp may raise R91 margin cells (a range's foothill band, cls 11) on its foot side; the range
    stamps themselves (cls 4 / 7 / 9) and every frozen cell stay untouched.
 5. The drainage repair runs up to 8 passes (the last-resort restore ring grows with the pass); a residual new closed
    basin is reported with its size in fill_test.zones_with_new and fails the gate (tolerance: none >= 5 cells).
 6. THE DRAINAGE THROUGH THE RAMP. (0) The repair's fill of a surviving basin may lift a graded cell's ceiling to the
    fill level (recorded as a ceiling lift; the fill completes the ramp; --no-fill-lift keeps v1's cap: Sironia's restore
    rings 4,801 -> 385 px, repair passes 8 -> 3); --repair fill tries the fill before the breach (tested, no gain). (a) A breach of a new closed basin is widened into a VALLEY: the graded cells beside
    the lowered path come down toward it over hw = clip(depth / 200 m per km, 1.5, 8 km), never below their input (v1 cut
    1-cell slots; the input's drainage runs ALONG an escarpment's foot, so a slot ran along the seam, the ramp beyond it).
    (b) The last-resort restore ring is round with a blended outer half (v1's 3x3 dilation left square blocks of input).
    (c) The engine transient carves every graded cell as in v1. Tested and OFF (--no-carve-feature): sparing the
    feature's cells the grade raised (valley mouths filled toward the ramp; the transient re-cuts the valleys the texture
    carries -- the E-W 1-cell lines on LP's island-plateau margins, inherited from Stage D's own) left their dams to the
    restore ring: the island-plateau residual rose 0.06-0.13 (Sironia 0.175 -> 0.235, LP 0.30 -> 0.38).
 7. THE FEATURE'S OWN SIDE (within w/3): its cells above the ramp are lowered to it (the rim rounded, the texture kept);
    a cell BELOW the ramp rises only by its neighbourhood's deficit, min(R + tex, z + max(R - base, 0)), base = the land
    median over +-BASE_KM (8 km): a foot zone inside the feature (Pantal N: the contract line lies at the escarpment's
    foot) rises to the ramp, a valley cut into high ground (a gorge in the plateau) keeps its depth below its rims
    (--feature-side base, the default); a FJORD UPLAND's own side is only lowered (its fjords are its character; the
    base does not tell a fjord from a foot in its dissected edge -- a Kethara fjord floor went 66 -> 2,134 m).
    On the foot side a fjord-upland cell rises by its base's deficit only (its fjords kept), any other foot to the
    ramp; --foot-base applies the base limit to every foot (tested: LP's island-plateau residual 0.31 -> 0.36; off). v1 moved every feature cell to the ramp + a +-3 km texture (--feature-side
    both): valleys wider than ~6 km were filled -- LP's fjords near a fjord-upland seam went up 2.2 km, to the plateau
    top, and coastal cells rose into new sea cliffs. --feature-side lower: lowered only (tested: the island-plateau
    residual 0.29 on ET). A second option, OFF: --carry-km2 A (an input drainage path bringing >= A km2 from outside the
    raised foot keeps its input floor through it; tested at 25: the carried valleys took the apron away, residual
    0.31-0.44 on all four sheets).
 8. FOOT ROOM: each interior seam's room (km straight out to water or an R99 canyon trunk) is measured; where the ramp's
    outward reach ((2/3 + the 0.15 fade) x w x (1 + W_VAR)) exceeds FOOT_ROOM (0.9) x the room, the ramp narrows to fit
    (never below w_min; a stays w/3 of it): the foot ends on land (no new sea cliff), the grade steeper, the feature's
    edge no deeper cut; --foot-room 0 = off. And sideways: a raised cell stays <= its nearest water's level + 0.15 x
    the distance (WATER_GRADE_CAP, ~2 x the natural grade) -- no new sea or lake cliff where a ramp runs along a coast. Such seams are reported (room_capped; the
    per-class residual_after_by_cause splits the extreme-after seam into kept sharp / graded without room / graded with
    room / not graded).
 9. The per-seam-cell table (<slug>_seam_cells.npz: position, normal, unit, class, interior, extreme before / after,
    kept, graded, room, ramp width asked / used, drop, step ratios) is written beside the report; the report splits the
    changes by what made them (change_split: interior ramps / water patches / repair or engine only) and lists the
    largest raises and lowerings with their class and maker (largest_changes).

v1's docstring follows (the rest of the method is unchanged).

l3_seam_grade_v1.py -- THE SEAM RULE (R106-2, the author 2026-09-29): raised plateaus and cliffs grade into the land;
with R106-4 (the author, 09:3x): the long water-facing cliffs take graded portions.

Runs between Stage D (l3_mountain_lem_v*) and Stage E (l3_glacial_v2). Every INTERIOR join (a feature edge meeting
other land, not water) grades back into the surrounding terrain; at most 10-15% of a unit's interior join stays an
extreme transition (a seeded selection of contiguous stretches, --keep-share, default 0.12); water-facing edges stay
sharp except R106-4's share. The integrator's reading (R106-2 impl), where the data asked, extended (each point says so):

 1. FEATURE UNITS (the class, then connected components per group / region):
      island plateau        the island-contract body (upl_type 3, groups 25000+) -- the whole body: Stage C's contract
                            line (membership 0.5) lies anywhere on the slope, a split cut Pantal's drop into two seams
      canyon plateau        upl_type 4 (R99)
      raised-plateau region region cells (upl_type 2, groups 40000+) of the kinds 'raised plateau', 'raised plateau /
                            canyonlands', 'high plateau canyon and valley';  rough-country region  the other kinds
      lone-cluster upland   upl_type 2, groups 10000-19999;  fjord upland  upl_type 1;  island upland (v17)  20000-24999
      plateau stamp         lone stamps (cls 5) touching an upland;  lone  the other cls 5 (both frozen: the lone gates)
      range + margin        cls 4, 7, 9, the cls 11 margins outside the uplands and the R91 enclosed holes (lem_extra
                            without an upland: ET has "plain" at 5,563 m inside its ranges)
      hill                  cls 6;   plain  cls 12 / 8 / 10 and the rest of the land
    A seam cell is a land cell with a 4-neighbour land cell of another unit; the seam belongs to the HIGHER side (the
    2 km step at the seam line, restricted to the own unit / other land, >= 0).
 2. THE STEP: the half-disc step (28 bilinear samples per side; physical km from the sheet's mean N-S / E-W cell steps,
    cearoi_native_geom_v1, as the driver) at r = 2, 5 and 10 km, scanned along the seam normal (half-disc centres at
    -r .. +r; range fronts at and outward only) and the maximum taken -- as Earth's statistic is taken at the steepest
    point. EXTREME = the step exceeds T(r) at any scale. T(r) = the equal-weight p90 of the same statistic on natural
    escarpment cells (non-max-suppressed 2 km step ridges >= 150 m, no water) of the ETOPO 2022 windows, resampled to
    the sheet's cells where it is coarser: PLATEAU-EDGE (Colorado Plateau, Norway; the top stays level beyond the edge)
    for all classes but the mountain stamps, MOUNTAIN-FRONT (Alps, central Andes, Himalayan front, Southern Alps) for
    range + margin and the lones. (The caller's 2 km-only reading missed the author's own example: Pantal N drops
    ~1,770 m over ~20 km = ~270 m at 2 km, under T(2) 448 m, but 880-1,100 m at 10 km.)
    WATER-FACING (exempt from the interior rule): the lower side within 3 km of sea / lake (the caller's reading), or
    reaching sea / lake within 15 km straight out of the seam (a plateau over a narrow coastal strip), or an R99 canyon
    trunk within 6 km (the canyon's own walls above its river).
 3. GRADING per unit: of its interior seam length L, the extreme stretches (gaps <= 3 km closed) are graded except a
    seeded set of contiguous stretches totalling keep_share x L (none when the extreme length <= keep_share x L).
    D = top - foot (the own side's p90 and the other side's p20 over 1-30 km half-annuli, smoothed along the seam);
    w = max(D / G, k_T D), G = 0.6408 x the Colorado Plateau escarpments' median 10-90% grade (so the ramp has the
    natural grade), k_T the width at which the ramp's steepest step stays under 0.85 T(r) at every scale (the ramp
    itself must not be extreme); w x (1 + 0.35 n), n seeded noise at 30 / 10 km (an irregular foot line).
    ONE JOINT PASS per cluster of graded seams (graded unit by unit, units undid each other): every cell takes its
    nearest graded seam's ramp, the parameters smoothed across the cluster (5 km):
      R(d) = foot + D (1 - smoothstep((d + a) / w)),  d the signed distance from the seam (< 0 on the feature side),
      a = w / 3 -- the plateau's own top rounded only within w/3 -- or more where the field CEILING (or a frozen cell,
      another unit's range, water) stops the foot rising: a = w smoothstep_inv(1 - (cap - foot) / D), a cut-back;
    the texture (the residual about a +-3 km median) carried; the foot side raised only; the feature side's cells
    standing > ~0.25 D above its top (peaks) kept; the ramp acts along its seam's normal (cos >= 0.7 full, <= 0.3
    none) and fades over 0.15 w beyond its top and foot and over 0.2 w toward a kept-sharp stretch. A range front keeps
    its own cells and takes a concave apron R = foot + (R0 - foot)(1 - d / w)^2 on the foot side (R0 <= its edge).
    A second pass re-grades the graded seams still extreme at 1.4 x w. R106-4: each continuous water-facing cliff
    (an extreme water-facing seam, or a coast whose inland step to the water level is extreme; fjord water, channels,
    mountain stamps, fjord uplands and canyon trunks excluded; measured along its edge in physical km, gaps <= 3 km
    closed) of 50-250 km takes 5% graded, >= 250 km 10% (SG_WATER_SHARE; seeded contiguous stretches, 30-100% of half
    the budget each): a cut-back grade down to the water on the land side (R = water + 2 m + D smoothstep(d / w), the
    land lowered to it, tapered over 0.15 w to the sharp rest -- a short stretch is a notch, a canyon mouth).
    THE DRAINAGE continues down the ramps by the erosion engine (cearoi_erosion_v6.erode, as the driver's _grow): a
    short transient (no uplift, --engine-steps x 1e5 yr) on the graded cells only (all else protected), the field's
    erodibility / diffusivity / channel-initiation area (>= 4 km2), outlets = water + the crop edge; the valleys cut at
    most 0.25 D into the ramp, never below the input on the foot side, never below a coast's water. Then a DRAINAGE
    REPAIR (up to 5 passes, crops 160 cells wider than the changed zones): a new closed basin is breached along the
    input's own drainage by lowering graded cells toward their input, else filled to its spill (under the ceiling),
    else the graded cells around it go back to their input.
 4. GATES: the extreme share of the interior joins after grading <= 0.15 per sheet and per graded class (the same seam
    cells, normals and statistic on the graded surface); frozen cells (water, lakes, channels, protect, outlets, canyon
    trunks, pass complexes and the driver's holds, lone stamps) bit-exact; no changed cell above max(ceiling, input);
    no graded land cell below min(input, 0.5 m) (Stage F's land floor);
    no new closed basin >= 5 cells (a priority-flood fill test on crops around the changed cells); the lone stamps'
    5 km-ring prominence not pushed under 200 m; --dry or no graded seam -> the surface bit-exact.

DROP-IN for --lem: the output folder holds <slug>_lem.npy (= <slug>_seam_graded.npy, the graded surface),
<slug>_lem_domain.npy (the Stage D domain + the cells this pass changed, so Stage F holds the ramps as it holds the
mountain stage; the driver's held gate z[~dom] == start holds on it), report.json (the Stage D report verbatim + the
keys seam_grade_v1 and seam_grade_source_lem), seam_grade_report.json, and <slug>_lem_start.npy, <slug>_lem_raw.npy,
pass_frame_v19.npz, pass_ramp_v24.npz, pass_routes_v19.json copied (or hard-linked, --link-mode hardlink) unchanged.

    python l3_seam_grade_v3.py --slug sironia --lem <mountain_lem dir> --field <uplift_field dir> --part <partition dir>
                               --out <new dir> [--seed 20260918] [--keep-share 0.10] [--dry] [--engine-steps 20]
                               [--apron-frac 0] [--crop NAME:Y0:X0:H:W ...] [--auto-crops N] [--link-mode copy|hardlink]
"""
import argparse
import json
import os
import sys
import shutil
import time
from collections import deque
from datetime import date
from pathlib import Path

import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy import ndimage

# ---- Builder C2: make the cearoi_* imports resolve from a workspace path (CEAROI_PROJECT honoured; QA v4 convention)
_CEAROI_ROOT = Path(os.environ.get("CEAROI_PROJECT", str(Path(__file__).resolve().parents[3])))
_CEAROI_SCRIPTS = _CEAROI_ROOT / "v3_new_world/modeling/scripts"
if str(_CEAROI_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_CEAROI_SCRIPTS))
import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G9
import cearoi_noise_v1 as NZ
import cearoi_seeds_v1 as SS
import cearoi_s12_sheet_geom_v1 as SGEO     # v4: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)

PROJECT = Path(os.environ.get("CEAROI_PROJECT", str(Path(__file__).resolve().parents[3])))   # C2: overridable
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
ETOPO = RF / "etopo2022_windows_20260924_v1"
SEED = 20260918
VERSION = "l3_seam_grade_v3"

# ---- classes ------------------------------------------------------------------------------------------------------
C_ISLPLAT, C_CANYON, C_RPLAT, C_STAMP, C_RANGE, C_LONE, C_RROUGH, C_LONEUP, C_FJORD, C_ISLV17, C_HILL, C_PLAIN = range(1, 13)
CLASS_NAME = {C_ISLPLAT: "island plateau", C_CANYON: "canyon plateau", C_RPLAT: "raised-plateau region",
              C_STAMP: "plateau stamp", C_RANGE: "range + margin", C_LONE: "lone", C_RROUGH: "rough-country region",
              C_LONEUP: "lone-cluster upland", C_FJORD: "fjord upland", C_ISLV17: "island upland (v17)",
              C_HILL: "hill", C_PLAIN: "plain"}
PLATEAU_KINDS = ("raised plateau", "raised plateau / canyonlands", "high plateau canyon and valley")
FROZEN_CLASSES = (C_STAMP, C_LONE)      # lone stamps: their shape is the lone gates' (R100-5, one summit, no moat) -- measured, not graded
FRONT_CLASSES = (C_RANGE, C_STAMP, C_LONE)   # judged against Earth's mountain fronts
CONTRACT_MEM = 0.5                      # the island plateau: Stage C contract membership >= 0.5
# ---- the statistic ------------------------------------------------------------------------------------------------
RADII_KM = (2.0, 5.0, 10.0)             # the half-disc radii: "2 km inside" and the wider scales the data asks for
HD_NR, HD_NA = 4, 7                     # half-disc samples: 4 equal-area radii x 7 angles
HD_SEP = 0.8488                         # the centroid separation of two half-discs of radius r, / r (8 / 3 pi)
MIN_VALID = 0.3                         # a side needs >= 30% of its samples on its own ground
SCAN_FRAC = (-1.0, -0.5, 0.0, 0.5, 1.0)  # the escarpment scan: half-disc centres at s = f x r along the seam normal
ANN_R_KM = (1.0, 3.0, 6.0, 10.0, 15.0, 22.0, 30.0)  # the drop D: half-annuli 1-30 km
ANN_A_DEG = (-60.0, -30.0, 0.0, 30.0, 60.0)
WATER_KM = 3.0                          # water-facing: the lower side within 3 km of water
WATER_PROBE_KM = 1.0                    # ... probed 1 km out of the seam
WATER_REACH_PROBES_KM = (1.0, 3.0, 6.0, 10.0, 15.0)   # the coastal escarpment: water straight out of the seam within 15 km
TRUNK_REACH_KM = 6.0                    # a canyon wall: an R99 canyon trunk within 6 km straight out of the seam
TOP_Q, FOOT_Q = 90.0, 20.0              # the plateau top / the foot: quantiles of the own / other half-annulus samples (1-30 km)
TOP_BAND = 0.15                         # the plateau top: cells within 0.15 D of the top level (the rest of the unit near the seam is its slope)
# ---- the calibration ----------------------------------------------------------------------------------------------
CAL_PLATEAU = ("colorado_plateau", "norway_fjords")
CAL_FRONT = ("alps", "andes_central", "himalaya_front", "southern_alps_nz")
CAL_SMIN = 150.0                        # an escarpment edge: a 2 km step ridge >= 150 m
CAL_Q = 90.0                            # the threshold: p90 of the natural steps
CAL_PLATEAU_RISE = 0.75                 # plateau edges: 4-8 km beyond the edge rises < 0.75 x step above its upper half
CAL_GRADE_DROP = 300.0                  # the grade: profiles with a drop >= 300 m
ERF_1090 = 0.6408                       # the 10-90% width of the erf ramp (sigma = w / 4) / w
ERF_SLOPE = 1.596                       # its steepest slope, x D / w
RAMP_SAFETY = 0.85                      # the ramp's steepest step <= 0.85 T(r) at every scale
# ---- the grading --------------------------------------------------------------------------------------------------
GAP_KM = 3.0                            # extreme stretches closed along the seam over gaps <= 3 km
TOP_FRAC = 1.0 / 3.0                    # the plateau edge lowered within w/3
W_VAR = 0.35                            # the ramp width widened by a seeded 0 .. 0.35 along the seam (an irregular foot line)
WATER_GRADE_CAP = 0.15                  # v2: a raised cell stays <= its nearest water's level + 0.15 x the distance (~2 x the natural grade)
BASE_KM = 8.0                           # v2: a feature cell below the ramp rises only by its +-8 km land median's deficit (--feature-side base)
TEX_KM = 3.0                            # the texture: the residual about a median over +-3 km
FRONT_KM = (30.0, 10.0)                 # the front noise wavelengths (km)
TAPER_W = 0.2                           # the taper toward a kept-sharp stretch, x w
SMOOTH_KM = 3.0                         # D / top / foot smoothed along the seam
W_MAX_KM = 90.0
W_SMOOTH_KM = 5.0                       # the per-cell width field smoothed (the nearest seam switches between seams)
LONE_RING_KM, LONE_PROM_M = 5.0, 200.0    # the lone check: the driver's R100-5 ring and minimum prominence (proxy: summit - ring p90)
ZONE_MERGE, ZONE_MARGIN = 32, 160           # the drainage repair / fill test: changes within 32 cells form one zone, judged on a crop 160 cells wider (a basin is judged whole)
RESTORE_RING = 2                        # the repair's last resort: the graded cells within 2 x pass cells of a surviving basin go back to their input
REPAIR_PASSES = 8                       # the drainage repair repeated until a pass finds no new closed basin
CARRY_KM2 = 0.0                         # v2 option (--carry-km2, off): an input drainage path bringing >= this many km2 from outside the raised foot is carried through it (tested at 25: the grade left 0.29-0.44 of the island-plateau seam extreme)
BREACH_SLOPE = 200.0                    # v2: a breach through the ramp is a valley: its walls come up over hw = depth / 200 m per km
BREACH_HW_KM = (1.5, 8.0)               # ... hw within 1.5 .. 8 km (graded cells only; never below input)
CARRY_SLOPE = 150.0                     # ... its valley walls come up over hw = raise / 150 m per km
CARRY_HW_KM = (2.0, 10.0)               # ... hw within 2 .. 10 km
RIVER_KM2 = 1000.0                      # v3: a river = the input's channel draining >= 1000 km2 (--river-km2; 250 tested: 1.4-2.3x more seam shifted, the classes 0.01-0.02 lower)
RIVER_COS = 0.5                         # v3: ... that does not flow OUTWARD (cos(its flow, the seam's outward normal) < 0.5): along the foot or toward it
SHIFT_MAX = 0.8                         # v3: the ramp shifts inward at most to a = 0.8 w (v1's cut-back reached 0.86 w; --shift-max)
VALLEY_RIM = 0.5                        # v3: a VALLEY SEAM: the land straight out (within the ramp's outward part) rises again >= 0.5 x the drop above the foot (an upland across the valley)
A_SMOOTH_KM = 15.0                      # v3: the shift held along the seam: a/w = max(a/w, its 15 km along-seam mean) (a shoulder, no step between stretches)
A_FIELD_KM = 10.0                       # v3: ... and the a field in the cluster smoothed over 10 km (the nearest-seam switch deep inside the feature)
VALLEY_MIN_M = 50.0                     # v3: a feature-side valley = the connected cells the full ramp would raise >= 50 m above their base-limited target
FOOT_ROOM = 0.9                         # v2: a ramp's outward reach (its foot part + the fade, widened by W_VAR) uses <= 0.9 of the seam's room to water
APRON_FRAC = 0.0                        # v2: range fronts measured, not graded (ADQ-137); v1 used 1.0 (a concave apron to the range edge)
PEAK_GUARD = 0.25                       # a feature-side cell more than ~0.25 D above the top (a peak) is not cut
GRADE2_WIDEN = 1.4                     # the second grade pass: the still-extreme graded seams at 1.4 x their width
RAMP_FADE = 0.15                       # the grade fades out over 0.15 w beyond the ramp top (inside the feature) and beyond its foot
ANG_COS = (0.3, 0.7)                    # the ramp acts along its seam's normal: weight smoothstep((cos - 0.3) / 0.4)
ANG_SMOOTH_KM = 3.0
# ---- R106-4 (the author, 2026-09-29): the long water-facing cliffs take graded portions
SG_WATER_SHARE = ((50.0, 0.05), (250.0, 0.10))   # a cliff of [50, 250) km: 5% graded; [250 km, ...): 10%; under 50 km: as it is
WATER_SHARE = SG_WATER_SHARE
WATER_MIN_KM = SG_WATER_SHARE[0][0]
WATER_STRETCH = (0.3, 1.0)              # a graded stretch: U(0.3, 1) x max(3 cells, WATER_STRETCH_FRAC x the budget) -- short notches and longer grades
WATER_STRETCH_FRAC = 0.5
WATER_TAPER = 0.15                      # the cut-back grade tapers over 0.15 w toward the sharp rest of the cliff
CANYON_W_KM = (2.0, 6.0)                # R106-4 v2: a canyon patch: a graded valley 2-6 km wide at its mouth
CANYON_BRANCHES = (2, 3)                # ... and a dendritic head of 2-3 tributaries (each forking with probability 0.5)
PATCH_CROP_KM = 120.0                   # an --auto-crops panel around a water-facing patch (km)
PLATEAU_NEAR = 0.85                     # v2 island cover: land at >= 0.85 x the contract level counts as plateau
WATER_MARGIN_M = 2.0                    # a graded coast stays 2 m above its water
KEEP_STRETCH = (0.5, 1.0)               # a kept stretch: U(0.5, 1) x max(3 cells, 0.4 x the keep budget)
# ---- the drainage (the engine transient on the ramp) --------------------------------------------------------------
ENG_KALP, ENG_D, ENG_DT = 1.25e-3, 0.3, 1e5     # the driver's kalp, D (alpine base), dt
ENG_STEPS = 20                                   # 2 Myr of carving on the fresh ramp
ENG_ACC_MIN = 4.0                                # km2: the channel-initiation floor on the ramp (no combing)
ENG_MARGIN = 8                                   # crop margin (cells)
LAND_MIN_M = 0.5                                 # a graded land cell never below min(input, 0.5 m) (Stage F's land floor)
CARVE_FRAC = 0.25                                # the transient's valleys: at most 0.25 x the local drop deep into the ramp
FILL_MIN_CELLS = 5                               # a new closed basin "larger than a few cells"
AUTO_CROP_KM = 330.0                             # an --auto-crops panel's side (km)
FILL_DEPTH = 0.5                                 # m
N8 = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def half_disc_offsets(R, nr=HD_NR, na=HD_NA):
    rr = R * np.sqrt((np.arange(nr) + 0.5) / nr)
    aa = np.radians(np.linspace(-90.0, 90.0, na + 2)[1:-1])
    return (rr[:, None] * np.cos(aa)[None]).ravel(), (rr[:, None] * np.sin(aa)[None]).ravel()


def annulus_offsets():
    rr = np.asarray(ANN_R_KM); aa = np.radians(np.asarray(ANN_A_DEG))
    return (rr[:, None] * np.cos(aa)[None]).ravel(), (rr[:, None] * np.sin(aa)[None]).ravel()


# ==================================================================================================================
# CALIBRATION on the ETOPO windows
# ==================================================================================================================
def _etopo(name):
    d = np.load(ETOPO / f"{name}.npz")
    z = d["z"].astype(np.float64)    # north up (row 0 = the northern edge)
    dy = (1.0 / 120.0) * 111.195     # Earth: 30 arc-seconds of latitude (km)
    dx = dy * float(np.cos(np.radians(float(np.mean(d["lat"])))))
    return z, dy, dx


def _resample(z, dy, dx, dyt, dxt):
    fy, fx = dyt / dy, dxt / dx
    if fy <= 1.0 and fx <= 1.0:
        return z, dy, dx, False
    fy, fx = max(fy, 1.0), max(fx, 1.0)
    zs = ndimage.gaussian_filter(z, (0.45 * fy, 0.45 * fx), mode="nearest")
    H, W = z.shape
    Hn, Wn = int(H / fy), int(W / fx)
    Y, X = np.meshgrid((np.arange(Hn) + 0.5) * fy - 0.5, (np.arange(Wn) + 0.5) * fx - 0.5, indexing="ij")
    return ndimage.map_coordinates(zs, [Y, X], order=1, mode="nearest"), dy * fy, dx * fx, True


def _earth_edges(z, dy, dx, plateau_filter):
    """Escarpment edge cells: 2 km step ridges >= CAL_SMIN (land, no water in the half-discs); their uphill normals."""
    H, W = z.shape
    water = z <= 0.5
    zsm = ndimage.gaussian_filter(z, (max(0.5, 0.5 * RADII_KM[0] / dy), max(0.5, 0.5 * RADII_KM[0] / dx)), mode="nearest")
    gy, gx = np.gradient(zsm, dy, dx)
    gm = np.hypot(gy, gx) + 1e-12
    ny, nx = gy / gm, gx / gm
    s, t = half_disc_offsets(RADII_KM[0])
    Y, X = np.mgrid[0:H, 0:W].astype(np.float64)
    up = np.zeros((H, W)); dn = np.zeros((H, W)); wet = np.zeros((H, W), bool)
    wf = water.astype(np.float64)
    for si, ti in zip(s, t):
        oy = (si * ny - ti * nx) / dy; ox = (si * nx + ti * ny) / dx
        up += ndimage.map_coordinates(z, [Y + oy, X + ox], order=1, mode="nearest")
        dn += ndimage.map_coordinates(z, [Y - oy, X - ox], order=1, mode="nearest")
        wet |= ndimage.map_coordinates(wf, [Y - oy, X - ox], order=0, mode="nearest") > 0.5
        wet |= ndimage.map_coordinates(wf, [Y + oy, X + ox], order=0, mode="nearest") > 0.5
    st = (up - dn) / len(s)
    a = ndimage.map_coordinates(st, [Y + ny, X + nx], order=1, mode="nearest")
    b = ndimage.map_coordinates(st, [Y - ny, X - nx], order=1, mode="nearest")
    ok = (st >= a) & (st >= b) & ~wet & ~water & (st >= CAL_SMIN)
    if plateau_filter:
        far = np.zeros((H, W))
        for s_ in (4.0, 5.0, 6.0, 7.0, 8.0):
            far += ndimage.map_coordinates(z, [Y + s_ * ny / dy, X + s_ * nx / dx], order=1, mode="nearest")
        far /= 5.0
        ok &= (far - (z + 0.5 * st)) <= CAL_PLATEAU_RISE * st
    ys, xs = np.nonzero(ok)
    return ys, xs, ny[ys, xs], nx[ys, xs]


def _earth_steps(z, ys, xs, ny, nx, dy, dx, R):
    s, t = half_disc_offsets(R)
    up = np.zeros(ys.size); dn = np.zeros(ys.size)
    for si, ti in zip(s, t):
        oy = (si * ny - ti * nx) / dy; ox = (si * nx + ti * ny) / dx
        up += ndimage.map_coordinates(z, [ys + oy, xs + ox], order=1, mode="nearest")
        dn += ndimage.map_coordinates(z, [ys - oy, xs - ox], order=1, mode="nearest")
    return (up - dn) / len(s)


def _profiles_grade(z, ys, xs, ny, nx, dy, dx, L=15.0, ds=0.5):
    ss = np.arange(-L, L + 1e-9, ds)
    pr = ndimage.map_coordinates(z, [ys[:, None] + ss[None] * ny[:, None] / dy, xs[:, None] + ss[None] * nx[:, None] / dx], order=1, mode="nearest")
    top = np.median(pr[:, ss >= 8.0], axis=1); foot = np.median(pr[:, ss <= -8.0], axis=1)
    D = top - foot
    c = len(ss) // 2
    w = np.full(len(ys), np.nan)
    for i in range(len(ys)):
        if D[i] <= 0:
            continue
        lo, hi = foot[i] + 0.1 * D[i], foot[i] + 0.9 * D[i]
        b_ = np.nonzero(pr[i, :c + 1] <= lo)[0]; a_ = np.nonzero(pr[i, c:] >= hi)[0]
        if b_.size and a_.size:
            w[i] = ss[c + a_[0]] - ss[b_[-1]]
    return D, w


def _pooled_q(vals_by_window, q):
    allv = np.concatenate(vals_by_window)
    wts = np.concatenate([np.full(v.size, 1.0 / max(v.size, 1)) for v in vals_by_window])
    o = np.argsort(allv); cw = np.cumsum(wts[o]); cw /= cw[-1]
    return float(allv[o][min(int(np.searchsorted(cw, q / 100.0)), allv.size - 1)])


def calibrate(dy_t, dx_t):
    """T(r) (m) for the plateau-edge and mountain-front sets, G and k_T, at the sheet's cell size."""
    rec = {}
    sets = {}
    grade = None
    for group, names, pf in (("plateau_edge", CAL_PLATEAU, True), ("mountain_front", CAL_FRONT, False)):
        per_r = {R: [] for R in RADII_KM}
        for name in names:
            z0, dy0, dx0 = _etopo(name)
            z, dy, dx, rs = _resample(z0, dy0, dx0, dy_t, dx_t)
            ys, xs, ny, nx = _earth_edges(z, dy, dx, pf)
            fy, fx = ys.astype(np.float64), xs.astype(np.float64)
            r = dict(set=group, cell_km=[round(dy, 3), round(dx, 3)], resampled=rs, edge_cells=int(ys.size))
            for R in RADII_KM:
                v = _earth_steps(z, fy, fx, ny, nx, dy, dx, R)
                per_r[R].append(v)
                r[f"step_{R:g}km_p50_p75_p90_p95"] = [round(float(np.percentile(v, q)), 1) for q in (50, 75, 90, 95)]
            if name == "colorado_plateau":
                rng = SS.rng(SEED, VERSION, "calibration", name)
                pick = rng.choice(ys.size, min(4000, ys.size), replace=False)
                D, w = _profiles_grade(z, fy[pick], fx[pick], ny[pick], nx[pick], dy, dx)
                okg = np.isfinite(w) & (D >= CAL_GRADE_DROP) & (w > 0)
                Gn = D[okg] / (w[okg] * 1000.0)
                grade = dict(profiles=int(okg.sum()), natural_grade_10_90_p25_p50_p75=[round(float(np.percentile(Gn, q)), 4) for q in (25, 50, 75)],
                             drop_m_p50=round(float(np.median(D[okg])), 1), width_10_90_km_p50=round(float(np.median(w[okg])), 2))
            rec[name] = r
        sets[group] = {f"{R:g}": round(_pooled_q(per_r[R], CAL_Q), 1) for R in RADII_KM}
    G_nat = grade["natural_grade_10_90_p25_p50_p75"][1]
    G = ERF_1090 * G_nat
    # k_T (km of ramp per m of drop): the smoothstep's steepest slope 1.5 D / w times the half-disc centroid separation
    # 0.849 r stays under RAMP_SAFETY x T(r) at every scale
    kT = {g: max(ERF_SLOPE * HD_SEP * R / (RAMP_SAFETY * sets[g][f"{R:g}"]) for R in RADII_KM) for g in sets}
    return dict(T_m=sets, G=round(G, 4), G_natural_10_90=G_nat, k_T_km_per_m=kT, windows=rec, grade=grade,
                rule=(f"T(r) = the equal-weight pooled p{int(CAL_Q)} of the half-disc step (r = {', '.join(f'{R:g}' for R in RADII_KM)} km) on natural "
                      f"escarpment cells (2 km step ridges >= {CAL_SMIN:g} m, no water) -- plateau_edge: {', '.join(CAL_PLATEAU)} (the top level beyond "
                      f"the edge); mountain_front: {', '.join(CAL_FRONT)} -- at the sheet's cell size where coarser than ETOPO 30\"; G = {ERF_1090} x "
                      f"the Colorado Plateau escarpments' median 10-90% grade (drop >= {CAL_GRADE_DROP:g} m); ramp width w = max(D / G, k_T x D)"))


# ==================================================================================================================
# UNITS
# ==================================================================================================================
def build_units(cls, lake, F, sw, z_rec, kinds_by_index, say, explicit_water=None):
    H, W = cls.shape
    water = np.isin(cls, (0, 1, 2, 3)) | (lake > 0)
    if explicit_water is not None: water |= explicit_water
    land = ~water
    ut = F["upl_type"][sw] if "upl_type" in F.files else np.zeros((H, W), np.uint8)
    ug = F["upl_group"][sw] if "upl_group" in F.files else np.zeros((H, W), np.int32)
    rid = F["region_id"][sw] if "region_id" in F.files else np.zeros((H, W), np.int16)
    cc = np.zeros((H, W), np.uint8)
    sub = np.zeros((H, W), np.int32)
    cc[land] = C_PLAIN
    cc[land & (cls == 6)] = C_HILL
    free = land & ~np.isin(cls, (4, 5, 7, 9))
    m = free & (ut == 1); cc[m] = C_FJORD; sub[m] = ug[m]
    m = free & (ut == 2) & (ug >= 10000) & (ug < 20000); cc[m] = C_LONEUP; sub[m] = ug[m]
    m = free & (ut == 2) & (ug >= 40000)
    plat_idx = [int(i) for i, k in kinds_by_index.items() if k in PLATEAU_KINDS]
    mp = m & np.isin(rid, plat_idx) if plat_idx else np.zeros((H, W), bool)
    cc[mp] = C_RPLAT; sub[mp] = rid[mp]
    mr = m & ~mp; cc[mr] = C_RROUGH; sub[mr] = rid[mr]
    m = free & (ut == 3) & (ug >= 20000) & (ug < 25000); cc[m] = C_ISLV17; sub[m] = ug[m]
    m = free & (ut == 3) & (ug >= 25000) & (ug < 30000)
    n_contract = int(m.sum()); n_core = 0
    if m.any():
        # the island plateau is the contract body (its core, shoulder and lowland: Stage C's contract line lies anywhere on
        # the slope, so a membership split cut Pantal's 1,800 m drop into two seams); the core is reported
        um = F["upl_mean"][sw]; up = F["upl_peak"][sw]
        den = np.maximum(up[m].astype(np.float64) - z_rec[m], 1.0)
        n_core = int((np.clip((um[m].astype(np.float64) - z_rec[m]) / den, 0.0, 1.0) >= CONTRACT_MEM).sum())
        cc[m] = C_ISLPLAT; sub[m] = ug[m]
        del um, up, den
    m = free & (ut == 4); cc[m] = C_CANYON; sub[m] = ug[m]
    rng_ = land & (np.isin(cls, (4, 7, 9)) | ((cls == 11) & (cc == C_PLAIN)))
    # the R91 enclosed holes (field lem_extra without an upland type): plain / hill / valley cells the driver lifted with
    # their range (ET has "plain" at 5,563 m inside its ranges) -- they belong to the range's unit, not the plains
    if "lem_extra" in F.files:
        hole = land & F["lem_extra"][sw] & (ut == 0) & np.isin(cls, (6, 8, 12))
        rng_ |= hole
        n_hole = int(hole.sum())
        del hole
    else:
        n_hole = 0
    cc[rng_] = C_RANGE; sub[rng_] = 0
    lone = land & (cls == 5)
    if lone.any():
        lab_l, n_l = ndimage.label(lone, np.ones((3, 3), bool))
        near = ndimage.binary_dilation(ut > 0, np.ones((3, 3), bool), 2)
        touch = np.zeros(n_l + 1, bool); touch[np.unique(lab_l[near & lone])] = True; touch[0] = False
        st_ = touch[lab_l] & lone
        cc[lone] = C_LONE; cc[st_] = C_STAMP
        del lab_l, near
    say("classes: " + ", ".join(f"{CLASS_NAME[c]} {int((cc == c).sum())}" for c in CLASS_NAME) + f"; contract cells {n_contract} (plateau core {n_core}); enclosed range holes {n_hole}")
    U = np.zeros((H, W), np.int32)
    ucls = [0]; usub = [0]
    nxt = 1
    s8 = np.ones((3, 3), bool)
    for c in CLASS_NAME:
        mc = cc == c
        if not mc.any():
            continue
        subs = np.unique(sub[mc])
        if subs.size == 1:
            lab, n = ndimage.label(mc, s8)
            U[mc] = lab[mc] + (nxt - 1)
            ucls += [c] * n; usub += [int(subs[0])] * n; nxt += n
            del lab
            continue
        key = np.where(mc, sub + 1, 0)
        objs = ndimage.find_objects(key)
        for k_, sl in enumerate(objs, 1):
            if sl is None:
                continue
            mk = key[sl] == k_
            lab, n = ndimage.label(mk, s8)
            Us = U[sl]; Us[mk] = lab[mk] + (nxt - 1)
            ucls += [c] * n; usub += [k_ - 1] * n; nxt += n
        del key
    return cc, U, np.asarray(ucls, np.uint8), np.asarray(usub, np.int32), land, water


def boundary_cells(U, land):
    H, W = U.shape
    b = np.zeros((H, W), bool)
    b[1:] |= land[1:] & land[:-1] & (U[1:] != U[:-1])
    b[:-1] |= land[:-1] & land[1:] & (U[:-1] != U[1:])
    b[:, 1:] |= land[:, 1:] & land[:, :-1] & (U[:, 1:] != U[:, :-1])
    b[:, :-1] |= land[:, :-1] & land[:, 1:] & (U[:, :-1] != U[:, 1:])
    return b


def seam_normals(U, land, ys, xs, dy, dx):
    """Unit vectors (km space) from the cell's own unit toward the other land around it."""
    H, W = U.shape
    rad = int(min(4, max(2, np.ceil(1.5 / min(dy, dx)))))
    offs = []
    for oy in range(-rad, rad + 1):
        for ox in range(-rad, rad + 1):
            r = np.hypot(oy * dy, ox * dx)
            if 0 < r <= rad * max(dy, dx) + 1e-9:
                offs.append((oy, ox, oy * dy / r / r, ox * dx / r / r))
    a = U[ys, xs]
    vy = np.zeros(ys.size); vx = np.zeros(ys.size)
    for oy, ox, wy, wx in offs:
        yy = np.clip(ys + oy, 0, H - 1); xx = np.clip(xs + ox, 0, W - 1)
        u = U[yy, xx]; l_ = land[yy, xx]
        sg = np.where(l_ & (u != a), 1.0, np.where(u == a, -1.0, 0.0))
        vy += sg * wy; vx += sg * wx
    n = np.hypot(vy, vx)
    bad = n < 1e-9
    n[bad] = 1.0
    ny, nx = vy / n, vx / n
    if bad.any():
        for oy, ox in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy = np.clip(ys + oy, 0, H - 1); xx = np.clip(xs + ox, 0, W - 1)
            f = bad & (U[yy, xx] != a)
            ny[f] = oy; nx[f] = ox; bad &= ~f
    return ny, nx


def side_samples(z, U, land, ys, xs, ny, nx, dy, dx, s_off, t_off, keep=False):
    """Own-side / other-side samples about the seam line (the cell edge along n): means and valid fractions
    (with keep=True also the (N, K) sample matrices, NaN where not on its side)."""
    H, W = z.shape
    a = U[ys, xs]
    e = 0.5 / np.maximum(np.abs(ny) / dy, np.abs(nx) / dx)
    K = len(s_off)
    own_s = np.zeros(ys.size); own_n = np.zeros(ys.size); oth_s = np.zeros(ys.size); oth_n = np.zeros(ys.size)
    mo = np.full((ys.size, K), np.nan) if keep else None; mb = np.full((ys.size, K), np.nan) if keep else None
    fy, fx = ys.astype(np.float64), xs.astype(np.float64)
    for k, (si, ti) in enumerate(zip(s_off, t_off)):
        for sg in (-1.0, 1.0):
            py = fy + ((e + sg * si) * ny - ti * nx) / dy
            px = fx + ((e + sg * si) * nx + ti * ny) / dx
            zv = ndimage.map_coordinates(z, [py, px], order=1, mode="nearest")
            iy = np.clip(np.rint(py).astype(np.int64), 0, H - 1); ix = np.clip(np.rint(px).astype(np.int64), 0, W - 1)
            uv = U[iy, ix]
            if sg < 0:
                ok = uv == a
                own_s += np.where(ok, zv, 0.0); own_n += ok
                if keep:
                    mo[:, k] = np.where(ok, zv, np.nan)
            else:
                ok = land[iy, ix] & (uv != a)
                oth_s += np.where(ok, zv, 0.0); oth_n += ok
                if keep:
                    mb[:, k] = np.where(ok, zv, np.nan)
    own = np.where(own_n > 0, own_s / np.maximum(own_n, 1), np.nan)
    oth = np.where(oth_n > 0, oth_s / np.maximum(oth_n, 1), np.nan)
    return own, oth, own_n / K, oth_n / K, e, mo, mb


def seam_length(ny, nx, dy, dx):
    """km of seam line one 4-boundary cell stands for (a straight boundary with normal n)."""
    # a unit normal gives >= 1 / max(dy, dx); a degenerate (zero) normal -- a one-cell spit ringed by water -- is one cell
    return 1.0 / np.maximum(np.abs(ny) / dx + np.abs(nx) / dy, 1.0 / max(dy, dx))


def steps_multi(z, U, land, ys, xs, ny, nx, dy, dx, chunk=200000):
    """(N, len(RADII_KM)) steps (own - other; NaN where a side is short of MIN_VALID) and the seam offsets e."""
    N = ys.size
    D = np.full((N, len(RADII_KM)), np.nan); ee = np.zeros(N)
    zf = np.asarray(z, np.float32)
    offs = [half_disc_offsets(R) for R in RADII_KM]
    for i0 in range(0, N, chunk):
        sl = slice(i0, min(N, i0 + chunk))
        for j, (s_off, t_off) in enumerate(offs):
            own, oth, fo, fb, e, _, _ = side_samples(zf, U, land, ys[sl], xs[sl], ny[sl], nx[sl], dy, dx, s_off, t_off)
            D[sl, j] = np.where((fo >= MIN_VALID) & (fb >= MIN_VALID), own - oth, np.nan)
            ee[sl] = e
    return D, ee


def steps_scan(z, U, land, frontmask, ys, xs, ny, nx, dy, dx, front_seam=None, chunk=100000):
    """(N, len(RADII_KM)): the escarpment step near the seam, as Earth's calibration measures it (at the steepest point):
    the half-disc step (up = the unit's side) centred at c + s n for s in SCAN_FRAC x r, the maximum over s; samples on
    land and not on another unit's range / lone stamp. NaN where a side is short of MIN_VALID."""
    H, W = z.shape
    N = ys.size
    out = np.full((N, len(RADII_KM)), np.nan)
    zf = np.asarray(z, np.float32)
    for i0 in range(0, N, chunk):
        sl = slice(i0, min(N, i0 + chunk))
        y_, x_, ny_, nx_ = ys[sl].astype(np.float64), xs[sl].astype(np.float64), ny[sl], nx[sl]
        a = U[ys[sl], xs[sl]]
        for j, R in enumerate(RADII_KM):
            s_off, t_off = half_disc_offsets(R)
            best = np.full(y_.size, -np.inf)
            for f in SCAN_FRAC:
                c = f * R
                up_s = np.zeros(y_.size); up_n = np.zeros(y_.size); dn_s = np.zeros(y_.size); dn_n = np.zeros(y_.size)
                for si, ti in zip(s_off, t_off):
                    for sg in (-1.0, 1.0):
                        py = y_ + ((c + sg * si) * ny_ - ti * nx_) / dy
                        px = x_ + ((c + sg * si) * nx_ + ti * ny_) / dx
                        zv = ndimage.map_coordinates(zf, [py, px], order=1, mode="nearest")
                        iy = np.clip(np.rint(py).astype(np.int64), 0, H - 1); ix = np.clip(np.rint(px).astype(np.int64), 0, W - 1)
                        ok = land[iy, ix] & ~(frontmask[iy, ix] & (U[iy, ix] != a))
                        if sg < 0:
                            up_s += np.where(ok, zv, 0.0); up_n += ok
                        else:
                            dn_s += np.where(ok, zv, 0.0); dn_n += ok
                K = len(s_off)
                v = np.where((up_n >= MIN_VALID * K) & (dn_n >= MIN_VALID * K), up_s / np.maximum(up_n, 1) - dn_s / np.maximum(dn_n, 1), -np.inf)
                if front_seam is not None and f < 0:     # a range front: scanned at and outward of the seam only (inward is its own relief)
                    v = np.where(front_seam[sl], -np.inf, v)
                best = np.maximum(best, v)
            out[sl, j] = np.where(np.isfinite(best), best, np.nan)
    return out


# ==================================================================================================================
# GRADING
# ==================================================================================================================
def select_kept(ys, xs, length, extreme, keep_budget, dy, dx, rng):
    """The closed extreme stretches of one unit's interior seam (gaps <= GAP_KM absorbed) and a seeded set of contiguous
    stretches (breadth-first along the seam) totalling keep_budget that stays sharp. Returns (closed, kept)."""
    n = ys.size
    y0, x0 = int(ys.min()), int(xs.min())
    Hc, Wc = int(ys.max()) - y0 + 1, int(xs.max()) - x0 + 1
    seam = np.zeros((Hc, Wc), bool); seam[ys - y0, xs - x0] = True
    ext = np.zeros((Hc, Wc), bool); ext[ys[extreme] - y0, xs[extreme] - x0] = True
    rg = max(1, int(round(GAP_KM / min(dy, dx))))
    closed = (ndimage.binary_dilation(ext, np.ones((3, 3), bool), rg) & seam)[ys - y0, xs - x0]
    del seam, ext
    kept = np.zeros(n, bool)
    if keep_budget <= 0 or not closed.any():
        return closed, kept
    pos = {(int(y), int(x)): i for i, (y, x) in enumerate(zip(ys.tolist(), xs.tolist()))}
    lmax = max(3.0 * 0.5 * (dy + dx), 0.4 * keep_budget)
    used = 0.0
    for c0 in rng.permutation(np.nonzero(extreme)[0]):
        if used >= keep_budget - 1e-9:
            break
        if kept[c0]:
            continue
        target = min(keep_budget - used, lmax * float(rng.uniform(*KEEP_STRETCH)))
        q = deque([int(c0)]); seen = {int(c0)}; got = 0.0; taken = []
        while q and got < target:
            i = q.popleft(); taken.append(i); got += float(length[i])
            y, x = int(ys[i]), int(xs[i])
            for oy, ox in N8:
                j = pos.get((y + oy, x + ox))
                if j is not None and j not in seen and closed[j] and not kept[j]:
                    seen.add(j); q.append(j)
        kept[np.asarray(taken)] = True
        used += got
    return closed, kept


def smooth_on_seam(val, gy, gx, shape, sig_px):
    num = np.zeros(shape); den = np.zeros(shape)
    num[gy, gx] = val; den[gy, gx] = 1.0
    num = ndimage.gaussian_filter(num, sig_px); den = ndimage.gaussian_filter(den, sig_px)
    return num[gy, gx] / np.maximum(den[gy, gx], 1e-9)


def crop_noise(shape, dy, dx, slug, *keys):
    """Seeded noise in [0, 1] at FRONT_KM wavelengths (2 octaves each)."""
    step = 0.5 * (dy + dx)
    acc = np.zeros(shape); wt = 0.0
    for i, km in enumerate(FRONT_KM):
        f = NZ.value_noise(shape, max(2.0, km / step), slug, VERSION, *keys, i, octaves=2)
        f = (f - f.mean()) / max(float(f.std()), 1e-9)
        acc += (0.6 ** i) * f; wt += (0.6 ** i) ** 2
    return np.clip(0.5 + acc / np.sqrt(wt) / 4.0, 0.0, 1.0)


def _texture(zc, zone, dy, dx, land_c=None):
    """The texture: the residual about a +-TEX_KM median over the zone's box (a median keeps an edge, so a jump does not
    leak into the texture; valleys and hills up to ~2 x TEX_KM across ride on the new ramp). v2: over LAND only -- a water
    cell takes its nearest land cell's height for the median (v1's median counted the sea at 0 m: a coastal cell's
    texture became its whole height, and the ramp + texture put single cells 2-3 km up at the coast -- Kethara)."""
    sh = zc.shape
    kyx = (2 * max(1, int(round(TEX_KM / dy))) + 1, 2 * max(1, int(round(TEX_KM / dx))) + 1)
    yy_, xx_ = np.nonzero(zone)
    by0, by1 = max(0, yy_.min() - kyx[0]), min(sh[0], yy_.max() + kyx[0] + 1)
    bx0, bx1 = max(0, xx_.min() - kyx[1]), min(sh[1], xx_.max() + kyx[1] + 1)
    zb = zc[by0:by1, bx0:bx1]
    if land_c is not None:
        lb = land_c[by0:by1, bx0:bx1]
        if lb.any() and not lb.all():
            _, (iy_, ix_) = ndimage.distance_transform_edt(~lb, return_indices=True)
            zb = zb[iy_, ix_]
    med = zc.copy(); med[by0:by1, bx0:bx1] = ndimage.median_filter(zb, size=kyx, mode="nearest")
    return zc - med


@njit(cache=True)
def _d8_receivers_nb(zf, land, dy, dx):
    """v3: the steepest-descent D8 receiver (flat index, -1 none) of every land cell on a filled surface."""
    H, W = zf.shape
    rec = np.full(H * W, -1, np.int32)
    dd = np.sqrt(dy * dy + dx * dx)
    for y in range(H):
        for x in range(W):
            if not land[y, x]:
                continue
            z0 = zf[y, x]
            best = 0.0
            bi = -1
            for oy in range(-1, 2):
                yy = y + oy
                if yy < 0 or yy >= H:
                    continue
                for ox in range(-1, 2):
                    if oy == 0 and ox == 0:
                        continue
                    xx = x + ox
                    if xx < 0 or xx >= W:
                        continue
                    if oy != 0 and ox != 0:
                        dist = dd
                    elif oy != 0:
                        dist = dy
                    else:
                        dist = dx
                    sl = (z0 - zf[yy, xx]) / dist
                    if sl > best:
                        best = sl
                        bi = yy * W + xx
            rec[y * W + x] = bi
    return rec


@njit(cache=True)
def _accumulate_nb(rec, cell_km2):
    """v3: the drainage area (km2) of every cell from its receivers (a topological pass, O(N))."""
    N = rec.size
    indeg = np.zeros(N, np.int32)
    for i in range(N):
        r = rec[i]
        if r >= 0:
            indeg[r] += 1
    acc = np.full(N, cell_km2, np.float32)
    stack = np.empty(N, np.int32)
    top = 0
    for i in range(N):
        if indeg[i] == 0:
            stack[top] = i
            top += 1
    while top > 0:
        top -= 1
        i = stack[top]
        r = rec[i]
        if r >= 0:
            acc[r] += acc[i]
            indeg[r] -= 1
            if indeg[r] == 0:
                stack[top] = r
                top += 1
    return acc


def input_drainage(z_in, land, water, dy, dx):
    """v3: the INPUT's drainage over the whole sheet: the priority-flood fill from the water and the sheet border, the
    steepest-descent receivers and the drainage area (km2). Returns (acc (H, W) float32, rec flat int32)."""
    H, W = z_in.shape
    seeds = water.copy()
    seeds[0, :] = True; seeds[-1, :] = True; seeds[:, 0] = True; seeds[:, -1] = True
    zf = E5.fill_epsilon(np.asarray(z_in, np.float64), seeds, 1e-4, np.ones(8), False).reshape(H, W)
    rec = _d8_receivers_nb(zf, land & ~seeds, float(dy), float(dx))
    del zf
    acc = _accumulate_nb(rec, np.float32(dy * dx)).reshape(H, W)
    return acc, rec


def ramp_span(w0, room, foot_room, wmin):
    """v2: the ramp for a seam asking width w0 with room km of land straight out: the whole ramp narrows (a = TOP_FRAC x
    w stays a third of it -- no deeper cut into the feature) so that its outward reach ((1 - TOP_FRAC) + RAMP_FADE) x w x
    (1 + W_VAR) <= foot_room x room (never below wmin). Returns (w, a / w, capped). (Tested and rejected: keeping
    a = w0 / 3 and shrinking only the outward part -- where the room is short the seam then drops to the foot level and
    the feature's edge is cut ~0.97 D deep within w0 / 3: Kethara's fjord upland lost 2.2 km at a lake-facing seam.)"""
    fr = foot_room if foot_room > 0 else FOOT_ROOM
    wcap = np.maximum(fr * room / (((1.0 - TOP_FRAC) + RAMP_FADE) * (1.0 + W_VAR)), wmin)
    w = np.minimum(w0, wcap)
    capped = w < w0 - 1e-9
    return w, np.full(np.shape(w), TOP_FRAC), capped


def _base(zc, land_c, dy, dx, km):
    """v2: the neighbourhood base -- the median of the land over +-km (water cells take their nearest land cell's
    height), computed on ~1.5 km blocks and interpolated back."""
    sh = zc.shape
    zb = zc
    if land_c is not None and land_c.any() and not land_c.all():
        _, (iy_, ix_) = ndimage.distance_transform_edt(~land_c, return_indices=True)
        zb = zc[iy_, ix_]
    fy = max(1, int(round(1.5 / dy))); fx = max(1, int(round(1.5 / dx)))
    zs = zb[::fy, ::fx]
    k = (2 * max(1, int(round(km / (dy * fy)))) + 1, 2 * max(1, int(round(km / (dx * fx)))) + 1)
    ms = ndimage.median_filter(zs, size=k, mode="nearest")
    yy = np.clip(np.arange(sh[0]) / fy, 0, ms.shape[0] - 1); xx = np.clip(np.arange(sh[1]) / fx, 0, ms.shape[1] - 1)
    return ndimage.map_coordinates(ms, np.meshgrid(yy, xx, indexing="ij"), order=1, mode="nearest")


def ramp_place(w0, room, river, foot_room, shift_max, wmin):
    """v3: the ADAPTIVE RAMP POSITION of a seam asking width w0 with `room` km of land and `river` km to the first river
    (drainage >= RIVER_KM2, not flowing outward) straight out of it. The v2 placement (a = w/3 inside, 2w/3 outside) stands
    where its outward reach ((1 - a/w) + RAMP_FADE) x w x (1 + W_VAR) fits within FOOT_ROOM x min(room, river); else the
    ramp SHIFTS INWARD by the shortfall (its width, the grade, kept): a/w = 1 + RAMP_FADE - FOOT_ROOM x min / ((1 + W_VAR)
    w0), at most shift_max; where the water is still within reach at shift_max the ramp narrows too (v2's fallback: no new
    sea cliff). Returns (w, a/w, case 0 in place / 1 room / 2 river, narrowed)."""
    fr = foot_room if foot_room > 0 else FOOT_ROOM
    k = 1.0 + W_VAR
    L_room = fr * room / k
    L_riv = fr * river / k
    L = np.minimum(L_room, L_riv)
    need = 1.0 + RAMP_FADE - L / np.maximum(w0, 1e-9)
    a_frac = np.clip(need, TOP_FRAC, shift_max)
    case = np.where(need > TOP_FRAC + 1e-9, np.where(L_room <= L_riv, 1, 2), 0).astype(np.int8)
    reach = ((1.0 - a_frac) + RAMP_FADE) * w0
    narrowed = L_room < reach - 1e-9
    w = np.where(narrowed, np.maximum(L_room / ((1.0 - a_frac) + RAMP_FADE), wmin), w0)
    return w, a_frac, case, narrowed


def river_distance(ys, xs, ny, nx, chan, rec, dy, dx, smax):
    """v3: per seam cell, the distance (km) straight out along its normal to the first river cell (chan) whose flow (its
    D8 receiver on the filled input) does not point outward (cos < RIVER_COS); inf beyond smax."""
    H, W = chan.shape
    d = np.full(ys.size, np.inf)
    st = 0.5 * min(dy, dx)
    for s_ in np.arange(0.0, smax + 1e-9, st):
        live = ~np.isfinite(d)
        if not live.any():
            break
        i_ = np.nonzero(live)[0]
        py = np.clip(np.rint(ys[i_] + s_ * ny[i_] / dy), 0, H - 1).astype(np.int64)
        px = np.clip(np.rint(xs[i_] + s_ * nx[i_] / dx), 0, W - 1).astype(np.int64)
        c = chan[py, px]
        if not c.any():
            continue
        i_, py, px = i_[c], py[c], px[c]
        r = rec[py * W + px].astype(np.int64)
        fy = np.where(r >= 0, r // W - py, 0) * dy
        fx = np.where(r >= 0, r % W - px, 0) * dx
        cosf = (fy * ny[i_] + fx * nx[i_]) / np.maximum(np.hypot(fy, fx), 1e-9)
        ok = cosf < RIVER_COS
        d[i_[ok]] = s_
    return d


def smoothstep_inv(y):
    """t in [0, 1] with smoothstep(t) = y."""
    y = np.clip(y, 0.0, 1.0)
    return 0.5 - np.sin(np.arcsin(1.0 - 2.0 * y) / 3.0)


# ---- Builder C2 (R121-3 / ADQ-138 a): the plateau-core guard + (Worker B) the join-destripe helpers --------------
_MI_WIDTH_CACHE = {}
_MI_PLATEAU_CLASSES = (C_ISLPLAT, C_CANYON, C_RPLAT)   # the graded plateau classes guarded (lone stamps are frozen)
_MI_JD = {"on": False, "smooth_km": 6.0}               # --join-destripe state (read inside grade_cluster w/o a sig change)


def _mi_unit_width_km(U, u, dy, dx):
    """A plateau unit's local width in km: 2 x the 75th percentile of its inward distance transform (a padded crop)."""
    if u in _MI_WIDTH_CACHE:
        return _MI_WIDTH_CACHE[u]
    m = (U == u)
    ys, xs = np.where(m)
    if ys.size == 0:
        _MI_WIDTH_CACHE[u] = 0.0
        return 0.0
    y0, y1, x0, x1 = int(ys.min()), int(ys.max()) + 1, int(xs.min()), int(xs.max()) + 1
    sub = np.pad(m[y0:y1, x0:x1], 1)   # a False border so the EDT measures distance to the unit's own edge
    edt = ndimage.distance_transform_edt(sub, sampling=(dy, dx))
    w = 2.0 * float(np.percentile(edt[sub], 75))
    _MI_WIDTH_CACHE[u] = w
    return w


def _mi_join_destripe_noise(base, zc, dy, dx, smooth_km):
    """Worker B --join-destripe: turn the raster-seeded foot-line noise into a slope-FOLLOWING one. The crop's terrain
    gradient (of a low-passed z) gives a dominant orientation; the noise is smoothed MORE along that orientation than
    across it, so the foot line undulates along slope/drainage, not along the raster axes. Amplitude (std) is kept, so
    the foot stays as irregular -- only its ORIENTATION is decorrelated from the grid."""
    zl = ndimage.gaussian_filter(np.asarray(zc, np.float64), (max(1.0, smooth_km / dy), max(1.0, smooth_km / dx)), mode="nearest")
    gy, gx = np.gradient(zl, dy, dx)
    # the crop's dominant slope orientation (structure-tensor principal axis)
    Jyy = float(np.mean(gy * gy)); Jxx = float(np.mean(gx * gx)); Jxy = float(np.mean(gy * gx))
    theta = 0.5 * np.arctan2(2.0 * Jxy, (Jyy - Jxx + 1e-12))     # the along-slope axis angle (y,x convention)
    sa, sc = abs(np.sin(theta)), abs(np.cos(theta))
    sig_y = (1.0 + 2.5 * sa) * (smooth_km / dy)                  # elongate the smoothing along the slope axis
    sig_x = (1.0 + 2.5 * sc) * (smooth_km / dx)
    out = ndimage.gaussian_filter(np.asarray(base, np.float64), (max(0.5, sig_y), max(0.5, sig_x)), mode="nearest")
    s0 = float(np.std(base)); s1 = float(np.std(out))
    if s1 > 1e-9:
        out = out * (s0 / s1)                                   # restore the original amplitude (irregularity kept)
    return out.astype(base.dtype if hasattr(base, "dtype") else np.float64)
# -------------------------------------------------------------------------------------------------------------------


def grade_cluster(z, z_in, U, ucls, cc, land, frozen, ceil, S, inc, kmask_full, Dcell, Ucell, ya, yb, xa, xb, dy, dx, slug, ci, apron_frac=None,
                  ceil_out=None, Lift=None, margin=None, carry_km2=None, feature_side="base", foot_base=False, chan=None, valley_fill=True):
    """The joint interior grade of one cluster of graded seam cells (in place on z, Dcell, Ucell, ceil_out, Lift). Every
    cell takes the side and the (smoothed) ramp of its nearest graded seam: R(d) = foot + D (1 - smoothstep((d + w/3) / w)),
    d the signed distance from the seam (negative on the feature's own side): the ramp goes OUT onto the lower unit
    (v2: never a cut-back), the feature's own cells change only within w/3 (the blend fades out inside it); the texture
    (the median residual) carried. A raised cell above its field ceiling LIFTS its ceiling to its new height (ceil_out,
    Lift). A range front (apron_frac > 0 only) keeps its own cells and takes a concave apron on the foot side."""
    apron_frac = APRON_FRAC if apron_frac is None else apron_frac
    sh = (yb - ya, xb - xa)
    gy_, gx_ = S["ys"][inc] - ya, S["xs"][inc] - xa
    gm = np.ones(sh, bool); gm[gy_, gx_] = False
    dist, (iy, ix) = ndimage.distance_transform_edt(gm, sampling=(dy, dx), return_indices=True)
    lut = -np.ones(sh, np.int64); lut[gy_, gx_] = np.arange(inc.size)
    k = lut[iy, ix]
    del iy, ix, lut, gm
    un = S["unit"][inc][k]
    sgp = (W_SMOOTH_KM / dy, W_SMOOTH_KM / dx)      # the nearest seam switches between seams: the ramp parameters smoothed

    def field(v):
        return ndimage.gaussian_filter(v[k].astype(np.float64), sgp, mode="nearest")
    topn = field(S["top_s"][inc]); footn = field(S["foot_s"][inc]); wn = field(S["w_s"][inc]); r0n = field(S["z0_s"][inc])
    # v3: the shift varies between seams: a smoothed wider (a nearest-seam switch deep inside the feature would draw a line)
    an = ndimage.gaussian_filter(S["a_s"][inc][k].astype(np.float64), (A_FIELD_KM / dy, A_FIELD_KM / dx), mode="nearest")
    band0 = TOP_FRAC * field(S["w0_s"][inc])          # v3: the v2 band on the feature side (w/3 of the width the drop asks)
    vseam = field(S["valley"][inc].astype(np.float64)) > 0.5 if "valley" in S else np.zeros(sh, bool)
    r0n = np.minimum(r0n, z_in[S["ys"][inc][k], S["xs"][inc][k]].astype(np.float64))    # an apron never stands above its own range edge (no gutter)
    _jd = crop_noise(sh, dy, dx, slug, "front", int(ya), int(xa))
    if _MI_JD["on"]:                                   # Worker B --join-destripe: a slope-following foot line (not raster lobes)
        _jd = _mi_join_destripe_noise(_jd, z[ya:yb, xa:xb], dy, dx, _MI_JD["smooth_km"])
    wn = wn * (1.0 + W_VAR * _jd)   # an irregular foot line
    an = np.minimum(an * wn, 0.9 * wn)                                               # a as a fraction of w
    Dn = np.maximum(topn - footn, 0.0)
    Uc = U[ya:yb, xa:xb]; lc = land[ya:yb, xa:xb]; fz = frozen[ya:yb, xa:xb]; ccc = cc[ya:yb, xa:xb]
    high = Uc == un
    # the ramp acts along its seam's normal: a cell beside or behind its nearest graded seam (e.g. the same unit's
    # lowland across an embayment) is not on that escarpment -- weight by the angle between the cell's offset and the
    # normal (full within 45 deg, none beyond ~73 deg), smoothed (the nearest seam switches)
    vy = (np.arange(ya, yb, dtype=np.float64)[:, None] - S["ys"][inc][k]) * dy
    vx = (np.arange(xa, xb, dtype=np.float64)[None, :] - S["xs"][inc][k]) * dx
    proj = (vy * S["ny"][inc][k] + vx * S["nx"][inc][k]) / np.maximum(dist, 1e-6)
    cosang = np.where(high, -proj, proj)
    del vy, vx, proj
    angw = np.where(dist <= 2.0 * max(dy, dx), 1.0, smoothstep((cosang - ANG_COS[0]) / (ANG_COS[1] - ANG_COS[0])))
    angw = ndimage.gaussian_filter(angw, (ANG_SMOOTH_KM / dy, ANG_SMOOTH_KM / dx), mode="nearest")
    del cosang, k
    front_u = np.isin(ucls[un], FRONT_CLASSES)
    mg_ = margin[ya:yb, xa:xb] if margin is not None else np.zeros(sh, bool)
    # v2: the foot may be an R91 margin (the range's foothill band): a plateau's ramp raises it; range stamps stay untouched
    usable = lc & ~fz & (high | ~np.isin(ccc, FRONT_CLASSES) | mg_)
    d = np.where(high, -dist, dist)
    # the blend: 1 across the ramp; on the feature side it fades out INSIDE w/3 (nothing beyond a = w/3 changes), on the
    # foot side over RAMP_FADE x w beyond the foot
    fade = np.maximum(RAMP_FADE * wn, 1e-6)
    fin = np.maximum(np.minimum(RAMP_FADE * wn, 0.5 * an), 1e-6)
    beta = np.where(d < 0.0, 1.0 - smoothstep((-d - (an - fin)) / fin), np.where(d > wn - an, 1.0 - smoothstep((d - (wn - an)) / fade), 1.0))
    beta = np.where(front_u & high, 0.0, beta)
    beta = np.where(front_u & ~high, 1.0 - smoothstep((d - wn) / fade), beta)
    beta = beta * angw
    del angw
    km_ = kmask_full[ya:yb, xa:xb]
    if km_.any():
        dk = ndimage.distance_transform_edt(~km_, sampling=(dy, dx))
        beta = beta * smoothstep(dk / np.maximum(TAPER_W * wn, 1e-6))
        del dk
    zone = usable & (beta > 1e-4)
    row = dict(cluster=int(ci), bbox=[int(ya), int(xa), int(yb), int(xb)], graded_seam_cells=int(inc.size), changed_cells=0)
    if not zone.any():
        return row
    zc = z[ya:yb, xa:xb].astype(np.float64)
    tex = _texture(zc, zone, dy, dx, land_c=lc)
    R = footn + Dn * (1.0 - smoothstep((d + an) / wn))
    Ra = footn + apron_frac * np.maximum(r0n - footn, 0.0) * np.clip(1.0 - d / wn, 0.0, 1.0) ** 2     # the range-front apron (a foothill belt, not a burial)
    R = np.where(front_u, Ra, R)
    tgt = R + tex
    # a cell standing well above the feature's top (a peak, a lone's flank) is not the plateau surface: it keeps its height
    beta = np.where(high, beta * (1.0 - smoothstep((zc - topn) / (PEAK_GUARD * Dn + 50.0))), beta)
    zone &= beta > 1e-4
    cl = ceil_out[ya:yb, xa:xb].astype(np.float64)
    cap = np.maximum(np.where(np.isfinite(cl), cl, np.inf), zc)
    # v2: the feature's own edge is only LOWERED (its rim rounded; a valley cut into it keeps its floor), the foot side
    # only RAISED (to the ramp + its texture)
    valleys = [0, 0, 0]
    if feature_side == "base":
        # v2: a feature cell below the ramp rises only by its neighbourhood's deficit: min(R + tex, z + max(R - base, 0)),
        # base = the land median over +-BASE_KM -- a foot zone inside the feature (Pantal's contract line at the foot)
        # rises to the ramp, a valley cut into high ground (a fjord, a canyon on the plateau) keeps its depth below
        # its rims (v1 filled LP's fjords near a seam to the plateau top: +2.2 km)
        base = _base(zc, lc, dy, dx, BASE_KM)
        tgt_b = np.where(tgt > zc, np.minimum(tgt, zc + np.maximum(np.where(front_u, Ra, R) - base, 0.0)), tgt)
        del base
        # v3: THE VALLEY FILL -- a connected feature-side valley the full ramp would raise >= VALLEY_MIN_M above its
        # base-limited target takes the full ramp (v1's fill) when no river (drainage >= RIVER_KM2) runs in it or on its
        # rim; a valley with a river keeps the base limit (its river kept)
        if valley_fill and chan is not None:
            dv_ = high & (tgt > tgt_b + VALLEY_MIN_M) & (ucls[un] != C_FJORD) & lc & vseam & (d >= -band0)
            if dv_.any():
                lab_v, nv_ = ndimage.label(dv_, np.ones((3, 3), bool))
                chn_ = ndimage.binary_dilation(chan[ya:yb, xa:xb], np.ones((3, 3), bool))
                has_ = np.zeros(nv_ + 1, bool); has_[np.unique(lab_v[dv_ & chn_])] = True
                fill_ = (lab_v > 0) & ~has_[lab_v]
                valleys = [int((~has_[1:]).sum()), int(has_[1:].sum()), int(fill_.sum())]
                tgt_b = np.where(fill_, tgt, tgt_b)
                del lab_v, chn_, fill_
            del dv_
        # a FJORD UPLAND's own side is only lowered: its fjords are its character (R94, the Norway-calibrated carve);
        # the base median does not tell a fjord from a foot in its dissected edge (Kethara: a fjord floor at 66 m went
        # to 2,134 m)
        tgt_h = np.where(ucls[un] == C_FJORD, np.minimum(zc, tgt), tgt_b)
    elif feature_side == "lower":
        tgt_h = np.minimum(zc, tgt); tgt_b = None
    else:
        tgt_h = tgt; tgt_b = None
    # v2 (--foot-base): the foot side too rises by its +-BASE_KM base's deficit only (a lowland rises to the ramp, a valley
    # cut into the lower unit keeps its depth below its rims)
    if tgt_b is not None:
        # a FJORD-UPLAND foot cell rises by its base's deficit only (its fjords kept); other feet rise to the ramp
        tgt_f = tgt_b if foot_base else np.where(ccc == C_FJORD, tgt_b, tgt)
    else:
        tgt_f = tgt
    # v3: deeper than the v2 band (the zone the shift adds) the feature's side is only LOWERED -- the cut-back rounds the
    # edge, the valleys cut into it keep their floors (raising them there filled SI-2b's dome valleys by 1.6 km)
    gdeep = 1.0 - smoothstep((-d - band0) / np.maximum(0.5 * band0, 1e-6))      # blended over half a band (no arc at its edge)
    tgt_h = np.where(tgt_h > zc, zc + gdeep * (tgt_h - zc), tgt_h)
    del gdeep
    tgt = np.where(high, tgt_h, np.maximum(zc, tgt_f))
    del tgt_f
    del tgt_h, tgt_b
    znew = zc + beta * (tgt - zc)
    # v2: no new water-facing cliff: a raised cell stays within reach of its nearest water at WATER_GRADE_CAP
    # (z <= max(its height, the water's level + WATER_GRADE_CAP x the distance)) -- a ramp running sideways onto a coast
    # (the foot room reads the seam's own normal only) had raised Kethara's lake shore by 2 km
    if (~lc).any():
        dwk, (wy_, wx_) = ndimage.distance_transform_edt(lc, sampling=(dy, dx), return_indices=True)
        capw = np.maximum(z_in[ya:yb, xa:xb][wy_, wx_].astype(np.float64), 0.0) + dwk * 1000.0 * WATER_GRADE_CAP
        znew = np.where(znew > zc, np.minimum(znew, np.maximum(zc, capw)), znew)
        del dwk, wy_, wx_, capw
    # v2: the inherited drainage CARRIED through the raised foot: a path of the input's drainage that brings >= CARRY_KM2
    # from outside the raised ground (the plateau's valleys; a river along or into the foot) keeps its input floor, and the
    # raise beside it comes up over hw = clip(raise / CARRY_SLOPE, CARRY_HW_KM) (a valley through the apron, not a dam)
    rz = zone & (znew > zc + 1.0)
    carried = 0
    carry_km2 = CARRY_KM2 if carry_km2 is None else carry_km2
    if rz.any() and carry_km2 > 0:
        zic = np.ascontiguousarray(z_in[ya:yb, xa:xb], dtype=np.float64)
        sd_ = ~lc
        sd_[0, :] = True; sd_[-1, :] = True; sd_[:, 0] = True; sd_[:, -1] = True
        zfi = E5.fill_epsilon(zic, sd_, 1e-4, np.ones(8), False).reshape(sh)
        rec_ = d8_receivers(zfi, dy, dx).ravel()
        order_ = np.argsort(zfi.ravel(), kind="stable").astype(np.int32)
        acc_ = np.zeros(zic.size)
        E5.accumulate_area(order_, rec_, np.where(rz, 0.0, dy * dx).ravel(), acc_)
        axis = (acc_.reshape(sh) >= carry_km2) & lc
        del zic, zfi, rec_, order_, acc_, sd_
        if (axis & rz).any() or (axis & ~high).any():
            dax = ndimage.distance_transform_edt(~axis, sampling=(dy, dx))
            dz_ = znew - zc
            att = smoothstep(dax / np.clip(dz_ / CARRY_SLOPE, CARRY_HW_KM[0], CARRY_HW_KM[1]))
            carried = int((rz & (att < 0.99)).sum())
            znew = np.where(rz, zc + dz_ * att, znew)
            del dax, dz_, att
        del axis
    ch = zone & (np.abs(znew - zc) > 1e-3)
    # v2: a raised cell above its ceiling lifts the ceiling to its new height (the foot rises to the ramp; no cut-back)
    lifted = ch & (znew > cap + 1e-3)
    if lifted.any():
        co_ = ceil_out[ya:yb, xa:xb]; co_[lifted] = znew[lifted].astype(np.float32)
        lf_ = Lift[ya:yb, xa:xb]; lf_[lifted] = np.maximum(lf_[lifted], (znew - cap)[lifted].astype(np.float32))
    zs_ = z[ya:yb, xa:xb]; zs_[ch] = znew[ch].astype(np.float32)
    dc_ = Dcell[ya:yb, xa:xb]; dc_[ch] = np.fmax(dc_[ch], Dn[ch].astype(np.float32))
    uc_ = Ucell[ya:yb, xa:xb]; uc_[ch] = un[ch]
    row.update(changed_cells=int(ch.sum()), raised=int((ch & (znew > zc)).sum()), lowered=int((ch & (znew < zc)).sum()),
               feature_side_changed=int((ch & high).sum()), carried_drainage_cells=carried,
               valleys_filled=valleys[0], valleys_with_river_kept=valleys[1], valley_fill_cells=valleys[2], ceiling_lifted_cells=int(lifted.sum()),
               ceiling_lift_m_max=round(float((znew - cap)[lifted].max()), 1) if lifted.any() else 0.0,
               feature_side_depth_km_max=round(float(dist[ch & high].max()), 2) if (ch & high).any() else 0.0,
               change_m_min_max=[round(float((znew - zc)[ch].min()), 1), round(float((znew - zc)[ch].max()), 1)] if ch.any() else None)
    return row


def coast_normals(land, water, ys, xs, dy, dx):
    """Unit vectors (km space) from a coastal land cell toward the water around it."""
    H, W = land.shape
    rad = int(min(4, max(2, np.ceil(1.5 / min(dy, dx)))))
    vy = np.zeros(ys.size); vx = np.zeros(ys.size)
    for oy in range(-rad, rad + 1):
        for ox in range(-rad, rad + 1):
            r = np.hypot(oy * dy, ox * dx)
            if not (0 < r <= rad * max(dy, dx) + 1e-9):
                continue
            yy = np.clip(ys + oy, 0, H - 1); xx = np.clip(xs + ox, 0, W - 1)
            sg = np.where(water[yy, xx], 1.0, -1.0)
            vy += sg * oy * dy / r / r; vx += sg * ox * dx / r / r
    n = np.maximum(np.hypot(vy, vx), 1e-9)
    return vy / n, vx / n


def select_patches(ys, xs, length, budget, rng, dy, dx):
    """R106-4 (v2): seeded contiguous patches along one cliff totalling budget km, their forms alternating (a seeded first
    form) between CANYON -- the patch is the canyon's mouth, CANYON_W_KM wide along the cliff -- and GENTLE -- a stretch of
    U(0.3, 1) x max(3 cells, WATER_STRETCH_FRAC x the budget). Returns (selected, patch id per cell, patches)."""
    n = ys.size
    sel = np.zeros(n, bool); pid = -np.ones(n, np.int32); patches = []
    if budget <= 0 or n == 0:
        return sel, pid, patches
    pos = {(int(y), int(x)): i for i, (y, x) in enumerate(zip(ys.tolist(), xs.tolist()))}
    lmax = max(3.0 * 0.5 * (dy + dx), WATER_STRETCH_FRAC * budget)
    canyon = bool(rng.random() < 0.5)
    used = 0.0
    for c0 in rng.permutation(n):
        if used >= budget - 1e-9:
            break
        if sel[c0]:
            continue
        if canyon:
            wc = float(rng.uniform(*CANYON_W_KM)); target = max(wc, 0.5 * (dy + dx))
        else:
            wc = None; target = min(budget - used, lmax * float(rng.uniform(*WATER_STRETCH)))
        q = deque([int(c0)]); seen = {int(c0)}; got = 0.0; taken = []
        while q and got < target:
            i = q.popleft(); taken.append(i); got += float(length[i])
            y, x = int(ys[i]), int(xs[i])
            for oy, ox in N8:
                j = pos.get((y + oy, x + ox))
                if j is not None and j not in seen and not sel[j]:
                    seen.add(j); q.append(j)
        tk = np.asarray(taken)
        sel[tk] = True; pid[tk] = len(patches)
        patches.append(dict(form="canyon" if canyon else "gentle", cells=tk, centre=int(c0), length_km=round(got, 2),
                            width_km=round(wc, 2) if wc is not None else None))
        used += got; canyon = not canyon
    return sel, pid, patches


def water_cliffs(z_in, U, ucls, cc, land, water, cls, lake, frontmask, frozen, S, owner, ratio, cal, dy, dx, slug, seed, say, skip=None):
    """R106-4: the water-facing cliffs -- (1) the water-facing seams whose step is extreme (a feature edge dropping to
    a coastal strip and the water) and (2) the coastal cells (land beside the sea or a lake; fjord water and channels
    excluded) whose inland step to the water level is extreme -- joined into continuous cliffs (gaps <= GAP_KM closed),
    measured along their edge in physical km; a cliff of 50-250 km takes 5% graded, one of 250 km or more 10%
    (seeded contiguous stretches). Mountain stamps (range / lone) and fjord uplands are not cliffs here."""
    H, W = z_in.shape
    sea_lake = (cls == 0) | (cls == 2) | (lake > 0)
    zf = np.asarray(z_in, np.float32)
    Tp = np.array([cal["T_m"]["plateau_edge"][f"{R:g}"] for R in RADII_KM])
    # (1) the water-facing seams
    i1 = np.nonzero(owner & S["wet"] & ~S["trunkface"] & (S["ratio"] > 1.0) & ~np.isin(S["cls"], FRONT_CLASSES + (C_FJORD,)))[0]
    if skip is not None:                         # v5: authored cliff arcs (graded by the layout) are not R106-4's
        i1 = i1[~skip[S["ys"][i1], S["xs"][i1]]]
    # (2) the coasts
    coast = np.zeros((H, W), bool)
    coast[1:] |= sea_lake[:-1]; coast[:-1] |= sea_lake[1:]; coast[:, 1:] |= sea_lake[:, :-1]; coast[:, :-1] |= sea_lake[:, 1:]
    coast &= land & ~frozen & ~np.isin(cc, FRONT_CLASSES + (C_FJORD,))
    if skip is not None:
        coast &= ~skip
    cy_, cx_ = np.nonzero(coast)
    cny, cnx = coast_normals(land, water, cy_, cx_, dy, dx)
    # the water level beside each coastal cell: 0 at the sea, the lake's own surface at a lake
    wl = np.full(cy_.size, np.inf)
    for oy, ox in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        yy = np.clip(cy_ + oy, 0, H - 1); xx = np.clip(cx_ + ox, 0, W - 1)
        m_ = sea_lake[yy, xx]
        lv = np.where(cls[yy, xx] == 0, 0.0, zf[yy, xx])
        wl = np.where(m_, np.minimum(wl, lv), wl)
    wl = np.where(np.isfinite(wl), wl, 0.0)
    a_ = U[cy_, cx_]
    okn = np.hypot(cny, cnx) > 0.5            # a 1-cell spit with water all round has no coast normal: not a cliff
    ce = 0.5 / np.maximum(np.maximum(np.abs(cny) / dy, np.abs(cnx) / dx), 1.0 / max(dy, dx))
    cst = np.full((cy_.size, len(RADII_KM)), np.nan)
    for j, R in enumerate(RADII_KM):
        s_off, t_off = half_disc_offsets(R)
        sm = np.zeros(cy_.size); sn = np.zeros(cy_.size)
        for si, ti in zip(s_off, t_off):
            py = cy_ + ((ce - si) * cny - ti * cnx) / dy; px = cx_ + ((ce - si) * cnx + ti * cny) / dx
            zv = ndimage.map_coordinates(zf, [py, px], order=1, mode="nearest")
            iy = np.clip(np.rint(py).astype(np.int64), 0, H - 1); ix = np.clip(np.rint(px).astype(np.int64), 0, W - 1)
            ok = land[iy, ix] & ~(frontmask[iy, ix] & (U[iy, ix] != a_))
            sm += np.where(ok, zv, 0.0); sn += ok
        cst[:, j] = np.where(sn >= MIN_VALID * len(s_off), sm / np.maximum(sn, 1) - wl, np.nan)
    cext = (np.where(np.isfinite(cst), cst / Tp[None], 0.0).max(1) > 1.0) & okn
    i2 = np.nonzero(cext)[0]
    # the cliff cells: kind 1 (seam) and 2 (coast)
    ys_ = np.concatenate([S["ys"][i1], cy_[i2]]); xs_ = np.concatenate([S["xs"][i1], cx_[i2]])
    ny_ = np.concatenate([S["ny"][i1], cny[i2]]); nx_ = np.concatenate([S["nx"][i1], cnx[i2]])
    kind = np.concatenate([np.ones(i1.size, np.int8), np.full(i2.size, 2, np.int8)])
    unit = U[ys_, xs_]
    length = seam_length(ny_, nx_, dy, dx)
    top = np.full(ys_.size, np.nan); foot = np.full(ys_.size, np.nan)
    foot[:i1.size] = S["foot"][i1]; foot[i1.size:] = wl[i2]
    out = dict(cliffs=[], graded_idx=np.zeros(0, np.int64), ys=ys_, xs=xs_, ny=ny_, nx=nx_, kind=kind, unit=unit, length=length,
               top=top, foot=foot, graded=np.zeros(ys_.size, bool), patches=[], n_seam_cells=int(i1.size), n_coast_cells=int(i2.size),
               coast_cells_checked=int(cy_.size))
    if ys_.size == 0:
        return out
    # the plateau top behind each cliff cell: the inland land's p90 over the 1-30 km half-annulus
    sa, ta = annulus_offsets()
    e_ = 0.5 / np.maximum(np.abs(ny_) / dy, np.abs(nx_) / dx)
    vals = np.full((ys_.size, sa.size), np.nan)
    for k_, (si, ti) in enumerate(zip(sa, ta)):
        py = ys_ + ((e_ - si) * ny_ - ti * nx_) / dy; px = xs_ + ((e_ - si) * nx_ + ti * ny_) / dx
        zv = ndimage.map_coordinates(zf, [py, px], order=1, mode="nearest")
        iy = np.clip(np.rint(py).astype(np.int64), 0, H - 1); ix = np.clip(np.rint(px).astype(np.int64), 0, W - 1)
        ok = land[iy, ix] & ~(frontmask[iy, ix] & (U[iy, ix] != unit))
        vals[:, k_] = np.where(ok, zv, np.nan)
    with np.errstate(all="ignore"):
        top[:] = np.nanpercentile(vals, TOP_Q, axis=1)
    del vals
    foot[:] = np.where(np.isfinite(foot), foot, 0.0)
    # continuous cliffs: 8-connected after closing gaps <= GAP_KM (through the other coastal / water-facing cells)
    cand = coast.copy(); cand[S["ys"][owner & S["wet"]], S["xs"][owner & S["wet"]]] = True
    cm = np.zeros((H, W), bool); cm[ys_, xs_] = True
    rg = max(1, int(round(GAP_KM / min(dy, dx))))
    bb = (slice(max(0, ys_.min() - rg), min(H, ys_.max() + rg + 1)), slice(max(0, xs_.min() - rg), min(W, xs_.max() + rg + 1)))
    closed = np.zeros((H, W), bool)
    closed[bb] = (ndimage.binary_dilation(cm[bb], np.ones((3, 3), bool), rg) & cand[bb]) | cm[bb]
    lab, ncl = ndimage.label(closed, np.ones((3, 3), bool))
    cid = lab[ys_, xs_]
    del cm, cand, closed
    Lc = np.bincount(cid, weights=length, minlength=ncl + 1)
    stp = 0.5 * (dy + dx)
    gap_px = np.bincount(lab.ravel(), minlength=ncl + 1) - np.bincount(cid, minlength=ncl + 1)
    Lc = Lc + gap_px * stp          # the closed gaps count toward the continuous length (one mean cell step each)
    del lab
    for c_ in range(1, ncl + 1):
        L_ = float(Lc[c_])
        idx = np.nonzero(cid == c_)[0]
        if idx.size == 0:
            continue
        if L_ < WATER_MIN_KM:
            continue
        share = WATER_SHARE[0][1] if L_ < WATER_SHARE[1][0] else WATER_SHARE[1][1]
        rng = SS.rng(seed, slug, VERSION, "water_cliff", int(ys_[idx].min()), int(xs_[idx].min()), int(idx.size))
        sel, _, pats = select_patches(ys_[idx], xs_[idx], length[idx], share * L_, rng, dy, dx)
        out["graded"][idx[sel]] = True
        pids = []
        for pt in pats:
            pt["cells"] = idx[pt["cells"]]; pt["centre"] = int(idx[pt["centre"]]); pt["cliff"] = int(c_)
            pids.append(len(out["patches"])); out["patches"].append(pt)
        nst = len(pats)
        uu, uc = np.unique(unit[idx], return_counts=True)
        out["cliffs"].append(dict(cliff=int(c_), length_km=round(L_, 1), cells=int(idx.size), seam_cells=int((kind[idx] == 1).sum()), coast_cells=int((kind[idx] == 2).sum()),
                                  share_target=share, graded_km=round(float(length[idx][sel].sum()), 1), graded_share=round(float(length[idx][sel].sum()) / L_, 4),
                                  stretches=int(nst), patch_ids=pids, units=[int(v_) for v_ in uu[np.argsort(-uc)][:3]], classes=sorted({CLASS_NAME[int(ucls[v_])] for v_ in uu}),
                                  drop_m_p50=round(float(np.nanmedian(top[idx] - foot[idx])), 1), centre_yx=[int(np.median(ys_[idx])), int(np.median(xs_[idx]))],
                                  bbox=[int(ys_[idx].min()), int(xs_[idx].min()), int(ys_[idx].max()) + 1, int(xs_[idx].max()) + 1]))
    out["graded_idx"] = np.nonzero(out["graded"])[0]
    out["cid"] = cid
    out["n_cliffs_all"] = int(ncl); out["n_cliffs_ge_50km"] = len(out["cliffs"])
    out["cliff_km_under_50"] = round(float(Lc[1:][Lc[1:] < WATER_MIN_KM].sum()), 1)
    say(f"R106-4 water-facing cliffs: {int(i1.size)} seam + {int(i2.size)} coast cliff cells of {int(cy_.size)} coastal; {ncl} cliffs, {len(out['cliffs'])} >= {WATER_MIN_KM:g} km "
        f"({sum(c_['length_km'] for c_ in out['cliffs']):.0f} km), graded {sum(c_['graded_km'] for c_ in out['cliffs']):.0f} km")
    return out


def carve_canyon(z, land, frozen, cc, U, Dcell, Ucell, Floor, wf, p, Gn, dy, dx, rng):
    """R106-4 (v2): a canyon through the cliff -- a graded valley p['width_km'] wide at its mouth (the patch's centre cell),
    its axis straight inland (-n), its floor rising from the water (+ WATER_MARGIN_M on a coast; the coastal strip's level
    for a strip-facing seam) at the natural grade Gn to the plateau top (length D / Gn), narrowing to half its width at the
    head; the head dendritic: CANYON_BRANCHES seeded tributaries (from 55-85% of the length, 30-55 deg off the axis, 30-50%
    of its length, rising at 1.5 Gn, 0.6 x the width), each forking once with probability 0.5. The valley surface is
    V = floor + (z - floor) smoothstep(dist / half-width): the walls meet the plateau at the rim; land cells only lowered,
    frozen / mountain-stamp cells untouched. In place on z, Dcell, Ucell, Floor. Returns the patch row."""
    H, W = z.shape
    c = p["centre"]
    y0, x0 = float(wf["ys"][c]), float(wf["xs"][c])
    nyv = float(np.mean(wf["ny"][p["cells"]])); nxv = float(np.mean(wf["nx"][p["cells"]]))
    nn = np.hypot(nyv, nxv)
    if nn < 1e-6:
        nyv, nxv, nn = float(wf["ny"][c]), float(wf["nx"][c]), 1.0
    ay, ax = -nyv / nn, -nxv / nn                                   # inland
    foot = float(wf["foot"][c]) + (WATER_MARGIN_M if wf["kind"][c] == 2 else 0.0)
    D = max(float(wf["top"][c]) - foot, 1.0)
    Lc = float(np.clip(D / (Gn * 1000.0), 2.0, W_MAX_KM))
    hw0 = 0.5 * float(p["width_km"])
    ds = 0.4 * min(dy, dx)
    pts = []                                                        # (y km, x km, floor m, half-width km)

    def run(sy, sx, uy, ux, L, f0, grade, h0, taper=0.5):
        s = np.arange(0.0, L + 1e-9, ds)
        for s_ in s:
            pts.append((sy + s_ * uy, sx + s_ * ux, f0 + grade * 1000.0 * s_, h0 * (1.0 - taper * s_ / max(L, 1e-6))))
    Y0, X0 = y0 * dy, x0 * dx                                      # km frame
    run(Y0, X0, ay, ax, Lc, foot, Gn, hw0)
    nb = int(rng.integers(CANYON_BRANCHES[0], CANYON_BRANCHES[1] + 1)); forks = 0
    side = 1.0 if rng.random() < 0.5 else -1.0
    for j in range(nb):
        sj = Lc * float(rng.uniform(0.55, 0.85)); ang = np.radians(float(rng.uniform(30.0, 55.0))) * side; side = -side
        by, bx = Y0 + sj * ay, X0 + sj * ax
        uy, ux = ay * np.cos(ang) - ax * np.sin(ang), ay * np.sin(ang) + ax * np.cos(ang)
        lb = Lc * float(rng.uniform(0.3, 0.5)); f0 = foot + Gn * 1000.0 * sj; hb = 0.6 * hw0 * (1.0 - 0.5 * sj / Lc)
        run(by, bx, uy, ux, lb, f0, 1.5 * Gn, hb)
        if rng.random() < 0.5:
            forks += 1
            t0 = 0.6 * lb; a2 = np.radians(float(rng.uniform(25.0, 45.0))) * (1.0 if rng.random() < 0.5 else -1.0)
            vy, vx = uy * np.cos(a2) - ux * np.sin(a2), uy * np.sin(a2) + ux * np.cos(a2)
            run(by + t0 * uy, bx + t0 * ux, vy, vx, 0.5 * lb, f0 + 1.5 * Gn * 1000.0 * t0, 1.5 * Gn, 0.7 * hb * 0.7)
    P = np.asarray(pts)
    py = np.rint(P[:, 0] / dy).astype(np.int64); px = np.rint(P[:, 1] / dx).astype(np.int64)
    ok = (py >= 0) & (py < H) & (px >= 0) & (px < W)
    P, py, px = P[ok], py[ok], px[ok]
    row = dict(form="canyon", cliff=None, width_km=p["width_km"], mouth_yx=[int(y0), int(x0)], length_km=round(Lc, 1), branches=nb, forks=forks,
               drop_m=round(D, 1), changed_cells=0)
    if P.size == 0:
        return row
    pad = int(np.ceil((hw0 + 2.0) / min(dy, dx))) + 2
    ya, yb = max(0, py.min() - pad), min(H, py.max() + pad + 1); xa, xb = max(0, px.min() - pad), min(W, px.max() + pad + 1)
    sh = (yb - ya, xb - xa)
    fl = np.full(sh, np.inf); hw = np.zeros(sh)
    o = np.argsort(-P[:, 2])                                          # the lowest floor wins a cell
    fl[py[o] - ya, px[o] - xa] = P[o, 2]; hw[py[o] - ya, px[o] - xa] = P[o, 3]
    sk = np.isfinite(fl)
    dist, (iy, ix) = ndimage.distance_transform_edt(~sk, sampling=(dy, dx), return_indices=True)
    fln = fl[iy, ix]; hwn = np.maximum(hw[iy, ix], 0.5 * min(dy, dx))
    del iy, ix
    zc = z[ya:yb, xa:xb].astype(np.float64)
    u_ = wf["unit"][c]
    usable = land[ya:yb, xa:xb] & ~frozen[ya:yb, xa:xb] & ~(np.isin(cc[ya:yb, xa:xb], FRONT_CLASSES + (C_FJORD,)))
    V = fln + (zc - fln) * smoothstep(dist / hwn)
    ch = usable & (dist < hwn) & (zc > fln) & (V < zc - 1e-3)
    zs_ = z[ya:yb, xa:xb]; zs_[ch] = V[ch].astype(np.float32)
    dc_ = Dcell[ya:yb, xa:xb]; dc_[ch] = np.fmax(dc_[ch], np.float32(D))
    uc_ = Ucell[ya:yb, xa:xb]; uc_[ch] = u_
    fo_ = Floor[ya:yb, xa:xb]; fo_[ch] = np.fmax(fo_[ch], fln[ch].astype(np.float32))      # the carving never goes below the canyon floor
    row.update(changed_cells=int(ch.sum()), lowered_m_max=round(float((zc - V)[ch].max()), 1) if ch.any() else 0.0,
               bbox=[int(ya), int(xa), int(yb), int(xb)])
    return row


def grade_water(z, z_in, U, ucls, cc, land, frozen, ceil, wf, Dcell, Ucell, Floor, Gc, cal, wmin, dy, dx, slug, seed=SEED):
    """R106-4 (v2): the water-facing patches. GENTLE: a cut-back grade on the land side at the natural grade: R = foot +
    D smoothstep(d / w), w = D / G_nat (the Colorado Plateau escarpments' median 10-90% grade; v1 used max(D / G, k_T D),
    ~2.5x wider), the land lowered to it (its valleys below the ramp kept), tapered over WATER_TAPER x w toward the sharp
    rest of the cliff, straight inland of its stretch, peaks kept. CANYON: carve_canyon. A coast keeps WATER_MARGIN_M above
    its water; a strip-facing seam grades its own side only."""
    H, W = z.shape
    Gn = float(cal["G_natural_10_90"])
    ys_, xs_ = wf["ys"], wf["xs"]
    D_all = np.maximum(np.nan_to_num(wf["top"] - wf["foot"]), 0.0)
    w_all = np.clip(D_all / Gn / 1000.0, wmin, W_MAX_KM)
    wf["w"] = w_all
    rows = []
    gentle = np.zeros(ys_.size, bool)
    for p in wf["patches"]:
        if p["form"] == "gentle":
            gentle[p["cells"]] = True
    gi = np.nonzero(gentle)[0]
    ung = np.nonzero(~wf["graded"])[0]
    if gi.size:
        q_ = 4
        gq = np.zeros(((H + q_ - 1) // q_, (W + q_ - 1) // q_), bool); gq[ys_[gi] // q_, xs_[gi] // q_] = True
        reach = 1.2 * float(w_all[gi].max())
        labq, _ = ndimage.label(ndimage.distance_transform_edt(~gq, sampling=(dy * q_, dx * q_)) <= reach, np.ones((3, 3), bool))
        clq = labq[ys_[gi] // q_, xs_[gi] // q_]
        for ci, slq in enumerate(ndimage.find_objects(labq), 1):
            if slq is None:
                continue
            inc = gi[clq == ci]
            if inc.size == 0:
                continue
            ya, yb = max(0, slq[0].start * q_), min(H, slq[0].stop * q_); xa, xb = max(0, slq[1].start * q_), min(W, slq[1].stop * q_)
            sh = (yb - ya, xb - xa)
            gm = np.ones(sh, bool); gm[ys_[inc] - ya, xs_[inc] - xa] = False
            dist, (iy, ix) = ndimage.distance_transform_edt(gm, sampling=(dy, dx), return_indices=True)
            lut = -np.ones(sh, np.int64); lut[ys_[inc] - ya, xs_[inc] - xa] = np.arange(inc.size)
            k = inc[lut[iy, ix]]
            del iy, ix, lut, gm
            wn = w_all[k]; Dn = D_all[k]; footn = wf["foot"][k] + np.where(wf["kind"][k] == 2, WATER_MARGIN_M, 0.0)
            un = wf["unit"][k]
            Uc = U[ya:yb, xa:xb]; lc = land[ya:yb, xa:xb]; fz = frozen[ya:yb, xa:xb]; ccc = cc[ya:yb, xa:xb]
            side = np.where(wf["kind"][k] == 1, Uc == un, True)
            usable = lc & ~fz & ~np.isin(ccc, FRONT_CLASSES + (C_FJORD,)) & side
            uo = ung[(ys_[ung] >= ya) & (ys_[ung] < yb) & (xs_[ung] >= xa) & (xs_[ung] < xb)]
            if uo.size:
                um = np.ones(sh, bool); um[ys_[uo] - ya, xs_[uo] - xa] = False
                alpha = smoothstep(ndimage.distance_transform_edt(um, sampling=(dy, dx)) / np.maximum(WATER_TAPER * wn, 1e-6))
                del um
            else:
                alpha = np.ones(sh)
            vy = (np.arange(ya, yb, dtype=np.float64)[:, None] - ys_[k]) * dy
            vx = (np.arange(xa, xb, dtype=np.float64)[None, :] - xs_[k]) * dx
            cosang = -(vy * wf["ny"][k] + vx * wf["nx"][k]) / np.maximum(dist, 1e-6)
            angw = np.where(dist <= 2.0 * max(dy, dx), 1.0, smoothstep((cosang - ANG_COS[0]) / (ANG_COS[1] - ANG_COS[0])))
            alpha = alpha * ndimage.gaussian_filter(angw, (ANG_SMOOTH_KM / dy, ANG_SMOOTH_KM / dx), mode="nearest")
            del vy, vx, cosang, angw
            zc = z[ya:yb, xa:xb].astype(np.float64)
            topn_ = footn + Dn
            alpha = alpha * (1.0 - smoothstep((zc - topn_) / (PEAK_GUARD * Dn + 50.0)))
            alpha = alpha * (1.0 - smoothstep((dist - (1.0 - RAMP_FADE) * wn) / np.maximum(RAMP_FADE * wn, 1e-6)))
            zone = usable & (dist <= wn) & (alpha > 1e-4)
            R = footn + Dn * smoothstep(dist / np.maximum(wn, 1e-6))
            znew = zc - alpha * np.maximum(zc - R, 0.0)
            ch = zone & (np.abs(znew - zc) > 1e-3)
            zs_ = z[ya:yb, xa:xb]; zs_[ch] = znew[ch].astype(np.float32)
            dc_ = Dcell[ya:yb, xa:xb]; dc_[ch] = np.fmax(dc_[ch], Dn[ch].astype(np.float32))
            uc_ = Ucell[ya:yb, xa:xb]; uc_[ch] = un[ch]
            fo_ = Floor[ya:yb, xa:xb]; fo_[ch] = np.fmax(fo_[ch], footn[ch].astype(np.float32))
            rows.append(dict(form="gentle", cluster=int(ci), bbox=[int(ya), int(xa), int(yb), int(xb)], graded_cliff_cells=int(inc.size), changed_cells=int(ch.sum()),
                             w_km_p10_p50_p90=[round(float(np.percentile(w_all[inc], q)), 1) for q in (10, 50, 90)],
                             lowered_m_max=round(float((zc - znew)[ch].max()), 1) if ch.any() else 0.0))
            del dist, k, wn, Dn, footn, un, alpha, zone, zc, R, znew, ch
    for p in wf["patches"]:
        if p["form"] != "canyon":
            continue
        rng = SS.rng(seed, slug, VERSION, "canyon", int(wf["ys"][p["centre"]]), int(wf["xs"][p["centre"]]))
        r_ = carve_canyon(z, land, frozen, cc, U, Dcell, Ucell, Floor, wf, p, Gn, dy, dx, rng)
        r_["cliff"] = p.get("cliff")
        p["canyon"] = {k_: r_[k_] for k_ in ("length_km", "branches", "forks", "drop_m", "changed_cells")}
        rows.append(r_)
    for p in wf["patches"]:
        if p["form"] == "gentle":
            p["w_km"] = round(float(np.median(w_all[p["cells"]])), 1)
    return rows


def d8_receivers(zf, dy, dx):
    """Steepest-descent receiver (flat index) of every cell on a filled surface; -1 where none is lower."""
    H, W = zf.shape
    best = np.zeros((H, W)); rec = -np.ones((H, W), np.int64)
    idx = np.arange(H * W, dtype=np.int64).reshape(H, W)
    zp = np.pad(zf, 1, constant_values=np.inf)
    ip = np.pad(idx, 1, constant_values=-1)
    for oy, ox in N8:
        nb = zp[1 + oy:1 + oy + H, 1 + ox:1 + ox + W]
        s = (zf - nb) / np.hypot(oy * dy, ox * dx)
        b = s > best
        best = np.where(b, s, best); rec = np.where(b, ip[1 + oy:1 + oy + H, 1 + ox:1 + ox + W], rec)
    return rec


def _new_basins(zi, zo, seeds):
    dep_in = (E5.fill_epsilon(zi.astype(np.float64), seeds, 1e-4, np.ones(8), False).reshape(zi.shape) - zi) > FILL_DEPTH
    zfo = E5.fill_epsilon(zo.astype(np.float64), seeds, 1e-4, np.ones(8), False).reshape(zo.shape)
    dep_out = (zfo - zo) > FILL_DEPTH
    lab, n = ndimage.label(dep_out, np.ones((3, 3), bool))
    new = []
    if n:
        had = np.zeros(n + 1, bool); had[np.unique(lab[dep_out & dep_in])] = True
        new = [j for j in range(1, n + 1) if not had[j]]
    return lab, new, zfo, dep_in


def input_descent_level(level, input_next, preserve=False):
    requested = level - 0.01
    return max(requested, input_next) if preserve and input_next < level else requested



def restore_raised_spills(zi, zo, seeds, frozen, dy, dx, pass_no):
    """Apply the existing input-support restoration to operation-raised spills."""
    filled_in=E5.fill_epsilon(zi.astype(np.float64),seeds,1e-4,np.ones(8),False).reshape(zi.shape)
    filled_out=E5.fill_epsilon(zo.astype(np.float64),seeds,1e-4,np.ones(8),False).reshape(zi.shape)
    old_basin=(filled_in-zi)>FILL_DEPTH
    raised=old_basin & ((filled_out-filled_in)>FILL_DEPTH) & (((filled_out-zo)-(filled_in-zi))>FILL_DEPTH)
    report=dict(raised_spill_cells=int(raised.sum()),restored_cells=0)
    if not raised.any():return zo,report
    labels,_=ndimage.label((filled_out-zo)>FILL_DEPTH,np.ones((3,3),bool))
    ids=np.unique(labels[raised]);ids=ids[ids>0]
    support=np.isin(labels,ids).ravel()
    receivers=d8_receivers(filled_in,dy,dx).ravel();frontier=np.flatnonzero(support)
    for _ in range(20000):
        frontier=frontier[~seeds.ravel()[frontier]]
        nxt=receivers[frontier];nxt=np.unique(nxt[nxt>=0]);frontier=nxt[~support[nxt]]
        if not frontier.size:break
        support[frontier]=True
    else:raise ValueError('Existing spill support failed to terminate')
    distance=ndimage.distance_transform_edt(~support.reshape(zo.shape),sampling=(dy,dx))
    radius=RESTORE_RING*pass_no*max(dy,dx)
    weight=smoothstep(np.clip((distance-radius)/radius,0.,1.))
    allowed=(distance<2*radius)&(zo!=zi)&~frozen
    result=zo.copy();result[allowed]=(zi+(zo-zi)*weight)[allowed].astype(zo.dtype)
    report.update(restored_cells=int(np.count_nonzero(result!=zo)),support_cells=int(support.sum()))
    return result,report

def repair_drainage(z, z_in, changed, water, frozen, ceil, dy, dx, pass_no=1, fill_first=False, fill_lift=False, minimum=None, input_descent=False, preserve_spill=False):
    """In place on z. Per zone (the changed cells + 12 cells): the new closed basins (none overlapping an input basin) are
    breached from their lowest cell along the INPUT's steepest descent (on its filled surface) by lowering graded cells
    to max(input, a descending level) -- v2: then widened into a valley (the graded cells beside the path brought down
    toward it over hw = clip(depth / BREACH_SLOPE, BREACH_HW_KM), never below input); a basin that cannot be breached so
    is filled to its spill level (its non-frozen cells). Returns per-zone rows."""
    H, W = z.shape
    rows = []
    zl, _ = ndimage.label(ndimage.maximum_filter(changed, size=2 * ZONE_MERGE + 1), np.ones((3, 3), bool))
    for i, sl in enumerate(ndimage.find_objects(zl), 1):
        if sl is None:
            continue
        ya, yb, xa, xb = max(0, sl[0].start - ZONE_MARGIN), min(H, sl[0].stop + ZONE_MARGIN), max(0, sl[1].start - ZONE_MARGIN), min(W, sl[1].stop + ZONE_MARGIN)
        seeds = water[ya:yb, xa:xb].copy(); seeds[0, :] = seeds[-1, :] = seeds[:, 0] = seeds[:, -1] = True
        zi = np.ascontiguousarray(z_in[ya:yb, xa:xb]); zo = z[ya:yb, xa:xb].copy()     # written back below
        chg = changed[ya:yb, xa:xb]; fz = frozen[ya:yb, xa:xb]
        spill_report={}
        if preserve_spill:
            zo,spill_report=restore_raised_spills(zi,zo,seeds,fz,dy,dx,pass_no)
            z[ya:yb,xa:xb]=zo
        lab, new, zfo, dep_in = _new_basins(zi, zo, seeds)
        row = dict(zone=i, new_basins=len(new), breached=0, filled_basins=0, lowered_px=0, widened_px=0, filled_px=0, restored_basins=0, restored_px=0)
        row.update(spill_report)
        if new:
            zfi = E5.fill_epsilon(zi.astype(np.float64), seeds, 1e-4, np.ones(8), False).reshape(zi.shape)
            rec = d8_receivers(zi if input_descent else zfi, dy, dx).ravel()
            Wc = xb - xa
            zof = zo.reshape(-1); zif = zi.reshape(-1); chf = chg.reshape(-1); fzf = fz.reshape(-1)
            depf = (zfo - zo).reshape(-1) > FILL_DEPTH
            path_px = []
            for j in ([] if fill_first else new):
                cells = np.flatnonzero(lab.ravel() == j)
                cur = int(cells[np.argmin(zof[cells])])
                lev = float(zof[cur]); start = lev
                ok = False; touched = []
                for _ in range(20000):
                    nxt = int(rec[cur])
                    if nxt < 0:
                        ok = bool(seeds.ravel()[cur]) if input_descent else True
                        break
                    lev = input_descent_level(lev, float(zif[nxt]), input_descent)
                    if zof[nxt] > lev:
                        if chf[nxt] and not fzf[nxt] and zif[nxt] <= lev:
                            touched.append((nxt, float(zof[nxt]))); zof[nxt] = np.float32(lev)
                        else:
                            break
                    else:
                        lev = float(zof[nxt])
                    if not depf[nxt] and zof[nxt] < start:
                        ok = True; break
                    cur = nxt
                if ok:
                    row["breached"] += 1; row["lowered_px"] += len(touched)
                    path_px.extend(c_ for c_, _ in touched)
                else:
                    for c_, v_ in touched:       # undo a failed breach
                        zof[c_] = np.float32(v_)
            # v2: a breach is a VALLEY, not a 1-cell slot: the graded cells beside a lowered path come down toward it over
            # hw = clip(depth / BREACH_SLOPE, BREACH_HW_KM) (never below their input, never raised)
            if path_px and BREACH_SLOPE > 0:
                mk = np.zeros(zo.size, bool); mk[np.asarray(path_px, np.int64)] = True; mk = mk.reshape(zo.shape)
                dpk, (iy_, ix_) = ndimage.distance_transform_edt(~mk, sampling=(dy, dx), return_indices=True)
                levn = zo[iy_, ix_].astype(np.float64)
                dep = zo.astype(np.float64) - levn
                hw_ = np.clip(dep / BREACH_SLOPE, BREACH_HW_KM[0], BREACH_HW_KM[1])
                wid = chg & ~fz & ~mk & (dep > 0) & (dpk < hw_)
                if wid.any():
                    znw = np.minimum(zo, np.maximum(levn + dep * smoothstep(dpk / hw_), zi)).astype(np.float32)
                    row["widened_px"] = int((wid & (znw < zo)).sum())
                    zo[wid] = znw[wid]
                del dpk, iy_, ix_, levn, dep, hw_, wid, mk
            lab2, new2, zfo2, _ = _new_basins(zi, zo, seeds)
            cap_ = np.maximum(np.where(np.isfinite(ceil[ya:yb, xa:xb]), ceil[ya:yb, xa:xb], np.inf), zi)
            if fill_lift:        # v2 option: a graded cell's ceiling lifts to its fill level too (the fill completes the ramp)
                cap_ = np.where(chg, np.inf, cap_)
            for j in new2:
                m = (lab2 == j) & ~fz
                zo[m] = np.minimum(zfo2, cap_)[m].astype(np.float32)
                row["filled_basins"] += 1; row["filled_px"] += int(m.sum())
            # what neither a breach nor the capped fill removes (a dimple under a varying ceiling; a frozen stamp's hollow
            # whose outlet a graded cell now blocks): the graded cells around it go back to their input (which drained),
            # the ring growing with the pass
            lab3, new3, _, _ = _new_basins(zi, zo, seeds)
            if new3:
                # v2: a ROUND ring (v1's 3x3 dilation left square blocks of input in the ramp), its outer half blended
                restore_seed = np.isin(lab3, new3)
                if input_descent:
                    # A bounded round ring can omit the very exit it must retain.
                    # Follow the input's existing receiver graph to the established
                    # seed boundary, then apply the SAME restoration/blend around
                    # that connected support. Only changed unheld cells are touched.
                    support = restore_seed.ravel().copy()
                    frontier = np.flatnonzero(support)
                    support_rec = d8_receivers(zfi, dy, dx).ravel()
                    for _ in range(20000):
                        frontier = frontier[~seeds.ravel()[frontier]]
                        nxt = support_rec[frontier]
                        nxt = np.unique(nxt[nxt >= 0])
                        frontier = nxt[~support[nxt]]
                        if not frontier.size: break
                        support[frontier] = True
                    else: raise ValueError("Input restoration support did not terminate")
                    restore_seed = support.reshape(zo.shape)
                    row["input_support_cells"] = int(support.sum())
                d3 = ndimage.distance_transform_edt(~restore_seed, sampling=(dy, dx))
                r3 = RESTORE_RING * pass_no * max(dy, dx)
                gw = np.clip((d3 - r3) / r3, 0.0, 1.0)
                m3 = (d3 < 2.0 * r3) & (zo != zi) & ~fz
                zo[m3] = (zi + (zo - zi) * smoothstep(gw))[m3].astype(np.float32)
                row["restored_basins"] = len(new3); row["restored_px"] = int(m3.sum())
                del d3, gw
            if minimum is not None: zo = np.maximum(zo, minimum[ya:yb, xa:xb]).astype(zo.dtype)
            z[ya:yb, xa:xb] = zo
        rows.append(row)
    return rows


# ==================================================================================================================
# PLATES
# ==================================================================================================================
def hillshade(z, dy, dx, water=None, zmax=None):
    gy, gx = np.gradient(z.astype(np.float64), dy * 1000.0, dx * 1000.0)
    az, alt = np.radians(315.0), np.radians(45.0)
    slope = np.arctan(np.hypot(gx, gy)); aspect = np.arctan2(-gx, gy)
    hs = np.clip(np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect), 0, 1)
    zmax = zmax or max(float(np.nanpercentile(z, 99.5)), 500.0)
    t = np.clip(z / zmax, 0, 1)
    rgb = np.stack([0.32 + 0.62 * t, 0.52 + 0.36 * t, 0.30 + 0.42 * t], -1) * (0.3 + 0.7 * hs[..., None])
    if water is not None:
        rgb[water] = (0.55, 0.70, 0.86)
    return (np.clip(rgb, 0, 1) * 255).astype(np.uint8)


def make_plates(out, slug, z_in, z, S, interior, ext_after, water, dy, dx, crops, cal, rep, wf):
    H, W = z.shape
    files = []
    q = max(1, int(np.ceil(max(H, W) / 1800)))
    zq_in = z_in[::q, ::q].astype(np.float64); zq = z[::q, ::q].astype(np.float64); wq = water[::q, ::q]
    zmax = max(float(np.percentile(z_in[~water], 99.5)), 500.0) if (~water).any() else 1000.0
    a_ = hillshade(zq_in, dy * q, dx * q, wq, zmax); b_ = hillshade(zq, dy * q, dx * q, wq, zmax)
    chg = ndimage.maximum_filter((z != z_in).astype(np.uint8), q)[::q, ::q] > 0 if q > 1 else (z != z_in)
    b_[chg] = (0.65 * b_[chg] + 0.35 * np.array([60, 90, 255])).astype(np.uint8)

    def mark(img, m, col):
        yy, xx = S["ys"][m] // q, S["xs"][m] // q
        img[np.clip(yy, 0, img.shape[0] - 1), np.clip(xx, 0, img.shape[1] - 1)] = col
    mark(a_, S["extreme"], (230, 20, 20))
    mark(b_, ext_after & ~S["kept"], (230, 20, 20)); mark(b_, S["kept"], (255, 215, 0))
    if wf["ys"].size:   # R106-4: the water-facing cliffs >= 50 km (magenta) and their graded stretches (cyan)
        cl50 = np.isin(wf.get("cid", np.zeros(0, int)), [c_["cliff"] for c_ in wf["cliffs"]]) if wf["cliffs"] else np.zeros(wf["ys"].size, bool)
        for img_ in (a_, b_):
            m_ = cl50 & ~wf["graded"]
            img_[np.clip(wf["ys"][m_] // q, 0, img_.shape[0] - 1), np.clip(wf["xs"][m_] // q, 0, img_.shape[1] - 1)] = (200, 0, 200)
        b_[np.clip(wf["ys"][wf["graded"]] // q, 0, b_.shape[0] - 1), np.clip(wf["xs"][wf["graded"]] // q, 0, b_.shape[1] - 1)] = (0, 230, 230)
    h_, w_ = a_.shape[:2]
    cv = Image.new("RGB", (2 * w_ + 12, h_ + 40), (245, 245, 245))
    cv.paste(Image.fromarray(a_), (0, 40)); cv.paste(Image.fromarray(b_), (w_ + 12, 40))
    sh = rep["sheet"]; tp = cal["T_m"]["plateau_edge"]; tf = cal["T_m"]["mountain_front"]
    d = ImageDraw.Draw(cv)
    d.text((4, 2), f"{slug} seam grade v3 (R106-2, R106-4; adaptive ramps: outward, shifted in for water / rivers): BEFORE (Stage D) | AFTER.  red = extreme interior seam (step over Earth p90 at 2/5/10 km: plateau {tp['2']}/{tp['5']}/{tp['10']} m, "
                   f"range fronts {tf['2']}/{tf['5']}/{tf['10']} m), yellow = kept sharp, blue tint = graded cells; 1/{q} of native cells", fill=(0, 0, 0))
    d.text((4, 18), f"interior seam {sh['interior_seam_km']} km; extreme share {sh['extreme_share_before']} -> {sh['extreme_share_after']} (kept sharp {sh['kept_sharp_share']}); "
                    f"cells changed {sh['cells_changed']}; G = {cal['G']}", fill=(0, 0, 0))
    fp = out / f"{slug}_seam_grade_plate.png"; cv.save(fp); files.append(fp.name)
    if not crops:
        return files
    zr, rdy, rdx = _etopo("colorado_plateau")
    for spec in crops:
        nm, y0, x0, hh, ww = spec.split(":")
        y0, x0, hh, ww = int(y0), int(x0), int(hh), int(ww)
        y1, x1 = min(H, y0 + hh), min(W, x0 + ww)
        zi = z_in[y0:y1, x0:x1].astype(np.float64); zo = z[y0:y1, x0:x1].astype(np.float64); wc = water[y0:y1, x0:x1]
        zmx = max(float(np.percentile(zi[~wc], 99.5)) if (~wc).any() else 500.0, 300.0)
        pa = hillshade(zi, dy, dx, wc, zmx); pb = hillshade(zo, dy, dx, wc, zmx)
        m = (S["ys"] >= y0) & (S["ys"] < y1) & (S["xs"] >= x0) & (S["xs"] < x1)
        for img, mm, col in ((pa, m & S["extreme"], (230, 20, 20)), (pb, m & ext_after & ~S["kept"], (230, 20, 20)), (pb, m & S["kept"], (255, 215, 0))):
            img[S["ys"][mm] - y0, S["xs"][mm] - x0] = col
        if wf["ys"].size:
            mw_ = (wf["ys"] >= y0) & (wf["ys"] < y1) & (wf["xs"] >= x0) & (wf["xs"] < x1)
            c50 = np.isin(wf.get("cid", np.zeros(wf["ys"].size, int)), [c_["cliff"] for c_ in wf["cliffs"]])
            for img in (pa, pb):
                mm = mw_ & c50 & ~wf["graded"]
                img[wf["ys"][mm] - y0, wf["xs"][mm] - x0] = (200, 0, 200)
            mm = mw_ & wf["graded"]
            pb[wf["ys"][mm] - y0, wf["xs"][mm] - x0] = (0, 230, 230)
        kmh, kmw = (y1 - y0) * dy, (x1 - x0) * dx
        # the reference: the ETOPO Colorado Plateau window at the same km extent (centred ~37.0 N 111.9 W: the Vermilion /
        # Paria / Echo cliffs of the Grand Staircase), clipped to the window, resampled to the crop's cells
        cyr, cxr = int(0.48 * zr.shape[0]), int(0.22 * zr.shape[1])
        hr, wr = min(zr.shape[0], int(kmh / rdy)), min(zr.shape[1], int(kmw / rdx))
        ry0, rx0 = int(np.clip(cyr - hr // 2, 0, zr.shape[0] - hr)), int(np.clip(cxr - wr // 2, 0, zr.shape[1] - wr))
        zc_ = zr[ry0:ry0 + hr, rx0:rx0 + wr]
        Yq, Xq = np.meshgrid(np.linspace(0, hr - 1, y1 - y0), np.linspace(0, wr - 1, x1 - x0), indexing="ij")
        zrc = ndimage.map_coordinates(zc_, [Yq, Xq], order=1)
        pc = hillshade(zrc - np.percentile(zrc, 1), dy, dx, None, max(float(np.ptp(zrc)), 300.0))
        ref_km = f"{hr * rdy:.0f} x {wr * rdx:.0f} km"
        # the profiles: across the graded interior seams, else across the graded water-facing stretches (R106-4), else the extremes
        src = S
        prof_idx = np.nonzero(m & S["graded"])[0]
        if "patch" in nm:
            prof_idx = prof_idx[:0]          # a water-facing patch panel: its profiles run through the patch
        if prof_idx.size == 0 and wf["ys"].size:
            mw = wf["graded"] & (wf["ys"] >= y0) & (wf["ys"] < y1) & (wf["xs"] >= x0) & (wf["xs"] < x1)
            if mw.any():
                prof_idx = np.nonzero(mw)[0]; src = wf
        if prof_idx.size == 0:
            prof_idx = np.nonzero(m & S["extreme"])[0]
        prof = []
        if prof_idx.size:
            pick = prof_idx[np.linspace(0, prof_idx.size - 1, min(3, prof_idx.size)).astype(int)]
            for j in pick:
                ss = np.linspace(-40.0, 40.0, 321)
                py = src["ys"][j] + ss * src["ny"][j] / dy; px = src["xs"][j] + ss * src["nx"][j] / dx
                prof.append((ss, ndimage.map_coordinates(z_in.astype(np.float64), [py, px], order=1, mode="nearest"),
                             ndimage.map_coordinates(z.astype(np.float64), [py, px], order=1, mode="nearest"), (py, px)))
        cols = ((200, 40, 40), (40, 90, 200), (30, 150, 60))
        for img in (pa, pb):
            for k_, (_, _, _, (py, px)) in enumerate(prof):
                ok = (py >= y0) & (py < y1) & (px >= x0) & (px < x1)
                img[(py[ok] - y0).astype(int), (px[ok] - x0).astype(int)] = cols[k_ % 3]
        up_ = max(1, int(np.ceil(420 / max(pa.shape[0], pa.shape[1]))))     # coarse sheets: the crop panels enlarged (nearest)
        if up_ > 1:
            pa, pb, pc = (np.repeat(np.repeat(im_, up_, 0), up_, 1) for im_ in (pa, pb, pc))
        hc, wcw = pa.shape[:2]
        ph = 230
        cv = Image.new("RGB", (3 * wcw + 24, hc + 44 + ph + 10), (245, 245, 245))
        for k_, img in enumerate((pa, pb, pc)):
            cv.paste(Image.fromarray(img), (k_ * (wcw + 12), 44))
        d = ImageDraw.Draw(cv)
        d.text((4, 2), f"{slug} {nm}: BEFORE | AFTER (seam grade v3) | ETOPO 2022 Colorado Plateau, Grand Staircase ({ref_km}); native {y0},{x0} {y1 - y0}x{x1 - x0} cells = {kmh:.0f} x {kmw:.0f} km", fill=(0, 0, 0))
        d.text((4, 18), "red = extreme interior seam, yellow = kept sharp, magenta = water-facing cliff >= 50 km, cyan = its graded stretch (R106-4), coloured lines = the profiles below; hillshade fixed light 315/45", fill=(0, 0, 0))
        if prof:
            allv = np.concatenate([np.concatenate([p_[1], p_[2]]) for p_ in prof])
            vmin, vmax = float(allv.min()), float(allv.max()) + 1.0
            pw = 3 * wcw + 24; oy = hc + 52
            d.rectangle([0, oy, pw - 1, oy + ph], outline=(120, 120, 120))
            for k_, (ss, pin, pout, _) in enumerate(prof):
                xs_ = ((ss - ss[0]) / (ss[-1] - ss[0]) * (pw - 20) + 10).astype(int)
                yi_ = (oy + ph - 10 - (pin - vmin) / (vmax - vmin) * (ph - 30)).astype(int)
                yo_ = (oy + ph - 10 - (pout - vmin) / (vmax - vmin) * (ph - 30)).astype(int)
                d.line(list(zip(xs_.tolist(), yi_.tolist())), fill=(150, 150, 150), width=1)
                d.line(list(zip(xs_.tolist(), yo_.tolist())), fill=cols[k_ % 3], width=2)
            x0p = int(0.5 * (pw - 20) + 10)
            d.line([(x0p, oy + 20), (x0p, oy + ph)], fill=(0, 0, 0), width=1)
            d.text((12, oy + 4), f"profiles across the seam, -40 .. +40 km (feature side left, seam at the black line): grey = before, colour = after; {vmin:.0f} - {vmax:.0f} m", fill=(0, 0, 0))
        fp = out / f"{slug}_seam_grade_{nm}.png"; cv.save(fp); files.append(fp.name)
    return files


# ==================================================================================================================
def parse_stamp_upland_seam_set(spec):
    """v7 (R129/D47, builder_D47FIX): --stamp-upland-seam [SET]: 'band=8;smooth=3;thresh=30;adj=1' over
    SBR2_BAND_KM, SBR2_SMOOTH_KM, SBR2_THRESH_M, SBR2_ADJ_PX (all [PROPOSED]; see the module docstring)."""
    cfg = dict(band_km=8.0, smooth_km=3.0, thresh_m=30.0, adj_px=1.0)
    KEY = {"band": "band_km", "smooth": "smooth_km", "thresh": "thresh_m", "adj": "adj_px"}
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
            raise SystemExit(f"REFUSED v7: --stamp-upland-seam item {item!r}: {e_} (keys band, smooth, thresh, adj)")
    if cfg["band_km"] <= 0.0 or cfg["smooth_km"] < 0.0 or cfg["thresh_m"] < 0.0 or cfg["adj_px"] < 0.0:
        raise SystemExit(f"REFUSED v7: band > 0 km, smooth >= 0 km, thresh >= 0 m, adj >= 0 px (got {cfg})")
    return cfg


def stamp_upland_grade(z, cls, upl_type, land, frozen, dy, dx, cfg):
    """v7 (R129/D47, builder_D47FIX): grades the UPLAND side of a stamp(cls 4/5)-to-upland(upl_type != 0)
    seam toward the stamp's own (frozen) edge elevation over cfg['band_km'], using this file's smoothstep
    blend profile, gated to |jump| > cfg['thresh_m']. The stamp side and every frozen cell are NEVER
    modified. Returns (z_new, graded_mask, info)."""
    H, W = z.shape
    stamp = np.isin(cls, (4, 5))
    upl = (upl_type != 0) & ~stamp & land & ~frozen
    info = dict(config=cfg, stamp_px=int(stamp.sum()), upl_px=int(upl.sum()))
    if not stamp.any() or not upl.any():
        info["note"] = "no stamp cells or no eligible (non-frozen) upland cells on this sheet/window"
        return z.copy(), np.zeros((H, W), bool), info
    dist_km, (jy, jx) = ndimage.distance_transform_edt(~stamp, sampling=(dy, dx), return_indices=True)
    edge_z = z[jy, jx].astype(np.float64)
    s_ = 0.5 * (dy + dx)
    edge_z_s = ndimage.gaussian_filter(edge_z, cfg["smooth_km"] / max(s_, 1e-6))
    band = upl & (dist_km <= cfg["band_km"])
    drop0 = edge_z_s - z.astype(np.float64)
    needs = band & (np.abs(drop0) > cfg["thresh_m"])
    t = np.clip(dist_km / max(cfg["band_km"], 1e-6), 0.0, 1.0)
    beta = np.where(needs, 1.0 - smoothstep(t), 0.0)
    znew64 = z.astype(np.float64) + beta * (edge_z_s - z.astype(np.float64))
    znew = z.copy()
    znew[needs] = znew64[needs].astype(np.float32)
    info.update(band_px=int(band.sum()), graded_px=int(needs.sum()),
                drop0_m_p50_p90_max_on_band=([round(float(np.percentile(np.abs(drop0[band]), q)), 1) for q in (50, 90)]
                                              + [round(float(np.max(np.abs(drop0[band]))), 1)]) if band.any() else None)
    return znew, needs, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--lem", required=True)
    ap.add_argument("--native-source", action="store_true")
    ap.add_argument("--input-descent", action="store_true", help="Preserve gentler accepted input descent during seam drainage repair")
    ap.add_argument("--preserve-spill",action="store_true",help="Preserve existing basin spills against seam-created deepening")
    ap.add_argument("--require-joins", action="store_true", help="Publish only diagnostic report if any seam gate is red")
    ap.add_argument("--input-heights", default=None, help="verified local repair; retain original Stage D metadata")
    ap.add_argument("--field", required=True)
    ap.add_argument("--part", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--keep-share", type=float, default=0.10, help="v3: 0.10 (the author's lower bound; v1 / v2 0.12)")
    ap.add_argument("--dry", action="store_true", help="measure and report only; the output surface is the input bit-exact")
    ap.add_argument("--engine-steps", type=int, default=ENG_STEPS, help="the drainage transient on the ramp (0 = no carving)")
    ap.add_argument("--crop", action="append", default=[], help="plate crop NAME:Y0:X0:H:W (native cells) for before | after | reference panels")
    ap.add_argument("--link-mode", choices=("copy", "hardlink"), default="copy", help="how the untouched Stage D files enter the output folder")
    ap.add_argument("--apron-frac", type=float, default=APRON_FRAC, help="a range front's foot-side apron height as a share of the front above the foot (0 = range fronts measured, not graded)")
    ap.add_argument("--foot-room", type=float, default=FOOT_ROOM, help="v2: a ramp narrows to w <= FOOT_ROOM x its seam's outward room to water / (1 + W_VAR), so its foot ends on land (0 = off)")
    ap.add_argument("--carry-km2", type=float, default=CARRY_KM2, help="v2: input drainage bringing >= this many km2 from outside the raised foot is carried through it (0 = off)")
    ap.add_argument("--feature-side", choices=("base", "both", "lower"), default="base", help="v2: the feature's own edge within w/3: lowered to the ramp, raised only by its +-8 km base's deficit (base, default); moved both ways to the ramp as v1 (both); lowered only (lower)")
    ap.add_argument("--debug-window", default="", help="Y0:Y1:X0:X1 -- save the input / ramp / engine / final surfaces there (<slug>_seam_debug_window.npz)")
    ap.add_argument("--no-carve-feature", action="store_true", help="v2 test: the engine transient does not carve the feature's cells the grade raised (tested: the island-plateau residual rose 0.06-0.13 -- their dams are then restored)")
    ap.add_argument("--foot-base", action="store_true", help="v2: the foot side also rises only by its +-8 km base's deficit (keeps the lower unit's valleys)")
    ap.add_argument("--repair", choices=("breach", "fill"), default="breach", help="v2: a new closed basin is breached along the input's drainage first (v1), or filled to its spill first (fill)")
    ap.add_argument("--no-fill-lift", dest="fill_lift", action="store_false", help="v2: the repair's fill stays under the graded cells' ceilings (the default lifts them to the fill level, recorded as a lift: Sironia's restore rings 4,801 -> 385 px, repair passes 8 -> 3)")
    ap.add_argument("--river-km2", type=float, default=RIVER_KM2, help="v3: a river = an input channel draining >= this many km2 (the ramp does not dam it; a valley holding one is not filled)")
    ap.add_argument("--shift-max", type=float, default=SHIFT_MAX, help="v3: the ramp shifts inward at most to a = shift_max x w (0.3333 = v2's fixed placement)")
    ap.add_argument("--plateau-core-guard", type=float, default=0.0, help="C2 (R121-3 / ADQ-138 a): the ramp's inward reach and lowering band each take at most this fraction of a plateau's local width (caps the ramp WIDTH; 0 = off = v5 exact). Also the bound for B's --support-taper.")
    ap.add_argument("--plateau-guard-smooth-km", type=float, default=6.0, help="C2: smoothing scale for the guarded ramp width along the seam (keeps the narrowed ramp continuous)")
    ap.add_argument("--range-apron", type=float, default=None, help="C2 (ADQ-137 a): a modest range-front apron; sets --apron-frac (0.30-0.35 recommended; D34 Polnaria circles included). None = leave --apron-frac as given (v5).")
    ap.add_argument("--join-destripe", action="store_true", help="C2/Worker B: replace the raster-seeded lobed foot line with a slope-following one (comb repair; v5 exact when off)")
    ap.add_argument("--join-destripe-smooth-km", type=float, default=6.0, help="C2: the slope-following smoothing scale for --join-destripe")
    ap.add_argument("--no-valley-fill", action="store_true", help="v3: no valley fill on the feature side (v2's base limit everywhere)")
    ap.add_argument("--auto-crops", type=int, default=0, help="add N review crops: the most-graded units, and the longest water-facing cliff with a graded stretch (R106-4)")
    ap.add_argument("--stamp-upland-seam", nargs="?", const="", default=None, help="v7 (R129/D47, builder_D47FIX): grade the stamp(cls4/5)-to-upland(upl_type!=0) boundary toward the stamp's own (frozen) edge elevation, a self-contained pass (see the module docstring); optional SET 'band=8;smooth=3;thresh=30;adj=1' (off = v6 bit-exact)")
    a = ap.parse_args()
    if getattr(a, "range_apron", None) is not None:   # C2 (ADQ-137 a): the modest range-front apron via the existing path
        a.apron_frac = a.range_apron
    _MI_JD["on"] = bool(getattr(a, "join_destripe", False))   # C2/Worker B: the slope-following foot line
    _MI_JD["smooth_km"] = float(getattr(a, "join_destripe_smooth_km", 6.0))
    if not (0.0 <= a.keep_share <= 0.15):
        raise SystemExit("REFUSED: --keep-share must lie in [0, 0.15] (R106-2: at most 10-15%)")
    slug, out = a.slug, Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    t0 = time.perf_counter()
    log = []

    def say(s):
        msg = f"{time.perf_counter() - t0:7.1f}s {s}"
        print(msg, flush=True); log.append(msg)
    lem, fld, prt = Path(a.lem), Path(a.field), Path(a.part)
    rep_d = json.loads((lem / "report.json").read_text(encoding="utf-8"))
    y0w, x0w, hw, ww = rep_d["window"]
    sw = (slice(y0w, y0w + hw), slice(x0w, x0w + ww))
    if rep_d.get("partition") and rep_d["partition"] != prt.name:
        say(f"NOTE: --part {prt.name} differs from the Stage D report's partition {rep_d['partition']}")
    if a.input_heights and not a.native_source: raise SystemExit("Repaired input requires native source binding")
    z_in = np.load(Path(a.input_heights) if a.input_heights else lem / f"{slug}_lem.npy")
    H, W = z_in.shape
    dom = np.load(lem / f"{slug}_lem_domain.npy")
    F = np.load(fld / f"{slug}_uplift_field.npz")
    P = np.load(prt / f"{slug}_partition.npz")
    cls = P["cls"][sw]; lake = P["lake_id"][sw]
    native = None
    if a.native_source:
        import l3_source_support_v15 as SOURCE
        native = SOURCE.native_downstream_field(F, sw, z_in)
        cls, lake = native["cls"], native["lake"]
    z_rec = np.asarray(np.load(prt / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw], np.float32)
    if native is not None: z_rec = native["reference"].astype(z_rec.dtype)
    table = json.loads((fld / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
    regs = ((table.get("uplands_v9") or {}).get("regions_v16") or {}).get("regions") or []
    kinds = {int(r["index"]): r["kind"] for r in regs}
    rname = {int(r["index"]): r["region"] for r in regs}
    icl = ((table.get("uplands_v9") or {}).get("island_contract_v18") or {}).get("list") or []
    gname = {int(r["upl_group"]): r.get("name") for r in icl}
    nt = SGEO.sheet_geom(slug)     # v4: the adapter (the ten sheets: v3's NativeTransform arithmetic)
    dy, dx = nt.mean_step_km(); step = 0.5 * (dy + dx)
    say(f"{slug}: {H}x{W}, window {rep_d['window']}, cells {dy:.3f} x {dx:.3f} km (N-S x E-W), domain {int(dom.sum())}")
    # ---- calibration
    cal = calibrate(dy, dx)
    Gc = cal["G"]
    say(f"calibration: T(r) {json.dumps(cal['T_m'])}; G = {Gc} (natural 10-90% grade {cal['G_natural_10_90']}); k_T {json.dumps({k_: round(v_, 4) for k_, v_ in cal['k_T_km_per_m'].items()})} km/m")
    # ---- units, frozen cells
    cc, U, ucls, usub, land, water = build_units(cls, lake, F, sw, z_rec, kinds, say,
        explicit_water=native["water"] if native is not None else None)
    del z_rec
    prot = F["protect"][sw]; outl = F["outlets"][sw]
    trunk = F["canyon_trunk"][sw] if "canyon_trunk" in F.files else np.zeros((H, W), bool)
    frozen = water | prot | outl | trunk | np.isin(cc, FROZEN_CLASSES) | np.isin(cls, (7, 9))
    pass_px = 0
    if (lem / "pass_frame_v19.npz").exists():
        pf = np.load(lem / "pass_frame_v19.npz")
        pm = pf["released"] | pf["crest"]
        if pm.shape == (H, W):
            frozen |= pm; pass_px += int(pm.sum())
    if (lem / "pass_ramp_v24.npz").exists():
        pr_ = np.load(lem / "pass_ramp_v24.npz")["fill"]
        if pr_.shape == (H, W):
            m_ = np.isfinite(pr_) & (pr_ != 0); frozen |= m_; pass_px += int(m_.sum())
    u_f = F["u_shape"][sw]; ex_f = F["lem_extra"][sw] if "lem_extra" in F.files else np.zeros((H, W), bool)
    held_pass = ~prot & (u_f > 0) & (np.isin(cls, (4, 5, 6, 11)) | ex_f) & ~dom      # the driver's own holds (pass crests, spurs, the held rim)
    frozen |= held_pass
    if native is not None: frozen |= native["held"]
    del u_f, ex_f
    ceil = F["ceiling"][sw].astype(np.float32)
    ceil_out = ceil.copy()                            # v2: the ceiling after the lifts (the foot cells raised to a ramp above their field ceiling)
    Lift = np.zeros((H, W), np.float32)               # v2: per cell, the lift of its ceiling (m)
    margin_cells = land & (cls == 11)                  # v2: R91 margins may take a plateau ramp's foot
    say(f"frozen {int(frozen.sum())} cells (water/lake/channel {int(water.sum())}, protect {int(prot.sum())}, outlets {int(outl.sum())}, "
        f"trunks {int(trunk.sum())}, lone stamps {int(np.isin(cc, FROZEN_CLASSES).sum())}, pass complexes {pass_px}, driver holds {int(held_pass.sum())})")
    # ---- seams
    ys, xs = np.nonzero(boundary_cells(U, land))
    ny = np.zeros(ys.size); nx = np.zeros(ys.size)
    for i0 in range(0, ys.size, 200000):
        sl = slice(i0, i0 + 200000)
        ny[sl], nx[sl] = seam_normals(U, land, ys[sl], xs[sl], dy, dx)
    S = dict(ys=ys, xs=xs, ny=ny, nx=nx)
    S["dr"], S["e"] = steps_multi(z_in, U, land, ys, xs, ny, nx, dy, dx)
    S["unit"] = U[ys, xs]
    S["cls"] = ucls[S["unit"]]
    S["len"] = seam_length(ny, nx, dy, dx)
    front = np.isin(S["cls"], FRONT_CLASSES)
    Tmat = np.where(front[:, None], np.array([cal["T_m"]["mountain_front"][f"{R:g}"] for R in RADII_KM])[None],
                    np.array([cal["T_m"]["plateau_edge"][f"{R:g}"] for R in RADII_KM])[None])
    d0 = S["dr"][:, 0]
    owner = np.isfinite(d0) & (d0 >= 0.0)
    dw = ndimage.distance_transform_edt(~water, sampling=(dy, dx)).astype(np.float32)
    py = ys + (S["e"] + WATER_PROBE_KM) * ny / dy; px = xs + (S["e"] + WATER_PROBE_KM) * nx / dx
    S["wet3"] = ndimage.map_coordinates(dw, [py, px], order=1, mode="nearest") < WATER_KM      # the caller's reading: water within 3 km
    del dw
    # the coastal escarpment: the lower side runs out to water within WATER_REACH_KM straight out of the seam (a plateau
    # dropping to a narrow coastal strip and the sea -- the author: "sharp drops ... especially on the cliff meets water
    # boundary"; the interior side is the one to grade)
    reach = np.zeros(ys.size, bool); tface = np.zeros(ys.size, bool)
    for s_ in WATER_REACH_PROBES_KM:
        py = np.clip(np.rint(ys + (S["e"] + s_) * ny / dy), 0, H - 1).astype(np.int64)
        px = np.clip(np.rint(xs + (S["e"] + s_) * nx / dx), 0, W - 1).astype(np.int64)
        reach |= water[py, px]
        if s_ <= TRUNK_REACH_KM:
            tface |= trunk[py, px]
    # a canyon plateau's walls above its R99 antecedent trunk river are the canyon itself: a cliff meeting water
    S["trunkface"] = tface & ~reach & ~S["wet3"]
    S["wet"] = S["wet3"] | reach | tface
    interior = owner & ~S["wet"]
    # v2: the outward ROOM of each interior seam: the distance from the seam cell straight out (along the normal, onto the
    # lower side) to water or an R99 canyon trunk (inf beyond W_MAX_KM) -- the ramp's foot must end on land before it
    S["room"] = np.full(ys.size, np.inf)
    ir_ = np.nonzero(interior)[0]
    for s_ in np.arange(1.0, W_MAX_KM + 1e-9, 1.0):
        py = np.clip(np.rint(ys[ir_] + s_ * ny[ir_] / dy), 0, H - 1).astype(np.int64)
        px = np.clip(np.rint(xs[ir_] + s_ * nx[ir_] / dx), 0, W - 1).astype(np.int64)
        hit_ = (water[py, px] | trunk[py, px]) & ~np.isfinite(S["room"][ir_])
        S["room"][ir_[hit_]] = s_
    del ir_
    frontmask = np.isin(cc, FRONT_CLASSES)
    S["ds"] = np.full(S["dr"].shape, np.nan)
    io_ = np.nonzero(owner)[0]
    S["ds"][io_] = steps_scan(z_in, U, land, frontmask, ys[io_], xs[io_], ny[io_], nx[io_], dy, dx, front_seam=front[io_])
    del io_
    ratio = np.where(np.isfinite(S["ds"]), S["ds"] / Tmat, 0.0)
    S["ratio"] = ratio.max(1)
    S["scale"] = ratio.argmax(1)
    S["extreme"] = interior & (S["ratio"] > 1.0)
    idx_i = np.nonzero(interior)[0]
    Li = float(S["len"][interior].sum())
    say(f"seams: {ys.size} boundary cells, {int(owner.sum())} owned (valid at 2 km, higher side), {int((owner & S['wet']).sum())} water-facing, "
        f"{idx_i.size} interior ({Li:.0f} km); extreme {int(S['extreme'].sum())} ({float(S['len'][S['extreme']].sum()) / max(Li, 1e-9):.4f}); by scale "
        + ", ".join(f"{R:g} km {float(S['len'][interior & (ratio[:, j] > 1.0)].sum()) / max(Li, 1e-9):.4f}" for j, R in enumerate(RADII_KM)))
    # ---- the drop D (top, foot) on the extreme cells
    ie = np.nonzero(S["extreme"])[0]
    ix_all = np.nonzero(owner & (S["ratio"] > 1.0))[0]      # the interior extremes and the water-facing ones (R106-4)
    S["top"] = np.full(ys.size, np.nan); S["foot"] = np.full(ys.size, np.nan)
    if ix_all.size:
        ie_ = ix_all
        sa, ta = annulus_offsets()
        _, _, fo, fb, _, mo, mb = side_samples(np.asarray(z_in, np.float32), U, land, ys[ie_], xs[ie_], ny[ie_], nx[ie_], dy, dx, sa, ta, keep=True)
        with np.errstate(all="ignore"):
            top = np.nanpercentile(mo, TOP_Q, axis=1); foot = np.nanpercentile(mb, FOOT_Q, axis=1)
        bad = ~(np.isfinite(top) & np.isfinite(foot) & (fo >= MIN_VALID) & (fb >= MIN_VALID))
        S["top"][ie_] = np.where(bad, np.nan, top); S["foot"][ie_] = np.where(bad, np.nan, foot)
        del mo, mb
    # ---- per-unit keep selection
    S["closed"] = np.zeros(ys.size, bool); S["kept"] = np.zeros(ys.size, bool)
    L_u = np.bincount(S["unit"][idx_i], weights=S["len"][idx_i], minlength=len(ucls))
    LE_u = np.bincount(S["unit"][ie], weights=S["len"][ie], minlength=len(ucls))
    grade_units = []
    for u in np.unique(S["unit"][ie]):
        c = int(ucls[u])
        if c in FROZEN_CLASSES or (c in FRONT_CLASSES and a.apron_frac <= 0):     # v2: range fronts measured, not graded (--apron-frac 0)
            continue
        ii = idx_i[S["unit"][idx_i] == u]
        budget = a.keep_share * L_u[u]
        if LE_u[u] <= budget + 1e-9:
            S["kept"][ii[S["extreme"][ii]]] = True
            continue
        rng = SS.rng(a.seed, slug, VERSION, "keep", int(c), int(usub[u]), int(u))
        closed, kept = select_kept(ys[ii], xs[ii], S["len"][ii], S["extreme"][ii], budget, dy, dx, rng)
        S["closed"][ii] = closed; S["kept"][ii] = kept
        grade_units.append(int(u))
    S["graded"] = S["closed"] & ~S["kept"]
    say(f"units with interior seams {int(np.unique(S['unit'][idx_i]).size)}; units to grade {len(grade_units)}; graded seam cells {int(S['graded'].sum())}, kept sharp {int(S['kept'].sum())}")
    # ---- R106-4: the long WATER-FACING cliffs take graded portions (seeded contiguous stretches: 5% of a 50-250 km
    # cliff, 10% of a longer one; under 50 km as they are)
    # v5: the layout's own cliff arcs (world-island partitions carry `cliff`: 1 arc, 2 graded patch) are R106-4-graded already
    arcs_skip = ndimage.binary_dilation(np.isin(P["cliff"][sw], (1, 2)), np.ones((3, 3), bool), 2) if "cliff" in P.files else None
    wf = water_cliffs(z_in, U, ucls, cc, land, water, cls, lake, frontmask, frozen, S, owner, ratio, cal, dy, dx, slug, a.seed, say, skip=arcs_skip)
    # ---- the grade: one joint pass per cluster of graded seams. Every cell takes the side, drop and width of its
    # NEAREST graded seam and one smoothing builds all the ramps (graded one unit after another, a unit's own grade
    # undid its neighbour's: Enidar's ramp raised the edge of SI-3, SI-3's then lowered it back)
    z = z_in.copy()
    Dcell = np.full((H, W), np.nan, np.float32)      # per graded cell: the local drop of the seam it grades (the carving depth scale)
    Ucell = np.zeros((H, W), np.int32)                # per graded cell: the unit whose seam it grades
    Floor = np.full((H, W), np.nan, np.float32)       # per water-graded cell: its water level + margin (the carving floor)
    ramp_rows = []; Wall = {}; clus_rows = []; pass2 = None; foot_room_rows = []; dbg0 = {}; place_rows = []
    # v3: the INPUT's drainage (the whole sheet): the rivers the ramp must not dam, the valleys it may fill
    chan = None; rec_in = None
    if not a.dry and S["graded"].any():
        t_ = time.perf_counter()
        acc_in, rec_in = input_drainage(z_in, land, water, dy, dx)
        chan = land & (acc_in >= a.river_km2)
        say(f"input drainage: {time.perf_counter() - t_:.1f} s; river cells (>= {a.river_km2:g} km2) {int(chan.sum())}")
        del acc_in
    wmin = max(3.0 * step, 3.0)
    gsel = np.nonzero(S["graded"])[0]
    _MI_GUARD_ROWS = []   # C2 plateau-core guard: per-unit width caps (also written for B's --support-taper)
    S["top_s"] = np.full(ys.size, np.nan); S["foot_s"] = np.full(ys.size, np.nan); S["w_s"] = np.full(ys.size, np.nan)
    S["a_s"] = np.full(ys.size, np.nan); S["z0_s"] = np.full(ys.size, np.nan)
    S["w0_s"] = np.full(ys.size, np.nan)            # the ramp width before the foot-room cap (the width the drop asks)
    S["room_capped"] = np.zeros(ys.size, bool)     # the seam's outward room is shorter than the ramp the drop asks
    S["river"] = np.full(ys.size, np.inf)            # v3: km straight out to the first river not flowing outward
    S["case"] = np.zeros(ys.size, np.int8)           # v3: the ramp's placement: 0 in place (v2), 1 shifted for the water, 2 shifted for a river
    S["narrowed"] = np.zeros(ys.size, bool)          # v3: still too long for the water at shift_max: narrowed (v2's fallback)
    S["valley"] = np.zeros(ys.size, bool)            # v3: a valley seam (an upland across the foot's valley)
    if chan is not None and gsel.size:
        smax_ = ((1.0 - TOP_FRAC) + RAMP_FADE) * W_MAX_KM * (1.0 + W_VAR)
        S["river"][gsel] = river_distance(ys[gsel], xs[gsel], ny[gsel], nx[gsel], chan, rec_in, dy, dx, smax_)
        del rec_in
    if not a.dry and gsel.size:
        for u in grade_units:
            gi = gsel[S["unit"][gsel] == u]
            if gi.size == 0:
                continue
            grp = "mountain_front" if int(ucls[u]) in FRONT_CLASSES else "plateau_edge"
            kT = cal["k_T_km_per_m"][grp]
            top_g = S["top"][gi]; foot_g = S["foot"][gi]
            # graded cells without their own annulus (the absorbed gaps, a short side): the unit's graded median
            top_g = np.where(np.isfinite(top_g), top_g, np.nanmedian(top_g) if np.isfinite(top_g).any() else z_in[ys[gi], xs[gi]])
            foot_g = np.where(np.isfinite(foot_g), foot_g, np.nanmedian(foot_g) if np.isfinite(foot_g).any() else z_in[ys[gi], xs[gi]])
            ya_, xa_ = int(ys[gi].min()), int(xs[gi].min())
            sh_ = (int(ys[gi].max()) - ya_ + 1, int(xs[gi].max()) - xa_ + 1)
            top_s = smooth_on_seam(top_g, ys[gi] - ya_, xs[gi] - xa_, sh_, (SMOOTH_KM / dy, SMOOTH_KM / dx))
            foot_s = smooth_on_seam(foot_g, ys[gi] - ya_, xs[gi] - xa_, sh_, (SMOOTH_KM / dy, SMOOTH_KM / dx))
            D_s = np.maximum(top_s - foot_s, 0.0)
            w_s = np.clip(np.maximum(D_s / Gc / 1000.0, kT * D_s), wmin, W_MAX_KM)
            S["top_s"][gi] = top_s; S["foot_s"][gi] = foot_s; S["w_s"][gi] = w_s; S["w0_s"][gi] = w_s
            # v2: the ramp always spans -w/3 .. +2w/3 (a = w/3): where the foot's field ceiling caps it, the foot cells' ceiling
            # is lifted to the ramp in grade_cluster (v1 moved the ramp inward instead -- a cut-back of up to 0.86 w)
            S["a_s"][gi] = TOP_FRAC
            # v2: the ramp's foot ends on land: where water (or an R99 canyon trunk) lies straight out of the seam closer than
            # the ramp's outward reach, the ramp narrows (a = w/3 of the narrower ramp) so that its reach + fade, widened by
            # W_VAR, stays within FOOT_ROOM x the room (no new sea cliff, no deeper cut into the feature; a steeper grade)
            # v3: THE ADAPTIVE POSITION -- in place (v2) where the outward part has room and dams no river; shifted inward
            # by the shortfall where the water or a river along / toward the foot lies within its reach (the grade kept);
            # narrowed only where the water is still within reach at shift_max
            wr_, af_, case_, nar_ = ramp_place(w_s, S["room"][gi], S["river"][gi], a.foot_room, a.shift_max, wmin)
            # the shift is held along the seam (a smoothed shoulder, the peaks kept)
            af_ = np.maximum(af_, smooth_on_seam(af_, ys[gi] - ya_, xs[gi] - xa_, sh_, (A_SMOOTH_KM / dy, A_SMOOTH_KM / dx)))
            # v3: a VALLEY SEAM: straight out, within the outward part of the v2 ramp, the land rises again >= VALLEY_RIM x
            # the drop above the foot (the seam lies in a valley between two uplands: Majoranas)
            rim_ = np.full(gi.size, -np.inf)
            lim_ = (1.0 - TOP_FRAC) * S["w0_s"][gi]
            for s_ in np.arange(0.5 * step, float(lim_.max()) + 1e-9, max(0.5 * step, 0.5)):
                py_ = np.clip(np.rint(ys[gi] + s_ * ny[gi] / dy), 0, H - 1).astype(np.int64)
                px_ = np.clip(np.rint(xs[gi] + s_ * nx[gi] / dx), 0, W - 1).astype(np.int64)
                ok_ = land[py_, px_] & (s_ <= lim_)
                rim_ = np.where(ok_, np.maximum(rim_, z_in[py_, px_]), rim_)
            S["valley"][gi] = (rim_ - foot_s) > VALLEY_RIM * np.maximum(D_s, 1.0)
            S["case"][gi] = case_; S["narrowed"][gi] = nar_; S["room_capped"][gi] = nar_
            S["w_s"][gi] = wr_; S["a_s"][gi] = af_
            # C2 plateau-core guard (R121-3 / ADQ-138 a): cap the ramp WIDTH so a = (a/w) x w AND band0 = TOP_FRAC x w0
            # each take at most guard x the plateau's local width (a/w kept >= 1/3; the ramp just narrows -- sharper edge)
            if getattr(a, "plateau_core_guard", 0.0) and int(ucls[u]) in _MI_PLATEAU_CLASSES:
                _wkm = _mi_unit_width_km(U, int(u), dy, dx)
                if _wkm > 0.0:
                    _wcap = a.plateau_core_guard * _wkm / np.maximum(af_, TOP_FRAC)
                    _wcap = np.maximum(_wcap, wmin)
                    _wnew = np.minimum(S["w_s"][gi], _wcap)
                    _wnew = np.maximum(_wnew, smooth_on_seam(_wnew, ys[gi] - ya_, xs[gi] - xa_, sh_, (a.plateau_guard_smooth_km / dy, a.plateau_guard_smooth_km / dx)))
                    _wnew = np.minimum(_wnew, S["w_s"][gi])
                    S["w_s"][gi] = _wnew
                    S["w0_s"][gi] = np.minimum(S["w0_s"][gi], np.maximum(_wnew, wmin))
                    _MI_GUARD_ROWS.append(dict(unit=int(u), cls=CLASS_NAME[int(ucls[u])], sub=int(usub[u]),
                                               plateau_width_km=round(float(_wkm), 2),
                                               max_ramp_inward_km=round(float(a.plateau_core_guard * _wkm), 2),
                                               w_p50_before_after=[round(float(np.median(wr_)), 2), round(float(np.median(_wnew)), 2)],
                                               a_inward_p50_km=round(float(np.median(af_ * _wnew)), 2)))
            w_s = S["w_s"][gi]
            foot_room_rows.append(dict(unit=int(u), limited_cells=int(nar_.sum()), of=int(gi.size)))
            shift_ = (af_ - TOP_FRAC) * S["w0_s"][gi]
            place_rows.append(dict(unit=int(u), cls=CLASS_NAME[int(ucls[u])], sub=int(usub[u]), graded_cells=int(gi.size),
                                   in_place=int((case_ == 0).sum()), shifted_room=int((case_ == 1).sum()), shifted_river=int((case_ == 2).sum()),
                                   narrowed=int(nar_.sum()), a_over_w_p50_max=[round(float(np.median(af_)), 3), round(float(af_.max()), 3)],
                                   shift_km_p50_p90_max=[round(float(np.percentile(shift_, q)), 1) for q in (50, 90)] + [round(float(shift_.max()), 1)]))
            S["z0_s"][gi] = smooth_on_seam(z_in[ys[gi], xs[gi]].astype(np.float64), ys[gi] - ya_, xs[gi] - xa_, sh_, (SMOOTH_KM / dy, SMOOTH_KM / dx))
            Wall[int(u)] = w_s
            ramp_rows.append(dict(unit=int(u), cls=CLASS_NAME[int(ucls[u])], sub=int(usub[u]), graded_cells=int(gi.size),
                                  kept_cells=int((S["kept"] & (S["unit"] == u)).sum()),
                                  D_m_p10_p50_p90=[round(float(np.percentile(D_s, q)), 1) for q in (10, 50, 90)],
                                  w_km_p10_p50_p90=[round(float(np.percentile(w_s, q)), 2) for q in (10, 50, 90)],
                                  a_over_w_p10_p50_p90=[round(float(np.percentile(S["a_s"][gi], q)), 3) for q in (10, 50, 90)]))
        gsel = gsel[np.isfinite(S["w_s"][gsel])]
        kmask_full = np.zeros((H, W), bool); kmask_full[ys[S["kept"]], xs[S["kept"]]] = True
        # clusters: graded seams within reach of each other (a coarse distance on a 4x grid)
        q_ = 4
        gq = np.zeros(((H + q_ - 1) // q_, (W + q_ - 1) // q_), bool); gq[ys[gsel] // q_, xs[gsel] // q_] = True
        reach_km = 1.7 * (1.0 + W_VAR) * float(np.nanmax(S["w_s"][gsel]))
        labq, _ = ndimage.label(ndimage.distance_transform_edt(~gq, sampling=(dy * q_, dx * q_)) <= reach_km, np.ones((3, 3), bool))
        cl_of = labq[ys[gsel] // q_, xs[gsel] // q_]
        for ci, slq in enumerate(ndimage.find_objects(labq), 1):
            if slq is None:
                continue
            inc = gsel[cl_of == ci]
            if inc.size == 0:
                continue
            ya, yb = max(0, slq[0].start * q_), min(H, slq[0].stop * q_)
            xa, xb = max(0, slq[1].start * q_), min(W, slq[1].stop * q_)
            st = grade_cluster(z, z_in, U, ucls, cc, land, frozen, ceil, S, inc, kmask_full, Dcell, Ucell, ya, yb, xa, xb, dy, dx, slug, ci, a.apron_frac, ceil_out=ceil_out, Lift=Lift, margin=margin_cells, carry_km2=a.carry_km2, feature_side=a.feature_side, foot_base=a.foot_base, chan=chan, valley_fill=not a.no_valley_fill)
            clus_rows.append(st)
        say(f"interior grade: {len(ramp_rows)} units in {len(clus_rows)} clusters; cells changed {sum(r_['changed_cells'] for r_ in clus_rows)}")
        if a.debug_window:
            y0_, y1_, x0_, x1_ = map(int, a.debug_window.split(":")); dbg0["pass1"] = z[y0_:y1_, x0_:x1_].copy(); dbg0["ucell_pass1"] = Ucell[y0_:y1_, x0_:x1_].copy()
        # a second pass on the graded seams still extreme (a foot that could not rise, a seam the neighbour's ramp crossed):
        # the same ramp at GRADE2_WIDEN x the width, on the graded surface
        ds1 = steps_scan(z, U, land, frontmask, ys[gsel], xs[gsel], ny[gsel], nx[gsel], dy, dx, front_seam=front[gsel])
        res = gsel[np.where(np.isfinite(ds1), ds1 / Tmat[gsel], 0.0).max(1) > 1.0]
        pass2 = dict(graded_cells=int(gsel.size), still_extreme=int(res.size), clusters=0, changed_cells=0)
        if res.size:
            w2_ = np.minimum(S["w0_s"][res] * GRADE2_WIDEN, W_MAX_KM)
            w2_, af2_, _, _ = ramp_place(w2_, S["room"][res], S["river"][res], a.foot_room, a.shift_max, wmin)   # v3: the widened ramp placed the same way
            S["a_s"][res] = np.maximum(af2_, S["a_s"][res])
            S["w_s"][res] = w2_
            gq2 = np.zeros_like(gq); gq2[ys[res] // q_, xs[res] // q_] = True
            reach2 = 1.7 * (1.0 + W_VAR) * float(np.nanmax(S["w_s"][res]))
            lab2q, _ = ndimage.label(ndimage.distance_transform_edt(~gq2, sampling=(dy * q_, dx * q_)) <= reach2, np.ones((3, 3), bool))
            cl2 = lab2q[ys[res] // q_, xs[res] // q_]
            for ci, slq in enumerate(ndimage.find_objects(lab2q), 1):
                if slq is None:
                    continue
                inc = res[cl2 == ci]
                if inc.size == 0:
                    continue
                ya, yb = max(0, slq[0].start * q_), min(H, slq[0].stop * q_); xa, xb = max(0, slq[1].start * q_), min(W, slq[1].stop * q_)
                st = grade_cluster(z, z_in, U, ucls, cc, land, frozen, ceil, S, inc, kmask_full, Dcell, Ucell, ya, yb, xa, xb, dy, dx, slug, 1000 + ci, a.apron_frac, ceil_out=ceil_out, Lift=Lift, margin=margin_cells, carry_km2=a.carry_km2, feature_side=a.feature_side, foot_base=a.foot_base, chan=chan, valley_fill=not a.no_valley_fill)
                pass2["clusters"] += 1; pass2["changed_cells"] += st["changed_cells"]
                for k_ in ("valleys_filled", "valleys_with_river_kept", "valley_fill_cells"):
                    pass2[k_] = pass2.get(k_, 0) + st.get(k_, 0)
            del lab2q, gq2
        say(f"interior grade pass 2: {json.dumps(pass2)}")
        if a.debug_window:
            dbg0["pass2"] = z[y0_:y1_, x0_:x1_].copy()
    # ---- R106-4: the water-facing graded stretches (a cut-back grade down to the water on the land side)
    if not a.dry and wf["graded_idx"].size:
        wrows = grade_water(z, z_in, U, ucls, cc, land, frozen, ceil, wf, Dcell, Ucell, Floor, Gc, cal, wmin, dy, dx, slug, seed=a.seed)
        wf["grade_rows"] = wrows
        say(f"water-facing grade: {sum(r_['changed_cells'] for r_ in wrows)} cells on {len(wrows)} clusters")
    # per-unit changed cells
    chg_u = np.bincount(Ucell[(z != z_in)], minlength=len(ucls)) if not a.dry else np.zeros(len(ucls), int)
    for r_ in ramp_rows:
        r_["changed_cells"] = int(chg_u[r_["unit"]])
    z[frozen] = z_in[frozen]
    native_floor_summary = None
    if native is not None:
        minimum = native["minimum"]
        low = z < minimum
        yy, xx = np.where(low)
        native_floor_summary = dict(ramp_below_source_minimum_cells=int(low.sum()),
            worst_prebound_shortfall_m=float(np.max(minimum[low]-z[low])) if low.any() else 0.0,
            bbox=[int(yy.min()),int(xx.min()),int(yy.max()+1),int(xx.max()+1)] if low.any() else None)
        # Apply the prescribed bound before erosion and drainage analysis, so
        # their connected landscape is the actual constrained ramp surface.
        z = np.maximum(z, minimum).astype(z.dtype)
        del low, yy, xx
    changed0 = z != z_in
    z_ramp = z.copy() if changed0.any() else None
    if ramp_rows:
        say(f"ramps built on {len(ramp_rows)} units; cells changed {int(changed0.sum())} (raised {int((z > z_in).sum())}, lowered {int((z < z_in).sum())})")
    # ---- the drainage continued down the ramp: the engine transient on the ramp cells
    eng_rows = []
    if not a.dry and changed0.any() and a.engine_steps > 0:
        # v4: the ramp zones' engine frame from the adapter (nt.geom_grid below)
        kmf = F["k_mult"][sw]; dmf = F["d_mult"][sw]; accf = F["acc_crit_km2"][sw]
        zone_lab, nz = ndimage.label(ndimage.binary_dilation(changed0, np.ones((3, 3), bool), ENG_MARGIN), np.ones((3, 3), bool))
        for i, sl in enumerate(ndimage.find_objects(zone_lab), 1):
            if sl is None:
                continue
            ya, yb = max(0, sl[0].start - 2), min(H, sl[0].stop + 2); xa, xb = max(0, sl[1].start - 2), min(W, sl[1].stop + 2)
            own = changed0[ya:yb, xa:xb] & ~frozen[ya:yb, xa:xb]
            # v2 option (--no-carve-feature, off): the feature's own cells the grade RAISED (a valley mouth filled toward
            # the ramp) not carved (the transient re-cuts the valleys the texture carries, LP's island-plateau margins)
            uc_ = Ucell[ya:yb, xa:xb]
            if a.no_carve_feature:
                own &= ~((uc_ > 0) & (U[ya:yb, xa:xb] == uc_) & ~np.isfinite(Floor[ya:yb, xa:xb]) & (z_ramp[ya:yb, xa:xb] > z_in[ya:yb, xa:xb]))
            if own.sum() < 4:
                continue
            zc = z[ya:yb, xa:xb].astype(np.float32)
            geom = nt.geom_grid(np.arange(ya + y0w, yb + y0w, dtype=np.float64), np.arange(xa + x0w, xb + x0w, dtype=np.float64))     # v4: the adapter
            ot = water[ya:yb, xa:xb].copy(); ot[0, :] = ot[-1, :] = ot[:, 0] = ot[:, -1] = True
            ot &= ~own
            kk = np.where(own, ENG_KALP * np.clip(kmf[ya:yb, xa:xb].astype(np.float64), 0.5, 3.0), ENG_KALP)
            dd = np.where(own, ENG_D * np.clip(dmf[ya:yb, xa:xb].astype(np.float64), 0.5, 2.0), ENG_D)
            aa = np.maximum(accf[ya:yb, xa:xb].astype(np.float64), ENG_ACC_MIN)
            ts = time.perf_counter()
            ze, _ = E5.erode(zc, geom=geom, protect=(~own).astype(np.uint8), outlets=ot, params=dict(K=kk, D=dd, n_steps=a.engine_steps, dt=ENG_DT),
                             fill_mode="drain", acc_crit_km2=aa)
            ze = ze.astype(np.float32)
            zi_c = z_in[ya:yb, xa:xb]; zr_c = z_ramp[ya:yb, xa:xb]; dc_c = Dcell[ya:yb, xa:xb]
            # the carving bounds: valleys cut at most CARVE_FRAC x the local drop into the ramp, and never below the input
            # on the foot side (the grade adds material there); deposition never above the ramp
            cut_ = CARVE_FRAC * np.where(np.isfinite(dc_c), dc_c, 0.0)
            raised = zr_c > zi_c
            lo_ = np.where(raised, np.maximum(zi_c, zr_c - cut_), zr_c - cut_)
            fl_c = Floor[ya:yb, xa:xb]
            lo_ = np.where(np.isfinite(fl_c), np.maximum(lo_, np.minimum(fl_c, zr_c)), lo_)
            if native is not None: lo_ = np.maximum(lo_, native["minimum"][ya:yb, xa:xb])
            hi_ = zr_c
            ze = np.where(own, np.clip(ze, lo_, hi_), zc)
            cl = ceil_out[ya:yb, xa:xb]
            ze = np.where(own & np.isfinite(cl), np.minimum(ze, np.maximum(cl, zi_c)), ze)
            zs_ = z[ya:yb, xa:xb]; zs_[own] = ze[own]
            dcarve = (zc - ze)[own]
            eng_rows.append(dict(zone=i, bbox=[int(ya), int(xa), int(yb), int(xb)], ramp_cells=int(own.sum()), steps=a.engine_steps,
                                 carved_m_p50_p90_max=[round(float(np.percentile(dcarve, q_)), 1) for q_ in (50, 90)] + [round(float(dcarve.max()), 1)],
                                 filled_m_max=round(float(max(0.0, -dcarve.min())), 1), seconds=round(time.perf_counter() - ts, 1)))
            del geom, kk, dd, aa, ze, zc, own, ot
        del kmf, dmf, accf, zone_lab
        say(f"engine transient ({a.engine_steps} steps x {ENG_DT:g} yr) on {len(eng_rows)} ramp zones, {sum(r_['seconds'] for r_ in eng_rows):.0f} s")
    dbg = dict(dbg0)
    if a.debug_window:
        dbg["ucell"] = Ucell[int(a.debug_window.split(":")[0]):int(a.debug_window.split(":")[1]), int(a.debug_window.split(":")[2]):int(a.debug_window.split(":")[3])].copy()
        dbg["units"] = U[int(a.debug_window.split(":")[0]):int(a.debug_window.split(":")[1]), int(a.debug_window.split(":")[2]):int(a.debug_window.split(":")[3])].copy()
        y0_, y1_, x0_, x1_ = map(int, a.debug_window.split(":"))
        dbg["window"] = np.array([y0_, y1_, x0_, x1_])
        dbg["input"] = np.asarray(z_in[y0_:y1_, x0_:x1_], np.float32).copy()
        if z_ramp is not None:
            dbg["ramp"] = z_ramp[y0_:y1_, x0_:x1_].copy()
        dbg["engine"] = z[y0_:y1_, x0_:x1_].copy()
    z[frozen] = z_in[frozen]
    changed = z != z_in
    # the land stays land: a graded land cell never goes below min(its input, LAND_MIN_M) (Stage F's land floor and its
    # land_above_sea gate; a ramp foot at sea level plus a negative texture put one Sironia cell at -6 m)
    lf_ = changed & land
    z[lf_] = np.maximum(z[lf_], np.minimum(z_in[lf_], np.float32(LAND_MIN_M)))
    changed = z != z_in
    del lf_
    # ---- the drainage repair: a closed basin the grade made is breached along the input's own drainage (the input
    # drained there) by lowering graded cells back toward their input; what cannot be breached is filled to its spill
    rep_rows = []
    if changed.any():
        for it_ in range(REPAIR_PASSES):      # the zones grow with the repair: repeat until a pass finds nothing new
            rows_ = repair_drainage(z, z_in, changed, water, frozen, ceil_out, dy, dx, pass_no=it_ + 1, fill_first=(a.repair == "fill"), fill_lift=a.fill_lift, minimum=native["minimum"] if native is not None else None, input_descent=a.input_descent, preserve_spill=a.preserve_spill)
            if a.fill_lift:      # the filled graded cells above their (lifted) ceiling lift it (recorded as a ceiling lift)
                ov_ = (z > np.maximum(np.where(np.isfinite(ceil_out), ceil_out, np.inf), z_in) + 1e-3) & (z != z_in)
                if ov_.any():
                    Lift[ov_] = np.maximum(Lift[ov_], (z - np.maximum(ceil_out, z_in))[ov_]); ceil_out[ov_] = z[ov_]
                del ov_
            z[frozen] = z_in[frozen]
            changed = z != z_in
            for r_ in rows_:
                r_["pass"] = it_ + 1
            rep_rows += rows_
            say(f"drainage repair pass {it_ + 1}: " + json.dumps({k_: sum(r_[k_] for r_ in rows_) for k_ in ("new_basins", "breached", "filled_basins", "lowered_px", "widened_px", "filled_px", "restored_basins", "restored_px")}))
            if sum(r_["new_basins"] for r_ in rows_) == 0 and (not a.preserve_spill or sum(r_.get("raised_spill_cells",0) for r_ in rows_)==0):
                break
    # ---- the fill test on crops around the changed cells
    fill_rows = []; new_basins = 0; largest_new = 0; raised_spill_cells = 0
    if changed.any():
        zl, _ = ndimage.label(ndimage.maximum_filter(changed, size=2 * ZONE_MERGE + 1), np.ones((3, 3), bool))
        for i, sl in enumerate(ndimage.find_objects(zl), 1):
            if sl is None:
                continue
            ya, yb, xa, xb = max(0, sl[0].start - ZONE_MARGIN), min(H, sl[0].stop + ZONE_MARGIN), max(0, sl[1].start - ZONE_MARGIN), min(W, sl[1].stop + ZONE_MARGIN)
            seeds = water[ya:yb, xa:xb].copy(); seeds[0, :] = seeds[-1, :] = seeds[:, 0] = seeds[:, -1] = True
            zi_ = z_in[ya:yb, xa:xb].astype(np.float64); zo_ = z[ya:yb, xa:xb].astype(np.float64)
            dep_in = (E5.fill_epsilon(zi_, seeds, 1e-4, np.ones(8), False).reshape(zi_.shape) - zi_) > FILL_DEPTH
            dep_out = (E5.fill_epsilon(zo_, seeds, 1e-4, np.ones(8), False).reshape(zo_.shape) - zo_) > FILL_DEPTH
            lab, n = ndimage.label(dep_out, np.ones((3, 3), bool))
            nb_ = 0; npx_ = 0
            if n:
                sz = np.bincount(lab.ravel())[1:]
                had = np.zeros(n + 1, bool); had[np.unique(lab[dep_out & dep_in])] = True
                newb = [int(sz[j]) for j in range(n) if not had[j + 1] and sz[j] >= FILL_MIN_CELLS]
                nb_ = len(newb); npx_ = int(sum(newb))
                new_basins += nb_
                if newb:
                    largest_new = max(largest_new, max(newb))
            fill_rows.append(dict(zone=i, bbox=[int(ya), int(xa), int(yb), int(xb)], closed_px_in=int(dep_in.sum()), closed_px_out=int(dep_out.sum()), new_basins=nb_, new_px=npx_))
        del zl
    if a.preserve_spill:
        for sl in ndimage.find_objects(ndimage.label(ndimage.maximum_filter(changed,size=2*ZONE_MERGE+1),np.ones((3,3),bool))[0]):
            if sl is None:continue
            ya,yb=max(0,sl[0].start-ZONE_MARGIN),min(H,sl[0].stop+ZONE_MARGIN)
            xa,xb=max(0,sl[1].start-ZONE_MARGIN),min(W,sl[1].stop+ZONE_MARGIN)
            si=np.s_[ya:yb,xa:xb];seeds=water[si].copy();seeds[[0,-1]]=True;seeds[:,[0,-1]]=True
            fi=E5.fill_epsilon(z_in[si].astype(float),seeds,1e-4,np.ones(8),False).reshape(seeds.shape)
            fo=E5.fill_epsilon(z[si].astype(float),seeds,1e-4,np.ones(8),False).reshape(seeds.shape)
            raised_spill_cells+=int((((fi-z_in[si])>FILL_DEPTH)&((fo-fi)>FILL_DEPTH)&(((fo-z[si])-(fi-z_in[si]))>FILL_DEPTH)).sum())
    say(f"fill test: {new_basins} new closed basins >= {FILL_MIN_CELLS} cells (largest {largest_new})")
    # ---- the lone stamps beside the grade (frozen themselves): their prominence over the 5 km ring (a proxy of the
    # driver's R100-5 check: the summit minus the ring's p90), before / after
    lone_rows = []
    lone_all = (cls == 5) & land
    if changed.any() and lone_all.any():
        lab_l, _ = ndimage.label(lone_all, np.ones((3, 3), bool))
        rp = (int(np.ceil(LONE_RING_KM / dy)), int(np.ceil(LONE_RING_KM / dx)))
        near_ch = ndimage.maximum_filter(changed, size=(2 * rp[0] + 1, 2 * rp[1] + 1))
        ids_l = np.unique(lab_l[near_ch & lone_all]); ids_l = ids_l[ids_l > 0]
        objs_l = ndimage.find_objects(lab_l)
        for i_ in ids_l:
            sl_ = objs_l[i_ - 1]
            y0_, y1_ = max(0, sl_[0].start - rp[0]), min(H, sl_[0].stop + rp[0]); x0_, x1_ = max(0, sl_[1].start - rp[1]), min(W, sl_[1].stop + rp[1])
            m_ = lab_l[y0_:y1_, x0_:x1_] == i_
            ring_ = (ndimage.distance_transform_edt(~m_, sampling=(dy, dx)) <= LONE_RING_KM) & ~lone_all[y0_:y1_, x0_:x1_] & land[y0_:y1_, x0_:x1_]
            if not ring_.any():
                continue
            top_ = float(z_in[y0_:y1_, x0_:x1_][m_].max())
            pb_ = top_ - float(np.percentile(z_in[y0_:y1_, x0_:x1_][ring_], 90)); pa_ = top_ - float(np.percentile(z[y0_:y1_, x0_:x1_][ring_], 90))
            lone_rows.append(dict(lone=int(i_), yx=[int((y0_ + y1_) // 2), int((x0_ + x1_) // 2)], px=int(m_.sum()), prominence_before_m=round(pb_, 1), prominence_after_m=round(pa_, 1)))
        del lab_l, near_ch
    lone_fail = [r_ for r_ in lone_rows if r_["prominence_before_m"] >= LONE_PROM_M and r_["prominence_after_m"] < LONE_PROM_M]
    say(f"lone stamps within {LONE_RING_KM:g} km of the grade: {len(lone_rows)}; prominence fell below {LONE_PROM_M:g} m on {len(lone_fail)}")
    # ---- after: the same seam cells on the graded surface
    ds_after = S["ds"].copy()
    if changed.any():
        ch_d = ndimage.binary_dilation(changed, np.ones((3, 3), bool), int(np.ceil(2.0 * max(RADII_KM) / min(dy, dx))) + 2)
        near = np.nonzero(ch_d[ys, xs] & interior)[0]
        del ch_d
        ds_after[near] = steps_scan(z, U, land, frontmask, ys[near], xs[near], ny[near], nx[near], dy, dx, front_seam=front[near])
    ratio_a = np.where(np.isfinite(ds_after), ds_after / Tmat, 0.0).max(1)
    ext_after = interior & (ratio_a > 1.0)
    # ---- report
    def share(mask_e, mask_i):
        L_ = float(S["len"][mask_i].sum())
        return round(float(S["len"][mask_e].sum()) / L_, 4) if L_ > 0 else None

    # v2: the ceiling lifts as they stand in the final surface: a changed cell above both its field ceiling and its input
    liftf = np.where(changed & np.isfinite(ceil), np.maximum(z.astype(np.float64) - np.maximum(ceil, z_in), 0.0), 0.0).astype(np.float32)
    lifted_m = liftf > 1e-3
    lift_rows = []
    if lifted_m.any():
        lu_ = Ucell[lifted_m]; lv_ = liftf[lifted_m]; lc_ = cc[lifted_m]
        for u_ in np.unique(lu_):
            mm_ = lu_ == u_
            nm_ = gname.get(int(usub[u_])) if int(ucls[u_]) in (C_ISLPLAT, C_ISLV17) else (rname.get(int(usub[u_])) if int(ucls[u_]) in (C_RPLAT, C_RROUGH) else None)
            lift_rows.append(dict(graded_unit=int(u_), cls=CLASS_NAME.get(int(ucls[u_]), "-") if u_ > 0 else "-", name=nm_ if u_ > 0 else "(the repair's fill; no graded unit)", lifted_cells=int(mm_.sum()),
                                  lift_m_p50_max=[round(float(np.median(lv_[mm_])), 1), round(float(lv_[mm_].max()), 1)],
                                  lifted_classes={CLASS_NAME.get(int(c_), "-"): int((lc_[mm_] == c_).sum()) for c_ in np.unique(lc_[mm_])}))
        lift_rows.sort(key=lambda r_: -r_["lifted_cells"])
    # v2: the contract islands' plateau cover (R100-3: 30-60%) before / after -- the grade must not eat it
    island_rows = []
    if icl:
        ug_ = F["upl_group"][sw]
        s8_ = np.ones((3, 3), bool)
        for r_ in icl:
            g_ = int(r_.get("upl_group") or 0); L_ = float(r_.get("level_m") or 0.0); bb_ = r_.get("bbox_yxyx")
            if not g_ or L_ <= 0 or not bb_:
                continue
            ya_, xa_ = max(0, int(bb_[0]) - y0w - 2), max(0, int(bb_[1]) - x0w - 2)
            yb_, xb_ = min(H, int(bb_[2]) - y0w + 2), min(W, int(bb_[3]) - x0w + 2)
            if yb_ <= ya_ or xb_ <= xa_:
                continue
            sl_ = (slice(ya_, yb_), slice(xa_, xb_))
            mg_ = ug_[sl_] == g_
            if not mg_.any():
                continue
            lab_, _ = ndimage.label(land[sl_], s8_)
            ids_ = np.unique(lab_[mg_]); ids_ = ids_[ids_ > 0]
            isl_ = np.isin(lab_, ids_)
            thr_ = PLATEAU_NEAR * L_
            cb_ = float((z_in[sl_][isl_] >= thr_).mean()); ca_ = float((z[sl_][isl_] >= thr_).mean())
            island_rows.append(dict(name=r_.get("name"), gazetteer_id=r_.get("gazetteer_id"), upl_group=g_, level_m=L_, cover_target=r_.get("cover_target"),
                                    cover_designed=r_.get("cover_designed"), island_px=int(isl_.sum()), cover_before=round(cb_, 4), cover_after=round(ca_, 4),
                                    cover_change=round(ca_ - cb_, 4), cells_changed_on_island=int((changed[sl_] & isl_).sum())))
        del ug_
    kept_n_by_cls = {}
    if S["kept"].any():
        ik = np.nonzero(S["kept"])[0]
        kg = np.zeros((H, W), bool); kg[ys[ik], xs[ik]] = True
        lab_k, _ = ndimage.label(kg, np.ones((3, 3), bool))
        lk = lab_k[ys[ik], xs[ik]]
        for c in np.unique(S["cls"][ik]):
            kept_n_by_cls[int(c)] = int(np.unique(lk[S["cls"][ik] == c]).size)
        del kg, lab_k
    meas_cls = FROZEN_CLASSES + (FRONT_CLASSES if a.apron_frac <= 0 else ())      # v2: measured, not graded
    per_class = {}
    for c, nm in CLASS_NAME.items():
        mo_ = owner & (S["cls"] == c)
        if not mo_.any():
            continue
        mi = interior & (S["cls"] == c)
        gi = np.nonzero(S["graded"] & (S["cls"] == c))[0]
        row = dict(calibration="mountain_front" if c in FRONT_CLASSES else "plateau_edge", frozen=c in FROZEN_CLASSES, measured_only=c in meas_cls,
                   seam_km=round(float(S["len"][mo_].sum()), 1), interior_seam_km=round(float(S["len"][mi].sum()), 1),
                   water_facing_km=round(float(S["len"][mo_ & S["wet"]].sum()), 1),
                   extreme_share_before=share(S["extreme"] & mi, mi), extreme_share_after=share(ext_after & mi, mi),
                   extreme_share_before_by_scale={f"{R:g}km": share(mi & (ratio[:, j] > 1.0), mi) for j, R in enumerate(RADII_KM)},
                   kept_sharp_share=share(S["kept"] & mi, mi), graded_share=share(S["graded"] & mi, mi), kept_stretches=int(kept_n_by_cls.get(c, 0)),
                   units_graded=sum(1 for r_ in ramp_rows if r_["cls"] == nm),
                   step_2km_m_p50_p90_max_before=[round(float(np.nanpercentile(S["dr"][mi, 0], q)), 1) for q in (50, 90)] + [round(float(np.nanmax(S["dr"][mi, 0])), 1)] if mi.any() else None,
                   step_10km_m_p50_p90_before=[round(float(np.nanpercentile(S["dr"][mi, 2], q)), 1) for q in (50, 90)] if (mi & np.isfinite(S["dr"][:, 2])).any() else None,
                   scan_step_m_p50_p90_by_scale_before={f"{R:g}km": [round(float(np.nanpercentile(S["ds"][mi, j], q)), 1) for q in (50, 90)] if (mi & np.isfinite(S["ds"][:, j])).any() else None for j, R in enumerate(RADII_KM)},
                   scan_step_m_p50_p90_by_scale_after={f"{R:g}km": [round(float(np.nanpercentile(ds_after[mi, j], q)), 1) for q in (50, 90)] if (mi & np.isfinite(ds_after[:, j])).any() else None for j, R in enumerate(RADII_KM)},
                   cells_changed_in_class=int((changed & (cc == c)).sum()))
        if gi.size and not a.dry:
            ws_ = np.concatenate([Wall[r_["unit"]] for r_ in ramp_rows if r_["cls"] == nm and r_["unit"] in Wall])
            row["ramp_w_km_p10_p50_p90"] = [round(float(np.percentile(ws_, q)), 2) for q in (10, 50, 90)] if ws_.size else None
            Dg = S["top"][gi] - S["foot"][gi]
            Dg = Dg[np.isfinite(Dg)]
            row["drop_m_p10_p50_p90"] = [round(float(np.percentile(Dg, q)), 1) for q in (10, 50, 90)] if Dg.size else None
        # v2: what the extreme-after seam of the class is: kept sharp by the rule, a graded seam without room (the sea lies
        # closer than the ramp its drop asks: w0 (1 + W_VAR) > the outward room), a graded seam with room, or a seam not graded
        if not a.dry and not row["measured_only"]:
            em_ = ext_after & mi
            noroom_ = S["graded"] & S["narrowed"]
            g_ = S["graded"] & ~noroom_
            row["residual_after_by_cause"] = dict(kept_sharp=share(em_ & S["kept"], mi), graded_narrowed_no_room=share(em_ & noroom_, mi),
                                                   graded_shifted_room=share(em_ & g_ & (S["case"] == 1), mi),
                                                   graded_shifted_river=share(em_ & g_ & (S["case"] == 2), mi),
                                                   graded_in_place=share(em_ & g_ & (S["case"] == 0), mi),
                                                   not_graded=share(em_ & ~S["graded"] & ~S["kept"], mi))
            row["graded_placement_share"] = dict(in_place=share(S["graded"] & (S["case"] == 0) & mi, mi), shifted_room=share(S["graded"] & (S["case"] == 1) & mi, mi),
                                                 shifted_river=share(S["graded"] & (S["case"] == 2) & mi, mi), narrowed=share(noroom_ & mi, mi))
        per_class[nm] = row
    dz = (z.astype(np.float64) - z_in)
    # v2: the per-class gate covers the classes this run actually GRADES (>= 1 graded unit); a measured-only class (the
    # lone stamps; range + margin at --apron-frac 0) and a class with nothing to grade are reported beside it
    graded_cls = [nm for nm, v in per_class.items() if not v["measured_only"] and v["units_graded"] > 0]
    measured_not_graded = {nm: dict(extreme_share_before=v["extreme_share_before"], extreme_share_after=v["extreme_share_after"]) for nm, v in per_class.items() if v["measured_only"]}
    not_graded_below_keep = {nm: dict(extreme_share_before=v["extreme_share_before"], extreme_share_after=v["extreme_share_after"]) for nm, v in per_class.items()
                             if not v["measured_only"] and v["units_graded"] == 0}
    gates = dict(
        extreme_share_sheet_le_0p15=bool((share(ext_after, interior) or 0.0) <= 0.15),
        extreme_share_per_class_le_0p15={nm: bool((per_class[nm]["extreme_share_after"] or 0.0) <= 0.15) for nm in graded_cls},
        frozen_bit_exact=bool(np.array_equal(z[frozen], z_in[frozen])),
        protection_bit_exact=bool(np.array_equal(z[prot], z_in[prot])),
        water_lake_channel_bit_exact=bool(np.array_equal(z[water], z_in[water])),
        ceiling_zero_exceedance_changed=bool((z[changed] <= np.maximum(np.where(np.isfinite(ceil_out[changed]), ceil_out[changed], np.inf), z_in[changed]) + 1e-3).all()),
        field_ceiling_exceeded_only_on_lifted_cells=bool(((z > np.maximum(np.where(np.isfinite(ceil), ceil, np.inf), z_in) + 1e-3) & changed & ~(Lift > 0)).sum() == 0),
        drainage_no_new_closed_basin=bool(new_basins == 0),
        existing_spills_preserved=bool(not a.preserve_spill or raised_spill_cells==0),
        land_above_sea_changed=bool((z[changed & land] >= np.minimum(z_in[changed & land], np.float32(LAND_MIN_M)) - 1e-3).all()),
        lone_prominence_kept=bool(len(lone_fail) == 0),
        dry_or_null_bit_exact=bool(np.array_equal(z[~np.isfinite(Floor)], z_in[~np.isfinite(Floor)])) if (a.dry or not grade_units) else None)   # v5: outside the R106-4 patches
    gates["extreme_share_graded_classes_le_0p15"] = bool(all(gates["extreme_share_per_class_le_0p15"][nm] for nm in graded_cls))
    gates["graded_classes"] = graded_cls
    for r_ in ramp_rows:
        r_["name"] = gname.get(r_["sub"]) if r_["cls"] in (CLASS_NAME[C_ISLPLAT], CLASS_NAME[C_ISLV17]) else (
            rname.get(r_["sub"]) if r_["cls"] in (CLASS_NAME[C_RPLAT], CLASS_NAME[C_RROUGH]) else None)
    unit_rows = []
    for u in np.unique(S["unit"][interior]):
        mi = interior & (S["unit"] == u)
        Lk = float(S["len"][mi].sum())
        if Lk < 20.0 and not (S["extreme"] & mi).any():
            continue
        c = int(ucls[u])
        nm_ = gname.get(int(usub[u])) if c in (C_ISLPLAT, C_ISLV17) else (rname.get(int(usub[u])) if c in (C_RPLAT, C_RROUGH) else None)
        rr_ = next((r_ for r_ in ramp_rows if r_["unit"] == int(u)), None)
        unit_rows.append(dict(unit=int(u), cls=CLASS_NAME[c], sub=int(usub[u]), name=nm_, interior_seam_km=round(Lk, 1),
                              extreme_share_before=share(S["extreme"] & mi, mi), extreme_share_after=share(ext_after & mi, mi),
                              kept_sharp_share=share(S["kept"] & mi, mi), kept_stretches=None, graded=bool((S["graded"] & mi).any()),
                              ramp_w_km_p10_p50_p90=rr_["w_km_p10_p50_p90"] if rr_ else None, drop_m_p10_p50_p90=rr_["D_m_p10_p50_p90"] if rr_ else None,
                              changed_cells=rr_["changed_cells"] if rr_ else 0,
                              centre_yx=[int(np.median(ys[mi])), int(np.median(xs[mi]))]))
    unit_rows.sort(key=lambda r_: -r_["interior_seam_km"] * (r_["extreme_share_before"] or 0))
    # v3: THE PLACEMENT PER GRADED STRETCH (contiguous graded seam cells of one unit): which case applied, how far it shifted
    stretch_rows = []
    gs_ = np.nonzero(S["graded"])[0]
    CASE_NM = {0: "in place", 1: "shifted: water within reach", 2: "shifted: river along / toward the foot"}
    for u_ in np.unique(S["unit"][gs_]) if gs_.size else []:
        iu = gs_[S["unit"][gs_] == u_]
        y0_, x0_ = int(ys[iu].min()), int(xs[iu].min())
        mk_ = np.zeros((int(ys[iu].max()) - y0_ + 1, int(xs[iu].max()) - x0_ + 1), bool); mk_[ys[iu] - y0_, xs[iu] - x0_] = True
        lab_s, _ = ndimage.label(mk_, np.ones((3, 3), bool))
        ls_ = lab_s[ys[iu] - y0_, xs[iu] - x0_]
        c_ = int(ucls[u_])
        nm_ = gname.get(int(usub[u_])) if c_ in (C_ISLPLAT, C_ISLV17) else (rname.get(int(usub[u_])) if c_ in (C_RPLAT, C_RROUGH) else None)
        for k_ in np.unique(ls_):
            ik = iu[ls_ == k_]
            cs_ = np.bincount(S["case"][ik].astype(np.int64), minlength=3)
            sh_k = (S["a_s"][ik] - TOP_FRAC) * S["w0_s"][ik]
            stretch_rows.append(dict(unit=int(u_), cls=CLASS_NAME[c_], name=nm_, length_km=round(float(S["len"][ik].sum()), 1), cells=int(ik.size),
                                     case=CASE_NM[int(np.argmax(cs_))], cells_in_place=int(cs_[0]), cells_shifted_room=int(cs_[1]), cells_shifted_river=int(cs_[2]),
                                     narrowed_cells=int(S["narrowed"][ik].sum()),
                                     shift_km_p50_max=[round(float(np.nanmedian(sh_k)), 1), round(float(np.nanmax(sh_k)), 1)] if np.isfinite(sh_k).any() else None,
                                     a_over_w_p50=round(float(np.nanmedian(S["a_s"][ik])), 3) if np.isfinite(S["a_s"][ik]).any() else None,
                                     w_km_p50=round(float(np.nanmedian(S["w_s"][ik])), 1) if np.isfinite(S["w_s"][ik]).any() else None,
                                     river_km_p50=round(float(np.median(S["river"][ik])), 1) if np.isfinite(S["river"][ik]).any() else None,
                                     room_km_p50=round(float(np.median(S["room"][ik])), 1) if np.isfinite(S["room"][ik]).any() else None,
                                     extreme_after_share=round(float(S["len"][ik][ext_after[ik]].sum() / max(S["len"][ik].sum(), 1e-9)), 3),
                                     centre_yx=[int(np.median(ys[ik])), int(np.median(xs[ik]))]))
    stretch_rows.sort(key=lambda r_: -r_["length_km"])
    for r_ in place_rows:
        c_ = r_["cls"]
        r_["name"] = gname.get(r_["sub"]) if c_ in (CLASS_NAME[C_ISLPLAT], CLASS_NAME[C_ISLV17]) else (rname.get(r_["sub"]) if c_ in (CLASS_NAME[C_RPLAT], CLASS_NAME[C_RROUGH]) else None)
    gl_ = S["len"][gs_] if gs_.size else np.zeros(0)
    sv_ = (S["a_s"][gs_] - TOP_FRAC) * S["w0_s"][gs_] if gs_.size else np.zeros(0)
    sv_ = sv_[np.isfinite(sv_)]
    vf_ = [sum(r_.get(k_, 0) for r_ in clus_rows) + (pass2 or {}).get(k_, 0) for k_ in ("valleys_filled", "valleys_with_river_kept", "valley_fill_cells")]
    placement = dict(rule="v3: per graded seam cell the ramp stands in place (v2: a = w/3) where its outward reach fits FOOT_ROOM x min(room to water, "
                          "distance to the first river); else it shifts inward by the shortfall (a/w = 1 + fade - FOOT_ROOM x min / ((1 + W_VAR) w), "
                          "at most shift_max), the width (the grade) kept; narrowed only where the water is still within reach at shift_max. A river = an "
                          "input channel draining >= river_km2 that does not flow outward (cos < 0.5: along the foot or toward it) -- the ramp would dam it",
                     river_km2=a.river_km2, river_cos=RIVER_COS, shift_max=a.shift_max, foot_room=a.foot_room,
                     graded_seam_km=round(float(gl_.sum()), 1),
                     km_in_place=round(float(gl_[S["case"][gs_] == 0].sum()), 1) if gs_.size else 0.0,
                     km_shifted_room=round(float(gl_[S["case"][gs_] == 1].sum()), 1) if gs_.size else 0.0,
                     km_shifted_river=round(float(gl_[S["case"][gs_] == 2].sum()), 1) if gs_.size else 0.0,
                     km_narrowed=round(float(gl_[S["narrowed"][gs_]].sum()), 1) if gs_.size else 0.0,
                     shift_km_p50_p90_max=[round(float(np.percentile(sv_, q)), 1) for q in (50, 90)] + [round(float(sv_.max()), 1)] if sv_.size else None,
                     valley_fill=dict(rule=f"at a VALLEY SEAM (straight out, within the v2 ramp's outward part, the land rises again >= {VALLEY_RIM:g} x the drop above the foot: "
                                           f"an upland across the valley) a feature-side valley within the v2 band (w/3) that the full ramp would raise >= {VALLEY_MIN_M:g} m above "
                                           "its base-limited target is filled (v1) only when no river (>= river_km2) runs in it or on its rim; deeper than the band the feature side is only lowered",
                                      valley_seam_km=round(float(gl_[S["valley"][gs_]].sum()), 1) if gs_.size else 0.0,
                                      valley_seam_cells=int(S["valley"][gs_].sum()) if gs_.size else 0,
                                      valleys_filled=vf_[0], valleys_with_river_kept=vf_[1], cells_filled=vf_[2]),
                     per_unit=place_rows[:120], stretches=stretch_rows[:400], n_stretches=len(stretch_rows))
    # v2: the changes split by what made them -- the interior ramps (the foot raised, the rim rounded), the water-facing
    # patches (R106-4), the drainage repair / engine alone -- and the largest raise / lowering with where it lies
    change_split = {}
    wmask = np.isfinite(Floor)
    imask = (Ucell > 0) & ~wmask
    for nm_s, m_s in (("interior_ramps", changed & imask), ("water_patches", changed & wmask), ("repair_or_engine_only", changed & ~imask & ~wmask)):
        if m_s.any():
            d_s = dz[m_s]
            change_split[nm_s] = dict(cells=int(m_s.sum()), km2=round(float(m_s.sum()) * dy * dx, 1), raised=int((d_s > 0).sum()), lowered=int((d_s < 0).sum()),
                                      change_m_min_max=[round(float(d_s.min()), 1), round(float(d_s.max()), 1)],
                                      change_m_abs_p50_p90_p99=[round(float(np.percentile(np.abs(d_s), q)), 1) for q in (50, 90, 99)])
        else:
            change_split[nm_s] = dict(cells=0)
    largest = []
    if changed.any():
        for sgn, lab_ in ((1, "raised"), (-1, "lowered")):
            v_ = np.where(changed, sgn * dz, -np.inf)
            top_ = np.argpartition(v_.ravel(), -5)[-5:]
            for f_ in top_[np.argsort(-v_.ravel()[top_])]:
                y_, x_ = np.unravel_index(int(f_), dz.shape)
                if not np.isfinite(v_[y_, x_]) or v_[y_, x_] <= 0:
                    continue
                u_ = int(Ucell[y_, x_])
                largest.append(dict(kind=lab_, yx=[int(y_), int(x_)], change_m=round(float(dz[y_, x_]), 1), z_in=round(float(z_in[y_, x_]), 1), z_out=round(float(z[y_, x_]), 1),
                                    cell_class=CLASS_NAME.get(int(cc[y_, x_])), made_by="water patch" if wmask[y_, x_] else ("interior ramp" if u_ > 0 else "repair / engine"),
                                    graded_unit=u_ if u_ > 0 else None, graded_unit_class=CLASS_NAME.get(int(ucls[u_])) if u_ > 0 else None,
                                    ceiling_lift_m=round(float(liftf[y_, x_]), 1)))
    rep = dict(producer=Path(__file__).name, version=VERSION, slug=slug, date=str(date.today()), authority="R106-2 (the seam rule; the integrator's reading, extended to 2/5/10 km by the data)",
               inputs=dict(lem=lem.name, field=fld.name, partition=prt.name), seed=a.seed,
               seed_keys=dict(keep=[slug, VERSION, "keep", "<class>", "<group/region>", "<unit>"], front=[slug, VERSION, "front", "<class>", "<group/region>", "<unit>", "<octave>"],
                              calibration=[VERSION, "calibration", "colorado_plateau"]),
               seeds_schema=SS.SEED_SCHEMA, dry=bool(a.dry), keep_share=a.keep_share, engine_steps=a.engine_steps, apron_frac=a.apron_frac,
               cell_km=[round(dy, 4), round(dx, 4)], calibration=cal,
               constants=dict(radii_km=list(RADII_KM), half_disc=[HD_NR, HD_NA], min_valid=MIN_VALID, annulus_km=list(ANN_R_KM), annulus_deg=list(ANN_A_DEG),
                              drop=f"top = own-side p{TOP_Q:g}, foot = other-side p{FOOT_Q:g} over the half-annuli", top_band=TOP_BAND, water_km=WATER_KM, water_probe_km=WATER_PROBE_KM, water_reach_probes_km=list(WATER_REACH_PROBES_KM),
                              contract_membership=CONTRACT_MEM, plateau_kinds=list(PLATEAU_KINDS), gap_km=GAP_KM, top_frac=TOP_FRAC, w_var=W_VAR, texture_km=TEX_KM,
                              front_km=list(FRONT_KM), taper_w=TAPER_W, smooth_km=SMOOTH_KM, w_min_km=round(wmin, 2), w_max_km=W_MAX_KM, ramp_safety=RAMP_SAFETY,
                              engine=dict(kalp=ENG_KALP, D=ENG_D, dt=ENG_DT, acc_min_km2=ENG_ACC_MIN, k_clip=[0.5, 3.0], d_clip=[0.5, 2.0]),
                              frozen_classes=[CLASS_NAME[c] for c in FROZEN_CLASSES], front_classes=[CLASS_NAME[c] for c in FRONT_CLASSES],
                              fill_min_cells=FILL_MIN_CELLS, fill_depth_m=FILL_DEPTH, repair_passes=REPAIR_PASSES, restore_ring=RESTORE_RING, repair_first=a.repair, fill_lift=bool(a.fill_lift),
                              foot_room=a.foot_room, feature_side=a.feature_side, foot_base=bool(a.foot_base), base_km=BASE_KM, water_grade_cap=WATER_GRADE_CAP, carry_km2=a.carry_km2, carry_slope_m_per_km=CARRY_SLOPE, carry_hw_km=list(CARRY_HW_KM), breach_slope_m_per_km=BREACH_SLOPE, breach_hw_km=list(BREACH_HW_KM),
                              canyon_w_km=list(CANYON_W_KM), canyon_branches=list(CANYON_BRANCHES), plateau_near=PLATEAU_NEAR, ramp_fade=RAMP_FADE),
               sheet=dict(interior_seam_km=round(Li, 1), water_facing_km=round(float(S["len"][owner & S["wet"]].sum()), 1), water_facing_3km_only_km=round(float(S["len"][owner & S["wet3"]].sum()), 1),
                          interior_seam_km_under_3km_rule=round(float(S["len"][owner & ~S["wet3"]].sum()), 1), extreme_share_before_under_3km_rule=share(owner & ~S["wet3"] & (S["ratio"] > 1.0), owner & ~S["wet3"]),
                          extreme_share_before=share(S["extreme"], interior), extreme_share_after=share(ext_after, interior),
                          extreme_share_before_graded_classes=share(S["extreme"] & ~np.isin(S["cls"], meas_cls), interior & ~np.isin(S["cls"], meas_cls)),
                          extreme_share_after_graded_classes=share(ext_after & ~np.isin(S["cls"], meas_cls), interior & ~np.isin(S["cls"], meas_cls)),
                          measured_only_classes=[CLASS_NAME[c] for c in meas_cls],
                          kept_sharp_share=share(S["kept"], interior), cells_changed=int(changed.sum()), cells_raised=int((dz > 0).sum()), cells_lowered=int((dz < 0).sum()),
                          cells_changed_outside_stage_d_domain=int((changed & ~dom).sum()),
                          change_m_min_max=[round(float(dz.min()), 1), round(float(dz.max()), 1)] if changed.any() else [0.0, 0.0],
                          change_m_abs_p50_p90=[round(float(np.percentile(np.abs(dz[changed]), q)), 1) for q in (50, 90)] if changed.any() else [0.0, 0.0]),
               foot_room=dict(rule="v2: where water (or an R99 canyon trunk) lies straight out of a graded seam closer than its ramp's outward reach, the ramp narrows to w <= foot_room x the room / (1 + W_VAR) (its foot ends on land ~0.8 of the way to the coast; no new sea cliff); min w = w_min", foot_room=a.foot_room,
                              limited_seam_cells=int(sum(r_["limited_cells"] for r_ in foot_room_rows)), graded_seam_cells=int(sum(r_["of"] for r_ in foot_room_rows)),
                              per_unit=[r_ for r_ in foot_room_rows if r_["limited_cells"]][:80]),
               ramp_placement=placement,
               per_class=per_class, measured_not_graded=measured_not_graded, not_graded_below_keep=not_graded_below_keep, ramps=ramp_rows, clusters=clus_rows, grade_pass2=pass2, engine=eng_rows,
               authored_cliff_cells_skipped=int(arcs_skip.sum()) if arcs_skip is not None else None,   # v5
               water_facing_R106_4=dict(rule="R106-4: a water-facing cliff (a feature edge dropping to the sea or a lake: a water-facing seam whose step is extreme, or a coast whose inland step to the water level is extreme; fjord water, channels, mountain stamps and fjord uplands excluded) of 50-250 km continuous length takes 5% graded, 250 km or more 10%, as seeded contiguous patches alternating CANYON (a graded valley 2-6 km wide through the cliff, its floor at the natural grade, a dendritic head; the mouth width counts) and GENTLE (a cut-back grade down to the water at the natural grade, w = D / G_nat)",
                                        g_natural=cal["G_natural_10_90"], patch_forms={f_: sum(1 for p_ in wf["patches"] if p_["form"] == f_) for f_ in ("canyon", "gentle")},
                                        patches=[dict(cliff=p_.get("cliff"), form=p_["form"], along_cliff_km=p_["length_km"], width_km=p_.get("width_km"), gentle_w_km=p_.get("w_km"),
                                                      mouth_yx=[int(wf["ys"][p_["centre"]]), int(wf["xs"][p_["centre"]])], canyon=p_.get("canyon")) for p_ in wf["patches"]][:600],
                                        shares=[list(v_) for v_ in SG_WATER_SHARE], seam_cliff_cells=wf["n_seam_cells"], coast_cliff_cells=wf["n_coast_cells"], coastal_cells_checked=wf["coast_cells_checked"],
                                        cliffs_all=wf.get("n_cliffs_all", 0), cliffs_ge_50km=wf.get("n_cliffs_ge_50km", 0), cliff_km_under_50=wf.get("cliff_km_under_50", 0.0),
                                        cliffs=sorted(wf["cliffs"], key=lambda c_: -c_["length_km"])[:200], graded_km=round(sum(c_["graded_km"] for c_ in wf["cliffs"]), 1),
                                        grade=wf.get("grade_rows", []), cells_changed=int(sum(r_["changed_cells"] for r_ in wf.get("grade_rows", [])))),
               lone_stamps_near_grade=dict(count=len(lone_rows), prominence_fell_below_min=len(lone_fail), failures=lone_fail[:50], ring_km=LONE_RING_KM, min_prominence_m=LONE_PROM_M,
                                           prominence_change_m_min_p50=[round(float(min(r_["prominence_after_m"] - r_["prominence_before_m"] for r_ in lone_rows)), 1), round(float(np.median([r_["prominence_after_m"] - r_["prominence_before_m"] for r_ in lone_rows])), 1)] if lone_rows else None),
               drainage_repair=dict(zones=len(rep_rows), passes=max([r_.get("pass", 0) for r_ in rep_rows] or [0]), **{k_: sum(r_[k_] for r_ in rep_rows) for k_ in ("new_basins", "breached", "filled_basins", "lowered_px", "widened_px", "filled_px", "restored_basins", "restored_px")}),
               fill_test=dict(new_closed_basins=new_basins, largest_new_px=largest_new, zones=len(fill_rows), zones_with_new=[r_ for r_ in fill_rows if r_["new_basins"]][:50]),
               ceiling_lift=dict(rule="v2: a cell the grade raises above its field ceiling lifts the ceiling to its new height (the foot rises to the ramp; no cut-back); lift = max(0, z - max(field ceiling, input))",
                                 cells=int(lifted_m.sum()), lift_m_p50_p90_max=[round(float(np.percentile(liftf[lifted_m], q)), 1) for q in (50, 90)] + [round(float(liftf[lifted_m].max()), 1)] if lifted_m.any() else None,
                                 per_graded_unit=lift_rows[:80]),
               island_plateau_cover=dict(rule=f"per contract island: the share of the island's land (the land components holding its contract cells) at >= {PLATEAU_NEAR} x the contract level, before / after; R100-3 target 30-60%",
                                         islands=island_rows),
               change_split=change_split, largest_changes=largest, units_top=unit_rows[:80], gates=gates, seconds=None, log=log)
    del dz
    # ---- outputs (the drop-in folder)
    out.mkdir(parents=True)
    if dbg:
        y0_, y1_, x0_, x1_ = dbg["window"]
        np.savez_compressed(out / f"{slug}_seam_debug_window.npz", final=z[y0_:y1_, x0_:x1_], **dbg)
    sbr2_rep = None
    if a.stamp_upland_seam is not None:   # v7 (R129/D47, builder_D47FIX): off = v6 bit-exact (this whole block never runs)
        sbr2_cfg = parse_stamp_upland_seam_set(a.stamp_upland_seam)
        sbr2_upl_type = F["upl_type"][sw] if "upl_type" in F.files else np.zeros((H, W), np.uint8)
        sbr2_z_before = z.copy()
        z, sbr2_mask, sbr2_info = stamp_upland_grade(z, cls, sbr2_upl_type, land, frozen, dy, dx, sbr2_cfg)
        sbr2_adj = max(1, int(round(sbr2_cfg["adj_px"]))) if sbr2_cfg["adj_px"] > 0 else 1
        sbr2_near_upl = np.isin(cls, (4, 5)) & ndimage.binary_dilation(sbr2_upl_type != 0, np.ones((3, 3), bool), sbr2_adj)
        sbr2_sel = np.nonzero(interior & sbr2_near_upl[ys, xs] & np.isin(S["cls"], FRONT_CLASSES))[0]
        if sbr2_sel.size:
            sbr2_ds_after = steps_scan(z, U, land, frontmask, ys[sbr2_sel], xs[sbr2_sel], ny[sbr2_sel], nx[sbr2_sel], dy, dx, front_seam=front[sbr2_sel])
            sbr2_ratio_after = np.where(np.isfinite(sbr2_ds_after), sbr2_ds_after / Tmat[sbr2_sel], 0.0).max(1)
            sbr2_extreme_after = sbr2_ratio_after > 1.0
            sbr2_extreme_before = S["extreme"][sbr2_sel]
            sbr2_L = float(S["len"][sbr2_sel].sum())
            sbr2_by_class = {}
            for c_ in FRONT_CLASSES:
                cm_ = S["cls"][sbr2_sel] == c_
                if not cm_.any():
                    continue
                Lc_ = float(S["len"][sbr2_sel][cm_].sum())
                sbr2_by_class[CLASS_NAME[c_]] = dict(seam_km=round(Lc_, 1),
                    extreme_share_before=round(float(S["len"][sbr2_sel][cm_ & sbr2_extreme_before].sum()) / Lc_, 4) if Lc_ > 0 else None,
                    extreme_share_after=round(float(S["len"][sbr2_sel][cm_ & sbr2_extreme_after].sum()) / Lc_, 4) if Lc_ > 0 else None)
            sbr2_rep = dict(enabled=True, config=sbr2_cfg,
                note="R129/D47 builder_D47FIX: a standalone grade of the UPLAND side of the stamp-to-upland seam toward the stamp\'s own frozen edge (see the module docstring on why this is not threaded through grade_cluster); reported separately, NOT folded into gates[\'extreme_share_graded_classes_le_0p15\'] or per_class/graded_cls",
                boundary_cells=int(sbr2_sel.size), seam_km=round(sbr2_L, 1),
                extreme_share_before=round(float(S["len"][sbr2_sel][sbr2_extreme_before].sum()) / sbr2_L, 4) if sbr2_L > 0 else None,
                extreme_share_after=round(float(S["len"][sbr2_sel][sbr2_extreme_after].sum()) / sbr2_L, 4) if sbr2_L > 0 else None,
                by_class=sbr2_by_class, grade_info=sbr2_info, cells_changed=int((z != sbr2_z_before).sum()),
                frozen_bit_exact=bool(np.array_equal(z[frozen], z_in[frozen])))
        else:
            sbr2_rep = dict(enabled=True, config=sbr2_cfg, grade_info=sbr2_info, boundary_cells=0,
                           note="no interior stamp(cls4/5)-to-upland boundary cells found on FRONT_CLASSES units")
        del sbr2_z_before
        print("v7 stamp-upland-seam (D47/R129):", {k_: v_ for k_, v_ in sbr2_rep.items() if k_ not in ("by_class",)}, flush=True)
    rep["stamp_upland_seam_v7"] = sbr2_rep
    if native is not None:
        rep["input_descent_repair"] = bool(a.input_descent)
        rep["spill_preservation"] = dict(enabled=bool(a.preserve_spill),raised_spill_cells=raised_spill_cells)
        rep["native_floor_constraints"] = native_floor_summary
        rep["native_source"] = native["summary"]
        rep["native_source_gates"] = SOURCE.check_native_downstream(native, z_in, z)
        rep["input_height_override"] = a.input_heights
    if a.require_joins and not all(v for v in gates.values() if isinstance(v, bool)):
        rep["status"] = "QUALIFICATION_FAILED_NO_TERRAIN_PUBLISHED"
        rep["seconds"] = time.perf_counter() - t0
        (out / "seam_grade_report.json").write_text(json.dumps(rep, indent=1,
            default=lambda o:o.tolist() if hasattr(o,"tolist") else str(o)), encoding="utf8")
        raise SystemExit("Seam qualification gate failed; report retained, terrain not published")
    np.save(out / f"{slug}_seam_graded.npy", z)
    try:
        if a.link_mode == "hardlink":
            os.link(out / f"{slug}_seam_graded.npy", out / f"{slug}_lem.npy")
        else:
            shutil.copyfile(out / f"{slug}_seam_graded.npy", out / f"{slug}_lem.npy")
    except OSError:
        shutil.copyfile(out / f"{slug}_seam_graded.npy", out / f"{slug}_lem.npy")
    dom_out = dom | changed
    np.save(out / f"{slug}_lem_domain.npy", dom_out)
    # v2: the per-seam-cell table (review / audit): position, normal, unit, class, interior, extreme before / after, kept,
    # graded, the outward room to water (km), the ramp width asked / used (km), the drop (m), the step ratios before / after
    np.savez_compressed(out / f"{slug}_seam_cells.npz", ys=ys.astype(np.int32), xs=xs.astype(np.int32), ny=ny.astype(np.float32), nx=nx.astype(np.float32),
                        unit=S["unit"].astype(np.int32), cls=S["cls"].astype(np.int16), owner=owner, interior=interior, water_facing=owner & S["wet"],
                        extreme_before=S["extreme"], extreme_after=ext_after, kept=S["kept"], graded=S["graded"], room_km=S["room"].astype(np.float32),
                        w_asked_km=S["w0_s"].astype(np.float32), w_used_km=S["w_s"].astype(np.float32), drop_m=(S["top_s"] - S["foot_s"]).astype(np.float32),
                        ratio_before=S["ratio"].astype(np.float32), ratio_after=ratio_a.astype(np.float32), length_km=S["len"].astype(np.float32),
                        placement_case=S["case"], narrowed=S["narrowed"], valley_seam=S["valley"], river_km=S["river"].astype(np.float32), a_over_w=S["a_s"].astype(np.float32),
                        shift_km=((S["a_s"] - TOP_FRAC) * S["w0_s"]).astype(np.float32))
    np.savez_compressed(out / f"{slug}_seam_ceiling_lift.npz", lift=liftf, lifted=lifted_m, ceiling_lifted=np.where(lifted_m, z, np.nan).astype(np.float32))
    passed = []
    for fn in (f"{slug}_lem_start.npy", f"{slug}_lem_raw.npy", "pass_frame_v19.npz", "pass_ramp_v24.npz", "pass_routes_v19.json"):
        src = lem / fn
        if src.exists():
            mode = a.link_mode
            try:
                if mode == "hardlink":
                    os.link(src, out / fn)
                else:
                    shutil.copyfile(src, out / fn)
            except OSError:
                shutil.copyfile(src, out / fn); mode = "copy"
            passed.append(dict(file=fn, mode=mode))
    zs0 = np.load(lem / f"{slug}_lem_start.npy", mmap_mode="r")
    rep["dropin"] = dict(written=[f"{slug}_seam_graded.npy", f"{slug}_lem.npy (= the graded surface)",
                                  f"{slug}_lem_domain.npy (the Stage D domain + {int((changed & ~dom).sum())} changed cells outside it)",
                                  "report.json (the Stage D report verbatim + seam_grade_v3 + seam_grade_source_lem)", f"{slug}_seam_ceiling_lift.npz (the per-cell ceiling lifts)", f"{slug}_seam_cells.npz (the per-seam-cell table)", "seam_grade_report.json"],
                         passed_unchanged=passed,
                         driver_held_gate_on_new_domain=bool(np.array_equal(z[~dom_out], np.asarray(zs0)[~dom_out])))
    del zs0
    crops = list(a.crop)
    if a.auto_crops > 0 and not a.dry:
        side = int(min(H, W, max(200, round(AUTO_CROP_KM / step))))

        def _crop(nm_, cy_, cx_):
            y0_ = int(np.clip(cy_ - side // 2, 0, max(0, H - side))); x0_ = int(np.clip(cx_ - side // 2, 0, max(0, W - side)))
            return f"{nm_}:{y0_}:{x0_}:{side}:{side}"
        for r_ in sorted(ramp_rows, key=lambda r_: -r_["graded_cells"])[:max(0, a.auto_crops - 1)]:
            gi_ = np.nonzero(S["graded"] & (S["unit"] == r_["unit"]))[0]
            gi_ = gi_[[int(np.argmax(S["ratio"][gi_]))]]      # centred on the unit's most extreme graded seam cell
            nm_ = "auto_" + "".join(ch_ if ch_.isalnum() else "_" for ch_ in (CLASS_NAME[int(ucls[r_["unit"]])] + "_" + str(r_.get("name") or r_["unit"])))
            crops.append(_crop(nm_, int(np.median(ys[gi_])), int(np.median(xs[gi_]))))
        wc_ = [c_ for c_ in wf["cliffs"] if c_["graded_km"] > 0]
        if wc_:
            c_ = max(wc_, key=lambda c_: c_["length_km"])
            gw_ = np.nonzero(wf["graded"] & (wf["cid"] == c_["cliff"]))[0]
            crops.append(_crop(f"auto_watercliff_{int(c_['length_km'])}km", int(wf["ys"][gw_[len(gw_) // 2]]), int(wf["xs"][gw_[len(gw_) // 2]])))
        # v2: the largest canyon patch and the largest gentle patch, each on a PATCH_CROP_KM panel
        pside = int(min(H, W, max(80, round(PATCH_CROP_KM / step))))
        for f_ in ("canyon", "gentle"):
            pp_ = [p_ for p_ in wf["patches"] if p_["form"] == f_]
            if pp_:
                key_ = (lambda p_: (p_.get("canyon") or {}).get("changed_cells", 0)) if f_ == "canyon" else (lambda p_: p_["length_km"])
                p_ = max(pp_, key=key_)
                cy_, cx_ = int(wf["ys"][p_["centre"]]), int(wf["xs"][p_["centre"]])
                y0_ = int(np.clip(cy_ - pside // 2, 0, max(0, H - pside))); x0_ = int(np.clip(cx_ - pside // 2, 0, max(0, W - pside)))
                crops.append(f"auto_patch_{f_}_cliff{p_.get('cliff')}:{y0_}:{x0_}:{pside}:{pside}")
        rep["auto_crops"] = crops[len(a.crop):]
    rep["plates"] = make_plates(out, slug, z_in, z, S, interior, ext_after, water, dy, dx, crops, cal, rep, wf)
    rep["seconds"] = round(time.perf_counter() - t0, 1)
    enc = lambda o: o.tolist() if hasattr(o, "tolist") else str(o)
    rd = dict(rep_d)
    rd["seam_grade_v3"] = rep
    rd["seam_grade_source_lem"] = lem.name
    (out / "report.json").write_text(json.dumps(rd, indent=1, default=enc), encoding="utf-8")
    (out / "seam_grade_report.json").write_text(json.dumps(rep, indent=1, default=enc), encoding="utf-8")
    if getattr(a, "plateau_core_guard", 0.0):   # C2 (R121-3): the per-plateau width cap, to bound B's --support-taper
        (out / f"{slug}_plateau_width_cap.json").write_text(json.dumps(dict(
            slug=slug, plateau_core_guard=a.plateau_core_guard, rule="ramp inward reach a and band0 <= guard x plateau width",
            units=_MI_GUARD_ROWS), indent=1, default=enc), encoding="utf-8")
    say(f"wrote {out}; gates " + json.dumps({k_: v_ for k_, v_ in gates.items() if k_ != "extreme_share_per_class_le_0p15"}))


from l3_seam_grade_v12 import _d8_receivers_nb, _accumulate_nb

if __name__ == "__main__":
    main()
