#!/usr/bin/env python3
"""l3_fjord_extension_v1.py -- R117-1: the fjord rule on every fjord coast (Agent F, 2026-10-02; PROPOSED for installation
in v3_new_world/modeling/scripts/). Supersedes the two-mouth design (l3_fjord_mouth_v1, R116-4) for LP's two R13 fjords,
which are opened here under the same rule.

    python l3_fjord_extension_v1.py --slug lp \
        --heights ../intermediates/rf1/drainage_integrity_20261001_b1_cc_lp/lp_elev_integrity.npy \
        --partition partition_20261001_b1_cc_lp --fjord-regions fjord_regions_20260926_v2_lp \
        --field ../intermediates/rf1/uplift_field_20260927_v2_lp --expect-r13 2 \
        --out ../intermediates/rf1/fjord_extension_<tag>_lp --out-partition ../intermediates/rf1/partition_<tag>_lp
        [--dry-count] [--only-window Y0 Y1 X0 X1] [--max-windows 8] [--r13-mouth-depth-m 170]

THE RULE (AUTHORED: R117-1 and the medium package's AUTHOR_REQUEST.txt with its three follow-ups; [PROPOSED] marked)
 1. WHERE. The shore of the existing fjord country: land cells of the sheet's fjord regions (c1_fjord_regions_v*, R94/R95/
    R104-6) 8-adjacent to sea or fjord water (cls 0 / 1). Lake (2) and authored-channel (3) shores are not the fjord coast.
 2. CANDIDATES. The computed valleys of the surface itself: steepest-descent D8 drainage on the integrity surface (priority-
    flood conditioned, the sheet's physical metric per cell: cearoi_s12_sheet_geom_v3 kernel frame), sinks = all water + the
    integrity pass's sanctioned sinks. A candidate is a MOUTH: a fjord-country shore cell whose receiver is sea / fjord water
    that is (or, on LP, becomes) ocean-connected. Its SIZE is the drainage area of the whole tributary system above it (km2,
    AUTHORED: "accounting for the tributary system"). Eligibility [PROPOSED]: area >= --a-min-km2; the lower valley incised:
    the median paired-shoulder incision over the first --l-eval-km of the trunk >= --incision-min-m (shoulders: the highest
    ground within --r-shoulder-km on EACH side of the thalweg, perpendicular to it; incision = the lower shoulder - thalweg);
    the mouth cell not protected; one candidate per valley: a mouth within --shore-sep-km of a larger eligible mouth is merged
    into it. Upstream branches never count as candidates (one system = one candidate).
 3. SELECTION (AUTHORED 40% by count, biased to the larger): K = floor(0.4 N + 0.5) of the N eligible, weighted sampling
    without replacement (Efraimidis-Spirakis): w = (A / median A) ^ --size-beta [PROPOSED 0.5], u from the project seed and
    the mouth's persistent identity (cearoi_seeds_v1), the K smallest -ln(u) / w. Frozen before any carving; per sheet.
 4. THE TREE. From the mouth, upstream along the D8 donors: the larger-area donor continues the branch, every other donor with
    area >= --a-branch-km2 [PROPOSED: the resolved valley scale] starts a branch at the fork. No second lottery: every branch of
    a selected system is treated.
 5. THE BED (AUTHORED). Depth at the mouth centre 100 m below the water surface (sea level 0). Upstream the depth decreases
    continuously by 5 m per lambda km, lambda in [8, 15] km: d(s) = 100 - 5 s / lambda, s = the physical thalweg distance from
    the mouth (km). Each branch inherits the depth at its fork (s continues; NO reset). lambda per system [PROPOSED]: seeded
    uniform in [8, 15], one value for the whole system. A branch STOPS where the valley ends (no donor >= --a-branch-km2: the
    valley head; or a protected / lake-guard cell ahead) or where d reaches 0 (the bed at sea level); a short valley is never
    extended. Bed = -d. The ledger records every station (s, depth, width, incision) and the termination reason.
 6. THE CROSS-SECTION. The water width at a station = the canyon width there: the span, perpendicular to the thalweg, of the
    ground below thalweg + 0.5 x incision (the half-depth width) [PROPOSED reading of "the width of the canyon"]; at the MOUTH
    it is the mouth width (AUTHORED: "the width of the canyon that was selected"), unsmoothed; upstream a running median over 5
    stations. AUTHORED section: U-shaped with a sharp floor, the depth growing from each shore by 10% of the local maximum
    depth per 10 m, reaching the maximum 100 m from the shore. At the sheets' 0.3-2.4 km cells the walls are inside one cell,
    so the native grid stores a FLAT-FLOORED, STEEP-WALLED section (every water cell takes the depth of its nearest station)
    and the ledger records the wall rule for the marine / render stages.
 7. WATER IDENTITY. New water = sea, FJORD class (cls 1), lake / valley / corridor ids 0, height 0.0 (the sea value of the
    height files), 4-connected to the main ocean through its mouth (diagonal D8 steps get an orthogonal connector cell).
    Land pockets enclosed by the new water and smaller than POCKET_MAX cells join the water (no hidden islets).
 8. GRADE (AUTHORED "the land graded back"): per system, l3_fjord_mouth_v1.grade_mouth (the proven R116-4 grade): the
    gradable land (hill, valley, margin, plain) within reach D of the new water is lowered toward the sheet's natural fjord-
    coast profile (the fjord-region land's height vs distance to water, quantile noise, texture kept), D = the profile's rise
    distance clipped to 1-3 x the system's mouth width; only lowering, land >= 1 m.
 9. THE 1,100 m RULE (R107-7, R108-1): the new shores collapse to the illiriac limit with a 35-degree talus, exactly the
    l3_sea_cliff_collapse_v1 algorithm (its kernel), run on each change window; seeds = land 8-adjacent to the new water above
    1,100 m.
10. LP's R13 FJORDS (R116-4, R117-1, R119-3): each enclosed fjord body is opened at its shortest usable crossing
    (l3_fjord_mouth_v1.find_crossings); the mouth takes the fjord's NATURAL WIDTH AT THE CROSSING (the body's span
    perpendicular to the crossing, measured 0.5-3 km inside the body, median); the channel bed is --r13-mouth-depth-m
    [R119-3 integrator decision, default 170 m] below the water surface -- NOT the R117-1 -100 m mouth rule, which the
    rest of the fjord extensions keep unchanged -- and the ledger carries the R117-6 sill contract (170 m) for the
    marine stage; the same grade and collapse.
11. WINDOWS AND SPLICE (D29): the changes are clustered into <= --max-windows windows; each window's heights are written for
    l3_drainage_integrity_v4 --origin; l3_clip_coast_splice_v2 reads report.json (zones: k = window k's zone, 255 = new
    water) and takes each window's result only inside its zone; every other cell is the base generation's, bit for bit.

GATES (refused if red; the ledger's "gates"): selection count = floor(0.4 N + 0.5); every selected mouth station's bed = -100;
every station's depth = 100 - 5 s / lambda with lambda in [8, 15] (the rise 0.333-0.625 m/km); every branch starts at its
fork's depth (no reset); every new-water cell 4-connected to the main ocean (with the R13 bodies); new shore <= 1,100 m above
the water; heights changed only in the zones and the new water, the partition only on the new water; lakes and authored
channels bit-exact and no new lake-sea contact; land never raised; locked classes untouched by the carve and the grade; new
water at the sea value; no new land fragment below MIN_FRAGMENT_CELLS.

OUTPUTS (--out): <slug>_elev_fjordext.npy; <slug>_fjordext_bed.npy (float32 bed elevation m on the new water, NaN elsewhere);
<slug>_fjordext_zones.npy (uint8); <slug>_window_<id>.npy; fjord_extension.json (THE LEDGER: every candidate with id, mouth,
width, system size, selected or not, its branch tree with depths and terminations, the area to water and the marine
connector record); report.json (the splice interface + gates + summary); candidates.npz (plate support). --out-partition: the
partition generation (the new water cls 1). --dry-count: candidates, selection and trees only (no arrays, no partition).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from collections import deque
from datetime import date
from pathlib import Path

import numpy as np
from numba import njit
from scipy import ndimage

_PARENTS = Path(__file__).resolve().parents
_CAND = _PARENTS[3] if len(_PARENTS) > 3 else Path(__file__).resolve().parent
PROJECT = _CAND if (_CAND / "v3_new_world").exists() else Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
if str(SCRIPTS) not in sys.path:
    sys.path.append(str(SCRIPTS))
import cearoi_seeds_v1 as SS  # noqa: E402
import cearoi_s12_sheet_geom_v3 as G3  # noqa: E402
import l3_fjord_mouth_v1 as FM  # noqa: E402  (find_crossings, build_channel, grade_mouth, mouth_record: the R116-4 pieces)
import l3_sea_cliff_collapse_v1 as SCC  # noqa: E402  (the R108-1 collapse kernel: _frame, _evaluate, cliff_tops)

SEED = 20260918
SCHEMA = "r117_1_fjord_extension_v1"
# ---- AUTHORED (R117-1; AUTHOR_REQUEST.txt + follow-ups 1-3) ----------------------------------------------------------------
FRAC = 0.4                      # 40% of the eligible by count
MOUTH_DEPTH_M = 100.0           # the mouth centre, below the water surface
RISE_M = 5.0                    # the depth decreases 5 m per LAMBDA km
LAMBDA_KM = (8.0, 15.0)
WALL_RULE = dict(rule="U-shaped, sharp floor: from each shore the depth increases by 10% of the local maximum depth per 10 m "
                      "of distance, reaching the maximum depth 100 m from the shore",
                 depth_at_m_from_shore="d(x) = d_max * min(1, 0.10 * floor-free x / 10 m) = d_max * min(1, x / 100 m)",
                 native_storage="flat floor at d_max over every new-water cell (the 100 m walls are inside one 0.3-2.4 km cell)")
R13_SILL_M = 170.0              # R117-6 (ADQ-186 a): the R13 fjord-mouth sill depth (the marine stage realizes it)
R13_MOUTH_DEPTH_DEFAULT_M = 170.0  # R119-3 (integrator decision): LP's two R13 mouths' CARVED floor depth, below the
#                                    water surface; default = CLI --r13-mouth-depth-m; the R117-1 fjords keep -100 m
#                                    (MOUTH_DEPTH_M, authored, unaffected)
LIMIT_M, TALUS_DEG = 1100.0, 35.0   # R107-7 / R108-1
# ---- [PROPOSED] defaults (the plates show them; the ledger records them) -------------------------------------------------
A_MIN_KM2 = 1500.0              # eligibility: drainage area at the mouth (the major valley systems; the sensitivity table: plates)
INCISION_MIN_M = 100.0          # eligibility: median paired-shoulder incision over the lower valley (the medium package's pilot default)
L_EVAL_KM = 15.0                # the lower valley reach the incision is measured on
A_BRANCH_KM2 = 200.0            # a branch / the valley continues while the drainage area >= this (the tributary-trough scale)
SHORE_SEP_KM = 3.0              # one candidate per valley: mouths closer than this along the shore merge into the larger
SIZE_BETA = 0.5                 # w = (A / median A) ^ beta
R_SHOULDER_KM = 6.0             # the shoulder search half-width
WIDTH_FRAC = 0.5                # the canyon width at thalweg + 0.5 x incision
WIDTH_MEDIAN_N = 5
# ---- fixed engineering constants -------------------------------------------------------------------------------------------
EPS_FILL_M = 0.002
LOCKED = (4, 5, 7, 9, 10)       # range, lone, authored pass, pass corridor, rift: never carved, never graded (as R116-4)
GRADABLE = FM.GRADABLE          # hill, valley, margin, plain
LAKE_GUARD = 3                  # no new water within this many cells (8-neighbour) of a lake / authored channel
MIN_FRAGMENT_CELLS = 20         # a new land component smaller than this is an islet (the no-islet gate flags it)
POCKET_MAX = MIN_FRAGMENT_CELLS  # a newly-cut-off land blob of < this many cells inside the new water joins it, so no
#                                 islet below the gate threshold survives (the old_sz > sz test still keeps real islands)
ZONE_PAD = 3
WIN_PAD = 16
MAX_WINDOWS = 12
MAX_STATIONS = 20000
S4 = ndimage.generate_binary_structure(2, 1)
S8 = np.ones((3, 3), bool)
DY = np.array([-1, -1, -1, 0, 0, 1, 1, 1], np.int64)
DX = np.array([-1, 0, 1, -1, 1, -1, 0, 1], np.int64)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()


def resolve(name):
    p = Path(name)
    return p if p.exists() else RF / name


# ============================================================================================================================
# kernels: the conditioned drainage (priority flood + steepest descent in the physical metric + area accumulation)
# ============================================================================================================================
@njit(cache=True)
def _hpush(hz, hi, n, z, idx):
    i = n
    hz[i] = z
    hi[i] = idx
    while i > 0:
        p = (i - 1) >> 1
        if hz[p] > hz[i] or (hz[p] == hz[i] and hi[p] > hi[i]):
            tz = hz[p]; hz[p] = hz[i]; hz[i] = tz
            ti = hi[p]; hi[p] = hi[i]; hi[i] = ti
            i = p
        else:
            break
    return n + 1


@njit(cache=True)
def _hpop(hz, hi, n):
    z = hz[0]
    idx = hi[0]
    n -= 1
    hz[0] = hz[n]
    hi[0] = hi[n]
    i = 0
    while True:
        l = 2 * i + 1
        r = l + 1
        m = i
        if l < n and (hz[l] < hz[m] or (hz[l] == hz[m] and hi[l] < hi[m])):
            m = l
        if r < n and (hz[r] < hz[m] or (hz[r] == hz[m] and hi[r] < hi[m])):
            m = r
        if m == i:
            break
        tz = hz[m]; hz[m] = hz[i]; hz[i] = tz
        ti = hi[m]; hi[m] = hi[i]; hi[i] = ti
        i = m
    return z, idx, n


@njit(cache=True)
def flood_fill(z, seed, eps):
    """Priority-flood epsilon fill (Barnes 2014) from the seed cells (all water + sanctioned sinks); float32."""
    H, W = z.shape
    N = H * W
    zr = z.ravel()
    sd = seed.ravel()
    zf = zr.copy()
    closed = np.zeros(N, np.uint8)
    hz = np.empty(N, np.float32)
    hi = np.empty(N, np.int32)
    hn = 0
    for c in range(N):
        if sd[c]:
            closed[c] = 1
    for y in range(H):
        for x in range(W):
            c = y * W + x
            if sd[c] == 0:
                continue
            for d in range(8):
                ny = y + DY[d]
                nx = x + DX[d]
                if ny >= 0 and ny < H and nx >= 0 and nx < W and sd[ny * W + nx] == 0:
                    hn = _hpush(hz, hi, hn, zf[c], c)
                    break
    while hn > 0:
        zc, c, hn = _hpop(hz, hi, hn)
        cy = c // W
        cx = c % W
        for d in range(8):
            ny = cy + DY[d]
            nx = cx + DX[d]
            if ny < 0 or ny >= H or nx < 0 or nx >= W:
                continue
            n_ = ny * W + nx
            if closed[n_]:
                continue
            closed[n_] = 1
            zn = zf[n_]
            if zn <= zc + eps:
                zn = zc + eps
            zf[n_] = zn
            hn = _hpush(hz, hi, hn, zn, n_)
    return zf.reshape(H, W)


@njit(cache=True)
def steepest_receivers(zf, seed, geo):
    """Steepest-descent D8 receivers on the conditioned surface, each direction's physical length at the cell (the S12 frame of
    l3_sea_cliff_collapse_v1._frame / l3_drainage_integrity_v4._step_m). Seeds: -1."""
    H, W = zf.shape
    recv = np.full(H * W, -1, np.int32)
    for y in range(H):
        for x in range(W):
            c = y * W + x
            if seed[y, x]:
                continue
            a00, a01, a10, a11 = SCC._frame(float(y), float(x), geo)
            zc = zf[y, x]
            best = -1.0
            bn = -1
            for d in range(8):
                ny = y + DY[d]
                nx = x + DX[d]
                if ny < 0 or ny >= H or nx < 0 or nx >= W:
                    continue
                zn = zf[ny, nx]
                if zn >= zc:
                    continue
                vy = a00 * DY[d] + a01 * DX[d]
                vx = a10 * DY[d] + a11 * DX[d]
                s = (zc - zn) / np.sqrt(vy * vy + vx * vx)
                if s > best:
                    best = s
                    bn = ny * W + nx
            recv[c] = bn
    return recv


@njit(cache=True)
def accumulate(recv, seed, geo, H, W):
    """Drainage area (km2) by a topological (Kahn) pass; the cell area = |det| of the native frame."""
    N = H * W
    indeg = np.zeros(N, np.uint8)
    for c in range(N):
        r = recv[c]
        if r >= 0:
            indeg[r] += 1
    acc = np.zeros(N, np.float32)
    for y in range(H):
        for x in range(W):
            if seed[y, x]:
                continue
            a00, a01, a10, a11 = SCC._frame(float(y), float(x), geo)
            acc[y * W + x] = abs(a00 * a11 - a01 * a10)
    q = np.empty(N, np.int32)
    qt = 0
    for c in range(N):
        if indeg[c] == 0:
            q[qt] = c
            qt += 1
    qh = 0
    while qh < qt:
        c = q[qh]
        qh += 1
        r = recv[c]
        if r >= 0:
            acc[r] += acc[c]
            indeg[r] -= 1
            if indeg[r] == 0:
                q[qt] = r
                qt += 1
    return acc


@njit(cache=True)
def step_km(y0, x0, y1, x1, geo):
    a00, a01, a10, a11 = SCC._frame(0.5 * (y0 + y1), 0.5 * (x0 + x1), geo)
    dy = y1 - y0
    dx = x1 - x0
    vy = a00 * dy + a01 * dx
    vx = a10 * dy + a11 * dx
    return np.sqrt(vy * vy + vx * vx)


@njit(cache=True)
def xsection(z, dry, geo, y, x, ddy, ddx, rsh, frac):
    """The paired-shoulder cross-section at thalweg cell (y, x), the thalweg running along the index direction (ddy, ddx):
    (incision m, half-width left km, half-width right km, shoulder left m, shoulder right m, perp index-per-km py, px,
    cell extent across km). A side ends at water or the frame edge."""
    H, W = z.shape
    a00, a01, a10, a11 = SCC._frame(float(y), float(x), geo)
    v0 = a00 * ddy + a01 * ddx
    v1 = a10 * ddy + a11 * ddx
    nv = np.sqrt(v0 * v0 + v1 * v1)
    if nv <= 0:
        v0, v1 = 1.0, 0.0
    else:
        v0 /= nv
        v1 /= nv
    p0 = -v1
    p1 = v0
    det = a00 * a11 - a01 * a10
    py = (a11 * p0 - a01 * p1) / det
    px = (-a10 * p0 + a00 * p1) / det
    ly = np.sqrt(a00 * a00 + a10 * a10)
    lx = np.sqrt(a01 * a01 + a11 * a11)
    dlt = 0.25 * min(ly, lx)
    # the cell's effective extent across the thalweg: its area / its extent along the thalweg
    cell_across = abs(det) / max(abs(v0 * a00 + v1 * a10) + abs(v0 * a01 + v1 * a11), 1e-9)
    K = int(rsh / dlt) + 1
    z0 = z[y, x]
    sh = np.empty(2)
    last = np.empty(2)
    for si in range(2):
        sg = 1.0 if si == 0 else -1.0
        mx = z0
        lt = 0.0
        for k in range(1, K + 1):
            t = k * dlt
            yy = int(np.floor(y + sg * t * py + 0.5))
            xx = int(np.floor(x + sg * t * px + 0.5))
            if yy < 0 or yy >= H or xx < 0 or xx >= W:
                break
            if not dry[yy, xx]:
                break
            lt = t
            if z[yy, xx] > mx:
                mx = z[yy, xx]
        sh[si] = mx
        last[si] = lt
    inc = min(sh[0], sh[1]) - z0
    lvl = z0 + frac * max(inc, 0.0)
    hw = np.empty(2)
    for si in range(2):
        sg = 1.0 if si == 0 else -1.0
        hw[si] = 0.0
        for k in range(1, K + 1):
            t = k * dlt
            if t > last[si] + 1e-9:
                break
            yy = int(np.floor(y + sg * t * py + 0.5))
            xx = int(np.floor(x + sg * t * px + 0.5))
            if z[yy, xx] >= lvl:
                break
            hw[si] = t
    return inc, hw[0], hw[1], sh[0], sh[1], py, px, cell_across


# ============================================================================================================================
# the system tree
# ============================================================================================================================
class Sheet:
    """The full-sheet state the tracer needs (flat receivers / areas, masks)."""

    def __init__(self, z, dry, blocked, recv, acc, geo, H, W):
        self.z, self.dry, self.blocked, self.recv, self.acc, self.geo, self.H, self.W = z, dry, blocked, recv, acc, geo, H, W

    def donors(self, c, amin):
        y, x = divmod(c, self.W)
        out = []
        for d in range(8):
            ny, nx = y + int(DY[d]), x + int(DX[d])
            if 0 <= ny < self.H and 0 <= nx < self.W:
                n_ = ny * self.W + nx
                if self.recv[n_] == c and self.acc[n_] >= amin:
                    out.append(n_)
        out.sort(key=lambda n_: (-float(self.acc[n_]), n_))
        return out

    def step(self, c0, c1):
        y0, x0 = divmod(c0, self.W)
        y1, x1 = divmod(c1, self.W)
        return float(step_km(float(y0), float(x0), float(y1), float(x1), self.geo))


def station_xsecs(S, cells, prev_cell=None, rsh=R_SHOULDER_KM):
    """Cross-sections along a path (mouth -> upstream). The direction at station i: path[i+2] - path[i-2] (the parent's fork
    cell / the receiver extend the path downstream)."""
    W = S.W
    ext = ([prev_cell] if prev_cell is not None else []) + list(cells)
    off = 1 if prev_cell is not None else 0
    ys = np.array([c // W for c in ext], np.float64)
    xs = np.array([c % W for c in ext], np.float64)
    n = len(ext)
    out = []
    for i in range(off, n):
        a, b = max(0, i - 2), min(n - 1, i + 2)
        if a == b:
            r = int(S.recv[ext[i]])
            if r >= 0:
                ddy, ddx = (ys[i] - r // W), (xs[i] - r % W)
            else:
                ddy, ddx = 1.0, 0.0
        else:
            ddy, ddx = ys[b] - ys[a], xs[b] - xs[a]
        r_ = xsection(S.z, S.dry, S.geo, int(ys[i]), int(xs[i]), float(ddy), float(ddx), rsh, WIDTH_FRAC)
        out.append(r_)
    return out


def trace_lower(S, mouth, l_eval, amin_any=0.0):
    """The trunk's lower valley (the larger-area donor, any area) for the eligibility test: cells, s."""
    cells, svals = [mouth], [0.0]
    c, s = mouth, 0.0
    while s < l_eval and len(cells) < MAX_STATIONS:
        dn = S.donors(c, amin_any)
        if not dn:
            break
        n_ = dn[0]
        s += S.step(c, n_)
        c = n_
        cells.append(c)
        svals.append(s)
    return cells, svals


def depth_at(s, lam):
    return MOUTH_DEPTH_M - RISE_M * s / lam


def trace_tree(S, mouth, lam, a_branch, guard):
    """The selected system's branch tree (module docstring, step 4-5). guard: the lake-guard mask (flat bool)."""
    branches = []
    q = deque([(mouth, -1, 0.0, -1, -1)])          # (start, parent branch, s at start, fork cell, parent station idx)
    W = S.W
    while q:
        start, parent, s0, fork, pidx = q.popleft()
        bid = len(branches)
        cells, svals = [], []
        c, s = start, s0
        term = None
        while True:
            if depth_at(s, lam) <= 0.0:
                term = "bed_reached_sea_level"
                break
            if S.blocked[c]:
                term = "protected_cell_ahead"
                break
            if guard[c]:
                term = "lake_guard_ahead"
                break
            cells.append(c)
            svals.append(s)
            if len(cells) >= MAX_STATIONS:
                term = "max_stations"
                break
            dn = S.donors(c, a_branch)
            if not dn:
                term = "valley_head"
                break
            for n_ in dn[1:]:
                q.append((n_, bid, s + S.step(c, n_), c, len(cells) - 1))
            n_ = dn[0]
            s += S.step(c, n_)
            c = n_
        branches.append(dict(bid=bid, parent=parent, fork_cell=fork, fork_station=pidx, cells=cells, s=svals, term=term,
                             s_start=s0))
    return branches


# ============================================================================================================================
# helpers
# ============================================================================================================================
def running_median(v, n):
    v = np.asarray(v, np.float64)
    if v.size < 3:
        return v.copy()
    h = n // 2
    out = np.empty_like(v)
    for i in range(v.size):
        out[i] = np.median(v[max(0, i - h):i + h + 1])
    return out


def latlon(geo3, ys, xs):
    la, lo, _ = geo3.forward_cells(np.asarray(ys, np.float64), np.asarray(xs, np.float64))
    return la, lo


def collapse_window(z, cls_after, lake_id, new_water, box, gk, seeds_mask):
    """l3_sea_cliff_collapse_v1's algorithm on one window: the talus surface from every cliff top in the window, the zones =
    8-connected land above it holding a seed; lowered to max(ceiling, floor), rounded down. Returns (z_box_new, rec)."""
    y0, y1, x0, x1 = box
    zb = np.ascontiguousarray(z[y0:y1, x0:x1], np.float32)
    cb = cls_after[y0:y1, x0:x1]
    lb = lake_id[y0:y1, x0:x1]
    wk = np.zeros(zb.shape, np.uint8)
    wk[cb == 0] = SCC.K_SEA
    wk[cb == 1] = SCC.K_FJORD
    wk[(cb == 2) | (lb > 0)] = SCC.K_LAKE
    wk[(cb == 3) & (lb == 0)] = SCC.K_CHAN
    wl = np.where((wk == SCC.K_LAKE) | (wk == SCC.K_CHAN), zb, np.float32(0.0)).astype(np.float32)
    land = wk == 0
    seeds = seeds_mask[y0:y1, x0:x1] & land
    rec = dict(box=[int(y0), int(y1), int(x0), int(x1)], seeds=int(seeds.sum()))
    if not seeds.any():
        return zb, rec, np.zeros(zb.shape, bool)
    ex = np.zeros(5, np.uint8)
    srcL, srcK = SCC.cliff_tops(land, wk, wl, ex)
    lmin = float(srcL[np.isfinite(srcL)].min())
    geo = np.ascontiguousarray(gk.kernel_params(y0, x0), np.float64)
    tn = float(np.tan(np.radians(TALUS_DEG)))
    cand = land & (zb > lmin + LIMIT_M)
    cys, cxs = np.nonzero(cand)
    cys, cxs = cys.astype(np.int64), cxs.astype(np.int64)
    nc = cys.size
    ceil = np.empty(nc, np.float64)
    bk = np.empty(nc, np.uint8); brun = np.empty(nc, np.float64); bl = np.empty(nc, np.float64)
    soy = np.empty(nc, np.int32); sox = np.empty(nc, np.int32); dno = np.empty(nc, np.float64)
    noy = np.empty(nc, np.int32); nox = np.empty(nc, np.int32); lnear = np.empty(nc, np.float64)
    adjmax = np.empty(nc, np.float64); dmx = np.empty(nc, np.float64); capped = np.empty(nc, np.uint8)
    if nc:
        SCC._evaluate(cys, cxs, zb, wk, wl, srcL, srcK, geo, LIMIT_M, tn, lmin, SCC.BOX_MAX,
                      ceil, bk, brun, bl, soy, sox, dno, noy, nox, lnear, adjmax, dmx, capped)
    zc = zb[cys, cxs].astype(np.float64)
    over_c = zc > ceil
    over = np.zeros(zb.shape, bool)
    over[cys[over_c], cxs[over_c]] = True
    lab, nl = ndimage.label(over, S8)
    keep = np.zeros(nl + 1, bool)
    keep[np.unique(lab[seeds])] = True
    keep[0] = False
    zone_c = keep[lab[cys, cxs]] & over_c
    floor_c = np.maximum(lnear, adjmax) + SCC.FLOOR_M
    target = np.maximum(ceil, floor_c)
    low_c = zone_c & (target < zc)
    ii = np.flatnonzero(low_c)
    zn = zb.copy()
    zn[cys[ii], cxs[ii]] = SCC.round_down_f32(target[ii])
    ch = np.zeros(zb.shape, bool)
    ch[cys[ii], cxs[ii]] = True
    rec.update(candidates=int(nc), above_talus=int(over_c.sum()), zones=int(keep.sum()), lowered=int(ii.size),
               max_lowering_m=round(float((zc[ii] - zn[cys[ii], cxs[ii]]).max()), 1) if ii.size else 0.0,
               box_capped=int(capped.sum()), seeds_not_above_talus=int((seeds & ~over).sum()))
    return zn, rec, ch


def cluster_boxes(boxes, H, W, pad, max_n):
    """Union boxes whose padded extents overlap; grow the gap until <= max_n clusters. Returns [(members, box)]."""
    gap = pad
    while True:
        par = list(range(len(boxes)))

        def f(i):
            while par[i] != i:
                par[i] = par[par[i]]
                i = par[i]
            return i
        ex = [(max(0, b[0] - gap), min(H, b[1] + gap), max(0, b[2] - gap), min(W, b[3] + gap)) for b in boxes]
        changed = True
        while changed:
            changed = False
            for i in range(len(boxes)):
                for j in range(i + 1, len(boxes)):
                    if f(i) == f(j):
                        continue
                    a, b = ex[i], ex[j]
                    if a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]:
                        par[f(i)] = f(j)
                        changed = True
            # the union of a cluster's boxes may now overlap another cluster: recompute on cluster boxes
            groups = {}
            for i in range(len(boxes)):
                groups.setdefault(f(i), []).append(i)
            cb = {r: (min(ex[i][0] for i in m), max(ex[i][1] for i in m), min(ex[i][2] for i in m), max(ex[i][3] for i in m))
                  for r, m in groups.items()}
            rs = list(cb)
            for ii_ in range(len(rs)):
                for jj in range(ii_ + 1, len(rs)):
                    a, b = cb[rs[ii_]], cb[rs[jj]]
                    if f(rs[ii_]) != f(rs[jj]) and a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]:
                        par[f(rs[ii_])] = f(rs[jj])
                        changed = True
        groups = {}
        for i in range(len(boxes)):
            groups.setdefault(f(i), []).append(i)
        if len(groups) <= max_n or gap > max(H, W):
            out = []
            for m in sorted(groups.values(), key=lambda m: min(m)):
                out.append((m, (min(boxes[i][0] for i in m), max(boxes[i][1] for i in m),
                                min(boxes[i][2] for i in m), max(boxes[i][3] for i in m))))
            return out, gap
        gap *= 2


# ============================================================================================================================
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--slug", required=True)
    ap.add_argument("--heights", required=True, help="the stitch source: <integrity generation>/<slug>_elev_integrity.npy")
    ap.add_argument("--sinks", default=None, help="default: <heights dir>/<slug>_integrity_sinks.npy")
    ap.add_argument("--partition", required=True, help="partition generation name under rf1, or a path")
    ap.add_argument("--fjord-regions", required=True, help="the sheet's fjord-regions generation")
    ap.add_argument("--field", required=True, help="the Stage C uplift field dir the integrity pass locks with (protect)")
    ap.add_argument("--expect-r13", type=int, default=0, help="enclosed fjord bodies to open (LP: 2)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--out-partition", default=None)
    ap.add_argument("--dry-count", action="store_true")
    ap.add_argument("--only-window", nargs=4, type=int, default=None, help="smoke: carve only the systems whose mouth lies here")
    ap.add_argument("--only-systems", default=None, help="smoke: comma-separated candidate ids to carve")
    ap.add_argument("--max-windows", type=int, default=MAX_WINDOWS)
    ap.add_argument("--a-min-km2", type=float, default=A_MIN_KM2)
    ap.add_argument("--incision-min-m", type=float, default=INCISION_MIN_M)
    ap.add_argument("--l-eval-km", type=float, default=L_EVAL_KM)
    ap.add_argument("--a-branch-km2", type=float, default=A_BRANCH_KM2)
    ap.add_argument("--shore-sep-km", type=float, default=SHORE_SEP_KM)
    ap.add_argument("--size-beta", type=float, default=SIZE_BETA)
    ap.add_argument("--r-shoulder-km", type=float, default=R_SHOULDER_KM)
    ap.add_argument("--r13-mouth-depth-m", type=float, default=R13_MOUTH_DEPTH_DEFAULT_M,
                     help="R119-3 (integrator decision): LP's two R13 mouths' floor depth below the water surface, m "
                          "(default 170); the R117-1 fjords keep -100 m (MOUTH_DEPTH_M, authored), unaffected")
    ap.add_argument("--sensitivity", action="store_true", help="dry count: the eligible N on a threshold grid")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED (S7-06 guard): {out} exists")
    if not a.dry_count and not a.out_partition:
        raise SystemExit("REFUSED: --out-partition is required unless --dry-count")
    outp = Path(a.out_partition) if a.out_partition else None
    if outp is not None and outp.exists():
        raise SystemExit(f"REFUSED (S7-06 guard): {outp} exists")
    t0 = time.perf_counter()
    logs = []

    def log(m):
        s_ = f"{time.perf_counter() - t0:7.1f}s {m}"
        print(s_, flush=True)
        logs.append(s_)

    slug = a.slug
    hp = Path(a.heights)
    pdir = resolve(a.partition)
    z0 = np.load(hp).astype(np.float32)
    H, W = z0.shape
    with np.load(pdir / f"{slug}_partition.npz") as P:
        cls = P["cls"].copy()
        land_final = P["land_final"].astype(bool)
        lake_id = P["lake_id"].copy()
    if cls.shape != (H, W):
        raise SystemExit(f"REFUSED: heights {z0.shape} != partition {cls.shape}")
    sp = Path(a.sinks) if a.sinks else hp.parent / f"{slug}_integrity_sinks.npy"
    sinks = np.load(sp).astype(bool)
    with np.load(resolve(a.fjord_regions) / f"{slug}_fjord_regions.npz") as R:
        region = R["region"].copy()
    with np.load(Path(a.field) / f"{slug}_uplift_field.npz") as F:
        protect = F["protect"].copy()
    geo3 = G3.sheet_geom(slug)
    geo = np.ascontiguousarray(geo3.kernel_params(0, 0), np.float64)
    dry = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
    lakeish = ((cls == 2) | (lake_id > 0) | (cls == 3))
    sea_like = np.isin(cls, (0, 1)) & ~land_final
    if (dry & sea_like).any():
        raise SystemExit("REFUSED: dry land and sea overlap in the partition")
    olab, _ = ndimage.label((cls == 0) & ~land_final, S4)
    osz = np.bincount(olab.ravel())
    osz[0] = 0
    ocean_main = olab == int(np.argmax(osz))
    del olab, osz
    wlab, _ = ndimage.label(sea_like, S4)
    main_w = int(wlab[ocean_main][0])
    flab, nfj = ndimage.label((cls == 1) & ~land_final, S4)
    r13 = []
    for k in range(1, nfj + 1):
        m = flab == k
        if main_w in set(np.unique(wlab[m]).tolist()):
            continue
        yy, xx = np.nonzero(m)
        _, _, ar = geo3.forward_cells(yy.astype(np.float64), xx.astype(np.float64))
        r13.append(dict(mask=m, km2=float(ar.sum()), cells=int(m.sum()), bbox=[int(yy.min()), int(yy.max()) + 1, int(xx.min()), int(xx.max()) + 1]))
    del flab
    r13.sort(key=lambda b: -b["km2"])
    if len(r13) != a.expect_r13:
        raise SystemExit(f"REFUSED: {len(r13)} enclosed fjord bodies, expected --expect-r13 {a.expect_r13}")
    open_water = ocean_main.copy()                       # the water a mouth may open into: the main ocean + the R13 bodies
    for b in r13:
        open_water |= b["mask"]
    open_label = np.isin(wlab, np.unique(wlab[open_water]))
    del wlab
    guard = ndimage.binary_dilation(lakeish, S8, iterations=LAKE_GUARD) & dry
    blocked = (np.isin(cls, LOCKED) | protect) & dry
    log(f"{slug} {H}x{W}: dry land {int(dry.sum()):,}; fjord-region cells {int((region > 0).sum()):,}; R13 bodies "
        f"{[round(b['km2']) for b in r13]} km2; locked/protected dry {int(blocked.sum()):,}; lake guard {int(guard.sum()):,}")
    # ---- 1. the drainage of the surface itself --------------------------------------------------------------------------
    seed = (~dry) | sinks
    zf = flood_fill(z0, seed, np.float32(EPS_FILL_M))
    log(f"flood fill: raised cells {int((zf > z0 + 1e-3).sum()):,} (max {float((zf - z0).max()):.1f} m)")
    recv = steepest_receivers(zf, seed, geo)
    del zf
    acc = accumulate(recv, seed, geo, H, W)
    log(f"receivers + accumulation done; max area {float(acc.max()):,.0f} km2")
    S = Sheet(z0, dry, blocked.ravel(), recv, acc, geo, H, W)
    # ---- 2. the mouths on the fjord-country shore -----------------------------------------------------------------------
    shore = dry & (region > 0) & ndimage.binary_dilation(sea_like, S8)
    sy_, sx_ = np.nonzero(shore)
    sc = sy_ * W + sx_
    rv = recv[sc]
    ok = rv >= 0
    rvy, rvx = np.where(ok, rv // W, 0), np.where(ok, rv % W, 0)
    into = ok & sea_like[rvy, rvx]
    into_open = into & open_label[rvy, rvx]
    mouths = sc[into_open]
    log(f"fjord-country shore cells {int(shore.sum()):,}; draining to sea/fjord {int(into.sum()):,} (to open water "
        f"{int(into_open.sum()):,})")
    amin_scan = min(a.a_min_km2, 10.0) if a.sensitivity else a.a_min_km2
    pre = [int(c) for c in mouths if acc[c] >= amin_scan]
    pre.sort(key=lambda c: (-float(acc[c]), c))
    log(f"mouths with area >= {amin_scan:g} km2: {len(pre)}")
    cands = []
    for c in pre:
        y, x = divmod(c, W)
        cells, svals = trace_lower(S, c, a.l_eval_km)
        xs_ = station_xsecs(S, cells, prev_cell=int(recv[c]) if recv[c] >= 0 else None, rsh=a.r_shoulder_km)
        inc = np.array([r_[0] for r_ in xs_])
        width = np.array([r_[1] + r_[2] + 0.0 for r_ in xs_])
        cand = dict(cell=c, y=y, x=x, area_km2=float(acc[c]), lower_stations=len(cells),
                    lower_len_km=float(svals[-1]), incision_med_m=float(np.median(inc)) if inc.size else 0.0,
                    incision_p25_m=float(np.percentile(inc, 25)) if inc.size else 0.0,
                    mouth_protected=bool(blocked[y, x]), mouth_lake_guard=bool(guard[y, x]),
                    recv_cls=int(cls[recv[c] // W, recv[c] % W]))
        # the mouth width: the canyon at the shore -- the first cross-section within the first 3 stations whose half-depth
        # width is reached on land on both sides (not cut by the water); else the shore station's
        k_m = 0
        for k_ in range(min(3, len(xs_))):
            r_ = xs_[k_]
            if r_[1] > 0 and r_[2] > 0:
                k_m = k_
                break
        r_ = xs_[k_m] if xs_ else (0, 0, 0, 0, 0, 0, 0, 0)
        cand.update(mouth_width_km=float(max(r_[1] + r_[2], r_[7])), mouth_width_station=k_m,
                    mouth_width_raw_km=float(r_[1] + r_[2]), cell_across_km=float(r_[7]))
        cands.append(cand)
    # eligibility + dedup along the shore
    def eligible_under(cd, amin, imin):
        return (cd["area_km2"] >= amin and cd["incision_med_m"] >= imin and not cd["mouth_protected"]
                and not cd["mouth_lake_guard"])

    def dedup(lst, sep):
        kept = []
        for cd in lst:                                      # lst: area-descending
            hit = None
            for k_ in kept:
                if abs(k_["y"] - cd["y"]) > 64 or abs(k_["x"] - cd["x"]) > 64:
                    continue
                if step_km(float(k_["y"]), float(k_["x"]), float(cd["y"]), float(cd["x"]), geo) < sep:
                    hit = k_
                    break
            if hit is None:
                kept.append(cd)
            else:
                cd["merged_into"] = hit["cell"]
        return kept

    sens = None
    if a.sensitivity:
        sens = []
        for amin in (25.0, 50.0, 100.0, 200.0, 400.0, 800.0, 1600.0, 3200.0):
            for imin in (50.0, 100.0, 200.0, 400.0):
                lst = [dict(cd) for cd in cands if eligible_under(cd, amin, imin)]
                n_ = len(dedup(lst, a.shore_sep_km))
                sens.append(dict(a_min_km2=amin, incision_min_m=imin, eligible=n_, selected=int(math.floor(FRAC * n_ + 0.5))))
        log("sensitivity (A_min, I_min -> N, K): " + "; ".join(f"{r['a_min_km2']:g},{r['incision_min_m']:g}->{r['eligible']},{r['selected']}" for r in sens))
    for cd in cands:
        cd["reason"] = None
        if cd["area_km2"] < a.a_min_km2:
            cd["reason"] = "area_below_min"
        elif cd["mouth_protected"]:
            cd["reason"] = "mouth_protected"
        elif cd["mouth_lake_guard"]:
            cd["reason"] = "mouth_in_lake_guard"
        elif cd["incision_med_m"] < a.incision_min_m:
            cd["reason"] = "incision_below_min"
    elig = dedup([cd for cd in cands if cd["reason"] is None], a.shore_sep_km)
    for cd in cands:
        if cd["reason"] is None and "merged_into" in cd:
            cd["reason"] = "merged_into_larger_mouth"
    _eid = {id(cd) for cd in elig}
    cands = [cd for cd in cands if cd["area_km2"] >= a.a_min_km2 or id(cd) in _eid]
    code = slug.upper().replace("_", "")[:4]
    for cd in cands:
        cd["id"] = f"{code}-FX-{cd['y']:05d}-{cd['x']:05d}"
        la, lo = latlon(geo3, [cd["y"]], [cd["x"]])
        cd["lat"], cd["lon"] = round(float(la[0]), 5), round(float(lo[0]), 5)
        cd["region"] = int(region[cd["y"], cd["x"]])
    N = len(elig)
    K = int(math.floor(FRAC * N + 0.5))
    if N:
        Am = np.array([cd["area_km2"] for cd in elig])
        med = float(np.median(Am))
        for cd in elig:
            u = float(SS.rng(SEED, slug, SCHEMA, "select", cd["id"]).random())
            u = min(max(u, 1e-300), 1.0 - 1e-16)
            w = (cd["area_km2"] / med) ** a.size_beta
            cd["u"], cd["weight"], cd["key"] = u, w, -math.log(u) / w
            cd["lambda_km"] = float(SS.rng(SEED, slug, SCHEMA, "lambda", cd["id"]).uniform(*LAMBDA_KM))
        order = sorted(elig, key=lambda cd: (cd["key"], cd["id"]))
        for r_, cd in enumerate(order):
            cd["rank"] = r_ + 1
            cd["selected"] = r_ < K
    for cd in cands:
        cd.setdefault("selected", False)
        cd["eligible"] = cd["reason"] is None
    log(f"ELIGIBLE N = {N}; SELECTED K = floor(0.4 N + 0.5) = {K}; median area {np.median([c_['area_km2'] for c_ in elig]) if N else 0:,.0f} km2")
    # ---- 3. the trees (every eligible candidate: what the rule would carve; built only for the selected) -------------------
    flat_guard = guard.ravel()
    for cd in elig:
        br = trace_tree(S, cd["cell"], cd["lambda_km"], a.a_branch_km2, flat_guard)
        for b in br:
            prev = b["fork_cell"] if b["fork_cell"] >= 0 else (int(recv[b["cells"][0]]) if b["cells"] and recv[b["cells"][0]] >= 0 else None)
            xs_ = station_xsecs(S, b["cells"], prev_cell=prev, rsh=a.r_shoulder_km) if b["cells"] else []
            b["incision"] = [float(r_[0]) for r_ in xs_]
            b["hw"] = [(float(r_[1]), float(r_[2])) for r_ in xs_]
            b["perp"] = [(float(r_[5]), float(r_[6])) for r_ in xs_]
            b["across"] = [float(r_[7]) for r_ in xs_]
            b["depth"] = [depth_at(s, cd["lambda_km"]) for s in b["s"]]
        cd["_tree"] = br
        cd["branches"] = len([b for b in br if b["cells"]])
        cd["stations"] = sum(len(b["cells"]) for b in br)
        cd["length_km"] = float(sum((b["s"][-1] - b["s"][0]) if b["cells"] else 0.0 for b in br))
        cd["trunk_len_km"] = float(br[0]["s"][-1]) if br[0]["cells"] else 0.0
        cd["trunk_term"] = br[0]["term"]
        cd["trunk_end_depth_m"] = float(br[0]["depth"][-1]) if br[0]["cells"] else None
        # the widths along the tree: full width = hw_l + hw_r, >= the cell extent across
        wv = [max(h_[0] + h_[1], ac) for b in br for h_, ac in zip(b["hw"], b["across"])]
        cd["width_p50_km"] = float(np.median(wv)) if wv else 0.0
        cd["water_area_est_km2"] = float(sum(max(h_[0] + h_[1], ac) * ((b["s"][i + 1] - b["s"][i]) if i + 1 < len(b["s"]) else 0.5 * ac)
                                             for b in br for i, (h_, ac) in enumerate(zip(b["hw"], b["across"]))))
    sel = [cd for cd in elig if cd["selected"]]
    log(f"trees: selected {len(sel)} systems, {sum(cd['branches'] for cd in sel)} branches, "
        f"{sum(cd['length_km'] for cd in sel):,.0f} km of thalweg, est. water {sum(cd['water_area_est_km2'] for cd in sel):,.0f} km2")
    terms = {}
    for cd in sel:
        for b in cd["_tree"]:
            terms[b["term"]] = terms.get(b["term"], 0) + 1
    log(f"branch terminations (selected): {terms}")
    out.mkdir(parents=True)
    params = dict(authored=dict(fraction=FRAC, rounding="K = floor(0.4 N + 0.5)", mouth_depth_m=MOUTH_DEPTH_M, rise_m=RISE_M,
                                lambda_km_range=LAMBDA_KM, wall_rule=WALL_RULE, all_branches=True, no_reset=True,
                                size="drainage area of the whole tributary system (km2)", r13_sill_depth_m=R13_SILL_M,
                                sea_cliff_limit_m=LIMIT_M, talus_deg=TALUS_DEG,
                                r13_mouth_depth_m=a.r13_mouth_depth_m,
                                r13_mouth_depth_note="R119-3 (integrator decision): LP's two R13 mouths' carved floor "
                                                      "depth (CLI --r13-mouth-depth-m, default 170 m); the R117-1 "
                                                      "fjords keep mouth_depth_m = -100 m, unaffected"),
                  proposed=dict(a_min_km2=a.a_min_km2, incision_min_m=a.incision_min_m, l_eval_km=a.l_eval_km,
                                a_branch_km2=a.a_branch_km2, shore_sep_km=a.shore_sep_km, size_beta=a.size_beta,
                                weight="w = (A / median A) ^ beta; Efraimidis-Spirakis keys -ln(u) / w, the K smallest",
                                lambda_per_system="seeded uniform in [8, 15] km, one value per system",
                                r_shoulder_km=a.r_shoulder_km, width_rule=f"half-depth width (thalweg + {WIDTH_FRAC} x incision)",
                                width_smoothing=f"running median of {WIDTH_MEDIAN_N} stations (the mouth station unsmoothed)",
                                locked_classes=LOCKED, gradable_classes=GRADABLE, lake_guard_cells=LAKE_GUARD,
                                pocket_max_cells=POCKET_MAX),
                  seed=SEED, seed_schema=SS.SEED_SCHEMA, schema=SCHEMA)
    summary = dict(shore_cells=int(shore.sum()), mouths_to_open_water=int(into_open.sum()), scanned=len(pre), eligible=N,
                   selected=K, actual_fraction=(K / N) if N else None, rounding_difference=(K - FRAC * N),
                   by_region={}, sensitivity=sens)
    for cd in elig:
        r_ = str(cd["region"])
        e = summary["by_region"].setdefault(r_, dict(eligible=0, selected=0))
        e["eligible"] += 1
        e["selected"] += int(cd["selected"])

    def cand_rec(cd, full):
        r_ = {k: cd[k] for k in ("id", "y", "x", "lat", "lon", "region", "area_km2", "incision_med_m", "incision_p25_m",
                                 "lower_len_km", "mouth_width_km", "mouth_width_station", "mouth_width_raw_km", "cell_across_km",
                                 "recv_cls", "eligible", "reason", "selected") if k in cd}
        for k in ("rank", "u", "weight", "key", "lambda_km", "branches", "stations", "length_km", "trunk_len_km", "trunk_term",
                  "trunk_end_depth_m", "width_p50_km", "water_area_est_km2"):
            if k in cd:
                r_[k] = cd[k]
        if "merged_into" in cd:
            r_["merged_into"] = f"{code}-FX-{cd['merged_into'] // W:05d}-{cd['merged_into'] % W:05d}"
        if full and "_tree" in cd:
            r_["tree"] = [dict(branch=f"B{b['bid']}", parent=(f"B{b['parent']}" if b["parent"] >= 0 else None),
                               fork_native=([b["fork_cell"] // W, b["fork_cell"] % W] if b["fork_cell"] >= 0 else None),
                               fork_station=b["fork_station"], s_start_km=round(b["s_start"], 3),
                               depth_start_m=round(depth_at(b["s_start"], cd["lambda_km"]), 3), termination=b["term"],
                               station_fields=["y", "x", "s_km", "depth_m", "width_km", "incision_m"],
                               stations=[[c_ // W, c_ % W, round(s, 3), round(d, 3), round(max(h_[0] + h_[1], ac), 3), round(i_, 1)]
                                         for c_, s, d, h_, i_, ac in zip(b["cells"], b["s"], b["depth"], b.get("hw_used", b["hw"]),
                                                                         b["incision"], b["across"])],
                               connector_blocked=b.get("connector_blocked", []))
                          for b in cd["_tree"]]
        return r_

    if a.dry_count:
        ledger = dict(producer=Path(__file__).name, slug=slug, date=str(date.today()), mode="dry-count",
                      authority="R117-1 (ADQ-183); AUTHOR_REQUEST.txt + follow-ups 1-3; R117-2 (plates)", params=params,
                      summary=summary, candidates=[cand_rec(cd, cd.get("selected", False)) for cd in cands], log=logs)
        (out / "fjord_extension.json").write_text(json.dumps(ledger, indent=1, default=float), encoding="utf-8")
        np.savez_compressed(out / "candidates.npz", y=np.array([cd["y"] for cd in cands], np.int32),
                            x=np.array([cd["x"] for cd in cands], np.int32),
                            area=np.array([cd["area_km2"] for cd in cands], np.float32),
                            eligible=np.array([cd["eligible"] for cd in cands]), selected=np.array([cd["selected"] for cd in cands]))
        print(f"FJORD_EXT_DRY {slug}: shore {summary['shore_cells']}, eligible {N}, selected {K}")
        return
    # ======================================================================================================================
    # 4. THE CARVE
    # ======================================================================================================================
    todo = sel
    if a.only_window:
        y0w, y1w, x0w, x1w = a.only_window
        todo = [cd for cd in sel if y0w <= cd["y"] < y1w and x0w <= cd["x"] < x1w]
    if a.only_systems:
        ids = set(a.only_systems.split(","))
        todo = [cd for cd in sel if cd["id"] in ids]
    log(f"carving {len(todo)} of {len(sel)} selected systems" + (" (smoke subset)" if len(todo) != len(sel) else ""))
    bed = np.full((H, W), np.nan, np.float32)
    bdist = np.full((H, W), np.inf, np.float32)
    owner = np.zeros((H, W), np.int32)                  # 1-based index into todo (+ R13 mouths after)
    newwater = np.zeros((H, W), bool)
    carve_ok = dry & ~blocked & ~guard

    def put(y, x, dep, dist, oid):
        if not (0 <= y < H and 0 <= x < W) or not carve_ok[y, x]:
            return False
        if dist < bdist[y, x] or (dist == bdist[y, x] and -dep < bed[y, x]):
            bdist[y, x] = dist
            bed[y, x] = np.float32(-dep)
            owner[y, x] = oid
        newwater[y, x] = True
        return True

    for si, cd in enumerate(todo):
        oid = si + 1
        lam = cd["lambda_km"]
        for b in cd["_tree"]:
            if not b["cells"]:
                continue
            hw = np.array([h_[0] + h_[1] for h_ in b["hw"]])
            hl = np.array([h_[0] for h_ in b["hw"]])
            hr = np.array([h_[1] for h_ in b["hw"]])
            if b["bid"] == 0:
                hl_s = hl.copy(); hr_s = hr.copy()
                hl_s[1:] = running_median(hl, WIDTH_MEDIAN_N)[1:]
                hr_s[1:] = running_median(hr, WIDTH_MEDIAN_N)[1:]
                k_m = min(cd["mouth_width_station"], len(hl) - 1)   # F4 FIX: mouth_width_station (0-2) can exceed
                hl_s[:k_m + 1] = hl[k_m]; hr_s[:k_m + 1] = hr[k_m]   # the trunk's own station count on a short trunk
            else:
                hl_s = running_median(hl, WIDTH_MEDIAN_N)
                hr_s = running_median(hr, WIDTH_MEDIAN_N)
            b["hw_used"] = list(zip(hl_s.tolist(), hr_s.tolist()))
            prev = b["fork_cell"] if b["fork_cell"] >= 0 else int(recv[b["cells"][0]])
            for i, c in enumerate(b["cells"]):
                y, x = divmod(c, W)
                dep = b["depth"][i]
                put(y, x, dep, 0.0, oid)
                py, px = b["perp"][i]
                a00, a01, a10, a11 = SCC._frame(float(y), float(x), geo)
                dlt = 0.25 * min(math.hypot(a00, a10), math.hypot(a01, a11))
                for sg, hh in ((1.0, hl_s[i]), (-1.0, hr_s[i])):
                    t = dlt
                    while t <= hh + 1e-9:
                        yy = int(math.floor(y + sg * t * py + 0.5))
                        xx = int(math.floor(x + sg * t * px + 0.5))
                        if not (0 <= yy < H and 0 <= xx < W) or not dry[yy, xx]:
                            break
                        if not put(yy, xx, dep, float(t), oid):
                            break
                        t += dlt
                # 4-connectivity to the downstream station (the mouth: to its receiving water)
                pc = prev if i == 0 else b["cells"][i - 1]
                if pc is not None and pc >= 0:
                    yp, xp = divmod(pc, W)
                    if yp != y and xp != x:
                        o1, o2 = (yp, x), (y, xp)
                        if not any(sea_like[o] or newwater[o] for o in (o1, o2)):
                            opts = sorted([o for o in (o1, o2) if carve_ok[o]], key=lambda o: (float(z0[o]), o))
                            if opts:
                                put(opts[0][0], opts[0][1], dep, 0.5 * step_km(float(y), float(x), float(yp), float(xp), geo), oid)
                            else:
                                b.setdefault("connector_blocked", []).append([y, x])
    # ---- the R13 mouths -------------------------------------------------------------------------------------------------
    r13_recs = []
    for k, bdy in enumerate(r13):
        mid = f"{slug.upper()}-R13-FJ{k + 1}-MOUTH"
        y0, y1, x0, x1 = bdy["bbox"]
        box = (max(0, y0 - FM.SEARCH_PAD), min(H, y1 + FM.SEARCH_PAD), max(0, x0 - FM.SEARCH_PAD), min(W, x1 + FM.SEARCH_PAD))
        sy, sx = geo3.step_at(0.5 * (y0 + y1), 0.5 * (x0 + x1))
        crs = FM.find_crossings(bdy["mask"], ocean_main, cls, land_final, z0, sy, sx, box)
        if not crs:
            raise SystemExit(f"REFUSED: {mid}: no usable crossing")
        c = crs[0]
        if a.only_window and not (a.only_window[0] <= c["fjord_cell"][0] < a.only_window[1]
                                  and a.only_window[2] <= c["fjord_cell"][1] < a.only_window[3]):
            log(f"R13 {mid}: outside the smoke window, not opened in this run")
            continue
        sy, sx = geo3.step_at(float(c["fjord_cell"][0]), float(c["fjord_cell"][1]))
        # the natural width at the crossing: the body's span perpendicular to the crossing, 0.5-3 km inside the body
        f = np.array(c["fjord_cell"], float)
        o = np.array(c["ocean_cell"], float)
        v = np.array([(o[0] - f[0]) * sy, (o[1] - f[1]) * sx])
        u = v / max(float(np.hypot(*v)), 1e-9)
        pv = np.array([-u[1], u[0]])
        spans = []
        for dk in np.arange(0.5, 3.01, 0.25):
            cy_, cx_ = f[0] - u[0] * dk / sy, f[1] - u[1] * dk / sx
            ext = []
            for sg in (1, -1):
                t = 0.0
                while t < 60.0:
                    yy = int(round(cy_ + sg * pv[0] * (t + 0.1) / sy)); xx = int(round(cx_ + sg * pv[1] * (t + 0.1) / sx))
                    if not (0 <= yy < H and 0 <= xx < W) or not bdy["mask"][yy, xx]:
                        break
                    t += 0.1
                ext.append(t)
            iy, ix = int(round(cy_)), int(round(cx_))
            if 0 <= iy < H and 0 <= ix < W and bdy["mask"][iy, ix]:
                spans.append(ext[0] + ext[1])
        width = float(np.median(spans)) if spans else 4.0
        ch, gm = FM.build_channel(c, width, land_final, sy, sx, H, W)
        ch &= dry & ~guard
        oid = len(todo) + len(r13_recs) + 1
        cy_, cx_ = np.nonzero(ch)
        for yy, xx in zip(cy_, cx_):
            put(int(yy), int(xx), a.r13_mouth_depth_m, 0.0, oid)
        r13_recs.append(dict(id=mid, oid=oid, body=k, body_km2=round(bdy["km2"], 1), body_cells=bdy["cells"], crossing=c,
                             candidates=crs[:FM.N_CANDIDATES], natural_width_km=round(width, 3),
                             width_samples_km=[round(s_, 2) for s_ in spans], channel_cells=int(ch.sum()), gm=gm,
                             cell_km=[round(sy, 4), round(sx, 4)], mask=ch))
        log(f"R13 {mid}: body {bdy['km2']:,.0f} km2, crossing {c['d_km']} km, natural width {width:.2f} km, channel {int(ch.sum())} cells")
    # ---- 4-connectivity repair -------------------------------------------------------------------------------------------
    # Lateral cross-section cells, stepped along a near-diagonal perpendicular (anisotropic cells: AU 2.4x0.9 km, high-lat
    # LP), can attach to the body only diagonally (8-connected), which breaks the new water's 4-connectivity to the ocean.
    # Bridge every diagonal-only water link by carving the connecting orthogonal cell (fills the notch; no islet is left);
    # a cell that cannot be bridged (both orthogonal cells locked/guarded) is dropped and recorded. Runs BEFORE the pocket
    # pass so that the pockets a bridge newly encloses are absorbed below.
    bridged = 0
    if newwater.any():
        yy, xx = np.nonzero(newwater)
        bb = (max(0, yy.min() - 2), min(H, yy.max() + 3), max(0, xx.min() - 2), min(W, xx.max() + 3))
        sl = (slice(bb[0], bb[1]), slice(bb[2], bb[3]))
        y0b, x0b = bb[0], bb[2]

        def _sh(aa, dy, dx):
            o = np.zeros_like(aa)
            h2, w2 = aa.shape
            o[max(0, -dy):h2 - max(0, dy), max(0, -dx):w2 - max(0, dx)] = aa[max(0, dy):h2 - max(0, -dy), max(0, dx):w2 - max(0, -dx)]
            return o                                        # o[y, x] = aa[y + dy, x + dx]

        for _it in range(64):
            nw = newwater[sl]
            water = nw | sea_like[sl]
            add_any = False
            for dy, dx in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                need = nw & _sh(water, dy, dx) & ~_sh(water, dy, 0) & ~_sh(water, 0, dx)
                lys, lxs = np.nonzero(need)
                for j in range(lys.size):
                    ay, ax = y0b + int(lys[j]), x0b + int(lxs[j])
                    cand = [v for v in (bed[ay, ax], bed[ay + dy, ax + dx]) if np.isfinite(v)]
                    dep_ = -max(cand) if cand else MOUTH_DEPTH_M
                    o_ = int(owner[ay, ax])
                    for by, bx in ((ay + dy, ax), (ay, ax + dx)):
                        if carve_ok[by, bx] and not newwater[by, bx] and not sea_like[by, bx]:
                            if put(by, bx, float(dep_), 1e4, o_):
                                bridged += 1
                                add_any = True
                            break
            if not add_any:
                break
        wl0, _ = ndimage.label(sea_like | newwater, S4)
        keep = {int(np.bincount(wl0[ocean_main]).argmax())}
        for bdy in r13:
            keep.add(int(np.bincount(wl0[bdy["mask"]]).argmax()))
        orphan = newwater & ~np.isin(wl0, list(keep))
        nd = int(orphan.sum())
        if nd:
            newwater[orphan] = False
            bed[orphan] = np.nan
            owner[orphan] = 0
        log(f"4-connectivity repair: bridged {bridged} cells; dropped {nd} unbridgeable")
    # ---- pockets: land enclosed by the new water (+ the old water) smaller than POCKET_MAX joins it (after the repair, so a
    # notch the repair closed cannot leave a one-cell islet) -------------------------------------------------------------
    if newwater.any():
        yy, xx = np.nonzero(newwater)
        bb = (max(0, yy.min() - 2), min(H, yy.max() + 3), max(0, xx.min() - 2), min(W, xx.max() + 3))
        sl = (slice(bb[0], bb[1]), slice(bb[2], bb[3]))
        land_b = dry[sl] & ~newwater[sl]
        lab_b, nb_ = ndimage.label(land_b, S8)
        lab_o, no_ = ndimage.label(dry[sl], S8)
        sz = np.bincount(lab_b.ravel(), minlength=nb_ + 1)
        pk = 0
        for i_ in range(1, nb_ + 1):
            if sz[i_] >= POCKET_MAX:
                continue
            m = lab_b == i_
            # a NEW pocket: its old land component was larger (it was cut off by the new water)
            old = np.unique(lab_o[m])
            old_sz = np.bincount(lab_o.ravel())[old].sum() if old.size else 0
            if old_sz > sz[i_] and not (m & ~carve_ok[sl]).any():
                py_, px_ = np.nonzero(m)
                for p_y, p_x in zip(py_ + bb[0], px_ + bb[2]):
                    nb = owner[max(0, p_y - 1):p_y + 2, max(0, p_x - 1):p_x + 2]
                    o_ = int(nb.max())
                    dd = bed[max(0, p_y - 1):p_y + 2, max(0, p_x - 1):p_x + 2]
                    dep_ = float(-np.nanmax(dd)) if np.isfinite(dd).any() else MOUTH_DEPTH_M
                    put(int(p_y), int(p_x), dep_, 1e3, o_)
                pk += 1
        del lab_b, lab_o
        log(f"pockets joined to the water: {pk}")
    # ======================================================================================================================
    # 5. GRADE (per system, l3_fjord_mouth_v1.grade_mouth), the water at the sea value, the 1,100 m collapse
    # ======================================================================================================================
    land_after = dry & ~newwater
    water_old = np.isin(cls, (0, 1)) & ~land_final
    z = z0.copy()
    grade_recs = {}
    for oid in range(1, len(todo) + len(r13_recs) + 1):
        chan = owner == oid
        if not chan.any():
            continue
        if oid <= len(todo):
            cd = todo[oid - 1]
            mid, wkm = cd["id"], max(cd["mouth_width_km"], 0.5)
        else:
            rr = r13_recs[oid - len(todo) - 1]
            mid, wkm = rr["id"], rr["natural_width_km"]
        yy, xx = np.nonzero(chan)
        sy, sx = geo3.step_at(float(np.median(yy)), float(np.median(xx)))
        pr_y, pr_x = int(math.ceil(FM.PROFILE_RADIUS_KM / sy)), int(math.ceil(FM.PROFILE_RADIUS_KM / sx))
        pbox = (max(0, yy.min() - pr_y), min(H, yy.max() + pr_y + 1), max(0, xx.min() - pr_x), min(W, xx.max() + pr_x + 1))
        try:
            zn_box, g = FM.grade_mouth(slug, mid, z, chan, water_old, land_after, cls, region, sy, sx, pbox,
                                       lambda m_: logs.append(m_), wkm)
        except SystemExit as e:
            g = dict(failed=str(e))
            zn_box = None
        if zn_box is not None:
            Y0, Y1, X0, X1 = pbox
            zb = z[Y0:Y1, X0:X1]
            upd = land_after[Y0:Y1, X0:X1] & (zn_box < zb)
            zb[upd] = zn_box[upd]
        grade_recs[mid] = g
    z[newwater] = 0.0
    log(f"graded {len(grade_recs)} systems; lowered cells {int(((z < z0) & land_after).sum()):,}")
    # windows (clusters) for the collapse and the integrity pass
    changed = (z != z0) | newwater
    boxes, keys = [], []
    for oid in range(1, len(todo) + len(r13_recs) + 1):
        m = (owner == oid)
        if not m.any():
            continue
        yy, xx = np.nonzero(m)
        sy, sx = geo3.step_at(float(np.median(yy)), float(np.median(xx)))
        mid_ = todo[oid - 1]["id"] if oid <= len(todo) else r13_recs[oid - len(todo) - 1]["id"]
        rch = max(12.0, float(grade_recs.get(mid_, {}).get("D_grade_km", 0.0)))   # cover the actual grade reach D_g (the
        ry, rx = int(math.ceil(rch / sy)) + 3, int(math.ceil(rch / sx)) + 3       # R13 mouths grade far: D_g scales with width)
        boxes.append((max(0, yy.min() - ry), min(H, yy.max() + ry + 1), max(0, xx.min() - rx), min(W, xx.max() + rx + 1)))
        keys.append(oid)
    if changed.any():
        cy_, cx_ = np.nonzero(changed)
        stray = np.ones(cy_.size, bool)
        for b_ in boxes:
            stray &= ~((cy_ >= b_[0]) & (cy_ < b_[1]) & (cx_ >= b_[2]) & (cx_ < b_[3]))
        if stray.any():
            raise SystemExit(f"REFUSED: {int(stray.sum())} changed cells outside every system box (the grade reach)")
    clusters, gap = cluster_boxes(boxes, H, W, WIN_PAD + ZONE_PAD, a.max_windows)
    log(f"{len(boxes)} system boxes -> {len(clusters)} windows (gap {gap} cells)")
    cls_after = cls.copy()
    cls_after[newwater] = 1
    seeds_c = land_after & ndimage.binary_dilation(newwater, S8) & (z > LIMIT_M)
    coll_recs = []
    coll_mask = np.zeros((H, W), bool)
    for members, cb in clusters:
        zn_b, rc, chb = collapse_window(z, cls_after, lake_id, newwater, cb, geo3, seeds_c)
        if rc["seeds"]:
            Y0, Y1, X0, X1 = cb
            z[Y0:Y1, X0:X1] = np.where(land_after[Y0:Y1, X0:X1], zn_b, z[Y0:Y1, X0:X1])
            coll_mask[Y0:Y1, X0:X1] |= chb & land_after[Y0:Y1, X0:X1]
        coll_recs.append(rc)
    log(f"1,100 m collapse: seeds {int(seeds_c.sum())}, lowered {int(coll_mask.sum()):,}")
    # ---- zones + windows --------------------------------------------------------------------------------------------------
    changed = (z != z0) & land_after
    zones = np.zeros((H, W), np.uint8)
    windows = []
    for k, (members, cb) in enumerate(clusters):
        Y0, Y1, X0, X1 = cb
        sl = (slice(Y0, Y1), slice(X0, X1))
        zk = ndimage.binary_dilation(changed[sl] | newwater[sl], S8, iterations=ZONE_PAD) & land_after[sl]
        if (zones[sl][zk] != 0).any():
            raise SystemExit("REFUSED: zones overlap")
        zones[sl][zk] = k + 1
        yy, xx = np.nonzero(zk | newwater[sl])
        wy0, wy1 = max(0, Y0 + int(yy.min()) - WIN_PAD), min(H, Y0 + int(yy.max()) + WIN_PAD + 1)
        wx0, wx1 = max(0, X0 + int(xx.min()) - WIN_PAD), min(W, X0 + int(xx.max()) + WIN_PAD + 1)
        gid = f"{slug.upper()}-FX-W{k + 1:02d}"
        windows.append(dict(gazetteer_id=gid, label=int(k + 1), file=f"{slug}_window_{gid}.npy", origin=[int(wy0), int(wx0)],
                            shape=[int(wy1 - wy0), int(wx1 - wx0)], systems=[(todo[o - 1]["id"] if o <= len(todo) else r13_recs[o - len(todo) - 1]["id"])
                                                                   for o in (keys[i] for i in members)]))
    zones[newwater] = 255
    # ======================================================================================================================
    # 6. GATES
    # ======================================================================================================================
    water1 = sea_like | newwater
    wl1, _ = ndimage.label(water1, S4)
    main1 = int(np.bincount(wl1[ocean_main]).argmax())
    nw_conn = bool(np.all(wl1[newwater] == main1)) if newwater.any() else True
    r13_conn = [bool(main1 in set(np.unique(wl1[b["mask"]]).tolist())) for b in r13]
    del wl1
    st_ok, rise_ok, fork_ok, mouth_ok = True, True, True, True
    rise_rates = []
    for cd in todo:
        lam = cd["lambda_km"]
        if not (LAMBDA_KM[0] <= lam <= LAMBDA_KM[1]):
            rise_ok = False
        brs = cd["_tree"]
        if not brs[0]["cells"] or abs(float(bed[brs[0]["cells"][0] // W, brs[0]["cells"][0] % W]) + MOUTH_DEPTH_M) > 1e-4:
            mouth_ok = False
        for b in brs:
            for c_, d_ in zip(b["cells"], b["depth"]):
                if not newwater.flat[c_] or abs(float(bed.flat[c_]) + d_) > 1e-3:
                    st_ok = False
            for i in range(1, len(b["s"])):
                ds = b["s"][i] - b["s"][i - 1]
                rr = (b["depth"][i - 1] - b["depth"][i]) / ds
                rise_rates.append(rr)
                if not (RISE_M / LAMBDA_KM[1] - 1e-9 <= rr <= RISE_M / LAMBDA_KM[0] + 1e-9):
                    rise_ok = False
            if b["parent"] >= 0:
                pb = brs[b["parent"]]
                d_fork = pb["depth"][b["fork_station"]]
                d_exp = d_fork - RISE_M * (b["s_start"] - pb["s"][b["fork_station"]]) / lam
                if b["cells"] and abs(b["depth"][0] - d_exp) > 1e-6:
                    fork_ok = False
                if b["cells"] and b["depth"][0] > d_fork + 1e-9:
                    fork_ok = False
    lakes = (cls == 2) | (lake_id > 0) | (cls == 3)
    contact_before = lakes & ndimage.binary_dilation(sea_like, S8)
    contact_after = lakes & ndimage.binary_dilation(water1, S8)
    shore1 = land_after & ndimage.binary_dilation(newwater, S8)
    frag_new = 0
    for wv in windows:
        y0_, x0_ = wv["origin"]
        h_, w_ = wv["shape"]
        sl = (slice(y0_, y0_ + h_), slice(x0_, x0_ + w_))
        lb, nb = ndimage.label(dry[sl], S8)
        la_, na = ndimage.label(land_after[sl], S8)
        sz_a = np.bincount(la_.ravel())[1:]
        sz_b = np.bincount(lb.ravel())[1:]
        frag_new += max(0, int((sz_a < MIN_FRAGMENT_CELLS).sum()) - int((sz_b < MIN_FRAGMENT_CELLS).sum()))
    carve_grade_changed = (z0 != np.where(coll_mask, z0, z)) & ~newwater
    gates = dict(
        selection_count=bool(K == int(math.floor(FRAC * N + 0.5))),
        mouth_depth_minus_100=bool(mouth_ok),
        stations_bed_equals_rule=bool(st_ok),
        rise_within_5m_per_8_15km=bool(rise_ok),
        no_depth_reset_at_forks=bool(fork_ok),
        new_water_4connected_to_main_ocean=nw_conn,
        r13_bodies_connected=bool(all(r13_conn)),
        new_shore_le_1100=bool((z[shore1].max() if shore1.any() else 0.0) <= LIMIT_M + SCC.GATE_TOL_M),
        heights_changed_only_in_zones_and_new_water=bool(not ((z != z0) & (zones == 0)).any()),
        lakes_and_channels_bitexact=bool(np.array_equal(z[lakes], z0[lakes])),
        no_new_lake_sea_contact=bool(not (contact_after & ~contact_before).any()),
        land_never_raised=bool(not ((z > z0) & land_after).any()),
        locked_untouched_by_carve_and_grade=bool(not (carve_grade_changed & np.isin(cls, LOCKED)).any()
                                                  and not (newwater & np.isin(cls, LOCKED)).any()),
        new_water_at_sea_value=bool(np.all(z[newwater] == 0.0)),
        no_new_land_fragment=frag_new == 0,
        grade_profiles_found=all("failed" not in g for g in grade_recs.values()))
    log(f"gates: {gates}")
    # ======================================================================================================================
    # 7. THE LEDGER + OUTPUTS
    # ======================================================================================================================
    cell_area = None

    def km2(mask):
        yy, xx = np.nonzero(mask)
        if not yy.size:
            return 0.0
        _, _, ar = geo3.forward_cells(yy.astype(np.float64), xx.astype(np.float64))
        return float(ar.sum())

    for oid, cd in enumerate(todo, start=1):
        m = owner == oid
        cd["water_cells"] = int(m.sum())
        cd["water_km2"] = round(km2(m), 2)
        c0 = cd["_tree"][0]["cells"][0] if cd["_tree"][0]["cells"] else cd["cell"]
        y, x = divmod(c0, W)
        rv_ = int(recv[c0])
        hl, hr = cd["_tree"][0]["hw_used"][0] if cd["_tree"][0].get("hw_used") else (0.0, 0.0)
        py, px = cd["_tree"][0]["perp"][0] if cd["_tree"][0]["perp"] else (0.0, 0.0)
        tla, tlo = latlon(geo3, [y + py * hl, y - py * hr], [x + px * hl, x - px * hr])
        sea_pt = [rv_ // W, rv_ % W] if rv_ >= 0 else None
        cd["marine_connector"] = dict(
            mouth_native=[y, x], mouth_latlon=[cd["lat"], cd["lon"]], mouth_bed_m=-MOUTH_DEPTH_M, water_surface_m=0.0,
            mouth_width_km=round(cd["mouth_width_km"], 3),
            mouth_transect_latlon=[[round(float(tla[0]), 5), round(float(tlo[0]), 5)], [round(float(tla[1]), 5), round(float(tlo[1]), 5)]],
            receiving_water=dict(native=sea_pt, cls=cd["recv_cls"], body=("main_ocean" if (sea_pt and ocean_main[sea_pt[0], sea_pt[1]])
                                                                           else "R13_fjord_body")),
            wall_rule=WALL_RULE["rule"], floor="flat at the station depth (native storage)",
            sill=None, note="the marine stage joins the -100 m mouth to its shelf / channel bed; a sill rule for the R117-1 fjords "
                            "is the marine stage's design (R117-6)")
        cd["termination_summary"] = {}
        for b in cd["_tree"]:
            cd["termination_summary"][b["term"]] = cd["termination_summary"].get(b["term"], 0) + 1
    r13_out = []
    for rr in r13_recs:
        m = owner == rr["oid"]
        rec = FM.mouth_record(rr["id"], rr["crossing"], rr["gm"], m, z0, geo3, rr["cell_km"][0], rr["cell_km"][1],
                              water_old, H, W, rr["natural_width_km"])
        sill_note = (f"R119-3: the R13 mouth floor is carved at -{a.r13_mouth_depth_m:g} m (not the R117-1 -100 m mouth "
                     f"rule, which the rest of the fjord extensions keep); the marine stage realizes the R117-6 sill "
                     f"({R13_SILL_M:g} m) " + ("at the same depth as the carved mouth floor" if abs(a.r13_mouth_depth_m - R13_SILL_M) < 1e-9
                     else f"({'deeper than' if R13_SILL_M > a.r13_mouth_depth_m else 'shallower than'} the carved -{a.r13_mouth_depth_m:g} m mouth floor)"))
        rec.update(width_km=rr["natural_width_km"], width_rule="the fjord's natural width at the crossing (R117-1): the body's "
                   "span perpendicular to the crossing, 0.5-3 km inside the body, median", width_samples_km=rr["width_samples_km"],
                   fjord_body_km2=rr["body_km2"], fjord_body_cells=rr["body_cells"], crossing=rr["crossing"],
                   candidates=rr["candidates"], channel_bed_m=-a.r13_mouth_depth_m, sill_contract=dict(depth_m=R13_SILL_M,
                   authority="R117-6 (ADQ-186 a)", note=sill_note),
                   water_cells=int(m.sum()), water_km2=round(km2(m), 2), grade=grade_recs.get(rr["id"]))
        r13_out.append(rec)
    for cd in cands:
        if cd.get("selected") and cd not in todo:
            cd["carved"] = False
    for cd in todo:
        cd["carved"] = True
        cd["grade"] = grade_recs.get(cd["id"])
    ledger = dict(producer=Path(__file__).name, slug=slug, date=str(date.today()),
                  authority="R117-1 (ADQ-183); AUTHOR_REQUEST.txt + follow-ups 1-3; R116-4 + R117-6 (the R13 mouths); "
                            "R107-7 / R108-1 (1,100 m); D29 (windowed integrity)",
                  params=params, summary=dict(summary, carved=len(todo), smoke_subset=len(todo) != len(sel),
                                              new_water_cells=int(newwater.sum()), new_water_km2=round(km2(newwater), 1),
                                              land_lowered_cells=int(changed.sum()), collapse_lowered_cells=int(coll_mask.sum())),
                  gates=gates, r13_mouths=r13_out, collapse=coll_recs, windows=windows,
                  candidates=[dict(cand_rec(cd, cd.get("selected", False)),
                                   **{k: cd[k] for k in ("carved", "water_cells", "water_km2", "marine_connector",
                                                         "termination_summary", "grade") if k in cd})
                              # F4 FIX: "grade" (includes D_grade_km, computed in the grade pass) was missing from
                              # this whitelist -- cd["grade"] is set for every carved (todo) candidate above.
                              for cd in cands], log=logs)
    np.save(out / f"{slug}_elev_fjordext.npy", z)
    np.save(out / f"{slug}_fjordext_bed.npy", bed)
    np.save(out / f"{slug}_fjordext_zones.npy", zones)
    for wv in windows:
        y0_, x0_ = wv["origin"]
        h_, w_ = wv["shape"]
        np.save(out / wv["file"], np.ascontiguousarray(z[y0_:y0_ + h_, x0_:x0_ + w_]))
    np.savez_compressed(out / "candidates.npz", y=np.array([cd["y"] for cd in cands], np.int32),
                        x=np.array([cd["x"] for cd in cands], np.int32),
                        area=np.array([cd["area_km2"] for cd in cands], np.float32),
                        eligible=np.array([cd["eligible"] for cd in cands]), selected=np.array([cd["selected"] for cd in cands]),
                        owner=owner.astype(np.int32))
    (out / "fjord_extension.json").write_text(json.dumps(ledger, indent=1, default=float), encoding="utf-8")
    if not all(gates.values()):
        raise SystemExit(f"REFUSED: gates failed {[k for k, v in gates.items() if not v]} (the ledger is written for diagnosis; "
                         f"no partition)")
    # ---- the partition generation -------------------------------------------------------------------------------------------
    outp.mkdir(parents=True)
    with np.load(pdir / f"{slug}_partition.npz") as P:
        Pn = {k: (P[k].copy() if P[k].ndim == 2 else P[k]) for k in P.files}
    Pn["cls"][newwater] = 1
    for key in ("lake_id", "valley_id", "corridor_id"):
        if key in Pn:
            Pn[key][newwater] = 0
    Pn["land_final"][newwater] = False
    part_ok = all(np.array_equal(Pn[k][~newwater], (np.load(pdir / f"{slug}_partition.npz")[k])[~newwater])
                  for k in ("cls", "lake_id", "valley_id", "corridor_id", "land_final") if k in Pn)
    if not part_ok:
        raise SystemExit("REFUSED: the partition changed off the new water")
    meta = dict(producer=Path(__file__).name, slug=slug, date=str(date.today()), authority=ledger["authority"],
                derived_from=str(pdir.name), heights=str(hp),
                change="the new fjord water (R117-1 systems + the R13 mouths) turned to cls 1 (fjord), ids 0; every other cell identical")
    Pn["_meta"] = np.array(json.dumps(meta))
    np.savez_compressed(outp / f"{slug}_partition.npz", **Pn)
    pj = pdir / f"{slug}_partition.json"
    if pj.exists():
        jd = json.loads(pj.read_text(encoding="utf-8"))
        names = ["ocean", "fjord", "lake", "channel", "range", "lone", "hill", "pass_authored", "valley", "pass_corridor",
                 "rift", "margin", "plain"]
        vals, cnts = np.unique(Pn["cls"], return_counts=True)
        jd.update(generation=outp.name, derived_from=pdir.name, producer=Path(__file__).name, change=meta["change"],
                  class_px={names[int(v)] if int(v) < len(names) else str(int(v)): int(n) for v, n in zip(vals, cnts)},
                  fjord_extension=dict(systems=len(todo), r13_mouths=len(r13_out), new_water_cells=int(newwater.sum())))
        (outp / f"{slug}_partition.json").write_text(json.dumps(jd, indent=1), encoding="utf-8")
    rp = pdir / f"{slug}_elev_feathered.npy"
    if rp.exists():
        zr = np.load(rp)
        zr[newwater] = 0.0
        np.save(outp / f"{slug}_elev_feathered.npy", zr)
    for extra in ("promotion.json",):
        if (pdir / extra).exists():
            (outp / extra).write_bytes((pdir / extra).read_bytes())
    report = dict(producer=Path(__file__).name, slug=slug, date=str(date.today()), authority=ledger["authority"],
                  splice_authority="R117-1 (the fjord extension; the R13 mouths); D29 (why windowed)",
                  inputs=dict(heights=dict(path=str(hp), sha256=sha256(hp)),
                              partition=dict(path=str(pdir / f"{slug}_partition.npz"), sha256=sha256(pdir / f"{slug}_partition.npz")),
                              fjord_regions=str(a.fjord_regions), field=str(a.field), sinks=str(sp)),
                  gates=gates, summary=ledger["summary"], windows=windows,
                  outputs=dict(heights=f"{slug}_elev_fjordext.npy", bed=f"{slug}_fjordext_bed.npy", zones=f"{slug}_fjordext_zones.npy",
                               windows=[w_["file"] for w_ in windows], partition=str(outp.name), ledger="fjord_extension.json"))
    (out / "report.json").write_text(json.dumps(report, indent=1, default=float), encoding="utf-8")
    (outp / "report.json").write_text(json.dumps(dict(producer=Path(__file__).name, generation=outp.name, derived_from=pdir.name,
                                                      new_water_cells=int(newwater.sum()), companion=str(out.name)), indent=1),
                                      encoding="utf-8")
    print(f"FJORD_EXT_OK {slug}: eligible {N}, selected {K}, carved {len(todo)} systems + {len(r13_out)} R13 mouths; "
          f"{int(newwater.sum())} cells to water; {len(windows)} windows")


if __name__ == "__main__":
    main()
