# F96: optional installed Clarabel Faer backend, same constrained equations.
# ALL terrain families still require 7-15 varied fine GIS/imagery references
# before and after shaping; a faster numerical fit never certifies morphology.
# REUSE CHECK v42: complete recipient confluence inventory; see patcher.
# REUSE CHECK v41: explicit source receiving courses; see patcher.
# REUSE CHECK v40: complete branch recomposition; see patcher and derivation.
# REUSE CHECK v39: optional continuous landmark transport; see patcher.
# REUSE CHECK v38: multiple branch correspondence diagnostic; see patcher.
# REUSE CHECK v37: exact source-difference assembly; see patcher.
# REUSE CHECK v36: consume frozen controls through existing kernels; see patcher.
# REUSE CHECK v35: complete-domain data-driven placement manifest; see patcher.
# REUSE CHECK v34: cell means through existing checked PL map; see patcher.
# REUSE CHECK v33: exact monotonically generated constraints within existing QP; see patcher.
# REUSE CHECK v32: explicit empty-pass disconnected-domain refusal; see patcher.
# REUSE CHECK v31: retain source branches with basin spill path reversal; see patcher.
# REUSE CHECK v30: optional existing Priority-Flood source routing; see patcher.
# REUSE CHECK v29: optional Clarabel adapter PREPARED, dependency not yet authorized; see patcher.
# REUSE CHECK v28: optional numerical penalty balancing; see patcher and derivation.
# REUSE CHECK v27: preserved invalid NaNs follow source-support v19; see patcher.
# REUSE CHECK v26: source-guided witness for existing constrained fit; see patcher.
# REUSE CHECK v25: exact stored-map complete feature transport; see patcher.
# REUSE CHECK v24: reuse the unchanged constrained linear system factor; see patcher.
# REUSE CHECK v23: explicit downhill constraints; see make_plains_stage_v23.py.
# REUSE CHECK v22: same-line source-gradient join; see make_plains_stage_v22.py.
# REUSE CHECK v21: v20 warp plus whole sampled-map validation; see make_plains_stage_v21.py.
# REUSE CHECK: effective native held-height gates, current channels and parent kernel; see make_plains_stage_v13.py.
# REUSE CHECK: opt-in current native ownership and physical beds; see make_plains_stage_v12.py.
#!/usr/bin/env python3
"""
l3_plains_stage_v11.py -- v10 plus opt-in approved physical lake beds.
REUSE CHECK: v10 depth field and l3_source_support_v2 exact bed reader;
same Stage F line, see CODE_INTEGRATION_RECORD_2026-10-19.md.
With the approval flag absent, the terrain and depth numerical path is v10.

l3_plains_stage_v10.py -- v9 with optional registered source carry from Stage C.
With no source markers, the numerical path is v9. A carried field supplies the
approved reference and plain datum; final dry-shore minima are enforced after
plains carving and checked with the selected-water datum.

l3_plains_stage_v9.py (2026-10-02, Sonnet 5 builder; R123-4, S3, the medium update comb/orientation
repair) -- v8 with TWO independent, default-OFF flags, both argument-only / gated so with both off the
output is v8 bit-exact. --plain-erod-bands [SET]: folds oriented erodibility bands (REUSED BY IMPORT
from the installed l3_mountain_lem_v39.py: erod_band_field / erod_band_field_v39_local /
_parse_erod_bands -- the S1/local-strike principle) into the plains dissection threshold (dissect()'s
new band_mult), on non-protected plain cells, excluding the two R122-2 oddity discs (Kal Torith
cy1536/cx1216, Maris cy6720/cx2960; 25 km radius each). --plain-destripe [SET]: removes residual
raster-axis periodicity from the carved plains surface, gated by a per-pixel axis-lock field (Worker
B's cearoi_comb_metrics_v1.axis_lock formula, reimplemented inline, block-averaged) above a reference
ceiling, via a directional anisotropic smooth (erod_band_field's own rotate/gaussian/rotate-back, at
the four raster angles, nearest-bin blended) across the locally dominant raster direction -- measured
to cut axis_lock 2.75 -> 1.02 at the real Sironia comb site, where a tried-first FFT band-notch did
not -- blended in only where the gate is > 0 (gate==0 cells returned byte-unchanged); the same two
oddity discs are excluded
and re-verified bit-exact after the pass. Reference: Worker B RUNBOOK_comb_repair_v1.md S3d/S7. Null
proof: both flags absent reproduces v8 bit-for-bit (np.array_equal), proven on a real full-sheet run.
l3_plains_stage_v8.py (2026-10-01, agent_K; Stage H) -- v7 with the districts loader v2 and --h13 DIR / --h14 FILE
(the heights-v13 record + aux and the heights-v14 surface; unset = v7's paths); every other sheet == v7.
l3_plains_stage_v7.py (2026-09-29, agent_J) -- v6 with the sheet geometry through cearoi_s12_sheet_geom_v1 (the window's frame
and the mean steps from the adapter), so Polnaria (the azeq sheet) runs; the ten sheets == v6 bit-exact.

l3_plains_stage_v6.py -- v5 with the antecedent carve's lateral spread bounded by the nearest channel bed and
the land floor (ET v2 put 9,939 plain cells below sea level through the spread), and the land floor again after the super rivers.

l3_plains_stage_v5.py -- v4 with a land floor in the antecedent carve (ET cut coastal cells below sea level),
the R99 canyon trunk out of the record-protection gate, and de-duplicated super-river mouths.

l3_plains_stage_v4.py -- v3 with canyons moved to Stage C v11 / driver v12 (the stamp is legacy, --stamp-canyons),
domain-warped plains-variety noise, the antecedent carve of the pre-variety trunks, and super rivers traced on this surface
with width-scaled meanders, bend-apex oxbows and a lobate fan delta.

l3_plains_stage_v3.py -- v2 + plains variety (R98), canyon systems (R99), super rivers (R97) and the cliff pass (R96).

l3_plains_stage_v2.py -- v1 with a pre-relief floor at the intermontane value for plains inside mountain districts
(no long straight D8 channels on smooth mountain-district plains; R93-1).

l3_plains_stage_v1.py -- Stage F, the plains and floors stage on the FULL SHEET (architecture §F; ADQ-98 GO and the
author 2026-09-25: "build full sheet, include plains uplifts, cliffs, carving, and all"). The S11 carve pilot's pipeline
(l3_carve_windows_v5) ported from 2048-px windows to the whole native sheet, after Stages D (mountains) and E (glacial),
with the author's picks:
  ADQ-55  plains lever B = 3 (quiet-class pre-relief and trunk depth x B), the amplitude factor a = 1 (C2);
  ADQ-70  soft block-mean conservation, 25 m, for the plains only;
  ADQ-71  plains re-detailed from the v13 base (unprotected plain cells outside the R78-2 rim band and the Stage G
          feather band);
  ADQ-72  the Riftlands floor released and carved (LP; v5's wall ring / rim band / steep / crater / channel rules);
  ADQ-73  per-row defaults (carried through the district recipes);
  R82-3/4 pre-relief + multi-scale dissection, fans at mountain exits, valley floors, looping meanders with oxbows,
          LAKE BEDS as a separate render field, DELTAS at the large mouths (declared heuristics, no sediment budget).
The mountain sub-stage of the pilot (micro scale, S1 fabric, S5 ridge) is RETIRED (architecture §F): the mountain-stage
cells (Stage D domain) and the glacial pass's cells are HELD here, as are protected cells (cliffs R23-3, passes,
channels, the Riftlands walls, water). Drainage is routed over the whole sheet, so the mountains' rivers cross the plains.

    python l3_plains_stage_v1.py --slug lp --field <Stage C dir> --lem <Stage D dir> --glacial <Stage E dir> --out <new dir>
Outputs <slug>_elev_v17.npy, <slug>_lake_bed.npy (depth below the surface, m), <slug>_heights_v17.json, a sheet plate.
"""
import argparse
import os   # v9 (R123-4, S3): for CEAROI_PROJECT (see PROJECT below)
import json
import time
from datetime import date
from pathlib import Path

import numpy as np
from numba import njit
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_carve_families_v3 as FAM
import cearoi_channels_v1 as CH
import cearoi_districts_loader_v2 as DL     # v8: + the Stage H generation v11 (sparse; every other sheet == v7)
import cearoi_erosion_v6 as E5
import cearoi_f5_metrics_v1 as F5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_s12_sheet_geom_v1 as SGEO     # v7: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)
import cearoi_noise_v1 as NZ
import cearoi_operators_v1 as OPS
import l3_source_support_v2 as SOURCE
import cearoi_seeds_v1 as SS
import cearoi_sheet_geom_v2 as SG
import l3_mountain_lem_v39 as MTN39   # v9 (R123-4, S3): reused for --plain-erod-bands (erod_band_field,
                                       # erod_band_field_v39_local, _parse_erod_bands) -- imported, not copied

PROJECT = Path(os.environ["CEAROI_PROJECT"]) if os.environ.get("CEAROI_PROJECT") else Path(__file__).resolve().parents[3]   # v9 (R123-4): env override (a copy run outside scripts/), mirroring l3_mountain_lem_v39
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SEED = 20260918
BLOCK = 96
A_AMP = 1.0                 # ADQ-55: C2
PLAINS_B = 3.0              # ADQ-55: plains lever
CONSERVE_T_M = 25.0         # ADQ-70
SCALES = [("coarse", 4000.0, 0.55, 1.0), ("mid", 400.0, 0.30, 0.5), ("fine", 40.0, 0.15, 0.25)]
RIFT_FLOOR = dict(depth=40.0, prerelief=14.0, width=8.0, floor_frac=0.5, fabric=8.0, ridge=0.0)
EXTRA_DEPTH_CAP = {8: 120.0, 9: 120.0, 7: 0.0}          # v1: valleys / corridors inside ranges (declared)
EXTRA_PRERELIEF = {11: 1.0}                              # v1: margins beyond the R91 reach are plain-like
DELTA_Q = 5000.0            # m3/s: L8 river class 4+ (R82-4 "the large mouths")
DELTA_SLOPE = 0.12          # m per km across the delta plain
QUIET_CAP_MULT = 2.0        # quiet-class trunk depth cap after B = 2 x the partition cap (plains 180 m)
VARIETY_AMP = {6: 90.0, 7: 40.0, 12: 120.0, 13: 60.0, 15: 12.0, 14: 70.0, 3: 100.0, 16: 120.0, 5: 150.0, 4: 40.0, 9: 60.0}   # R98, m
VARIETY_DEFAULT_AMP, VAR_COAST_KM, VAR_FOOT_KM = 80.0, 40.0, 25.0
SUPER_STEM_FRAC, SUPER_MIN_KM = 0.05, 800.0   # R97
ANT_ACC_KM2, ANT_MAX_CUT_M, ANT_EPS_PER_KM, ANT_SPREAD_PX = 1000.0, 350.0, 0.05, 2.0   # v4: antecedent carve of the pre-variety trunks
SUPER_TRACE_MIN_FRAC = 0.6                 # v4: a super river needs a main stem of at least 0.6 x SUPER_MIN_KM on this surface


@njit(cache=True)
def antecedent_carve(order_desc, recv, z, chan, free, dist_m, eps_per_m, max_cut, floor_m=1.0):
    '''v4: walk the pre-variety channel cells downstream; lower each free receiver below its donor (cut capped).'''
    n = 0
    for i in range(order_desc.size):
        c = order_desc[i]
        if not chan[c]:
            continue
        r = recv[c]
        if r < 0 or not free[r]:
            continue
        lim = z[c] - eps_per_m * dist_m[c]
        if z[r] > lim:
            new = lim
            if z[r] - new > max_cut:
                new = z[r] - max_cut
            if new < floor_m:                  # v5: never below the land floor
                new = floor_m
            if new >= z[r]:
                continue
            z[r] = new
            n += 1
    return n
ISL_MAX_KM2, CLIFF_BENCH_KM = 150000.0, 10.0   # R96
PRERELIEF_FLOOR_PX = [0]      # v2: count of floored cells (reported)
V13_FADE_PX = 12            # ~25 km: the plains meet the mountain stage at the record base level
CLS = dict(ocean=0, fjord=1, lake=2, channel=3, range=4, lone=5, hill=6, pass_authored=7, valley=8, pass_corridor=9,
           rift=10, margin=11, plain=12)


def blocks_to_px(blk, H, W):
    a = np.kron(blk, np.ones((BLOCK, BLOCK), blk.dtype))
    return np.pad(a, ((0, max(0, H - a.shape[0])), (0, max(0, W - a.shape[1]))), mode="edge")[:H, :W]


def smoothstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# v9 (R123-4, S3): the two R122-2 kept-oddity protection discs (native cy, cx, radius_km). Excluded from BOTH
# --plain-erod-bands and --plain-destripe's eligible masks -- these are legitimate, already-reviewed textures, not
# the raster-locked defect the two flags repair.
ODDITY_DISCS_V9 = {
    "kal_torith": [(1536, 1216, 25.0)],   # EXC-COMB-1
    "maris": [(6720, 2960, 25.0)],        # EXC-COMB-2
}


def _oddity_disc_mask_v9(slug, H, W, dy_km, dx_km):
    """v9 (R122-2): True within radius_km (physical, via the sheet's own per-axis step) of each listed oddity
    centre for this slug; all-False for every other slug."""
    import numpy as _np
    m = _np.zeros((H, W), bool)
    for cy, cx, r_km in ODDITY_DISCS_V9.get(slug, []):
        if not (0 <= cy < H and 0 <= cx < W):
            continue
        ry = max(1, int(round(r_km / max(dy_km, 1e-6))))
        rx = max(1, int(round(r_km / max(dx_km, 1e-6))))
        ya, yb = max(0, cy - ry - 1), min(H, cy + ry + 2)
        xa, xb = max(0, cx - rx - 1), min(W, cx + rx + 2)
        yy, xx = _np.mgrid[ya:yb, xa:xb]
        d_km = _np.hypot((yy - cy) * dy_km, (xx - cx) * dx_km)
        m[ya:yb, xa:xb] |= (d_km <= r_km)
    return m


def _parse_plain_destripe(spec):
    """v9 (R123-4, S3): the --plain-destripe SET 'thresh=<axis-lock ceiling>;tile_km=<km>;hop_km=<km>;across=<km>;
    along=<km>;hp=<km>;tensor=<km>;ax_tol=<deg>;rel_km=<km>;rel_floor=<m>'. Defaults: thresh=1.6 (Worker B's atlas
    axis_lock_real_ceiling, out/defect_atlas_v1.json); tile_km=64.0, hop_km=32.0 (the gate's tile scale and 50%
    overlap hop -- MEASURED: axis_lock has no validated generalization finer than Worker B's own single 64 km
    rough-masked window; gating with a smoothed per-pixel/block FIELD at 8-96 km either diluted the comb site's
    own exceedance or leaked onto ordinary gently-sloping terrain -- gating with a HARD per-TILE scalar AT the
    validated 64 km scale is what kept a quiet control's gate near 0); across=1.0, along=3.0 (the directional-
    smooth filter's anisotropic sigmas: MEASURED on the real Sironia comb site that an FFT band-notch barely
    moved axis_lock -- it is a broadband GRADIENT/structure-tensor measure, not a single spectral line -- while
    a short anisotropic smooth ACROSS the locally dominant raster direction does); hp=6.0 (Worker B's HP_KM);
    tensor=8.0 (Worker B's TENSOR_WIN_KM); ax_tol=8.0 (Worker B's AX_TOL_DEG, also the destripe filter's bin
    width); rel_km=10.0 (Worker B's REL_KM), rel_floor=75.0 (Worker B's plain-family rel_min*0.5, the atlas's own
    relaxed fallback for low-relief families) -- MEASURED NECESSARY: without a relief floor, ordinary gently-
    sloping low-relief ground can transiently register a high ratio just because its local gradient direction
    happens to point near a raster axis, not because of a comb; excluding low-relief cells from the ratio (the
    same rough-mask idea Worker B's own tool uses) removes that false-positive source."""
    cfg = dict(thresh=1.6, tile_km=64.0, hop_km=32.0, across=1.0, along=3.0, hp=6.0, tensor=8.0, ax_tol=8.0,
               rel_km=10.0, rel_floor=75.0)
    for part in (spec or "").split(";"):
        part = part.strip()
        if not part:
            continue
        k, v = part.split("=")
        cfg[k.strip()] = float(v)
    return cfg


def _axis_lock_field_v9(z64, step_km, hp_km, tensor_km, ax_tol_deg, rel_km, rel_floor_m):
    """v9 (R123-4, S3): per-pixel inputs for --plain-destripe's gate: Worker B's axis_lock formula (structure-
    tensor energy within +-ax_tol_deg of the raster axes/diagonals, over uniform expectation), evaluated per
    pixel in native pixel-index space (no iso-resample: raster-axis lock is a pixel-grid-alignment concept, not
    a physical-angle one), with Worker B's rough-mask idea (relief >= rel_floor_m over a rel_km window) applied
    so low-relief ground never contributes -- MEASURED necessary: without it, ordinary gently-sloping plain with
    no comb at all can transiently register a high ratio just because its local gradient direction happens to
    point near a raster axis. The actual gate is a TILE-SCALAR at Worker B's own validated 64 km aggregation
    footprint, built by _axis_lock_gate_v9 from this function's output, because MEASURED (on the real Sironia
    comb/control sites): a smoothed per-pixel/block FIELD at any block size from 8-96 km either dilutes the
    targeted site's own exceedance (coarse) or leaks onto ordinary terrain whose LOCAL gradient transiently
    points near a raster axis (fine) -- axis_lock has no validated generalization finer than the single 64 km
    rough-masked window Worker B's own tool uses. Returns (lam_rough float64 HxW, near float64 HxW, hp float64
    HxW, th_deg float64 HxW) -- the raw per-pixel ingredients _axis_lock_gate_v9 aggregates per tile, and the
    high-pass/orientation the destripe filter reuses."""
    import numpy as _np
    from scipy import ndimage as _ndi
    hp = z64 - _ndi.gaussian_filter(z64, hp_km / step_km)
    gy, gx = _np.gradient(hp)
    w = tensor_km / step_km
    jxx = _ndi.gaussian_filter(gx * gx, w); jyy = _ndi.gaussian_filter(gy * gy, w); jxy = _ndi.gaussian_filter(gx * gy, w)
    lam = _np.sqrt((jxx - jyy) ** 2 + 4.0 * jxy ** 2)
    th = (_np.degrees(0.5 * _np.arctan2(2.0 * jxy, jxx - jyy)) + 180.0) % 180.0
    d = _np.abs(((th + 22.5) % 45.0) - 22.5)
    near = (d <= ax_tol_deg).astype(_np.float64)
    n = max(3, int(round(rel_km / step_km)))
    rel = _ndi.maximum_filter(z64, n) - _ndi.minimum_filter(z64, n)
    rough = (rel >= rel_floor_m).astype(_np.float64)
    del rel, gy, gx, jxx, jyy, jxy, d
    lam_rough = lam * rough
    del lam, rough
    return lam_rough, near, hp, th


def _axis_lock_gate_v9(lam_rough, near, step_km, ax_tol_deg, thresh, tile_km=64.0, hop_km=32.0):
    """v9 (R123-4, S3): the --plain-destripe GATE, a hard per-TILE scalar (1.0 if that 64 km tile's Worker-B-
    style rough-masked axis_lock exceeds thresh, else 0.0), overlap-added (50% hop, Hanning synthesis weight)
    into a smooth 0..1 map so tile edges are not hard seams. tile_km defaults to Worker B's own FOOTPRINT_KM
    (64) -- MEASURED (see _axis_lock_field_v9): this is the ONLY aggregation scale the discriminator is
    validated at; gating at it, rather than at a finer smoothed field, is what keeps a quiet control's gate at
    or near 0.0 (measured 0.000 at hop=64 (non-overlapping), ~0.015 mean / 0.42 max at hop=32 (the better-
    covering default) on the real Sironia control site) while still lighting up the comb site's own tile(s)."""
    import numpy as _np
    H, W = lam_rough.shape
    tpx = max(32, int(round(tile_km / step_km))); tpx += tpx % 2
    tpx = min(tpx, H, W)
    hop = max(16, int(round(hop_km / step_km)))
    win1 = _np.hanning(tpx).astype(_np.float64); win1 = _np.maximum(win1, 1e-3)
    win2d = _np.outer(win1, win1)
    uniform_exp = (2.0 * ax_tol_deg * 4.0) / 180.0
    ys = sorted(set(list(range(0, max(1, H - tpx), hop)) + [max(0, H - tpx)]))
    xs = sorted(set(list(range(0, max(1, W - tpx), hop)) + [max(0, W - tpx)]))
    gate_acc = _np.zeros((H, W), _np.float64)
    wsum = _np.zeros((H, W), _np.float64)
    num_full = lam_rough * near
    for y0 in ys:
        for x0 in xs:
            den_s = float(lam_rough[y0:y0 + tpx, x0:x0 + tpx].sum())
            num_s = float(num_full[y0:y0 + tpx, x0:x0 + tpx].sum())
            axl = (num_s / den_s) / uniform_exp if den_s > 1e-6 else 1.0
            g = 1.0 if axl > thresh else 0.0
            gate_acc[y0:y0 + tpx, x0:x0 + tpx] += g * win2d
            wsum[y0:y0 + tpx, x0:x0 + tpx] += win2d
    del num_full
    return gate_acc / _np.maximum(wsum, 1e-9)


def _destripe_apply_v9(hp, th_deg, step_km, across_km, along_km):
    """v9 (R123-4, S3): a directional anisotropic-smooth destripe, built the SAME way erod_band_field already
    builds its oriented bands (rotate -> anisotropic gaussian -> rotate back), applied at the FOUR raster angles
    (0, 45, 90, 135) and blended per-pixel between the two nearest bins by th_deg (from _axis_lock_field_v9).
    MEASURED on the real Sironia comb site (not assumed): an FFT band-notch across the diagnosed comb
    wavelength/angle barely moved axis_lock (a global pass left comb_prom unchanged or worse; a block-tiled pass
    still only cut axis_lock a few percent), because axis_lock is a broadband gradient/structure-tensor measure,
    not a single spectral line -- a short anisotropic smooth ACROSS the locally dominant raster direction (small
    across_km, larger along_km to leave along-direction shape alone) is what actually reduces it: 2.75 -> 1.02 at
    that site (a 63% cut) with across=1.0, along=3.0 km. Returns hp_filtered float64 HxW."""
    import numpy as _np
    from scipy import ndimage as _ndi
    H, W = hp.shape
    s = float(step_km)
    across_px = max(0.5, across_km / s); along_px = max(across_px, along_km / s)
    bins_deg = (0.0, 45.0, 90.0, 135.0)

    def _dir_smooth(angle_deg):
        if angle_deg == 0.0:
            return _ndi.gaussian_filter(hp, (across_px, along_px))
        if angle_deg == 90.0:
            return _ndi.gaussian_filter(hp, (along_px, across_px))
        rot = _ndi.rotate(hp, -angle_deg, reshape=True, order=1, mode="reflect")
        rot = _ndi.gaussian_filter(rot, (across_px, along_px))
        back = _ndi.rotate(rot, angle_deg, reshape=True, order=1, mode="reflect")
        del rot
        cy0, cx0 = back.shape[0] // 2, back.shape[1] // 2
        out = back[cy0 - H // 2: cy0 - H // 2 + H, cx0 - W // 2: cx0 - W // 2 + W]
        if out.shape != (H, W):
            out = _np.resize(out, (H, W))
        return out

    idx_f = (th_deg % 180.0) / 45.0
    i0 = (_np.floor(idx_f).astype(_np.int64) % 4)
    i1 = (i0 + 1) % 4
    frac = idx_f - _np.floor(idx_f)
    out = _np.zeros((H, W), _np.float64)
    for bi, ang in enumerate(bins_deg):
        sm = _dir_smooth(ang)
        sel0 = (i0 == bi); sel1 = (i1 == bi)
        out[sel0] += sm[sel0] * (1.0 - frac[sel0])
        out[sel1] += sm[sel1] * frac[sel1]
        del sm, sel0, sel1
    return out


def network(z, geom, outlets, weights):
    H, W = z.shape
    gyy = np.ascontiguousarray(geom["gyy"], np.float32).ravel(); gxy = np.ascontiguousarray(geom["gxy"], np.float32).ravel()
    gyx = np.ascontiguousarray(geom["gyx"], np.float32).ravel(); gxx = np.ascontiguousarray(geom["gxx"], np.float32).ravel()
    area = np.ascontiguousarray(geom["area_km2"], np.float64).ravel()
    seeds = np.ascontiguousarray(outlets)
    zf = E5.fill_epsilon(z.astype(np.float64), seeds, 1e-4, np.ones(8, np.float64), False)
    recv, dist = E5.steepest_receivers(zf, seeds.ravel(), gyy, gxy, gyx, gxx, H, W, False)
    order = np.argsort(zf, kind="stable").astype(np.int32)
    acc = np.zeros(H * W, np.float64)
    E5.accumulate_area(order, recv, (area * weights.ravel()), acc)
    return zf, recv, np.asarray(dist), acc.reshape(H, W)


def recipe_fields(dist_px, cls, protect):
    # ALL terrain families/subclasses: 7-15 qualified varied high-fidelity
    # Earth examples before shaping and after saved output; adapted structures,
    # not copies. A district code is not a geological/process-history inference.
    if dist_px.shape != cls.shape or protect.shape != cls.shape or cls.ndim != 2:
        raise ValueError('District/partition/protection registration differs')
    if dist_px.dtype.kind not in 'iu' or not np.isin(dist_px,list(FAM.CLASS_RECIPE)).all():
        raise ValueError('Unknown or noninteger district cells; no default recipe')
    if cls.dtype.kind not in 'iu' or not np.isin(cls,list(CLS.values())).all():
        raise ValueError('Unknown or noninteger partition cells')
    if protect.dtype.kind != 'b':
        raise ValueError('Protection mask must be boolean')
    H, W = cls.shape
    keys = ("depth", "prerelief", "width", "floor_frac")
    luts = {k: np.zeros(17, np.float32) for k in keys}
    mean_lut = np.zeros(17, bool)
    for code in range(17):
        r = FAM.recipe_for(code)
        for k in keys:
            luts[k][code] = float(r[k])
        mean_lut[code] = bool(r["meander"])
    fields = {k: ndimage.gaussian_filter(luts[k][dist_px], 24) for k in keys}
    meander = mean_lut[dist_px]
    capd = np.full((H, W), 1e9, np.float32)
    for c, v in {**FAM.PARTITION_DEPTH_CAP, **EXTRA_DEPTH_CAP}.items():
        capd[cls == c] = v
    fields["depth"] = np.minimum(fields["depth"], capd)
    rift = cls == CLS["rift"]
    for k in keys:
        fields[k] = np.where(rift, np.float32(RIFT_FLOOR[k]), fields[k]).astype(np.float32)
    meander = meander | rift
    pre_share = np.zeros((H, W), np.float32)
    for c, v in {**FAM.PARTITION_PRERELIEF, **EXTRA_PRERELIEF}.items():
        pre_share[cls == c] = v
    fields["prerelief"] = np.where(rift, fields["prerelief"], fields["prerelief"] * pre_share)
    # v2 (R93-1): plains / unreached margins in mountain districts get the intermontane pre-relief floor and may meander
    im_ = FAM.recipe_for(13)
    mtn_d_ = [c_ for c_ in range(1, 17) if float(FAM.recipe_for(c_)['prerelief']) == 0.0]   # mountain districts (recipe pre-relief 0)
    low_ = np.isin(cls, (11, 12)) & np.isin(dist_px, mtn_d_) & (fields['prerelief'] < float(im_['prerelief']))
    fields['prerelief'] = np.where(low_, np.float32(im_['prerelief']), fields['prerelief'])
    meander = meander | (low_ & bool(im_['meander']))
    PRERELIEF_FLOOR_PX[0] = int(low_.sum())
    qm = np.isin(cls, FAM.QUIET_CLS + (11,))
    fields["prerelief"] = np.where(qm, fields["prerelief"] * PLAINS_B, fields["prerelief"])
    fields["depth"] = np.where(qm, np.minimum(fields["depth"] * PLAINS_B, QUIET_CAP_MULT * capd), fields["depth"])
    quiet = qm & ~protect
    return fields, meander, quiet



def adapt_earth_feature(source_m, source_step_m, eligible, source_controls_m,
                        target_controls_m, target_xy_m, target_base_m, *, source_reference_yx=None, verify_mesh=False, mapping_method='tps'):
    """Adapt one actual GIS feature to explicit local physical coordinates.

    ALL terrain types/families require 7-15 qualified varied high-fidelity Earth
    examples per subclass before shaping AND saved-output fidelity comparison.
    This numerical kernel supplies neither bank admission nor final acceptance.
    It consumes source heights, never unrelated noise. Coordinates are east/north
    metres relative to the source raster's upper-left SAMPLE; source row increases
    south. Both control sets describe corresponding geomorphic feature points.
    """
    from scipy.interpolate import RBFInterpolator
    z=np.asarray(source_m,dtype=np.float64);mask=np.asarray(eligible)
    sc=np.asarray(source_controls_m,dtype=np.float64)
    tc=np.asarray(target_controls_m,dtype=np.float64)
    xy=np.asarray(target_xy_m,dtype=np.float64);base=np.asarray(target_base_m)
    if z.ndim!=2 or mask.shape!=z.shape or mask.dtype.kind!='b' or not mask.any():
        raise ValueError('Earth source registration/eligibility')
    if not np.isfinite(z).all() or not np.isfinite(source_step_m) or source_step_m<=0:
        raise ValueError('Earth source units/finite heights')
    if sc.ndim!=2 or sc.shape[1]!=2 or sc.shape!=tc.shape or len(sc)<4:
        raise ValueError('At least four paired feature controls required')
    if xy.ndim!=3 or xy.shape[2]!=2 or base.shape!=xy.shape[:2] or min(base.shape)<3:
        raise ValueError('Target physical coordinates/base registration')
    if not all(np.isfinite(a).all() for a in (sc,tc,xy,base)):
        raise ValueError('Nonfinite feature adaptation inputs')
    if len(np.unique(sc,axis=0))!=len(sc) or len(np.unique(tc,axis=0))!=len(tc):
        raise ValueError('Duplicate feature control')
    # Reject collinearity explicitly rather than relying on a solver warning.
    for controls in (sc,tc):
        if np.linalg.matrix_rank(np.column_stack((controls,np.ones(len(controls)))))!=3:
            raise ValueError('Collinear feature controls')
    # An affine relocation alone would preserve the entire donor geometry. The
    # author's no-copy rule requires actual structural adaptation, not rotation
    # plus an assertion that exact_copy is false. This check is only a necessary
    # condition; recognizable/repeated structures still need measured review.
    # Centre and scale the regression so a large physical coordinate origin
    # does not turn roundoff into a false nonaffine deformation. Keep the
    # original machine-precision bound; do not tune it until a fixture passes.
    origin=tc.mean(axis=0);scale=np.ptp(tc,axis=0)
    if np.any(scale==0):raise ValueError('Degenerate feature control extent')
    affine=np.column_stack(((tc-origin)/scale,np.ones(len(tc))))
    fit=np.linalg.lstsq(affine,sc,rcond=None)[0]
    residual=sc-affine@fit
    tol=256*np.finfo(float).eps*max(1.,float(np.max(abs(sc))),float(np.max(abs(tc))))
    if float(np.max(abs(residual)))<=tol:
        raise ValueError('Affine-only relocation is not structural adaptation')
    flow_report=None
    if mapping_method=='tps':
        warp=RBFInterpolator(tc,sc,kernel='thin_plate_spline',degree=1,smoothing=0.)
        mapped=warp(xy.reshape(-1,2)).reshape(xy.shape)
        control_error=float(np.max(abs(warp(tc)-sc)))
    elif mapping_method=='landmark_flow':
        mapped,control_error,flow_report=_feature_control_flow_map(sc,tc,xy,tol)
    else:raise ValueError('Unknown feature map method')
    if control_error>tol*32:
        raise ValueError('Feature control interpolation did not converge')
    # Check each mapped quadrilateral by its two triangles. A global TPS has no
    # automatic injectivity guarantee; reject folded sampled cells and report
    # actual singular values. Subcell fold/overlap checks remain an admission gate.
    cross=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0]
    for coords,name in ((xy,'target'),(mapped,'mapped')):
        a=coords[:-1,:-1];b=coords[:-1,1:];c=coords[1:,1:];d=coords[1:,:-1]
        t1=cross(b-a,c-a);t2=cross(c-a,d-a)
        orientation=np.sign(np.median(t1))
        if orientation==0 or np.any(t1*orientation<=0) or np.any(t2*orientation<=0):
            raise ValueError('Folded or degenerate '+name+' feature cells')
        if name=='target':target_orientation=orientation
        elif orientation!=target_orientation:raise ValueError('Reflected feature mapping')
    sx=mapped[...,0]/source_step_m;sy=-mapped[...,1]/source_step_m
    # Every bilinear footprint must lie inside the approved spatial selection.
    ix=np.floor(sx).astype(np.int64);iy=np.floor(sy).astype(np.int64)
    if np.any((iy<0)|(ix<0)|(iy+1>=z.shape[0])|(ix+1>=z.shape[1])):
        raise ValueError('Feature transform exceeds acquired source support')
    if not (mask[iy,ix]&mask[iy+1,ix]&mask[iy,ix+1]&mask[iy+1,ix+1]).all():
        raise ValueError('Feature transform touches an unapproved source sample')
    # Remove only the eligible donor's fitted affine datum/tilt. Absolute Earth
    # heights and vertical datums are not transplanted to the fantasy planet.
    yy,xx=np.nonzero(mask);design=np.column_stack((xx*source_step_m,-yy*source_step_m,np.ones(len(yy))))
    plane=np.linalg.lstsq(design,z[mask],rcond=None)[0]
    # Explicit source-height datum, for fitting a verified tributary's outlet
    # to its receiving bed. Preserve source longitudinal slopes and relative
    # ridge/valley relief; no zero-mean fit, arbitrary uplift or amplitude clamp.
    # A reference sample is NOT by itself a verified complete tributary/outlet.
    if source_reference_yx is not None:
        ref=np.asarray(source_reference_yx)
        if ref.shape!=(2,) or ref.dtype.kind not in 'iu':
            raise ValueError('Source height reference must be two integer sample indices')
        ry,rx=map(int,ref)
        if not (0<=ry<z.shape[0] and 0<=rx<z.shape[1]) or not mask[ry,rx]:
            raise ValueError('Source height reference outside eligible source support')
        plane=np.array([0.,0.,z[ry,rx]],dtype=np.float64)
    sampled=ndimage.map_coordinates(z,[sy,sx],order=1,mode='constant',cval=np.nan,prefilter=False)
    relative=sampled-(mapped[...,0]*plane[0]+mapped[...,1]*plane[1]+plane[2])
    result=base.astype(np.float64)+relative
    # Quantify effective source spacing under the local map. Values are evidence,
    # not a claim that upsampling gains detail or that deformation is acceptable.
    tx_y,tx_x=np.gradient(xy[...,0]);ty_y,ty_x=np.gradient(xy[...,1])
    sx_y,sx_x=np.gradient(mapped[...,0]);sy_y,sy_x=np.gradient(mapped[...,1])
    target_j=np.stack((tx_x,tx_y,ty_x,ty_y),axis=-1).reshape(*base.shape,2,2)
    source_j=np.stack((sx_x,sx_y,sy_x,sy_y),axis=-1).reshape(*base.shape,2,2)
    jac=source_j@np.linalg.inv(target_j);singular=np.linalg.svd(jac,compute_uv=False)
    if not np.isfinite(result).all():raise ValueError('Nonfinite adapted relief')
    report=dict(status='ADAPTED_FEATURE_NOT_TERRAIN_ADMISSION',source_step_m=float(source_step_m),
                source_plane_coefficients=plane.tolist(),control_error_m=control_error,
                nonaffine_control_residual_m=float(np.max(abs(residual))),
                local_mapping_singular_values_min_max=[float(singular.min()),float(singular.max())],
                effective_source_spacing_m_min_max=[float(source_step_m/singular.max()),float(source_step_m/singular.min())],
                relative_height_m_min_max=[float(relative.min()),float(relative.max())],
                exact_copy_test='affine-only transforms refused; recognizable-copy and repetition checks still required',
                limitations=['Sampled positive cells do not prove global/subcell TPS injectivity.',
                             'No natural-origin certification of every source pixel.',
                             'No joins, erosion, hydrological conditioning or external support claimed.',
                             'No empirical amplitude renormalization or artificial roughness added.'])
    if flow_report is not None:report['landmark_flow']=flow_report
    if source_reference_yx is not None:
        report['datum_mode']='explicit_source_height_reference'
        report['source_reference_yx']=[ry,rx]
        report['source_reference_height_m']=float(z[ry,rx])
        report['relative_below_reference_cells']=int(np.sum(relative<0))
        report['limitations'].append('Reference sample identity alone does not prove an outlet, complete tributary, joined bed or drainage continuity.')
    if verify_mesh:
        report['sampled_map_embedding']=verify_sampled_feature_map(xy,mapped)
        report['limitations'].append('Use the checked stored triangular map for feature transport; no continuous TPS injectivity is inferred.')
    return result,mapped,report


def prerelief(z, amp_field, protect, water, step, *keys):
    H, W = z.shape
    scale_px = max(4.0, 120.0 / step)
    f = NZ.value_noise((H, W), scale_px, *keys, "prerelief", octaves=5, persistence=0.55)
    f = f - f.mean(); f = f / max(float(f.std()) * 2.5, 1e-9)
    d = ndimage.distance_transform_edt(~(protect | water))
    taper = np.clip(d / 6.0, 0.0, 1.0)
    dz = amp_field * f * taper
    dz[protect] = 0.0
    return (z.astype(np.float64) + dz).astype(np.float32), float(np.abs(dz).max())


def dissect(z, z_orig, acc, recv, depth_field, width_field, floor_frac, acc0, dshare, wshare, protect, land_floor, a, band_mult=None):
    H, W = z.shape
    rel = acc / acc0
    if band_mult is not None:
        rel = rel * np.asarray(band_mult, np.float64)   # v9 (R123-4, S3): --plain-erod-bands
    chan = (rel >= 1.0) & ~protect
    if not chan.any():
        return z, chan, 0.0
    dch = depth_field * a * dshare * np.clip(rel ** 0.35, 0, 1)
    wch = np.maximum(1.0, width_field * wshare * np.clip(rel, 1, 64) ** 0.25)
    dist, (iy, ix) = ndimage.distance_transform_edt(~chan, return_indices=True)
    d_near = dch[iy, ix]; w_near = wch[iy, ix]; ff = floor_frac[iy, ix]
    del iy, ix
    t = np.clip(dist / np.maximum(w_near, 1e-6), 0, 1)
    prof = np.where(t < ff, 1.0, ((1.0 - t) / np.maximum(1.0 - ff, 1e-6)) ** 1.6)
    cut = np.where(dist <= w_near, d_near * prof, 0.0)
    del dist, t, prof, d_near, w_near, ff
    cut[protect] = 0.0
    z64 = z.astype(np.float64)
    out = z64 - cut
    out = np.where(land_floor & (out < 1.0), np.minimum(z64, 1.0), out)
    rr = recv.reshape(H, W); valid = rr >= 0
    flat = out.ravel()
    rz = np.where(valid.ravel(), flat[np.clip(rr.ravel(), 0, H * W - 1)], -1e9)
    lim = np.minimum(rz - 0.1, z64.ravel())
    m = (~protect.ravel()) & (flat < lim) & (cut.ravel() > 0)
    flat[m] = lim[m]
    out = np.minimum(flat.reshape(H, W), z_orig.astype(np.float64) + 1e-6)
    return out.astype(np.float32), chan, float(cut.max())


def fans(z, cls, mtn, acc, recv, protect, acc_mid, a, *keys):
    """Alluvial fans where a trunk leaves the mountain stage onto the plain: a declared lift <= 25 m x a at the apex."""
    H, W = z.shape
    rr = recv.ravel(); ok = rr >= 0
    donors = np.zeros(H * W, bool)
    src = np.nonzero(ok & mtn.ravel() & (acc.ravel() >= acc_mid))[0]
    donors[rr[src]] = True
    apex = donors.reshape(H, W) & (cls == CLS["plain"]) & ~protect
    ys, xs = np.nonzero(apex)
    if ys.size == 0:
        return z, 0
    rng = SS.rng(SEED, "stageF-fans", *keys)
    lift = np.zeros((H, W), np.float32)
    for y, x in zip(ys, xs):
        r = float(np.clip(8 + 4 * np.log2(max(acc[y, x] / acc_mid, 1.0)), 8, 40)) * float(rng.uniform(0.97, 1.03))
        h0 = 25.0 * a * float(rng.uniform(0.97, 1.03))
        ya, yb = max(0, int(y - r)), min(H, int(y + r + 1)); xa, xb = max(0, int(x - r)), min(W, int(x + r + 1))
        yy, xx = np.mgrid[ya:yb, xa:xb]
        d = np.hypot(yy - y, xx - x) / r
        f = np.where(d < 1, h0 * (1 - d) ** 2, 0.0).astype(np.float32)
        sub = lift[ya:yb, xa:xb]
        np.maximum(sub, f, out=sub)
    lift[protect | (cls != CLS["plain"])] = 0.0
    return (z.astype(np.float64) + lift).astype(np.float32), int(ys.size)


def meander_loops(z, chan_mid, cls, zf, recv, dist_m, protect, meander_ok, step, a, *keys):
    """Re-draw low-gradient plain trunks as looping courses with oxbows (R82-3); per-reach bounding boxes."""
    H, W = z.shape
    rr = recv.reshape(H, W)
    ok = rr >= 0
    zfl = zf.ravel()
    slope = np.zeros(H * W)
    o = ok.ravel()
    slope[o] = (zfl[o] - zfl[rr.ravel()[o]]) / np.maximum(dist_m.ravel()[o], 1.0)
    slope = slope.reshape(H, W)
    low = chan_mid & meander_ok & np.isin(cls, (CLS["plain"], CLS["rift"])) & (slope < 0.0008) & ~protect
    del slope
    lab, n = ndimage.label(low, np.ones((3, 3), bool))
    out = z.astype(np.float64)
    valid = ~protect & ~np.isin(cls, (0, 1, 2, 3))
    rng = SS.rng(SEED, "stageF-meander", *keys)
    reaches = []
    sizes = ndimage.sum(low, lab, range(1, n + 1)) if n else []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None or sizes[i - 1] < 60:
            continue
        pad = 30
        y0, y1 = max(0, sl[0].start - pad), min(H, sl[0].stop + pad); x0, x1 = max(0, sl[1].start - pad), min(W, sl[1].stop + pad)
        comp = lab[y0:y1, x0:x1] == i
        try:
            path = CH._farthest_pair_path(comp)
        except Exception:
            continue
        if path is None or len(path) < 12:
            continue
        path = np.asarray(path, np.float64)
        L = float(np.sum(np.hypot(*np.diff(path, axis=0).T)))
        width_px = max(1.0, 1.5 * a)
        corridor = float(np.clip(0.06 * L, 4.0, 18.0))
        so = out[y0:y1, x0:x1]; sv = valid[y0:y1, x0:x1]; sp = protect[y0:y1, x0:x1]
        hh, ww = so.shape
        course = CH.meander_course(path, SEED, (*keys, "reach", i), corridor, width_px, terrain=so, valid=sv, h=3.0, n_waves=7)
        yy = np.clip(np.rint(course[:, 0]).astype(int), 0, hh - 1); xx = np.clip(np.rint(course[:, 1]).astype(int), 0, ww - 1)
        prof = so[yy, xx] - (3.0 + 4.0 * a)
        prof = np.minimum.accumulate(prof) if so[yy[0], xx[0]] >= so[yy[-1], xx[-1]] else np.minimum.accumulate(prof[::-1])[::-1]
        okc = ~sp[yy, xx]
        np.minimum.at(so, (yy[okc], xx[okc]), prof[okc])
        cm = np.zeros((hh, ww), bool); cm[yy[okc], xx[okc]] = True
        wid = int(round(width_px - 1))
        if wid >= 1:
            dil = ndimage.binary_dilation(cm, iterations=wid)
            bank = dil & ~cm & ~sp
            _, (iy, ix) = ndimage.distance_transform_edt(~cm, return_indices=True)
            so[bank] = np.minimum(so[bank], so[iy, ix][bank] + 1.0)
        n_ox = int(rng.poisson(L * step / 60.0)) if len(yy) >= 12 else 0
        for _ in range(n_ox):
            k = int(rng.integers(3, len(yy) - 3))
            t = course[k + 2] - course[k - 2]; t = t / max(np.hypot(*t), 1e-9)
            nrm = np.array([-t[1], t[0]]) * (1 if rng.random() < 0.5 else -1)
            c = course[k] + nrm * corridor * 1.4
            r = corridor * 0.9
            ang0 = np.arctan2(-nrm[0], -nrm[1])
            for ang in np.linspace(ang0 - 1.2, ang0 + 1.2, int(6 * r)):
                py, px = int(round(c[0] + r * np.sin(ang))), int(round(c[1] + r * np.cos(ang)))
                if 0 <= py < hh and 0 <= px < ww and not sp[py, px] and sv[py, px]:
                    so[py, px] = so[py, px] - 2.0
        L2 = float(np.sum(np.hypot(*np.diff(course, axis=0).T)))
        reaches.append(dict(reach=i, px=int(comp.sum()), sinuosity_d8=round(L / max(float(np.hypot(*(path[-1] - path[0]))), 1.0), 3),
                            sinuosity_meandered=round(L2 / max(float(np.hypot(*(course[-1] - course[0]))), 1.0), 3), oxbows=n_ox))
    return out.astype(np.float32), reaches


def conserve_block_means(z, z0, protect, step, block_km=64.0):
    H, W = z.shape
    b = max(4, int(round(block_km / step)))
    hb, wb = -(-H // b), -(-W // b)
    dz = np.zeros((hb * b, wb * b)); cnt = np.zeros((hb * b, wb * b))
    dz[:H, :W] = np.where(protect, 0.0, z.astype(np.float64) - z0); cnt[:H, :W] = (~protect)
    S = dz.reshape(hb, b, wb, b).sum(axis=(1, 3)); C = cnt.reshape(hb, b, wb, b).sum(axis=(1, 3))
    del dz, cnt
    mean_b = np.where(C > 0, S / np.maximum(C, 1), 0.0)
    before = float(np.abs(mean_b).max())
    yy = (np.arange(H) + 0.5) / b - 0.5; xx = (np.arange(W) + 0.5) / b - 0.5
    out = z.astype(np.float64)
    free = ~protect
    for it in range(8):                                 # v1: iterate (the sigma-1 smoothing diluted isolated deficits)
        ex = np.sign(mean_b) * np.maximum(np.abs(mean_b) - CONSERVE_T_M, 0.0)
        if np.abs(ex).max() < 1.0:
            break
        for r0 in range(0, H, 512):                     # bilinear block-centre correction, row blocks
            Y, X = np.meshgrid(yy[r0:r0 + 512], xx, indexing="ij")
            corr = ndimage.map_coordinates(ex, [Y, X], order=1, mode="nearest")
            sub = out[r0:r0 + 512]; fr = free[r0:r0 + 512]
            sub[fr] -= corr[fr]
        dz = np.zeros((hb * b, wb * b)); dz[:H, :W] = np.where(protect, 0.0, out - z0)
        S = dz.reshape(hb, b, wb, b).sum(axis=(1, 3)); del dz
        mean_b = np.where(C > 0, S / np.maximum(C, 1), 0.0)
    return out.astype(np.float32), before


def lake_beds(lake_id, cls, valley_lake, terminal_lake, area_km2, *keys):
    H, W = cls.shape
    depth = np.zeros((H, W), np.float32)
    bodies = (lake_id > 0) | (cls == CLS["lake"])
    lab, n = ndimage.label(bodies)
    rng = SS.rng(SEED, "lake-beds", *keys)
    kinds = {"terminal": 0, "valley": 0, "open": 0}
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        m = lab[sl] == i
        A = float(area_km2[sl][m].sum())
        d = ndimage.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]
        R = max(float(d[m].max()), 1.0)
        bowl = np.clip(1.0 - ((R - d) / R) ** 2, 0.0, 1.0)
        if terminal_lake[sl][m].mean() > 0.5:
            dmax, bowl = 2.0, np.ones_like(bowl); kinds["terminal"] += 1
        elif valley_lake[sl][m].mean() > 0.5:
            dmax = min(20.0, 0.8 * np.sqrt(A)); kinds["valley"] += 1
        else:
            dmax = 0.8 * np.sqrt(A) * float(rng.uniform(0.97, 1.03)); kinds["open"] += 1
        sub = depth[sl]; sub[m] = (dmax * bowl)[m]
    return depth, n, kinds


def deltas(z, cls, lake_id, protect, Q, rclass, end_mask, step, dy, dx, *keys):
    """R82-4: deltas at the large mouths (L8 river class >= 4, Q >= 5,000 m3/s). The shoreline is the partition's (not
    moved): the land within R of the mouth is graded to a delta plain (water level + 0.5 m + 0.12 m/km), fading at R and
    never touching ground > 60 m above the plain (bluffs), with seeded distributaries cut to the water."""
    H, W = z.shape
    sea = np.isin(cls, (0, 1)); lake = (cls == 2) | (lake_id > 0); water = sea | lake
    near_w = ndimage.distance_transform_edt(~water) <= 3
    mouths_m = (rclass >= 4) & near_w & ~water & end_mask
    labd, n = ndimage.label(ndimage.binary_dilation(mouths_m, iterations=3), np.ones((3, 3), bool))
    lab = np.where(mouths_m, labd, 0)
    rng = SS.rng(SEED, "stageF-deltas", *keys)
    out = z.astype(np.float64)
    recs = []
    wd, (wy, wx) = ndimage.distance_transform_edt(~water, return_indices=True)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl is None:
            continue
        m = lab[sl] == i
        ys, xs = np.nonzero(m); ys = ys + sl[0].start; xs = xs + sl[1].start
        q = Q[ys, xs]; j = int(np.argmax(q)); qm = float(q[j])
        if qm < DELTA_Q:
            continue
        my, mx = int(ys[j]), int(xs[j])
        ty, tx = int(wy[my, mx]), int(wx[my, mx])
        into_lake = bool(lake[ty, tx])
        zw = float(z[ty, tx]) if into_lake else 0.0
        R = float(np.clip(15.0 * (qm / DELTA_Q) ** 0.4, 10.0, 80.0)) * (0.6 if into_lake else 1.0)
        rp = int(np.ceil(R / min(dy, dx))) + 2
        ya, yb, xa, xb = max(0, my - rp), min(H, my + rp + 1), max(0, mx - rp), min(W, mx + rp + 1)
        YY, XX = np.mgrid[ya:yb, xa:xb]
        dkm = np.hypot((YY - ty) * dy, (XX - tx) * dx)
        sub = out[ya:yb, xa:xb]; sp = protect[ya:yb, xa:xb] | water[ya:yb, xa:xb]
        plane = zw + 0.5 + DELTA_SLOPE * dkm
        above = sub - plane
        w = smoothstep((R - dkm) / (0.35 * R)) * np.clip(1.0 - (above - 30.0) / 30.0, 0.0, 1.0)
        w[sp] = 0.0
        # keep only the lobe connected to the mouth through graded land
        lobe, _ = ndimage.label(w > 0.05)
        lid = lobe[my - ya, mx - xa]
        if lid == 0:
            continue
        w = np.where(lobe == lid, w, 0.0)
        sub -= w * np.maximum(above, 0.0)
        # distributaries: from an apex 0.7 R inland along the mouth->land axis
        land_c = np.array([np.average(YY[w > 0.5], weights=None) if (w > 0.5).any() else my,
                           np.average(XX[w > 0.5]) if (w > 0.5).any() else mx], np.float64)
        axis = np.array([land_c[0] - ty, land_c[1] - tx], np.float64); axis /= max(np.hypot(*axis), 1e-9)
        apex = np.array([ty, tx], np.float64) + axis * (0.7 * R / (0.5 * (dy + dx)))
        n_d = int(3 + np.clip(2 * np.log10(qm / DELTA_Q), 0, 3) + rng.integers(0, 3))
        depth_d = 2.0 + 2.0 * (qm / DELTA_Q) ** 0.2
        for _ in range(n_d):
            ang = np.arctan2(-axis[0], -axis[1]) + np.radians(rng.uniform(-55, 55))
            p = apex.copy()
            for _s in range(int(3 * R / min(dy, dx))):
                ang += np.radians(rng.normal(0, 12))
                p += np.array([np.sin(ang), np.cos(ang)])
                iy_, ix_ = int(round(p[0])), int(round(p[1]))
                if not (ya <= iy_ < yb and xa <= ix_ < xb):
                    break
                if water[iy_, ix_]:
                    break
                if not sp[iy_ - ya, ix_ - xa]:
                    sub[iy_ - ya, ix_ - xa] = min(sub[iy_ - ya, ix_ - xa], max(zw + 0.1, plane[iy_ - ya, ix_ - xa] - depth_d))
        recs.append(dict(y=my, x=mx, q_m3s=round(qm), into="lake" if into_lake else "sea", radius_km=round(R, 1),
                         graded_px=int((w > 0.05).sum()), distributaries=n_d))
    return out.astype(np.float32), recs


RECEIVING_JOIN_PROFILE_SCHEMA='receiving-join-slice-profile-v1'


def _rjp_require(mapping,required,optional=(),where='profile'):
    if not isinstance(mapping,dict):raise ValueError('%s must be an object'%where)
    unknown=set(mapping)-set(required)-set(optional)
    if unknown:raise ValueError('%s has unknown keys: %s'%(where,sorted(unknown)))
    missing=[k for k in required if k not in mapping]
    if missing:raise ValueError('%s missing keys: %s'%(where,missing))


def _rjp_file(root,spec,where):
    import hashlib
    _rjp_require(spec,('path','sha256'),(),where)
    q=(Path(root)/spec['path'])
    if not q.is_file():raise ValueError('%s input missing: %s'%(where,spec['path']))
    with q.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    if digest!=spec['sha256']:raise ValueError('%s identity differs from the profile: %s'%(where,spec['path']))
    return q


def run_receiving_join_profile(profile_path,root,out_dir,work_dir=None,resume=False):
    """Typed, identity-checked receiving-join slice through the existing
    qualified join equations (the attempt-7 r5 assembly as a supported route).

    Authored and case choices live in the JSON profile; this route neither
    admits a bank nor accepts terrain, drainage or morphology, and the
    general Earth-reference hold stays on every other producer route. Stale,
    missing or unknown inputs refuse loudly; outputs publish atomically
    (temp, fsync, rename; READBACK.json last) and are verified by reopening
    the saved payload. A second instance on a non-empty output refuses
    unless resume is explicit, which also releases a stale lock.
    """
    import hashlib
    root=Path(root);out=Path(out_dir);work=Path(work_dir) if work_dir else out/'_work'
    prof=json.loads(Path(profile_path).read_text(encoding='utf-8-sig'))
    _rjp_require(prof,('schema','world','inputs','window_yxyx','anchor_yx','anchor_height_m','fit'),('expected','notes'))
    if prof['schema']!=RECEIVING_JOIN_PROFILE_SCHEMA:raise ValueError('Unknown profile schema: %r'%(prof.get('schema'),))
    _rjp_require(prof['inputs'],('guidance','constraints'),('soft_profile',),'inputs')
    fit=dict(prof['fit'])
    _rjp_require(fit,('profile_weight','constraint_tol_m','quadratic_solver','constraint_generation','solver_time_limit_s'),(),'fit')
    if fit['quadratic_solver']!='clarabel' or fit['constraint_generation'] is not True:
        raise ValueError('The supported slice is the qualified generated-Clarabel route')
    window=[int(v) for v in prof['window_yxyx']];anchor=tuple(int(v) for v in prof['anchor_yx'])
    anchor_height=float(prof['anchor_height_m'])
    done=out/'READBACK.json';lock=out/'.receiving_join_lock'
    if out.exists() and any(out.iterdir()):
        if done.is_file():
            raise SystemExit('REFUSED: output already complete: %s'%done)
        if not resume:
            raise SystemExit('REFUSED: output directory not empty; pass resume to take over a partial run (releases a stale lock)')
        if lock.is_file():lock.unlink()
        for tmp in out.glob('*.tmp'):tmp.unlink()
    out.mkdir(parents=True,exist_ok=True);work.mkdir(parents=True,exist_ok=True)
    if lock.exists():raise SystemExit('REFUSED: another instance owns this output: %s'%lock)
    lock.write_text(json.dumps(dict(pid=os.getpid(),profile=str(profile_path))),encoding='utf-8')
    try:
        gp=_rjp_file(root,prof['inputs']['guidance'],'guidance')
        cp=_rjp_file(root,prof['inputs']['constraints'],'constraints')
        with np.load(gp) as f:
            need={'valid','authored_fixed','baseline_m','seed','east_difference_m','south_difference_m','owner'}
            if not need<=set(f.files):raise ValueError('guidance payload missing %s'%sorted(need-set(f.files)))
            valid=f['valid'];fixedg=f['authored_fixed'];base=f['baseline_m'].astype(float)
            seed=f['seed'];gx=f['east_difference_m'];gy=f['south_difference_m'];ownr=f['owner']
        if valid.dtype.kind!='b' or fixedg.dtype.kind!='b':raise ValueError('guidance mask types')
        if valid.shape!=(window[1]-window[0],window[3]-window[2]):raise ValueError('guidance registration differs from the profile window')
        if not (0<=anchor[0]<valid.shape[0] and 0<=anchor[1]<valid.shape[1]) or not valid[anchor]:raise ValueError('anchor outside valid support')
        if int(fixedg.sum())!=1 or not fixedg[anchor]:raise ValueError('exactly the declared authored anchor must be fixed')
        base[valid]=seed[valid];base[anchor]=anchor_height;held=fixedg|~valid
        with np.load(cp) as f:
            needc={'edges','minimum_drop_m','witness_m','selected'}
            if not needc<=set(f.files):raise ValueError('constraint payload missing %s'%sorted(needc-set(f.files)))
            edges=f['edges'];drops=f['minimum_drop_m'];witness=f['witness_m']
        if edges.ndim!=2 or edges.shape[1]!=2 or len(drops)!=len(edges):raise ValueError('constraint registration')
        PG=None;PW=None;soft_meta=None
        if 'soft_profile' in prof['inputs']:
            sp=dict(prof['inputs']['soft_profile'])
            _rjp_require(sp,('path','sha256','course_path','course_sha256'),(),'soft_profile')
            pp=_rjp_file(root,dict(path=sp['path'],sha256=sp['sha256']),'soft_profile')
            cc=_rjp_file(root,dict(path=sp['course_path'],sha256=sp['course_sha256']),'soft_profile course')
            with np.load(pp) as f:soft=f['receiving_soft_m'];pwin=f['window_yxyx']
            if [int(v) for v in pwin]!=window:raise ValueError('soft-profile window differs from the profile')
            with np.load(cc) as f:course_yx=np.rint(f['target_local_yx']).astype(int)
            if len(course_yx)!=len(soft):raise ValueError('soft-profile course registration')
            if not valid[course_yx[:,0],course_yx[:,1]].all():raise ValueError('course outside valid support')
            wgt=float(fit['profile_weight'])
            if not (np.isfinite(wgt) and wgt>=0):raise ValueError('profile weight must be finite and nonnegative')
            PG=np.zeros_like(base);PW=np.zeros_like(base)
            PG[course_yx[:,0],course_yx[:,1]]=soft;PW[course_yx[:,0],course_yx[:,1]]=wgt
            soft_meta=dict(cells=int((PW>0).sum()),weight=wgt)
        tol=fit['constraint_tol_m']
        if tol=='derived_quarter_min_drop':tol=min(1e-7,float(drops[drops>0].min())/4 if (drops>0).any() else 1e-7)
        tol=float(tol)
        if not (np.isfinite(tol) and tol>0):raise ValueError('constraint tolerance')
        counter=[0]
        def checkpoint(state):
            counter[0]+=1
            arrays={k:v for k,v in state.items() if isinstance(v,np.ndarray)}
            tmp=work/('constraint_state_%03d.npz.tmp'%counter[0])
            with tmp.open('wb') as f:np.savez(f,**arrays);f.flush();os.fsync(f.fileno())
            os.replace(tmp,work/('constraint_state_%03d.npz'%counter[0]))
        started=time.perf_counter()
        z,report=join_earth_gradients(base,valid,held,gx,gy,np.ones_like(gx),np.ones_like(gy),
            drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,
            constraint_tol_m=tol,constraint_quadratic_solver='clarabel',constraint_generation=True,
            constraint_checkpoint=checkpoint,constraint_solver_time_limit_s=float(fit['solver_time_limit_s']),
            profile_guide_m=PG,profile_weight=PW)
        seconds=time.perf_counter()-started
        if not np.array_equal(z[held],base[held]) or z[anchor]!=anchor_height:raise RuntimeError('held heights not preserved by the fit')
        flat=z.ravel()
        if not np.all(flat[edges[:,0]]>flat[edges[:,1]]):raise RuntimeError('course constraint violated in the fitted result')
        def publish(name,writer):
            tmp=out/(name+'.tmp')
            with tmp.open('wb') as f:writer(f);f.flush();os.fsync(f.fileno())
            os.replace(tmp,out/name)
            with (out/name).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
        def pubjson(name,objd):
            return publish(name,lambda f:f.write((json.dumps(objd,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist())+'\n').encode('utf-8')))
        payload=dict(height_m=z,valid=valid,authored_fixed=fixedg,source_owner=ownr)
        fitted_sha=publish('fitted.npz',lambda f:np.savez_compressed(f,**payload))
        with np.load(out/'fitted.npz') as f:saved={k:f[k] for k in f.files}
        if set(saved)!=set(payload) or not all(np.array_equal(saved[k],v,equal_nan=True) for k,v in payload.items()):
            raise RuntimeError('saved payload readback differs from the computed result')
        sflat=saved['height_m'].ravel()
        if not np.all(sflat[edges[:,0]]>sflat[edges[:,1]]):raise RuntimeError('saved payload violates a course constraint')
        expected=(prof.get('expected') or {}).get('fitted_sha256')
        regression=None if expected is None else bool(fitted_sha==expected)
        pubjson('INPUTS.json',dict(schema=RECEIVING_JOIN_PROFILE_SCHEMA,profile=str(profile_path),producer=Path(__file__).name,window_yxyx=window,anchor_yx=list(anchor),anchor_height_m=anchor_height,valid_cells=int(valid.sum()),constraint_edges=int(len(edges)),constraint_tol_m=tol,soft_profile=soft_meta,resolved_inputs=prof['inputs']))
        pubjson('FIT.json',dict(report,fit_seconds=seconds,payload_sha256=fitted_sha))
        readback=dict(status='RECEIVING_JOIN_SLICE_SAVED_NOT_ACCEPTANCE',payload_sha256=fitted_sha,fit_seconds=seconds,valid_cells=int(valid.sum()),constraint_edges=int(len(edges)),anchor_height_preserved=True,expected_fitted_sha256=expected,regression_match=regression,
            limitations=['Saved-slice evidence through the typed profile route; no bank admission, drainage, morphology or terrain acceptance.','The general Earth-reference hold stays on every other producer route.'])
        pubjson('READBACK.json',readback)
        if regression is False:
            raise SystemExit('REGRESSION: fitted identity %s differs from the profile expectation %s'%(fitted_sha,expected))
        return readback
    finally:
        if lock.exists():lock.unlink()


def run_receiving_join_profile_cli(argv=None):
    ap=argparse.ArgumentParser(description='Typed identity-checked receiving-join slice; every other route stays held.')
    ap.add_argument('--receiving-join-profile',required=True)
    ap.add_argument('--root',required=True,help='root that profile input paths resolve against')
    ap.add_argument('--out',required=True)
    ap.add_argument('--work',default=None)
    ap.add_argument('--resume',action='store_true')
    a=ap.parse_args(argv)
    r=run_receiving_join_profile(a.receiving_join_profile,a.root,a.out,a.work,a.resume)
    print(json.dumps(dict(status=r['status'],payload_sha256=r['payload_sha256'],fit_seconds=r['fit_seconds'],regression_match=r['regression_match'])))
    return r


def main():
    import sys
    if any(a=='--receiving-join-profile' or a.startswith('--receiving-join-profile=') for a in sys.argv[1:]):
        return run_receiving_join_profile_cli()
    raise RuntimeError('EARTH REFERENCE HOLD: qualified subclass banks, source-conditioned retained-25 m shaping and the production lifecycle remain pending; the typed identity-checked receiving-join slice (--receiving-join-profile) is the one supported route')
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--field", required=True)
    ap.add_argument("--native-source", action="store_true")
    ap.add_argument("--preserve-source-routes",action="store_true")
    ap.add_argument("--no-plate", action="store_true")
    ap.add_argument('--plain-scale-shares',default=None,help='JSON district codes and coarse/mid/fine shares; total existing allocation conserved')
    ap.add_argument("--detail-samples",default=None,help="JSON list of named diagnostic bboxes; no terrain change")
    ap.add_argument("--lem", required=True)
    ap.add_argument("--glacial", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--plains-variety", action="store_true")
    ap.add_argument("--canyons", default="")
    ap.add_argument("--stamp-canyons", action="store_true", help="v4: the legacy v3 canyon stamp (canyons are Stage C v11 / driver v12)")
    ap.add_argument("--super-rivers", type=int, default=0)
    ap.add_argument("--cliff-island", type=float, default=0.0)
    ap.add_argument("--cliff-mainland", type=float, default=0.0)
    ap.add_argument("--h13", default=None, help="v8: the heights-v13 folder (<slug>_elev_v13.npy + _aux.npz); unset = v7's table by slug")
    ap.add_argument("--h14", default=None, help="v8: the heights-v14 surface (npy) for the feather-band test; unset = cearoi_sheet_geom_v2.elev_path(slug)")
    ap.add_argument("--plain-erod-bands", nargs="?", const="", default=None, help="v9 (R123-4, S3): fold oriented erodibility bands (reused from l3_mountain_lem_v39) into the plains dissection threshold on non-protected plain cells (excludes the two R122-2 oddity discs); optional SET 'rel=0.9;along=28;across=4.5;strike=domain|local;sscale=60;bins=12;cmin=0.2' (off = v8)")
    ap.add_argument("--physical-lake-approval", default=None,
                    help="opt-in approved sparse physical beds; requires final water levels to match")
    ap.add_argument("--plain-destripe", nargs="?", const="", default=None, help="v9 (R123-4, S3): remove residual raster-axis periodicity from the plains carve only where a local axis-lock field exceeds a reference ceiling, never on the two R122-2 oddity discs; optional SET 'thresh=1.6;remove=0.85;lam_lo=1.5;lam_hi=16;blk=32' (off = v8)")
    a = ap.parse_args()
    slug, out = a.slug, Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    sample_spec=json.loads(a.detail_samples) if a.detail_samples else []
    sample_arrays={}
    assert len(sample_spec)<=8
    def snapshot(label,height):
        for row in sample_spec:
            y0,x0,y1,x1=row['bbox'];name=row['name']
            assert name.isidentifier() and 0<=y0<y1<=height.shape[0] and 0<=x0<x1<=height.shape[1]
            assert (y1-y0)*(x1-x0)<=3000000
            sample_arrays[name+'__'+label]=height[y0:y1,x0:x1].copy()
    t0 = time.perf_counter()
    log = []

    def say(s):
        print(s, flush=True); log.append(f"{time.perf_counter() - t0:7.0f}s {s}")
    F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")
    lemrep = json.loads((Path(a.lem) / "report.json").read_text(encoding="utf-8"))
    y0w, x0w, hw, ww = lemrep["window"]
    sw = (slice(y0w, y0w + hw), slice(x0w, x0w + ww))
    protC, outl = F["protect"][sw], F["outlets"][sw].copy()
    trunk_c = F["canyon_trunk"][sw] if "canyon_trunk" in F.files else np.zeros(protC.shape, bool)   # v5
    part = lemrep["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz")
    Hf, Wf = P["cls"].shape
    if (hw, ww) != (Hf, Wf):
        outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
    cls, lake_id = P["cls"][sw], P["lake_id"][sw]
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy")[sw].astype(np.float32)
    original_reference = z_rec
    z_rec = SOURCE.reference_from_field(F, sw, z_rec)
    source_minimum = SOURCE.minimum_from_field(F, sw)
    dom = np.load(Path(a.lem) / f"{slug}_lem_domain.npy")
    zE = np.load(Path(a.glacial) / f"{slug}_glacial.npy").astype(np.float32)
    touched = np.load(Path(a.glacial) / f"{slug}_glacial_touched.npy")
    native = None
    if a.native_source:
        import l3_source_support_v16 as NATIVE
        native = NATIVE.native_downstream_field(F, sw, zE)
        if a.preserve_source_routes:
            NATIVE.bind_native_routes(native,F,sw,zE,slug,(y0w,x0w))
        cls, lake_id = native["cls"], native["lake"]
        hard = native["water"] | native["island"] | outl | F["source_fixed_bank"][sw] | F["source_valley_active"][sw]
        routes = Path(a.lem) / "pass_routes_v19.json"
        if routes.exists():
            for route in json.loads(routes.read_text(encoding="utf8")): hard[route["y"],route["x"]] = True
        frame = Path(a.lem) / "pass_frame_v19.npz"
        if frame.exists():
            with np.load(frame) as f: hard |= f["crest"] | f["released"]
        if a.preserve_source_routes: hard |= native["route_support"]
        protC = protC | hard
    H, W = cls.shape
    h13 = Path(a.h13) if a.h13 else RF / {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(slug, "heights_v13_20260920_v3")   # v8
    aux = np.load(h13 / f"{slug}_elev_v13_aux.npz")
    chan_mask = aux["chan_mask"][sw]; cliff = aux["cliff_arcs"][sw]
    if native is not None:
        chan_mask = (cls == 3) | (native["wet"] & (lake_id == 0) & ~np.isin(cls,(0,1,2)))
        hard |= chan_mask
        protC |= hard
    nt = SGEO.sheet_geom(slug, Hf, Wf)     # v7: the adapter (the ten sheets: v6's NativeTransform arithmetic; Polnaria: azeq)
    geom = nt.geom_grid(np.arange(y0w, y0w + H, dtype=np.float64), np.arange(x0w, x0w + W, dtype=np.float64))
    dy, dx = nt.mean_step_km(); step = float(0.5 * (dy + dx))
    # ---- the Riftlands floor release (LP; carve v5's rules on the full sheet)
    released = np.zeros((H, W), bool)
    rim_band = np.zeros((H, W), bool)
    if slug == "lp":
        cz = np.load(SG.canyon_path(), allow_pickle=False)
        cshape = tuple(int(v) for v in cz["shape"])
        canyon = np.unpackbits(cz["canyon"])[: cshape[0] * cshape[1]].reshape(cshape).astype(bool)[sw]
        crater = np.zeros((H, W), bool)
        for c in json.loads(SG.elev_path("lp").with_suffix(".json").read_text(encoding="utf-8"))["craters"]:
            a_, b_, c2, d_ = c["window"]
            a_, c2, b_, d_ = a_ - y0w, c2 - y0w, b_ - x0w, d_ - x0w
            crater[max(a_ - 6, 0):max(c2 + 7, 0), max(b_ - 6, 0):max(d_ + 7, 0)] = True
        wall_ring = canyon & ~ndimage.binary_erosion(canyon, iterations=8)
        z15 = np.load(RF / "heights_v15_20260921_v1/lp_elev_v15.npy", mmap_mode="r")
        z16 = np.load(SG.elev_path("lp"), mmap_mode="r")
        rim_band = np.asarray(z15[sw]) != np.asarray(z16[sw])
        gy_, gx_ = np.gradient(z_rec.astype(np.float64))
        steep = np.hypot(gy_, gx_) > (0.08 * 2000.0)
        del gy_, gx_
        released = (cls == CLS["rift"]) & protC & ~wall_ring & ~rim_band & ~steep & ~crater & ~chan_mask
        del canyon, wall_ring, steep
    if native is not None: released &= ~hard
    protF = (protC & ~released) | dom | touched
    water = np.isin(cls, (0, 1, 2))
    if native is not None: water |= native["water"]
    say(f"held {int(protF.sum())} px (mountain stage {int(dom.sum())}, glacial {int(touched.sum())}); rift floor released {int(released.sum())}")
    # ---- plains from the v13 base (ADQ-71), outside the rim band and the Stage G feather band
    z13 = np.load(h13 / f"{slug}_elev_v13.npy")[sw].astype(np.float32)
    z13 = SOURCE.plain_base_from_field(F, sw, z13)
    z_pre = np.load(Path(a.h14) if a.h14 else SG.elev_path(slug), mmap_mode="r")     # v8: --h14
    feather_band = np.asarray(z_pre[sw]) != original_reference
    from_v13 = (cls == CLS["plain"]) & ~protF & ~rim_band & ~feather_band
    # the v13 re-detail fades to the record within V13_FADE_PX of the held mountain stage (the ranges grew on the record plains)
    wfade = np.clip(1.0 - ndimage.distance_transform_edt(~(dom | touched)) / V13_FADE_PX, 0.0, 1.0)
    zs = np.where(from_v13, z13 + (zE - z13) * wfade, zE).astype(np.float32)
    del wfade
    del z13, feather_band
    if released.any():
        m = released.astype(np.float64)
        num = ndimage.gaussian_filter(zs.astype(np.float64) * m, 3.0); den = ndimage.gaussian_filter(m, 3.0)
        zs = np.where(released, np.where(den > 1e-3, num / np.maximum(den, 1e-3), zs), zs).astype(np.float32)
        del num, den, m
    # ---- districts, runoff, recipes
    dist_px = blocks_to_px(DL.load_districts(slug, purpose="terrain")["district"].astype(np.uint8), Hf, Wf)[sw]
    l8 = np.load(RF / f"l8_routing_20260924_v16_p2d_{slug}/{slug}_l8.npz", mmap_mode="r")
    rf = np.asarray(l8["runoff_mm_yr"][sw], np.float64)
    rmean = max(float(np.nanmean(rf[~water])), 1e-6)
    weights = np.where(np.isnan(rf), 1.0, np.clip(rf / rmean, 0.1, 3.0))
    del rf
    fields, meander_ok, quiet = recipe_fields(dist_px, cls, protF)
    for label,height in [('incoming',zE),('recipe_base',zs),('class',cls),('held',protF),('water',water),('mountain',dom),('glacial',touched),('from_v13',from_v13),('district',dist_px)]:snapshot(label,height)
    for key,height in fields.items():snapshot('recipe_'+key,height)
    detail_mask=None;detail_spec=None
    if a.plain_scale_shares:
        detail_spec=json.loads(a.plain_scale_shares)
        assert set(detail_spec)=={'districts','shares'}
        assert detail_spec['districts'] and all(isinstance(c,int) and 1<=c<=16 for c in detail_spec['districts'])
        shares=detail_spec['shares'];assert len(shares)==len(SCALES) and all(np.isfinite(v) and v>=0 for v in shares)
        assert abs(sum(shares)-sum(r[2] for r in SCALES))<1e-12
        detail_mask=(cls==CLS['plain'])&np.isin(dist_px,detail_spec['districts'])&~protF&~water
        detail_mask &= ~_oddity_disc_mask_v9(slug,H,W,dy,dx)
        snapshot('detail_eligible',detail_mask)
    land_floor = ~(cls == CLS["rift"])
    outlets = outl.copy()
    if released.any():
        for c in json.loads(SG.elev_path("lp").with_suffix(".json").read_text(encoding="utf-8"))["craters"]:
            a_, b_, c2, d_ = c["window"]
            a_, c2, b_, d_ = a_ - y0w, c2 - y0w, b_ - x0w, d_ - x0w
            if c2 >= 0 and d_ >= 0 and a_ < H and b_ < W:
                outlets[max(a_, 0):c2 + 1, max(b_, 0):d_ + 1] = True
    keys = (slug, "stageF_v1")
    rep = dict(amplitude_a=A_AMP, plains_B=PLAINS_B)
    if detail_spec:rep['plain_scale_shares']=dict(config=detail_spec,eligible_cells=int(detail_mask.sum()),baseline_shares=[r[2] for r in SCALES],total_allocation_unchanged=True)
    # ---- v3: R98 PLAINS VARIETY and R99 CANYON SYSTEMS (deliberate height changes, outside the ADQ-70 conservation) -------
    vfield = np.zeros((H, W), np.float32)
    held_v = protF & ~water
    qv = np.isin(cls, (8, 9, 11, 12)) & ~protF & ~water
    zs_before_v = zs.copy()

    def unit_noise_f(scale_km, *k_, octaves=3):
        # v4: DOMAIN-WARPED value noise (the lattice noise's level sets run along the raster axes)
        s_px = max(2.0, scale_km / step)
        f_ = NZ.value_noise((H, W), s_px, *keys, "v3", *k_, octaves=octaves).astype(np.float32)
        w1 = NZ.value_noise((H, W), 1.7 * s_px, *keys, "v4w1", *k_, octaves=2).astype(np.float32)
        w2 = NZ.value_noise((H, W), 1.7 * s_px, *keys, "v4w2", *k_, octaves=2).astype(np.float32)
        Yg, Xg = np.mgrid[0:H, 0:W].astype(np.float32)
        Yg += np.float32(0.6 * s_px) * w1; Xg += np.float32(0.6 * s_px) * w2
        del w1, w2
        f_ = ndimage.map_coordinates(f_, [Yg, Xg], order=1, mode="nearest").astype(np.float32)
        del Yg, Xg
        return np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5)

    def terrace(n_, steps=3.0, rise=0.3):
        t_ = (n_ + 2.5) / 5.0 * steps
        fl_ = np.floor(t_); fr_ = t_ - fl_
        return ((fl_ + smoothstep((fr_ - (1.0 - rise)) / rise)) / steps * 5.0 - 2.5).astype(np.float32)
    if a.plains_variety and qv.any():
        amp_lut = np.full(17, VARIETY_DEFAULT_AMP, np.float32)
        for code_, amp_ in VARIETY_AMP.items():
            amp_lut[code_] = amp_
        A_v = ndimage.gaussian_filter(amp_lut[dist_px], 24).astype(np.float32)
        d_w = ndimage.distance_transform_edt(~water, sampling=(dy, dx)).astype(np.float32)
        d_h = (ndimage.distance_transform_edt(~held_v, sampling=(dy, dx)).astype(np.float32) if held_v.any()
               else np.full((H, W), 1e9, np.float32))
        fade = smoothstep(d_w / VAR_COAST_KM) * smoothstep(d_h / VAR_FOOT_KM)
        nb = unit_noise_f(220.0, "variety_big", octaves=3)
        nm = unit_noise_f(70.0, "variety_mid", octaves=2)
        V = (A_v * (0.65 * nb + 0.35 * terrace(nm)) * fade).astype(np.float32)
        V[~qv] = 0.0
        zs = np.where(qv, np.maximum(zs + V, np.minimum(zs, 1.0)), zs).astype(np.float32)
        rep["plains_variety_R98"] = dict(px=int(qv.sum()), amp_by_district=VARIETY_AMP, default_amp=VARIETY_DEFAULT_AMP,
                                         coast_fade_km=VAR_COAST_KM, foot_fade_km=VAR_FOOT_KM,
                                         v_p1_p50_p99=[round(float(np.percentile(V[qv], q_)), 1) for q_ in (1, 50, 99)])
        say(f"plains variety: {int(qv.sum())} px, V p1/p50/p99 {rep['plains_variety_R98']['v_p1_p50_p99']}")
        del A_v, d_w, d_h, fade, nb, nm, V
    canyon_rep = []
    if a.canyons and not a.stamp_canyons:
        rep["canyons_R99"] = dict(note="built as Stage C v11 / driver v12 canyon plateaus (landscape-model carving); the v3 stamp is legacy (--stamp-canyons)")
    if a.canyons and a.stamp_canyons:
        kinds_ = [k_.strip() for k_ in a.canyons.split(",") if k_.strip()]
        spec = {"large": (170.0, 1800.0, 5.0, 14), "medium": (85.0, 1000.0, 4.0, 7)}
        cls_full = F["source_cls"] if native is not None else P["cls"]; landF = ~np.isin(cls_full, (0, 1, 2)) & ((F["source_lake_id"] if native is not None else P["lake_id"]) == 0)
        if native is not None: landF &= ~F["source_selected_water"]
        rowsF = np.nonzero(landF.any(axis=1))[0]
        ylim = rowsF.min() + (rowsF.max() - rowsF.min()) / 3.0
        qs = 8
        pq = (cls_full == 12)[::qs, ::qs].astype(np.float32)
        rngC = SS.rng(SEED, slug, "stageF_v3", "canyons")
        taken = []
        for kind in kinds_:
            R_km, H_p, K_w, n_trib = spec[kind]
            rq = R_km / (qs * step)
            frac = ndimage.uniform_filter(pq, size=max(3, int(2 * rq + 1)))
            ok = (frac > 0.85) & (pq > 0) & ((np.arange(pq.shape[0]) * qs)[:, None] < ylim)
            for (ty0, tx0, tR) in taken:
                yy_q, xx_q = np.mgrid[0:pq.shape[0], 0:pq.shape[1]]
                ok &= np.hypot((yy_q * qs - ty0) * dy, (xx_q * qs - tx0) * dx) > 1.15 * (tR + R_km)
            cand = np.argwhere(ok)
            if not cand.size:
                canyon_rep.append(dict(kind=kind, placed=False, reason="no plain site of that size in the northern third"))
                continue
            cyF, cxF = (cand[int(rngC.integers(len(cand)))] * qs).tolist()
            taken.append((cyF, cxF, R_km))
            cy_, cx_ = cyF - y0w, cxF - x0w
            rp = int(np.ceil(1.35 * R_km / min(dy, dx)))
            ya, yb, xa, xb = max(0, cy_ - rp), min(H, cy_ + rp + 1), max(0, cx_ - rp), min(W, cx_ + rp + 1)
            rec_c = dict(kind=kind, placed=True, centre_yx_full=[int(cyF), int(cxF)], radius_km=R_km, plateau_m=H_p)
            if ya >= yb or xa >= xb:
                rec_c["in_window"] = False; canyon_rep.append(rec_c); continue
            Ys, Xs = np.mgrid[ya:yb, xa:xb]
            dkm = np.hypot((Ys - cy_) * dy, (Xs - cx_) * dx)
            ang = np.arctan2((Ys - cy_) * dy, (Xs - cx_) * dx)
            ph = rngC.uniform(0, 2 * np.pi, 4); am = rngC.uniform(0.04, 0.09, 4)
            R_eff = R_km * (1.0 + sum(am[i_] * np.sin((i_ + 2) * ang + ph[i_]) for i_ in range(4)))
            sub_q = qv[ya:yb, xa:xb]
            base_ = zs[ya:yb, xa:xb].astype(np.float64)
            plat = H_p * smoothstep((R_eff - dkm) / (0.18 * R_km))
            zp = np.where(sub_q, base_ + plat, base_)
            # trunk canyon: entry inside the far side, exit through the rim; sinuous
            th = float(rngC.uniform(0, 2 * np.pi))
            e_in = np.array([cy_ - 0.7 * R_km / dy * np.sin(th), cx_ - 0.7 * R_km / dx * np.cos(th)])
            e_out = np.array([cy_ + 1.12 * R_km / dy * np.sin(th), cx_ + 1.12 * R_km / dx * np.cos(th)])

            def sinuous(p0, p1, amp_frac, waves, seed_k):
                L_px = float(np.hypot(*(p1 - p0)))
                n_ = max(8, int(L_px * 2))
                s_ = np.linspace(0, 1, n_)
                tang = (p1 - p0) / max(L_px, 1e-9); nrm_ = np.array([-tang[1], tang[0]])
                r_ = SS.rng(SEED, slug, "stageF_v3", "canyon_path", *seed_k)
                phs = r_.uniform(0, 2 * np.pi, 3); amps = amp_frac * L_px * np.array([1.0, 0.45, 0.2]) * r_.uniform(0.7, 1.3, 3)
                off = sum(amps[i_] * np.sin(np.pi * (i_ + 1) * waves * s_ + phs[i_]) for i_ in range(3)) * np.sin(np.pi * s_)
                return p0[None, :] + s_[:, None] * (p1 - p0)[None, :] + off[:, None] * nrm_[None, :]
            segs = []
            trunk = sinuous(e_in, e_out, 0.10, 1.5, (kind, "trunk"))
            L_tr = float(np.sum(np.hypot(np.diff(trunk[:, 0]) * dy, np.diff(trunk[:, 1]) * dx)))
            yo, xo = int(np.clip(round(e_out[0]), ya, yb - 1)), int(np.clip(round(e_out[1]), xa, xb - 1))
            f_exit = float(zs[yo, xo]) if 0 <= yo < H and 0 <= xo < W else float(np.median(base_))
            f_in = float(np.median(base_)) + 0.35 * H_p
            s_tr = np.linspace(0, 1, len(trunk))
            f_tr = f_in + (f_exit - f_in) * s_tr
            segs.append((trunk, f_tr, "trunk"))
            for j_ in range(n_trib):
                sj = float(rngC.uniform(0.08, 0.9))
                ij = int(sj * (len(trunk) - 1))
                p0 = trunk[ij]
                tv = trunk[min(ij + 1, len(trunk) - 1)] - trunk[max(ij - 1, 0)]
                tv = tv / max(np.hypot(*tv), 1e-9)
                side = 1 if rngC.random() < 0.5 else -1
                rot = np.radians(rngC.uniform(55, 115)) * side
                dvec = np.array([np.sin(rot) * tv[1] + np.cos(rot) * tv[0], np.cos(rot) * tv[1] - np.sin(rot) * tv[0]])
                Lt = float(rngC.uniform(0.18, 0.42)) * R_km
                p1 = p0 + dvec * np.array([Lt / dy, Lt / dx])
                tri = sinuous(p0, p1, 0.12, 1.2, (kind, "trib", j_))
                f_top = float(np.median(base_)) + H_p * float(rngC.uniform(0.55, 0.8))
                ftri = f_tr[ij] + 20.0 + (f_top - f_tr[ij]) * np.linspace(0, 1, len(tri)) ** 0.8
                segs.append((tri, ftri, "trib"))
                for b_ in range(int(rngC.integers(1, 3))):
                    ib = int(rngC.uniform(0.3, 0.8) * (len(tri) - 1))
                    q0 = tri[ib]
                    tv2 = tri[min(ib + 1, len(tri) - 1)] - tri[max(ib - 1, 0)]; tv2 = tv2 / max(np.hypot(*tv2), 1e-9)
                    rot2 = np.radians(rngC.uniform(40, 90)) * (1 if rngC.random() < 0.5 else -1)
                    dv2 = np.array([np.sin(rot2) * tv2[1] + np.cos(rot2) * tv2[0], np.cos(rot2) * tv2[1] - np.sin(rot2) * tv2[0]])
                    L2 = 0.45 * Lt
                    q1 = q0 + dv2 * np.array([L2 / dy, L2 / dx])
                    br = sinuous(q0, q1, 0.12, 1.0, (kind, "branch", j_, b_))
                    fb = ftri[ib] + 15.0 + (f_top + 0.1 * H_p - ftri[ib]) * np.linspace(0, 1, len(br)) ** 0.8
                    segs.append((br, fb, "branch"))
            # rasterise every segment: nearest-segment floor and half-width, then the stepped canyon profile
            hh_, ww_ = yb - ya, xb - xa
            zc = np.full((hh_, ww_), np.inf)
            for pts, fl_s, kind_s in segs:
                py = np.clip(np.rint(pts[:, 0]).astype(int) - ya, 0, hh_ - 1); px_ = np.clip(np.rint(pts[:, 1]).astype(int) - xa, 0, ww_ - 1)
                line = np.zeros((hh_, ww_), bool); line[py, px_] = True
                fl_map = np.zeros((hh_, ww_)); fl_map[py, px_] = fl_s
                dl, (iy_, ix_) = ndimage.distance_transform_edt(~line, sampling=(dy, dx), return_indices=True)
                fl_n = fl_map[iy_, ix_]
                rim_n = zp[iy_, ix_]
                depth_km = np.maximum(rim_n - fl_n, 1.0) / 1000.0
                kw = K_w if kind_s == "trunk" else (0.75 * K_w if kind_s == "trib" else 0.55 * K_w)
                hw_c = np.maximum(kw * depth_km, 2.0 * min(dy, dx))
                t_c = dl / hw_c
                tt_ = np.clip((t_c - 0.05) / 0.95, 0, 1) * 4.0
                fl2 = np.floor(tt_); fr2 = tt_ - fl2
                step_prof = (fl2 + smoothstep((fr2 - 0.55) / 0.45)) / 4.0
                zcan = np.where(t_c < 0.05, fl_n, fl_n + (zp - fl_n) * step_prof ** 0.9)
                zc = np.where(t_c < 1.0, np.minimum(zc, zcan), zc)
            znew = np.where(np.isfinite(zc), np.minimum(zp, zc), zp)
            znew = np.maximum(znew, np.minimum(base_, 1.0))
            sub_z = zs[ya:yb, xa:xb]
            sub_z[sub_q] = znew[sub_q].astype(np.float32)
            rec_c.update(in_window=True, trunk_length_km=round(L_tr, 1), segments=len(segs),
                         max_depth_m=round(float((zp - znew)[sub_q].max()), 1) if sub_q.any() else None, px=int(sub_q.sum()))
            canyon_rep.append(rec_c)
            say(f"canyon system {kind}: centre {cyF},{cxF}, trunk {L_tr:.0f} km, segments {len(segs)}")
        rep["canyons_R99"] = canyon_rep
    if a.plains_variety and qv.any():
        # v4: ANTECEDENT CARVE: the pre-variety trunks keep their courses through the variety's rises
        # the routing runs on the pre-variety surface ROUGHENED by seeded 2-6 km relief, so the trunks wander as rivers do
        # (on the smooth base plains D8 draws straight lines; carved as they were, the QA alignment index rose from 2.0 to 5.2)
        rough_ = 18.0 * unit_noise_f(6.0, "ant_rough6", octaves=2) + 8.0 * unit_noise_f(2.5, "ant_rough2", octaves=1)
        zf0, rc0, ds0, ac0 = network(zs_before_v + rough_, geom, outlets, weights)
        del rough_
        ch0 = ((ac0 >= ANT_ACC_KM2) & qv).ravel()
        ord0 = np.argsort(-np.asarray(zf0).ravel(), kind="stable").astype(np.int64)
        zfl = zs.astype(np.float64).ravel().copy()
        n_ant = antecedent_carve(ord0, np.asarray(rc0).astype(np.int64).ravel(), zfl, ch0, qv.ravel().copy(), np.asarray(ds0, np.float64).ravel(),
                                 ANT_EPS_PER_KM / 1000.0, ANT_MAX_CUT_M)
        cut_a = zs.astype(np.float64).ravel() - zfl
        # the cut is a valley, not a slot: spread laterally (grey dilation with a Gaussian falloff); the channel keeps its full cut
        c2_ = cut_a.reshape(H, W)
        spread_ = c2_.copy()
        for dd_ in range(1, int(3 * ANT_SPREAD_PX) + 1):
            fct = float(np.exp(-0.5 * (dd_ / ANT_SPREAD_PX) ** 2))
            spread_ = np.maximum(spread_, fct * ndimage.grey_dilation(c2_, size=(2 * dd_ + 1, 2 * dd_ + 1)))
        # v6: the spread lowers a neighbour at most to the bed of its nearest carved channel cell and never below the
        # land floor (v5 subtracted the full cut from low neighbours: ET v2 went below sea level in ~900 patches)
        chm_ = c2_ > 0.01
        if chm_.any():
            bed_ = zfl.reshape(H, W)
            _, (iyb_, ixb_) = ndimage.distance_transform_edt(~chm_, return_indices=True)
            lim_ = np.maximum(bed_[iyb_, ixb_], 1.0)
            del iyb_, ixb_
            zs64 = zs.astype(np.float64)
            low_ = np.minimum(zs64, lim_)
            zs = np.where(qv, np.maximum(zs64 - spread_, low_), zs64).astype(np.float32)
            rep_spread = dict(bounded_px=int((qv & (zs64 - spread_ < low_)).sum()))
            del bed_, lim_, zs64, low_
        else:
            rep_spread = dict(bounded_px=0)
        cut_a = spread_.ravel()
        del c2_, spread_
        rep["antecedent_carve_v4"] = dict(channel_px=int(ch0.sum()), cells_lowered=int(n_ant), acc_km2=ANT_ACC_KM2, max_cut_m=ANT_MAX_CUT_M, spread_bound_v6=rep_spread,
                                           cut_m_p50_p99_max=[round(float(np.percentile(cut_a[cut_a > 0.01], q_)), 1) for q_ in (50, 99)] + [round(float(cut_a.max()), 1)] if (cut_a > 0.01).any() else None)
        say(f"antecedent carve: {int(n_ant)} channel cells lowered through the variety rises")
        del zf0, rc0, ds0, ac0, ch0, ord0, zfl, cut_a
    vfield = (zs - zs_before_v).astype(np.float32)
    del zs_before_v
    snapshot("variety",zs)
    # 1 pre-relief (the plains uplift), quiet classes
    z1, pmax = prerelief(zs, fields["prerelief"] * A_AMP, protF, water, step, *keys)
    rep["prerelief_max_m"] = round(pmax, 1)
    say(f"pre-relief max {pmax:.1f} m")
    snapshot("prerelief",z1)
    z = z1
    mtn = dom | touched
    cuts = []
    zf_mid = recv_mid = dist_mid = chan_mid = chan_fine = None
    eb_mult = None   # v9 (R123-4, S3): --plain-erod-bands band multiplier, folded into dissect()'s rel
    if a.plain_erod_bands is not None:
        eb_cfg = MTN39._parse_erod_bands(a.plain_erod_bands)
        eb_mask0 = (cls == CLS["plain"]) & ~protF & ~water
        odd_disc_eb = _oddity_disc_mask_v9(slug, H, W, dy, dx)   # v9 (R122-2): never touched
        eb_mask = eb_mask0 & ~odd_disc_eb
        if eb_cfg.get("strike") == "local":
            eb_mult, eb_strike, eb_rep = MTN39.erod_band_field_v39_local(
                z1.shape, step, dy, dx, z1, eb_mask, slug, eb_cfg["rel"], eb_cfg["along"], eb_cfg["across"],
                eb_cfg["sscale"], eb_cfg["bins"], eb_cfg["cmin"])
        else:
            eb_mult, eb_strike, eb_rep = MTN39.erod_band_field(
                z1.shape, step, z1, eb_mask, slug, eb_cfg["rel"], eb_cfg["along"], eb_cfg["across"])
        eb_mult = np.where(odd_disc_eb, np.float32(1.0), eb_mult).astype(np.float32)
        eb_rep = dict(eb_rep, oddity_disc_px=int(odd_disc_eb.sum()), eligible_px=int(eb_mask.sum()))
        rep["plain_erod_bands_v9"] = eb_rep
        say(f"plain-erod-bands: strike {eb_cfg.get('strike','domain')}, {int(eb_mask.sum())} px eligible, "
            f"{int(odd_disc_eb.sum())} oddity px excluded")
    for sname, acc0, dshare, wshare in SCALES:
        zf, recv, dist_m, acc = network(z, geom, outlets, weights)
        if sname == "fine":
            z, nf = fans(z, cls, mtn, acc, recv, protF, SCALES[1][1], A_AMP, *keys)
            rep["fans"] = nf
            zf, recv, dist_m, acc = network(z, geom, outlets, weights)
        effective_share=dshare
        if detail_mask is not None:
            effective_share=np.where(detail_mask,detail_spec['shares'][[r[0] for r in SCALES].index(sname)],dshare).astype(np.float32)
        z, chan, cmax = dissect(z, z1, acc, recv, fields["depth"], fields["width"], fields["floor_frac"], acc0, effective_share, wshare,
                                protF, land_floor, A_AMP, band_mult=eb_mult)
        del effective_share
        snapshot("dissection_"+sname,z)
        snapshot("channels_"+sname,chan)
        cuts.append(dict(scale=sname, acc0_km2=acc0, channel_px=int(chan.sum()), max_cut_m=round(cmax, 1)))
        say(f"dissection {sname}: {int(chan.sum())} channel px, max cut {cmax:.1f} m")
        if sname == "mid":
            chan_mid = chan; zf_mid, recv_mid, dist_mid = zf, recv, dist_m
        if sname == "fine":
            chan_fine = chan
        del acc
    rep["dissection"] = cuts
    z, _ = OPS.op_floor(z, chan_fine, protF, 3.0, 8.0, 1.5, *keys)
    z, reaches = meander_loops(z, chan_mid, cls, zf_mid, recv_mid, dist_mid, protF, meander_ok, step, A_AMP, *keys)
    del zf_mid, recv_mid, dist_mid
    rep["meander_reaches"] = len(reaches)
    rep["sinuosity_meandered_p50"] = float(np.median([r["sinuosity_meandered"] for r in reaches])) if reaches else None
    rep["sinuosity_d8_p50"] = float(np.median([r["sinuosity_d8"] for r in reaches])) if reaches else None
    rep["oxbows"] = int(sum(r["oxbows"] for r in reaches))
    say(f"meanders: {len(reaches)} reaches, sinuosity p50 {rep['sinuosity_meandered_p50']}")
    z = np.where(land_floor & ~water & ~protF & (z < 0.5), np.maximum(z, np.minimum(zs, 0.5)), z).astype(np.float32)   # land floor
    # soft conservation of the plains' block means (ADQ-70) against the record
    snapshot("before_conservation",z)
    z, bm_before = conserve_block_means(z, zE + vfield, protF, step)   # v3: the deliberate R98/R99 changes are kept
    snapshot("after_conservation",z)
    rep["block64_mean_dz_max_before_conservation_m"] = round(bm_before, 1)
    # deltas at the large mouths (after conservation: declared local lowlands)
    Q = np.nan_to_num(np.asarray(l8["Q_ann_m3s"][sw], np.float32), nan=0.0)
    rclass = np.asarray(l8["river_class"][sw])
    # river ends: class >= 4 cells whose L8 receiver is an outlet code (< 0) or now water (partition v17)
    fy, fx = np.nonzero(rclass >= 4)
    t_ = np.asarray(l8["rcv"])[np.ravel_multi_index((fy + y0w, fx + x0w), (Hf, Wf))]
    ty_, tx_ = np.divmod(np.maximum(t_, 0), Wf)
    ty_ -= y0w; tx_ -= x0w
    inside = (t_ >= 0) & (ty_ >= 0) & (ty_ < H) & (tx_ >= 0) & (tx_ < W)
    endm = t_ < 0
    endm[inside] |= water[ty_[inside], tx_[inside]]
    end_mask = np.zeros((H, W), bool); end_mask[fy[endm], fx[endm]] = True
    z, drec = deltas(z, cls, lake_id, protF, Q, rclass, end_mask, step, dy, dx, *keys)
    z = np.where(land_floor & ~water & ~protF & (z < 0.5), np.maximum(z, np.minimum(zs, 0.5)), z).astype(np.float32)
    # ---- v4: R97 SUPER RIVERS, traced on the CURRENT terrain ------------------------------------------------------------
    # v3 followed the L8 record path, which on the flat record plains was a straight D8 line: a 600 km canal ending in
    # a circular bowl (ET prototype, 2026-09-25). v4 keeps the choice by L8 discharge (the author's "super river" is the
    # sheet's dominant river) but takes the COURSE from this surface: from the mouth up the largest-area tributary of
    # the routed network. The floodplain follows the smoothed centreline, widening with discharge. The channel is a
    # quasi-periodic meander: wavelength about 11 channel widths (varying +-30% along the river), amplitude within the
    # floodplain, oxbow scars at bend apices, anabranches on the lower course. The DELTA is a lobate fan in the last
    # reach's direction (only low ground is graded), with 4-7 distributaries branching from its apex and wandering to
    # the coast. Every channel reach is a geomorphic candidate until the L8 rerouting (spec point 9).
    super_rep = dict(chosen=[], candidates=[])
    if a.super_rivers > 0:
        QF = np.nan_to_num(np.asarray(l8["Q_ann_m3s"]), nan=0.0).ravel().astype(np.float64)
        rcvF = np.asarray(l8["rcv"]).ravel()
        clsF = F["source_cls"] if native is not None else P["cls"]
        seaF = np.isin(clsF, (0, 1))
        near_seaF = ndimage.binary_dilation(seaF, np.ones((3, 3), bool), 3).ravel()
        riv = np.nonzero(QF >= 20.0)[0]
        tgt_ = rcvF[riv]; okm = tgt_ >= 0
        src_ = riv[okm]; tgt_ = tgt_[okm]
        o_ = np.argsort(tgt_, kind="stable"); tg_s = tgt_[o_]; src_s = src_[o_]
        endm_ = (rcvF[riv] < 0) | seaF.ravel()[np.clip(rcvF[riv], 0, None)]
        mouthsF = riv[endm_ & near_seaF[riv]]
        mouthsF = mouthsF[np.argsort(-QF[mouthsF])]
        keep_m = []
        for mo_ in mouthsF:                    # v5: one candidate per river mouth (adjacent mouth cells within 5 px)
            my_, mx_ = divmod(int(mo_), Wf)
            if all(abs(my_ - k_ // Wf) > 5 or abs(mx_ - k_ % Wf) > 5 for k_ in keep_m):
                keep_m.append(int(mo_))
            if len(keep_m) >= 60:
                break
        mouthsF = np.array(keep_m, np.int64)
        cands = []
        for mo in mouthsF:
            path = [int(mo)]; cur = int(mo)
            while len(path) < 400000:
                lo_ = np.searchsorted(tg_s, cur); hi_ = np.searchsorted(tg_s, cur, side="right")
                if hi_ <= lo_:
                    break
                dons = src_s[lo_:hi_]
                best = int(dons[np.argmax(QF[dons])])
                if QF[best] < SUPER_STEM_FRAC * QF[mo]:
                    break
                path.append(best); cur = best
            pyF, pxF = np.divmod(np.array(path[::-1]), Wf)
            L_km = float(np.sum(np.hypot(np.diff(pyF) * dy, np.diff(pxF) * dx)))
            cands.append(dict(mouth_yx=[int(pyF[-1]), int(pxF[-1])], q_m3s=round(float(QF[mo])), l8_length_km=round(L_km)))
        chosen = [c_ for c_ in sorted(cands, key=lambda c: -c["q_m3s"]) if c_["l8_length_km"] >= SUPER_MIN_KM]
        built = []
        super_rep["candidates"] = sorted(cands, key=lambda c: -c["q_m3s"])[:12]
        valid_s = ~protF & ~water
        zf_s, recv_s, dist_s, acc_s = network(z, geom, outlets, weights)
        rr_s = np.asarray(recv_s).ravel(); acc_f = acc_s.ravel()
        okd = rr_s >= 0
        srcd = np.nonzero(okd)[0]; dstd = rr_s[okd]
        od_ = np.argsort(dstd, kind="stable"); dst_sorted = dstd[od_]; src_sorted = srcd[od_]
        for ci, c_ in enumerate(chosen):
            if len(built) >= a.super_rivers:
                break
            if any(np.hypot((c_["mouth_yx"][0] - o[0]) * dy, (c_["mouth_yx"][1] - o[1]) * dx) < 300.0 for o in built):
                continue
            rec_s = dict(c_)
            my0, mx0 = c_["mouth_yx"][0] - y0w, c_["mouth_yx"][1] - x0w
            if not (0 <= my0 < H and 0 <= mx0 < W):
                rec_s["in_window"] = False; super_rep["chosen"].append(rec_s); continue
            # the mouth on this surface: the coastal land cell within 30 px of the L8 mouth with the largest accumulation
            # (the dissected surface may deliver the river to the sea a few cells from the record's mouth)
            ya_, yb_, xa_, xb_ = max(0, my0 - 30), min(H, my0 + 31), max(0, mx0 - 30), min(W, mx0 + 31)
            coast_ = ndimage.binary_dilation(water, np.ones((3, 3), bool))[ya_:yb_, xa_:xb_] & ~water[ya_:yb_, xa_:xb_]
            sub_a = np.where(coast_, acc_s[ya_:yb_, xa_:xb_], -1.0)
            iy_, ix_ = np.unravel_index(np.argmax(sub_a), sub_a.shape)
            m_cell = (ya_ + iy_) * W + (xa_ + ix_)
            a_m = float(acc_f[m_cell])
            path = [int(m_cell)]; cur = int(m_cell)
            while len(path) < 400000:
                lo_ = np.searchsorted(dst_sorted, cur, "left"); hi_ = np.searchsorted(dst_sorted, cur, "right")
                if hi_ <= lo_:
                    break
                dons = src_sorted[lo_:hi_]
                nxt = int(dons[np.argmax(acc_f[dons])])
                if acc_f[nxt] < SUPER_STEM_FRAC * a_m:
                    break
                path.append(nxt); cur = nxt
            pa = np.array(path[::-1])
            if pa.size >= 2:
                pyc, pxc = np.divmod(pa, W)
                L_try = float(np.sum(np.hypot(np.diff(pyc) * dy, np.diff(pxc) * dx)))
            else:
                L_try = 0.0
            if pa.size < 20 or L_try < SUPER_TRACE_MIN_FRAC * SUPER_MIN_KM:
                # e.g. a lake-fed outlet: its reach below the lakes is too short for super-river geomorphology; the next
                # candidate by discharge is tried (reported for the author)
                rec_s["in_window"] = True; rec_s["skipped"] = f"the main stem on this surface is {L_try:.0f} km (< {SUPER_TRACE_MIN_FRAC * SUPER_MIN_KM:.0f} km)"
                super_rep["chosen"].append(rec_s); continue
            yy_p, xx_p = np.divmod(pa, W)
            Qp = float(c_["q_m3s"]) * np.clip(acc_f[pa] / max(a_m, 1e-9), 0.0, 1.0)
            # the smoothed centreline (removes the D8 staircase), arc length in km
            sgp = 6.0
            cyl = ndimage.gaussian_filter1d(yy_p.astype(np.float64), sgp, mode="nearest")
            cxl = ndimage.gaussian_filter1d(xx_p.astype(np.float64), sgp, mode="nearest")
            cyl[-1], cxl[-1] = yy_p[-1], xx_p[-1]
            s_km = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(cyl) * dy, np.diff(cxl) * dx))])
            L_val = float(s_km[-1])
            # floodplain: half-width 2 sqrt(Q / 1000) km (1.5..30), floor 15..90 m below ground, monotone to the sea
            zpath = z[yy_p, xx_p].astype(np.float64)
            wat_p = water[yy_p, xx_p]
            Dp = np.clip(15.0 * (Qp / 1000.0) ** 0.3, 15.0, 90.0)
            fl = np.where(wat_p, zpath, zpath - Dp)
            fl = ndimage.uniform_filter1d(fl, size=31, mode="nearest")
            fl = np.minimum.accumulate(fl)
            fl = np.where(wat_p, zpath, np.maximum(fl, 1.0))
            hw_km = np.clip(2.0 * np.sqrt(np.maximum(Qp, 1.0) / 1000.0), 1.5, 30.0)
            cyi = np.clip(np.rint(cyl).astype(int), 0, H - 1); cxi = np.clip(np.rint(cxl).astype(int), 0, W - 1)
            line = np.zeros((H, W), bool); line[cyi, cxi] = True
            fl_map = np.zeros((H, W), np.float32); fl_map[cyi, cxi] = fl
            hw_map = np.zeros((H, W), np.float32); hw_map[cyi, cxi] = hw_km
            dl, (iy2, ix2) = ndimage.distance_transform_edt(~line, sampling=(dy, dx), return_indices=True)
            fln = fl_map[iy2, ix2]; hwn = hw_map[iy2, ix2]
            del iy2, ix2
            t_s = dl / np.maximum(hwn, 1e-3)
            tex = 1.5 * NZ.value_noise((H, W), max(2.0, 3.0 / step), *keys, "super_fp", ci, octaves=2).astype(np.float32)
            zf_ = np.where(t_s < 0.85, fln + tex, fln + (z - fln) * smoothstep((t_s - 0.85) / 0.15))
            carve = valid_s & (t_s < 1.0) & (zf_ < z)
            z = np.where(carve, zf_, z).astype(np.float32)
            del dl, fln, hwn, t_s, tex, zf_
            # the channel: quasi-periodic meanders, wavelength ~11 widths (+-30% along the river)
            w_km = np.clip(0.0048 * np.sqrt(np.maximum(Qp, 1.0)), 0.3, 3.0)          # hydraulic geometry, km
            lam = np.maximum(11.0 * w_km, 5.0 * step)
            rngS = SS.rng(SEED, slug, "stageF_v4", "super_meander", ci)
            nl_ = ndimage.gaussian_filter1d(rngS.standard_normal(s_km.size), max(3.0, 60.0 / max(step, 1e-6)), mode="nearest")
            nl_ = nl_ / max(float(np.abs(nl_).max()), 1e-9)
            lam_s = lam * (1.0 + 0.3 * nl_)
            phase = 2 * np.pi * np.concatenate([[0.0], np.cumsum(np.diff(s_km) / np.maximum(lam_s[1:], 1e-6))]) + float(rngS.uniform(0, 2 * np.pi))
            amp_km = np.minimum(0.45 * hw_km, 0.35 * lam_s)
            na_ = ndimage.gaussian_filter1d(rngS.standard_normal(s_km.size), max(3.0, 40.0 / max(step, 1e-6)), mode="nearest")
            amp_km = amp_km * np.clip(0.75 + 0.25 * na_ / max(float(np.abs(na_).max()), 1e-9), 0.4, 1.0)
            off_km = amp_km * np.sin(phase) + 0.25 * amp_km * np.sin(2.0 * phase + 1.3)
            taper = np.clip(np.minimum(s_km, L_val - s_km) / 20.0, 0.0, 1.0)
            off_km = off_km * taper
            ty_ = np.gradient(cyl) * dy; tx_ = np.gradient(cxl) * dx
            tn_ = np.maximum(np.hypot(ty_, tx_), 1e-9)
            ny_, nx_ = -tx_ / tn_, ty_ / tn_                                          # unit normal (km frame)
            chy = cyl + off_km * ny_ / dy; chx = cxl + off_km * nx_ / dx
            cht = np.column_stack([chy, chx])
            L_ch = float(np.sum(np.hypot(np.diff(chy) * dy, np.diff(chx) * dx)))
            width_px = float(np.clip(np.median(w_km) / step, 1.0, 3.0))
            ch_depth = float(6.0 + 4.0 * np.sqrt(float(np.max(Qp)) / 50000.0))
            courses = [(cht, ch_depth, "main")]
            half = len(cht) // 2
            for an in range(2):
                if len(cht) - half > 24:
                    rA = SS.rng(SEED, slug, "stageF_v4", "super_anab", ci, an)
                    ph2 = phase[half:] * float(rA.uniform(0.8, 1.2)) + float(rA.uniform(0, 2 * np.pi))
                    oa = (amp_km[half:] * (1.3 + 0.4 * an)) * np.sin(ph2) * taper[half:]
                    courses.append((np.column_stack([cyl[half:] + oa * ny_[half:] / dy, cxl[half:] + oa * nx_[half:] / dx]), 0.6 * ch_depth, "anabranch"))
            n_ox = 0
            for crs, dep_, kind_c in courses:
                cy_c = np.clip(np.rint(crs[:, 0]).astype(int), 0, H - 1); cx_c = np.clip(np.rint(crs[:, 1]).astype(int), 0, W - 1)
                okc = valid_s[cy_c, cx_c]
                bed = ndimage.minimum_filter1d(z[cy_c, cx_c].astype(np.float64), size=5) - dep_
                bed = np.minimum.accumulate(bed)
                bed = np.maximum(bed, 0.2)
                np.minimum.at(z, (cy_c[okc], cx_c[okc]), bed[okc].astype(np.float32))
                wid = int(round(width_px - 1)) if kind_c == "main" else 0
                if wid >= 1:
                    cm_ = np.zeros((H, W), bool); cm_[cy_c[okc], cx_c[okc]] = True
                    bank = ndimage.binary_dilation(cm_, iterations=wid) & ~cm_ & valid_s
                    _, (by_, bx_) = ndimage.distance_transform_edt(~cm_, return_indices=True)
                    z[bank] = np.minimum(z[bank], z[by_, bx_][bank] + 1.0)
                    del cm_, bank, by_, bx_
            # oxbow scars at bend apices (dry scars: shallow crescents just outside a tight bend)
            rngO = SS.rng(SEED, slug, "stageF_v4", "super_oxbow", ci)
            apex = np.nonzero((np.abs(off_km[1:-1]) >= np.abs(off_km[:-2])) & (np.abs(off_km[1:-1]) > np.abs(off_km[2:]))
                              & (np.abs(off_km[1:-1]) > 0.6 * amp_km[1:-1]))[0] + 1
            for k_ in apex:
                if rngO.random() > 0.35:
                    continue
                sgn = np.sign(off_km[k_])
                r_km = 0.28 * lam_s[k_]
                cyo = cyl[k_] + (off_km[k_] + sgn * 0.9 * r_km) * ny_[k_] / dy
                cxo = cxl[k_] + (off_km[k_] + sgn * 0.9 * r_km) * nx_[k_] / dx
                a0 = np.arctan2(-sgn * ny_[k_], -sgn * nx_[k_])
                for an_ in np.linspace(a0 - 1.6, a0 + 1.6, 24):
                    oy, ox = int(round(cyo + r_km * np.sin(an_) / dy)), int(round(cxo + r_km * np.cos(an_) / dx))
                    if 0 <= oy < H and 0 <= ox < W and valid_s[oy, ox] and z[oy, ox] > 1.5:
                        z[oy, ox] = z[oy, ox] - 2.5
                n_ox += 1
            # the delta: a lobate fan along the last reach's direction, grading only low ground, with distributaries
            my_, mx_ = int(yy_p[-1]), int(xx_p[-1])
            k0 = max(0, len(cyl) - 40)
            fdir = np.arctan2((cyl[-1] - cyl[k0]) * dy, (cxl[-1] - cxl[k0]) * dx)
            Rd = float(np.clip(30.0 * (float(Qp[-1]) / 10000.0) ** 0.4, 40.0, 150.0))
            apex_i = int(np.argmin(np.abs(s_km - max(L_val - 0.55 * Rd, 0.0))))
            ay_, ax_ = cyl[apex_i], cxl[apex_i]
            rpd = int(np.ceil(1.2 * Rd / min(dy, dx))) + 2
            ya, yb, xa, xb = max(0, int(ay_) - rpd), min(H, int(ay_) + rpd + 1), max(0, int(ax_) - rpd), min(W, int(ax_) + rpd + 1)
            Yd, Xd = np.mgrid[ya:yb, xa:xb]
            ddy_, ddx_ = (Yd - ay_) * dy, (Xd - ax_) * dx
            dkm_d = np.hypot(ddy_, ddx_); angd = np.arctan2(ddy_, ddx_)
            dang = np.abs(((angd - fdir) + np.pi) % (2 * np.pi) - np.pi)
            subz = z[ya:yb, xa:xb]; spd = ~valid_s[ya:yb, xa:xb]
            plane = 0.4 + 0.035 * np.maximum(Rd - dkm_d, 0.0)
            lobe = smoothstep((Rd * (1.0 + 0.12 * np.cos(3 * angd)) - dkm_d) / (0.25 * Rd)) * smoothstep((np.radians(42.0) - dang) / np.radians(14.0))
            wd = lobe * np.clip(1.0 - (subz - plane - 25.0) / 35.0, 0.0, 1.0)
            wd[spd] = 0.0
            subz -= (wd * np.maximum(subz - plane, 0.0)).astype(np.float32)
            n_dist = int(4 + rngO.integers(0, 4))
            dist_len = []
            for jd in range(n_dist):
                ang = fdir + float(rngO.uniform(-0.6, 0.6)); p_ = np.array([ay_, ax_], np.float64); steps_ = 0
                while steps_ < int(2.0 * Rd / min(dy, dx)):
                    ang += float(rngO.normal(0, 0.12)); ang = fdir + np.clip(((ang - fdir) + np.pi) % (2 * np.pi) - np.pi, -0.75, 0.75)
                    p_ += np.array([np.sin(ang) / dy, np.cos(ang) / dx]) * min(dy, dx)
                    iy3, ix3 = int(round(p_[0])), int(round(p_[1]))
                    if not (ya <= iy3 < yb and xa <= ix3 < xb) or water[iy3, ix3]:
                        break
                    if not spd[iy3 - ya, ix3 - xa]:
                        subz[iy3 - ya, ix3 - xa] = min(subz[iy3 - ya, ix3 - xa], max(0.3, 0.7 * float(plane[iy3 - ya, ix3 - xa])))
                    steps_ += 1
                dist_len.append(steps_)
            rec_s.update(in_window=True, course_source="this surface (largest-area tributary from the mouth)",
                         valley_length_km=round(L_val, 1), channel_length_km=round(L_ch, 1), sinuosity=round(L_ch / max(L_val, 1e-9), 3),
                         meander_wavelength_km=[round(float(np.percentile(lam_s, 10)), 1), round(float(np.percentile(lam_s, 90)), 1)],
                         channel_width_km=[round(float(w_km.min()), 2), round(float(w_km.max()), 2)],
                         floodplain_halfwidth_km=[round(float(hw_km.min()), 1), round(float(hw_km.max()), 1)],
                         depth_below_ground_m=[round(float(Dp.min()), 1), round(float(Dp.max()), 1)],
                         oxbow_scars=n_ox, anabranches=max(0, len(courses) - 1), delta_radius_km=round(Rd, 1), distributaries=n_dist,
                         distributary_px=dist_len, status="geomorphic candidate (spec point 9): not a validated active waterway until the L8 rerouting")
            super_rep["chosen"].append(rec_s)
            built.append(c_["mouth_yx"])
            say(f"super river {ci + 1}: Q {c_['q_m3s']} m3/s, valley {L_val:.0f} km, sinuosity {L_ch / max(L_val, 1e-9):.2f}, mouth {c_['mouth_yx']}")
        del zf_s, recv_s, dist_s, acc_s
    rep["super_rivers_R97"] = super_rep
    del Q
    rep["deltas"] = drec
    say(f"deltas: {len(drec)}")
    z = np.where(land_floor & ~water & ~protF & (z < 0.5), np.maximum(z, np.minimum(zs, 0.5)), z).astype(np.float32)   # v6: the land floor after the super rivers
    # protection restore (bit-exact)
    z = z.astype(np.float32)
    snapshot("before_held_restore",z)
    z[protF] = zE[protF]
    snapshot("after_held_restore",z)
    if a.plain_destripe is not None:   # v9 (R123-4, S3): remove residual raster-axis periodicity
        ds_cfg = _parse_plain_destripe(a.plain_destripe)
        ds_elig0 = (cls == CLS["plain"]) & ~protF & ~water
        odd_disc_ds = _oddity_disc_mask_v9(slug, H, W, dy, dx)   # v9 (R122-2): never touched
        ds_elig = ds_elig0 & ~odd_disc_ds
        lam_rough_ds, near_ds, hp_ds, th_ds = _axis_lock_field_v9(z.astype(np.float64), step, ds_cfg["hp"], ds_cfg["tensor"], ds_cfg["ax_tol"], ds_cfg["rel_km"], ds_cfg["rel_floor"])
        gate = _axis_lock_gate_v9(lam_rough_ds, near_ds, step, ds_cfg["ax_tol"], ds_cfg["thresh"], ds_cfg["tile_km"], ds_cfg["hop_km"])
        gate = np.where(ds_elig, gate, 0.0)
        touched = gate > 0.0
        odd_before_ds = z[odd_disc_ds].copy() if odd_disc_ds.any() else None
        if touched.any():
            hp_f = _destripe_apply_v9(hp_ds, th_ds, step, ds_cfg["across"], ds_cfg["along"])
            blended = z.astype(np.float64) + gate * (hp_f - hp_ds)
            zf64 = z.astype(np.float64)
            blended = np.where(land_floor & ~water & (blended < 0.5), np.maximum(blended, np.minimum(zf64, 0.5)), blended)   # v9: same floor idiom as the dissection/super-river land floor above
            blended = blended.astype(np.float32)
            z = np.where(touched, blended, z).astype(np.float32)
            del hp_f, blended, zf64
        ds_rep = dict(cfg=ds_cfg, eligible_px=int(ds_elig.sum()), touched_px=int(touched.sum()),
                      oddity_disc_px=int(odd_disc_ds.sum()),
                      oddity_disc_bitexact=bool(odd_before_ds is None or np.array_equal(z[odd_disc_ds], odd_before_ds)),
                      gate_p50_p90_p99=([round(float(np.percentile(gate[ds_elig0], q_)), 3) for q_ in (50, 90, 99)]
                                         if ds_elig0.any() else None))
        rep["plain_destripe_v9"] = ds_rep
        say(f"plain-destripe: {int(touched.sum())} px touched of {int(ds_elig.sum())} eligible; "
            f"oddity bit-exact {ds_rep['oddity_disc_bitexact']}")
        del lam_rough_ds, near_ds, hp_ds, th_ds, gate, touched
    # ---- v3: R96 CLIFF PASS (after the held-cell restore; its own gate) -------------------------------------------------
    # Island coasts (land bodies < ISL_MAX_KM2 apart from the main continent) reach --cliff-island of their coastline in
    # cliff arcs, the mainland --cliff-mainland (0 = keep the record's R23-3 arcs). New arcs are seeded coastal segments;
    # behind each the land is raised to the drop (100-300 m, R23-3) with the step at the coast, fading inland over
    # CLIFF_BENCH_KM. Only raising; record protections (channels, passes, the Riftlands, the R23-3 arcs) never touched.
    g_prot_pre = bool(np.array_equal(z[protF], zE[protF]))
    cliff_rep = None
    if a.cliff_island > 0 or a.cliff_mainland > 0:
        seaC = np.isin(cls, (0, 1)); landC = ~water
        coastC = landC & ndimage.binary_dilation(seaC, np.ones((3, 3), bool), 2)
        near_dw = ndimage.binary_dilation((lake_id > 0) | (cls == 3), np.ones((3, 3), bool), 40)
        rec_prot = (protC & ~released) & ~cliff
        if native is not None: rec_prot |= hard
        riv_near = ndimage.binary_dilation(rclass >= 3, np.ones((3, 3), bool), 6)   # never dam a river mouth
        elig = coastC & ~near_dw & ~rec_prot & ~riv_near
        lab_c, n_c = ndimage.label(landC, np.ones((3, 3), bool))
        size_c = np.bincount(lab_c.ravel(), minlength=n_c + 1).astype(np.float64) * dy * dx
        main_c = int(np.argmax(size_c[1:]) + 1) if n_c else 0
        island_cell = (lab_c > 0) & (lab_c != main_c) & (size_c[lab_c] < ISL_MAX_KM2)
        # v4: each coast cell's coastline length: its edges shared with the sea (N/S edges are one E-W step long,
        # E/W edges one N-S step; per-cell metric), so shares are physical lengths, not pixel counts (D10)
        ew_ = np.hypot(np.asarray(geom['gyx'], np.float64), np.asarray(geom['gxx'], np.float64))
        ns_ = np.hypot(np.asarray(geom['gyy'], np.float64), np.asarray(geom['gxy'], np.float64))
        sp_ = np.pad(seaC, 1, constant_values=False)
        clen = np.where(landC, (sp_[:-2, 1:-1].astype(np.float64) + sp_[2:, 1:-1]) * ew_ + (sp_[1:-1, :-2].astype(np.float64) + sp_[1:-1, 2:]) * ns_, 0.0)
        del sp_, ew_, ns_
        rngK = SS.rng(SEED, slug, "stageF_v3", "cliffs")
        new_arcs = np.zeros((H, W), bool)
        raise_ = np.zeros((H, W), np.float32)
        cliff_rep = {}
        for grp, share in (("island", a.cliff_island), ("mainland", a.cliff_mainland)):
            gmask = island_cell if grp == "island" else (landC & ~island_cell)
            gcoast = coastC & gmask
            n_gc = int(gcoast.sum())
            have = int((gcoast & cliff).sum())
            L_gc = float(clen[gcoast].sum()); L_have = float(clen[gcoast & cliff].sum())   # v4: km of coastline
            if share <= 0 or n_gc == 0:
                cliff_rep[grp] = dict(coast_px=n_gc, coast_km=round(L_gc, 1), existing_share=round(have / max(n_gc, 1), 4),
                                      existing_share_by_length=round(L_have / max(L_gc, 1e-9), 4), target_share=share, added_px=0)
                continue
            target = share * L_gc                 # v4: by length
            ge = elig & gmask & ~cliff
            eys, exs = np.nonzero(ge)
            covered = L_have; drops = []
            box = 24 if grp == "island" else 90
            tries = 0
            while covered < target and eys.size and tries < 20000:
                tries += 1
                k_ = int(rngK.integers(len(eys)))
                ay, ax = int(eys[k_]), int(exs[k_])
                sl_ = (slice(max(0, ay - box), min(H, ay + box + 1)), slice(max(0, ax - box), min(W, ax + box + 1)))
                seg = ge[sl_] & ~new_arcs[sl_]
                if grp == "island":
                    seg &= lab_c[sl_] == lab_c[ay, ax]
                new_px = int(seg.sum())
                if not new_px:
                    continue
                room_km = target - covered
                sy, sx = np.nonzero(seg)
                cl_ = clen[sl_][sy, sx]
                if float(cl_.sum()) > room_km:
                    d2 = (sy - (ay - sl_[0].start)) ** 2 + (sx - (ax - sl_[1].start)) ** 2
                    o2_ = np.argsort(d2); cs_ = np.cumsum(cl_[o2_])
                    keep = o2_[:max(int(np.searchsorted(cs_, room_km)) + 1, 1)]
                    sy, sx = sy[keep], sx[keep]
                segm = np.zeros(seg.shape, bool); segm[sy, sx] = True
                new_arcs[sl_] |= segm
                covered += float(clen[sl_][segm].sum())
                drop = float(rngK.uniform(100.0, 300.0))
                drops.append(drop)
                rb = int(np.ceil(CLIFF_BENCH_KM / min(dy, dx))) + 2
                sl2 = (slice(max(0, ay - box - rb), min(H, ay + box + rb + 1)), slice(max(0, ax - box - rb), min(W, ax + box + rb + 1)))
                arc2 = new_arcs[sl2] & np.zeros_like(new_arcs[sl2])
                oy, ox = sl_[0].start - sl2[0].start, sl_[1].start - sl2[1].start
                arc2[oy:oy + segm.shape[0], ox:ox + segm.shape[1]] = segm
                dkm_ = ndimage.distance_transform_edt(~arc2, sampling=(dy, dx))
                bench = (drop * smoothstep(1.0 - dkm_ / CLIFF_BENCH_KM)).astype(np.float32)
                okb = landC[sl2] & ~rec_prot[sl2]
                if grp == "island":
                    okb &= lab_c[sl2] == lab_c[ay, ax]
                sub_r = raise_[sl2]
                np.maximum(sub_r, np.where(okb, bench, 0.0), out=sub_r)
            cliff_rep[grp] = dict(coast_px=n_gc, coast_km=round(L_gc, 1), existing_share_by_length=round(L_have / max(L_gc, 1e-9), 4), target_share=share,
                                  added_px=int((new_arcs & gmask).sum()), achieved_share_by_length=round(covered / max(L_gc, 1e-9), 4),
                                  achieved_share_px=round(int(((new_arcs | cliff) & gcoast).sum()) / max(n_gc, 1), 4),
                                  drop_m_p10_p50_p90=[round(float(np.percentile(drops, q_)), 1) for q_ in (10, 50, 90)] if drops else None,
                                  arcs=len(drops))
        z = np.maximum(z, np.where(raise_ > 0, raise_, -1e9)).astype(np.float32)
        cliff_rep["only_raising"] = True
        cliff_rep["record_protection_untouched"] = bool(not (raise_[rec_prot] > 0).any())
        rep["cliffs_R96"] = cliff_rep
        say(f"cliff pass: {cliff_rep}")
    if source_minimum is not None:
        z, rep["source_minimum"] = SOURCE.enforce_minimum(z, source_minimum)
    # lake beds (separate render field)
    lb, n_lakes, kinds = lake_beds(lake_id, cls, np.asarray(l8["valley_lake"][sw]), np.asarray(l8["terminal_lake"][sw]),
                                   np.asarray(geom["area_km2"]), *keys)
    rep["lake_beds"] = dict(bodies=n_lakes, kinds=kinds, max_depth_m=round(float(lb.max()), 1))
    physical_lakes = None
    if a.physical_lake_approval is not None:
        if native is not None: raise ValueError("Use one verified physical source, not two competing bed bindings")
        approval = Path(a.physical_lake_approval).resolve()
        rows = SOURCE.approved_lake_cells(approval, PROJECT, (Hf, Wf))
        physical_lakes = SOURCE.align_approved_lakes(rows, z, cls, lake_id, (y0w, x0w))
        lb.flat[physical_lakes["flat_index"]] = physical_lakes["depth_m"].astype(lb.dtype)
        rep["lake_beds"]["max_depth_m"] = round(float(lb.max()), 1)
        rep["physical_lake_beds"] = dict(approval_sha256=SOURCE._identity(approval),
            feature_ids=[int(row["code"]) for row in rows],
            cells=int(physical_lakes["flat_index"].size),
            payload_sha256=[row["payload_sha256"] for row in rows],
            exact_water_levels=True, independent_feature_ids=True)
    if native is not None:
        wet = native["wet"]
        physical_lakes = dict(flat_index=np.flatnonzero(wet),
            feature_id=F["source_water_feature_id"][sw][wet],
            water_body_code=F["source_water_body_code"][sw][wet],
            water_surface_m=F["source_water_surface_m"][sw][wet],
            bed_elevation_m=F["source_water_bed_m"][sw][wet],
            depth_m=F["source_water_depth_m"][sw][wet])
        lb[wet] = physical_lakes["depth_m"].astype(lb.dtype)
        effective = dict(native)
        effective["held"] = (native["held"] & ~released & ~cliff) | hard
        physical_lakes["effective_held_release_flat_index"]=np.flatnonzero(native["held"]&~effective["held"])
        rep["native_source"] = native["summary"]
        if a.preserve_source_routes: rep["prescribed_routes"]=native["route_report"]
        rep["native_source_gates"] = NATIVE.check_native_downstream(effective, zE, z)
        rep["native_legacy_release"] = dict(rift_cells=int(released.sum()),
            cliff_candidates=int((cliff & native["held"] & ~hard).sum()),
            effective_held_cells=int(effective["held"].sum()),hard_held_cells=int(hard.sum()))
        rep["native_physical_water"] = dict(cells=int(wet.sum()),source=str(Path(a.field)),
            physical_float64_retained=True,render_depth_float32=True)
    # ---- gates and measures
    dzr = z.astype(np.float64) - z_rec
    g = dict(protected_bitexact=g_prot_pre,
             record_protection_bitexact=bool(np.array_equal(z[protC & ~released & ~trunk_c], z_rec[protC & ~released & ~trunk_c])),   # v5: the R99 trunk is its own profile
             chan_bed_bitexact=bool(np.array_equal(z[chan_mask], z_rec[chan_mask])),
             cliffs_bitexact=bool(np.array_equal(z[cliff], z_rec[cliff])),
             no_nan=bool(np.isfinite(z).all()),
             land_above_sea=bool((z[~water & ~(cls == CLS["rift"])] >= np.minimum(z_rec[~water & ~(cls == CLS["rift"])], 0.0) - 1e-3).all()))
    if native is not None:
        rep["legacy_reference_gates"]=dict(record_protection_bitexact=g["record_protection_bitexact"],
            chan_bed_bitexact=g["chan_bed_bitexact"],cliffs_bitexact=g["cliffs_bitexact"])
        rep["native_reference_scope"]=dict(protected_input_differences=int(np.count_nonzero(zE[protC]!=z_rec[protC])),
            rule="Recipe reference retained; source-held terrain checked against verified predecessor; legacy releases recorded separately")
        g["record_protection_bitexact"]=bool(np.array_equal(z[effective["held"]],zE[effective["held"]]))
        g["chan_bed_bitexact"]=bool(np.array_equal(z[chan_mask],zE[chan_mask]))
        g["cliffs_bitexact"]=bool(np.array_equal(z[cliff],zE[cliff]))
    net, _ = F5.network_stats(z, geom, outlets, 40.0)
    g["outlet_connected"] = net["outlet_connected_frac"] >= 0.999
    if source_minimum is not None:
        finite_source_floor = np.isfinite(source_minimum)
        selected_water = F["source_selected_water"][sw]
        g["source_minimum_respected"] = bool((z[finite_source_floor] >= source_minimum[finite_source_floor]).all())
        g["source_selected_water_bitexact"] = bool(np.array_equal(z[selected_water], z_rec[selected_water]))
    rep["network_40km2"] = net
    qmask = quiet & ~protF
    rep["plains_band_relief_m"] = dict(record=F5.band_rms(z_rec, step, ((2, 6), (6, 15), (15, 40)), qmask),
                                       v17=F5.band_rms(z, step, ((2, 6), (6, 15), (15, 40)), qmask)) if qmask.sum() > 5000 else None
    bpx = max(4, int(round(64.0 / step)))
    bm = ndimage.uniform_filter(np.where(water, 0.0, dzr), bpx)
    qf = qmask.astype(np.float64)
    bq = ndimage.uniform_filter(np.where(qmask, dzr, 0.0), bpx) / np.maximum(ndimage.uniform_filter(qf, bpx), 1e-9)
    okb = qmask & (ndimage.uniform_filter(qf, bpx) > 0.25)
    rep["block64_mean_change_vs_record_m"] = dict(plains_only_absmax=round(float(np.abs(bq[okb]).max()), 1) if okb.any() else None,
                                                  plains_only_p99=round(float(np.percentile(np.abs(bq[okb]), 99)), 1) if okb.any() else None,
                                                  all_land_min=round(float(bm[~water].min()), 1), all_land_max=round(float(bm[~water].max()), 1))
    lifts = dzr[~protF & ~water]
    rep["plains_dz_vs_record_m"] = dict(max_lift=round(float(lifts.max()), 1), max_cut=round(float(-lifts.min()), 1)) if lifts.size else None
    # cliffs (R23-3): share of the sea coastline, drop to the sea
    sea = np.isin(cls, (0, 1))
    coast = ~sea & ndimage.binary_dilation(sea, np.ones((3, 3), bool))
    cc = coast & ndimage.binary_dilation(cliff, iterations=1)
    top = ndimage.maximum_filter(np.where(sea, -1e9, z), size=5)
    rep["cliffs_R23_3"] = dict(cliff_px=int(cliff.sum()), coast_px=int(coast.sum()), coastline_share=round(float(cc.sum() / max(coast.sum(), 1)), 4),
                               drop_m=dict(p10=round(float(np.percentile(top[cc], 10)), 1), p50=round(float(np.median(top[cc])), 1),
                                           p90=round(float(np.percentile(top[cc], 90)), 1)) if cc.any() else None)
    report = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()),
                  authority="ADQ-98 GO; the author 2026-09-25 ('build full sheet, include plains uplifts, cliffs, carving, and all'); "
                            "ADQ-55 B 3, ADQ-70/71/72/73 (R85); R82-3/4; architecture §F",
                  inputs=dict(field=Path(a.field).name, lem=Path(a.lem).name, glacial=Path(a.glacial).name, partition=part,
                              v13=h13.name, l8=f"l8_routing_20260924_v16_p2d_{slug}", districts="loader chain (terrain)"),
                  params=dict(prerelief_floor='intermontane recipe (v2)', prerelief_floored_px=PRERELIEF_FLOOR_PX[0], a=A_AMP, B=PLAINS_B, conserve_tolerance_m=CONSERVE_T_M, scales=SCALES, rift_floor=RIFT_FLOOR,
                              extra_depth_cap=EXTRA_DEPTH_CAP, extra_prerelief=EXTRA_PRERELIEF, delta_q_m3s=DELTA_Q,
                              delta_slope_m_per_km=DELTA_SLOPE, families="cearoi_carve_families_v3", seeds=list(keys),
                              retired="micro scale, S1 fabric, S5 ridge (architecture §F)"),
                  window=[y0w, x0w, hw, ww], held_px=int(protF.sum()), from_v13_px=int(from_v13.sum()), released_rift_floor_px=int(released.sum()),
                  stage=rep, gates=g, all_green=all(g.values()), log=log, seconds=round(time.perf_counter() - t0, 1),
                  meander_reach_list=reaches[:200])
    snapshot('final',z)
    if sample_spec:report['detail_samples']=dict(spec=sample_spec,meaning='Observational operation-boundary samples; full-context computation, unchanged arithmetic')
    out.mkdir(parents=True)
    if sample_spec:np.savez_compressed(out/'detail_samples.npz',**sample_arrays)
    np.save(out / f"{slug}_elev_v17.npy", z)
    np.save(out / f"{slug}_lake_bed.npy", lb)
    if physical_lakes is not None:
        np.savez_compressed(out / f"{slug}_physical_lake_beds.npz", **physical_lakes)
    (out / f"{slug}_heights_v17.json").write_text(json.dumps(report, indent=1, default=float), encoding="utf-8")
    f = max(1, int(np.ceil(max(H, W) / 1400)))
    def hs(zz, st):
        gy, gx = np.gradient(zz.astype(np.float64), st * 1000.0)
        a_, h_ = np.radians(315.0), np.radians(45.0)
        v = (np.sin(h_) + np.cos(h_) * (gx * np.cos(a_) - gy * np.sin(a_))) / np.sqrt(1 + gx ** 2 + gy ** 2)
        return (np.clip(v, 0, 1) * 255).astype(np.uint8)
    ims = []
    for zz in (z_rec, z):
        rgb = np.stack([hs(zz[::f, ::f], step * f)] * 3, -1); rgb[water[::f, ::f]] = (150, 180, 210); ims.append(rgb)
    cv = Image.new("RGB", (2 * ims[0].shape[1] + 10, ims[0].shape[0] + 40), (240, 240, 240)); d = ImageDraw.Draw(cv)
    d.text((6, 6), f"heights v17 {slug}: record (v17d) | v17 full build (D mountains + E glacial + F plains), fixed light 1/{f}; "
                   f"gates {'GREEN' if report['all_green'] else g}", fill=(10, 10, 10))
    cv.paste(Image.fromarray(ims[0]), (0, 40)); cv.paste(Image.fromarray(ims[1]), (ims[0].shape[1] + 10, 40))
    if not a.no_plate: cv.save(out / f"{slug}_v17_sheet_plate.png")
    print(json.dumps(dict(gates=g, stage={k: v for k, v in rep.items() if k not in ("deltas",)}, deltas=len(drec),
                          cliffs=rep["cliffs_R23_3"], seconds=report["seconds"]), indent=0, default=float)[:3000])


from l3_plains_stage_v11 import antecedent_carve





def verify_sampled_feature_map(target_xy_m, source_xy_m, *, structured_rows=False):
    """Check the complete stored rectangular grid as a triangular disk.

    Every cell has the same diagonal (upper-left to lower-right). Strictly
    consistent triangle orientation and a simple boundary give winding degree
    one: no interior point can have multiple positive preimages. This is a
    property of the STORED piecewise-linear map, not of an unsampled TPS.
    It does not certify hydrology, feature coverage, novelty or morphology.
    """
    from fractions import Fraction
    target=np.asarray(target_xy_m,dtype=np.float64);source=np.asarray(source_xy_m,dtype=np.float64)
    if target.shape!=source.shape or target.ndim!=3 or target.shape[2]!=2 or min(target.shape[:2])<3:
        raise ValueError('Sampled-map registration')
    if not np.isfinite(target).all() or not np.isfinite(source).all():
        raise ValueError('Nonfinite sampled map')
    def orientation(a,b,c):
        # Fast sign with a conservative absolute-coordinate roundoff bound;
        # ambiguous signs use exact rational representations of stored floats.
        value=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        bound=64*np.finfo(float).eps*max(1.,float(np.max(abs(np.array([a,b,c])))))**2
        if abs(value)>bound:return 1 if value>0 else -1
        ax,ay=map(Fraction,map(float,a));bx,by=map(Fraction,map(float,b));cx,cy=map(Fraction,map(float,c))
        v=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
        return 1 if v>0 else (-1 if v<0 else 0)
    def signs(a,b,c):
        v=(b[...,0]-a[...,0])*(c[...,1]-a[...,1])-(b[...,1]-a[...,1])*(c[...,0]-a[...,0])
        bound=64*np.finfo(float).eps*max(1.,float(np.max(abs(a))),float(np.max(abs(b))),float(np.max(abs(c))))**2
        sign=np.sign(v).astype(np.int8)
        for y,x in np.argwhere(abs(v)<=bound):sign[y,x]=orientation(a[y,x],b[y,x],c[y,x])
        return sign
    def on_segment(p,a,b):
        return orientation(a,b,p)==0 and bool(np.all(p>=np.minimum(a,b)) and np.all(p<=np.maximum(a,b)))
    def inspect(xy):
        a=xy[:-1,:-1];b=xy[:-1,1:];c=xy[1:,1:];d=xy[1:,:-1]
        s1=signs(a,b,c);s2=signs(a,c,d);sign=int(s1[0,0])
        if sign==0 or np.any(s1!=sign) or np.any(s2!=sign):raise ValueError('Folded/degenerate sampled triangles')
        if structured_rows:
            # Every stored triangle is still checked above. A constant coordinate
            # on each row, strictly ordered rows and strictly ordered samples
            # give disjoint open row strips. The two side chains are monotone in
            # that coordinate and cannot cross: the boundary is simple. This
            # proves the same embedding without quadratic segment-pair searches.
            axes=[]
            for axis in (0,1):
                if not np.all(xy[:,:,axis]==xy[:,0:1,axis]):continue
                dr=np.diff(xy[:,0,axis]);dc=np.diff(xy[:,:,1-axis],axis=1)
                if (np.all(dr>0) or np.all(dr<0)) and (np.all(dc>0) or np.all(dc<0)):axes.append(axis)
            if len(axes)!=1:raise ValueError('Structured-row boundary certificate not applicable')
            return sign,dict(triangles=int(2*s1.size),boundary_vertices=int(2*xy.shape[0]+2*xy.shape[1]-4),
                nonadjacent_boundary_pairs_tested=0,boundary_certificate='strictly ordered disjoint row strips; all stored triangle signs checked')
        ring=np.concatenate((xy[0],xy[1:,-1],xy[-1,-2::-1],xy[-2:0:-1,0]))
        if len(np.unique(ring,axis=0))!=len(ring):raise ValueError('Repeated sampled boundary vertex')
        ends=np.roll(ring,-1,axis=0);lo=np.minimum(ring,ends);hi=np.maximum(ring,ends);n=len(ring);tested=0
        for i in range(n):
            # Adjacent collinear backtracking also overlaps the boundary.
            prev=ring[(i-1)%n];cur=ring[i];nxt=ring[(i+1)%n]
            if on_segment(nxt,prev,cur) or on_segment(prev,cur,nxt):raise ValueError('Backtracking boundary')
            candidates=np.flatnonzero(np.all(hi>=lo[i],axis=1)&np.all(lo<=hi[i],axis=1))
            for j in candidates:
                if j<=i+1 or (i==0 and j==n-1):continue
                tested+=1;a,b=ring[i],ends[i];c,d=ring[j],ends[j]
                s=(orientation(a,b,c),orientation(a,b,d),orientation(c,d,a),orientation(c,d,b))
                if s[0]*s[1]<0 and s[2]*s[3]<0:raise ValueError('Self-crossing sampled boundary')
                if on_segment(c,a,b) or on_segment(d,a,b) or on_segment(a,c,d) or on_segment(b,c,d):
                    raise ValueError('Touching/overlapping sampled boundary')
        return sign,dict(triangles=int(2*s1.size),boundary_vertices=n,nonadjacent_boundary_pairs_tested=tested)
    ts,tr=inspect(target);ss,sr=inspect(source)
    if ts!=ss:raise ValueError('Reflected sampled map')
    return dict(status='STORED_GRID_MESH_EMBEDDING_CHECK_PASS',target=tr,source=sr,
        interpolation='upper-left/lower-right diagonal, linear within each stored triangle',
        exclusions=['unsampled continuous TPS','drainage continuity','feature coverage','naturalness','novelty'])





def join_earth_gradients(base_m, valid, held, east_difference_m, south_difference_m,
                         east_conductance, south_conductance, *, rtol=1e-10,
                         atol=1e-9, maxiter=4000, drainage_edges=None,
                         minimum_drop_m=None, drainage_witness_m=None,
                         constraint_tol_m=1e-7, constraint_maxiter=2000, constraint_linear_solver='cg', constraint_adaptive_penalty=False, constraint_quadratic_solver='admm', constraint_solver_time_limit_s=120., constraint_generation=False, constraint_observer=None, constraint_generation_seed=None, constraint_resume=None, constraint_checkpoint=None, constraint_all_rows=False, rectangular_direct=False, gradient_preconditioner='jacobi', gradient_observer=None, fixed_bank_guards=False, constraint_direct_solver='qdldl', rectangular_bounded=False, bounded_constraints=False, observed_edges_only=False, profile_guide_m=None, profile_weight=None):
    """Least-squares source-gradient fit with exact supplied held heights.

    ALL terrain families must start and stop with 7-15 varied qualified fine
    GIS/scientific-image references per subclass. This static fitting kernel
    neither admits a bank nor certifies morphology/drainage or generates an
    assignment. Positive conductances and oriented height differences are
    explicit inputs; no seam is flattened and no unrelated noise is introduced.
    """
    from scipy.sparse import coo_matrix,diags
    from scipy.sparse.linalg import cg
    if type(observed_edges_only) is not bool:raise ValueError('Explicit observed-edge policy required')
    if observed_edges_only and (bounded_constraints or rectangular_direct or rectangular_bounded):raise ValueError('Observed edges require ordinary graph assembly')
    base=np.asarray(base_m);v=np.asarray(valid);fixed=np.asarray(held)
    if base.ndim!=2 or min(base.shape)<2 or base.dtype.kind!='f':raise ValueError('Join base registration/type')
    if v.shape!=base.shape or fixed.shape!=base.shape or v.dtype.kind!='b' or fixed.dtype.kind!='b':
        raise ValueError('Join mask registration/type')
    if not v.any() or not np.isfinite(base[v]).all():raise ValueError('Join valid heights')
    # ALL terrain subclasses start and finish with 7-15 varied fine GIS/image
    # examples. Accepted regional profiles remain SOFT evidence; they cannot
    # overwrite authored heights or impose universally downhill bed steps.
    # Explicit weights must be qualified with banks/detail on the actual unit.
    profile_active=False;profile_used=None
    if (profile_guide_m is None)!=(profile_weight is None):raise ValueError('Profile values and weights required together')
    if profile_guide_m is not None:
        pg=np.asarray(profile_guide_m,dtype=float);pw=np.asarray(profile_weight,dtype=float)
        if pg.shape!=base.shape or pw.shape!=base.shape:raise ValueError('Profile registration')
        if not np.isfinite(pw).all() or np.any(pw<0):raise ValueError('Finite nonnegative profile weights required')
        profile_used=pw>0
        if np.any(profile_used&~v) or not np.isfinite(pg[profile_used]).all():raise ValueError('Profile evidence outside known support')
        profile_active=bool(profile_used.any())
        if profile_active and (rectangular_direct or rectangular_bounded or bounded_constraints):raise ValueError('Soft profiles require ordinary graph assembly')
    if not (np.isfinite(rtol) and np.isfinite(atol) and 0<rtol<1 and atol>=0 and isinstance(maxiter,int) and maxiter>0):
        raise ValueError('Join convergence controls')
    if type(constraint_all_rows) is not bool:raise ValueError('All-rows mode must be boolean')
    skip_screen=constraint_all_rows or constraint_resume is not None
    if skip_screen and (drainage_edges is None or constraint_quadratic_solver!='clarabel' or not constraint_generation):
        raise ValueError('Screen-free initialization requires exact generated Clarabel constraints')
    if type(bounded_constraints) is not bool:raise ValueError('Bounded constraints must be boolean')
    if bounded_constraints:
        if (rectangular_direct or rectangular_bounded or drainage_edges is None or
            constraint_quadratic_solver!='clarabel' or not constraint_generation or
            not skip_screen or gradient_preconditioner!='jacobi'):
            raise ValueError('Bounded constraints require screen-free existing Clarabel mode')
        return _bounded_constrained_gradient_join(base,v,fixed,east_difference_m,south_difference_m,
            east_conductance,south_conductance,drainage_edges,minimum_drop_m,drainage_witness_m,
            constraint_tol_m,constraint_maxiter,maxiter,constraint_linear_solver,constraint_adaptive_penalty,
            constraint_solver_time_limit_s,constraint_observer,constraint_generation_seed,constraint_resume,
            constraint_checkpoint,constraint_all_rows,fixed_bank_guards,constraint_direct_solver)
    if type(rectangular_bounded) is not bool:raise ValueError('Bounded rectangular mode must be boolean')
    if rectangular_bounded:
        if (rectangular_direct is not True or drainage_edges is not None or skip_screen or
            gradient_preconditioner!='jacobi' or
            (gradient_observer is not None and not callable(gradient_observer))):
            raise ValueError('Bounded rectangle is the unconstrained direct path only')
        return _bounded_rectangular_gradient_join(base,v,fixed,east_difference_m,
            south_difference_m,east_conductance,south_conductance,rtol,atol)
    h,w=base.shape;n=base.size;free=v&~fixed
    lab,nlab=ndimage.label(v,ndimage.generate_binary_structure(2,1))
    anchored=np.zeros(nlab+1,bool);anchored[lab[v&fixed]]=True
    if np.any(~anchored[lab[free]]):raise ValueError('Unanchored connected join component')
    indices=np.arange(n,dtype=np.int64).reshape(base.shape)
    specs=((indices[:,:-1],indices[:,1:],east_difference_m,east_conductance),
           (indices[:-1],indices[1:],south_difference_m,south_conductance))
    pparts=[];qparts=[];gparts=[];cparts=[]
    vf=v.ravel();bf=base.astype(np.float64).ravel()
    for p,q,g,c in specs:
        g=np.asarray(g,dtype=np.float64);c=np.asarray(c,dtype=np.float64)
        if g.shape!=p.shape or c.shape!=p.shape:raise ValueError('Join edge registration')
        use=vf[p]&vf[q]
        if observed_edges_only:
            # ALL terrain subclasses require7-15 varied fine GIS/image
            # references and final fidelity/no-copy checks. Zero means an
            # absent observation, never an observed flat slope. Do not alter
            # source data or drop target cells to hide missing support.
            if not np.isfinite(c[use]).all() or np.any(c[use]<0):raise ValueError('Invalid observed-edge weights')
            use &= c>0
        if not np.isfinite(g[use]).all() or not np.isfinite(c[use]).all() or np.any(c[use]<=0):
            raise ValueError('Join edge differences/conductance')
        pparts.append(p[use]);qparts.append(q[use]);gparts.append(g[use]);cparts.append(c[use])
    p=np.concatenate(pparts);q=np.concatenate(qparts);g=np.concatenate(gparts);c=np.concatenate(cparts)
    if observed_edges_only:
        from scipy.sparse.csgraph import connected_components
        graph=coo_matrix((np.ones(2*len(p)),(np.r_[p,q],np.r_[q,p])),shape=(n,n)).tocsr()
        _,labels=connected_components(graph,directed=False)
        anchors=np.unique(labels[np.flatnonzero(v&fixed)])
        if not np.isin(labels[np.flatnonzero(free)],anchors).all():raise ValueError('Unanchored observed-gradient component')
    m=int(free.sum())
    if not m and drainage_edges is not None:raise ValueError('All-held constrained join: verify unchanged field directly')
    if not m:return base.copy(),dict(status='JOIN_NULL_NO_FREE_CELLS',iterations=0,free_cells=0)
    lookup=np.full(n,-1,np.int64);lookup[free.ravel()]=np.arange(m)
    pi=lookup[p];qi=lookup[q];fp=pi>=0;fq=qi>=0;both=fp&fq
    residual_target=g-(bf[q]-bf[p]);rhs=np.zeros(m);diagonal=np.zeros(m)
    np.add.at(rhs,pi[fp],-c[fp]*residual_target[fp]);np.add.at(rhs,qi[fq],c[fq]*residual_target[fq])
    np.add.at(diagonal,pi[fp],c[fp]);np.add.at(diagonal,qi[fq],c[fq])
    if np.any(diagonal<=0):raise ValueError('Isolated free join node')
    if profile_active:
        pf=profile_used.ravel()&free.ravel();ii=lookup[pf]
        np.add.at(diagonal,ii,pw.ravel()[pf])
        np.add.at(rhs,ii,pw.ravel()[pf]*(pg.ravel()[pf]-bf[pf]))
    rows=np.concatenate((np.arange(m),pi[both],qi[both]));cols=np.concatenate((np.arange(m),qi[both],pi[both]))
    values=np.concatenate((diagonal,-c[both],-c[both]));matrix=coo_matrix((values,(rows,cols)),shape=(m,m)).tocsr()
    if gradient_preconditioner not in ('jacobi','pyamg_5_3_0') or (gradient_observer is not None and not callable(gradient_observer)):
        raise ValueError('Invalid gradient preconditioner/observer')
    if gradient_preconditioner!='jacobi' and (rectangular_direct or skip_screen):
        raise ValueError('AMG is an unconstrained iterative-gradient option only')
    iteration=[0];linear_started=time.perf_counter();preconditioner_report=None
    def tick(x):
        iteration[0]+=1
        if gradient_observer is not None and iteration[0]%50==0:
            gradient_observer(dict(phase='iteration',iteration=iteration[0],elapsed_seconds=time.perf_counter()-linear_started,
                residual_l2=float(np.linalg.norm(matrix@x-rhs))))
    if rectangular_direct:
        # ALL terrain classes require 7-15 qualified GIS/image references and
        # actual morphology comparisons. This solves gradients, not hydrology.
        if type(rectangular_direct) is not bool or drainage_edges is not None or not v.all():
            raise ValueError('Rectangular direct path is unconstrained/all-valid only')
        ys,xs=np.nonzero(free);y0,y1=int(ys.min()),int(ys.max()+1);x0,x1=int(xs.min()),int(xs.max()+1)
        if y0<1 or x0<1 or y1>=h or x1>=w or not free[y0:y1,x0:x1].all() or m!=(y1-y0)*(x1-x0):
            raise ValueError('Rectangular direct path requires one interior rectangle')
        if not np.all(c==1.) or not np.all(diagonal==4.):
            raise ValueError('Rectangular direct path requires unit conductance')
        from scipy.fft import dstn,idstn
        rh,rw=y1-y0,x1-x0
        eigen=(2.-2.*np.cos(np.pi*np.arange(1,rh+1)/(rh+1)))[:,None]+(2.-2.*np.cos(np.pi*np.arange(1,rw+1)/(rw+1)))[None,:]
        correction=idstn(dstn(rhs.reshape(rh,rw),type=1,norm='ortho',workers=1)/eigen,type=1,norm='ortho',workers=1).ravel()
        info=0;iteration[0]=1
    elif skip_screen:
        # The unconstrained optimum selects omitted rows only. When every row
        # is present, or exact saved rows are restored, it supplies no QP input.
        correction=np.zeros(m);info=0
    else:
        preconditioner=diags(1./diagonal)
        if gradient_preconditioner=='pyamg_5_3_0':
            # Prior-project method, no new terrain model. All terrain classes
            # still require 7-15 GIS/image comparisons and actual fidelity.
            import pyamg
            import importlib.metadata
            if importlib.metadata.version('pyamg')!='5.3.0':raise ValueError('Unqualified PyAMG version')
            if gradient_observer:gradient_observer(dict(phase='amg_setup',free_cells=m,nonzeros=matrix.nnz))
            setup=time.perf_counter()
            hierarchy=pyamg.smoothed_aggregation_solver(matrix,symmetry='symmetric',max_coarse=200,
                strength=('symmetric',{'theta':0.05}),coarse_solver='pinv',
                presmoother=('block_gauss_seidel',{'sweep':'symmetric'}),
                postsmoother=('block_gauss_seidel',{'sweep':'symmetric'}))
            preconditioner=hierarchy.aspreconditioner(cycle='V')
            preconditioner_report=dict(method='pyamg_5_3_0_smoothed_aggregation_V',setup_seconds=time.perf_counter()-setup,
                level_cells=[int(level.A.shape[0]) for level in hierarchy.levels],
                operator_complexity=float(hierarchy.operator_complexity()),grid_complexity=float(hierarchy.grid_complexity()))
            if gradient_observer:gradient_observer(dict(phase='amg_ready',**preconditioner_report))
        correction,info=cg(matrix,rhs,x0=np.zeros(m),rtol=rtol,atol=atol,maxiter=maxiter,
                           M=preconditioner,callback=tick)
        if gradient_observer:
            # Retain the returned iterate even on nonconvergence; the caller
            # binds it to exact inputs. This does not certify it as terrain.
            gradient_observer(dict(phase='returned',iterations=iteration[0],info=int(info),correction=correction,
                free_indices=np.flatnonzero(free),elapsed_seconds=time.perf_counter()-linear_started))
    error=matrix@correction-rhs;threshold=max(atol,rtol*float(np.linalg.norm(rhs)))
    if not skip_screen and (info!=0 or not np.isfinite(correction).all() or float(np.linalg.norm(error))>threshold):
        raise ValueError('Source-gradient join failed convergence: '+str((info,float(np.linalg.norm(error)),threshold)))
    drainage_report=None
    if drainage_edges is not None:
        correction,drainage_report=_downhill_gradient_fit(matrix,rhs,correction,base.astype(float),v,fixed,lookup,
            drainage_edges,minimum_drop_m,drainage_witness_m,constraint_tol_m,constraint_maxiter,maxiter,constraint_linear_solver,constraint_adaptive_penalty,constraint_quadratic_solver,constraint_solver_time_limit_s,constraint_generation,constraint_observer,constraint_generation_seed,constraint_resume,constraint_checkpoint,constraint_all_rows,fixed_bank_guards,constraint_direct_solver)
    result=base.astype(np.float64,copy=True);result[free]+=correction
    if drainage_edges is not None:
        e=np.asarray(drainage_edges);actual=result.ravel()[e[:,0]]-result.ravel()[e[:,1]]
        if np.any(actual<=0) or np.any(actual<np.asarray(minimum_drop_m)-constraint_tol_m):
            raise ValueError('Absolute saved-height reconstruction loses downhill constraint')
        drainage_report['minimum_actual_drop_m']=float(actual.min())
    # Values outside ownership, including invalid bit patterns, originate only
    # from the unchanged input. There is no post-solve smoothing/floor repair.
    assert np.array_equal(result[v&fixed],base[v&fixed])
    final_error=result.ravel()[q]-result.ravel()[p]-g
    report=dict(status='SOURCE_GRADIENT_FIT_NOT_TERRAIN_ADMISSION',free_cells=m,edges=len(p),iterations=iteration[0],
        residual_l2=float(np.linalg.norm(error)),residual_limit=threshold,
        edge_error_energy_before=float(np.dot(c,residual_target**2)),edge_error_energy_after=float(np.dot(c,final_error**2)),
        maximum_correction_m=float(np.max(abs(correction))),held_values_exact=True,
        limitations=['No physical erosion or material law.', 'No feature assignment, channel or outlet invented.',
        'Harmonic interior changes can alter slope and drainage; saved checks remain required.',
        'No bank, morphology, no-copy or full terrain admission.'])
    if profile_active:
        after=result[profile_used]-pg[profile_used];before=base[profile_used]-pg[profile_used]
        report['soft_profile']=dict(observed_nodes=int(profile_used.sum()),
            held_observation_nodes=int((profile_used&fixed).sum()),
            error_energy_before=float(np.dot(pw[profile_used],before**2)),
            error_energy_after=float(np.dot(pw[profile_used],after**2)),
            maximum_residual_m=float(np.max(abs(after))),
            exact_height_constraints_added=0,bed_order_constraints_added=0,
            production_weight_calibration_admitted=False)
    if preconditioner_report is not None:report['gradient_preconditioner']=preconditioner_report
    if drainage_report is not None:
        report['downhill_constraints']=drainage_report
        if skip_screen:
            report['unconstrained_screen_skipped']=True
            report['initial_normal_residual_l2']=report.pop('residual_l2')
            report.pop('residual_limit')
        else:
            report['unconstrained_normal_residual_l2']=report.pop('residual_l2')
            report['unconstrained_normal_residual_limit']=report.pop('residual_limit')
    return result,report





def _downhill_gradient_fit(matrix, rhs, initial, base, valid, held, lookup,
                           edges, drops, witness, tol, outer_limit, inner_limit, linear_solver='cg', adaptive_penalty=False, quadratic_solver='admm', solver_time_limit_s=120., generation=False, observer=None, generation_seed=None, resume=None, checkpoint=None, all_rows=False, fixed_bank_guards=False, direct_solver='qdldl', bounded_workspace=False):
    """Convex numerical constraint solve; creates no channels or terrain class."""
    from scipy.sparse import coo_matrix,diags
    from scipy.sparse.linalg import cg
    e=np.asarray(edges);drop=np.asarray(drops,dtype=float);proof=np.asarray(witness)
    if e.ndim!=2 or e.shape[1]!=2 or e.dtype.kind not in 'iu' or len(e)==0:
        raise ValueError('Downhill edges must be nonempty integer pairs')
    if drop.shape!=(len(e),) or not np.isfinite(drop).all() or np.any(drop<=2*tol):
        raise ValueError('Downhill drops must exceed numerical uncertainty')
    if not (np.isfinite(tol) and tol>0 and isinstance(outer_limit,int) and outer_limit>0):
        raise ValueError('Downhill convergence controls')
    if type(fixed_bank_guards) is not bool or np.any(e<0) or np.any(e>=base.size):
        raise ValueError('Invalid downhill edge or fixed-bank mode')
    nodes,counts=np.unique(e[:,0],return_counts=True)
    if np.any(counts>1) and (not fixed_bank_guards or not held.ravel()[nodes[counts>1]].all()):
        raise ValueError('Multiple editable receivers; only explicit fixed-bank inequalities may repeat')
    if not valid.ravel()[e].all():raise ValueError('Downhill edge outside valid support')
    y=e//base.shape[1];x=e%base.shape[1]
    if np.any(np.maximum(abs(np.diff(y,axis=1)),abs(np.diff(x,axis=1)))!=1):
        raise ValueError('Downhill edge is not a D8 neighbour')
    if proof.shape!=base.shape or not np.isfinite(proof[valid]).all() or not np.array_equal(proof[valid&held],base[valid&held]):
        raise ValueError('Downhill witness held-height/registration mismatch')
    if np.any(proof.ravel()[e[:,0]]-proof.ravel()[e[:,1]]<drop):
        raise ValueError('Infeasible supplied downhill witness')
    pi=lookup[e[:,0]];qi=lookup[e[:,1]];active=(pi>=0)|(qi>=0)
    active_edges=e[active];pi=pi[active];qi=qi[active];k=len(pi);row=np.arange(k)
    fp=pi>=0;fq=qi>=0
    C=coo_matrix((np.r_[np.ones(fp.sum()),-np.ones(fq.sum())],(np.r_[row[fp],row[fq]],np.r_[pi[fp],qi[fq]])),shape=(k,len(rhs))).tocsr()
    lower=drop[active]-(base.ravel()[active_edges[:,0]]-base.ravel()[active_edges[:,1]])
    if type(bounded_workspace) is not bool:raise ValueError('Bounded workspace must be boolean')
    if bounded_workspace:
        # Constraint matrix and lower bounds now own all required information;
        # endpoint validation/assembly temporaries need not survive the factor.
        del y,x,nodes,counts,active_edges,pi,qi,row,fp,fq,active
    if direct_solver not in ('qdldl','faer') or (quadratic_solver!='clarabel' and direct_solver!='qdldl'):raise ValueError('Unqualified direct solver selection')
    if quadratic_solver not in ('admm','clarabel'):raise ValueError('Unknown quadratic solver')
    if (resume is not None or checkpoint is not None) and quadratic_solver!='clarabel':raise ValueError('Exact state requires Clarabel')
    if quadratic_solver=='clarabel':
        if adaptive_penalty or linear_solver!='cg':raise ValueError('ADMM-only options supplied to Clarabel')
        if not np.isfinite(solver_time_limit_s) or solver_time_limit_s<=0:raise ValueError('Explicit finite solver deadline required')
        # Optional dependency: never imported on the historical/default path.
        import clarabel
        import importlib.metadata,hashlib
        from scipy.sparse import triu
        if importlib.metadata.version('clarabel')!='0.11.1':raise ValueError('Unqualified Clarabel version')
        settings=clarabel.DefaultSettings();settings.verbose=False
        settings.max_threads=4;settings.direct_solve_method=direct_solver
        settings.max_iter=outer_limit;settings.time_limit=float(solver_time_limit_s)
        scale=1.+max(float(np.max(abs(rhs))),float(np.max(abs(lower))))
        numeric_tol=min(1e-8,tol/(10*scale))
        settings.tol_feas=numeric_tol;settings.tol_gap_abs=numeric_tol;settings.tol_gap_rel=numeric_tol
        if not isinstance(generation,bool) or (observer is not None and not callable(observer)):
            raise ValueError('Invalid constraint generation/observer')
        selected=np.ones(k,bool) if (not generation or all_rows) else C@initial<lower-tol
        if generation_seed is not None:
            seed=np.asarray(generation_seed,dtype=float)
            if not generation or seed.shape!=initial.shape or not np.isfinite(seed).all():raise ValueError('Malformed retained constraint seed')
            # The same numerical tolerance identifies potentially binding rows.
            # This affects the first subset only; all full constraints and KKT
            # conditions remain unchanged and are independently checked below.
            selected|=C@seed<=lower+tol
        state_enabled=resume is not None or checkpoint is not None
        if state_enabled and (not generation or generation_seed is not None or (checkpoint is not None and not callable(checkpoint))):
            raise ValueError('Exact state requires constraint generation without guessed iterate seed')
        problem_hash=None;spent=0.;history=[];round_index=0
        if state_enabled:
            digest=hashlib.sha256()
            for item in (matrix.indptr,matrix.indices,matrix.data,rhs,C.indptr,C.indices,C.data,lower,base,valid,held,e,drop,proof,np.array([tol,numeric_tol])):
                arr=np.ascontiguousarray(item);digest.update(str((arr.shape,arr.dtype.str)).encode());digest.update(arr.view(np.uint8))
            if direct_solver!='qdldl':digest.update(('clarabel_0.11.1_'+direct_solver).encode())
            problem_hash=digest.hexdigest()
        def certify_subset(d,mult,rows):
            slack=C@d-lower;objective=float(.5*np.dot(d,matrix@d)-np.dot(rhs,d))
            if (np.max(np.maximum(-slack[rows],0.))>tol or np.max(abs(matrix@d-rhs-C.T@mult))>tol
                or np.max(np.maximum(-mult,0.))>tol or abs(np.dot(mult,slack))>tol*(1.+abs(objective))):
                raise ValueError('Saved subproblem certificate failed')
            return slack
        if resume is not None:
            if not isinstance(resume,dict) or resume.get('schema')!='earth-qp-working-state-v1' or resume.get('problem_sha256')!=problem_hash:
                raise ValueError('Saved state problem identity mismatch')
            rows=np.asarray(resume['solved_rows']);next_rows=np.asarray(resume['selected_rows'])
            for arr in (rows,next_rows):
                if arr.ndim!=1 or arr.dtype.kind not in 'iu' or not len(arr) or np.any(arr<0) or np.any(arr>=k) or np.any(np.diff(arr)<=0):
                    raise ValueError('Saved state row identity malformed')
            d=np.asarray(resume['correction']);mult=np.asarray(resume['multipliers'])
            if d.shape!=rhs.shape or mult.shape!=(k,) or not np.isfinite(d).all() or not np.isfinite(mult).all():
                raise ValueError('Saved state vector malformed')
            solved_mask=np.zeros(k,bool);solved_mask[rows]=True
            if np.any(mult[~solved_mask]!=0):raise ValueError('Saved multiplier outside solved rows')
            slack=certify_subset(d,mult,rows);expected=solved_mask|(slack<-tol)
            selected=np.zeros(k,bool);selected[next_rows]=True
            if not np.array_equal(selected,expected):raise ValueError('Saved state lost or invented working rows')
            history=[dict(row) for row in resume['history']];round_index=int(resume['round'])
            spent=float(resume['elapsed_backend_seconds'])
            if (len(history)!=round_index or round_index<1 or not np.isfinite(spent) or spent<0
                or [row['round'] for row in history]!=list(range(1,round_index+1))
                or any(row['status']!='Solved' for row in history)
                or spent+1e-6<sum(row['solve_seconds'] for row in history)):
                raise ValueError('Saved state history/time malformed')
            if not np.any(slack<-tol):
                # A crash between the final certificate and output publication
                # needs readback, not another numerical solve. Owner time still
                # counts all validation and prior failed attempts externally.
                objective=float(.5*np.dot(d,matrix@d)-np.dot(rhs,d))
                binary=Path(clarabel.__file__).with_name('clarabel.pyd')
                return d,dict(status='DOWNHILL_CONSTRAINTS_NUMERICALLY_SATISFIED',edges=len(e),
                    quadratic_solver='clarabel_0.11.1_'+direct_solver,iterations=int(history[-1]['iterations']),
                    max_violation_m=float(np.max(np.maximum(-slack,0.))),
                    stationarity_max=float(np.max(abs(matrix@d-rhs-C.T@mult))),
                    negative_multiplier_max=float(np.max(np.maximum(-mult,0.))),
                    complementarity_gap=float(abs(np.dot(mult,slack))),complementarity_limit=tol*(1.+abs(objective)),
                    objective=objective,tolerance_m=tol,internal_scaled_tolerance=numeric_tol,
                    solve_seconds=float(history[-1]['solve_seconds']),
                    solver_binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                    limitation='Numerical fit only; actual saved drainage and reference fidelity remain independent gates.',
                    constraint_generation=True,constraint_rounds=history,total_backend_seconds=spent,
                    resumed_completed_certificate=True)
        started=time.perf_counter()
        if not selected.any():
            # Unconstrained optimum already satisfies EVERY original inequality.
            if float(np.max(abs(matrix@initial-rhs)))>tol:raise ValueError('Inactive optimum stationarity failed')
            return initial,dict(status='DOWNHILL_CONSTRAINTS_INACTIVE_EXACT',iterations=0,edges=len(e))
        while True:
            remaining=solver_time_limit_s-spent-(time.perf_counter()-started)
            if remaining<=0:raise ValueError('Constraint-generation total time limit')
            settings.time_limit=float(remaining);round_index+=1
            if observer:observer(dict(phase='constructing',round=round_index,active_edges=int(selected.sum()),all_edges=k,elapsed_seconds=time.perf_counter()-started))
            # C*d >= lower is exactly -C*d + s = -lower, s >= 0.
            qp=clarabel.DefaultSolver(triu(matrix,format='csc'),-rhs,(-C[selected]).tocsc(),-lower[selected],
                                      [clarabel.NonnegativeConeT(int(selected.sum()))],settings)
            if observer:observer(dict(phase='solving',round=round_index,elapsed_seconds=time.perf_counter()-started))
            solution=qp.solve()
            d=np.asarray(solution.x,dtype=float);part=np.asarray(solution.z,dtype=float)
            info=dict(round=round_index,active_edges=int(selected.sum()),status=str(solution.status),
                iterations=int(solution.iterations),solve_seconds=float(solution.solve_time),
                primal_residual=float(solution.r_prim),dual_residual=float(solution.r_dual))
            if observer:observer(dict(phase='returned',info=info,correction=d,multipliers=part))
            if solution.status!=clarabel.SolverStatus.Solved:
                raise ValueError('Clarabel did not return full accuracy: '+str(info))
            if d.shape!=rhs.shape or part.shape!=(int(selected.sum()),) or not np.isfinite(d).all() or not np.isfinite(part).all():
                raise ValueError('Nonfinite/malformed Clarabel result')
            multiplier=np.zeros(k);multiplier[selected]=part
            violation_mask=C@d<lower-tol;new=violation_mask&~selected
            info['new_violations']=int(new.sum());history.append(info)
            if checkpoint is not None:
                certify_subset(d,multiplier,np.flatnonzero(selected))
                checkpoint(dict(schema='earth-qp-working-state-v1',problem_sha256=problem_hash,
                    solved_rows=np.flatnonzero(selected),selected_rows=np.flatnonzero(selected|new),
                    correction=d.copy(),multipliers=multiplier.copy(),round=round_index,
                    history=[dict(row) for row in history],elapsed_backend_seconds=spent+time.perf_counter()-started))
            if not new.any():break
            if not generation:raise ValueError('Full constraint solve leaves violations')
            selected|=new
            # Keep one native factor alive at a time. Iterates are delivered to
            # the optional observer before release, including failed solutions.
            del qp,solution
        if observer:observer(dict(phase='full_check',rounds=history))
        slack=C@d-lower;violation=float(np.max(np.maximum(-slack,0.)))
        stationarity=float(np.max(abs(matrix@d-rhs-C.T@multiplier)))
        dual_negative=float(np.max(np.maximum(-multiplier,0.)))
        objective=float(.5*np.dot(d,matrix@d)-np.dot(rhs,d))
        complementarity=float(abs(np.dot(multiplier,slack)));gap_limit=tol*(1.+abs(objective))
        if violation>tol or stationarity>tol or dual_negative>tol or complementarity>gap_limit:
            raise ValueError('Independent Clarabel KKT check failed: '+str((violation,stationarity,dual_negative,complementarity,gap_limit)))
        binary=Path(clarabel.__file__).with_name('clarabel.pyd')
        extras=dict(constraint_generation=True,constraint_rounds=history,total_backend_seconds=spent+time.perf_counter()-started) if generation else {}
        return d,dict(status='DOWNHILL_CONSTRAINTS_NUMERICALLY_SATISFIED',edges=len(e),
            quadratic_solver='clarabel_0.11.1_'+direct_solver,iterations=int(solution.iterations),
            max_violation_m=violation,stationarity_max=stationarity,negative_multiplier_max=dual_negative,
            complementarity_gap= complementarity,complementarity_limit=gap_limit,objective=objective,
            tolerance_m=tol,internal_scaled_tolerance=numeric_tol,solve_seconds=float(solution.solve_time),
            solver_binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
            limitation='Numerical fit only; actual saved drainage and reference fidelity remain independent gates.',**extras)
    d=initial.copy();cd=C@d
    if np.all(cd>=lower):return d,dict(status='DOWNHILL_CONSTRAINTS_INACTIVE_EXACT',iterations=0,edges=len(e))
    gram=(C.T@C);rho=1.;system=(matrix+rho*gram).tocsr();pre=diags(1./system.diagonal());v=np.maximum(lower,cd);dual=np.zeros(k)
    if not isinstance(adaptive_penalty,bool):raise ValueError('Adaptive penalty must be boolean')
    penalty_history=[]
    if linear_solver not in ('cg','factorized'):raise ValueError('Unknown constrained linear solver')
    factor=None
    if linear_solver=='factorized':
        from scipy.sparse.linalg import splu
        factor=splu(system.tocsc(),permc_spec='MMD_AT_PLUS_A')
    primal=float('inf');dual_error=float('inf');cg_total=0
    for iteration in range(1,outer_limit+1):
        target=rhs+rho*(C.T@(v-dual));counter=[0]
        def tick(x):counter[0]+=1
        if factor is None:
            d,info=cg(system,target,x0=d,M=pre,rtol=1e-12,atol=tol*.01,maxiter=inner_limit,callback=tick)
        else:
            d=factor.solve(target);info=0
            residual=system@d-target
            if np.linalg.norm(residual)>max(tol*.01,1e-12*np.linalg.norm(target)):
                raise ValueError('Factorized downhill solve residual failed')
        cg_total+=counter[0]
        if info!=0 or not np.isfinite(d).all():raise ValueError('Downhill inner solve failed: '+str(info))
        cd=C@d;old=v;v=np.maximum(lower,cd+dual);dual+=cd-v
        primal=float(np.max(abs(cd-v)));dual_error=float(np.max(abs(rho*(C.T@(v-old)))))
        if primal<=tol and dual_error<=tol:break
        # Boyd et al. (2011), 3.4.1: retain y=rho*u while changing rho.
        # The finite adaptation prefix leaves a fixed-rho convergence tail.
        if adaptive_penalty and iteration%50==0 and iteration<=outer_limit//2:
            rn=float(np.linalg.norm(cd-v));sn=float(np.linalg.norm(rho*(C.T@(v-old))))
            new_rho=rho*2 if rn>10*sn else rho/2 if sn>10*rn else rho
            if new_rho!=rho:
                prior=rho;dual*=rho/new_rho;rho=new_rho
                # Dispose of the previous large factor BEFORE allocating its replacement.
                factor=None;system=(matrix+rho*gram).tocsr();pre=diags(1./system.diagonal())
                started=time.perf_counter()
                if linear_solver=='factorized':factor=splu(system.tocsc(),permc_spec='MMD_AT_PLUS_A')
                penalty_history.append(dict(iteration=iteration,previous_rho=prior,rho=rho,
                                            primal_l2=rn,dual_l2=sn,refactor_seconds=time.perf_counter()-started))
    else:raise ValueError('Downhill constrained fit did not converge: '+str((primal,dual_error,outer_limit)))
    violation=float(np.max(np.maximum(lower-cd,0.)))
    if violation>tol:raise ValueError('Downhill reconstruction violates supplied graph')
    report=dict(status='DOWNHILL_CONSTRAINTS_NUMERICALLY_SATISFIED',iterations=iteration,cg_iterations=cg_total,
        edges=len(e),primal_max_m=primal,dual_max=dual_error,max_violation_m=violation,
        stationarity_max=float(np.max(abs(matrix@d-rhs+rho*(C.T@dual)))),
        tolerance_m=tol,rho=rho,source='explicit caller edges and feasible held-height-compatible witness',
        limitation='Not actual steepest-flow destination, hydrology or morphology acceptance.')
    if factor is not None:
        report['linear_solver']='single_reused_SuperLU_factorization'
        report['factor_nonzeros']=int(factor.L.nnz+factor.U.nnz)
        report['factor_array_bytes']=int(sum(a.nbytes for matrix in (factor.L,factor.U) for a in (matrix.data,matrix.indices,matrix.indptr)))
    if adaptive_penalty:
        report['adaptive_penalty']='Boyd 3.4.1; mu=10, tau=2, cadence=50, finite first-half prefix'
        report['penalty_history']=penalty_history
    return d,report

# CLI dispatch follows all optional fine-review definitions.


def transport_earth_features(target_xy_m, mapped_source_xy_m, source_labels,
                             source_receivers, source_step_m, *, source_origin_m=(0.,0.)):
    """Transport every admitted feature's nodes and cut through the stored map.

    ALL terrain families require 7-15 varied fine GIS examples before shaping
    and saved-output comparison. Geometry admission here is NOT hydrology,
    naturalness, novelty, source-bank or terrain acceptance. A complete source
    cell must fit; a point inside the map is insufficient.
    """
    import matplotlib.tri as tri
    target=np.asarray(target_xy_m,dtype=float);mapped=np.asarray(mapped_source_xy_m,dtype=float)
    embedding=verify_sampled_feature_map(target,mapped)
    labels=np.asarray(source_labels);receivers=np.asarray(source_receivers)
    origin=np.asarray(source_origin_m,dtype=float)
    if labels.ndim!=2 or labels.dtype.kind not in 'iu' or np.any(labels<0):
        raise ValueError('Nonnegative integer source labels required')
    if receivers.size!=labels.size or receivers.dtype.kind not in 'iu':
        raise ValueError('Source receiver registration')
    if origin.shape!=(2,) or not np.isfinite(origin).all() or not np.isfinite(source_step_m) or source_step_m<=0:
        raise ValueError('Source coordinate units/origin')
    recv=receivers.ravel();lab=labels.ravel();size=lab.size
    if np.any((recv < -1)|(recv>=size)):raise ValueError('Source receiver index outside frame')
    h,w=target.shape[:2];y,x=np.indices((h-1,w-1));ul=(y*w+x).ravel()
    triangles=np.concatenate((np.column_stack((ul,ul+1,ul+w+1)),np.column_stack((ul,ul+w+1,ul+w))))
    points=mapped.reshape(-1,2);world=target.reshape(-1,2)
    def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
    if cross(points[triangles[0,1]]-points[triangles[0,0]],points[triangles[0,2]]-points[triangles[0,0]])<0:
        triangles=triangles[:,[0,2,1]]
    mesh=tri.Triangulation(points[:,0],points[:,1],triangles=triangles);finder=mesh.get_trifinder()
    nodes=np.flatnonzero(lab>0);required=np.unique(np.concatenate((nodes,recv[nodes][recv[nodes]>=0])))
    sy,sx=np.divmod(required,labels.shape[1]);query=origin+np.column_stack((sx*source_step_m,-sy*source_step_m))
    found=np.asarray(finder(query[:,0],query[:,1]),dtype=np.int32)
    # Boundary of the exact UL->LR triangular disk. Distance >= half the source
    # cell diagonal conservatively encloses every corner/edge/point of the cell.
    boundary=np.concatenate((mapped[0],mapped[1:,-1],mapped[-1,-2::-1],mapped[-2:0:-1,0]))
    distance2=np.full(len(query),np.inf)
    for a,b in zip(boundary,np.roll(boundary,-1,axis=0)):
        edge=b-a;t=np.clip(((query-a)@edge)/np.dot(edge,edge),0.,1.)
        distance2=np.minimum(distance2,np.sum((query-a-t[:,None]*edge)**2,axis=1))
    radius=source_step_m/np.sqrt(2.)
    safe=(found>=0)&(distance2>radius**2)
    safe_lookup=np.zeros(size,bool);safe_lookup[required]=safe
    inverse=np.full((len(required),2),np.nan);selected=np.flatnonzero(found>=0)
    vertices=triangles[found[selected]];a,b,c=(points[vertices[:,i]] for i in range(3))
    ab=b-a;ac=c-a;aq=query[selected]-a;den=cross(ab,ac)
    v=cross(aq,ac)/den;u=cross(ab,aq)/den;weights=np.column_stack((1-v-u,v,u))
    inverse[selected]=np.sum(world[vertices]*weights[:,:,None],axis=1)
    back=np.sum(points[vertices]*weights[:,:,None],axis=1)
    error=float(np.max(abs(back-query[selected]))) if len(selected) else 0.
    tol=512*np.finfo(float).eps*max(1.,float(np.max(abs(points))))
    if error>tol:raise ValueError('Stored-map inverse residual')
    links=np.flatnonzero(recv>=0);rows=[];accepted=[];rejected=[]
    for label in np.unique(lab[nodes]):
        members=np.flatnonzero(lab==label);inside=np.zeros(size,bool);inside[members]=True
        if np.any(inside[recv[links]]&~inside[links]):raise ValueError('Incomplete source upstream membership')
        exits=members[(recv[members]<0)|~inside[np.maximum(recv[members],0)]]
        if len(exits)!=1 or recv[exits[0]]<0:raise ValueError('Source feature needs one descending receiving cut')
        cut=int(exits[0]);receiver=int(recv[cut]);footprint=np.append(members,receiver)
        if not safe_lookup[footprint].all():
            rejected.append(dict(label=int(label),source_cells=len(members),unsupported_cells=int(np.sum(~safe_lookup[footprint]))));continue
        # Retain every graph edge; no resampling to an alleged target D8 graph.
        selected_nodes=np.searchsorted(required,members);end=np.searchsorted(required,receiver)
        cutindex=np.searchsorted(required,cut);accepted.extend(members.tolist())
        rows.append(dict(label=int(label),source_cells=len(members),source_cut_index=cut,source_receiver_index=receiver,
                         target_cut_xy_m=inverse[cutindex].tolist(),target_receiver_xy_m=inverse[end].tolist(),
                         source_boundary_clearance_m=float(np.sqrt(distance2[np.append(selected_nodes,end)]).min())))
    accepted=np.asarray(sorted(accepted),dtype=np.int64);indices=np.searchsorted(required,accepted)
    result=dict(source_indices=accepted,source_labels=lab[accepted],source_receivers=recv[accepted],
                target_xy_m=inverse[indices],receiver_target_xy_m=inverse[np.searchsorted(required,recv[accepted])])
    report=dict(status='COMPLETE_SOURCE_CELL_GEOMETRY_TRANSPORTED_NOT_TARGET_DRAINAGE',features=rows,rejected_features=rejected,
                admitted_features=len(rows),admitted_source_cells=len(accepted),source_step_m=float(source_step_m),
                conservative_cell_radius_m=radius,inverse_residual_m=error,embedding=embedding,
                limitations=['No assertion of target raster ownership, D8 topology, natural origin or recognizable-copy absence.',
                             'Whole-cell support test is conservative and may reject some geometrically contained cells.',
                             'Transported graph edges are continuous geometry, not target-cell flow directions.'])
    return result,report


@njit(cache=False)
def _earth_witness_tree(parent, root, desired, upper, root_height, epsilon):
    """Bound a rooted tree by actual fixed inflows; no geometric noise."""
    n=parent.size;count=np.zeros(n,np.int64)
    for i in range(n):
        if i!=root:
            if parent[i]<0 or parent[i]>=n:raise ValueError('Incomplete source-guided tree')
            count[parent[i]]+=1
    offsets=np.zeros(n+1,np.int64)
    for i in range(n):offsets[i+1]=offsets[i]+count[i]
    cursor=offsets[:-1].copy();children=np.empty(n-1,np.int64)
    for i in range(n):
        if i!=root:children[cursor[parent[i]]]=i;cursor[parent[i]]+=1
    order=np.empty(n,np.int64);depth=np.zeros(n,np.int64);order[0]=root;head=0;tail=1
    while head<tail:
        node=order[head];head+=1
        for j in range(offsets[node],offsets[node+1]):
            child=children[j]
            if tail>=n:raise ValueError('Cyclic source-guided tree')
            order[tail]=child;tail+=1;depth[child]=depth[node]+1
    if tail!=n:raise ValueError('Disconnected or cyclic source-guided tree')
    if epsilon==0.:return desired.copy(),upper.copy(),int(depth.max())
    cap=upper.copy()
    for j in range(n-1,0,-1):
        node=order[j];p=parent[node];cap[p]=min(cap[p],cap[node]-epsilon)
    result=np.empty(n,np.float64)
    for j in range(n):
        node=order[j];low=root_height+epsilon if node==root else result[parent[node]]+epsilon
        if cap[node]<low:raise ValueError('Incompatible fixed-boundary height bounds')
        result[node]=max(low,min(desired[node],cap[node]))
    return result,cap,int(depth.max())


def source_guided_drainage_witness(base_m, proposal_m, valid, allowed, baseline_graph,
                                    retained_terminal, metric, *, routing_method='excavation_cost', prescribed_edges=None, receiving_pair=None):
    """Static source-guided connectivity with immutable receiving geography.

    ALL terrain families require 7-15 fine GIS/scientific-image references,
    real source consumption and final matched comparison. This helper creates
    neither a qualified source bank nor a final terrain. Proposal-derived
    excavation cost guides a tree; it is not landscape-evolution physics.
    """
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    base=np.asarray(base_m,dtype=float);proposal=np.asarray(proposal_m,dtype=float)
    valid=np.asarray(valid);free=np.asarray(allowed);shape=base.shape
    if base.ndim!=2 or proposal.shape!=shape or valid.shape!=shape or free.shape!=shape:
        raise ValueError('Source-guided witness registration')
    if valid.dtype.kind!='b' or free.dtype.kind!='b' or not free.any() or np.any(free&~valid):
        raise ValueError('Source-guided witness domain')
    if not np.isfinite(base[valid]).all() or not np.isfinite(proposal[valid]).all():
        raise ValueError('Nonfinite source-guided witness input')
    recv=np.asarray(baseline_graph['receivers']);terminal=np.asarray(baseline_graph['terminals'])
    if recv.shape!=shape or terminal.shape!=shape or recv.dtype.kind not in 'iu' or terminal.dtype.kind not in 'iu':
        raise ValueError('Baseline graph registration')
    h,w=shape;n=base.size;rf=recv.ravel();ff=free.ravel();bf=base.ravel()
    if not 0<=retained_terminal<n or not valid.ravel()[retained_terminal] or rf[retained_terminal]>=0:
        raise ValueError('Retained terminal identity')
    if not np.all(terminal[free]==retained_terminal):raise ValueError('Mixed editable terminal ownership')
    if np.any((rf < -1)|(rf>=n)):raise ValueError('Baseline receiver range')
    linked=np.flatnonzero(valid.ravel()&(rf>=0))
    if not valid.ravel()[rf[linked]].all() or np.any(bf[linked]<=bf[rf[linked]]):
        raise ValueError('Baseline graph lacks strict valid downhill links')
    # First free re-entry or terminal along each immutable continuation. Do NOT
    # treat an arbitrary fixed neighbour as an outlet. Pointer jumping is exact.
    ends=np.arange(n,dtype=np.int64);move=linked[~ff[linked]];ends[move]=rf[move]
    for iteration in range(n.bit_length()+1):
        next_ends=ends[ends]
        if np.array_equal(next_ends,ends):break
        ends=next_ends
    else:raise ValueError('Unresolved immutable continuation')
    ids=np.flatnonzero(ff);lookup=np.full(n,-1,np.int32);lookup[ids]=np.arange(len(ids),dtype=np.int32)
    yy,xx=np.divmod(ids,w);pairs=[];ports=[];reentry=0
    for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
        ok=(yy+dy>=0)&(yy+dy<h)&(xx+dx>=0)&(xx+dx<w)
        p=ids[ok];q=p+dy*w+dx;ok=valid.ravel()[q];p=p[ok];q=q[ok]
        edgefree=ff[q]
        if (dy>0 or dy==0 and dx>0) and edgefree.any():pairs.append((p[edgefree],q[edgefree],dy,dx))
        fixed=~edgefree;true=fixed&(ends[q]==retained_terminal)
        if true.any():ports.append(np.column_stack((p[true],q[true])))
        reentry+=int(np.sum(fixed&ff[ends[q]]))
    if not ports:raise ValueError('No immutable receiving continuation')
    ports=np.concatenate(ports);ranking=np.lexsort((ports[:,0],ports[:,1],bf[ports[:,1]]));root_node,root_fixed=map(int,ports[ranking[0]])
    if receiving_pair is not None:
        selected_port=np.asarray(receiving_pair)
        if selected_port.shape!=(2,) or selected_port.dtype.kind not in 'iu' or not np.any(np.all(ports==selected_port,axis=1)):
            raise ValueError('Prescribed receiving pair lacks immutable continuation')
        root_node,root_fixed=map(int,selected_port)
    root=int(lookup[root_node]);root_height=float(bf[root_fixed])
    incoming=linked[~ff[linked]&ff[rf[linked]]]
    headroom=float(np.min(bf[incoming]-root_height)) if len(incoming) else float('inf')
    if headroom<=0:raise ValueError('Fixed inflow below selected receiving datum')
    # Physical rectangular strip volume: mean positive cut depth * link length
    # * mean cell width (sqrt area). No Earth absolute datum is used; proposal
    # is already in target metres. Explicit sparse zero-cost valley links stay.
    vectors={k:np.asarray(metric[k],dtype=float).ravel()*1000 for k in ('gyy','gxy','gyx','gxx')}
    if any(v.size!=n or not np.isfinite(v[valid.ravel()]).all() for v in vectors.values()):raise ValueError('Witness metric')
    area=np.abs(vectors['gxx']*vectors['gyy']-vectors['gxy']*vectors['gyx'])
    if np.any(area[valid.ravel()]<=0):raise ValueError('Witness physical cell area')
    if routing_method=='basin_spill_multiport':
        if prescribed_edges is not None or receiving_pair is not None:
            raise ValueError('Multiport routing cannot override prescribed branch/port')
        parents,basin_report=_earth_basin_spill_tree(proposal,free,metric,ids,lookup,root,pairs,
            ports=ports,fixed_base=base)
        combined=recv.copy();combined.ravel()[ids]=parents
        witness,edges,drops,report=prescribed_forest_witness(base,proposal,valid,free,combined)
        if witness is None:raise ValueError('Multiport forest incompatible with fixed heights: '+str(report))
        report.update(routing_method='source_descent_multiport_basin_spill',basin_connections=basin_report,
            immutable_receiving_pairs=len(ports),excluded_reentry_pairs=reentry,
            changed_free_receivers=int(np.sum(parents!=rf[ids])))
        return witness,edges,drops,report
    if routing_method not in ('excavation_cost','priority_flood','basin_spill'):
        raise ValueError('Unknown source routing method')
    if routing_method=='basin_spill':
        parent,basin_report=_earth_basin_spill_tree(proposal,free,metric,ids,lookup,root,pairs)
    elif routing_method=='priority_flood':
        # The existing source-atlas algorithm supplies connectivity only. It
        # preserves strict descent outside filled depressions; it does not
        # replace fine GIS morphology with a filled surface. ALL terrain types
        # still require 7-15 fine GIS/image references and final comparisons.
        from numba import njit
        import cearoi_erosion_v4 as erosion
        import l3_source_support_v19 as support
        flood=njit(cache=False)(erosion.fill_epsilon.py_func)
        terrain=np.where(free,proposal,np.inf);seed=np.zeros(shape,bool)
        seed.ravel()[root_node]=True
        terrain.ravel()[root_node]=max(proposal.ravel()[root_node],root_height+1e-4)
        filled=flood(terrain,seed,1e-4,np.ones(8),False).reshape(shape)
        if not np.isfinite(filled[free]).all():raise ValueError('Disconnected source-guided editable domain')
        drainage=support.raw_drainage_transfer(filled,free,metric)
        if not np.all(drainage['terminals'][free]==root_node):raise ValueError('Flood tree does not reach fixed port')
        receivers=drainage['receivers'].ravel()[ids]
        parent=np.full(len(ids),-1,np.int64);other=ids!=root_node
        parent[other]=lookup[receivers[other]]
        if np.any(parent[other]<0):raise ValueError('Flood tree crosses held ownership')
    else:
        cut=np.maximum(proposal.ravel()-root_height,0.);rows=[];cols=[];costs=[]
        for p,q,dy,dx in pairs:
            east=dy*(vectors['gyx'][p]+vectors['gyx'][q])*.5+dx*(vectors['gxx'][p]+vectors['gxx'][q])*.5
            north=dy*(vectors['gyy'][p]+vectors['gyy'][q])*.5+dx*(vectors['gxy'][p]+vectors['gxy'][q])*.5
            length=np.hypot(east,north);width=(np.sqrt(area[p])+np.sqrt(area[q]))*.5
            cost=(cut[p]+cut[q])*.5*length*width
            rows.extend((lookup[p],lookup[q]));cols.extend((lookup[q],lookup[p]));costs.extend((cost,cost))
        graph=coo_matrix((np.concatenate(costs),(np.concatenate(rows),np.concatenate(cols))),shape=(len(ids),len(ids))).tocsr()
        distance,parent=dijkstra(graph,directed=True,indices=root,return_predecessors=True)
        if not np.isfinite(distance).all():raise ValueError('Disconnected source-guided editable domain')
        parent=np.asarray(parent,np.int64);parent[root]=-1
    branch_report=None
    if prescribed_edges is not None:
        e=np.asarray(prescribed_edges)
        if e.ndim!=2 or e.shape[1]!=2 or e.dtype.kind not in 'iu' or not len(e) or np.any(e<0) or np.any(e>=n):
            raise ValueError('Prescribed branch edge registration')
        if len(np.unique(e[:,0]))!=len(e) or not ff[e[:,0]].all():raise ValueError('Repeated or held branch node')
        if np.any(np.max(abs(np.stack((e//w,e%w),axis=-1)[:,0]-np.stack((e//w,e%w),axis=-1)[:,1]),axis=1)!=1):
            raise ValueError('Non-neighbour branch edge')
        forced=np.zeros(n,bool);forced[e[:,0]]=True
        if not forced[root_node] or not np.all(forced[e[:,1]]|(e[:,1]==root_fixed)):
            raise ValueError('Branch subtree is not closed to its receiving root')
        exits=e[e[:,1]==root_fixed]
        if exits.shape!=(1,2) or not np.array_equal(exits[0],[root_node,root_fixed]):
            raise ValueError('Branch subtree has another fixed exit')
        ends=np.arange(n);ends[e[:,0]]=e[:,1]
        for _ in range(n.bit_length()+1):
            new_ends=ends[ends]
            if np.array_equal(new_ends,ends):break
            ends=new_ends
        if not np.all(ends[e[:,0]]==root_fixed):raise ValueError('Cyclic/disconnected prescribed branch graph')
        parent[lookup[e[:,0]]]=lookup[e[:,1]];parent[root]=-1
        branch_report=dict(nodes=len(e),receiving_pair=[root_node,root_fixed],
            preservation='All supplied source-unit nodes/cuts retained; other proposal-tree paths attach to this closed rooted subtree.')
    upper=np.full(len(ids),np.inf);np.minimum.at(upper,lookup[rf[incoming]],bf[incoming])
    desired=proposal.ravel()[ids];_,_,depth=_earth_witness_tree(parent,root,desired,upper,root_height,0.)
    epsilon=min(1e-4,headroom/(4*(depth+2)))
    rounding=64*np.finfo(float).eps*max(1.,float(np.max(abs(base[valid]))))
    if epsilon<=rounding:raise ValueError('Fixed headroom too small for reliable descending witness')
    upper-=epsilon
    values,cap,depth=_earth_witness_tree(parent,root,desired,upper,root_height,epsilon)
    witness=base.copy();witness.ravel()[ids]=values
    parents=np.empty(len(ids),np.int64);parents[root]=root_fixed;other=np.arange(len(ids))!=root;parents[other]=ids[parent[other]]
    edges=np.concatenate((np.column_stack((ids,parents)),np.column_stack((incoming,rf[incoming]))))
    actual=witness.ravel()[edges[:,0]]-witness.ravel()[edges[:,1]]
    if np.any(actual<=0) or not np.array_equal(witness[~free],base[~free],equal_nan=True):raise ValueError('Witness reconstruction failed')
    drops=np.minimum(actual*.5,epsilon*.5)
    report=dict(status='SOURCE_GUIDED_FEASIBLE_WITNESS_NOT_TERRAIN',free_cells=len(ids),edges=len(edges),
        fixed_incoming_edges=len(incoming),immutable_receiving_pairs=len(ports),excluded_reentry_pairs=reentry,
        chosen_receiving_pair=[root_node,root_fixed],receiving_height_m=root_height,
        fixed_inflow_min_headroom_m=headroom if np.isfinite(headroom) else None,max_tree_depth=depth,
        numerical_epsilon_m=epsilon,minimum_actual_drop_m=float(actual.min()),minimum_constraint_drop_m=float(drops.min()),
        suggested_constraint_tolerance_m=min(1e-7,float(drops.min())/4),
        changed_free_receivers=int(np.sum(parents!=rf[ids])),cost_units='m3 static full-depth excavation proxy',
        limitations=['A proposal-dependent least-cost tree is not a surveyed or physically simulated channel network.',
                     'Witness heights are numerical feasibility evidence, not final terrain.',
                     'Final fitted raw terminal transfer, geography, novelty and all reference comparisons remain required.'])
    if branch_report is not None:report['prescribed_branches']=branch_report
    if routing_method=='priority_flood':
        report['routing_method']='priority_flood_then_physical_steepest'
        report['cost_units']=None
        report['connectivity_only_fill_cells']=int(np.sum(filled[free]>proposal[free]+1e-9))
        report['connectivity_only_max_fill_m']=float(np.max(filled[free]-proposal[free]))
        report['limitations'][0]='Priority-flood connectivity is a numerical routing witness, not physical erosion or final filled terrain.'
    if routing_method=='basin_spill':
        report['routing_method']='source_descent_with_basin_spill_path_reversal'
        report['cost_units']=None;report['basin_connections']=basin_report
        report['limitations'][0]='Only numerical basin-spill connectivity is inferred; no lake removal, erosion history or terrain acceptance is established.'
    return witness,edges,drops,report


def _earth_basin_spill_tree(proposal, free, metric, ids, lookup, root, pairs, *, ports=None, fixed_base=None):
    """Cordonnier 2019 basin MST + path reversal; keep other source branches.

    ALL terrain families require 7-15 fine GIS/image references before and
    after shaping. This numerical graph is neither prescribed hydrology nor
    a licence to drain real lakes; caller must qualify geography and source.
    """
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import minimum_spanning_tree, breadth_first_order
    import l3_source_support_v19 as support
    graph=support.raw_drainage_transfer(proposal,free,metric)
    receiver=graph['receivers'].ravel()[ids];parent=np.full(len(ids),-1,np.int64)
    linked=receiver>=0;parent[linked]=lookup[receiver[linked]]
    multi=ports is not None;exits=None;virtual=len(ids);elevation=proposal.ravel()[ids]
    if multi:
        # ALL terrain families still require 7-15 qualified GIS/image references.
        # The virtual node means the SAME verified immutable destination, not
        # an invented outlet elevation. Each real port retains its held height.
        ports=np.asarray(ports);fixed=np.asarray(fixed_base)
        if ports.ndim!=2 or ports.shape[1]!=2 or not len(ports) or fixed.shape!=proposal.shape:
            raise ValueError('Multiport registration')
        if not free.ravel()[ports[:,0]].all() or free.ravel()[ports[:,1]].any():raise ValueError('Multiport ownership')
        w=proposal.shape[1];exits=np.full(virtual,-1,np.int64)
        def slopes(a,z_to,q):
            dy=q//w-a//w;dx=q%w-a%w
            distance=1000*np.hypot(dy*np.asarray(metric['gyy']).ravel()[a]+dx*np.asarray(metric['gyx']).ravel()[a],
                dy*np.asarray(metric['gxy']).ravel()[a]+dx*np.asarray(metric['gxx']).ravel()[a])
            return (proposal.ravel()[a]-z_to)/distance
        best=np.zeros(virtual);best[linked]=slopes(ids[linked],proposal.ravel()[receiver[linked]],receiver[linked])
        pp=ports[:,0];qq=ports[:,1];ps=slopes(pp,fixed.ravel()[qq],qq)
        # Exact maximum source-descent per node; deterministic height/id ties.
        rank=np.lexsort((qq,-ps,pp));sp=pp[rank];take=rank[np.r_[True,sp[1:]!=sp[:-1]]]
        ix=lookup[pp[take]];better=ps[take]>best[ix];ix=ix[better];chosen=take[better]
        parent[ix]=virtual;exits[ix]=qq[chosen]
        parent=np.r_[parent,-1];root=virtual
    else:parent[root]=-1
    original=parent.copy();ends=np.arange(len(parent),dtype=np.int64)
    linked=parent>=0;ends[linked]=parent[linked]
    for _ in range(len(ids).bit_length()+1):
        nxt=ends[ends]
        if np.array_equal(nxt,ends):break
        ends=nxt
    else:raise ValueError('Cyclic raw source descent')
    sinks,basins=np.unique(ends,return_inverse=True);count=len(sinks);root_basin=int(basins[root])
    # Shared final conversion keeps fixed-port IDs separate from basin IDs.
    def finish(report):
        if not multi:return parent,report
        dest=parent[:virtual];to_fixed=dest==virtual
        if np.any(dest<0) or np.any(dest>virtual) or np.any(exits[to_fixed]<0):raise ValueError('Unresolved multiport forest')
        result=np.empty(virtual,np.int64);result[~to_fixed]=ids[dest[~to_fixed]];result[to_fixed]=exits[to_fixed]
        report.update(selected_exit_edges=int(to_fixed.sum()),eligible_exit_edges=len(ports))
        return result,report
    if count==1:return finish(dict(source_basins=1,changed_raw_receivers=0,spill_links=0))
    if not pairs:raise ValueError('Disconnected source-guided editable domain')
    pp=np.concatenate([p for p,q,dy,dx in pairs]);qq=np.concatenate([q for p,q,dy,dx in pairs])
    p=lookup[pp];q=lookup[qq];fixed_ids=np.full(len(p),-1,np.int64)
    level=np.maximum(elevation[p],elevation[q])
    if multi:
        p=np.r_[p,lookup[ports[:,0]]];q=np.r_[q,np.full(len(ports),virtual)]
        fixed_ids=np.r_[fixed_ids,ports[:,1]]
        level=np.r_[level,np.maximum(proposal.ravel()[ports[:,0]],fixed.ravel()[ports[:,1]])]
    a=basins[p];b=basins[q];different=a!=b
    if not different.any():raise ValueError('Disconnected source-guided editable domain')
    p=p[different];q=q[different];a=a[different];b=b[different];level=level[different];fixed_ids=fixed_ids[different]
    swap=a>b;p,q=np.where(swap,q,p),np.where(swap,p,q);a,b=np.minimum(a,b),np.maximum(a,b)
    order=np.lexsort((q,p,level,b,a));p=p[order];q=q[order];a=a[order];b=b[order];level=level[order];fixed_ids=fixed_ids[order]
    first=np.r_[True,(a[1:]!=a[:-1])|(b[1:]!=b[:-1])]
    p=p[first];q=q[first];a=a[first];b=b[first];level=level[first];fixed_ids=fixed_ids[first]
    # Every spanning tree has count-1 edges. A constant positive offset leaves
    # its minimum unchanged and prevents sparse zero edges disappearing.
    weight=level-level.min()+1.
    adjacency=coo_matrix((np.r_[weight,weight],(np.r_[a,b],np.r_[b,a])),shape=(count,count)).tocsr()
    tree=minimum_spanning_tree(adjacency);tree=(tree+tree.T).tocsr()
    order,predecessor=breadth_first_order(tree,root_basin,directed=False,return_predecessors=True)
    if len(order)!=count:raise ValueError('Disconnected source-guided editable domain')
    passes={(int(i),int(j)):(int(x),int(y),int(f)) for i,j,x,y,f in zip(a,b,p,q,fixed_ids)}
    for basin in order[1:]:
        downstream=int(predecessor[basin]);key=(min(int(basin),downstream),max(int(basin),downstream))
        x,y,fixed_id=passes[key];inside,outside=(x,y) if basin==key[0] else (y,x)
        node=inside;next_receiver=outside;steps=0
        while node>=0:
            old=int(parent[node]);parent[node]=next_receiver
            if multi and next_receiver==virtual:exits[node]=fixed_id
            next_receiver=node;node=old;steps+=1
            if steps>len(ids):raise ValueError('Cycle during source branch reversal')
    # The caller's complete tree walk independently refuses cycles/disconnection.
    changed=int(np.sum(parent!=original))
    return finish(dict(source_basins=count,changed_raw_receivers=changed,spill_links=count-1,
        preserved_raw_receivers=len(ids)-changed,minimum_spill_m=float(level.min()),maximum_spill_m=float(level.max())))



from numba import njit as _earth_njit


@_earth_njit(cache=False)
def _earth_clip_polygon(points, count, axis, bound, above):
    result=np.empty((12,2),np.float64);n=0
    if count==0:return result,n
    previous=points[count-1];pin=(previous[axis]>=bound) if above else (previous[axis]<=bound)
    for k in range(count):
        current=points[k];cin=(current[axis]>=bound) if above else (current[axis]<=bound)
        if cin!=pin:
            t=(bound-previous[axis])/(current[axis]-previous[axis])
            result[n]=previous+t*(current-previous);n+=1
        if cin:result[n]=current;n+=1
        previous=current;pin=cin
    return result,n


@_earth_njit(cache=False)
def _earth_triangle_mean(z,eligible,triangle,max_cells):
    """Exact integral of piecewise bilinear z over one affine mapped triangle."""
    area=abs((triangle[1,0]-triangle[0,0])*(triangle[2,1]-triangle[0,1])-
             (triangle[1,1]-triangle[0,1])*(triangle[2,0]-triangle[0,0]))*.5
    if area<=0:raise ValueError('Degenerate source triangle')
    x0=int(np.floor(triangle[:,0].min()));x1=int(np.floor(triangle[:,0].max()))
    y0=int(np.floor(triangle[:,1].min()));y1=int(np.floor(triangle[:,1].max()))
    if (x1-x0+1)*(y1-y0+1)>max_cells:raise ValueError('Sampling resource cell bound exceeded')
    total=0.;covered=0.
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            p,n=_earth_clip_polygon(triangle,3,0,float(x),True)
            p,n=_earth_clip_polygon(p,n,0,float(x+1),False)
            p,n=_earth_clip_polygon(p,n,1,float(y),True)
            p,n=_earth_clip_polygon(p,n,1,float(y+1),False)
            for k in range(1,n-1):
                a=p[0];b=p[k];c=p[k+1]
                piece=abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))*.5
                if piece==0:continue
                if y<0 or x<0 or y+1>=z.shape[0] or x+1>=z.shape[1]:
                    raise ValueError('Cell footprint exceeds acquired source support')
                if not (eligible[y,x] and eligible[y+1,x] and eligible[y,x+1] and eligible[y+1,x+1]):
                    raise ValueError('Cell footprint touches unapproved source sample')
                value=0.
                # Three symmetric barycentric points integrate degree two
                # exactly. Bilinear source height composed with an affine map
                # is quadratic; clipping splits every source interpolation cell.
                for vertex in range(3):
                    q=(a+b+c)/6.+(a if vertex==0 else (b if vertex==1 else c))*.5
                    u=q[0]-x;v=q[1]-y
                    value+=(1-v)*((1-u)*z[y,x]+u*z[y,x+1])+v*((1-u)*z[y+1,x]+u*z[y+1,x+1])
                total+=piece*value/3.;covered+=piece
    if abs(covered-area)>1e-9*max(1.,area):raise ValueError('Incomplete source integration area')
    return total/area


@_earth_njit(cache=False)
def _earth_cell_mean_kernel(z,eligible,target,mapped,max_cells):
    h,w=target.shape[:2];result=np.empty((h-2,w-2));minimum_area=np.inf;maximum_area=0.
    # Eight rays around each pixel centre. Corner values are evaluated in the
    # SAME UL->LR PL triangulation used by transport_earth_features, not a new
    # continuous TPS or bilinear deformation.
    for y in range(1,h-1):
        for x in range(1,w-1):
            rings=np.empty((2,8,2))
            for which in range(2):
                v=target if which==0 else mapped
                rings[which,0]=(v[y-1,x-1]+v[y,x])*.5
                rings[which,1]=(v[y-1,x]+v[y,x])*.5
                rings[which,2]=(v[y-1,x]+v[y,x+1])*.5
                rings[which,3]=(v[y,x+1]+v[y,x])*.5
                rings[which,4]=(v[y+1,x+1]+v[y,x])*.5
                rings[which,5]=(v[y+1,x]+v[y,x])*.5
                rings[which,6]=(v[y,x-1]+v[y+1,x])*.5
                rings[which,7]=(v[y,x-1]+v[y,x])*.5
            integral=0.;area=0.
            for k in range(8):
                a=rings[0,k]-target[y,x];b=rings[0,(k+1)%8]-target[y,x]
                weight=abs(a[0]*b[1]-a[1]*b[0])*.5
                tri=np.empty((3,2));tri[0]=mapped[y,x];tri[1]=rings[1,k];tri[2]=rings[1,(k+1)%8]
                integral+=weight*_earth_triangle_mean(z,eligible,tri,max_cells);area+=weight
            if area<=0:raise ValueError('Degenerate target cell footprint')
            result[y-1,x-1]=integral/area
            minimum_area=min(minimum_area,area);maximum_area=max(maximum_area,area)
    return result,minimum_area,maximum_area


@_earth_njit(cache=False)
def _earth_observed_cell_mean_kernel(z,eligible,target,mapped,max_cells):
    h,w=target.shape[:2];result=np.full((h-2,w-2),np.nan);minimum_area=np.inf;maximum_area=0.
    # Eight rays around each pixel centre. Corner values are evaluated in the
    # SAME UL->LR PL triangulation used by transport_earth_features, not a new
    # continuous TPS or bilinear deformation.
    for y in range(1,h-1):
        for x in range(1,w-1):
            rings=np.empty((2,8,2))
            for which in range(2):
                v=target if which==0 else mapped
                rings[which,0]=(v[y-1,x-1]+v[y,x])*.5
                rings[which,1]=(v[y-1,x]+v[y,x])*.5
                rings[which,2]=(v[y-1,x]+v[y,x+1])*.5
                rings[which,3]=(v[y,x+1]+v[y,x])*.5
                rings[which,4]=(v[y+1,x+1]+v[y,x])*.5
                rings[which,5]=(v[y+1,x]+v[y,x])*.5
                rings[which,6]=(v[y,x-1]+v[y+1,x])*.5
                rings[which,7]=(v[y,x-1]+v[y,x])*.5
            # Conservative rectangle of all source interpolation stencils.
            # Refuse unsupported observations BEFORE reading their heights.
            xmin=min(mapped[y,x,0],np.min(rings[1,:,0]));xmax=max(mapped[y,x,0],np.max(rings[1,:,0]))
            ymin=min(mapped[y,x,1],np.min(rings[1,:,1]));ymax=max(mapped[y,x,1],np.max(rings[1,:,1]))
            x0=int(np.floor(xmin));x1=int(np.floor(xmax))+1;y0=int(np.floor(ymin));y1=int(np.floor(ymax))+1
            if x0<0 or y0<0 or x1>=z.shape[1] or y1>=z.shape[0]:continue
            if not np.all(eligible[y0:y1+1,x0:x1+1]):continue
            integral=0.;area=0.
            for k in range(8):
                a=rings[0,k]-target[y,x];b=rings[0,(k+1)%8]-target[y,x]
                weight=abs(a[0]*b[1]-a[1]*b[0])*.5
                tri=np.empty((3,2));tri[0]=mapped[y,x];tri[1]=rings[1,k];tri[2]=rings[1,(k+1)%8]
                integral+=weight*_earth_triangle_mean(z,eligible,tri,max_cells);area+=weight
            if area<=0:raise ValueError('Degenerate target cell footprint')
            result[y-1,x-1]=integral/area
            minimum_area=min(minimum_area,area);maximum_area=max(maximum_area,area)
    return result,minimum_area,maximum_area


def sample_earth_cell_means(source_m,source_step_m,eligible,target_xy_m,mapped_source_xy_m,*,max_source_cells_per_triangle=4096,allow_unobserved=False,structured_rows=False):
    """Cell means on the interior of a checked map with a one-sample collar.

    ALL terrain families start/stop with 7-15 qualified fine GIS/scientific-image
    examples per subclass. This sampling operation neither qualifies a bank nor
    certifies naturalness, changed drainage, novelty or terrain fidelity.
    Source map coordinates follow adapt_earth_feature: metres from sample [0,0],
    east positive and north positive. Source heights are bilinearly reconstructed.
    The area mean is a footprint low-pass, NOT an ideal bandlimited reconstruction.
    """
    z=np.asarray(source_m,dtype=np.float64);mask=np.asarray(eligible)
    target=np.asarray(target_xy_m,dtype=np.float64);mapped=np.asarray(mapped_source_xy_m,dtype=np.float64)
    if z.ndim!=2 or min(z.shape)<2 or mask.shape!=z.shape or mask.dtype.kind!='b' or not np.isfinite(z).all():
        raise ValueError('Invalid source heights/eligibility')
    if not np.isfinite(source_step_m) or source_step_m<=0 or type(max_source_cells_per_triangle) is not int or max_source_cells_per_triangle<1:
        raise ValueError('Invalid physical sampling/resource bound')
    if target.ndim!=3 or target.shape[-1]!=2 or mapped.shape!=target.shape or min(target.shape[:2])<3:
        raise ValueError('A complete one-sample target map collar is required')
    if not np.isfinite(target).all() or not np.isfinite(mapped).all():raise ValueError('Nonfinite map')
    embedding=verify_sampled_feature_map(target,mapped,structured_rows=structured_rows)
    source_index=mapped/np.array([source_step_m,-source_step_m])
    if type(allow_unobserved) is not bool:raise ValueError('Observation policy must be explicit boolean')
    if allow_unobserved:
        # ALL terrain subclasses require7-15 qualified GIS/image references and
        # final morphology/no-copy comparisons. Unknown beds remain NaN, never
        # zero, interpolation, filled Earth heights or implicit gradient input.
        # Actual-target placement must retain complete landforms and cover every
        # required gradient stencil before a terrain solve can be admitted.
        values,amin,amax=_earth_observed_cell_mean_kernel(z,mask,target,source_index,max_source_cells_per_triangle)
        observed=np.isfinite(values)
        if not observed.any():raise ValueError('No fully observed target cell footprints')
        return values,dict(status='OBSERVED_FOOTPRINT_GUIDANCE_NOT_TERRAIN',
            method='unchanged exact integral on conservatively complete observed stencils',
            observed_cells=int(observed.sum()),unavailable_cells=int((~observed).sum()),
            source_step_m=float(source_step_m),retained_map_slice=[1,-1,1,-1],
            target_cell_area_m2_min_max=[float(amin),float(amax)],embedding=embedding,
            limitations=['Unobserved outputs are NaN; no Earth bed reconstruction or filling.',
                'Complete Cëaroi source/gradient coverage and connected-landform qualification remain required.',
                'The conservative stencil may censor additional cells near oblique exclusions.',
                'Observation validity does not certify naturalness, bank coverage, novelty or final fidelity.'])
    values,amin,amax=_earth_cell_mean_kernel(z,mask,target,source_index,max_source_cells_per_triangle)
    if not np.isfinite(values).all():raise ValueError('Nonfinite cell means')
    return values,dict(status='FOOTPRINT_SAMPLING_NOT_TERRAIN_ACCEPTANCE',
        method='exact piecewise-bilinear source integral through checked UL-to-LR PL map',
        source_step_m=float(source_step_m),retained_map_slice=[1,-1,1,-1],
        target_cell_area_m2_min_max=[float(amin),float(amax)],embedding=embedding,
        limitations=['Cell-area low-pass is not a perfect Nyquist filter.',
                    'New source/target drainage must be checked on retained cell means.',
                    'Source naturalness and effective native accuracy are separate gates.'])



def plan_earth_seed_placement(allowed,banks,east_step_m,north_step_m,feature_key,*,core_cells=40):
    """Explicit data-driven donor neighbourhoods, no heights or terrain admission.

    ALL terrain subclasses need 7-15 qualified varied fine GIS/image examples,
    actual seed consumption and final comparisons. A manifest is NOT a qualified
    bank, preserved target topology, naturalness or recognizable-repetition proof.
    Input source feature bounds come from complete upstream/cut inventories.
    A different donor supplies the interior junction target; four corner controls
    keep the physical scale. Geometry validity still requires the existing map
    verifier and complete-feature transport before any placement is consumed.
    """
    free=np.asarray(allowed);dx=np.asarray(east_step_m,dtype=float)
    if free.ndim!=2 or free.dtype.kind!='b' or not free.any():raise ValueError('Placement requires nonempty Boolean ownership')
    h,w=free.shape
    if dx.shape!=(h,) or not np.isfinite(dx).all() or np.any(dx<=0) or not np.isfinite(north_step_m) or north_step_m<=0:
        raise ValueError('Placement physical metric')
    if type(core_cells) is not int or core_cells<4 or core_cells%2 or not isinstance(feature_key,str) or not feature_key:
        raise ValueError('Even assembly core and immutable feature key required')
    if not 7<=len(banks)<=15 or len({b['id'] for b in banks})!=len(banks):raise ValueError('Distinct 7-15 source bank required')
    half=(core_cells+1)*max(float(dx.max()),float(north_step_m))*.5
    pools=[];templates=[]
    for bi,bank in enumerate(banks):
        labels=np.asarray(bank['labels']);recv=np.asarray(bank['receivers']).ravel();mask=np.asarray(bank['eligible'])
        step=float(bank['step_m'])
        if labels.ndim!=2 or labels.dtype.kind not in 'iu' or mask.shape!=labels.shape or mask.dtype.kind!='b' or recv.size!=labels.size:
            raise ValueError('Source feature geometry registration')
        if not np.isfinite(step) or step<=0 or np.any((recv<-1)|(recv>=labels.size)):
            raise ValueError('Source feature metric/receiver')
        degree=np.bincount(recv[recv>=0],minlength=labels.size).reshape(labels.shape)
        pool=[]
        for feature in bank['features']:
            label=int(feature['label']);ys,xs=np.nonzero(labels==label)
            if len(ys)!=feature['cells'] or not mask[ys,xs].all():raise ValueError('Incomplete source feature inventory')
            cy=(int(ys.min())+int(ys.max()))*.5;cx=(int(xs.min())+int(xs.max()))*.5
            centre=np.array([cx*step,-cy*step])
            # Entire interpolation support of the axis-aligned window, with
            # an extra source-cell collar. Actual warped support is checked later.
            margin=int(np.ceil(half/step))+1
            ya=int(np.floor(cy))-margin;yb=int(np.ceil(cy))+margin+1
            xa=int(np.floor(cx))-margin;xb=int(np.ceil(cx))+margin+1
            if ya<0 or xa<0 or yb>labels.shape[0] or xb>labels.shape[1] or not mask[ya:yb,xa:xb].all():continue
            ry,rx=map(int,feature['receiver_yx']);all_y=np.append(ys,ry);all_x=np.append(xs,rx)
            if max(float(np.max(abs(all_y-cy))),float(np.max(abs(all_x-cx))))*step+step/np.sqrt(2.)>=half:continue
            branch=(degree[ys,xs]>=2);jy=ys[branch];jx=xs[branch]
            if not len(jy):continue
            pick=int(np.argmin((jy-cy)**2+(jx-cx)**2))
            junction=np.array([jx[pick]*step,-jy[pick]*step])
            index=len(templates);pool.append(index)
            templates.append(dict(bank_index=bi,reference_id=bank['id'],source_feature_label=label,
                source_centre_m=centre.tolist(),source_junction_m=junction.tolist(),
                source_bbox_yxyx=feature['bbox_yxyx'],source_cells=int(feature['cells']),
                source_area_km2=float(feature['area_km2']),source_relief_m=float(feature['relief_above_outlet_m'])))
        if not pool:raise ValueError('No complete feature neighbourhood fits source '+bank['id'])
        pools.append(pool)
    boxes=[]
    yy,xx=np.nonzero(free)
    for y in range((int(yy.min())//core_cells)*core_cells,int(yy.max())+1,core_cells):
        for x in range((int(xx.min())//core_cells)*core_cells,int(xx.max())+1,core_cells):
            y1=min(y+core_cells,h);x1=min(x+core_cells,w)
            if not free[y:y1,x:x1].any():continue
            if y<1 or x<1 or y1>=h or x1>=w or y1-y!=core_cells or x1-x!=core_cells:
                raise ValueError('Complete assembly block/collar exceeds retained target context')
            boxes.append((y,y1,x,x1))
    rng=SS.rng(SEED,'earth-feature-placement',feature_key)
    choices=np.arange(len(boxes))%len(banks);rng.shuffle(choices)
    for pool in pools:rng.shuffle(pool)
    uses=np.zeros(len(banks),int);ownership=np.zeros(free.shape,np.int32);placements=[];pairs=set()
    for index,((y,y1,x,x1),bi) in enumerate(zip(boxes,choices),1):
        bi=int(bi);pool=pools[bi];primary=pool[int(uses[bi])%len(pool)];uses[bi]+=1
        p=templates[primary];centre=np.asarray(p['source_centre_m']);junction=np.asarray(p['source_junction_m'])
        alternatives=[(j,q) for bj,pool2 in enumerate(pools) if bj!=bi for j in pool2 for q in range(4)]
        rng.shuffle(alternatives);selected=None
        for j,q in alternatives:
            s=templates[j];offset=np.asarray(s['source_junction_m'])-np.asarray(s['source_centre_m'])
            theta=q*np.pi/2;r=np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
            pair=(primary,q,float(offset[0]),float(offset[1]))
            if pair not in pairs and not np.allclose(offset,(junction-centre)@r,rtol=0,atol=1e-10):
                selected=(j,q,pair);break
        if selected is None:raise ValueError('Distinct nonaffine source controls exhausted')
        secondary,quarter,pair=selected;angle=quarter*np.pi/2
        rotation=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
        s=templates[secondary]
        rowsteps=dx[y-1:y1+1];rows=np.arange(core_cells+2)-(core_cells+1)*.5
        ty,tx=np.meshgrid(-rows*north_step_m,rows,indexing='ij')
        target=np.stack((tx*rowsteps[:,None],ty),axis=-1)
        corners=target[[0,0,-1,-1],[0,-1,-1,0]]
        other_offset=np.asarray(s['source_junction_m'])-np.asarray(s['source_centre_m'])
        sc=np.vstack((corners@rotation.T+centre,junction))
        tc=np.vstack((corners,other_offset))
        # Repeated control tuples are refused rather than relabelled as variety.
        pairs.add(pair)
        inside=free[y:y1,x:x1];ownership[y:y1,x:x1][inside]=index
        placements.append(dict(placement_id=index,bbox_yxyx=[y,y1,x,x1],primary_template=primary,
            secondary_template=secondary,quarter_turn=quarter,reference_id=p['reference_id'],
            source_controls_m=sc.tolist(),target_controls_m=tc.tolist(),owned_cells=int(inside.sum()),
            full_owned_block=bool(inside.all())))
    if np.any(free&(ownership==0)) or np.any(~free&(ownership!=0)):
        raise ValueError('Incomplete or excessive placement ownership')
    return ownership,dict(status='PLACEMENT_MANIFEST_NOT_HEIGHTS_OR_ADMISSION',core_cells=core_cells,
        feature_key=feature_key,seed=int(SS.feature_seed(SEED,'earth-feature-placement',feature_key)),seed_schema=SS.SEED_SCHEMA,
        allowed_cells=int(free.sum()),placements=placements,templates=templates,
        source_template_counts={b['id']:len(pool) for b,pool in zip(banks,pools)},
        primary_use_counts={b['id']:int(n) for b,n in zip(banks,uses)},distinct_control_combinations=len(pairs),
        repeated_control_combinations=len(placements)-len(pairs),
        limitations=['Numerical work blocks are not natural catchment boundaries.',
                    'Primary features must pass complete-map transport before use.',
                    'Cross-donor junction control is not by itself a no-copy proof.',
                    'Boundary blocks include immutable target context; no whole-feature claim there.',
                    'Actual maps, heights, seams, drainage and source comparisons remain required.'])



def sample_earth_placement(bank,template,placement,east_step_m,north_step_m,*,observer=None):
    """Sample a single frozen source neighbourhood; not Cëaroi terrain.

    ALL families require varied 7-15 source banks and final comparisons.
    Retain exact source labels/cuts and inspect naturalness/repetition separately.
    The source plane is added back before mean subtraction; no tilt is erased.
    """
    y0,y1,x0,x1=placement['bbox_yxyx'];h=y1-y0;w=x1-x0
    rowsteps=np.asarray(east_step_m)[y0-1:y1+1]
    tx=np.arange(w+2)-(w+1)*.5;ty=-((np.arange(h+2)-(h+1)*.5)*north_step_m)
    target=np.stack((np.broadcast_to(tx,(h+2,w+2))*rowsteps[:,None],np.broadcast_to(ty[:,None],(h+2,w+2))),axis=-1)
    height=np.asarray(bank['height_m'],dtype=float);mask=np.asarray(bank['eligible'])
    base=np.zeros((h+2,w+2),float)
    _,mapped,adaptation=adapt_earth_feature(height,bank['step_m'],mask,
        np.asarray(placement['source_controls_m']),np.asarray(placement['target_controls_m']),target,base,verify_mesh=True,mapping_method=placement.get('mapping_method','tps'))
    if 'retained_source_resolution_m' in placement:
        adaptation['retained_resolution_guard']=earth_map_resolution(target,mapped,bank['step_m'],placement['retained_source_resolution_m'])
    means,sampling=sample_earth_cell_means(height,bank['step_m'],mask,target,mapped)
    if observer:observer(dict(means=means,mapped=mapped,adaptation=adaptation,sampling=sampling))
    # Exact refinement of the existing UL->LR PL triangles. Its inset boundary
    # is the output pixel-footprint boundary, not the outer sample collar.
    def refine(v):
        q=np.empty((2*v.shape[0]-1,2*v.shape[1]-1,2))
        q[::2,::2]=v;q[::2,1::2]=(v[:,:-1]+v[:,1:])*.5
        q[1::2,::2]=(v[:-1]+v[1:])*.5
        q[1::2,1::2]=(v[:-1,:-1]+v[1:,1:])*.5
        return q[1:-1,1:-1]
    labels=np.where(bank['labels']==template['source_feature_label'],bank['labels'],0)
    transported,report=transport_earth_features(refine(target),refine(mapped),labels,bank['receivers'],bank['step_m'])
    if report['admitted_features']!=1 or report['admitted_source_cells']!=template['source_cells']:
        raise ValueError('Complete primary source feature does not fit actual retained pixel footprints')
    return means,mapped,transported,dict(placement_id=placement['placement_id'],reference_id=placement['reference_id'],
        source_feature_label=template['source_feature_label'],adaptation=adaptation,sampling=sampling,transport=report,
        status='SOURCE_NEIGHBOURHOOD_SAMPLED_NOT_JOINED_TERRAIN')



def assemble_earth_seed_differences(base_m,allowed,placements,sampled_neighbourhoods):
    """Exact sampled edge differences, with the approved two-sided seam rule.

    ALL families require 7-15 fine GIS/image references before and after shaping.
    These inputs consume actual sampled source heights. They do not constitute
    a fitted target surface, hydrology pass or naturalness/novelty acceptance.
    """
    base=np.asarray(base_m);free=np.asarray(allowed)
    patches=np.asarray(sampled_neighbourhoods)
    if base.ndim!=2 or free.shape!=base.shape or free.dtype.kind!='b' or not np.isfinite(base[free]).all():
        raise ValueError('Invalid seed assembly base/ownership')
    if len(placements)!=len(patches) or patches.ndim!=3 or not np.isfinite(patches).all():
        raise ValueError('Incomplete sampled source consumption')
    right=np.zeros(base.shape);left=np.zeros(base.shape);down=np.zeros(base.shape);up=np.zeros(base.shape)
    count=np.zeros(base.shape,np.uint8)
    for p,z in zip(placements,patches):
        y0,y1,x0,x1=map(int,p['bbox_yxyx']);sl=np.s_[y0:y1,x0:x1]
        if z.shape!=(y1-y0,x1-x0) or min(z.shape)<2:raise ValueError('Source/target block registration')
        if np.any(count[sl]):raise ValueError('Overlapping numerical source blocks')
        count[sl]=1;gx=np.diff(z,axis=1);gy=np.diff(z,axis=0)
        right[sl]=np.concatenate((gx,gx[:,-1:]),axis=1)
        left[sl]=np.concatenate((gx[:,:1],gx),axis=1)
        down[sl]=np.concatenate((gy,gy[-1:]),axis=0)
        up[sl]=np.concatenate((gy[:1],gy),axis=0)
    if np.any(free&(count!=1)):raise ValueError('Unseeded allowed target cells')
    east=np.diff(base.astype(float),axis=1);south=np.diff(base.astype(float),axis=0)
    ex=free[:,:-1]&free[:,1:];sy=free[:-1]&free[1:]
    east[ex]+=(.5*(right[:,:-1]+left[:,1:]))[ex]
    south[sy]+=(.5*(down[:-1]+up[1:]))[sy]
    return east,south,dict(status='PREPARED_EARTH_DIFFERENCES_NOT_TARGET_TERRAIN',
        placements_consumed=len(placements),owned_cells=int(free.sum()),
        source_affected_east_edges=int(ex.sum()),source_affected_south_edges=int(sy.sum()),
        held_crossing_edges='baseline difference retained exactly',
        seam_rule='mean of adjacent one-sided source differences; exact interior difference',
        source_amplitude_scale=1.,source_tilt_removed=False,
        limitations=['Global fitting can alter source detail and drainage; inspect actual saved outputs.',
                    'Numerical block boundaries need independent seam/artifact review.',
                    'Unique controls do not prove absence of recognizable source repetition.'])



def earth_branch_landmarks(bank):
    """Largest two-arm confluence in each existing complete source tree.

    ALL terrain families require 7-15 fine GIS/image references and real final
    comparisons. Raw D8 confluences are structural candidates, not surveyed
    channels or a naturalness certificate. No new channel-area cutoff is used.
    """
    height=np.asarray(bank['height_m']);labels=np.asarray(bank['labels'])
    recv=np.asarray(bank['receivers']).ravel();n=height.size;step=float(bank['step_m'])
    if labels.shape!=height.shape or recv.shape!=(n,) or not np.isfinite(height).all():
        raise ValueError('Branch landmark source registration')
    lab=labels.ravel();mass=(lab>0).astype(np.int64);largest=np.zeros(n,np.int64);second=largest.copy()
    for u in np.argsort(-height.ravel()):
        if lab[u]<=0:continue
        v=int(recv[u])
        if v>=0 and lab[v]==lab[u]:
            if not height.ravel()[u]>height.ravel()[v]:raise ValueError('Non-descending source branch')
            second[v]=max(second[v],min(largest[v],mass[u]));largest[v]=max(largest[v],mass[u]);mass[v]+=mass[u]
    result=[]
    for feature in bank['features']:
        indices=np.flatnonzero(lab==feature['label']);scores=second[indices]
        if len(indices)!=feature['cells']:raise ValueError('Incomplete source feature')
        if not scores.max():continue
        u=int(indices[np.argmax(scores)]);y,x=divmod(u,height.shape[1]);ry,rx=feature['receiver_yx']
        yy=indices//height.shape[1];xx=indices%height.shape[1]
        result.append(dict(label=int(feature['label']),xy_m=[x*step,-y*step],
            second_arm_cells=int(second[u]),largest_arm_cells=int(largest[u]),
            bounds_xy_m=[(min(int(xx.min()),rx)-.5)*step,-(max(int(yy.max()),ry)+.5)*step,
                         (max(int(xx.max()),rx)+.5)*step,-(min(int(yy.min()),ry)-.5)*step]))
    return result


def match_earth_branch_controls(primary,secondary,placement,primary_landmarks,secondary_landmarks):
    """Deterministic correspondence between complete-feature confluences.

    Unlike v35, all matched interior branch landmarks constrain the map. Their
    positions come from another approved donor, not random displacements.
    This is a source-method diagnostic; target geography and repetition still
    require independent checks before a placement can be admitted.
    """
    from scipy.optimize import linear_sum_assignment
    if primary['reference_id']==secondary['reference_id']:raise ValueError('Distinct donor geography required')
    pc=np.asarray(primary['source_centre_m']);sc=np.asarray(secondary['source_centre_m'])
    theta=placement['quarter_turn']*np.pi/2;rotation=np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
    corners=np.asarray(placement['target_controls_m'])[:4]
    y0,y1,x0,x1=placement['bbox_yxyx'];cells=min(y1-y0,x1-x0)
    half=np.min(np.max(abs(corners),axis=0))*cells/(cells+1)
    def contained(records,centre):
        kept=[]
        for item in records:
            x0,y0,x1,y1=np.asarray(item['bounds_xy_m'])-np.tile(centre,2)
            if max(abs(x0),abs(y0),abs(x1),abs(y1))<half:kept.append(item)
        return kept
    pa=contained(primary_landmarks,pc);sa=contained(secondary_landmarks,sc)
    if min(len(pa),len(sa))<3:raise ValueError('Fewer than three complete branch landmarks in support')
    pxy=np.array([p['xy_m'] for p in pa]);sxy=np.array([p['xy_m'] for p in sa])
    relative=(pxy-pc)@rotation;target=sxy-sc
    cost=np.sum((relative[:,None,:]-target[None,:,:])**2,axis=2)
    ii,jj=linear_sum_assignment(cost)
    result=dict(placement)
    result['source_controls_m']=np.vstack((np.asarray(placement['source_controls_m'])[:4],pxy[ii])).tolist()
    result['target_controls_m']=np.vstack((corners,target[jj])).tolist()
    result['branch_correspondences']=[dict(primary_label=pa[i]['label'],secondary_label=sa[j]['label'],
        displacement_m=float(np.sqrt(cost[i,j])),primary_second_arm_cells=pa[i]['second_arm_cells'],
        secondary_second_arm_cells=sa[j]['second_arm_cells']) for i,j in zip(ii,jj)]
    result['placement_method']='multiple_complete_branch_landmarks_diagnostic'
    return result



def _feature_control_flow_map(sc,tc,xy,tol):
    """Numerical coordinate transport; not physical erosion or a mesh proof.

    Factor the corner affine transform. In the aligned frame each landmark
    follows p(t)=p(0)+t*(p(1)-p(0)). Interpolate those prescribed velocities at
    their current positions, then integrate every query point through that
    time-dependent field. A finite sampled result still MUST pass the existing
    orientation/boundary/footprint tests; an ODE status is not admission.
    ALL terrain classes retain the 7-15 fine-GIS/source/final comparison rule.
    """
    from scipy.interpolate import RBFInterpolator
    from scipy.integrate import solve_ivp
    sc=np.asarray(sc,float);tc=np.asarray(tc,float);xy=np.asarray(xy,float)
    corner=np.column_stack((tc[:4],np.ones(4)))
    affine=np.linalg.lstsq(corner,sc[:4],rcond=None)[0];linear=affine[:2];offset=affine[2]
    if np.linalg.det(linear)<=0 or np.max(abs(corner@affine-sc[:4]))>32*tol:
        raise ValueError('Flow map requires exact orientation-preserving corner affine map')
    destination=(sc-offset)@np.linalg.inv(linear)
    origin=tc.mean(axis=0);scale=float(np.max(np.ptp(tc,axis=0)))
    first=(tc-origin)/scale;last=(destination-origin)/scale;velocity=last-first
    queries=np.vstack((xy.reshape(-1,2),tc));initial=(queries-origin)/scale
    relative_tol=128*np.finfo(float).eps;absolute_tol=max(16*np.finfo(float).eps,tol/(32*scale))
    def rhs(t,flat):
        centres=first+t*velocity
        if len(np.unique(centres,axis=0))!=len(centres):raise ValueError('Colliding landmark trajectories')
        field=RBFInterpolator(centres,velocity,kernel='thin_plate_spline',degree=1,smoothing=0.)
        return field(flat.reshape(-1,2)).ravel()
    result=solve_ivp(rhs,(0.,1.),initial.ravel(),method='DOP853',rtol=relative_tol,atol=absolute_tol,t_eval=[1.])
    if not result.success or result.t[-1]!=1.:raise ValueError('Landmark flow integration failed')
    final=result.y[:,-1].reshape(-1,2);mapped=(final*scale+origin)@linear+offset
    control_error=float(np.max(abs(mapped[-len(tc):]-sc)))
    if control_error>32*tol:raise ValueError('Landmark flow control error')
    reverse=solve_ivp(rhs,(1.,0.),final.ravel(),method='DOP853',rtol=relative_tol,atol=absolute_tol,t_eval=[0.])
    if not reverse.success:raise ValueError('Landmark reverse integration failed')
    reverse_error=float(np.max(abs(reverse.y[:,-1]-initial.ravel()))*scale)
    if reverse_error>32*tol:raise ValueError('Landmark flow reverse error')
    return mapped[:-len(tc)].reshape(xy.shape),control_error,dict(method='TPS_velocity_DOP853',
        forward_evaluations=result.nfev,reverse_evaluations=reverse.nfev,
        reverse_error_m=reverse_error,control_error_m=control_error,
        numerical_limit_m=32*tol,geological_time=False,stored_mesh_proof_required=True)




def earth_map_resolution(target_xy_m,mapped_source_xy_m,source_step_m,retained_step_m):
    """Exact affine Jacobians of BOTH stored triangles per retained map cell.

    This guards representation spacing, not naturalness, novelty or fidelity.
    All terrain subclasses still require 6--12 varied fine GIS/image examples.
    """
    target=np.asarray(target_xy_m,float);mapped=np.asarray(mapped_source_xy_m,float)
    if target.shape!=mapped.shape or target.ndim!=3 or target.shape[-1]!=2:raise ValueError('Resolution map registration')
    if not 0<source_step_m<=retained_step_m:raise ValueError('Native/retained resolution contract')
    values=[]
    for indexes in ((0,1,2),(0,2,3)):
        def triangles(a):
            corners=(a[:-1,:-1],a[:-1,1:],a[1:,1:],a[1:,:-1])
            origin=corners[indexes[0]]
            return np.stack((corners[indexes[1]]-origin,corners[indexes[2]]-origin),axis=-1)
        jac=triangles(mapped)@np.linalg.inv(triangles(target))
        if np.any(np.linalg.det(jac)<=0):raise ValueError('Resolution guard: folded map')
        values.append(np.linalg.svd(jac,compute_uv=False))
    low=min(float(v.min()) for v in values);high=max(float(v.max()) for v in values)
    maximum=source_step_m/low
    if maximum>retained_step_m:raise ValueError('Source representation stretched beyond retained resolution')
    return dict(triangle_singular_values_min_max=[low,high],effective_source_spacing_m_min_max=[source_step_m/high,maximum],retained_step_m=retained_step_m,all_stored_triangles_checked=True)


def qualify_earth_neighbourhood_controls(bank,placement,east_step_m,north_step_m,retained_step_m):
    """Keep a whole neighbourhood; select geometrically compatible landmarks.

    Secondary donor landmarks guide adaptation; they are not authored Cëaroi
    river controls. No landmark displacement is scaled to pass a visual score.
    Existing boundary correspondence is fixed at every stored perimeter sample.
    Accept correspondence candidates by source branch importance, with actual
    map/support/resolution checks, before inspecting any resulting height field.
    A sampled map is not a geological, hydrological or no-copy certificate.
    """
    y0,y1,x0,x1=placement['bbox_yxyx'];h=y1-y0;w=x1-x0
    rowsteps=np.asarray(east_step_m)[y0-1:y1+1]
    tx=np.arange(w+2)-(w+1)*.5;ty=-((np.arange(h+2)-(h+1)*.5)*north_step_m)
    xy=np.stack((np.broadcast_to(tx,(h+2,w+2))*rowsteps[:,None],np.broadcast_to(ty[:,None],(h+2,w+2))),axis=-1)
    sc=np.asarray(placement['source_controls_m']);tc=np.asarray(placement['target_controls_m'])
    affine=np.linalg.lstsq(np.column_stack((tc[:4],np.ones(4))),sc[:4],rcond=None)[0]
    if np.linalg.det(affine[:2])<=0:raise ValueError('Neighbourhood corner orientation')
    boundary=np.zeros(xy.shape[:2],bool);boundary[[0,-1],:]=True;boundary[:,[0,-1]]=True
    corners=np.zeros_like(boundary);corners[[0,0,-1,-1],[0,-1,-1,0]]=True
    edge=xy[boundary&~corners]
    chosen_tc=np.vstack((tc[:4],edge));chosen_sc=np.vstack((sc[:4],np.column_stack((edge,np.ones(len(edge))))@affine))
    correspondences=placement['branch_correspondences']
    order=sorted(range(len(correspondences)),key=lambda i:(-min(correspondences[i]['primary_second_arm_cells'],correspondences[i]['secondary_second_arm_cells']),i))
    accepted=[];rejected=[];base=np.zeros(xy.shape[:2])
    for index in order:
        proposed_tc=np.vstack((chosen_tc,tc[index+4]));proposed_sc=np.vstack((chosen_sc,sc[index+4]))
        try:
            _,mapped,report=adapt_earth_feature(bank['height_m'],bank['step_m'],bank['eligible'],proposed_sc,proposed_tc,xy,base,verify_mesh=True)
            spacing=earth_map_resolution(xy,mapped,bank['step_m'],retained_step_m)
        except ValueError as error:
            rejected.append(dict(index=index,reason=str(error)));continue
        chosen_tc=proposed_tc;chosen_sc=proposed_sc;accepted.append(index)
    if len(accepted)<3:raise ValueError('Fewer than three qualified neighbourhood correspondences: '+str((len(accepted),rejected)))
    result=dict(placement);result.update(source_controls_m=chosen_sc.tolist(),target_controls_m=chosen_tc.tolist(),mapping_method='tps',retained_source_resolution_m=float(retained_step_m),placement_method='boundary_fixed_resolution_qualified_neighbourhood')
    result['qualified_correspondences']=dict(accepted_indices=accepted,rejected=rejected,perimeter_samples=int(boundary.sum()),candidate_count=len(order),spacing=spacing,selection='Descending smaller-arm area; actual map support/embedding/resolution, no output-height or correlation selection.')
    return result


def _earth_terrain_source_banks(banks):
    """Refine declared terrain eligibility using verified non-bed evidence.

    ALL terrain families need7-15 qualified fine GIS/image examples and final
    morphology/no-copy comparison. Surface-water elevations are not submerged
    terrain. This optional mask excludes KNOWN non-bed cells only; absence of
    a flag never certifies dry terrain, current shorelines or artifact freedom.
    Keep original Earth data and author footprint unchanged. Lake/river-surface
    evidence may remain useful for its own class, but cannot become dry-land
    gradient guidance. Native bed data require their own qualified lineage.
    """
    if not any('nonterrain_surface_mask' in b for b in banks):return banks
    result=[]
    for bank in banks:
        if 'nonterrain_surface_mask' not in bank:result.append(bank);continue
        z=np.asarray(bank['height_m']);bad=np.asarray(bank['nonterrain_surface_mask']);eligible=np.asarray(bank.get('eligible'))
        if bad.shape!=z.shape or bad.dtype.kind!='b' or eligible.shape!=z.shape or eligible.dtype.kind!='b':raise ValueError('Registered boolean source-surface and author-eligibility masks required')
        refined=eligible&~bad
        result.append(dict(bank,eligible=refined,terrain_derivative_support=ndimage.binary_erosion(refined,structure=np.ones((3,3),bool))))
    return result


def compose_earth_branch_units(banks, feature_key, *, root_height_m=100., observer=None, junction_metric="point_stencil", branch_replacement=False, context_collar_cells=48, observed_contexts=False, prior_compositions=None, reserve_observed_receiving=False):
    """Compose complete sampled source trees at their receiving sections.

    ALL terrain families need 7-15 fine GIS/image references, adapted source
    structure and saved final comparisons. Rotated constituent units are INPUTS,
    not an assertion of no-copy compliance. The compound hierarchy and fitted
    surface require actual source-to-output and repetition review.
    """
    if type(observed_contexts) is not bool:raise ValueError('Explicit observed-context policy required')
    author_footprints=[np.asarray(b.get('eligible')) for b in banks] if observed_contexts else None
    banks=_earth_terrain_source_banks(banks)
    if observed_contexts:
        # ALL terrain subclasses require7-15 qualified GIS/image references,
        # connected detail and actual adaptation/repetition checks. A water
        # gap censors those observations, not the surrounding whole landscape.
        # Selected graph nodes still need complete known derivative support.
        if not 7<=len(banks)<=15:raise ValueError('Varied reference bank required')
        for b,a in zip(banks,author_footprints):
            if a.dtype.kind!='b' or a.shape!=np.asarray(b['height_m']).shape:raise ValueError('Author source footprint')
            if 'nonterrain_surface_mask' not in b:raise ValueError('Explicit known non-terrain mask required')
        banks=[dict(b,author_eligible=a) for b,a in zip(banks,author_footprints)]
    if type(branch_replacement) is not bool or type(context_collar_cells) is not int or context_collar_cells<1:raise ValueError('Branch replacement/context contract')
    if branch_replacement and any('eligible' not in b or 'routing_height_m' not in b for b in banks):raise ValueError('Replacement requires explicit source eligibility and routing-only geometry')
    # ALL subclasses retain 7-15 fine GIS/image references and before/after
    # morphology/no-copy proofs. Replacing a complete source tributary changes
    # composition, never authored target features or preserved pilot heights.
    if junction_metric not in ('point_stencil','contact_profile'):raise ValueError('Unknown branch junction metric')
    if not 7<=len(banks)<=15 or len({b['id'] for b in banks})!=len(banks):raise ValueError('Distinct 7-15 references required')
    steps=[float(b['step_m']) for b in banks]
    if not np.isfinite(steps).all() or min(steps)<=0 or len(set(steps))!=1:raise ValueError('Branch composition requires a common measured cell spacing')
    rotations=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    rng=SS.rng(SEED,'earth-branch-composition',feature_key);order=rng.permutation(len(banks))
    if branch_replacement:order=sorted(range(len(banks)),key=lambda i:(-max(f['area_km2'] for f in banks[i]['features']),i))
    # ALL terrain subclasses need7-15 qualified GIS references and final
    # morphology/no-copy comparison. Changing a seed string alone does not
    # vary this constrained search. Bind prior source/confluence identities
    # explicitly; a different hierarchy is necessary, not a novelty score.
    used_roots=set();used_connections=set()
    if prior_compositions is not None:
        if not observed_contexts or not branch_replacement or not isinstance(prior_compositions,list):raise ValueError('Composition history requires observed replacement mode')
        for prior in prior_compositions:
            prior_units={u['unit_id']:u for u in prior['units']}
            for u in prior['units']:
                if u['parent_unit']<0:used_roots.add((u['reference_id'],u['source_label']))
                else:
                    parent=prior_units[u['parent_unit']]
                    used_connections.add((u['reference_id'],u['source_label'],parent['reference_id'],u['parent_source_index'],u['quarter_turn']))
    if type(reserve_observed_receiving) is not bool:raise ValueError('Explicit receiving-context policy required')
    if reserve_observed_receiving and not (observed_contexts and branch_replacement):raise ValueError('Receiving context requires observed branch replacement')
    receiving_context=None;receiving_reserved=set();receiving_rejections=0
    occupied={(0,0):-1};unit_nodes=[];units=[];junctions=[];evaluated=0;rejected=0
    stencil=np.array([(y,x) for y in (-1,0,1) for x in (-1,0,1)])
    replacement_history=[]
    for bi in order:
        bi=int(bi);bank=banks[bi];z=np.asarray(bank['height_m']);labels=np.asarray(bank['labels']);recv=np.asarray(bank['receivers'])
        if z.ndim!=2 or z.shape!=labels.shape or recv.shape!=z.shape or not np.isfinite(z).all():raise ValueError('Branch source registration')
        parent_cache=None;occupied_origin=None;occupied_grid=None
        if branch_replacement and units:
            occupied_points=np.array(list(occupied),dtype=int);occupied_origin=occupied_points.min(axis=0);occupied_shape=occupied_points.max(axis=0)-occupied_origin+1
            if int(np.prod(occupied_shape))>64_000_000:raise ValueError('Branch layout exceeds approved frame capacity')
            occupied_grid=np.zeros(tuple(occupied_shape),bool);local=occupied_points-occupied_origin;occupied_grid[local[:,0],local[:,1]]=True
        ranked=sorted(bank['features'],key=lambda f:(-f['area_km2'],f['label']));chosen=None
        for feature in ranked:
            if not units and (bank['id'],int(feature['label'])) in used_roots:continue
            yy,xx=np.nonzero(labels==feature['label']);branch_points=np.column_stack((yy,xx));outlet=np.asarray(feature['outlet_yx']);receiving=np.asarray(feature['receiver_yx'])
            rr=recv[yy,xx]
            if len(branch_points)!=feature['cells'] or np.any(rr<0) or labels[tuple(outlet)]!=feature['label']:
                raise ValueError('Source feature identity mismatch')
            outside=labels.ravel()[rr]!=feature['label']
            if outside.sum()!=1 or not np.array_equal(branch_points[outside][0],outlet):raise ValueError('Source feature has another cut')
            stem=[];seen=set()
            while True:
                points=np.vstack((branch_points,np.asarray(stem).reshape(-1,2))).astype(int)
                all_points=np.vstack((points,receiving))
                # The full branch and downstream source course retain four
                # source samples of context for derivative/held-frame support.
                if np.any(all_points<4) or np.any(all_points>=np.array(z.shape)-4):break
                if branch_replacement and not observed_contexts:
                    low=all_points.min(axis=0)-context_collar_cells;high=all_points.max(axis=0)+context_collar_cells+1
                    if np.any(low<0) or np.any(high>np.array(z.shape)) or not bank['author_eligible' if observed_contexts else 'eligible'][low[0]:high[0],low[1]:high[1]].all():break
                if 'nonterrain_surface_mask' in bank:
                    terrain=bank['terrain_derivative_support']
                    if not terrain[all_points[:,0],all_points[:,1]].all():break
                candidates=[];parents=[]
                for unit,known in ([] if branch_replacement and parent_cache is not None else zip(units,unit_nodes)):
                    pbank=banks[unit['bank_index']];source=known['source_indices'];pr=pbank['receivers'].ravel()
                    degree=np.bincount(pr[source],minlength=pbank['height_m'].size)
                    if branch_replacement:
                        # Reuse the largest-two-arm confluence criterion, with
                        # explicit removal of one COMPLETE upstream arm. Raw
                        # GIS heights stay intact; routing heights order nodes.
                        active=set(map(int,source));mass={i:1 for i in active};arms={i:[] for i in active}
                        heights=pbank['routing_height_m'].ravel()
                        for src in sorted(active,key=lambda i:(-heights[i],i)):
                            dest=int(pr[src])
                            if dest in active:mass[dest]+=mass[src];arms[dest].append(src)
                        junctions_ranked=[i for i in active if len(arms[i])>=2]
                        if not junctions_ranked:continue
                        anchor=max(junctions_ranked,key=lambda i:(sorted((mass[a] for a in arms[i]),reverse=True)[1],-i))
                        where={int(i):q for i,q in zip(source,known['coordinates_yx'])};pw=pbank['height_m'].shape[1]
                        for arm in sorted(arms[anchor],key=lambda i:(-mass[i],i)):
                            removed=set();stack=[arm]
                            while stack:
                                node=stack.pop();removed.add(node);ny,nx=divmod(node,pw)
                                for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
                                    cy,cx=ny+dy,nx+dx
                                    if 0<=cy<pbank['height_m'].shape[0] and 0<=cx<pw:
                                        child=cy*pw+cx
                                        if child in active and int(pr[child])==node:stack.append(child)
                            removed_coords={tuple(where[i]) for i in removed}
                            if any(tuple(j['receiver']) in removed_coords for j in junctions):continue
                            parent=dict(unit);parent.update(attachment_yx_global=where[anchor].tolist(),attachment_source_index=int(anchor),attachment_height_m=float(pbank['height_m'].ravel()[anchor]+unit['datum_shift_m']),replacement_source_indices=sorted(removed),replacement_coordinates=removed_coords)
                            parents.append(parent)
                        continue
                    for src,q in zip(source,known['coordinates_yx']):
                        if degree[src]<2:continue
                        if all(tuple(q+d) in occupied for d in stencil if np.any(d)):continue
                        parent=dict(unit);parent['attachment_yx_global']=q.tolist();parent['attachment_source_index']=int(src)
                        parent['attachment_height_m']=float(pbank['height_m'].ravel()[src]+unit['datum_shift_m']);parents.append(parent)
                if branch_replacement:
                    if parent_cache is None:
                        for parent in parents:
                            remaining=occupied_grid.copy();coords=np.array(list(parent['replacement_coordinates']),int)-occupied_origin;remaining[coords[:,0],coords[:,1]]=False;parent['remaining_occupied_mask']=remaining
                        parent_cache=parents
                    else:parents=parent_cache
                if not units:parents=[None]
                for quarter,rotation in enumerate(rotations):
                    for parent in parents:
                        if parent is not None and (bank['id'],int(feature['label']),parent['reference_id'],int(parent['attachment_source_index']),quarter) in used_connections:continue
                        evaluated+=1
                        target=np.asarray(parent['attachment_yx_global']) if parent is not None else np.array([0,0])
                        shift=target-receiving@rotation.T;moved=points@rotation.T+shift
                        removable=parent.get('replacement_coordinates',set()) if parent is not None else set()
                        if branch_replacement and parent is not None:
                            local=moved-occupied_origin;inside=np.all(local>=0,axis=1)&np.all(local<np.array(occupied_grid.shape),axis=1);loc=local[inside]
                            conflict=parent['remaining_occupied_mask'][loc[:,0],loc[:,1]].any()
                        else:conflict=any(tuple(q) in occupied for q in moved)
                        if reserve_observed_receiving and parent is not None:
                            # ALL subclasses require7-15 varied fine GIS/image
                            # comparisons before/after shaping and no copies.
                            # This is a proposed downstream context, NOT a fixed
                            # authored river. Its3x3 stencil is technical support,
                            # not a claim of physical valley/bank width.
                            receiving_conflict=bool(receiving_reserved.intersection(removable)) or any(tuple(q) in receiving_reserved for q in moved)
                            if receiving_conflict:receiving_rejections+=1;continue
                        if conflict:rejected+=1;continue
                        offset=(parent['attachment_height_m'] if parent is not None else root_height_m)-float(z[tuple(receiving)])
                        if parent is None:cost=0.
                        else:
                            pbank=banks[parent['bank_index']];pz=pbank['height_m'];pr=np.asarray(parent['rotation']);ps=np.asarray(parent['shift_yx'])
                            target_stencil=target+stencil;pi=(target_stencil-ps)@pr;ci=(target_stencil-shift)@rotation
                            if np.any(pi<0) or np.any(pi>=np.array(pz.shape)) or np.any(ci<0) or np.any(ci>=np.array(z.shape)):continue
                            a=pz[pi[:,0],pi[:,1]]+parent['datum_shift_m'];b=z[ci[:,0],ci[:,1]]+offset
                            cost=float(np.mean((a-b)**2))
                            if junction_metric=='contact_profile':
                                # Compare every actual shared cardinal contact,
                                # using both source one-sided differences. The
                                # residual is the joined-gradient objective at
                                # the datum-aligned source seed, in metres.
                                child=np.zeros(z.shape,bool);child[points[:,0],points[:,1]]=True;residuals=[]
                                for prior,known in zip(units,unit_nodes):
                                    pz=banks[prior['bank_index']]['height_m'];pr=np.asarray(prior['rotation']);pq=known['coordinates_yx'];psi=known['source_indices'];py,px=np.divmod(psi,pz.shape[1])
                                    if removable:
                                        keep=np.array([tuple(q) not in removable for q in pq]);pq=pq[keep];psi=psi[keep];py,px=np.divmod(psi,pz.shape[1])
                                    for delta in ((-1,0),(0,-1),(0,1),(1,0)):
                                        cp=(pq+delta-shift)@rotation;cy,cx=cp[:,0],cp[:,1]
                                        inside=(cy>=1)&(cx>=1)&(cy<z.shape[0]-1)&(cx<z.shape[1]-1);take=np.flatnonzero(inside)
                                        take=take[child[cy[take],cx[take]]]
                                        if not len(take):continue
                                        qdy,qdx=np.asarray(delta)@rotation;pdy,pdx=np.asarray(delta)@pr
                                        child_p=z[cy[take],cx[take]]+offset;child_q=z[cy[take]-qdy,cx[take]-qdx]+offset
                                        parent_q=pz[py[take],px[take]]+prior['datum_shift_m'];parent_p=pz[py[take]+pdy,px[take]+pdx]+prior['datum_shift_m']
                                        residuals.extend((.5*(parent_p+parent_q-child_p-child_q)).tolist())
                                if residuals:cost=float(np.mean(np.square(residuals)))

                        candidates.append((cost,quarter,-1 if parent is None else parent['unit_id'],rotation,shift,moved,offset,target,-1 if parent is None else parent['attachment_source_index'],parent))
                if candidates:
                    chosen=min(candidates,key=lambda c:c[:3]);break
                current=int(receiving[0]*z.shape[1]+receiving[1]);next_node=int(recv.ravel()[current])
                if current in seen or next_node<0:break
                seen.add(current);stem.append(receiving.copy());receiving=np.array(divmod(next_node,z.shape[1]));outlet=stem[-1]
            if chosen is not None:break
        if chosen is None:raise ValueError('No complete nonoverlapping branch graft for '+bank['id'])
        cost,quarter,parent_id,rotation,shift,moved,offset,target,parent_source_index,parent=chosen;uid=len(units)+1
        if branch_replacement and parent is not None:
            removed=parent['replacement_source_indices'];removed_coords=parent['replacement_coordinates'];known=unit_nodes[parent_id-1]
            keep=~np.isin(known['source_indices'],removed);known['source_indices']=known['source_indices'][keep];known['coordinates_yx']=known['coordinates_yx'][keep]
            for q in removed_coords:del occupied[q]
            replacement_history.append(dict(parent_unit=parent_id,new_unit=uid,receiving_source_index=parent_source_index,removed_source_indices=removed,removed_cells=len(removed)))
        source_indices=points[:,0]*z.shape[1]+points[:,1];outlet_global=outlet@rotation.T+shift
        record=dict(unit_id=uid,bank_index=bi,reference_id=bank['id'],source_label=int(feature['label']),
            source_cells=len(points),complete_branch_cells=int(feature['cells']),receiving_stem_indices=[int(p[0]*z.shape[1]+p[1]) for p in stem],source_area_km2=float(feature['area_km2']),quarter_turn=quarter,rotation=rotation.tolist(),shift_yx=shift.tolist(),
            datum_shift_m=offset,parent_unit=parent_id,parent_source_index=parent_source_index,outlet_yx_global=outlet_global.tolist(),receiving_yx_global=target.tolist(),
            outlet_height_m=float(z[tuple(outlet)]+offset),junction_stencil_mean_square_m2=cost)
        if junction_metric!='point_stencil':record['junction_metric']=junction_metric;record['junction_contact_mean_square_m2']=record.pop('junction_stencil_mean_square_m2')
        if reserve_observed_receiving and parent is None:
            observed=bank['author_eligible']&~bank['nonterrain_surface_mask']
            safe=ndimage.binary_erosion(observed,np.ones((3,3),bool))
            current=int(receiving[0]*z.shape[1]+receiving[1]);trail=[];seen_receiving=set()
            stop='SOURCE_TERMINAL'
            while current>=0:
                if current in seen_receiving:raise ValueError('Receiving-source cycle')
                seen_receiving.add(current);ny,nx=divmod(current,z.shape[1])
                if not safe[ny,nx]:stop='FIRST_UNAVAILABLE_DERIVATIVE_STENCIL';break
                trail.append([ny,nx]);current=int(recv.ravel()[current])
            if len(trail)<2:raise ValueError('Root has no observed receiving continuation')
            native_course=np.array(trail,int);course=native_course@rotation.T+shift
            receiving_reserved={tuple(q+d) for q in course for d in stencil}
            receiving_context=dict(unit_id=uid,reference_id=bank['id'],source_yx=native_course.tolist(),coordinates_yx=course.tolist(),technical_stencil_radius_cells=1,stop_reason=stop,first_unavailable_source_index=current if stop.startswith('FIRST') else None,authored_route=False,complete_receiving_banks_qualified=False)
        for q in moved:occupied[tuple(q)]=uid
        units.append(record);unit_nodes.append(dict(unit_id=uid,source_indices=source_indices,coordinates_yx=moved))
        junctions.append(dict(unit_id=uid,parent_unit=parent_id,source=outlet_global.tolist(),receiver=target.tolist()))
        if observer:observer(dict(completed_units=len(units),units=units.copy(),evaluated_layouts=evaluated,rejected_overlaps=rejected))
    points=np.concatenate([u['coordinates_yx'] for u in unit_nodes]);source_ids=np.concatenate([u['source_indices'] for u in unit_nodes])
    node_units=np.concatenate([np.full(len(u['source_indices']),u['unit_id'],np.int16) for u in unit_nodes])
    points=np.vstack((points,[0,0]));terminal=len(points)-1;index={tuple(p):i for i,p in enumerate(points)}
    receivers=np.full(len(points),-1,np.int64);start=0
    for unit,nodes in zip(units,unit_nodes):
        bank=banks[unit['bank_index']];r=np.asarray(unit['rotation']);shift=np.asarray(unit['shift_yx']);sw=bank['height_m'].shape[1]
        for local,src in enumerate(nodes['source_indices']):
            destination=int(bank['receivers'].ravel()[src]);dy,dx=divmod(destination,sw);q=np.array([dy,dx])@r.T+shift
            if tuple(q) not in index:raise ValueError('Lost source branch node or receiving cut')
            receivers[start+local]=index[tuple(q)]
        start+=len(nodes['source_indices'])
    ends=np.arange(len(points));linked=receivers>=0;ends[linked]=receivers[linked]
    for _ in range(len(points).bit_length()+1):ends=ends[ends]
    if len(index)!=len(points) or not np.all(ends==terminal):raise ValueError('Compound branch coverage/connectivity')
    extra=dict(branch_replacement_history=replacement_history,source_units_are_recomposed=True,context_collar_cells=context_collar_cells) if branch_replacement else {}
    if reserve_observed_receiving:extra.update(receiving_context=receiving_context,receiving_overlap_candidates_rejected=receiving_rejections)
    if prior_compositions is not None:extra['prior_arrangements_checked']=len(prior_compositions);extra['root_and_attachment_identities_not_repeated']=True
    return dict(coordinates_yx=points,receivers=receivers,source_indices=np.r_[source_ids,-1],unit_ids=np.r_[node_units,0]),dict(
        status='CONNECTED_BRANCH_SEED_NOT_TERRAIN_ADMISSION',**extra,units=units,junctions=junctions,terminal_index=terminal,
        source_nodes=terminal,step_m=steps[0],feature_key=feature_key,seed=int(SS.feature_seed(SEED,'earth-branch-composition',feature_key)),
        seed_schema=SS.SEED_SCHEMA,evaluated_layouts=evaluated,rejected_overlaps=rejected,
        selection=('Largest compatible complete source tree; shortest feasible original-source receiving course; minimum mean-square source-gradient residual across all shared cardinal contacts, with receiving-stencil fallback for diagonal-only contacts; deterministic ties.' if junction_metric=='contact_profile' else 'Largest compatible complete source tree; shortest feasible original-source receiving course; minimum 3x3 receiving-context squared height mismatch; deterministic ties.'),
        limitations=['Source D8 trees are not surveyed/perennial channels.','Constituent seed resemblance is expected; fitted no-copy and repetition checks remain mandatory.',
                    'No actual target geography, height fit, source naturalness or morphological acceptance.'])




def prepare_earth_target_neighbourhoods(base_m, allowed, banks, east_step_m,
                                      north_step_m, primary_centres_yx, feature_key):
    """Physical whole-neighbourhood gradients on actual target ownership.

    ALL terrain families need 7-15 qualified varied GIS/image examples before
    and after shaping. Whole landscape cores outrank overlap context. Narrow
    boundary contexts are explicitly censored, never called complete landforms.
    Repeated donor use remains disclosed input evidence; scalar fitting and
    actual no-copy/repetition/fidelity review must precede terrain admission.
    """
    base=np.asarray(base_m);free=np.asarray(allowed);dx=np.asarray(east_step_m,float)
    if base.shape!=free.shape or free.dtype.kind!='b' or not free.any():raise ValueError('Target ownership')
    h,w=base.shape;dy=float(north_step_m)
    if dx.shape!=(h,) or not np.isfinite(dx).all() or np.any(dx<=0) or dy<=0:raise ValueError('Physical target spacing')
    if not 7<=len(banks)<=15 or len({b['id'] for b in banks})!=len(banks):raise ValueError('7-15 source bank required')
    centres=np.asarray(primary_centres_yx,int)
    if centres.shape!=(len(banks),2):raise ValueError('One complete landscape core per reference required')
    if any(b['height_m'].shape!=banks[0]['height_m'].shape or b['step_m']!=banks[0]['step_m'] for b in banks):raise ValueError('Common sampled bank support required')
    sh,sw=banks[0]['height_m'].shape;step=float(banks[0]['step_m'])
    core_m=1800. # Previously qualified 3.6-km whole-context core; no new tuning.
    support_m=(min(sh,sw)-5)*step*.5
    ry=int(np.floor(support_m/dy));rx=int(np.floor(support_m/dx.max()))
    if min(ry,rx)<2:raise ValueError('Insufficient source derivative support')
    core_owner=np.zeros(base.shape,np.int16);coverage=np.zeros(base.shape,bool);records=[]
    def add(cy,cx,primary):
        cy,cx=int(cy),int(cx);uid=len(records)+1;y0,y1=cy-ry,cy+ry+1;x0,x1=cx-rx,cx+rx+1
        if y0<2 or x0<2 or y1>h-2 or x1>w-2:raise ValueError('Source/context support leaves acquired target')
        if primary:
            ys=np.arange(y0,y1)[:,None];xs=np.arange(x0,x1)[None,:]
            core=(abs((ys-cy)*dy)<=core_m)&(abs((xs-cx)*dx[y0:y1,None])<=core_m)
            if not free[y0:y1,x0:x1][core].all() or np.any(core_owner[y0:y1,x0:x1][core]):raise ValueError('Truncated or overlapping primary core')
            core_owner[y0:y1,x0:x1][core]=uid
        coverage[y0:y1,x0:x1]|=free[y0:y1,x0:x1]
        records.append(dict(unit_id=uid,centre_yx=[cy,cx],bbox_yxyx=[y0,y1,x0,x1],complete_core=bool(primary)))
    for cy,cx in centres:add(cy,cx,True)
    while np.any(free&~coverage):
        # Existing complete window footprint; maximize newly supported samples,
        # not inscribed distance. Fixed terrain may supply sampling context but
        # never becomes editable. Integral counts are exact, no parameter sweep.
        missing=free&~coverage
        integral=np.pad(missing.astype(np.int64),((1,0),(1,0))).cumsum(0).cumsum(1)
        kh,kw=2*ry+1,2*rx+1
        counts=integral[kh:,kw:]-integral[:-kh,kw:]-integral[kh:,:-kw]+integral[:-kh,:-kw]
        counts[:2]=0;counts[-2:]=0;counts[:,:2]=0;counts[:,-2:]=0
        a,b=np.unravel_index(np.argmax(counts),counts.shape)
        if counts[a,b]<=0:raise ValueError('No acquired source window covers remaining target')
        add(a+ry,b+rx,False)
    owner=np.zeros(base.shape,np.int16);best=np.full(base.shape,np.inf);texture=np.zeros(base.shape)
    differences=np.zeros((4,h,w));uses=np.zeros(len(banks),int);used={}
    turns=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    rng=SS.rng(SEED,'earth-whole-target-placement',feature_key)
    for i,record in enumerate(records):
        y0,y1,x0,x1=record['bbox_yxyx'];cy,cx=record['centre_yx'];uid=i+1
        # Primary banks each occur once; remaining contexts balance source use.
        choices=[i] if record['complete_core'] else sorted(range(len(banks)),key=lambda j:(uses[j],j))
        candidates=[]
        for bi in choices:
            z=np.asarray(banks[bi]['height_m'],float);sg=np.array([np.mean(np.diff(z,axis=1))/step,-np.mean(np.diff(z,axis=0))/step])
            local=base[y0:y1,x0:x1].astype(float);tg=np.array([np.mean(np.diff(local,axis=1)/dx[y0:y1,None]),-np.mean(np.diff(local,axis=0))/dy])
            for quarter,r in enumerate(turns):
                candidates.append((uses[bi],used.get((bi,quarter),0),float(np.sum((r.T@sg-tg)**2)),float(rng.random()),bi,quarter))
        if not candidates:raise ValueError('No distinct donor orientation remains')
        _,_,cost,_,bi,quarter=min(candidates);used[(bi,quarter)]=used.get((bi,quarter),0)+1;bank=banks[bi];z=np.asarray(bank['height_m'],float);r=turns[quarter]
        rows=np.arange(y0-2,y1+2);cols=np.arange(x0-2,x1+2)
        xy=np.stack((np.broadcast_to(cols-cx,(len(rows),len(cols)))*dx[rows,None],np.broadcast_to(-(rows-cy)[:,None]*dy,(len(rows),len(cols)))),axis=-1)
        mapped=xy@r.T+np.array([(sw-1)*step*.5,-(sh-1)*step*.5])
        sampled,sampling=sample_earth_cell_means(z,step,np.ones(z.shape,bool),xy,mapped)
        if sampled.shape!=(y1-y0+2,x1-x0+2):raise ValueError('Sampling/collar registration')
        sl=np.s_[y0:y1,x0:x1];ys=np.arange(y0,y1)[:,None];xs=np.arange(x0,x1)[None,:]
        distance=((ys-cy)*dy)**2+((xs-cx)*dx[y0:y1,None])**2
        take=free[sl]&((core_owner[sl]==uid)|((core_owner[sl]==0)&(distance<best[sl])))
        owner[sl][take]=uid;best[sl][take]=distance[take];texture[sl][take]=(sampled[1:-1,1:-1]-np.mean(z))[take]
        grad=(sampled[1:-1,2:]-sampled[1:-1,1:-1],sampled[1:-1,1:-1]-sampled[1:-1,:-2],sampled[2:,1:-1]-sampled[1:-1,1:-1],sampled[1:-1,1:-1]-sampled[:-2,1:-1])
        for k,values in enumerate(grad):differences[k][sl][take]=values[take]
        uses[bi]+=int(take.sum());record.update(bank_index=bi,reference_id=bank['id'],quarter_turn=quarter,sampling=sampling,physical_slope_mismatch=cost)
    if np.any(free&(owner==0)) or np.any(owner[~free]):raise ValueError('Missing or excessive source ownership')
    if not np.array_equal(owner[core_owner>0],core_owner[core_owner>0]):raise ValueError('Primary core stolen')
    gx=np.diff(base.astype(float),axis=1);gy=np.diff(base.astype(float),axis=0)
    ex=free[:,:-1]&free[:,1:];ey=free[:-1]&free[1:]
    gx[ex]+=(.5*(differences[0,:,:-1]+differences[1,:,1:]))[ex]
    gy[ey]+=(.5*(differences[2,:-1]+differences[3,1:]))[ey]
    return dict(context_owner=owner,core_owner=core_owner,source_texture_m=texture,east_difference_m=gx,south_difference_m=gy),dict(
        status='ACTUAL_TARGET_SOURCE_CONTEXT_NOT_TERRAIN',placements=records,allowed_cells=int(free.sum()),
        core_cells=int((core_owner>0).sum()),primary_cores=len(banks),unsupported_cells=0,
        per_reference_placements={b['id']:sum(p['bank_index']==i for p in records) for i,b in enumerate(banks)},
        source_orientation_uses=[dict(reference_id=banks[bi]['id'],quarter_turn=q,uses=n) for (bi,q),n in sorted(used.items())],
        repetition_gate='UNRESOLVED: actual integrated/fitted fields and overlap lineage required before candidate',
        limitations=['Secondary narrow/boundary contexts are not complete core landscapes.',
        'Distinct rotations do not establish absence of recognizable repetitions.',
        'Raw per-donor texture has datum jumps: use the integrated scalar, never this texture, to derive drainage.',
        'Actual fitted fidelity, fixed ports, seams and no-copy gates remain mandatory.'])

def prepare_earth_neighbourhood_field(banks, placements, shape):
    """Assign complete connected core landscapes before their overlap collars.

    ALL terrain families start/finish with 7-15 varied qualified fine GIS/image
    references. This source method preserves valleys AND intervening ridges and
    interfluves. It is not target, drainage, no-copy or fidelity admission.
    Source-edge-censored valleys remain labelled; no cropped watershed is
    promoted to a complete one. Transform is a rigid quarter turn + translation,
    not scaling/warping. Actual target metric registration remains a later gate.
    """
    if not 7<=len(banks)<=15 or len({b['id'] for b in banks})!=len(banks):
        raise ValueError('Distinct 7-15 source examples required')
    if {p['bank_index'] for p in placements}!=set(range(len(banks))):
        raise ValueError('Missing neighbourhood reference')
    if len({float(b['step_m']) for b in banks})!=1:raise ValueError('Unequal source spacing')
    h,w=map(int,shape);yy,xx=np.indices((h,w));target=np.stack((yy,xx),axis=-1)
    owner=np.zeros((h,w),np.int16);core_owner=owner.copy();best=np.full((h,w),np.inf)
    sy_out=np.full((h,w),-1,np.int32);sx_out=sy_out.copy();seed=np.full((h,w),np.nan)
    differences=np.zeros((4,h,w));records=[];mapped=[]
    rotations=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    # Reserve every protected context before assigning ANY overlapping source.
    for uid,p in enumerate(placements,1):
        b=banks[p['bank_index']];z=np.asarray(b['height_m'],float);core=np.asarray(b['core'])
        if z.ndim!=2 or core.shape!=z.shape or core.dtype.kind!='b' or not np.isfinite(z).all():
            raise ValueError('Neighbourhood source registration')
        if ndimage.label(core)[1]!=1 or core[[0,-1],:].any() or core[:,[0,-1]].any():
            raise ValueError('Core must be connected with acquired derivative support')
        r=rotations[p['quarter_turn']];shift=np.asarray(p['shift_yx'],int)
        coords=np.column_stack(np.nonzero(core))@r.T+shift
        if np.any(coords<0) or np.any(coords>=np.array([h,w])):raise ValueError('Truncated protected landscape')
        if np.any(core_owner[coords[:,0],coords[:,1]]):raise ValueError('Overlapping protected landscapes')
        core_owner[coords[:,0],coords[:,1]]=uid
        local=(target-shift)@r;sy,sx=local[...,0],local[...,1]
        support=(sy>=1)&(sx>=1)&(sy<z.shape[0]-1)&(sx<z.shape[1]-1)
        footprint=np.zeros((h,w),bool);footprint[coords[:,0],coords[:,1]]=True
        mapped.append((uid,p,z,r,sy,sx,support,footprint))
    for uid,p,z,r,sy,sx,support,footprint in mapped:
        distance=ndimage.distance_transform_edt(~footprint)
        take=support&((core_owner==uid)|((core_owner==0)&(distance<best)))
        owner[take]=uid;best[take]=distance[take];sy_out[take]=sy[take];sx_out[take]=sx[take]
        seed[take]=z[sy[take],sx[take]]-float(z.mean())+100.
        for axis,delta in enumerate(((0,1),(0,-1),(1,0),(-1,0))):
            dy,dx=np.asarray(delta)@r
            values=z[sy[take]+dy,sx[take]+dx]-z[sy[take],sx[take]]
            differences[axis][take]=values if axis in (0,2) else -values
        records.append(dict(unit_id=uid,reference_id=banks[p['bank_index']]['id'],**p,
            core_cells=int(footprint.sum()),source_shape=list(z.shape),
            map_singular_values=[1.,1.],source_footprint_axis_m=float(banks[p['bank_index']]['step_m'])))
    if not np.array_equal(owner[core_owner>0],core_owner[core_owner>0]):raise ValueError('Core ownership lost')
    valid=owner>0
    if ndimage.label(valid)[1]!=1:raise ValueError('Disconnected neighbourhood composition')
    gx=.5*(differences[0,:,:-1]+differences[1,:,1:]);gy=.5*(differences[2,:-1]+differences[3,1:])
    return dict(seed=seed,valid=valid,owner=owner,core_owner=core_owner,source_y=sy_out,source_x=sx_out,
        east_difference_m=gx,south_difference_m=gy),dict(
        status='WHOLE_NEIGHBOURHOOD_INPUT_NOT_TERRAIN',units=records,
        source_core_cells=int((core_owner>0).sum()),valid_cells=int(valid.sum()),
        spacing_m=float(banks[0]['step_m']),ownership='All connected cores protected; nearest core only in unreserved acquired collars',
        limitations=['Rigid GIS constituents are seeds, not no-copy-qualified final terrain.',
        'Source crops have censored boundary valleys, not claimed complete catchments.',
        'Actual target placement, constrained drainage and source-comparison gates remain required.'])


def sample_connected_earth_guidance(banks, composition, source_field, target_xy_m,
                                    compound_yx, *, observer=None):
    """Register accepted source organization through existing exact cell means.

    ALL terrain types/subclasses require7-15 qualified fine GIS/image examples,
    retained valleys/ridges, physical drainage and final recognizable-copy
    comparisons. These means are observations, not a continuous terrain bed.
    No Earth gaps are reconstructed; source contacts are not authored features.
    """
    units=composition['units'];target=np.asarray(target_xy_m,float);local=np.asarray(compound_yx,float)
    if not 6<=len(units)<=12 or len({u['reference_id'] for u in units})!=len(units):raise ValueError('Varied connected bank required')
    if target.shape!=local.shape or target.ndim!=3 or target.shape[2]!=2 or min(target.shape[:2])<5:raise ValueError('Complete target coordinate collar required')
    if not np.isfinite(target).all() or not np.isfinite(local).all():raise ValueError('Nonfinite target map')
    banks={b['id']:b for b in banks};origin=np.asarray(source_field['origin_yx']);oldowner=np.asarray(source_field['owner'])
    index=np.rint(local[1:-1,1:-1]-origin).astype(np.int64);iy,ix=index[...,0],index[...,1];inside=(iy>=0)&(ix>=0)&(iy<oldowner.shape[0])&(ix<oldowner.shape[1])
    preferred=np.zeros(iy.shape,np.int16);preferred[inside]=oldowner[iy[inside],ix[inside]];domain=preferred>0
    h,w=domain.shape;owner=np.zeros((h,w),np.int16);seed=np.full((h,w),np.nan);differences=np.zeros((4,h,w));best=np.full((h,w),np.inf);records=[]
    # Existing accepted ownership is preferred. Only unavailable derivative
    # support may use another already-approved observed donor at that point.
    for u in units:
        b=banks[u['reference_id']];z=np.asarray(b['height_m']);known=np.asarray(b['eligible'])&~np.asarray(b['nonterrain_surface_mask']);step=float(b['step_m'])
        native=(local-np.asarray(u['shift_yx']))@np.asarray(u['rotation']);mapped=native[...,::-1]*np.array([step,-step])
        sampled,report=sample_earth_cell_means(z,step,known,target,mapped,allow_unobserved=True,structured_rows=True)
        # Sampling consumes one collar; derivatives consume the second.
        sy,sx=np.rint(native[2:-2,2:-2]).astype(np.int64).transpose(2,0,1)
        available=np.isfinite(sampled);safe=ndimage.binary_erosion(available,ndimage.generate_binary_structure(2,1))[1:-1,1:-1]
        removed=np.zeros(z.shape,bool)
        for event in composition['branch_replacement_history']:
            if event['parent_unit']==u['unit_id']:removed.ravel()[event['removed_source_indices']]=True
        in_source=(sy>=0)&(sx>=0)&(sy<z.shape[0])&(sx<z.shape[1]);not_removed=np.zeros(sy.shape,bool);not_removed[in_source]=~removed[sy[in_source],sx[in_source]];safe&=not_removed
        pref=preferred[1:-1,1:-1];wanted=domain[1:-1,1:-1]
        # Distance uses the same accepted footprint, never the coarse target
        # receiver graph or a random distortion of the observed landscape.
        distance=ndimage.distance_transform_edt(oldowner!=u['unit_id']);ii,jj=iy[1:-1,1:-1],ix[1:-1,1:-1];score=np.full(pref.shape,np.inf);ok=inside[1:-1,1:-1];score[ok]=distance[ii[ok],jj[ok]];score[pref==u['unit_id']]=-1.
        take=wanted&safe&(score<best[1:-1,1:-1]);own=owner[1:-1,1:-1];own[take]=u['unit_id'];best[1:-1,1:-1][take]=score[take]
        middle=sampled[1:-1,1:-1];seed[1:-1,1:-1][take]=middle[take]+u['datum_shift_m']
        for k,values in enumerate((sampled[1:-1,2:]-middle,middle-sampled[1:-1,:-2],sampled[2:,1:-1]-middle,middle-sampled[:-2,1:-1])):differences[k,1:-1,1:-1][take]=values[take]
        record=dict(unit_id=u['unit_id'],reference_id=u['reference_id'],sampling=report,supported_derivative_cells=int(safe.sum()))
        if observer:observer(record,sampled)
        records.append(record)
    # Return the coordinate interior after both required numerical collars.
    owner=owner[1:-1,1:-1];seed=seed[1:-1,1:-1];valid=owner>0;differences=differences[:,1:-1,1:-1];domain=domain[1:-1,1:-1];preferred=preferred[1:-1,1:-1]
    gx=.5*(differences[0,:,:-1]+differences[1,:,1:]);gy=.5*(differences[2,:-1]+differences[3,1:]);gx[~(valid[:,:-1]&valid[:,1:])]=np.nan;gy[~(valid[:-1]&valid[1:])]=np.nan
    return dict(seed=seed,valid=valid,required=domain,owner=owner,preferred_owner=preferred,east_difference_m=gx,south_difference_m=gy),dict(status='REGISTERED_CONNECTED_GUIDANCE_NOT_TERRAIN',shape=list(valid.shape),known_cells=int(valid.sum()),unsupported_cells=int((domain&~valid).sum()),ownership_adjusted_cells=int((valid&(owner!=preferred)).sum()),references=records,limitations=['Cell means are unfitted source guidance with datum offsets.','Continuous source graph remains geometric evidence, not forced target-cell D8 directions.','Natural contacts, receiving banks, final drainage, source fidelity and recognizable repetition remain checks.'])


def complete_connected_observations(guidance, samples, known, units):
    """Complete actual-target support using retained measured pairs only.

    ALL subclasses start/finish against7-15 varied qualified fine GIS/image
    examples. Unknown Earth values remain NaN. Missing slope observations get
    zero weight; they are not zero-slope constraints or source reconstruction.
    Cëaroi fitting must prove connectivity and all physical/fidelity gates.
    """
    a=np.asarray(samples,float);k=np.asarray(known);units=list(units)
    if a.shape!=k.shape or a.ndim!=3 or k.dtype.kind!='b' or len(units)!=len(a) or not 6<=len(units)<=12:raise ValueError('Observed source registration')
    if len({u['reference_id'] for u in units})!=len(units) or not np.isfinite(a[k]).all():raise ValueError('Reference identity/finite observations')
    out={key:np.array(value,copy=True) for key,value in guidance.items()};required=out['required'];owner=out['owner'];seed=out['seed']
    if required.shape!=a.shape[1:] or required.dtype.kind!='b':raise ValueError('Target observation domain')
    missing=required&~out['valid'];preference=out['preferred_owner']
    # Preserve all accepted sampled ownership. Newly supported centres prefer
    # the same accepted owner, then the existing deterministic bank order.
    for preferred in (True,False):
        for i,u in enumerate(units):
            take=missing&k[i]&((preference==u['unit_id']) if preferred else True)
            owner[take]=u['unit_id'];seed[take]=a[i][take]+u['datum_shift_m'];missing[take]=False
    if missing.any():raise ValueError('Unobserved target centre; no reconstruction permitted')
    out['valid']=required.copy();summary=[]
    for axis,key,weight_key in ((1,'east_difference_m','east_conductance'),(0,'south_difference_m','south_conductance')):
        left=(slice(None),slice(None,-1)) if axis==1 else (slice(None,-1),slice(None))
        right=(slice(None),slice(1,None)) if axis==1 else (slice(1,None),slice(None))
        wanted=required[left]&required[right];g=out[key];absent=wanted&~np.isfinite(g);count=np.zeros(g.shape,np.int16);total=np.zeros(g.shape)
        pairs=[v[left]&v[right] for v in k]
        # Use the same adjacent-donor mean as the existing sampler wherever
        # those donors have both measured endpoints. Fallback is an observed
        # complete pair from another already placed source, never a height mix.
        for i,u in enumerate(units):
            take=absent&pairs[i]&((owner[left]==u['unit_id'])|(owner[right]==u['unit_id']))
            total[take]+=(a[i][right]-a[i][left])[take];count[take]+=1
        for i,u in enumerate(units):
            take=absent&(count==0)&pairs[i];total[take]=(a[i][right]-a[i][left])[take];count[take]=1
        take=absent&(count>0);g[take]=total[take]/count[take];weight=(wanted&np.isfinite(g)).astype(float);out[weight_key]=weight
        summary.append(dict(axis=axis,new_measured_edges=int(take.sum()),unobserved_edges=int((wanted&(weight==0)).sum())))
    return out,dict(status='MEASURED_CONNECTED_OBSERVATIONS_NOT_TERRAIN',new_measured_centres=int((required&~np.asarray(guidance['valid'])).sum()),edges=summary,earth_values_reconstructed=0,terrain_attempts=0,limitations=['Zero-weight edges have no source slope observation; actual target inference requires the connected fitting graph.','Complete banks, physical drainage, morphological fidelity and regional novelty remain separate gates.'])

def prepare_earth_branch_field(banks, graph, composition, *, context_collar_cells=None, replacement_context=False, observed_contexts=False):
    """Source gradient ownership follows whole branch footprints, not squares.

    ALL terrain families require 7-15 fine GIS/image examples before/after.
    Nearest-footprint context only supplies known source gradients. No height
    averaging, synthetic texture, extrapolation, scale change or amplitude gain.
    """
    if type(observed_contexts) is not bool:raise ValueError('Explicit observed-context policy required')
    author_footprints=[np.asarray(b.get('eligible')) for b in banks] if observed_contexts else None
    banks=_earth_terrain_source_banks(banks)
    if observed_contexts:
        # ALL terrain subclasses require7-15 qualified GIS/image references,
        # connected detail and actual adaptation/repetition checks. A water
        # gap censors those observations, not the surrounding whole landscape.
        # Selected graph nodes still need complete known derivative support.
        if not 7<=len(banks)<=15:raise ValueError('Varied reference bank required')
        for b,a in zip(banks,author_footprints):
            if a.dtype.kind!='b' or a.shape!=np.asarray(b['height_m']).shape:raise ValueError('Author source footprint')
            if 'nonterrain_surface_mask' not in b:raise ValueError('Explicit known non-terrain mask required')
        banks=[dict(b,author_eligible=a) for b,a in zip(banks,author_footprints)]
    if type(replacement_context) is not bool:raise ValueError('Replacement context flag')
    if replacement_context and (not composition.get('source_units_are_recomposed') or (context_collar_cells is None and not observed_contexts) or any('eligible' not in b for b in banks)):raise ValueError('Replacement context requires approved masks and explicit substitution history')
    # ALL terrain subclasses require 7-15 fine GIS/image comparisons, natural
    # connections and no-copy checks. Deleted branch ownership must not return
    # through numerical context. New gradients remain original GIS guidance,
    # not a claim of completed adaptation or physical drainage.
    units=composition['units'];points=np.asarray(graph['coordinates_yx']);corners=[];bounds={}
    receiving_context=composition.get('receiving_context')
    def context_points(unit):
        coords=points[np.asarray(graph['unit_ids'])==unit['unit_id']]
        if receiving_context is not None and unit['unit_id']==receiving_context['unit_id']:
            coords=np.vstack((coords,np.asarray(receiving_context['coordinates_yx'],int)))
        return coords
    if context_collar_cells is not None and (type(context_collar_cells) is not int or context_collar_cells<1):raise ValueError('Source context collar')
    for unit in units:
        shape=banks[unit['bank_index']]['height_m'].shape;h,w=shape
        a,b,c,d=0,h,0,w
        if context_collar_cells is not None:
            coords=context_points(unit);source=(coords-np.asarray(unit['shift_yx']))@np.asarray(unit['rotation']);low=source.min(axis=0)-context_collar_cells;high=source.max(axis=0)+context_collar_cells+1;a,c=map(int,low);b,d=map(int,high)
            if observed_contexts:
                # The collar is requested read context, not a license to
                # discard observed valleys because a numerical rectangle
                # crosses a source exclusion. Graph nodes are checked below.
                a,c=max(0,a),max(0,c);b,d=min(h,b),min(w,d)
            elif min(a,c)<0 or b>h or d>w or not banks[unit['bank_index']]['eligible'][a:b,c:d].all():raise ValueError('Incomplete approved whole-landform context')
        bank=banks[unit['bank_index']]
        if 'nonterrain_surface_mask' in bank:
            coords=context_points(unit);native=(coords-np.asarray(unit['shift_yx']))@np.asarray(unit['rotation']);terrain=bank['terrain_derivative_support']
            if not terrain[native[:,0],native[:,1]].all():raise ValueError('Selected source branch consumes known non-terrain surface or its derivative support')
        bounds[unit['unit_id']]=(a,b,c,d)
        corner=np.array([[a+1,c+1],[a+1,d-2],[b-2,d-2],[b-2,c+1]])@np.asarray(unit['rotation']).T+unit['shift_yx'];corners.extend(corner)
    corners=np.asarray(corners);origin=corners.min(axis=0);shape=tuple(corners.max(axis=0)-origin+1)
    if (context_collar_cells is not None or observed_contexts) and int(np.prod(shape))>64_000_000:raise ValueError('Branch context frame exceeds approved capacity')
    yy,xx=np.indices(shape);target=np.stack((yy+origin[0],xx+origin[1]),axis=-1)
    owner=np.zeros(shape,np.int16);best=np.full(shape,np.inf);source_y=np.full(shape,-1,np.int32);source_x=source_y.copy()
    differences=np.zeros((4,*shape));seed=np.full(shape,np.nan)
    domain=np.zeros(shape,bool)
    if replacement_context:
        for unit in units:
            local=(target-np.asarray(unit['shift_yx']))@np.asarray(unit['rotation']);sy,sx=local[...,0],local[...,1];a,b,c,d=bounds[unit['unit_id']]
            domain|=(sy>=a+1)&(sx>=c+1)&(sy<b-1)&(sx<d-1)

    for unit in units:
        uid=unit['unit_id'];bank=banks[unit['bank_index']];z=bank['height_m'];rotation=np.asarray(unit['rotation']);shift=np.asarray(unit['shift_yx'])
        local=(target-shift)@rotation;sy=local[...,0];sx=local[...,1]
        a,b,c,d=bounds[uid];support=(sy>=a+1)&(sx>=c+1)&(sy<b-1)&(sx<d-1)
        if replacement_context:
            # The numerical output extent stays exact. Any provider may use
            # its AUTHOR-APPROVED surrounding data inside that extent; the old
            # 48-cell comparison collar is not a geographical ownership lock.
            eligible=np.asarray(bank['eligible'],bool);complete=ndimage.binary_erosion(eligible,structure=ndimage.generate_binary_structure(2,1))
            inside=(sy>=1)&(sx>=1)&(sy<z.shape[0]-1)&(sx<z.shape[1]-1);support=np.zeros(shape,bool);support[inside]=complete[sy[inside],sx[inside]]
            removed=np.zeros(z.shape,bool)
            for event in composition['branch_replacement_history']:
                if event['parent_unit']==uid:removed.ravel()[event['removed_source_indices']]=True
            support[inside]&=~removed[sy[inside],sx[inside]];support&=domain
        if 'nonterrain_surface_mask' in bank:
            terrain=bank['terrain_derivative_support'];where=np.nonzero(support);support[where]&=terrain[sy[where],sx[where]]
        footprint=np.zeros(shape,bool);coords=context_points(unit)-origin;footprint[coords[:,0],coords[:,1]]=True
        distance=ndimage.distance_transform_edt(~footprint);take=support&(distance<best)
        owner[take]=uid;best[take]=distance[take];source_y[take]=sy[take];source_x[take]=sx[take]
        seed[take]=z[sy[take],sx[take]]+unit['datum_shift_m']
        for axis,delta in enumerate(((0,1),(0,-1),(1,0),(-1,0))):
            dy,dx=np.asarray(delta)@rotation
            values=z[sy[take]+dy,sx[take]+dx]-z[sy[take],sx[take]]
            differences[axis][take]=values if axis in (0,2) else -values
    valid=owner>0
    if replacement_context and not observed_contexts and not np.array_equal(valid,domain):raise ValueError('Removed tributary leaves unsupported context; do not extrapolate or admit holes')
    gx=.5*(differences[0,:,:-1]+differences[1,:,1:]);gy=.5*(differences[2,:-1]+differences[3,1:])
    if observed_contexts:
        gx[~(valid[:,:-1]&valid[:,1:])]=np.nan;gy[~(valid[:-1]&valid[1:])]=np.nan
    local_points=points-origin;global_indices=local_points[:,0]*shape[1]+local_points[:,1];r=np.asarray(graph['receivers']);linked=r>=0
    edges=np.column_stack((global_indices[linked],global_indices[r[linked]]));terminal=int(global_indices[composition['terminal_index']])
    unit_cells=np.asarray(graph['unit_ids'])>0
    if not np.array_equal(owner.ravel()[global_indices[unit_cells]],np.asarray(graph['unit_ids'])[unit_cells]):raise ValueError('Branch context stole selected source nodes')
    root_edges=edges[edges[:,1]==terminal]
    if root_edges.shape!=(1,2):raise ValueError('Multiple compound root cuts')
    return dict(seed=seed,valid=valid,owner=owner,source_y=source_y,source_x=source_x,
        east_difference_m=gx,south_difference_m=gy,prescribed_edges=edges,
        terminal=np.array(terminal),receiving_pair=root_edges[0],origin_yx=origin),dict(
        status='BRANCH_SOURCE_GRADIENTS_NOT_TARGET_TERRAIN',shape=list(shape),valid_cells=int(valid.sum()),
        **(dict(observed_contexts=True,unsupported_context_cells=int((domain&~valid).sum()),context_complete=bool(np.array_equal(valid,domain)),unknown_source_cells_infilled=0) if observed_contexts else {}),
        complete_source_nodes=len(edges),context_rule=('nearest retained footprint inside approved source support, excluding removed tributary ownership; unchanged output extent' if replacement_context else 'nearest complete source footprint within verified source gradient support'),
        seam_rule='mean of the two adjacent source differences; exact within-source differences',
        spacing_m=composition['step_m'],deformation=False,amplitude_scale=1.,
        limitations=['Context ownership is a numerical join partition, not a geological boundary.','Unfitted seed has datum jumps; it is not a terrain output.'])


@_earth_njit(cache=False)
def _earth_required_floor(q,free,routes,base,required,cache,epochs,epoch):
    trail=[];current=q
    while free[current] and epochs[current]!=epoch:
        trail.append(current);current=routes[current]
    floor=cache[current] if free[current] else base[current]
    for j in range(len(trail)-1,-1,-1):
        current=trail[j];floor=required[current]+floor
        cache[current]=floor;epochs[current]=epoch
    return cache[q] if free[q] else base[q]


def _earth_target_branch_batch(anchors,base,free,receivers,owner,reserved,point_at,texture,w,h,
                               offsets,values,gradients,starts,counts,cuts,banks,features,
                               bank_use,feature_use,chosen,placements,unit_count,use_paths,routes,path_stamp,destination_offsets,free_direction,ports,guard_ports,upper,guard_height,larger_groups=False,minimum_group=0,maximum_group=2147483647,bank_quota=2147483647,source_drops=None,required=None,guard_source_shape=False,floor_cache=None,floor_epochs=None,reference_influence=None,gradient_contacts=False):
    # Pure numerical kernel: no terrain or class acceptance is inferred here.
    directions=((-1,0),(0,-1),(0,1),(1,0));opposite=(3,2,1,0)
    for anchor in anchors:
        if owner[anchor]>0 or reserved[anchor]:continue
        q=receivers[anchor]
        if not free_direction and (q<0 or not free[q]):continue
        ay=anchor//w;ax=anchor%w;dy=q//w-ay;dx=q%w-ax
        cached=np.zeros(8,np.bool_);tail_floor=np.full(8,np.nan);stamp=anchor+1
        best=-1;best_bank=1<<60;best_use=1<<60;best_size=-1;best_cost=np.inf
        best_q=-1;best_offset=0.;best_upper=np.inf
        for t in range(len(starts)):
            b=banks[t];f=features[t];size=counts[t]
            if reference_influence is not None and b!=reference_influence[anchor]:continue
            if size<minimum_group or size>=maximum_group or bank_use[b]+size>bank_quota:continue
            if not free_direction and (cuts[t,0]!=dy or cuts[t,1]!=dx):continue
            q=(ay+cuts[t,0])*w+ax+cuts[t,1]
            if ay+cuts[t,0]<0 or ax+cuts[t,1]<0 or ay+cuts[t,0]>=h or ax+cuts[t,1]>=w or not free[q]:continue
            offset=texture[q] if owner[q]>0 else 0.
            direction=(cuts[t,0]+1)*3+cuts[t,1]+1
            if direction>4:direction-=1
            bu=bank_use[b];fu=feature_use[f]
            if larger_groups:
                if bu>best_bank or (bu==best_bank and size<best_size) or (bu==best_bank and size==best_size and fu>best_use):continue
            elif bu>best_bank or (bu==best_bank and fu>best_use) or (bu==best_bank and fu==best_use and size<best_size):continue
            start=starts[t];ok=True
            for j in range(start,start+size):
                y=ay+offsets[j,0];x=ax+offsets[j,1]
                if y<1 or x<1 or y>=h-1 or x>=w-1:ok=False;break
                p=y*w+x
                # The target's existing receiving path cannot return to a
                # unit whose EVERY cell is above this receiving baseline.
                if not free[p] or owner[p]>0 or reserved[p]:ok=False;break
                if guard_ports and ports[p]!=ports[q]:ok=False;break
                if not use_paths and base[p]<=base[q]:ok=False;break
            if not ok:continue
            if guard_source_shape:
                bound=np.inf
                if guard_height:
                    for j in range(start,start+size):
                        p=(ay+offsets[j,0])*w+ax+offsets[j,1];bound=min(bound,upper[p]-(values[j] if guard_source_shape else 0.))
                    if not np.isfinite(tail_floor[direction]):
                        if guard_source_shape:
                            tail_floor[direction]=_earth_required_floor(q,free,routes,base,required,floor_cache,floor_epochs,unit_count)
                        else:
                            terminal=q
                            while free[terminal]:terminal=routes[terminal]
                            tail_floor[direction]=base[terminal]
                    if bound<=tail_floor[direction]:continue
                if use_paths:
                    if not cached[direction]:
                        current=q;steps=0
                        while current>=0:
                            if steps>len(routes):raise ValueError('Existing target routing cycle')
                            path_stamp[current,direction]=stamp;current=routes[current];steps+=1
                        cached[direction]=True
                    for j in range(start,start+size):
                        p=(ay+offsets[j,0])*w+ax+offsets[j,1]
                        if path_stamp[p,direction]==stamp:ok=False;break
                    if not ok:continue
            else:
                if use_paths:
                    if not cached[direction]:
                        current=q;steps=0
                        while current>=0:
                            if steps>len(routes):raise ValueError('Existing target routing cycle')
                            path_stamp[current,direction]=stamp;current=routes[current];steps+=1
                        cached[direction]=True
                    for j in range(start,start+size):
                        p=(ay+offsets[j,0])*w+ax+offsets[j,1]
                        if path_stamp[p,direction]==stamp:ok=False;break
                    if not ok:continue
                bound=np.inf
                if guard_height:
                    for j in range(start,start+size):
                        p=(ay+offsets[j,0])*w+ax+offsets[j,1];bound=min(bound,upper[p])
                    terminal=q
                    while free[terminal]:terminal=routes[terminal]
                    if bound<=base[terminal]:continue
            energy=0.;contacts=0
            for j in range(start,start+size):
                y=ay+offsets[j,0];x=ax+offsets[j,1];p=y*w+x
                for k in range(4):
                    sy,sx=directions[k];other=p+sy*w+sx
                    if owner[other]>0:
                        parent_point=point_at[other]
                        desired=.5*(gradients[j,k]-gradients[parent_point,opposite[k]])
                        if gradient_contacts:
                            # Compare both components in the same target axes.
                            # Central slopes remove each unit's arbitrary datum.
                            for axis,reverse in ((0,3),(1,2)):
                                a=.5*(gradients[j,axis]-gradients[j,reverse])
                                b=.5*(gradients[parent_point,axis]-gradients[parent_point,reverse])
                                energy+=(a-b)*(a-b)
                            contacts+=2
                        else:
                            residual=texture[other]-(values[j]+offset)-desired
                            energy+=residual*residual;contacts+=1
            cost=energy/contacts if contacts else 0.
            prefer=(bu<best_bank or size>best_size or fu<best_use or cost<best_cost) if larger_groups else (bu<best_bank or fu<best_use or size>best_size or cost<best_cost)
            if prefer:
                best=t;best_bank=bu;best_use=fu;best_size=size;best_cost=cost;best_q=q;best_offset=offset;best_upper=bound
        if best<0:continue
        q=best_q;offset=best_offset
        uid=unit_count+1;start=starts[best];size=counts[best]
        for j in range(start,start+size):
            p=(ay+offsets[j,0])*w+ax+offsets[j,1]
            owner[p]=uid;point_at[p]=j;texture[p]=values[j]+offset
            if guard_height:upper[p]=min(upper[p],best_upper+(values[j] if guard_source_shape else 0.))
            if guard_source_shape:required[p]=source_drops[j]
            if use_paths:routes[p]=(ay+destination_offsets[j,0])*w+ax+destination_offsets[j,1]
        if guard_height:
            downstream=q;carried_upper=best_upper
            while free[downstream]:
                upper[downstream]=min(upper[downstream],carried_upper)
                if guard_source_shape:carried_upper=upper[downstream]-required[downstream]
                downstream=routes[downstream]
        chosen[unit_count]=best;placements[unit_count,0]=anchor;placements[unit_count,1]=q
        placements[unit_count,2]=offset;placements[unit_count,3]=best_cost
        if owner[q]==0:reserved[q]=True
        bank_use[banks[best]]+=size;feature_use[features[best]]+=1;unit_count+=1
    return unit_count


def plan_earth_target_branches(base_m,allowed,baseline_receivers,banks,feature_key,*,seconds_limit=90.,observer=None,loop_check="baseline_bound",cut_correspondence="baseline_direction",preserve_fixed_ports=False,fixed_height_order=False,group_priority="legacy_reuse",preserve_source_relief=False,minimum_edge_drop_m=None,reference_influence=None,gradient_contacts=False):
    """Complete branch seeds at actual target cuts; no field or pilot admission.

    ALL terrain subclasses require 7-15 varied fine GIS/scientific imagery
    examples before/after, no exact copies and actual retained fine data. This
    planner never treats coarse D8 junctions as surveyed/prescribed rivers.
    Their cut direction and the immutable target domain bind correspondence;
    source branches and every source read stencil remain complete.
    """
    import time
    from numba import njit
    if type(gradient_contacts) is not bool:raise ValueError('Gradient contacts must be boolean')
    if type(preserve_source_relief) is not bool or (preserve_source_relief and not fixed_height_order):raise ValueError('Source relief needs fixed-height admission')
    if minimum_edge_drop_m is not None and not preserve_source_relief:raise ValueError('Required drops need source relief admission')
    if group_priority not in ('legacy_reuse','largest_complete','scale_passes'):raise ValueError('Unknown source group priority')
    if loop_check not in ('baseline_bound','exact_path'):raise ValueError('Unknown target loop check')
    if cut_correspondence not in ('baseline_direction','receiving_neighbour') or (cut_correspondence=='receiving_neighbour' and loop_check!='exact_path'):raise ValueError('Fine cut correspondence requires exact loop checking')
    base=np.asarray(base_m);free=np.asarray(allowed);recv=np.asarray(baseline_receivers)
    if base.ndim!=2 or free.shape!=base.shape or recv.shape!=base.shape or free.dtype.kind!='b':raise ValueError('Target branch registration')
    if not np.isfinite(base[free]).all() or not 7<=len(banks)<=15 or len({b['id'] for b in banks})!=len(banks):raise ValueError('Target branch/source contract')
    if not np.isfinite(seconds_limit) or seconds_limit<=0:raise ValueError('Finite placement deadline required')
    if reference_influence is not None:
        influence=np.asarray(reference_influence)
        if influence.shape!=base.shape or influence.dtype.kind not in 'iu' or np.any((influence[free]<0)|(influence[free]>=len(banks))):raise ValueError('Reference influence registration')
        influence=influence.ravel()
    else:influence=None
    h,w=base.shape;directions=np.array([[-1,0],[0,-1],[0,1],[1,0]])
    rotations=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    rng=SS.rng(SEED,'earth-target-branches',feature_key);templates=[];offsets=[];destination_offsets=[];values=[];gradients=[];starts=[];counts=[];cuts=[];bi_list=[];fi_list=[];source_drops=[];total=0;fi=0
    for bi in rng.permutation(len(banks)):
        bi=int(bi);b=banks[bi];z=b['height_m'];labels=b['labels'];r=b['receivers']
        if float(b['step_m'])!=75.:raise ValueError('Target proof uses accepted 75-m source samples')
        for f in sorted(b['features'],key=lambda a:(-a['cells'],a['label'])):
            yy,xx=np.nonzero(labels==f['label']);points=np.column_stack((yy,xx));outlet=np.array(f['outlet_yx']);receiving=np.array(f['receiver_yx'])
            if len(points)!=f['cells'] or np.any(points<1) or np.any(points>=np.array(z.shape)-1):raise ValueError('Incomplete source derivative support')
            external=labels.ravel()[r[yy,xx]]!=f['label']
            if external.sum()!=1 or not np.array_equal(points[external][0],outlet):raise ValueError('Source tree cut mismatch')
            for quarter,rot in enumerate(rotations):
                delta=(points-outlet)@rot.T;g=[]
                ry,rx=np.divmod(r[yy,xx],z.shape[1]);destination_offsets.append((np.column_stack((ry,rx))-outlet)@rot.T)
                for d in directions:
                    sy,sx=d@rot;g.append(z[yy+sy,xx+sx]-z[yy,xx])
                templates.append(dict(bank_index=bi,reference_id=b['id'],source_label=int(f['label']),feature_index=fi,quarter_turn=quarter,source_outlet_yx=outlet.tolist(),source_receiving_yx=receiving.tolist(),source_cells=len(points)))
                source_drops.append(z[yy,xx]-z[ry,rx])
                offsets.append(delta);values.append(z[yy,xx]-z[tuple(receiving)]);gradients.append(np.array(g).T);starts.append(total);counts.append(len(points));cuts.append((receiving-outlet)@rot.T);bi_list.append(bi);fi_list.append(fi);total+=len(points)
            fi+=1
    destination_offsets=np.concatenate(destination_offsets).astype(np.int32)
    offsets=np.concatenate(offsets).astype(np.int32);values=np.concatenate(values).astype(float);gradients=np.concatenate(gradients).astype(float)
    starts=np.array(starts,np.int64);counts=np.array(counts,np.int32);cuts=np.array(cuts,np.int32);bi_list=np.array(bi_list,np.int32);fi_list=np.array(fi_list,np.int32)
    ids=np.flatnonzero(free);linked=recv.ravel()[recv.ravel()>=0];degree=np.bincount(linked,minlength=base.size)
    distance=ndimage.distance_transform_edt(free).ravel();order=np.lexsort((ids,-distance[ids],-(degree[ids]>=2).astype(int)));anchors=ids[order]
    owner=np.zeros(base.size,np.int32);reserved=np.zeros(base.size,np.bool_);point_at=np.full(base.size,-1,np.int32);texture=np.zeros(base.size,float)
    cap=len(ids)//int(counts.min())+1;chosen=np.full(cap,-1,np.int32);placements=np.zeros((cap,4),float);bank_use=np.zeros(len(banks),np.int64);feature_use=np.zeros(fi,np.int64)
    routes=recv.ravel().copy();path_stamp=np.zeros((base.size,8),np.int32);use_paths=loop_check=="exact_path"
    if fixed_height_order and loop_check!='exact_path':raise ValueError('Fixed height order requires exact paths')
    upper=np.full(base.size,np.inf);source_drops=np.concatenate(source_drops).astype(float)
    if preserve_source_relief and np.any(source_drops<=0):raise ValueError('Non-descending original source branch')
    required=np.zeros(base.size);floor_cache=np.zeros(base.size);floor_epochs=np.full(base.size,-1,np.int64)
    if minimum_edge_drop_m is not None:
        supplied=np.asarray(minimum_edge_drop_m,dtype=float)
        if supplied.shape!=base.shape or not np.isfinite(supplied).all() or np.any(supplied<0):raise ValueError('Initial required drop registration')
        if np.any(supplied[free]!=0):raise ValueError('Initial source planner duties must originate on held interfaces')
        required=supplied.ravel().copy()
    if fixed_height_order:
        import cearoi_route_v3 as route
        valid=np.isfinite(base).ravel();topological,acyclic=njit(cache=False)(route.kahn_order.py_func)(recv.ravel(),valid)
        if not acyclic:raise ValueError('Baseline fixed graph cycle')
        upper,headroom,_,_=_earth_forest_bounds(base.ravel(),free.ravel(),recv.ravel(),topological,0.,required if preserve_source_relief else None)
        if headroom<=0:raise ValueError('Baseline fixed height order invalid')
    ports=np.arange(base.size,dtype=np.int64)
    if preserve_fixed_ports:
        ports[ids]=recv.ravel()[ids]
        if np.any(ports[ids]<0):raise ValueError('Editable terminal has no fixed receiving port')
        for _ in range(base.size.bit_length()+1):
            following=ports[ports]
            if np.array_equal(following,ports):break
            ports=following
        if np.any(free.ravel()[ports[ids]]):raise ValueError('Unresolved fixed receiving port')
    kernel=njit(cache=False)(_earth_target_branch_batch);started=time.perf_counter();count=0;cursor=0;pass_records=[]
    scales=[(0,2147483647)]
    if group_priority=='scale_passes':
        scales=[(2**k,2**(k+1)) for k in range(int(np.floor(np.log2(counts.max()))),int(np.floor(np.log2(counts.min())))-1,-1)]
    if influence is not None:scales.append((0,2147483647))
    quota=len(ids)//len(banks) if group_priority=='scale_passes' else 2147483647
    finished=True
    for lower_size,upper_size in scales:
        pass_anchors=anchors;pass_influence=influence
        if influence is not None and lower_size==0:
            coverage=np.zeros(base.shape,bool)
            for unit in range(count):
                t=templates[int(chosen[unit])];sh=banks[t['bank_index']]['height_m'].shape
                corners=np.array([[1,1],[sh[0]-2,1],[1,sh[1]-2],[sh[0]-2,sh[1]-2]])
                ay,ax=divmod(int(placements[unit,0]),w);mapped=(corners-np.array(t['source_outlet_yx']))@rotations[t['quarter_turn']].T+np.array([ay,ax])
                lo=np.maximum(mapped.min(axis=0),0);hi=np.minimum(mapped.max(axis=0)+1,np.array(base.shape));coverage[lo[0]:hi[0],lo[1]:hi[1]]=True
            missing=free&~coverage
            reach=ndimage.distance_transform_edt(~missing).ravel() if missing.any() else np.full(base.size,np.inf)
            radius=max(np.hypot(*b['height_m'].shape) for b in banks)
            pass_anchors=anchors[reach[anchors]<=radius];pass_influence=None
        cursor=0;path_stamp.fill(0) # each anchor's cached path identity is fresh per pass
        while cursor<len(pass_anchors):
            stop=min(cursor+8192,len(pass_anchors));count=kernel(pass_anchors[cursor:stop],base.ravel(),free.ravel(),recv.ravel(),owner,reserved,point_at,texture,w,h,offsets,values,gradients,starts,counts,cuts,bi_list,fi_list,bank_use,feature_use,chosen,placements,count,use_paths,routes,path_stamp,destination_offsets,cut_correspondence=="receiving_neighbour",ports,preserve_fixed_ports,upper,fixed_height_order,group_priority!="legacy_reuse",lower_size,upper_size,quota,source_drops,required,preserve_source_relief,floor_cache,floor_epochs,pass_influence,gradient_contacts);cursor=stop
            if observer and (cursor==len(pass_anchors) or cursor%131072==0):observer(dict(minimum_group_cells=lower_size,anchors_examined=cursor,anchors_total=len(pass_anchors),units=count,source_nodes=int(bank_use.sum()),seconds=time.perf_counter()-started))
            if time.perf_counter()-started>=seconds_limit:finished=False;break
        pass_records.append(dict(minimum_group_cells=lower_size,maximum_group_cells_exclusive=upper_size,anchors_examined=cursor,units=count,source_nodes=int(bank_use.sum())))
        if not finished:break
    result=dict(node_owner=owner.reshape(base.shape),receiving_reserved=reserved.reshape(base.shape),chosen_templates=chosen[:count],placements=placements[:count])
    report=dict(status='TARGET_BRANCH_PLACEMENT_INPUT_NOT_ADMISSION',complete_anchor_scan=finished and cursor==len(pass_anchors),anchors_examined=cursor,anchors_total=len(anchors),units=count,source_nodes=int(bank_use.sum()),per_reference_cells={b['id']:int(bank_use[i]) for i,b in enumerate(banks)},feature_reuse_counts=feature_use.tolist(),templates=templates,feature_key=feature_key,seconds=time.perf_counter()-started,
        source_pitch_m=75.,selection='Actual baseline receiving direction; entire unit above receiving baseline, complete free nonoverlap; least-used reference cells and feature uses, largest compatible feature, full shared-contact gradient residual, stable seed ties.',
        limitations=['No actual height fit, source-context coverage, physical-boundary proof or fidelity admission.','Target D8 leads are not surveyed channels.','Repeated source pieces require actual output morphology/novelty checks.','Target physical spacing and source-footprint scale must be checked before use.'])
    if gradient_contacts:report['contact_metric']='Squared central-slope vector mismatch in common target axes; independent of donor height datum.'
    if reference_influence is not None:report['support_completion_anchor_count']=len(pass_anchors)
    if reference_influence is not None:report['reference_context_rule']='Whole source groups selected within drainage-shaped reference influence contexts; no geological/class boundary or copied tile.'
    if preserve_source_relief:
        result['required_source_drops_m']=required.reshape(base.shape)
        report['source_relief_rule']='Every placed source edge retains its original measured height drop as a minimum; upstream fixed caps and downstream accumulated duties must admit the entire group before placement.'
    if group_priority=='scale_passes':report.update(scale_passes=pass_records,per_bank_source_cell_quota=quota)
    if group_priority!='legacy_reuse':
        report['group_priority']='Balanced reference area, largest compatible complete group, reuse count, then measured full-contact cost; no donor rescale or amplitude gain.'
    if use_paths:
        result['prescribed_target_receivers']=routes.reshape(base.shape)
        report['loop_check']='exact_current_downstream_path_disjoint_from_complete_new_unit'
        report['selection']=report['selection'].replace('entire unit above receiving baseline','actual downstream path avoids the whole incoming unit')
    if cut_correspondence=='receiving_neighbour':
        report['cut_correspondence']='D8 receiving neighbour with exact terminal preservation; coarse direction is a lead, not a prescribed fine bearing'
        report['selection']=report['selection'].replace('Actual baseline receiving direction','Admissible target receiving neighbour')
    if preserve_fixed_ports:
        report['fixed_port_rule']='Every complete unit node and receiving node retain their original first immutable receiving sample; entire graph preserves fixed-to-fixed paths.'
    if fixed_height_order:
        report['fixed_height_order_rule']='Propagate conservative minimum upstream fixed height through each complete graft and its current downstream free path; refuse any new path reaching an equal/higher immutable sample. No held height changes.'
    return result,report


def assemble_earth_target_branches(base_m,allowed,banks,placement,plan):
    """Known gradients on the actual retained grid; not a terrain generation.

    ALL terrain families need 7-15 fine GIS/imagery examples and final matched
    morphology/novelty checks. Source stencils remain inside accepted footprints.
    Integer sample correspondence retains cell means; no texture/noise gain.
    """
    base=np.asarray(base_m);free=np.asarray(allowed);h,w=base.shape
    if free.shape!=base.shape or free.dtype.kind!='b':raise ValueError('Target assembly registration')
    owner=np.zeros(base.shape,np.int32);best=np.full(base.shape,np.inf);sy_out=np.full(base.shape,-1,np.int16);sx_out=sy_out.copy()
    texture=np.zeros(base.shape);diffs=np.zeros((4,h,w));cache={};distances={}
    rotations=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    for uid,(tid,row) in enumerate(zip(placement['chosen_templates'],placement['placements']),1):
        tid=int(tid);t=plan['templates'][tid];b=banks[t['bank_index']];z=b['height_m'];rot=rotations[t['quarter_turn']];outlet=np.array(t['source_outlet_yx']);receiving=np.array(t['source_receiving_yx'])
        if tid not in cache:
            corners=(np.array([[1,1],[1,z.shape[1]-2],[z.shape[0]-2,1],[z.shape[0]-2,z.shape[1]-2]])-outlet)@rot.T
            lo=corners.min(axis=0);hi=corners.max(axis=0);yy,xx=np.indices(tuple(hi-lo+1));local=np.stack((yy+lo[0],xx+lo[1]),axis=-1)@rot+outlet;sy,sx=local[...,0],local[...,1]
            key=(t['bank_index'],t['source_label'])
            if key not in distances:distances[key]=ndimage.distance_transform_edt(b['labels']!=t['source_label'])
            distance=distances[key][sy,sx];values=z[sy,sx]-z[tuple(receiving)];grad=[]
            for d in ((0,1),(0,-1),(1,0),(-1,0)):
                dy,dx=np.array(d)@rot;grad.append(z[sy+dy,sx+dx]-z[sy,sx])
            cache[tid]=(lo,hi,sy,sx,distance,values,np.array(grad))
        lo,hi,sy,sx,distance,values,grad=cache[tid];ay,ax=divmod(int(row[0]),w)
        y0=max(0,ay+int(lo[0]));y1=min(h,ay+int(hi[0])+1);x0=max(0,ax+int(lo[1]));x1=min(w,ax+int(hi[1])+1)
        sl=np.s_[y0:y1,x0:x1];ls=np.s_[y0-ay-lo[0]:y1-ay-lo[0],x0-ax-lo[1]:x1-ax-lo[1]]
        take=free[sl]&(distance[ls]<best[sl]);owner[sl][take]=uid;best[sl][take]=distance[ls][take]
        sy_out[sl][take]=sy[ls][take];sx_out[sl][take]=sx[ls][take];texture[sl][take]=values[ls][take]+row[2]
        for k in range(4):diffs[k][sl][take]=grad[k][ls][take]
    selected=placement['node_owner']>0
    if not np.array_equal(owner[selected],placement['node_owner'][selected]):raise ValueError('Context stole a complete source-unit cell')
    gx=np.diff(base,axis=1);gy=np.diff(base,axis=0);ex=free[:,:-1]&free[:,1:];ey=free[:-1]&free[1:]
    sx=.5*(diffs[0,:,:-1]-diffs[1,:,1:]);sy=.5*(diffs[2,:-1]-diffs[3,1:])
    gx[ex]+=sx[ex];gy[ey]+=sy[ey]
    result=dict(context_owner=owner,source_y=sy_out,source_x=sx_out,source_texture_m=texture,east_difference_m=gx,south_difference_m=gy)
    report=dict(status='TARGET_SOURCE_GRADIENT_INPUT_NOT_TERRAIN',free_cells=int(free.sum()),source_unit_cells=int(selected.sum()),supported_cells=int(np.sum(free&(owner>0))),unsupported_cells=int(np.sum(free&(owner==0))),maximum_context_distance_cells=float(best[free&(owner>0)].max()),held_crossings_unchanged=True,
        alignment='Source cell means retained under index-aligned quarter rotations/translations; target metric checked independently.',
        limitations=['Regionally varying context ownership is a numerical gradient join, not geology.','Source texture datum offsets are not adopted terrain heights.','Full fitted drainage, class morphology and source/placement novelty remain gates.'])
    return result,report



@_earth_njit(cache=False)
def _earth_forest_bounds(base,free,receiver,order,epsilon,required=None):
    cap=np.full(base.size,np.inf);depth=np.zeros(base.size,np.int64)
    headroom=np.inf;worst=-1;longest=0
    for i in order:
        r=receiver[i]
        if not free[i]:
            if depth[i]>0:
                gap=cap[i]-base[i]
                if gap<headroom:headroom=gap;worst=i
            cap[i]=base[i];depth[i]=0
        if r>=0:
            if free[i] or free[r]:
                cap[r]=min(cap[r],cap[i]-epsilon-(0. if required is None else required[i]))
                depth[r]=max(depth[r],depth[i]+1)
                longest=max(longest,depth[r])
    return cap,headroom,worst,longest


@_earth_njit(cache=False)
def _earth_forest_reconstruct(base,desired,free,receiver,order,cap,epsilon,required=None):
    result=base.copy()
    for j in range(len(order)-1,-1,-1):
        i=order[j]
        if free[i]:
            r=receiver[i]
            if r<0:raise ValueError('Editable terminal in prescribed forest')
            low=result[r]+epsilon+(0. if required is None else required[i])
            if low>cap[i]:raise ValueError('Incompatible fixed forest bounds')
            result[i]=max(low,min(desired[i],cap[i]))
    return result



def register_earth_course_graph(target_yx, source_receivers, valid, terminal_index):
    """Represent accepted continuous source courses on a checked fine grid.

    ALL terrain subclasses need7-15 varied fine GIS/image examples, connected
    detail, natural banks and final repetition checks. These are source-guide
    links, not authored immutable rivers. No height or Earth gap is filled.
    Refuse conflicting geometry rather than deleting branches or merging them.
    """
    points=np.asarray(target_yx,float);r=np.asarray(source_receivers);v=np.asarray(valid)
    if points.ndim!=2 or points.shape[1]!=2 or r.shape!=(len(points),) or r.dtype.kind not in 'iu' or v.ndim!=2 or v.dtype.kind!='b' or not np.isfinite(points).all():raise ValueError('Course geometry registration')
    if not 0<=terminal_index<len(points) or r[terminal_index]>=0 or np.any((r<-1)|(r>=len(r))):raise ValueError('Course terminal or receiver identity')
    h,w=v.shape;nodes=np.rint(points).astype(np.int64)
    if np.any(nodes<0) or np.any(nodes>=np.array([h,w])) or not v[nodes[:,0],nodes[:,1]].all():raise ValueError('Course outside observed support')
    ids=nodes[:,0]*w+nodes[:,1]
    if len(np.unique(ids))!=len(ids):raise ValueError('Source course nodes collide on retained grid')
    receiver=np.full(v.size,-1,np.int64);present=np.zeros(v.size,bool);present[ids]=True;linked=np.flatnonzero(r>=0)
    spans=np.max(abs(nodes[linked]-nodes[r[linked]]),axis=1)
    if np.any((spans<1)|(spans>2)):raise ValueError('Course representation requires unqualified long projection')
    direct=linked[spans==1];receiver[ids[direct]]=ids[r[direct]];inserted=[]
    for i in linked[spans==2]:
        j=int(r[i]);a,b=nodes[i],nodes[j];lo=np.maximum(a-1,b-1);hi=np.minimum(a+1,b+1);choices=[]
        for y in range(int(lo[0]),int(hi[0])+1):
            for x in range(int(lo[1]),int(hi[1])+1):
                mid=y*w+x
                if not(0<=y<h and 0<=x<w and v[y,x]) or mid in (ids[i],ids[j]):continue
                if present[mid] and receiver[mid]!=ids[j]:continue
                segment=points[j]-points[i];t=np.clip(np.dot(np.array([y,x])-points[i],segment)/np.dot(segment,segment),0.,1.)
                distance=float(np.sum((np.array([y,x])-(points[i]+t*segment))**2));choices.append((distance,mid))
        if not choices:raise ValueError('No conflict-free adjacent representation for source link '+str((int(i),j)))
        _,mid=min(choices);receiver[ids[i]]=mid;receiver[mid]=ids[j];present[mid]=True;inserted.append((int(i),j,int(mid)))
    root=int(ids[terminal_index]);ends=np.arange(v.size,dtype=np.int64);move=receiver>=0;ends[move]=receiver[move]
    for _ in range(v.size.bit_length()+1):ends=ends[ends]
    if not np.all(ends[present]==root):raise ValueError('Registered course cycle or disconnected branch')
    return receiver.reshape(v.shape),present.reshape(v.shape),dict(status='SOURCE_COURSE_GEOMETRY_REGISTERED_NOT_HYDROLOGY',source_nodes=len(ids),source_links=len(linked),inserted_target_nodes=int(present.sum()-len(ids)),two_cell_source_links=len(inserted),terminal_flat_index=root,inserted_links=inserted,maximum_rounding_pixels=float(np.max(np.linalg.norm(nodes-points,axis=1))),all_source_paths_reach_same_receiving_cut=True,limitations=['Raster course membership is editable source guidance, not authored geography.','Strict height feasibility, natural longitudinal/lateral profile, actual drainage and final detail/repetition remain gates.'])

def prescribed_forest_witness(base_m,proposal_m,valid,allowed,receivers,minimum_edge_drop_m=None):
    """Feasibility of actual fixed interfaces; never a terrain acceptance.

    ALL terrain families require 7-15 fine GIS/scientific-image examples,
    retained source organization, and matched final morphology/novelty checks.
    Numerical epsilon is a strict-order device, not a geomorphic slope target.
    """
    import cearoi_route_v3 as route
    from numba import njit
    b=np.asarray(base_m,dtype=float);d=np.asarray(proposal_m,dtype=float)
    v=np.asarray(valid);f=np.asarray(allowed);r=np.asarray(receivers)
    if b.ndim!=2 or any(a.shape!=b.shape for a in (d,v,f,r)) or v.dtype.kind!='b' or f.dtype.kind!='b' or r.dtype.kind not in 'iu':
        raise ValueError('Forest registration')
    if np.any(f&~v) or not np.isfinite(b[v]).all() or not np.isfinite(d[v]).all():raise ValueError('Forest support')
    if np.any((r[v]<-1)|(r[v]>=b.size)):raise ValueError('Forest receiver range')
    ids=np.flatnonzero(v.ravel()&(r.ravel()>=0));dest=r.ravel()[ids]
    if not v.ravel()[dest].all():raise ValueError('Forest leaves valid domain')
    h,w=b.shape
    if np.any(np.maximum(abs(ids//w-dest//w),abs(ids%w-dest%w))!=1):raise ValueError('Non-neighbour forest edge')
    required=None
    if minimum_edge_drop_m is not None:
        required=np.asarray(minimum_edge_drop_m,dtype=float)
        if required.shape!=b.shape or not np.isfinite(required[v]).all() or np.any(required[v]<0):raise ValueError('Required forest drops')
        active=f.ravel()[ids]|f.ravel()[dest]
        if np.any(required.ravel()[ids[~active]]!=0) or np.any(required[v&(r<0)]!=0):raise ValueError('Required drop on fixed or terminal edge')
        required=required.ravel()
    order,acyclic=njit(cache=False)(route.kahn_order.py_func)(r.ravel(),v.ravel())
    if not acyclic or len(order)!=int(v.sum()):raise ValueError('Cyclic forest')
    cap,headroom,worst,depth=_earth_forest_bounds(b.ravel(),f.ravel(),r.ravel(),order,0.,required)
    report=dict(status='PRESCRIBED_FOREST_BOUND_CHECK',fixed_headroom_m=float(headroom) if np.isfinite(headroom) else None,worst_fixed_node=int(worst),maximum_free_path_edges=int(depth),free_cells=int(f.sum()),terrain_attempts=0)
    if headroom<=0:
        report['status']='INCOMPATIBLE_FIXED_HEIGHT_ORDER';return None,None,None,report
    epsilon=min(1e-4,headroom/(4*(depth+2)))
    rounding=64*np.finfo(float).eps*max(1.,float(np.max(abs(b[v]))))
    if epsilon<=rounding:raise ValueError('Forest headroom below numerical resolution')
    cap,remaining,_,_=_earth_forest_bounds(b.ravel(),f.ravel(),r.ravel(),order,epsilon,required)
    if remaining<0:raise ValueError('Derived strict-order bound failed')
    z=_earth_forest_reconstruct(b.ravel(),d.ravel(),f.ravel(),r.ravel(),order,cap,epsilon,required).reshape(b.shape)
    keep=f.ravel()[ids]|f.ravel()[dest];edges=np.column_stack((ids[keep],dest[keep]))
    actual=z.ravel()[edges[:,0]]-z.ravel()[edges[:,1]]
    if not len(edges) or np.any(actual<=0) or not np.array_equal(z[~f],b[~f],equal_nan=True):raise ValueError('Forest witness reconstruction failed')
    drops=np.minimum(actual*.5,epsilon*.5)
    if required is not None:
        drops=required[edges[:,0]]+drops
        if np.any(actual<drops):raise ValueError('Required forest drop not realized')
        report['required_edge_drops_preserved']=True
    report.update(status='PRESCRIBED_FOREST_FEASIBLE_NOT_TERRAIN',numerical_epsilon_m=epsilon,minimum_actual_drop_m=float(actual.min()),minimum_constraint_drop_m=float(drops.min()),edges=len(edges),limitations=['Witness is a bounded numerical feasibility certificate, not terrain.','Raw final terminal transfer and source fidelity remain independent requirements.'])
    return z,edges,drops,report




def write_earth_solver_state(path,state):
    """Immutable fsynced checkpoint; partial ZIPs are refused on read.

    This records a certified subproblem, never accepted terrain. Every terrain
    family still requires 7-15 qualified GIS/imagery references and final fidelity.
    """
    import os
    names=('solved_rows','selected_rows','correction','multipliers')
    metadata={k:v for k,v in state.items() if k not in names}
    with Path(path).open('xb') as stream:
        np.savez_compressed(stream,metadata=np.array(json.dumps(metadata)),**{k:state[k] for k in names})
        stream.flush();os.fsync(stream.fileno())

def read_earth_solver_state(path):
    with np.load(path,allow_pickle=False) as saved:
        result=json.loads(str(saved['metadata']))
        for key in ('solved_rows','selected_rows','correction','multipliers'):result[key]=saved[key]
    return result

def physical_fine_review(profile,cfg,out):
    """Evolve an accepted Earth-seeded field once; retain actual float64 bed.
    ALL families require 7-15 qualified GIS/imagery examples before and after;
    source comparisons, morphology and novelty remain distinct acceptance gates.
    Reuse E7 incision/sediment/nonlinear diffusion, not a parallel engine.
    """
    import os,time
    from pathlib import Path
    import cearoi_erosion_v7 as engine
    import cearoi_s12_sheet_geom_v3 as geometry
    import cearoi_provenance_v1 as provenance
    import s13_complete_v10 as completion
    if cfg.get('approved') is not True or cfg['fine_spacing_m']!=25 or cfg['steps']!=1:raise ValueError('Only qualified first step admitted')
    if out!=Path(cfg['output']) or out.exists():raise ValueError('Fresh physical generation required')
    for group in ('inputs','code'):
        for name,digest in cfg[group].items():
            if provenance.sha256(Path(name))!=digest:raise ValueError('Changed frozen '+name)
    proof=json.loads(Path(cfg['process_context']).read_text(encoding='utf-8'))
    if not proof['qualification_pass'] or proof['surface_sha256']!=cfg['inputs'][cfg['surface']]:raise ValueError('Unqualified one-step context')
    command=[Path(__file__).name,'--fine-review',str(profile),'--out',str(out)]
    completion.earth_reference_evidence(cfg['contract'],'stageF','before',command,input_hashes=cfg['inputs'],project=provenance.PROJECT)
    with np.load(cfg['surface']) as d:z=d['height_m']
    with np.load(cfg['support']) as d:analysis=d[cfg['analysis_member']]
    h,w=z.shape
    if z.size>cfg['cell_cap'] or analysis.shape!=z.shape or not np.isfinite(z).all():raise ValueError('Physical frame')
    geom=geometry.sheet_geom(cfg['slug'],frame=cfg['frame']).geom_grid(np.arange(h),np.arange(w))
    protect=np.zeros(z.shape,bool);protect[[0,-1]]=True;protect[:,[0,-1]]=True
    outlets=np.zeros(z.shape,bool);outlets[tuple(cfg['anchor_yx'])]=True
    if (protect&analysis).any():raise ValueError('Pilot touches held numerical frame')
    out.mkdir();start=time.perf_counter();saved=[]
    def record(name,value):
        with (out/name).open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.flush();os.fsync(f.fileno())
    record('STARTED.json',dict(status='PHYSICAL_CANDIDATE_STARTED',profile_sha256=provenance.sha256(profile),inputs=cfg['inputs'],code=cfg['code'],attempt=cfg['attempt'],command=command))
    def checkpoint(step,bed,rec):
        target=out/('step_%03d.npz'%step)
        with target.open('xb') as f:np.savez_compressed(f,height_m=bed,analysis=analysis,protected=protect);f.flush();os.fsync(f.fileno())
        saved.append(dict(step=step,path=str(target),sha256=provenance.sha256(target),dtype=str(bed.dtype)))
        record('step_%03d.json'%step,dict(checkpoint=saved[-1],record=rec,elapsed_seconds=time.perf_counter()-start))
        return True
    try:
        _,report=engine.erode(z,geom=geom,protect=protect,outlets=outlets,params=cfg['params'],routing='dinf',fill_mode='drain',track_mask=analysis,stop=checkpoint)
        if len(saved)!=1:raise ValueError('Missing retained physical step')
        record('report.json',dict(status='PHYSICAL_STEP_REQUIRES_INDEPENDENT_READBACK',engine=report,checkpoints=saved,frame=cfg['frame'],profile=str(profile),seconds=time.perf_counter()-start,final_terrain_accepted=False))
    except BaseException as e:
        record('FAILURE.json',dict(error=repr(e),saved_checkpoints=saved,seconds=time.perf_counter()-start));raise


def admit_production_receiving(cfg, reference, surface, required, destinations, metric):
    """Bind actual reviewed reference-profile/bank coverage before production.

    ALL terrain families require 7-15 varied qualified GIS/imagery references;
    coverage is separate from morphology and final no-copy/source comparisons.
    An accepted pilot file does not approve every receiving pixel in that file.
    """
    from pathlib import Path
    import cearoi_provenance_v1 as provenance
    import l3_drainage_integrity_v12 as integrity
    keys=('receiving_qualification','receiving_coverage')
    for key in keys:
        path=cfg.get(key)
        if not path or path not in cfg['inputs'] or provenance.sha256(Path(path))!=cfg['inputs'][path]:
            raise ValueError('Missing or changed receiving evidence: '+key)
    if str(Path(integrity.__file__).resolve()) not in cfg['code']:
        raise ValueError('Unbound receiving admission code')
    evidence=json.loads(Path(cfg['receiving_qualification']).read_text(encoding='utf-8-sig'))
    review=json.loads(Path(cfg['review_record']).read_text(encoding='utf-8-sig'))[cfg['receiving_review_key']]
    bindings=dict(reference_sha256=cfg['inputs'][cfg['reference_surface']],
                  coverage_sha256=cfg['inputs'][cfg['receiving_coverage']])
    if not review['status'].startswith('AUTHOR_ACCEPTED') or any(review.get(k)!=v or evidence.get(k)!=v for k,v in bindings.items()):
        raise ValueError('Exact receiving profile/bank coverage lacks bound author review')
    if evidence.get('terrain_subclass')!=cfg['terrain_subclass'] or set(evidence.get('reference_ids',[]))!=set(cfg['reference_ids']):
        raise ValueError('Receiving evidence does not cover the actual subclass/reference bank')
    with np.load(cfg['receiving_coverage']) as d:
        report,_=integrity.receiving_reference_coverage(reference,surface,required,destinations,
            d['profile_coverage'],d['bank_coverage'],d['rejected_profile'],metric)
    if not report['passed']:raise ValueError('Production receiving admission refused: '+json.dumps(report))
    return report


def reconcile_physical_fine_review(profile,cfg,out):
    """Reconcile an author-reviewed saved step without advancing process time.

    ALL terrain families require 7-15 qualified fine GIS/imagery examples before
    and after shaping; the same production comparison contract remains active.
    Drainage success is never automatic visual/final acceptance or a licence to
    alter authored features. Pure physical output and separate cut accounting
    are preserved. Independent actual-bed/profile readback follows this stage.
    """
    import os,time
    from pathlib import Path
    import l3_drainage_integrity_v11 as integrity
    import cearoi_s12_sheet_geom_v3 as geometry
    import cearoi_provenance_v1 as provenance
    import s13_complete_v10 as completion
    if cfg.get('approved') is not True or cfg.get('steps')!=0 or cfg.get('fine_spacing_m')!=25:
        raise ValueError('Only approved saved-field reconciliation; no erosion step')
    if out!=Path(cfg['output']) or out.exists():raise ValueError('Fresh output required')
    for group in ('inputs','code'):
        for name,digest in cfg[group].items():
            if provenance.sha256(Path(name))!=digest:raise ValueError('Changed frozen '+name)
    for key in ('surface','reference_surface','floor_support','review_record'):
        if cfg[key] not in cfg['inputs']:raise ValueError('Unbound input '+key)
    for path in (__file__,integrity.__file__,geometry.__file__,completion.__file__):
        if str(Path(path).resolve()) not in cfg['code']:raise ValueError('Unbound code '+str(path))
    review=json.loads(Path(cfg['review_record']).read_text(encoding='utf-8-sig'))
    for key,pathkey in (('surface_review_key','surface'),('reference_review_key','reference_surface')):
        item=review[cfg[key]]
        if not item['status'].startswith('AUTHOR_ACCEPTED') or item['surface_sha256']!=cfg['inputs'][cfg[pathkey]]:
            raise ValueError('Exact input field lacks recorded author detail acceptance')
    command=[Path(__file__).name,'--fine-review',str(profile),'--out',str(out)]
    completion.earth_reference_evidence(cfg['contract'],'stageF','before',command,input_hashes=cfg['inputs'],project=provenance.PROJECT)
    with np.load(cfg['surface']) as d:z=d['height_m'];required=d[cfg['required_member']];held=d[cfg['protected_member']]
    with np.load(cfg['reference_surface']) as d:reference=d['height_m']
    with np.load(cfg['floor_support']) as d:floor=d[cfg['floor_member']]
    if z.size>cfg['cell_cap']:raise ValueError('Frame cell cap')
    if cfg.get('destination_field'):
        path=cfg['destination_field']
        if path not in cfg['inputs']:raise ValueError('Unbound prescribed destinations')
        with np.load(path) as d:destinations=d[cfg['destination_member']]
    else:
        destinations=np.full(z.shape,np.ravel_multi_index(tuple(cfg['terminal_yx']),z.shape),np.int32)
    h,w=z.shape;metric=geometry.sheet_geom(cfg['slug'],frame=cfg['frame']).geom_grid(np.arange(h),np.arange(w))
    if cfg.get('scope')=='approved-25m-production-profile-repair':
        admit_production_receiving(cfg,reference,z,required,destinations,metric)
    out.mkdir();start=time.perf_counter()
    def record(name,value):
        with (out/name).open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.flush();os.fsync(f.fileno())
    record('STARTED.json',dict(status='SAVED_STEP_RECONCILIATION_STARTED',inputs=cfg['inputs'],code=cfg['code'],profile_sha256=provenance.sha256(profile),physical_steps=0))
    try:
        result,report=integrity.repair_required_profiles(reference,z,required,destinations,held,floor,metric,cfg['reference_ids'],max_rounds=cfg['connection_round_limit'])
        target=out/'diagnostic_surface.npz'
        with target.open('xb') as f:np.savez_compressed(f,height_m=result,analysis=required,protected=held);f.flush();os.fsync(f.fileno())
        report.update(payload_sha256=provenance.sha256(target),source_sha256=cfg['inputs'][cfg['surface']],reference_sha256=cfg['inputs'][cfg['reference_surface']],seconds=time.perf_counter()-start,physical_steps=0,final_terrain_accepted=False)
        record('report.json',report)
        if not report['required_connections_pass']:raise ValueError('Unresolved connections; saved diagnostic is not terrain acceptance')
    except BaseException as e:
        record('FAILURE.json',dict(error=repr(e),seconds=time.perf_counter()-start));raise


def fine_review_main():
    """Approved 75-m review candidate; no downstream or final release.

    ALL terrain families require 7-15 qualified fine GIS/imagery examples,
    measured seed consumption, preserved authored geography, and final matched
    fidelity/repetition comparisons. A solver certificate is not acceptance.
    """
    import os,sys,time
    from pathlib import Path
    import s13_complete_v10 as completion
    import cearoi_s12_sheet_geom_v3 as geometry
    import cearoi_metric_v1 as metric
    import cearoi_provenance_v1 as provenance
    ap=argparse.ArgumentParser();ap.add_argument('--fine-review',required=True);ap.add_argument('--out',required=True);a=ap.parse_args()
    profile=Path(a.fine_review).resolve();cfg=json.loads(profile.read_text(encoding='utf-8'));out=Path(a.out).resolve()
    if cfg.get('scope')=='approved-25m-holistic-physical-first-step':return physical_fine_review(profile,cfg,out)
    if cfg.get('scope')=='approved-25m-physical-drainage-repair':return reconcile_physical_fine_review(profile,cfg,out)
    if cfg.get('scope')=='approved-25m-production-profile-repair':return reconcile_physical_fine_review(profile,cfg,out)
    transition=cfg.get('scope')=='approved-25m-rolling-plains-transition'
    fine25=transition or cfg.get('scope')=='approved-25m-rolling-plains-review'
    if cfg.get('scope') not in ('approved-75m-rolling-plains-review','approved-25m-rolling-plains-review','approved-25m-rolling-plains-transition') or cfg.get('approved') is not True or out!=Path(cfg['output']):raise ValueError('Fine review scope/output')
    if fine25 and cfg.get('fine_spacing_m')!=25.:raise ValueError('Actual retained 25m authority required')
    if out.exists():raise ValueError('Preserve existing review generation')
    for group in ('inputs','code'):
        for path,digest in cfg[group].items():
            if provenance.sha256(Path(path))!=digest:raise ValueError('Changed frozen '+group+': '+path)
    command=[Path(__file__).name,'--fine-review',str(profile),'--out',str(out)]
    completion.earth_reference_evidence(cfg['contract'],'stageF','before',command,input_hashes=cfg['inputs'],project=provenance.PROJECT)
    out.mkdir();started=time.perf_counter()
    def save(name,value):
        with (out/name).open('x',encoding='utf-8') as stream:json.dump(value,stream,indent=2);stream.flush();os.fsync(stream.fileno())
    save('STARTED.json',dict(status='ACTUAL_CEAROI_CANDIDATE_STARTED',command=command,profile_sha256=provenance.sha256(profile),attempt=cfg['attempt'],inputs=cfg['inputs'],code=cfg['code']))
    with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid']
    with np.load(cfg['guard']) as d:free=d['allowed']
    if transition:
        if cfg['accepted_base'] not in cfg['inputs']:raise ValueError('Frozen accepted baseline required')
        with np.load(cfg['accepted_base']) as d:accepted=d['height_m']
        with np.load(cfg['source']) as d:core=d['core_owner'];scope_mask=d['neighbor']|d['interface']
        if not np.array_equal(base,accepted) or np.any(free&(core>0)) or np.any(free&~scope_mask):raise ValueError('Transition accepted-base/core/scope invariant')
        del accepted,core,scope_mask
    with np.load(cfg['assembly']) as d:gx=d['east_difference_m'];gy=d['south_difference_m']
    with np.load(cfg['witness']) as d:witness=d['witness'];edges=d['edges'];drops=d['drops']
    q=json.loads(Path(cfg['qualification']).read_text(encoding='utf-8'));h,w=base.shape
    if base.size>10000000 or q['cardinal_step_km_min_max'][1]>(.025 if fine25 else .075)*(1+1e-9):raise ValueError('Fine retained grid contract')
    geom=geometry.sheet_geom('lp',frame=q['frame']);lat,_=geom.latlon(np.arange(h,dtype=float),np.zeros(h))
    dy=1000*metric.KM_PER_DEG*q['frame']['dlat_deg'];dx=1000*metric.ew_km_per_deg(lat)*q['frame']['dlon_deg']
    wx=np.broadcast_to((dy/dx)[:,None],(h,w-1));wy=np.broadcast_to(((dx[:-1]+dx[1:])/(2*dy))[:,None],(h-1,w))
    if cfg.get('retained_solver_seed'):raise ValueError('Unfinished iterate is not an exact working-set checkpoint')
    exact_state=None
    if cfg.get('solver_state'):
        if cfg['solver_state'] not in cfg['inputs']:raise ValueError('Resume state must have frozen input hash')
        exact_state=read_earth_solver_state(cfg['solver_state'])
    def checkpoint(state):
        write_earth_solver_state(out/('solver_state_%04d.npz'%state['round']),state)
    retained_seed=None
    if cfg.get('retained_solver_seed'):
        with np.load(cfg['retained_solver_seed']) as saved:retained_seed=saved['correction']
        if retained_seed.shape!=(int(free.sum()),) or not np.isfinite(retained_seed).all():raise ValueError('Retained solver seed registration')
    history=[]
    def observe(event):
        info=event.get('info');print(json.dumps(info if info is not None else event),flush=True)
        if info is not None:history.append(info)
        # Failed numerical returns are durable; successful internal iterations
        # are solver history, not additional terrain generations.
        if event.get('phase')=='returned' and info and str(info.get('status','')).lower() not in ('solved','almostsolved'):
            target=out/('solver_return_%02d.npz'%len(history))
            with target.open('xb') as stream:np.savez_compressed(stream,correction=event['correction'],multipliers=event['multipliers']);stream.flush();os.fsync(stream.fileno())
    try:
        fitted,fit=join_earth_gradients(base,valid,~free,gx,gy,wx,wy,drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,
            constraint_tol_m=min(1e-7,float(drops.min())/4),constraint_quadratic_solver='clarabel',constraint_generation=True,
            constraint_solver_time_limit_s=cfg['solver_seconds'],constraint_observer=observe,constraint_resume=exact_state,constraint_checkpoint=checkpoint,constraint_all_rows=cfg.get('all_constraints_initially',False))
        target=out/('terrain_25m.npz' if fine25 else 'terrain_75m.npz')
        with target.open('xb') as stream:np.savez_compressed(stream,height_m=fitted,valid=valid,editable=free);stream.flush();os.fsync(stream.fileno())
        save('report.json',dict(status='PRODUCED_REQUIRES_INDEPENDENT_COMPARISON',payload_sha256=provenance.sha256(target),fit=fit,solver_history=history,seconds=time.perf_counter()-started,frame=q['frame'],source=cfg['source'],reference_contract=cfg['contract'],final_terrain_accepted=False))
    except BaseException as err:
        save('FAILURE.json',dict(status='PRESERVED_CANDIDATE_FAILURE',error=repr(err),solver_history=history,seconds=time.perf_counter()-started));raise


if __name__ == '__main__':
    import sys
    if '--fine-review' in sys.argv:fine_review_main()
    else:main()


def _earth_source_reuse_exposure(counts, footprint):
    """Sum actual prior uses under each physical candidate support footprint.

    ALL terrain subclasses retain 7-15 qualified GIS/imagery references and
    final morphology/no-copy gates. This is selection accounting, not an
    invented realism threshold or a replacement for connected adaptation.
    """
    from scipy.signal import fftconvolve
    u=np.asarray(counts);f=np.asarray(footprint)
    if u.ndim!=2 or f.ndim!=2 or f.dtype.kind!='b' or not f.any():raise ValueError('Physical source footprint required')
    if u.dtype.kind not in 'ui' or np.any(u<0) or any(a<b for a,b in zip(u.shape,f.shape)):raise ValueError('Registered nonnegative source-use counts required')
    if float(u.max())*int(f.sum())>2**52:raise ValueError('Source-use accumulation exceeds exact integer FFT range')
    return np.rint(fftconvolve(u.astype(float),f[::-1,::-1],mode='valid')).astype(np.int64)


def _earth_eligible_source_windows(eligible, source_shape, window_shape):
    """Exact full-window inclusion, including interpolation/derivative context.

    A connected graph or bounding rectangle cannot waive a source exclusion.
    This is geometric admission, not a morphology or source-novelty proof.
    """
    e=np.asarray(eligible)
    if e.ndim!=2 or e.dtype.kind!='b' or e.shape!=tuple(source_shape):raise ValueError('Approved source mask registration')
    h,w=map(int,window_shape)
    if min(h,w)<=0 or h>e.shape[0] or w>e.shape[1]:raise ValueError('Complete source context shape')
    integral=np.pad(e.astype(np.int64),((1,0),(1,0))).cumsum(0).cumsum(1)
    counts=integral[h:,w:]-integral[:-h,w:]-integral[h:,:-w]+integral[:-h,:-w]
    return counts==h*w



def _prepare_observed_earth_neighbourhoods(base_m, allowed, banks, east_step_m,
        north_step_m, primary_centres_yx, feature_key, placement_observer=None, retained=None, require_distinct_observed_units=False):
    """Place connected observed source cores and overlapping measured context.

    ALL terrain subclasses start/finish against7-15 qualified GIS/imagery
    examples; no exact copies. Native source observations are never filled.
    Every selected contributing core stays complete in initial ownership;
    these are source-retention constraints, not immutable Cëaroi geography.
    Excluded context stays unavailable: observed must be a subset of eligible.
    Core support and exact sampled stencils still have to be observed.
    Unknown context is supplied by other observed landform placements. Actual
    integrated joins, drainage, detail and geographic repetition remain gates.
    """
    if type(require_distinct_observed_units) is not bool:
        raise ValueError('Explicit observed source reuse policy required')
    # ALL terrain subclasses require7-15 qualified GIS/image comparisons and
    # actual structural adaptation. Rotating an identical source core again
    # is not a novelty repair. Distinct IDs alone are not a novelty pass either.
    complete_sources=set()
    def admit_complete(record):
        if not record['complete_core']:return
        key=(record['reference_id'],record['source_label'])
        if key in complete_sources:
            raise ValueError('Repeated rigid observed source core before sampling: '+str(key)+'; qualify broader source use and structural adaptation')
        complete_sources.add(key)
    if require_distinct_observed_units and retained is not None:
        prior_records=retained['placements'] if isinstance(retained,dict) else retained
        for record in prior_records:admit_complete(record)
        complete_sources.clear()
    base=np.asarray(base_m);free=np.asarray(allowed);dx=np.asarray(east_step_m,float);dy=float(north_step_m)
    if base.ndim!=2 or free.shape!=base.shape or free.dtype.kind!='b' or not free.any() or not np.isfinite(base).all():raise ValueError('Target field/support')
    h,w=base.shape
    if dx.shape!=(h,) or np.any(dx<=0) or not np.isfinite(dx).all() or dy<=0:raise ValueError('Physical target spacing')
    if free[:2].any() or free[-2:].any() or free[:,:2].any() or free[:,-2:].any():raise ValueError('Sampling read stencil missing')
    if not 7<=len(banks)<=15 or len({b['id'] for b in banks})!=len(banks):raise ValueError('Per-subclass varied bank missing')
    centres=np.asarray(primary_centres_yx,int)
    if centres.shape!=(len(banks),2):raise ValueError('One primary comparison placement per reference required')
    owner=np.zeros(base.shape,np.int32);core_owner=np.zeros(base.shape,np.int32);strength=np.full(base.shape,-1.,np.float32)
    texture=np.zeros(base.shape,float);differences=np.zeros((4,h,w),float);spatial=[];pool=[];uses=np.zeros(len(banks),np.int64);source_data=[]
    rng=SS.rng(SEED,'earth-observed-connected-placement',feature_key)
    rotations=[np.array(v,int) for v in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    for bi,bank in enumerate(banks):
        z=np.asarray(bank['height_m']);e=np.asarray(bank['eligible']);o=np.asarray(bank['observed']);labels=np.asarray(bank['labels'])
        if z.ndim!=2 or e.shape!=z.shape or o.shape!=z.shape or labels.shape!=z.shape or e.dtype.kind!='b' or o.dtype.kind!='b' or np.any(o&~e) or not np.isfinite(z).all() or bank['step_m']!=25.:raise ValueError('Registered observed source bank')
        safe=ndimage.binary_erosion(o,np.ones((5,5),bool));distance=ndimage.distance_transform_edt(o).astype(np.float32)*25.
        source_data.append((z,e,o,labels,safe,distance));spatial.append(np.zeros(z.shape,np.uint32))
        label_counts=np.bincount(labels.ravel())
        seen=set()
        for context in bank['contexts']:
            label=int(context['label']);a,b,c,d=map(int,context['bbox_yxyx']);key=(label,a,b,c,d)
            if key in seen:continue
            seen.add(key)
            if min(a,c)<0 or b>z.shape[0] or d>z.shape[1]:raise ValueError('Context outside registered source frame')
            core=labels[a:b,c:d]==label
            if not core.any() or not safe[a:b,c:d][core].all():raise ValueError('Connected core observation support incomplete')
            if int(label_counts[label])!=int(core.sum()):raise ValueError('Truncated source core')
            if ndimage.label(core,np.ones((3,3),bool))[1]!=1:raise ValueError('Source core disconnected')
            obs=o[a:b,c:d];zz=z[a:b,c:d];ex=obs[:,:-1]&obs[:,1:];ey=obs[:-1]&obs[1:]
            slope=np.array([float(np.diff(zz.astype(float),axis=1)[ex].mean())/25.,-float(np.diff(zz.astype(float),axis=0)[ey].mean())/25.])
            pool.append(dict(bank_index=bi,label=label,bbox=[a,b,c,d],core_cells=int(core.sum()),mean=float(zz[obs].mean()),slope=slope,core_area_km2=float(context['branch_area_km2']),uses=0))
    if not pool:raise ValueError('No complete observed source contexts')
    capacities=[int(b['observed'].sum()) for b in banks]
    loader=None
    if isinstance(retained,dict):
        loader=retained['sample_loader'];retained=retained['placements']
        if not callable(loader):raise ValueError('Verified sample loader required')
    resume=[] if retained is None else retained
    if not isinstance(resume,list):raise ValueError("Observed replay requires recorded selections")
    records=[]
    def geometry(unit,quarter,point,shift,context_only=False,context_point=None):
        a,b,c,d=unit['bbox'];sh,sw=b-a,d-c;r=rotations[quarter]
        th,tw=(sh,sw) if quarter%2==0 else (sw,sh)
        ry=int(np.floor((th-5)*25.*.5/dy));rx=int(np.floor((tw-5)*25.*.5/float(dx.max())))
        if min(ry,rx)<2 or 2*ry+5>h or 2*rx+5>w:return None
        cy=int(np.clip(point[0]+shift[0]*ry,ry+2,h-ry-3));cx=int(np.clip(point[1]+shift[1]*rx,rx+2,w-rx-3))
        y0,y1,x0,x1=cy-ry,cy+ry+1,cx-rx,cx+rx+1;sl=np.s_[y0:y1,x0:x1]
        yy=np.arange(y0,y1)[:,None];xx=np.arange(x0,x1)[None,:]
        xy=np.stack((np.broadcast_to(xx-cx,(y1-y0,x1-x0))*dx[y0:y1,None],np.broadcast_to(-(yy-cy)*dy,(y1-y0,x1-x0))),-1)
        mapped=xy@r.T+np.array([(sw-1)*12.5,-(sh-1)*12.5]);sy=np.rint(-mapped[:,:,1]/25.).astype(int);sx=np.rint(mapped[:,:,0]/25.).astype(int)
        if min(sy.min(),sx.min())<0 or sy.max()>=sh or sx.max()>=sw:return None
        z,e,o,labels,safe,distance=source_data[unit['bank_index']];known=safe[a:b,c:d][sy,sx]&free[sl];core=(labels[a:b,c:d][sy,sx]==unit['label'])
        if context_only:
            # A numerical crop cannot require a second complete source core.
            # Only surrounding observed context contributes; earlier complete
            # cores remain exact. This is NOT complete receiving-bank evidence.
            admission=point if context_point is None else context_point
            if min(admission[0]-2,h-3-admission[0])>ry and min(admission[1]-2,w-3-admission[1])>rx:return None
            core=np.zeros(core.shape,bool)
        else:
            if not core.any() or not free[sl][core].all() or not known[core].all() or np.any(core_owner[sl][core]):return None
            if ndimage.label(core,np.ones((3,3),bool))[1]!=1:return None
        quality=np.minimum(distance[a:b,c:d][sy,sx],np.minimum.reduce([np.broadcast_to((yy-y0+1)*dy,known.shape),np.broadcast_to((y1-yy)*dy,known.shape),np.broadcast_to((xx-x0+1)*dx[y0:y1,None],known.shape),np.broadcast_to((x1-xx)*dx[y0:y1,None],known.shape)]))
        take=known&(core|(core_owner[sl]==0)&(quality>strength[sl]))
        return cy,cx,sl,known,core,quality,take,sy,sx
    while True:
        primary=len(records)<len(banks)
        if primary:
            bi=len(records);candidates=[u for u in pool if u['bank_index']==bi and u['label']==int(banks[bi]['primary_label'])];point=centres[bi]
        else:
            missing=free&(owner==0)
            if not missing.any():break
            point=np.array(divmod(int(missing.argmax()),w));candidates=pool
            del missing
        replaying=len(records)<len(resume)
        if replaying:
            prior=resume[len(records)]
            units=[u for u in pool if u['bank_index']==prior['bank_index'] and u['label']==prior['source_label'] and u['bbox']==prior['source_window_yxyx']]
            if len(units)!=1:raise ValueError('Replay source identity changed')
            unit=units[0];quarter=prior['quarter_turn'];geom=geometry(unit,quarter,prior['centre_yx'],(0,0),not prior['complete_core'],context_point=point)
            if geom is None:raise ValueError('Replay source ownership changed')
            if [geom[2][0].start,geom[2][0].stop,geom[2][1].start,geom[2][1].stop]!=prior['bbox_yxyx']:raise ValueError('Replay geometry changed')
            rng.bit_generator.state=prior['rng_state_after_selection'];chosen=(unit,quarter,geom)
        else:
            # Scores include real repeated exposure across overlapping source units.
            integrals=[np.pad(v.astype(np.uint64),((1,0),(1,0))).cumsum(0).cumsum(1) for v in spatial]
            def rank(u):
                a,b,c,d=u['bbox'];ii=integrals[u['bank_index']];exposure=(int(ii[b,d])-int(ii[a,d])-int(ii[b,c])+int(ii[a,c]))/((b-a)*(d-c))
                return u['uses'],exposure,uses[u['bank_index']]/max(1,capacities[u['bank_index']]),-u['core_cells']
            candidates=sorted(candidates,key=rank);chosen=None
            shifts=((0,0),) if primary else ((1,1),(1,-1),(-1,1),(-1,-1),(0,0))
            for unit in candidates:
                # Coarse regional slope is a preference, never a fixed receiver path.
                py,px=np.clip(point,[1,1],[h-2,w-2]);target_slope=np.array([(base[py,px+1]-base[py,px-1])/(2*dx[py]),-(base[py+1,px]-base[py-1,px])/(2*dy)])
                order=sorted(range(4),key=lambda q:(float(np.sum((rotations[q].T@unit['slope']-target_slope)**2)),float(rng.random())))
                for quarter in order:
                    for shift in shifts:
                        geom=geometry(unit,quarter,point,shift)
                        if geom is None:continue
                        cy,cx,sl,known,core,quality,take,sy,sx=geom
                        if not primary:
                            iy,ix=point-[sl[0].start,sl[1].start]
                            if not(0<=iy<known.shape[0] and 0<=ix<known.shape[1] and take[iy,ix]):continue
                        chosen=(unit,quarter,geom);break
                    if chosen is not None:break
                if chosen is not None:break
            if chosen is None and not primary:
                for unit in candidates:
                    for quarter in range(4):
                        for shift in shifts:
                            geom=geometry(unit,quarter,point,shift,context_only=True)
                            if geom is None:continue
                            iy,ix=point-[geom[2][0].start,geom[2][1].start]
                            if 0<=iy<geom[3].shape[0] and 0<=ix<geom[3].shape[1] and geom[6][iy,ix]:chosen=(unit,quarter,geom);break
                        if chosen is not None:break
                    if chosen is not None:break
            if chosen is None:raise ValueError('Observed placement remains unsupported at '+str(point.tolist())+'; no interior clipping or Earth infill permitted')
        unit,quarter,geom=chosen;cy,cx,sl,known,core,quality,take,sy,sx=geom;bi=unit['bank_index'];a,b,c,d=unit['bbox'];z,e,o,labels,safe,distance=source_data[bi]
        if require_distinct_observed_units:admit_complete(dict(complete_core=bool(core.any()),reference_id=banks[bi]['id'],source_label=unit['label']))
        y0,y1=sl[0].start,sl[0].stop;x0,x1=sl[1].start,sl[1].stop;yy=np.arange(y0-2,y1+2)[:,None];xx=np.arange(x0-2,x1+2)[None,:]
        xy=np.stack((np.broadcast_to(xx-cx,(len(yy),xx.shape[1]))*dx[y0-2:y1+2,None],np.broadcast_to(-(yy-cy)*dy,(len(yy),xx.shape[1]))),-1)
        mapped=xy@rotations[quarter].T+np.array([(d-c-1)*12.5,-(b-a-1)*12.5])
        if replaying and loader is not None:
            sampled,sampling=loader(prior)
            if sampled.shape!=(y1-y0+2,x1-x0+2) or sampled.dtype!=np.float64 or sampling!=prior['sampling']:raise ValueError('Retained sampled payload/receipt changed')
        else:
            sampled,sampling=sample_earth_cell_means(z[a:b,c:d],25.,o[a:b,c:d],xy,mapped,allow_unobserved=True,structured_rows=True)
        good=np.isfinite(sampled);complete=good[1:-1,1:-1]&good[:-2,1:-1]&good[2:,1:-1]&good[1:-1,:-2]&good[1:-1,2:]
        if not complete[take].all():raise ValueError('Conservative placement footprint failed exact sampler support')
        uid=len(records)+1;owner[sl][take]=uid;strength[sl][take]=quality[take];core_owner[sl][core]=uid
        texture[sl][take]=(sampled[1:-1,1:-1]-unit['mean'])[take]
        grad=(sampled[1:-1,2:]-sampled[1:-1,1:-1],sampled[1:-1,1:-1]-sampled[1:-1,:-2],sampled[2:,1:-1]-sampled[1:-1,1:-1],sampled[1:-1,1:-1]-sampled[:-2,1:-1])
        for k,value in enumerate(grad):differences[k][sl][take]=value[take]
        np.add.at(spatial[bi],(sy[take]+a,sx[take]+c),1);uses[bi]+=int(take.sum());unit['uses']+=1
        record=dict(unit_id=uid,reference_id=banks[bi]['id'],bank_index=bi,source_label=unit['label'],source_window_yxyx=unit['bbox'],source_window_yx=[a,c],centre_yx=[cy,cx],bbox_yxyx=[y0,y1,x0,x1],quarter_turn=quarter,complete_core=bool(core.any()),primary_comparison=primary,core_cells=int(core.sum()),core_area_km2=unit['core_area_km2'],new_or_replaced_guidance_cells=int(take.sum()),sampling=sampling,source_mean_m=unit['mean'])
        if replaying:
            for key,value in record.items():
                if value!=prior[key]:raise ValueError('Replay record changed: '+key)
        records.append(record)
        if placement_observer is not None:
            import copy
            observed=copy.deepcopy(record);observed['rng_state_after_selection']=copy.deepcopy(rng.bit_generator.state);placement_observer(observed,sampled.copy())
        if len(records)>=np.iinfo(owner.dtype).max:raise ValueError('Placement identity capacity')
    if np.any(free&(owner==0)) or np.any(owner[~free]) or not np.array_equal(owner[core_owner>0],core_owner[core_owner>0]):raise ValueError('Source coverage/core preservation failure')
    gx=np.diff(base.astype(float),axis=1);gy=np.diff(base.astype(float),axis=0);ex=free[:,:-1]&free[:,1:];ey=free[:-1]&free[1:]
    gx[ex]+=(.5*(differences[0,:,:-1]+differences[1,:,1:]))[ex];gy[ey]+=(.5*(differences[2,:-1]+differences[3,1:]))[ey]
    if not np.isfinite(gx).all() or not np.isfinite(gy).all():raise ValueError('Unobserved guidance reached target gradients')
    return dict(context_owner=owner,core_owner=core_owner,source_texture_m=texture,east_difference_m=gx,south_difference_m=gy),dict(status='OBSERVED_CONNECTED_TARGET_GUIDANCE_NOT_TERRAIN',placements=records,allowed_cells=int(free.sum()),unsupported_cells=0,core_cells=int((core_owner>0).sum()),primary_cores=len(banks),censored_boundary_contexts=sum(not r['complete_core'] for r in records),replayed_placements=len(resume),source_spatial_uses=[dict(reference_id=banks[i]['id'],used_support_cells=int((v>0).sum()),reused_support_cells=int((v>1).sum()),maximum_use=int(v.max())) for i,v in enumerate(spatial)],per_reference_placements={b['id']:sum(p['bank_index']==i for p in records) for i,b in enumerate(banks)},limitations=['Connected input cores are not fixed terrain in the Cëaroi fit.','Exact source observation coverage is not a natural-join, drainage or novelty certificate.','Raw mixed-source height offsets must not be treated as a bed; integrate qualified gradients through the existing solver.','Final source-copy/repetition and district-level detail comparisons remain required.'])

def prepare_distinct_earth_target_neighbourhoods(base_m, allowed, banks, east_step_m,
                                      north_step_m, primary_centres_yx, feature_key, retained=None, regional_bed_m=None, refresh_mutable_source_gradients=False, bounded_cover=False, placement_observer=None, source_reuse_policy='binary', observed_contexts=False, require_distinct_observed_units=False):
    """Physical whole-neighbourhood gradients on actual target ownership.

    ALL terrain families need 7-15 qualified varied GIS/image examples before
    and after shaping. Whole landscape cores outrank overlap context. Narrow
    boundary contexts are explicitly censored, never called complete landforms.
    Repeated donor use remains disclosed input evidence; scalar fitting and
    actual no-copy/repetition/fidelity review must precede terrain admission.
    """
    if type(observed_contexts) is not bool:raise ValueError('Explicit observation placement policy')
    if type(require_distinct_observed_units) is not bool or (require_distinct_observed_units and not observed_contexts):raise ValueError('Distinct observed units require observed placement')
    if observed_contexts:
        if refresh_mutable_source_gradients:raise ValueError('Observed replay retains its qualified source gradients')
        return _prepare_observed_earth_neighbourhoods(base_m,allowed,banks,east_step_m,north_step_m,primary_centres_yx,feature_key,placement_observer,retained,require_distinct_observed_units)
    banks=_earth_terrain_source_banks(banks)
    base=np.asarray(base_m);free=np.asarray(allowed);dx=np.asarray(east_step_m,float)
    if base.shape!=free.shape or free.dtype.kind!='b' or not free.any():raise ValueError('Target ownership')
    h,w=base.shape;dy=float(north_step_m)
    if dx.shape!=(h,) or not np.isfinite(dx).all() or np.any(dx<=0) or dy<=0:raise ValueError('Physical target spacing')
    if not 7<=len(banks)<=15 or len({b['id'] for b in banks})!=len(banks):raise ValueError('7-15 source bank required')
    centres=np.asarray(primary_centres_yx,int)
    if centres.shape!=(len(banks),2):raise ValueError('One complete landscape core per reference required')
    # ALL terrain subclasses start/finish with 7-15 qualified fine GIS and
    # imagery comparisons. Retained placement is not novelty/transition approval.
    # Preserve accepted cores and original transforms; no fade to coarse terrain.
    if type(refresh_mutable_source_gradients) is not bool:
        raise ValueError('Source-gradient refresh must be boolean')
    if refresh_mutable_source_gradients and retained is None:
        raise ValueError('Source-gradient refresh requires retained placements and regional bed')
    if source_reuse_policy not in ('binary','frequency_area'):raise ValueError('Unknown source reuse policy')
    # ALL terrain subclasses require 7-15 varied qualified GIS/imagery sources
    # and final connected-morphology/no-copy comparisons. Frequency-aware
    # selection reduces concentration; it does not certify geographic variety.
    prior_owner=None;domain=free
    if retained is not None:
        prior_owner=np.asarray(retained['context_owner'])
        prior_core=np.asarray(retained['core_owner'])
        bed=np.asarray(regional_bed_m)
        if prior_owner.shape!=base.shape or prior_core.shape!=base.shape or bed.shape!=base.shape:raise ValueError('Retained context registration')
        if np.any(free&(prior_core>0)):raise ValueError('Accepted cores must remain fixed')
        if not np.isfinite(bed).all():raise ValueError('Qualified regional bed required')
        domain=free|(prior_owner>0)
    from scipy.signal import fftconvolve
    if any(b['step_m']!=banks[0]['step_m'] for b in banks):raise ValueError('Common sampled bank spacing required')
    sh=sw=240;step=float(banks[0]['step_m'])
    if step!=25. or any(min(b['height_m'].shape)<240 for b in banks):raise ValueError('Approved physical source support required')
    # ALL terrain subclasses retain 7-15 qualified GIS/image references,
    # connected morphology and no-copy checks before/after shaping. Source
    # rectangles are read context, not permission to consume excluded cells.
    masked=any('eligible' in b for b in banks)
    if masked and not all('eligible' in b for b in banks):raise ValueError('Incomplete approved source-mask inventory')
    admissible=[_earth_eligible_source_windows(b['eligible'],b['height_m'].shape,(sh,sw)) for b in banks] if masked else None
    capacities=[int(np.sum(b['eligible'])) for b in banks] if masked else [b['height_m'].size for b in banks]
    core_m=1800. # Previously qualified 3.6-km whole-context core; no new tuning.
    support_m=(min(sh,sw)-5)*step*.5
    ry=int(np.floor(support_m/dy));rx=int(np.floor(support_m/dx.max()))
    if min(ry,rx)<2:raise ValueError('Insufficient source derivative support')
    core_owner=np.zeros(base.shape,np.int16);coverage=np.zeros(base.shape,bool);records=[]
    def add(cy,cx,primary):
        cy,cx=int(cy),int(cx);uid=len(records)+1;y0,y1=cy-ry,cy+ry+1;x0,x1=cx-rx,cx+rx+1
        if y0<2 or x0<2 or y1>h-2 or x1>w-2:raise ValueError('Source/context support leaves acquired target')
        if primary:
            ys=np.arange(y0,y1)[:,None];xs=np.arange(x0,x1)[None,:]
            core=(abs((ys-cy)*dy)<=core_m)&(abs((xs-cx)*dx[y0:y1,None])<=core_m)
            if not free[y0:y1,x0:x1][core].all() or np.any(core_owner[y0:y1,x0:x1][core]):raise ValueError('Truncated or overlapping primary core')
            core_owner[y0:y1,x0:x1][core]=uid
        coverage[y0:y1,x0:x1]|=free[y0:y1,x0:x1]
        records.append(dict(unit_id=uid,centre_yx=[cy,cx],bbox_yxyx=[y0,y1,x0,x1],complete_core=bool(primary)))
    retained_count=0
    if retained is None:
        for cy,cx in centres:add(cy,cx,True)
    else:
        import copy
        records=copy.deepcopy(retained['placements']);retained_count=len(records)
        if [r['unit_id'] for r in records]!=list(range(1,retained_count+1)):raise ValueError('Retained source identities')
        core_owner=prior_core.copy();coverage=prior_owner>0
        for record in records:
            y0,y1,x0,x1=record['bbox_yxyx'];coverage[y0:y1,x0:x1]|=free[y0:y1,x0:x1]
        if not np.array_equal(prior_owner[core_owner>0],core_owner[core_owner>0]):raise ValueError('Accepted core ownership')
    if placement_observer is not None and not callable(placement_observer):raise ValueError('Placement observer must be callable')
    if type(bounded_cover) is not bool:raise ValueError('Bounded cover must be boolean')
    if bounded_cover:
        for cy,cx in _incremental_source_cover(free,coverage,ry,rx):add(cy,cx,False)
    else:
        while np.any(free&~coverage):
            # Existing complete window footprint; maximize newly supported samples,
            # not inscribed distance. Fixed terrain may supply sampling context but
            # never becomes editable. Integral counts are exact, no parameter sweep.
            missing=free&~coverage
            integral=np.pad(missing.astype(np.int64),((1,0),(1,0))).cumsum(0).cumsum(1)
            kh,kw=2*ry+1,2*rx+1
            counts=integral[kh:,kw:]-integral[:-kh,kw:]-integral[kh:,:-kw]+integral[:-kh,:-kw]
            counts[:2]=0;counts[-2:]=0;counts[:,:2]=0;counts[:,-2:]=0
            a,b=np.unravel_index(np.argmax(counts),counts.shape)
            if counts[a,b]<=0:raise ValueError('No acquired source window covers remaining target')
            add(a+ry,b+rx,False)
    owner=np.zeros(base.shape,np.int16) if retained is None else prior_owner.copy();best=np.full(base.shape,np.inf);texture=np.zeros(base.shape)
    # Resolve final target ownership first; only the retained donor footprint
    # counts toward source reuse. This is the same whole-core/nearest rule.
    for record in records:
        y0,y1,x0,x1=record['bbox_yxyx'];cy,cx=record['centre_yx'];uid=record['unit_id']
        sl=np.s_[y0:y1,x0:x1];ys=np.arange(y0,y1)[:,None];xs=np.arange(x0,x1)[None,:]
        distance=((ys-cy)*dy)**2+((xs-cx)*dx[y0:y1,None])**2
        take=free[sl]&((core_owner[sl]==uid)|((core_owner[sl]==0)&(distance<best[sl])))
        if retained is not None:take&=prior_owner[sl]==0
        owner[sl][take]=uid;best[sl][take]=distance[take]
    differences=np.zeros((4,h,w));uses=np.zeros(len(banks),int);used={}
    spatial=[np.zeros(b['height_m'].shape,np.uint16 if source_reuse_policy=='binary' else np.uint32) for b in banks]
    turns=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
    rng=SS.rng(SEED,'earth-distinct-source-placement',feature_key)
    for i,record in enumerate(records):
        y0,y1,x0,x1=record['bbox_yxyx'];cy,cx=record['centre_yx'];uid=i+1
        sl=np.s_[y0:y1,x0:x1];take=owner[sl]==uid
        choices=[i] if record['complete_core'] else range(len(banks))
        candidates=[];footprints=[]
        sy,sx=np.nonzero(take);ty=y0+sy;tx=x0+sx
        target=np.column_stack(((tx-cx)*dx[ty],-(ty-cy)*dy))
        local=base[sl].astype(float);tg=np.array([np.mean(np.diff(local,axis=1)/dx[y0:y1,None]),-np.mean(np.diff(local,axis=0))/dy])
        for quarter,r in enumerate(turns):
            mapped=target@r.T+np.array([(sw-1)*step*.5,-(sh-1)*step*.5])
            iy=np.rint(-mapped[:,1]/step).astype(int);ix=np.rint(mapped[:,0]/step).astype(int)
            if np.any(iy<1) or np.any(ix<1) or np.any(iy>=sh-1) or np.any(ix>=sw-1):raise ValueError('Retained source footprint leaves sampling collar')
            footprint=np.zeros((sh,sw),bool);footprint[iy,ix]=True
            # One-pixel expansion conservatively contains the physical target
            # sample polygons (cardinal pitch <=25m, rigid transform). It is a
            # reuse diagnostic, never a claim of exact area intersections.
            footprint=ndimage.binary_dilation(footprint,structure=np.ones((3,3),bool));footprints.append(footprint)
            for bi in choices:
                whole=np.asarray(banks[bi]['height_m'],float)
                if source_reuse_policy=='frequency_area':
                    overlap=_earth_source_reuse_exposure(spatial[bi],footprint)
                else:
                    overlap=np.rint(fftconvolve((spatial[bi]>0).astype(float),footprint[::-1,::-1],mode='valid')).astype(np.int64)
                permitted=admissible[bi] if masked else None
                if record['complete_core']:
                    oy,ox=map(int,banks[bi]['accepted_window_yx'])
                    if masked and (not (0<=oy<permitted.shape[0] and 0<=ox<permitted.shape[1]) or not permitted[oy,ox]):raise ValueError('Accepted source core leaves approved complete sampling support')
                else:
                    if masked:
                        if not permitted.any():continue
                        indices=np.flatnonzero(permitted&(overlap==overlap[permitted].min()))
                    else:indices=np.flatnonzero(overlap==overlap.min())
                    pick=int(indices[int(rng.integers(len(indices)))]);oy,ox=np.unravel_index(pick,overlap.shape)
                z=whole[oy:oy+sh,ox:ox+sw]
                if z.shape!=(sh,sw) or not np.isfinite(z).all():raise ValueError('Source window qualification')
                sg=np.array([np.mean(np.diff(z,axis=1))/step,-np.mean(np.diff(z,axis=0))/step])
                exposure=int(overlap[oy,ox]);capacity=capacities[bi]
                first=exposure/float(footprint.sum()) if source_reuse_policy=='frequency_area' else exposure
                second=uses[bi]/float(capacity) if source_reuse_policy=='frequency_area' else int(uses[bi])
                candidates.append((first,second,float(np.sum((r.T@sg-tg)**2)),float(rng.random()),bi,quarter,int(oy),int(ox)))
        if retained is not None and uid<=retained_count:
            bi=int(record['bank_index']);quarter=int(record['quarter_turn']);oy,ox=record['source_window_yx']
            footprint=footprints[quarter]
            overlap_cells=int(np.sum((spatial[bi][oy:oy+sh,ox:ox+sw]>0)&footprint))
            cost=float(record['physical_slope_mismatch'])
        else:
            if not candidates:raise ValueError('No approved complete source context for target window')
            overlap_cells,_,cost,_,bi,quarter,oy,ox=min(candidates)
        used[(bi,quarter)]=used.get((bi,quarter),0)+1;bank=banks[bi];z=np.asarray(bank['height_m'][oy:oy+sh,ox:ox+sw],float);r=turns[quarter]
        footprint=footprints[quarter]
        if masked:
            if not admissible[bi][oy,ox]:raise ValueError('Retained source context leaves approved footprint')
            record['approved_source_window_cells']=int(sh*sw)
            record['approved_source_capacity_cells']=capacities[bi]
        if source_reuse_policy=='frequency_area':
            previous=spatial[bi][oy:oy+sh,ox:ox+sw]
            overlap_cells=int(np.sum((previous>0)&footprint))
            record.update(source_reuse_policy=source_reuse_policy,
                source_prior_exposure_sum=int(np.sum(previous[footprint],dtype=np.uint64)),
                source_prior_exposure_mean=float(np.mean(previous[footprint])),
                target_area_to_source_capacity_before=float(uses[bi])/capacities[bi],
                eligible_source_cells=capacities[bi])
            if previous[footprint].max()==np.iinfo(previous.dtype).max:raise ValueError('Source reuse counter exhausted')
        spatial[bi][oy:oy+sh,ox:ox+sw]+=footprint
        record.update(source_window_yx=[oy,ox],source_reused_support_cells=overlap_cells,source_support_cells=int(footprint.sum()),source_full_shape=list(bank['height_m'].shape))
        rows=np.arange(y0-2,y1+2);cols=np.arange(x0-2,x1+2)
        xy=np.stack((np.broadcast_to(cols-cx,(len(rows),len(cols)))*dx[rows,None],np.broadcast_to(-(rows-cy)[:,None]*dy,(len(rows),len(cols)))),axis=-1)
        mapped=xy@r.T+np.array([(sw-1)*step*.5,-(sh-1)*step*.5])
        sampled,sampling=sample_earth_cell_means(z,step,np.ones(z.shape,bool),xy,mapped)
        if sampled.shape!=(y1-y0+2,x1-x0+2):raise ValueError('Sampling/collar registration')
        texture[sl][take]=(sampled[1:-1,1:-1]-np.mean(z))[take]
        grad=(sampled[1:-1,2:]-sampled[1:-1,1:-1],sampled[1:-1,1:-1]-sampled[1:-1,:-2],sampled[2:,1:-1]-sampled[1:-1,1:-1],sampled[1:-1,1:-1]-sampled[:-2,1:-1])
        for k,values in enumerate(grad):differences[k][sl][take]=values[take]
        uses[bi]+=int(take.sum());record.update(bank_index=bi,reference_id=bank['id'],quarter_turn=quarter,sampling=sampling,physical_slope_mismatch=cost)
        if placement_observer is not None:
            # Retain completed sampling, without changing placement or allowing
            # a callback to mutate the evolving source field. ALL subclasses
            # retain their 7-15 GIS/imagery and final fidelity/no-copy gates.
            import copy
            observed=copy.deepcopy(record)
            observed['rng_state_after_selection']=copy.deepcopy(rng.bit_generator.state)
            placement_observer(observed,sampled.copy())
    if np.any(domain&(owner==0)) or np.any(owner[~domain]):raise ValueError('Missing or excessive source ownership')
    if retained is not None and not np.array_equal(owner[prior_owner>0],prior_owner[prior_owner>0]):raise ValueError('Retained ownership changed')
    if not np.array_equal(owner[core_owner>0],core_owner[core_owner>0]):raise ValueError('Primary core stolen')
    gx=np.diff(base.astype(float),axis=1);gy=np.diff(base.astype(float),axis=0)
    ex=free[:,:-1]&free[:,1:];ey=free[:-1]&free[1:]
    gx[ex]+=(.5*(differences[0,:,:-1]+differences[1,:,1:]))[ex]
    gy[ey]+=(.5*(differences[2,:-1]+differences[3,1:]))[ey]
    if retained is not None:
        # Accepted old gradients are already detailed: never add source relief
        # twice. Continue native-derived gradients on NEW/SHARED edges only.
        gx=np.diff(base.astype(float),axis=1);gy=np.diff(base.astype(float),axis=0)
        ex=domain[:,:-1]&domain[:,1:]&((prior_owner[:,:-1]==0)|(prior_owner[:,1:]==0))
        ey=domain[:-1]&domain[1:]&((prior_owner[:-1]==0)|(prior_owner[1:]==0))
        if refresh_mutable_source_gradients:
            # ALL terrain families require 7-15 varied fine GIS/scientific-image
            # sources before/after shaping. Restore the qualified source signal
            # on mutable edges, not a second copy atop already fitted terrain.
            # The held cores and actual authored controls remain fixed values.
            ex|=domain[:,:-1]&domain[:,1:]&(free[:,:-1]|free[:,1:])
            ey|=domain[:-1]&domain[1:]&(free[:-1]|free[1:])
        gx[ex]=(np.diff(bed.astype(float),axis=1)+.5*(differences[0,:,:-1]+differences[1,:,1:]))[ex]
        gy[ey]=(np.diff(bed.astype(float),axis=0)+.5*(differences[2,:-1]+differences[3,1:]))[ey]
    return dict(context_owner=owner,core_owner=core_owner,source_texture_m=texture,east_difference_m=gx,south_difference_m=gy),dict(
        status='DISTINCT_SOURCE_TARGET_CONTEXT_NOT_TERRAIN',source_spatial_uses=[dict(reference_id=banks[i]['id'],used_support_cells=int(np.sum(v>0)),reused_support_cells=int(np.sum(v>1)),maximum_use=int(v.max())) for i,v in enumerate(spatial)],placements=records,allowed_cells=int(free.sum()),
        core_cells=int((core_owner>0).sum()),primary_cores=len(banks),unsupported_cells=0,
        retained_placement_count=retained_count,context_domain_cells=int(domain.sum()),
        per_reference_placements={b['id']:sum(p['bank_index']==i for p in records) for i,b in enumerate(banks)},
        source_orientation_uses=[dict(reference_id=banks[bi]['id'],quarter_turn=q,uses=n) for (bi,q),n in sorted(used.items())],
        repetition_gate='UNRESOLVED: actual integrated/fitted fields and overlap lineage required before candidate',
        limitations=['Secondary narrow/boundary contexts are not complete core landscapes.',
        'Distinct rotations do not establish absence of recognizable repetitions.',
        'Raw per-donor texture has datum jumps: use the integrated scalar, never this texture, to derive drainage.',
        'Actual fitted fidelity, fixed ports, seams and no-copy gates remain mandatory.'])



def prepare_holistic_earth_seed(base_m, valid, analysis_mask, banks, east_step_m,
                               north_step_m, feature_key, *, context_observer=None, bounded_allocation=False, placement_observer=None, source_reuse_policy='binary', observed_contexts=False):
    """One connected initial landscape; authored constraints supplied upstream.

    ALL terrain types/families/subclasses start and finish against 7-15 varied
    qualified high-fidelity GIS and scientific images. This seed is inspiration
    for the existing process engine, not a copied/final terrain acceptance.
    Generated demonstration cores are comparison windows, never fixed terrain.
    The two-sample outer ring is numerical boundary data only; the caller must
    prove upstream/process context and receiving obligations before evolution.
    """
    base=np.asarray(base_m);valid=np.asarray(valid);analysis=np.asarray(analysis_mask)
    if not valid.all() or analysis.shape!=base.shape or analysis.dtype.kind!='b':
        raise ValueError('Complete registered analysis/context required')
    h,w=base.shape;free=np.ones(base.shape,bool);free[:2]=False;free[-2:]=False;free[:,:2]=False;free[:,-2:]=False
    if np.any(analysis&~free):raise ValueError('Analysis touches numerical boundary')
    dx=np.asarray(east_step_m,float);dy=float(north_step_m)
    half_y=int(np.ceil(1800/dy))+1;half_x=int(np.ceil(1800/float(dx.min())))+1
    available=analysis.copy();centres=[]
    # Reuse complete-core geometry from whole_target_capacity; never shrink a
    # landform merely to fit a thin finger or lock its pixels in later carving.
    for index in range(len(banks)):
        fits=ndimage.minimum_filter(available.astype(np.uint8),size=(2*half_y+1,2*half_x+1),mode='constant')>0
        if not fits.any():raise ValueError('Analysis cannot represent all six complete reference windows')
        distance=ndimage.distance_transform_edt(available,sampling=(dy,float(dx.min())));distance[~fits]=-1
        cy,cx=np.unravel_index(np.argmax(distance),base.shape)
        available[cy-half_y:cy+half_y+1,cx-half_x:cx+half_x+1]=False
        centres.append([int(cy),int(cx)])
    if type(bounded_allocation) is not bool:raise ValueError('Bounded allocation must be boolean')
    arrays,context=prepare_distinct_earth_target_neighbourhoods(base,free,banks,dx,dy,centres,feature_key,bounded_cover=bounded_allocation,placement_observer=placement_observer,source_reuse_policy=source_reuse_policy,observed_contexts=observed_contexts)
    if context_observer is not None:context_observer(arrays,context,free)
    scalar,fit=join_earth_gradients(base.astype(float),valid,~free,arrays['east_difference_m'],arrays['south_difference_m'],
        (np.broadcast_to(np.array(1.),(h,w-1)) if bounded_allocation else np.ones((h,w-1))),
        (np.broadcast_to(np.array(1.),(h-1,w)) if bounded_allocation else np.ones((h-1,w))),
        rectangular_direct=True,rectangular_bounded=bounded_allocation)
    if not np.array_equal(scalar[~free],base[~free]):raise ValueError('Numerical boundary changed')
    arrays.update(seed_m=scalar,mutable=free,analysis=analysis)
    return arrays,dict(status='HOLISTIC_SEED_PENDING_CONTEXT_FIDELITY_AND_VISUAL_REVIEW',context=context,fit=fit,
        boundary_role='Two samples held only as numerical outer data; not authored features or approved final seam',
        generated_core_pixels_fixed=False,terrain_attempts=0,
        limitations=['No carving yet; first process step is counted as the candidate.',
        'Source reuse, raw/conditioned flow and boundary influence require independent checks.',
        'Context and initial-field review required before process evolution.'])



def order_earth_fit_options(options, feature_key, *, explicit_method=None):
    """Stable varied ordering of prequalified fit proposals, never approval.

    Production must offer varied short and extensive connections where feasible.
    Randomness cannot waive authored features, hydrology, GIS fidelity or budgets.
    A single eligible option does not demonstrate a varied production landscape.
    Callers still qualify each resulting field and audit the regional length mix.
    """
    rows=[dict(x) for x in options]
    ids=[x['id'] for x in rows]
    if not rows or len(set(ids))!=len(ids):raise ValueError('Unique fit options required')
    required=('authored_controls_clear','extent_within_approval','reference_coverage')
    eligible=sorted([x for x in rows if all(x.get(k) is True for k in required)],key=lambda x:x['id'])
    if not eligible:raise ValueError('No eligible preparation option')
    if any(not np.isfinite(x['connection_extent_m']) or x['connection_extent_m']<0 for x in eligible):
        raise ValueError('Measured physical connection extent required')
    key=('terrain-fit-variety-v1',feature_key)
    random=SS.rng(SEED,*key)
    order=random.permutation(len(eligible)).tolist()
    if explicit_method is not None:
        chosen=[i for i in order if eligible[i]['method']==explicit_method]
        if not chosen:raise ValueError('Explicit method not eligible')
        order=chosen+[i for i in order if i not in chosen]
    return [eligible[i] for i in order],dict(seed_schema=SS.SEED_SCHEMA,
        project_seed=SEED,feature_key=feature_key,realized_seed=SS.feature_seed(SEED,*key),
        explicit_method=explicit_method,production_mixture_verified=False,
        qualification='Preparation eligibility only; actual drainage/detail/novelty still required')


def prepare_earth_receiving_alignment(seed_m, analysis, authored_fixed, anchor_yx,
                                     receiving_height_m, east_step_m, north_step_m,
                                     reference_ids, *, clearance_m=0.):
    """Broad affine bed placement, preserving local second differences.

    ALL terrain types and subclasses start/finish against 7-15 varied qualified
    high-fidelity GIS examples and scientific imagery. No exact copying. Here
    six-source morphology must be checked before further shaping. This is not
    drainage admission: a feasible vertical bound does not prove a channel.
    Numerical frame edges may change; authored features may not be silently moved.
    See derivations/earth_receiving_alignment_v1.md for the derived inequality.
    """
    z=np.asarray(seed_m,dtype=float);a=np.asarray(analysis);fixed=np.asarray(authored_fixed)
    if z.ndim!=2 or a.shape!=z.shape or fixed.shape!=z.shape or a.dtype.kind!='b' or fixed.dtype.kind!='b':
        raise ValueError('Registered boolean support/control arrays required')
    if not a.any() or fixed.any() or not np.isfinite(z).all():
        raise ValueError('Finite complete field without unresolved authored-feature overlap required')
    if not 6<=len(set(reference_ids))<=12:raise ValueError('Per-subclass reference coverage missing')
    if not all(np.isfinite(x) for x in (receiving_height_m,east_step_m,north_step_m,clearance_m)) or min(east_step_m,north_step_m)<=0 or clearance_m<0:
        raise ValueError('Finite positive metric and nonnegative clearance required')
    h,w=z.shape;ay,ax=map(int,anchor_yx)
    if not (0<=ay<h and 0<=ax<w) or a[ay,ax]:raise ValueError('Receiving anchor outside analysis required')
    yy,xx=np.nonzero(a)
    vx=(xx.mean()-ax)*east_step_m;vy=(yy.mean()-ay)*north_step_m
    length=float(np.hypot(vx,vy))
    if length<=0:raise ValueError('Receiving direction undefined')
    ux,uy=vx/length,vy/length
    distance=(np.arange(w)[None,:]-ax)*east_step_m*ux+(np.arange(h)[:,None]-ay)*north_step_m*uy
    if np.min(distance[a])<=0:raise ValueError('Analysis straddles receiving plane; different fit needed')
    offset=float(receiving_height_m-z[ay,ax])
    required=(receiving_height_m+clearance_m-z[a]-offset)/distance[a]
    slope=max(0.,float(required.max()))
    correction=offset+slope*distance
    result=z+correction
    if np.min(result[a])<receiving_height_m+clearance_m-1e-10:raise ValueError('Receiving bound not met')
    return result,dict(status='ALIGNED_PLACEMENT_REQUIRES_DRAINAGE_AND_VISUAL_REVIEW',
        method='whole_bed_affine_profile',anchor_yx=[ay,ax],anchor_height_m=float(receiving_height_m),
        offset_m=offset,added_grade_m_per_m=slope,grade_direction_xy=[ux,uy],
        projected_analysis_distance_m=[float(distance[a].min()),float(distance[a].max())],
        connection_extent_m=float(np.max(np.hypot((xx-ax)*east_step_m,(yy-ay)*north_step_m))),
        correction_analysis_m_percentiles=np.percentile(correction[a],[0,50,100]).tolist(),
        correction_context_m_range=[float(correction.min()),float(correction.max())],
        minimum_analysis_height_m=float(result[a].min()),reference_ids=list(reference_ids),
        clearance_m=float(clearance_m),numerical_boundary_requalification_required=True,
        actual_drainage_qualified=False,relative_elevations_exact=False,
        explanation='Adds one broad plane; retains second differences, not absolute relief between distant points. No clipping or frame-shaped taper.')



@_earth_njit(cache=False)
def _earth_receiver_path_union(parent, roots, anchor):
    selected=np.zeros(len(parent),np.bool_);selected[anchor]=True
    for start in roots:
        node=start;steps=0
        while not selected[node]:
            selected[node]=True;node=parent[node];steps+=1
            if node<0 or steps>len(parent):raise ValueError('Unresolved receiving path')
    return selected


@_earth_njit(cache=False)
def _earth_receiver_profile(order,parent,selected,z,gyy,gxy,gyx,gxx,w,epsilon_m_per_m):
    distance=np.zeros(len(parent));step=np.zeros(len(parent))
    for i in range(len(order)-1,-1,-1):
        p=order[i];q=parent[p]
        if q>=0 and selected[p]:
            dy=q//w-p//w;dx=q%w-p%w
            step[p]=1000*np.hypot(dy*gyy[p]+dx*gyx[p],dy*gxy[p]+dx*gxx[p])
            distance[p]=distance[q]+step[p]
    return distance,step


@_earth_njit(cache=False)
def _earth_receiver_cut_envelope(order,parent,selected,z,step,epsilon_m_per_m):
    cap=z.copy()
    for p in order:
        q=parent[p]
        if q>=0 and selected[p]:
            cap[q]=min(cap[q],cap[p]-step[p]*epsilon_m_per_m)
    return cap


def prepare_earth_connected_bed(seed_m,analysis,authored_fixed,anchor_yx,metric,
                               reference_ids,*,checkpoint=None,maxiter=4000,receiving_first=False,profile_only=False):
    """Source-gradient continuation around cut-profile constraints.

    ALL terrain families/subclasses require 7-15 qualified varied fine GIS and
    scientific images before and after shaping, no exact copying, and actual
    morphology/topology review. This is a numerical initial-bed proposal, not
    physical erosion or drainage acceptance. The receiving datum stays exact.
    Numerical edges are not immutable geography; later context proof is required.
    """
    # All terrain subclasses require 7-15 qualified GIS/image comparisons.
    # A positive numeric descent is not a physical longitudinal profile. The
    # saved F83 witness flattens 55.8% of connecting edges, including 44.7 km
    # at epsilon. Keep diagnostics available; do not propagate this known
    # defect through the wide gradient fit or into an erosion candidate.
    if not profile_only:
        raise ValueError('Unqualified cut-only receiving profile: terrain solve blocked; '
                         'profile_only=True is diagnostic only. Repair source-based '
                         'longitudinal geometry before generating a connected bed.')
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    from numba import njit
    import l3_source_support_v23 as support
    import cearoi_route_v3 as route
    import l3_drainage_integrity_v9 as integrity
    z=np.asarray(seed_m,float);a=np.asarray(analysis);fixed=np.asarray(authored_fixed)
    if z.ndim!=2 or a.shape!=z.shape or fixed.shape!=z.shape or a.dtype.kind!='b' or fixed.dtype.kind!='b':raise ValueError('Registered masks required')
    if fixed.any() or not np.isfinite(z).all() or not a.any():raise ValueError('Unresolved authored overlap or invalid bed')
    if not 6<=len(set(reference_ids))<=12:raise ValueError('Reference coverage')
    h,w=z.shape;n=z.size;anchor=int(np.ravel_multi_index(tuple(anchor_yx),z.shape));height=float(z.ravel()[anchor])
    valid=np.ones(z.shape,bool);raw=support.raw_drainage_transfer(z,valid,metric)
    roots=np.unique(raw['terminals'][a]);minimum=min(float(z.ravel()[roots].min()),height)
    initial_alignment=None
    if receiving_first:
        # All terrain subclasses still require the six-to-twelve real GIS and
        # image comparisons. This numerical repair cannot clear those gates.
        support_mask=a.copy();support_mask.ravel()[roots]=True;support_mask.ravel()[anchor]=False
        z,initial_alignment=prepare_earth_receiving_alignment(z,support_mask,fixed,anchor_yx,height,
            abs(float(np.mean(metric['gxx'])))*1000,abs(float(np.mean(metric['gyy'])))*1000,
            reference_ids,clearance_m=float(np.spacing(height))*16)
        minimum=height

    # Do not make the coarse perimeter a cheap artificial channel. Only the
    # verified receiving endpoint is an edge port. Physical width is checked
    # on the resulting harmonically adapted bed, never equated to one cell.
    allowed=z>=minimum;allowed[[0,-1]]=False;allowed[:,[0,-1]]=False;allowed.ravel()[anchor]=True
    labels,count=ndimage.label(allowed,np.ones((3,3),bool));allowed=labels==labels.ravel()[anchor]
    if not allowed.ravel()[roots].all():raise ValueError('Actual source basin needs additional receiving context')
    ids=np.flatnonzero(allowed).astype(np.int32);lookup=np.full(n,-1,np.int32);lookup[ids]=np.arange(len(ids),dtype=np.int32)
    vectors={k:np.asarray(metric[k],float).ravel()*1000 for k in ('gyy','gxy','gyx','gxx')}
    area=abs(vectors['gxx']*vectors['gyy']-vectors['gxy']*vectors['gyx'])
    grid=np.arange(n,dtype=np.int32).reshape(z.shape);cut=np.maximum(z.ravel()-height,0.);rows=[];cols=[];costs=[]
    # Same physical volume proxy as source_guided_drainage_witness.
    for dy,dx in ((0,1),(1,-1),(1,0),(1,1)):
        p=grid[:h-dy,max(0,-dx):min(w,w-dx)].ravel();q=p+dy*w+dx;keep=allowed.ravel()[p]&allowed.ravel()[q];p=p[keep];q=q[keep]
        east=dy*(vectors['gyx'][p]+vectors['gyx'][q])*.5+dx*(vectors['gxx'][p]+vectors['gxx'][q])*.5
        north=dy*(vectors['gyy'][p]+vectors['gyy'][q])*.5+dx*(vectors['gxy'][p]+vectors['gxy'][q])*.5
        length=np.hypot(east,north);width=(np.sqrt(area[p])+np.sqrt(area[q]))*.5
        cost=(cut[p]+cut[q])*.5*length*width
        rows.extend((lookup[p],lookup[q]));cols.extend((lookup[q],lookup[p]));costs.extend((cost,cost))
    graph=coo_matrix((np.concatenate(costs),(np.concatenate(rows),np.concatenate(cols))),shape=(len(ids),len(ids))).tocsr()
    del rows,cols,costs
    cost_distance,local=dijkstra(graph,directed=True,indices=int(lookup[anchor]),return_predecessors=True)
    if not np.isfinite(cost_distance).all():raise ValueError('Disconnected receiving cost graph')
    del graph,cost_distance
    parent=np.full(n,-1,np.int64);moving=local>=0;parent[ids[moving]]=ids[local[moving]]
    selected=_earth_receiver_path_union(parent,roots,anchor)
    order,acyclic=njit(cache=False)(route.kahn_order.py_func)(parent,allowed.ravel())
    if not acyclic:raise ValueError('Receiving tree cycle')
    args=[np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
    epsilon=float(integrity.EPS_PER_KM)/1000.
    distance,steps=_earth_receiver_profile(order,parent,selected,z.ravel(),*args,w,epsilon)
    # Tiny existing numerical-grade allowance plus complete path support.
    # One broad plane raises any low receiving roots; no local flat fill.
    yy,xx=np.nonzero(a);ay,ax=map(int,anchor_yx)
    dx=float(np.mean(metric['gxx'])*1000);dy=float(np.mean(metric['gyy'])*1000)
    vx=(xx.mean()-ax)*dx;vy=(yy.mean()-ay)*dy;length=float(np.hypot(vx,vy));ux,uy=vx/length,vy/length
    projection=((np.arange(w)[None,:]-ax)*dx*ux+(np.arange(h)[:,None]-ay)*dy*uy).ravel()
    needed=selected.copy();needed[anchor]=False
    if np.any(projection[needed]<=0):raise ValueError('Receiving path straddles placement plane')
    required=height+epsilon*distance-z.ravel()
    slope=max(0.,float(np.max(required[needed]/projection[needed])))
    # One representable increment protects the derived inequality at the root.
    slope=float(np.nextafter(slope,np.inf));placed=z+slope*projection.reshape(z.shape)
    cap=_earth_receiver_cut_envelope(order,parent,selected,placed.ravel(),steps,epsilon)
    if cap[anchor]<height-1e-9:raise ValueError('Cut profile violates fixed receiver')
    cap[anchor]=height;held=selected.reshape(z.shape);base=placed.copy();base[held]=cap[selected]
    connected=np.flatnonzero(selected&(parent>=0));drops=base.ravel()[connected]-base.ravel()[parent[connected]]
    if np.any(drops<=0):raise ValueError('Proposed profile is not strictly descending')
    report=dict(status='CONNECTED_BED_PROPOSAL_NOT_PROCESS_ADMISSION',source_pit_roots=len(roots),profile_cells=int(selected.sum()),
        root_height_m=height,anchor_yx=list(anchor_yx),numerical_grade_m_per_km=epsilon*1000,
        extra_regional_grade_m_per_m=slope,profile_max_cut_m=float(np.max((placed-base)[held])),
        root_path_km_percentiles=(np.percentile(distance[roots],[0,50,95,100])/1000).tolist(),
        minimum_profile_drop_m=float(drops.min()),all_reference_ids=list(reference_ids),
        boundary_role='Only receiver fixed; numerical perimeter may adapt, and requires renewed context proof',
        limitations=['Cost graph and positive profile are not actual-bed drainage acceptance.','No geological age or erosion law is inferred from this preparation.','All six source morphology, lateral valley shape, changed boundaries and novelty remain gates.'])
    if receiving_first:report['initial_receiving_alignment']=initial_alignment
    if checkpoint is not None:checkpoint(dict(base_m=base,desired_m=placed,held=held,parent=parent.astype(np.int32)),report)
    if profile_only:
        report['status']='NUMERICAL_PROFILE_QUALIFICATION_ONLY_NO_TERRAIN'
        return None,report
    del raw,vectors,area,grid,cut,labels,ids,lookup,local,moving,cost,east,north,width,p,q,keep,args,distance,steps,projection,cap,selected,needed,required,connected,drops,parent,order,roots
    # Same gradient energy as the accepted join line. Lateral ground adapts
    # through the solved field; no one-cell cut is delivered as final terrain.
    result,fit=join_earth_gradients(base,valid,held,np.diff(placed,axis=1),np.diff(placed,axis=0),
        np.ones((h,w-1)),np.ones((h-1,w)),maxiter=maxiter)
    report['fit']=fit
    return result,report




def qualify_earth_longitudinal_profile(observed_m, receivers, edge_length_m,
                                      fixed, reference_ids, *, quantile,
                                      smoothing_k, grid_spacing_m,
                                      release_curvature=None, monotone=True,
                                      seconds_limit=30., junction_policy="center_release"):
    """Experimental CRS-inspired guide, NOT terrain or hydraulic admission.

    ALL terrain subclasses require7-15 varied fine GIS/image references at
    input AND output, connected landforms, authored controls and no-copy gates.
    Original bed bumps are observations, not proven errors. Monotone guidance
    is an explicit experiment, never a physical law for actual river beds.
    Known significant breaks can release curvature; no automated break erasure.
    See derivations/river_profile_qualification_20261107.md for equations/units.
    """
    import clarabel
    import importlib.metadata
    from collections import deque
    from scipy.sparse import coo_matrix,eye,hstack,vstack,block_diag,triu
    z=np.asarray(observed_m,float);r=np.asarray(receivers);length=np.asarray(edge_length_m,float)
    if z.ndim!=1 or len(z)<3 or r.shape!=z.shape or r.dtype.kind not in 'iu' or length.shape!=z.shape:raise ValueError('Profile registration')
    if junction_policy not in ('center_release','separate_reaches'):raise ValueError('Explicit qualified junction policy required')
    n=len(z);edges=np.flatnonzero(r>=0);roots=np.flatnonzero(r<0)
    if len(roots)!=1 or np.any(r[edges]>=n) or np.any(r[edges]==edges) or not np.isfinite(z).all():raise ValueError('One finite connected tree required')
    if not np.isfinite(length[edges]).all() or np.any(length[edges]<=0):raise ValueError('Positive metric edge lengths required')
    if not 6<=len(set(reference_ids))<=12:raise ValueError('Qualified varied reference bank required')
    if type(monotone) is not bool or not (0<quantile<1) or not np.isfinite(smoothing_k) or smoothing_k<0 or not np.isfinite(grid_spacing_m) or grid_spacing_m<=0:raise ValueError('Explicit finite profile policy required')
    if not np.isfinite(seconds_limit) or seconds_limit<=0:raise ValueError('Finite execution limit required')
    degree=np.bincount(r[edges],minlength=n);remaining=degree.copy();queue=deque(np.flatnonzero(degree==0).tolist());visited=0
    while queue:
        i=queue.popleft();visited+=1
        if r[i]>=0:
            remaining[r[i]]-=1
            if remaining[r[i]]==0:queue.append(int(r[i]))
    if visited!=n:raise ValueError('Profile cycle or disconnected component')
    held=np.array(sorted(fixed),dtype=np.int64)
    if not len(held) or np.any((held<0)|(held>=n)):raise ValueError('At least one explicit control required')
    values=np.array([fixed[int(i)] for i in held],float)
    if not np.isfinite(values).all():raise ValueError('Finite fixed controls required')
    release=np.zeros(n,bool) if release_curvature is None else np.asarray(release_curvature)
    if release.shape!=z.shape or release.dtype.kind!='b':raise ValueError('Explicit curvature-release mask required')
    # A1: unequal-step central second difference. Do not join derivatives
    # across confluences or an explicitly identified profile break.
    triplets=[(int(i),int(r[i]),int(r[r[i]])) for i in edges if r[r[i]]>=0 and degree[r[i]]==1 and not release[r[i]]]
    if junction_policy=='separate_reaches':
        # ALL subclasses require varied fine GIS/image comparisons. Separate
        # reaches may have different slopes. A derivative stencil touching a
        # shared junction must not force side-branch curvature onto the trunk.
        # These are soft-guide equations, not fixed terrain junction heights.
        breaks=release|(degree>1)
        triplets=[(i,j,k) for i,j,k in triplets if not(breaks[i] or breaks[j] or breaks[k])]
    rows=[];cols=[];data=[]
    for k,(i,j,l) in enumerate(triplets):
        a,b=length[i],length[j]
        rows.extend([k]*3);cols.extend([i,j,l]);data.extend([2/(a*(a+b)),-2/(a*b),2/(b*(a+b))])
    C=coo_matrix((data,(rows,cols)),shape=(len(triplets),n)).tocsc()
    scale=grid_spacing_m**2*smoothing_k*np.sqrt(n/max(1,len(triplets)))
    D=C*scale;H=(2*(D.T@D)).tocsc();I=eye(n,format='csc');Z=I*0
    # x=(height offset, positive residual, negative residual).
    # z = height + u - v; quantile loss tau*u+(1-tau)*v.
    origin=float(np.median(z));target=z-origin
    P=block_diag((H,Z,Z),format='csc');cost=np.r_[np.zeros(n),np.full(n,quantile),np.full(n,1-quantile)]
    F=coo_matrix((np.ones(len(held)),(np.arange(len(held)),held)),shape=(len(held),n)).tocsc()
    Aeq=vstack((hstack((I,I,-I)),hstack((F,F*0,F*0))),format='csc');beq=np.r_[target,values-origin]
    inequalities=[hstack((Z,-I,Z)),hstack((Z,Z,-I))]
    if monotone:
        G=coo_matrix((np.r_[-np.ones(len(edges)),np.ones(len(edges))],(np.r_[np.arange(len(edges)),np.arange(len(edges))],np.r_[edges,r[edges]])),shape=(len(edges),n)).tocsc()
        inequalities.append(hstack((G,G*0,G*0)))
    Aineq=vstack(inequalities,format='csc');A=vstack((Aeq,Aineq),format='csc');b=np.r_[beq,np.zeros(Aineq.shape[0])]
    if importlib.metadata.version('clarabel')!='0.11.1':raise ValueError('Unqualified solver version')
    settings=clarabel.DefaultSettings();settings.verbose=False;settings.max_threads=1;settings.time_limit=float(seconds_limit)
    settings.tol_gap_abs=1e-8;settings.tol_gap_rel=1e-9;settings.tol_feas=1e-9
    qp=clarabel.DefaultSolver(triu(P,format='csc'),cost,A,b,[clarabel.ZeroConeT(len(beq)),clarabel.NonnegativeConeT(Aineq.shape[0])],settings)
    solution=qp.solve()
    if solution.status!=clarabel.SolverStatus.Solved:raise RuntimeError('Unqualified profile solve: '+str(solution.status))
    x=np.asarray(solution.x);dual=np.asarray(solution.z);slack=np.asarray(solution.s);result=x[:n]+origin
    equality_error=float(np.max(np.abs(Aeq@x-beq)));violation=float(max(0.,np.max(Aineq@x)))
    stationarity=float(np.max(np.abs(P@x+cost+A.T@dual)));complementarity=float(np.max(np.abs(dual[len(beq):]*slack[len(beq):])))
    if max(equality_error,violation,stationarity,complementarity)>1e-5:raise RuntimeError('Independent KKT check failed')
    result[held]=values  # exact authored representation, after solver check
    residual=z-result;loss=float(np.sum(np.where(residual>=0,quantile*residual,(quantile-1)*residual)));roughness=float(np.sum((D@result)**2))
    return result,dict(status='EXPERIMENTAL_LONGITUDINAL_GUIDE_NOT_TERRAIN',quantile=float(quantile),smoothing_k=float(smoothing_k),monotone=monotone,
        curvature_rows=len(triplets),curvature_scale=scale,confluences=int((degree>1).sum()),released_nodes=int(release.sum()),junction_policy=junction_policy,
        objective=loss+roughness,quantile_loss=loss,roughness_cost=roughness,solver_objective=float(solution.obj_val),
        equality_error_m=equality_error,inequality_violation_m=violation,stationarity_residual=stationarity,complementarity_residual=complementarity,
        fixed_controls_exact=bool(np.array_equal(result[held],values)),iterations=int(solution.iterations),
        limitations=['A monotone guide is not proof that observed bed bumps are errors or that actual water drains.',
        'Curvature strength and quantile require source sensitivity and significant-break review.',
        'Surrounding banks, valleys, ridges, onward receiving context and novelty remain separate gates.'])

def fit_earth_receiving_profile(witness_m, desired_m, profile_mask, parents,
                                metric, guide_grade_m_per_m, guide_length_m,
                                reference_ids, *, seconds_limit=90., observer=None, height_objective=True):
    """Fit a numerical receiving profile to heights AND soft GIS slope guidance.

    ALL terrain families require 7-15 qualified varied GIS/image examples.
    Supplied course grades/lengths are source-supported numerical guidance,
    not minimum river slopes or geology. This returns profile samples only;
    full terrain morphology, actual drainage, no-copy and review gates remain.
    """
    from scipy.sparse import coo_matrix,diags
    z=np.asarray(witness_m,float);target=np.asarray(desired_m,float);mask=np.asarray(profile_mask)
    parent=np.asarray(parents).ravel();grade=np.asarray(guide_grade_m_per_m,float).ravel();support=np.asarray(guide_length_m,float).ravel()
    if z.ndim!=2 or target.shape!=z.shape or mask.shape!=z.shape or mask.dtype.kind!='b':raise ValueError('Profile registration')
    if parent.size!=z.size or parent.dtype.kind not in 'iu' or grade.size!=z.size or support.size!=z.size:raise ValueError('Profile graph/guidance registration')
    if not 6<=len(set(reference_ids))<=12:raise ValueError('Qualified reference IDs required')
    selected=np.flatnonzero(mask);roots=selected[parent[selected]<0]
    if len(roots)!=1 or not np.isfinite(z).all() or not np.isfinite(target[mask]).all():raise ValueError('One finite receiving profile required')
    ids=selected[parent[selected]>=0];q=parent[ids]
    if not len(ids) or np.any(q>=z.size) or not mask.ravel()[q].all():raise ValueError('Profile receiver outside support')
    if not np.isfinite(grade[selected]).all() or not np.isfinite(support[selected]).all() or np.any(grade[selected]<=0) or np.any(support[selected]<=0):raise ValueError('Positive finite measured guidance required')
    h,w=z.shape;dy=q//w-ids//w;dx=q%w-ids%w
    if np.any(np.maximum(abs(dy),abs(dx))!=1):raise ValueError('Profile receiver not adjacent')
    length=1000*np.hypot(dy*metric['gyy'].ravel()[ids]+dx*metric['gyx'].ravel()[ids],dy*metric['gxy'].ravel()[ids]+dx*metric['gxx'].ravel()[ids])
    if type(height_objective) is not bool:raise ValueError('Height objective selector must be boolean')
    if not height_objective:
        # ALL subclasses still need 7-15 GIS/image references and final
        # morphology comparison. These are initial conditions, never authored
        # channel constraints or a universal physical slope floor.
        import cearoi_route_v3 as route
        restricted=np.where(mask.ravel(),parent,-1)
        order,ok=_earth_njit(cache=False)(route.kahn_order.py_func)(restricted,mask.ravel())
        if not ok:raise ValueError('Receiving-profile cycle')
        steps=np.zeros(z.size);steps[ids]=length
        values=_earth_integrate_profile_guidance(order,restricted,z.ravel(),grade,steps)
        drops=values[ids]-values[q]
        if not np.all(drops>0) or values[roots[0]]!=z.ravel()[roots[0]]:raise ValueError('Reference-profile integration failed')
        return dict(indices=selected,height_m=values[selected]),dict(status='REFERENCE_GUIDED_INITIAL_PROFILE_NOT_TERRAIN',
            receiving_anchor_exact=True,profile_cells=len(selected),minimum_drop_m=float(drops.min()),
            reference_ids=list(reference_ids),grade_m_per_km_range=(1000*np.array([np.min(drops/length),np.max(drops/length)])).tolist(),
            height_objective=False,limitations=['Source-course means guide the regional profile, not final morphology.',
            'All internal profile points must be released during physical evolution; only authored/receiving obligations remain fixed.',
            'Full-surface detail, longitudinal shape, actual drainage, lateral context and novelty still require checks.'])
    area=abs(metric['gxx']*metric['gyy']-metric['gxy']*metric['gyx']).ravel();mass=area[ids]/np.mean(area[ids])
    lookup=np.full(z.size,-1,np.int64);lookup[ids]=np.arange(len(ids));qi=lookup[q];both=qi>=0;ii=np.arange(len(ids))
    # Same height objective as the diagnosed two-sided fit plus an edge-slope
    # prior. Measured course length defines its support, not an erosion age.
    edge_length=.5*(support[ids]+support[q]);guide_drop=.5*(grade[ids]+grade[q])*length
    weight=.5*(area[ids]+area[q])/np.mean(area[ids])*(edge_length/length)**2
    delta=guide_drop-(z.ravel()[ids]-z.ravel()[q]);rhs=mass*(target.ravel()[ids]-z.ravel()[ids])+weight*delta
    np.add.at(rhs,qi[both],-weight[both]*delta[both]);diagonal=mass+weight
    np.add.at(diagonal,qi[both],weight[both])
    matrix=coo_matrix((np.r_[diagonal,-weight[both],-weight[both]],(np.r_[ii,ii[both],qi[both]],np.r_[ii,qi[both],ii[both]])),shape=(len(ids),len(ids))).tocsr()
    objective_scale=float(diagonal.max());matrix=matrix/objective_scale;rhs=rhs/objective_scale
    held=~mask.copy();held.ravel()[roots]=True;valid=np.ones(z.shape,bool);edges=np.column_stack((ids,q))
    actual=z.ravel()[ids]-z.ravel()[q];drops=np.minimum(actual,length*1e-6)*np.nextafter(1.,0.)
    if np.any(drops<=2e-7):raise ValueError('Witness below numerical constraint uncertainty')
    correction,fit=_downhill_gradient_fit(matrix,rhs,np.zeros(len(ids)),z,valid,held,lookup,edges,drops,z,1e-7,2000,4000,
        quadratic_solver='clarabel',solver_time_limit_s=seconds_limit,observer=observer)
    result=z.ravel()[selected].copy();moving=lookup[selected]>=0;result[moving]+=correction[lookup[selected[moving]]]
    return dict(indices=selected,height_m=result),dict(status='SOFT_REFERENCE_PROFILE_NOT_TERRAIN',fit=fit,
        objective='Area-weighted height change plus measured-course-support-weighted slope residual; only numerical descent is a hard lower bound',
        uniform_objective_scale=objective_scale,reference_ids=list(reference_ids),guide_grade_m_per_km_range=(1000*np.array([grade[selected].min(),grade[selected].max()])).tolist(),
        guide_support_length_m_range=[float(support[selected].min()),float(support[selected].max())],
        limitations=['Length weighting is a numerical support choice, not a geological law or a calibrated basin-area scaling.',
        'No source mean is a hard slope floor; real profile forms and full 25-m landform fidelity require independent comparison.'])



@_earth_njit(cache=False)
def _earth_integrate_profile_guidance(order,parent,base,grade,steps):
    values=base.copy()
    for i in range(len(order)-1,-1,-1):
        p=order[i];q=parent[p]
        if q>=0:values[p]=values[q]+.5*(grade[p]+grade[q])*steps[p]
    return values


def extract_earth_valley_sections(height_m, eligible, path_yx, distance_m, step_m,
                                 *, half_width_m=1000., tangent_span_m=500., count=3):
    """Measured lateral guidance, never a prescribed terrain cross-section.

    ALL terrain families/subclasses start and finish with 7-15 varied qualified
    fine GIS examples and scientific imagery. Keep these raw sections varied;
    never replace source valleys with one averaged V, width or universal slope.
    Every sample's full bilinear stencil must stay within approved support.
    """
    from scipy.ndimage import map_coordinates
    z=np.asarray(height_m,float);mask=np.asarray(eligible);path=np.asarray(path_yx,float);d=np.asarray(distance_m,float)
    if z.ndim!=2 or mask.shape!=z.shape or mask.dtype.kind!='b' or path.shape!=(len(d),2):raise ValueError('Source section registration')
    if len(d)<3 or np.any(np.diff(d)<=0) or min(step_m,half_width_m,tangent_span_m)<=0 or count<1:raise ValueError('Source section scale/path')
    if not np.isfinite(z[mask]).all() or not np.isfinite(path).all():raise ValueError('Source section finite support')
    half=int(round(half_width_m/step_m));offsets=np.arange(-half,half+1)*step_m
    lo=np.maximum(d[0],d-tangent_span_m*.5);hi=np.minimum(d[-1],d+tangent_span_m*.5)
    tangent=np.column_stack([np.interp(hi,d,path[:,k])-np.interp(lo,d,path[:,k]) for k in (0,1)])
    length=np.linalg.norm(tangent,axis=1);normal=np.column_stack((-tangent[:,1],tangent[:,0]))/np.maximum(length[:,None],1e-30)
    points=path[:,None,:]+normal[:,None,:]*(offsets[None,:,None]/step_m)
    iy=np.floor(points[:,:,0]).astype(int);ix=np.floor(points[:,:,1]).astype(int)
    inside=(iy>=0)&(ix>=0)&(iy+1<z.shape[0])&(ix+1<z.shape[1]);cy=np.clip(iy,0,z.shape[0]-2);cx=np.clip(ix,0,z.shape[1]-2)
    for dy,dx in ((0,0),(0,1),(1,0),(1,1)):inside &= mask[cy+dy,cx+dx]
    candidates=np.flatnonzero(inside.all(axis=1)&(length>0));chosen=[]
    if len(candidates)<count:raise ValueError('Insufficient complete eligible source sections')
    for target in np.linspace(d[0],d[-1],count+2)[1:-1]:
        pool=candidates[~np.isin(candidates,chosen)]
        if chosen:pool=pool[np.min(abs(d[pool,None]-d[np.asarray(chosen)][None,:]),axis=1)>=half_width_m]
        if not len(pool):raise ValueError('Cannot provide separated reference sections within approved footprint')
        chosen.append(int(pool[np.argmin(abs(d[pool]-target))]))
    chosen=np.asarray(sorted(chosen));coords=points[chosen]
    values=map_coordinates(z,[coords[:,:,0],coords[:,:,1]],order=1,mode='nearest',prefilter=False)
    if not np.isfinite(values).all():raise ValueError('Nonfinite source cross-section')
    return dict(offset_m=offsets,section_yx=coords,height_m=values,course_distance_m=d[chosen],course_indices=chosen),dict(
        status='RAW_SOURCE_SECTIONS_REQUIRE_VISUAL_GUIDANCE_REVIEW',section_count=count,eligible_candidates=len(candidates),sample_spacing_m=float(step_m),
        width_m=float(offsets[-1]-offsets[0]),tangent_span_m=float(tangent_span_m),full_bilinear_support=True,
        limitations=['Original elevations; no depression filling or bank-profile regularization.',
        'Crossings can include adjacent tributaries, farms, DSM canopy or structures; imagery review is required.',
        'Widths and tangent spans describe extraction geometry, not universal shaping parameters.'])


def guarded_earth_forest_witness(base_m, desired_m, valid, free, receivers, bank_edges, minimum_edge_drop_m=None):
    """Existing forest feasibility with extra immutable-bank upper bounds.

    ALL terrain subclasses require 7-15 varied fine GIS and scientific-image
    comparisons before and after shaping. Boundary guards prevent actual
    unwanted captures; they do not certify natural morphology or authored fit.
    Never remove failing cells from the approved analysis to pass a gate.
    """
    from numba import njit
    import cearoi_route_v3 as route
    b=np.asarray(base_m,float);d=np.asarray(desired_m,float);v=np.asarray(valid);f=np.asarray(free);r=np.asarray(receivers);g=np.asarray(bank_edges)
    if g.ndim!=2 or g.shape[1]!=2 or g.dtype.kind not in 'iu' or not len(g):raise ValueError('Fixed-bank guards required')
    if np.any(g<0) or np.any(g>=b.size) or not v.ravel()[g].all() or f.ravel()[g[:,0]].any() or not f.ravel()[g[:,1]].all():raise ValueError('Guard must be fixed bank to editable neighbour')
    if np.any(np.maximum(abs(g[:,0]//b.shape[1]-g[:,1]//b.shape[1]),abs(g[:,0]%b.shape[1]-g[:,1]%b.shape[1]))!=1):raise ValueError('Guard non-neighbour')
    # Duplicated immutable values exist only in the numerical bound forest;
    # the physical terrain and QP retain their original unique cell IDs.
    n=b.size;bb=np.r_[b.ravel(),b.ravel()[g[:,0]]];dd=np.r_[d.ravel(),b.ravel()[g[:,0]]]
    ff=np.r_[f.ravel(),np.zeros(len(g),bool)];rr=np.r_[r.ravel(),g[:,1]];vv=np.r_[v.ravel(),np.ones(len(g),bool)]
    required=None
    if minimum_edge_drop_m is not None:
        value=np.asarray(minimum_edge_drop_m,dtype=float)
        if value.shape!=b.shape or not np.isfinite(value[v]).all() or np.any(value[v]<0):raise ValueError('Guarded physical drops')
        linked=np.flatnonzero(v.ravel()&(r.ravel()>=0))
        inactive=~(f.ravel()[linked]|f.ravel()[r.ravel()[linked]])
        if np.any(value.ravel()[linked[inactive]]!=0) or np.any(value[v&(r<0)]!=0):raise ValueError('Drop on held or terminal edge')
        required=np.r_[value.ravel(),np.zeros(len(g))]
    order,ok=njit(cache=False)(route.kahn_order.py_func)(rr,vv)
    if not ok:raise ValueError('Guard forest cycle')
    cap,room,worst,depth=_earth_forest_bounds(bb,ff,rr,order,0.,required)
    report=dict(status='FIXED_BANK_FEASIBILITY',guard_edges=len(g),fixed_headroom_m=float(room),worst_fixed_node=int(worst),maximum_free_path_edges=int(depth))
    if room<=0:return None,None,None,dict(report,status='FIXED_BANK_CONTEXT_INCOMPATIBLE')
    epsilon=min(1e-4,room/(4*(depth+2)))
    if epsilon<=64*np.finfo(float).eps*max(1.,float(np.max(abs(bb[vv])))):raise ValueError('Guard below numerical resolution')
    cap,room2,_,_=_earth_forest_bounds(bb,ff,rr,order,epsilon,required)
    if room2<0:raise ValueError('Guard strict bound')
    z=_earth_forest_reconstruct(bb,dd,ff,rr,order,cap,epsilon,required)[:n].reshape(b.shape)
    ids=np.flatnonzero(v.ravel()&(r.ravel()>=0));ids=ids[f.ravel()[ids]|f.ravel()[r.ravel()[ids]]]
    edges=np.unique(np.vstack((np.column_stack((ids,r.ravel()[ids])),g)),axis=0)
    actual=z.ravel()[edges[:,0]]-z.ravel()[edges[:,1]];drops=np.minimum(actual*.5,epsilon*.5)
    if required is not None:
        extra=np.where(r.ravel()[edges[:,0]]==edges[:,1],required[edges[:,0]],0.)
        drops=extra+np.minimum((actual-extra)*.5,epsilon*.5)
        if np.any(drops<extra) or np.any(actual<drops):raise ValueError('Physical guard drops not realized')
        report['required_edge_drops_preserved']=True
    if np.any(actual<=0) or not np.array_equal(z[~f],b[~f]):raise ValueError('Guard witness reconstruction')
    return z,edges,drops,dict(report,status='GUARDED_FOREST_FEASIBLE_NOT_TERRAIN',numerical_epsilon_m=epsilon)


def fit_local_earth_receiving(base_m, desired_m, obligation, valid, metric, anchor_yx,
                              reference_ids, bank_support_m, *, seconds_limit=120.,
                              checkpoint=None, observer=None, support_closure_steps=0, support_seed=None):
    """Repair actual side captures using complete local receiving continuations.

    ALL terrain families require 7-15 qualified fine GIS/imagery examples before
    and after shaping. Source gradients preserve banks and landforms; physical
    bank/profile comparisons remain required. The support span is not an imposed
    valley width. Never trim the obligation mask to hide an unresolved capture.
    """
    import l3_source_support_v23 as support
    b=np.asarray(base_m,float);d=np.asarray(desired_m,float);a=np.asarray(obligation);v=np.asarray(valid)
    if b.ndim!=2 or any(x.shape!=b.shape for x in (d,a,v)) or a.dtype.kind!='b' or v.dtype.kind!='b' or not v.all():raise ValueError('Complete registered local frame required')
    if not np.isfinite(b).all() or not np.isfinite(d).all() or not 6<=len(set(reference_ids))<=12 or bank_support_m<=0:raise ValueError('Finite terrain, reference coverage and measured support required')
    h,w=b.shape;anchor=int(np.ravel_multi_index(tuple(anchor_yx),b.shape));raw=support.raw_drainage_transfer(b,v,metric)
    good=raw['terminals']==anchor;bad=a&~good
    if not bad.any():return b.copy(),dict(status='LOCAL_RECEIVING_NULL_ALREADY_ROUTES',bad_before=0,free_cells=0)
    step_y=float(np.mean(np.hypot(metric['gyy'],metric['gyx']))*1000);step_x=float(np.mean(np.hypot(metric['gxy'],metric['gxx']))*1000)
    if type(support_closure_steps) is not int or support_closure_steps<0:raise ValueError('Finite support closure budget required')
    seeds=bad.copy() if support_seed is None else np.asarray(support_seed).copy()
    if seeds.shape!=b.shape or seeds.dtype.kind!='b':raise ValueError('Support seed registration')
    seeds|=bad
    free=ndimage.distance_transform_edt(~seeds,sampling=(step_y,step_x))<=bank_support_m
    if free[[0,-1],:].any() or free[:,[0,-1]].any():raise ValueError('Local bank support reaches frame edge; additional context must be qualified')
    rf=raw['receivers'].ravel();ff=free.ravel();ends=np.arange(b.size,dtype=np.int32);linked=np.flatnonzero((rf>=0)&~ff);ends[linked]=rf[linked]
    for _ in range(b.size.bit_length()+1):
        nxt=ends[ends]
        if np.array_equal(nxt,ends):break
        ends=nxt
    else:raise ValueError('Fixed continuation cycle')
    ids=np.flatnonzero(ff);lookup=np.full(b.size,-1,np.int32);lookup[ids]=np.arange(len(ids));yy,xx=np.divmod(ids,w);pairs=[];ports=[]
    for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
        q=ids+dy*w+dx;move=ff[q]
        if (dy>0 or dy==0 and dx>0) and move.any():pairs.append((ids[move],q[move],dy,dx))
        take=~move&(ends[q]==anchor)
        if take.any():ports.append(np.column_stack((ids[take],q[take])))
    if not ports:raise ValueError('No local verified fixed receiving continuation')
    ports=np.concatenate(ports);parent,tree=_earth_basin_spill_tree(d,free,metric,ids,lookup,0,pairs,ports=ports,fixed_base=b)
    combined=raw['receivers'].copy();combined.ravel()[ids]=parent
    y0,y1=int(yy.min()-1),int(yy.max()+2);x0,x1=int(xx.min()-1),int(xx.max()+2);sl=np.s_[y0:y1,x0:x1];bh,bw=b[sl].shape
    rr=combined[sl];ry,rx=np.divmod(np.maximum(rr,0),w);inside=(rr>=0)&(ry>=y0)&(ry<y1)&(rx>=x0)&(rx<x1);rc=np.where(inside,(ry-y0)*bw+rx-x0,-1)
    fc=free[sl];local_ids=np.flatnonzero(fc);outside_bad=~good[sl]&~fc;guards=[]
    for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
        q=local_ids+dy*bw+dx;take=outside_bad.ravel()[q]
        if take.any():guards.append(np.column_stack((q[take],local_ids[take])))
    if not guards:raise ValueError('Unexpected missing capture-bank guard')
    guards=np.unique(np.concatenate(guards),axis=0);vc=np.ones((bh,bw),bool)
    witness,edges,drops,proof=guarded_earth_forest_witness(b[sl],d[sl],vc,fc,rc,guards)
    report=dict(status='LOCAL_RECEIVING_PREFLIGHT',bad_before=int(bad.sum()),free_cells=int(free.sum()),ports=len(ports),guard_edges=len(guards),tree=tree,proof=proof,bbox_yxyx=[y0,y1,x0,x1],support_m=float(bank_support_m),reference_ids=list(reference_ids))
    if witness is None:
        if checkpoint:checkpoint({},report)
        if support_closure_steps:
            node=int(proof['worst_fixed_node'])
            if not 0<=node<bh*bw:raise ValueError('Limiting receiver outside physical crop')
            py,px=divmod(node,bw);py+=y0;px+=x0
            if free[py,px]:raise ValueError('Closure did not identify held receiving terrain')
            seeds[py,px]=True
            result,final=fit_local_earth_receiving(b,d,a,v,metric,anchor_yx,reference_ids,bank_support_m,
                seconds_limit=seconds_limit,checkpoint=checkpoint,observer=observer,
                support_closure_steps=support_closure_steps-1,support_seed=seeds)
            final.setdefault('support_closure',[]).insert(0,dict(released_receiver_yx=[py,px],fixed_headroom_m=proof['fixed_headroom_m'],previous_free_cells=int(free.sum())))
            return result,final
        raise ValueError('Local capture requires further receiving support: '+str(proof))
    if checkpoint:checkpoint(dict(base_m=b[sl],desired_m=d[sl],free=fc,edges=edges,drops=drops,witness_m=witness),report)
    fitted,fit=join_earth_gradients(b[sl],vc,~fc,np.diff(d[sl],axis=1),np.diff(d[sl],axis=0),np.ones((bh,bw-1)),np.ones((bh-1,bw)),
        drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_tol_m=min(1e-7,float(drops.min())/4),
        constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True,constraint_solver_time_limit_s=seconds_limit,
        constraint_observer=observer,fixed_bank_guards=True)
    result=b.copy();result[sl]=fitted;assert np.array_equal(result[~free],b[~free])
    actual=support.raw_drainage_transfer(result,v,metric);report.update(status='LOCAL_RECEIVING_RESULT_REQUIRES_INDEPENDENT_CHECKS',fit=fit,
        analysis_cells=int(a.sum()),actual_d8_at_anchor=int(np.sum(actual['terminals'][a]==anchor)),maximum_local_change_m=float(np.max(abs(fitted-b[sl]))),
        limitations=['Dinf, full receiving context, longitudinal/lateral morphology and source fidelity remain independent gates.','No exact source copy or final terrain acceptance implied.'])
    return result,report


def _bounded_rectangular_gradient_join(base, valid, fixed, east, south, ce, cs, rtol, atol):
    """Same unit-weight Dirichlet least-squares fit, using bounded stencils.

    ALL terrain families require 7-15 varied qualified fine GIS/imagery
    references before shaping and after saved-output readback. This numerical
    allocation change supplies no bank, morphology, drainage or novelty proof.
    """
    from scipy.fft import dstn,idstn
    h,w=base.shape
    if not valid.all():raise ValueError('Rectangular direct path is all-valid only')
    free=~fixed
    m=int(np.count_nonzero(free))
    east=np.asarray(east);south=np.asarray(south);ce=np.asarray(ce);cs=np.asarray(cs)
    for g,c,shape in ((east,ce,(h,w-1)),(south,cs,(h-1,w))):
        if g.shape!=shape or c.shape!=shape:raise ValueError('Join edge registration')
        for y in range(0,shape[0],64):
            if not np.isfinite(g[y:y+64]).all() or not np.all(c[y:y+64]==1.):
                raise ValueError('Rectangular direct path requires finite differences/unit conductance')
    if not m:return base.copy(),dict(status='JOIN_NULL_NO_FREE_CELLS',iterations=0,free_cells=0)
    ry=np.flatnonzero(free.any(axis=1));rx=np.flatnonzero(free.any(axis=0))
    y0,y1=int(ry[0]),int(ry[-1]+1);x0,x1=int(rx[0]),int(rx[-1]+1)
    if y0<1 or x0<1 or y1>=h or x1>=w or m!=(y1-y0)*(x1-x0) or not free[y0:y1,x0:x1].all():
        raise ValueError('Rectangular direct path requires one interior rectangle')
    rh,rw=y1-y0,x1-x0
    rhs=np.empty((rh,rw),np.float64)
    # Incoming residuals minus outgoing residuals: exact normal equations.
    for a in range(y0,y1,64):
        b=min(a+64,y1);z=np.asarray(base[a:b,x0:x1],dtype=np.float64)
        r=rhs[a-y0:b-y0]
        r[:]=np.asarray(east[a:b,x0-1:x1-1],dtype=float)-(z-base[a:b,x0-1:x1-1])
        r-=np.asarray(east[a:b,x0:x1],dtype=float)-(base[a:b,x0+1:x1+1]-z)
        r+=np.asarray(south[a-1:b-1,x0:x1],dtype=float)-(z-base[a-1:b-1,x0:x1])
        r-=np.asarray(south[a:b,x0:x1],dtype=float)-(base[a+1:b+1,x0:x1]-z)
    correction=dstn(rhs,type=1,norm='ortho',workers=1)
    ey=2.-2.*np.cos(np.pi*np.arange(1,rh+1)/(rh+1))
    ex=2.-2.*np.cos(np.pi*np.arange(1,rw+1)/(rw+1))
    for a in range(0,rh,64):correction[a:a+64]/=ey[a:a+64,None]+ex[None,:]
    correction=idstn(correction,type=1,norm='ortho',workers=1,overwrite_x=True)
    # Independent of DST eigenvalues: five-point residual with zero correction
    # on every held neighbour; streaming avoids a second full-frame matrix.
    error2=rhs2=0.;maximum=0.
    for a in range(0,rh,64):
        b=min(a+64,rh);c=correction[a:b]
        if not np.isfinite(c).all():raise ValueError('Nonfinite rectangular solution')
        error=4.*c-rhs[a:b]
        error[:,1:]-=c[:,:-1];error[:,:-1]-=c[:,1:]
        if a: error-=correction[a-1:b-1]
        else: error[1:]-=correction[:b-1]
        if b<rh:error-=correction[a+1:b+1]
        else:error[:-1]-=correction[a+1:b]
        error2+=float(np.einsum('ij,ij->',error,error))
        rhs2+=float(np.einsum('ij,ij->',rhs[a:b],rhs[a:b]))
        maximum=max(maximum,float(np.max(np.abs(c))))
    limit=max(atol,rtol*np.sqrt(rhs2));residual=float(np.sqrt(error2))
    if residual>limit:raise ValueError('Source-gradient join failed convergence: '+str((residual,limit)))
    result=base.astype(np.float64,copy=True);result[y0:y1,x0:x1]+=correction
    del rhs,correction,free
    before=after=0.
    for axis,g in ((1,east),(0,south)):
        for a in range(0,g.shape[0],64):
            b=min(a+64,g.shape[0]);target=np.asarray(g[a:b],dtype=np.float64)
            if axis==1:
                original=np.asarray(base[a:b,1:],dtype=float)-base[a:b,:-1]-target
                final=result[a:b,1:]-result[a:b,:-1]-target
            else:
                original=np.asarray(base[a+1:b+1],dtype=float)-base[a:b]-target
                final=result[a+1:b+1]-result[a:b]-target
            before+=float(np.einsum('ij,ij->',original,original))
            after+=float(np.einsum('ij,ij->',final,final))
    return result,dict(status='SOURCE_GRADIENT_FIT_NOT_TERRAIN_ADMISSION',free_cells=m,
        edges=h*(w-1)+(h-1)*w,iterations=1,residual_l2=residual,residual_limit=float(limit),
        edge_error_energy_before=before,edge_error_energy_after=after,
        maximum_correction_m=maximum,held_values_exact=True,
        allocation='bounded rectangular stencils; no sparse matrix/flattened edge lists',
        limitations=['No physical erosion or material law.','No feature assignment, channel or outlet invented.',
        'Harmonic interior changes can alter slope and drainage; saved checks remain required.',
        'No bank, morphology, no-copy or full terrain admission.'])


def _incremental_source_cover(free, coverage, ry, rx):
    """Exact legacy greedy windows and row-major ties, with local updates.

    ALL terrain subclasses still need 7-15 varied GIS/imagery references and
    actual saved morphology/no-copy comparisons. Coverage is not fidelity.
    This yields centres only, with no changed geographic/source selection.
    """
    import heapq
    if free.shape!=coverage.shape or free.ndim!=2 or free.dtype.kind!='b' or coverage.dtype.kind!='b':
        raise ValueError('Source cover masks')
    if not isinstance(ry,int) or not isinstance(rx,int) or min(ry,rx)<1:raise ValueError('Source cover radii')
    kh,kw=2*ry+1,2*rx+1;h,w=free.shape
    if h<kh+4 or w<kw+4:raise ValueError('No acquired source window covers target')
    missing=free&~coverage
    if not missing.any():return
    integral=np.pad(missing.astype(np.int64),((1,0),(1,0)))
    np.cumsum(integral,axis=0,out=integral);np.cumsum(integral,axis=1,out=integral)
    counts=(integral[kh:,kw:]-integral[:-kh,kw:]-integral[kh:,:-kw]+integral[:-kh,:-kw]).astype(np.int32)
    del integral
    counts[:2]=0;counts[-2:]=0;counts[:,:2]=0;counts[:,-2:]=0
    ch,cw=counts.shape;block=256;nbx=(cw+block-1)//block;nby=(ch+block-1)//block
    versions=np.zeros(nbx*nby,np.int64);heap=[]
    def refresh(by,bx):
        key=by*nbx+bx;versions[key]+=1
        ya,xa=by*block,bx*block;part=counts[ya:min(ya+block,ch),xa:min(xa+block,cw)]
        yy,xx=np.unravel_index(np.argmax(part),part.shape);value=int(part[yy,xx])
        heapq.heappush(heap,(-value,(ya+yy)*cw+xa+xx,key,int(versions[key])))
    for by in range(nby):
        for bx in range(nbx):refresh(by,bx)
    remaining=int(missing.sum())
    while remaining:
        while True:
            minus,index,key,version=heapq.heappop(heap)
            if version==versions[key]:break
        if minus>=0:raise ValueError('No acquired source window covers remaining target')
        a,b=divmod(index,cw)
        removed=missing[a:a+kh,b:b+kw].copy();amount=int(removed.sum())
        if amount!=-minus:raise ValueError('Incremental source coverage lost exact counts')
        missing[a:a+kh,b:b+kw]=False;remaining-=amount
        # Only windows intersecting newly covered samples can change counts.
        ya,yb=max(0,a-kh+1),min(ch,a+kh);xa,xb=max(0,b-kw+1),min(cw,b+kw)
        prefix=np.pad(removed.astype(np.int32),((1,0),(1,0)))
        np.cumsum(prefix,axis=0,out=prefix);np.cumsum(prefix,axis=1,out=prefix)
        yy=np.arange(ya,yb)-a;xx=np.arange(xa,xb)-b
        top=np.clip(yy,0,kh);bottom=np.clip(yy+kh,0,kh)
        left=np.clip(xx,0,kw);right=np.clip(xx+kw,0,kw)
        delta=prefix[bottom[:,None],right]-prefix[top[:,None],right]-prefix[bottom[:,None],left]+prefix[top[:,None],left]
        counts[ya:yb,xa:xb]-=delta
        counts[:2]=0;counts[-2:]=0;counts[:,:2]=0;counts[:,-2:]=0
        if np.any(counts[ya:yb,xa:xb]<0):raise ValueError('Negative incremental coverage')
        for by in range(ya//block,(yb-1)//block+1):
            for bx in range(xa//block,(xb-1)//block+1):refresh(by,bx)
        yield a+ry,b+rx


_BOUNDED_JOIN_KERNEL = None

def _bounded_constrained_gradient_join(base, valid, held, east, south, ce, cs,
        edges, drops, witness, tol, outer_limit, inner_limit, linear_solver,
        adaptive_penalty, time_limit, observer, seed, resume, checkpoint, all_rows, guards, backend):
    """Existing quadratic objective and constraints, without global edge copies.

    ALL terrain families need 7-15 varied fine GIS/imagery references before
    shaping and saved morphology comparisons afterward. Memory qualification
    cannot approve banks, remove landforms, choose a route or admit terrain.
    """
    global _BOUNDED_JOIN_KERNEL
    from scipy.sparse import csr_matrix
    from numba import njit
    # ALL terrain families retain their fine GIS/reference fidelity gates.
    # Match legacy arithmetic; saved float32 elevations are promoted, not
    # requantized or modified. This is not a terrain-resolution change.
    base=np.asarray(base,dtype=np.float64)
    h,w=base.shape;n=base.size
    if n>np.iinfo(np.int32).max:raise ValueError('Bounded join index capacity')
    free=valid&~held;m=int(free.sum())
    if not m:raise ValueError('All-held constrained join: verify unchanged field directly')
    labels,nlabels=ndimage.label(valid,ndimage.generate_binary_structure(2,1))
    anchored=np.zeros(nlabels+1,bool);anchored[labels[valid&held]]=True
    if np.any(~anchored[labels[free]]):raise ValueError('Unanchored connected join component')
    del labels,anchored
    east=np.asarray(east);south=np.asarray(south);ce=np.asarray(ce);cs=np.asarray(cs)
    for axis,g,c,shape in ((1,east,ce,(h,w-1)),(0,south,cs,(h-1,w))):
        if g.shape!=shape or c.shape!=shape:raise ValueError('Join edge registration')
        for a in range(0,shape[0],64):
            b=min(a+64,shape[0]);use=(valid[a:b,:-1]&valid[a:b,1:]) if axis else (valid[a:b]&valid[a+1:b+1])
            if not np.isfinite(g[a:b][use]).all() or not np.isfinite(c[a:b][use]).all() or np.any(c[a:b][use]<=0):
                raise ValueError('Join edge differences/conductance')
    nodes=np.flatnonzero(free).astype(np.int32);lookup=np.full(n,-1,np.int32);lookup[nodes]=np.arange(m,dtype=np.int32)
    if _BOUNDED_JOIN_KERNEL is None:
        @njit(cache=False)
        def assemble(base,valid,nodes,lookup,east,south,ce,cs,h,w):
            m=len(nodes);ptr=np.empty(m+1,np.int64);ptr[0]=0
            for row in range(m):
                p=nodes[row];y=p//w;x=p%w;count=1
                if y>0 and lookup[p-w]>=0:count+=1
                if x>0 and lookup[p-1]>=0:count+=1
                if x+1<w and lookup[p+1]>=0:count+=1
                if y+1<h and lookup[p+w]>=0:count+=1
                ptr[row+1]=ptr[row]+count
            ind=np.empty(ptr[-1],np.int32);val=np.empty(ptr[-1],np.float64);rhs=np.empty(m,np.float64)
            for row in range(m):
                p=nodes[row];y=p//w;x=p%w;k=ptr[row];diag=0.;r=0.;z=float(base[y,x])
                # Ordered global neighbours give sorted CSR columns. The
                # exact same incident edges set the diagonal and gradient RHS.
                for direction in range(4):
                    if direction==0:
                        if y==0 or not valid[y-1,x]:continue
                        q=p-w;c=float(cs[y-1,x]);target=float(south[y-1,x])-(z-float(base[y-1,x]));sign=1.
                    elif direction==1:
                        if x==0 or not valid[y,x-1]:continue
                        q=p-1;c=float(ce[y,x-1]);target=float(east[y,x-1])-(z-float(base[y,x-1]));sign=1.
                    elif direction==2:
                        ind[k]=row;diag_slot=k;k+=1
                        if x+1==w or not valid[y,x+1]:continue
                        q=p+1;c=float(ce[y,x]);target=float(east[y,x])-(float(base[y,x+1])-z);sign=-1.
                    else:
                        if y+1==h or not valid[y+1,x]:continue
                        q=p+w;c=float(cs[y,x]);target=float(south[y,x])-(float(base[y+1,x])-z);sign=-1.
                    diag+=c;r+=sign*c*target
                    if lookup[q]>=0:ind[k]=lookup[q];val[k]=-c;k+=1
                val[diag_slot]=diag;rhs[row]=r
            return ptr,ind,val,rhs
        _BOUNDED_JOIN_KERNEL=assemble
    ptr,indices,values,rhs=_BOUNDED_JOIN_KERNEL(base,valid,nodes,lookup,east,south,ce,cs,h,w)
    matrix=csr_matrix((values,indices,ptr),shape=(m,m));del ptr,indices,values
    if np.any(matrix.diagonal()<=0):raise ValueError('Isolated free join node')
    if observer:observer(dict(phase='bounded_assembly',free_cells=m,nonzeros=int(matrix.nnz),
        matrix_bytes=int(matrix.data.nbytes+matrix.indices.nbytes+matrix.indptr.nbytes),lookup_bytes=int(lookup.nbytes)))
    correction,report=_downhill_gradient_fit(matrix,rhs,np.zeros(m),base,valid,held,lookup,
        edges,drops,witness,tol,outer_limit,inner_limit,linear_solver,adaptive_penalty,'clarabel',
        time_limit,True,observer,seed,resume,checkpoint,all_rows,guards,backend,True)
    result=base.astype(np.float64,copy=True);result.ravel()[nodes]+=correction
    del matrix,lookup,free,rhs
    actual=result.ravel()[np.asarray(edges)[:,0]]-result.ravel()[np.asarray(edges)[:,1]]
    if np.any(actual<=0) or np.any(actual<np.asarray(drops)-tol):raise ValueError('Absolute saved-height reconstruction loses downhill constraint')
    report['minimum_actual_drop_m']=float(actual.min())
    before=after=0.;count=0
    for axis,g,c in ((1,east,ce),(0,south,cs)):
        for a in range(0,g.shape[0],64):
            b=min(a+64,g.shape[0]);target=np.asarray(g[a:b],dtype=float)
            if axis:
                use=valid[a:b,:-1]&valid[a:b,1:]
                initial=np.asarray(base[a:b,1:],dtype=float)-base[a:b,:-1]-target
                final=result[a:b,1:]-result[a:b,:-1]-target
            else:
                use=valid[a:b]&valid[a+1:b+1]
                initial=np.asarray(base[a+1:b+1],dtype=float)-base[a:b]-target
                final=result[a+1:b+1]-result[a:b]-target
            weight=np.asarray(c[a:b][use],dtype=float)
            before+=float(np.dot(weight,initial[use]**2));after+=float(np.dot(weight,final[use]**2));count+=int(use.sum())
    return result,dict(status='SOURCE_GRADIENT_FIT_NOT_TERRAIN_ADMISSION',free_cells=m,edges=count,
        iterations=0,unconstrained_screen_skipped=True,edge_error_energy_before=before,edge_error_energy_after=after,
        maximum_correction_m=float(np.max(abs(correction))),held_values_exact=True,downhill_constraints=report,
        allocation='direct incident-edge CSR; no global endpoint/COO edge lists',
        limitations=['Same constrained gradient objective, not a new geomorphology model.',
        'Actual saved drainage, banks, morphology and no-copy remain independent gates.'])


def translate_earth_seed_to_anchor(seed_m, authored_fixed, anchor_yx, anchor_height_m, reference_ids):
    """Bind the physical datum without changing relative landform geometry.

    ALL terrain subclasses require 7-15 varied fine GIS/imagery references
    before shaping and saved-output comparisons afterward; no exact copies.
    This is the constant-offset part of existing whole-bed alignment. It may
    not affect another authored feature. It does not certify drainage, floor,
    bank coverage, morphology or final terrain. Numerical edges move with the
    bed; they are not implicitly authored elevations.
    """
    z=np.asarray(seed_m,dtype=np.float64);fixed=np.asarray(authored_fixed)
    if z.ndim!=2 or fixed.shape!=z.shape or fixed.dtype.kind!='b' or fixed.any():
        raise ValueError('Whole-bed translation requires no unresolved authored-feature overlap')
    if not np.isfinite(z).all() or not np.isfinite(anchor_height_m) or not 6<=len(set(reference_ids))<=12:
        raise ValueError('Finite seed/anchor and qualified reference identities required')
    ay,ax=map(int,anchor_yx)
    if not (0<=ay<z.shape[0] and 0<=ax<z.shape[1]):raise ValueError('Registered physical anchor required')
    offset=float(anchor_height_m-z[ay,ax]);result=z+offset
    roundoff=float(anchor_height_m-result[ay,ax])
    scale=max(1.,float(np.max(abs(z))),abs(float(anchor_height_m)),abs(offset))
    if abs(roundoff)>8*np.finfo(float).eps*scale:raise ValueError('Anchor reconstruction loses precision')
    result[ay,ax]=anchor_height_m
    return result,dict(method='existing_whole_bed_constant_datum_translation',offset_m=offset,
        anchor_yx=[ay,ax],anchor_height_m=float(anchor_height_m),anchor_roundoff_m=roundoff,
        reference_ids=list(reference_ids),other_authored_overlap=False,numerical_edges_translated=True,
        added_slope=0.,clipping=False,erosion_steps=0,drainage_admitted=False,
        limitation='Preserves relative geometry up to floating-point roundoff; full target bank/floor/flow/fidelity checks remain required.')



def carve_reference_district(base_m, authored_fixed=None, context_fixed=None,
                            outlets=None, targets=None, *, spacing_m=50., seed=0,
                            taper_m=1000., enabled=False):
    """Bounded procedural component, not scientific terrain acceptance.

    ALL districts require 7-15 qualified varied Earth landscapes and before/
    after morphology, topology and novelty review. Inputs are scalar targets,
    never Earth patches. Retain raw stages and explicit conditioning effects.
    The initial complete square-metric domain is limited to 262144 cells.
    """
    base = np.asarray(base_m)
    if not enabled:
        return base.copy(), {}, dict(enabled=False, terrain_changed=False)
    if base.ndim != 2 or base.dtype != np.float32 or not np.isfinite(base).all() or base.size > 262144 or min(base.shape) < 41:
        raise ValueError('Finite bounded float32 terrain with 1 km support required')
    if not np.isfinite(spacing_m) or spacing_m <= 0 or spacing_m > 50 or not (1000./spacing_m).is_integer():
        raise ValueError('Positive square metric support at most 50 m required')
    if type(seed) is not int or not np.isfinite(taper_m) or taper_m < spacing_m:
        raise ValueError('Explicit seed and physical context taper required')
    masks = [np.asarray(a) for a in (authored_fixed, context_fixed, outlets)]
    if any(m.shape != base.shape or m.dtype != bool for m in masks):
        raise ValueError('Registered boolean control masks required')
    authored, context, receiving = masks
    fixed = authored | context
    boundary = np.zeros(base.shape, bool); boundary[[0,-1],:] = True; boundary[:,[0,-1]] = True
    if not receiving.any() or not fixed[receiving].all() or (receiving & ~boundary).any() or not fixed[boundary].all():
        raise ValueError('Explicit fixed context boundary and receiving outlets required')
    keys = {'slope_p50_deg','slope_p90_deg','relief_1km_mw_m','structure_hurst'}
    if not isinstance(targets,dict) or set(targets) != keys or any(type(v) not in (int,float) or not np.isfinite(v) for v in targets.values()):
        raise ValueError('Only finite scalar conditioning targets accepted')
    if not (0 < targets['slope_p50_deg'] <= targets['slope_p90_deg'] < 90 and targets['relief_1km_mw_m'] > 0 and 0 < targets['structure_hurst'] < 1):
        raise ValueError('Unsupported slope, relief or roughness target')
    free = ~fixed
    if not free.any():
        raise ValueError('No editable component support')
    steps = int(1000 / spacing_m)
    full = ndimage.minimum_filter(free,size=steps+1,mode='constant',cval=0)
    grid = np.zeros(base.shape,bool); grid[::max(1,steps//4),::max(1,steps//4)] = True
    observed = full & grid
    if observed.sum() < 3:
        raise ValueError('Insufficient complete 1 km initialization support')
    noise = NZ.value_noise(base.shape,4000./spacing_m,seed,'district-initialization',
        octaves=6,persistence=2.**(-targets['structure_hurst'])).astype(float)
    relief = ndimage.maximum_filter(noise,size=steps+1)-ndimage.minimum_filter(noise,size=steps+1)
    amplitude = targets['relief_1km_mw_m'] / float(np.median(relief[observed]))
    taper = smoothstep(np.clip(ndimage.distance_transform_edt(free)*spacing_m/taper_m,0,1))
    initial = (base.astype(float)+noise*amplitude*taper).astype(np.float32)
    initial[fixed] = base[fixed]
    s = spacing_m/1000.
    geom = {k:np.full(base.shape,v) for k,v in dict(gyy=s,gxy=0.,gyx=0.,gxx=s,area_km2=s*s).items()}
    carved = initial.copy(); records = []
    # Existing multiscale dissection shares, stated as heuristic geometry only.
    for threshold, depth_share in ((1.0,.40),(.1,.15)):
        zf, receiver, distance, area = network(carved,geom,receiving,np.ones(base.shape))
        depth = targets['relief_1km_mw_m']*depth_share*taper
        width_px = np.maximum(1.,depth/(np.tan(np.radians(targets['slope_p50_deg']))*spacing_m))
        carved, channel, max_cut = dissect(carved,carved,area,receiver,depth,width_px,
            np.zeros(base.shape),threshold,1.,1.,fixed,np.zeros(base.shape,bool),1.)
        records.append(dict(initiation_area_km2=threshold,relief_depth_share=depth_share,
            channel_cells=int(channel.sum()),maximum_cut_m=max_cut))
    filled, _, _, _ = network(carved,geom,receiving,np.ones(base.shape))
    conditioned = np.asarray(filled).reshape(base.shape).astype(np.float32)
    conflict = conditioned[fixed] != base[fixed]
    # A feature conflict is a refusal, not permission to overwrite or clamp it.
    used_conditioning = not bool(conflict.any())
    result = conditioned if used_conditioning else carved.copy()
    g = [geom[k].astype(np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
    raw_receiver, lengths = E5.steepest_receivers(result.astype(float).ravel(),receiving.ravel(),*g,*base.shape,False)
    raw_receiver = np.asarray(raw_receiver).reshape(base.shape)
    linked = raw_receiver.ravel() >= 0
    raw_downhill = bool(np.all(result.ravel()[linked] > result.ravel()[raw_receiver.ravel()[linked]]))
    terminals = (raw_receiver < 0) & ~receiving
    if not np.array_equal(result[fixed],base[fixed]):
        raise ValueError('Fixed control custody failed')
    correction = result.astype(float)-carved
    stages = dict(initial_m=initial,carved_m=carved,conditioning_delta_m=correction,
                  receiver=raw_receiver)
    report = dict(enabled=True,terrain_changed=not np.array_equal(result,base),
        method='scalar_conditioned_initialization_existing_multiscale_dissection',
        source_patch_inputs=False,seed=seed,seed_schema=SS.SEED_SCHEMA,
        realized_seed=SS.feature_seed(NZ.PROJECT_SEED,'noise-v1',seed,'district-initialization',0),
        targets=targets,spacing_m=spacing_m,initial_amplitude_m=amplitude,context_taper_m=taper_m,
        dissection=records,conditioning_applied=used_conditioning,
        conditioning_fixed_conflicts=int(conflict.sum()),conditioning_cells=int(np.count_nonzero(correction)),
        maximum_conditioning_raise_m=float(correction.max()),
        conditioning_volume_m3=float(correction.sum()*spacing_m**2),
        raw_interior_terminals=int(terminals.sum()),raw_edges_downhill=raw_downhill,
        fixed_cells=int(fixed.sum()),authored_fixed_cells=int(authored.sum()),
        context_boundary_is_authored_geography=False,physical_erosion_steps=0,
        component_drainage_pass=used_conditioning and not terminals.any() and raw_downhill,
        production_authorized=False,scientific_acceptance=False,novelty_qualified=False,
        required_recomputation=['hydrology','climate','refinement','joins','morphology','gis_export'])
    return result,stages,report



def repair_district_connectivity(surface_m, fixed=None, outlets=None, *, spacing_m=50.,
                                max_cut_m=None, max_breach_m=None, minimum_grade=None,
                                valley_slope_deg=None, enabled=False, floor_m=None, metric_frame=None, execution_scope=None):
    """Bounded geometric valley repair, not calibrated erosion or acceptance.

    Reuse the existing hybrid flood with zero allowed filling. One widening
    pass uses the existing dissection profile, followed by one recheck/repair.
    Unresolved pits remain failures. All source/morphology/novelty gates stand.
    """
    src=np.asarray(surface_m)
    if not enabled:
        return src.copy(),{},dict(enabled=False,terrain_changed=False)
    import l3_drainage_integrity_v17 as integrity
    keep=np.asarray(fixed);receiving=np.asarray(outlets)
    if (src.ndim!=2 or src.dtype!=np.float32 or not np.isfinite(src).all()
            or src.size>district_execution_limits(src.shape,metric_frame,execution_scope)[0] or min(src.shape)<3 or keep.shape!=src.shape or keep.dtype!=bool
            or receiving.shape!=src.shape or receiving.dtype!=bool or not receiving.any()
            or not keep[receiving].all()):
        raise ValueError('Registered bounded float32 surface and fixed outlets required')
    for name,value in dict(spacing_m=spacing_m,max_cut_m=max_cut_m,max_breach_m=max_breach_m,
                           minimum_grade=minimum_grade,valley_slope_deg=valley_slope_deg).items():
        if type(value) not in (int,float) or not np.isfinite(value) or value<=0:
            raise ValueError('Explicit positive geometric repair parameter: '+name)
    if spacing_m>50 or not 0<valley_slope_deg<90 or minimum_grade>=np.tan(np.radians(valley_slope_deg)):
        raise ValueError('Unsupported cell spacing or channel/valley grade')
    boundary=np.zeros(src.shape,bool);boundary[[0,-1],:]=True;boundary[:,[0,-1]]=True
    if not keep[boundary].all() or np.any(receiving&~boundary):
        raise ValueError('Explicit fixed context boundary required')
    metric = geometry = None
    if metric_frame is not None:
        geometry, metric = district_latlon_geometry(metric_frame, src.shape)
        spacing_m = min(float(np.min(np.hypot(metric['gyy'], metric['gxy']))),
                        float(np.min(np.hypot(metric['gyx'], metric['gxx']))))*1000.
    if minimum_grade*spacing_m<4*float(np.spacing(np.float32(np.max(np.abs(src))))):
        raise ValueError('Physical edge drop is below retained float32 resolution')
    ny,nx=src.shape;s=spacing_m/1000.
    geo=(np.array([1.,0.,0.,1.,s,s,0.,0.,0.,0.,0.]) if geometry is None
         else geometry.kernel_params(0,0))
    z=src.astype(float);origin=z.copy();floor=origin-max_cut_m
    if floor_m is not None:
        supplied=np.asarray(floor_m,dtype=float)
        if supplied.shape!=src.shape or not np.isfinite(supplied).all() or np.any(supplied>origin):
            raise ValueError('Registered feasible lower envelope must not exceed input terrain')
        floor=np.maximum(floor,supplied)
    floor[keep]=origin[keep]
    path=np.empty(src.size,np.int32);distance=np.empty(src.size,float);records=[]
    stages={}
    grade_floor=4*float(np.spacing(np.float32(np.max(np.abs(src)))))/spacing_m
    for turn in range(2):
        before=z.copy()
        stats=integrity.hybrid_flood(z.ravel(),origin.ravel(),receiving.ravel().astype(np.uint8),
            keep.ravel().astype(np.uint8),floor.ravel(),ny,nx,geo,minimum_grade,max_cut_m,0.,
            max_breach_m,path,distance,None,True,None,True,grade_floor)
        if np.any(z>before) or np.any(z<floor-1e-9) or not np.array_equal(z[keep],origin[keep]):
            raise ValueError('Cut-only bounded fixed-height contract failed')
        records.append(dict(pass_index=turn+1,traces=int(stats[0]),raised_entries=int(stats[1]),
            cut_visits=int(stats[2]),abandoned_traces=int(stats[3]),overlong_traces=int(stats[4])))
        if turn==0:
            stages['breached_m']=z.astype(np.float32)
            cut=origin-z
            width=np.maximum(1.,cut/(np.tan(np.radians(valley_slope_deg))*spacing_m))
            # Receiver-free invocation applies the existing geometric cross-section.
            # Actual connectivity is evaluated by the final raw routing below.
            if metric is None:
                widened,_,_=dissect(src,src,(cut>0).astype(float),np.full(src.shape,-1,np.int32),
                    cut,width,np.zeros(src.shape),.5,1.,1.,keep,np.zeros(src.shape,bool),1.)
            else:
                width_m=np.maximum(spacing_m,cut/np.tan(np.radians(valley_slope_deg)))
                widened,_,_=dissect_metric(src,src,(cut>0).astype(float),np.full(src.shape,-1,np.int32),
                    cut,width_m,np.zeros(src.shape),.5,1.,1.,keep,np.zeros(src.shape,bool),1.,
                    geometry=geometry,minimum_width_m=spacing_m)
            if floor_m is None:
                z=np.minimum(z,np.maximum(widened.astype(float),floor))
            else:
                # Smoothly bound off-channel widening by available headroom;
                # do not clip a broad patch onto the feasibility envelope.
                available=origin-floor
                requested=np.maximum(0.,origin-widened.astype(float))
                safe=np.maximum(available,np.finfo(float).tiny)
                bounded=origin+available*np.expm1(-requested/safe)
                z=np.minimum(z,bounded)
            z[keep]=origin[keep];stages['widened_m']=z.astype(np.float32)
    # If a fixed endpoint blocks the original front, search again from
    # lower fixed points that already have proven raw receiving continuation.
    # These are numerical ports, never extra published outlets.
    vectors=([np.full(src.size,v,np.float32) for v in (s,0.,0.,s)] if metric is None else
             [np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')])
    attempted=set();port_records=[]
    for port_pass in range(16):
        current=z.astype(np.float32)
        r,_=E5.steepest_receivers(current.astype(float).ravel(),receiving.ravel(),*vectors,ny,nx,False)
        roots=district_receiving_roots(r,receiving.ravel())
        pits=np.flatnonzero((r<0)&~receiving.ravel()&~keep.ravel())
        candidates=[int(c) for c in pits[np.argsort(current.ravel()[pits])] if int(c) not in attempted]
        if not candidates: break
        target=candidates[0];attempted.add(target)
        seeds=keep.ravel()&(roots>=0)&(z.ravel()<z.ravel()[target])
        if not seeds.any():
            port_records.append(dict(target=target,status='NO_LOWER_PROVEN_FIXED_PORT'));continue
        barriers=keep.ravel()&~seeds
        before=z.copy()
        stats=integrity.hybrid_flood(z.ravel(),origin.ravel(),seeds.astype(np.uint8),
            keep.ravel().astype(np.uint8),floor.ravel(),ny,nx,geo,minimum_grade,max_cut_m,0.,
            max_breach_m,path,distance,None,True,barriers,True,grade_floor)
        if np.any(z>before) or np.any(z<floor-1e-9) or not np.array_equal(z[keep],origin[keep]):
            raise ValueError('Alternate-port fixed-height/cut bounds failed')
        port_records.append(dict(target=target,lower_fixed_ports=int(seeds.sum()),
            changed_cells=int(np.count_nonzero(z!=before)),abandoned_traces=int(stats[3])))
    result=z.astype(np.float32)
    # A rounded result may not violate the declared cut floor by an ULP.
    lower=floor.astype(np.float32);lower[lower<floor]=np.nextafter(lower[lower<floor],np.float32(np.inf))
    result=np.maximum(result,lower);result[keep]=src[keep]
    vectors=([np.full(src.size,v,np.float32) for v in (s,0.,0.,s)] if metric is None else
             [np.ascontiguousarray(metric[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')])
    rec,_=E5.steepest_receivers(result.astype(float).ravel(),receiving.ravel(),*vectors,ny,nx,False)
    rec=np.asarray(rec).reshape(src.shape);linked=rec.ravel()>=0
    drops=result.ravel()[linked].astype(float)-result.ravel()[rec.ravel()[linked]]
    delta=result.astype(float)-origin
    if np.any(delta>0) or np.any(delta < -max_cut_m) or not np.array_equal(result[keep],src[keep]):
        raise ValueError('Published cut bounds or fixed-height custody failed')
    pits=(rec<0)&~receiving
    stages.update(receiver=rec,conditioning_delta_m=delta)
    report=dict(enabled=True,method='endpoint_graded_breach_with_proven_receiving_ports',
        terrain_changed=bool(np.any(delta)),maximum_cut_m=float(-delta.min()),
        changed_cells=int(np.count_nonzero(delta)),cut_volume_m3=float(-delta.sum()*spacing_m**2) if metric is None else float(-np.sum(delta*metric['area_km2'])*1e6),
        maximum_raise_m=float(max(0,delta.max())),raw_interior_terminals=int(pits.sum()),
        raw_edges_downhill=bool(np.all(drops>0)),raw_edges_drop_at_most_1mm=int(np.sum(drops<=.001)),
        declared_max_cut_m=max_cut_m,declared_max_breach_m=max_breach_m,minimum_grade=minimum_grade,
        valley_slope_deg=valley_slope_deg,zero_fill_fallback=True,passes=records,
        endpoint_adaptive_grade=True,retained_grade_floor=grade_floor,alternate_ports=port_records,
        fixed_cells=int(keep.sum()),component_drainage_pass=not bool(pits.any()) and bool(np.all(drops>0)),
        scientific_acceptance=False,novelty_qualified=False,physical_erosion_steps=0,
        limitations=['Flood-tree connectivity and bounded cuts do not prove morphology.',
                    'Geometric grade and limits are explicit fixture choices, not calibrated process rates.'])
    if metric is not None:
        report.update(metric_kind='registered_latlon',metric_frame=metric_frame,
            channel_width_units='metres',distance_method='nearest spherical channel centre',
            cell_area_weighted_volume=True,component_generation_cap_unchanged=execution_scope is None)
    return result,stages,report


def carve_reference_district_feasible(base_m, authored_fixed=None, context_fixed=None,
                            outlets=None, targets=None, *, spacing_m=50., seed=0,
                            taper_m=1000., enabled=False, metric_frame=None, execution_scope=None, construction=None):
    """Bounded procedural component, not scientific terrain acceptance.

    ALL districts require 7-15 qualified varied Earth landscapes and before/
    after morphology, topology and novelty review. Inputs are scalar targets,
    never Earth patches. Retain raw stages and explicit conditioning effects.
    The initial complete square-metric domain is limited to 262144 cells.
    """
    base = np.asarray(base_m)
    if not enabled:
        return base.copy(), {}, dict(enabled=False, terrain_changed=False)
    if base.ndim != 2 or base.dtype != np.float32 or not np.isfinite(base).all() or base.size > district_execution_limits(base.shape,metric_frame,execution_scope)[0] or min(base.shape) < 41:
        raise ValueError('Finite bounded float32 terrain with 1 km support required')
    if construction is not None:
        if (base.size > district_execution_limits(base.shape,metric_frame,execution_scope)[0]
                or not isinstance(construction, dict)
                or set(construction) != {'max_initial_adjustment_m', 'max_cut_m', 'minimum_grade'}
                or any(type(v) not in (int, float) or not np.isfinite(v) or v <= 0
                       for v in construction.values())):
            raise ValueError('Explicit bounded component construction required')
    metric_geometry = metric = None
    if metric_frame is not None:
        metric_geometry, metric = district_latlon_geometry(metric_frame, base.shape)
    if metric is None and (not np.isfinite(spacing_m) or spacing_m <= 0 or spacing_m > 50 or not (1000./spacing_m).is_integer()):
        raise ValueError('Positive square metric support at most 50 m required')
    if metric is not None:
        spacing_m=float(min(np.min(np.hypot(metric['gyy'],metric['gxy'])),np.min(np.hypot(metric['gyx'],metric['gxx']))))*1000.
    if type(seed) is not int or not np.isfinite(taper_m) or taper_m < spacing_m:
        raise ValueError('Explicit seed and physical context taper required')
    masks = [np.asarray(a) for a in (authored_fixed, context_fixed, outlets)]
    if any(m.shape != base.shape or m.dtype != bool for m in masks):
        raise ValueError('Registered boolean control masks required')
    authored, context, receiving = masks
    fixed = authored | context
    boundary = np.zeros(base.shape, bool); boundary[[0,-1],:] = True; boundary[:,[0,-1]] = True
    if not receiving.any() or not fixed[receiving].all() or (receiving & ~boundary).any() or not fixed[boundary].all():
        raise ValueError('Explicit fixed context boundary and receiving outlets required')
    keys = {'slope_p50_deg','slope_p90_deg','relief_1km_mw_m','structure_hurst'}
    if not isinstance(targets,dict) or set(targets) != keys or any(type(v) not in (int,float) or not np.isfinite(v) for v in targets.values()):
        raise ValueError('Only finite scalar conditioning targets accepted')
    if not (0 < targets['slope_p50_deg'] <= targets['slope_p90_deg'] < 90 and targets['relief_1km_mw_m'] > 0 and 0 < targets['structure_hurst'] < 1):
        raise ValueError('Unsupported slope, relief or roughness target')
    free = ~fixed
    if not free.any():
        raise ValueError('No editable component support')
    if metric is None:
        steps = int(1000 / spacing_m)
        full = ndimage.minimum_filter(free,size=steps+1,mode='constant',cval=0)
        grid = np.zeros(base.shape,bool); grid[::max(1,steps//4),::max(1,steps//4)] = True
        observed = full & grid
        if observed.sum() < 3:
            raise ValueError('Insufficient complete 1 km initialization support')
        noise = NZ.value_noise(base.shape,4000./spacing_m,seed,'district-initialization',
            octaves=6,persistence=2.**(-targets['structure_hurst'])).astype(float)
        relief = ndimage.maximum_filter(noise,size=steps+1)-ndimage.minimum_filter(noise,size=steps+1)
        amplitude = targets['relief_1km_mw_m'] / float(np.median(relief[observed]))
        taper = smoothstep(np.clip(ndimage.distance_transform_edt(free)*spacing_m/taper_m,0,1))
    else:
        noise, noise_geometry = district_metric_noise(metric_frame, seed, targets['structure_hurst'],execution_scope=execution_scope)
        relief, centres = district_metric_relief(noise, free, metric_frame)
        if len(relief)<3 or np.median(relief)<=0:
            raise ValueError('Insufficient complete physical 1 km initialization support')
        amplitude=targets['relief_1km_mw_m']/float(np.median(relief))
        taper=smoothstep(np.clip(district_control_distance(authored,context,metric_frame)/taper_m,0,1))
    requested_amplitude=amplitude
    if construction is None:
        ulp=float(np.spacing(np.float32(np.max(np.abs(base)))))
        numerical_drop=4*ulp
        weights=np.hypot(E5.D8_DY,E5.D8_DX).astype(float)
        guide=np.where(fixed,base.astype(float),-np.inf)
        feasible_floor=np.asarray(E5.fill_epsilon(guide,receiving,numerical_drop,weights,False)).reshape(base.shape)
        if not np.array_equal(feasible_floor[fixed],base[fixed]):
            raise ValueError('Fixed controls have no numerically descending receiving envelope')
        planned_cut=.55*targets['relief_1km_mw_m']*taper
        available=base.astype(float)-feasible_floor-planned_cut-8*ulp
        if np.any(available[free]<=0):
            raise ValueError('Prescribed receiving headroom cannot support the declared incision budget')
        desired=noise*amplitude*taper
        perturbation=desired.copy()
        perturbation[free]=local_receiving_perturbation(desired[free],available[free])
        initial = (base.astype(float)+perturbation).astype(np.float32)
        initial[fixed] = base[fixed]
    else:
        from world_model.drainage_contracts import project_requested
        step = spacing_m/1000.
        witness_geom = ({k:np.full(base.shape,v) for k,v in
            dict(gyy=step,gxy=0.,gyx=0.,gxx=step,area_km2=step*step).items()}
            if metric is None else metric)
        desired = noise*amplitude*taper
        initial_budget = construction['max_initial_adjustment_m']*taper
        initial, initial_lower, initial_upper, initial_witness, initial_drop, initial_report = project_requested(
            base, base.astype(float)+desired, fixed, receiving, witness_geom,
            down_m=initial_budget, up_m=initial_budget, minimum_grade=construction['minimum_grade'],
            cell_limit=district_execution_limits(base.shape,metric_frame,execution_scope)[0], selection="bounded_tree_l2", path_guidance="ceiling_guided")
        perturbation = initial.astype(float)-base
        numerical_drop = 0.  # Per-edge metric drops are retained explicitly below.
    s = spacing_m/1000.
    geom = ({k:np.full(base.shape,v) for k,v in dict(gyy=s,gxy=0.,gyx=0.,gxx=s,area_km2=s*s).items()} if metric is None else metric)
    carved = initial.copy(); records = []
    # Existing multiscale dissection shares, stated as heuristic geometry only.
    for threshold, depth_share in ((1.0,.40),(.1,.15)):
        zf, receiver, distance, area = network(carved,geom,receiving,np.ones(base.shape))
        depth = targets['relief_1km_mw_m']*depth_share*taper
        if metric is None:
            width_px = np.maximum(1.,depth/(np.tan(np.radians(targets['slope_p50_deg']))*spacing_m))
            carved, channel, max_cut = dissect(carved,carved,area,receiver,depth,width_px,
                np.zeros(base.shape),threshold,1.,1.,fixed,np.zeros(base.shape,bool),1.)
        else:
            width_m=np.maximum(spacing_m,depth/np.tan(np.radians(targets['slope_p50_deg'])))
            carved,channel,max_cut=dissect_metric(carved,carved,area,receiver,depth,width_m,
                np.zeros(base.shape),threshold,1.,1.,fixed,np.zeros(base.shape,bool),1.,
                geometry=metric_geometry,minimum_width_m=spacing_m)
        # Limit cumulative local incision before a receiving-level violation
        # exists. This bound retains the initial relief, not a flat spill fill.
        spent=(.40 if threshold==1.0 else .55)*targets['relief_1km_mw_m']*taper
        if construction is not None:
            spent = np.minimum(spent, construction['max_cut_m']*taper)
        limit=(initial.astype(float)-spent).astype(np.float32)
        carved=np.maximum(carved,limit);carved[fixed]=base[fixed]
        records.append(dict(initiation_area_km2=threshold,relief_depth_share=depth_share,
            channel_cells=int(channel.sum()),maximum_cut_m=max_cut))
    if construction is None:
        filled, _, _, _ = network(carved,geom,receiving,np.ones(base.shape))
        conditioned = np.asarray(filled).reshape(base.shape).astype(np.float32)
        conflict = conditioned[fixed] != base[fixed]
        # A feature conflict is a refusal, not permission to overwrite or clamp it.
        used_conditioning = not bool(conflict.any())
        result = conditioned if used_conditioning else carved.copy()
    else:
        requested_carved = carved.copy()
        cut_budget = np.minimum(.55*targets['relief_1km_mw_m'], construction['max_cut_m'])*taper
        carved, feasible_floor, cut_upper, witness, witness_drop, witness_report = project_requested(
            initial, requested_carved, fixed, receiving, witness_geom,
            down_m=cut_budget, up_m=0., minimum_grade=construction['minimum_grade'],
            cell_limit=district_execution_limits(base.shape,metric_frame,execution_scope)[0], selection="bounded_tree_l2", path_guidance="ceiling_guided")
        result = carved.copy()
        conflict = np.zeros(int(fixed.sum()), bool)
        used_conditioning = True  # Already feasible; no post-construction fill.
    g = [geom[k].astype(np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
    raw_receiver, lengths = E5.steepest_receivers(result.astype(float).ravel(),receiving.ravel(),*g,*base.shape,False)
    raw_receiver = np.asarray(raw_receiver).reshape(base.shape)
    linked = raw_receiver.ravel() >= 0
    raw_downhill = bool(np.all(result.ravel()[linked] > result.ravel()[raw_receiver.ravel()[linked]]))
    terminals = (raw_receiver < 0) & ~receiving
    if not np.array_equal(result[fixed],base[fixed]):
        raise ValueError('Fixed control custody failed')
    correction = result.astype(float)-carved
    stages = dict(initial_m=initial,carved_m=carved,conditioning_delta_m=correction,
                  receiver=raw_receiver,feasibility_floor_m=feasible_floor,
                  requested_initial_delta_m=desired,initial_bound_adjustment_m=perturbation-desired)
    report = dict(enabled=True,terrain_changed=not np.array_equal(result,base),
        method='scalar_conditioned_initialization_existing_multiscale_dissection',
        source_patch_inputs=False,seed=seed,seed_schema=SS.SEED_SCHEMA,
        realized_seed=SS.feature_seed(NZ.PROJECT_SEED,'noise-v1',seed,'district-initialization',0),
        targets=targets,spacing_m=spacing_m,initial_amplitude_m=amplitude,context_taper_m=taper_m,
        requested_initial_amplitude_m=requested_amplitude,amplitude_feasibility_scale=1.,
        receiving_bound_method='local_negative_exponential',
        negative_excursion_cells=int(np.count_nonzero(free&(desired<0))),
        maximum_initial_upward_adjustment_m=float(np.max(perturbation-desired)),
        mean_initial_upward_adjustment_m=float(np.mean((perturbation-desired)[free])),
        retained_perturbation_rms_ratio=float(np.linalg.norm(perturbation[free])/np.linalg.norm(desired[free])),
        receiving_feasibility_drop_m=numerical_drop,feasibility_floor_is_terrain=False,
        dissection=records,conditioning_applied=used_conditioning,
        conditioning_fixed_conflicts=int(conflict.sum()),conditioning_cells=int(np.count_nonzero(correction)),
        maximum_conditioning_raise_m=float(correction.max()),
        conditioning_volume_m3=float(correction.sum()*spacing_m**2),
        raw_interior_terminals=int(terminals.sum()),raw_edges_downhill=raw_downhill,
        fixed_cells=int(fixed.sum()),authored_fixed_cells=int(authored.sum()),
        context_boundary_is_authored_geography=False,physical_erosion_steps=0,
        component_drainage_pass=used_conditioning and not terminals.any() and raw_downhill,
        production_authorized=False,scientific_acceptance=False,novelty_qualified=False,
        required_recomputation=['hydrology','climate','refinement','joins','morphology','gis_export'])
    if metric is not None:
        report.update(metric_kind='registered_latlon',metric_frame=metric_frame,noise_geometry=noise_geometry,
            relief_window='1000 m meridian by centre-parallel angular box; bilinear clipped boundaries',
            complete_relief_centres=len(relief),channel_width_units='metres',
            conditioning_volume_m3=float(np.sum(correction*metric['area_km2'])*1e6))
    if construction is not None:
        stages.update(requested_carved_m=requested_carved,
            cut_bound_adjustment_m=carved.astype(float)-requested_carved,
            witness_receiver=witness.reshape(base.shape),
            witness_drop_m=witness_drop.reshape(base.shape),
            initial_lower_m=initial_lower, initial_upper_m=initial_upper,
            initial_witness_receiver=initial_witness.reshape(base.shape),
            initial_witness_drop_m=initial_drop.reshape(base.shape),
            cut_upper_m=cut_upper)
        report.update(method='requested_path_initialization_and_dissection',
            receiving_bound_method='all_paths_interval_flood_then_request_error_bracket',
            initial_witness=initial_report, baseline_directions_required=False,
            construction=dict(construction), witness=witness_report,
            conditioning_applied=False, final_conditioning_raises=0,
            maximum_initial_downward_adjustment_m=float(np.max(desired-perturbation)),
            maximum_cut_relaxation_m=float(np.max(carved.astype(float)-requested_carved)),
            maximum_added_cut_m=float(np.max(requested_carved.astype(float)-carved)),
            maximum_total_cut_m=float(np.max(initial.astype(float)-carved)),
            requested_cut_volume_m3=float(np.sum((initial.astype(float)-requested_carved)*geom['area_km2'])*1e6),
            realized_cut_volume_m3=float(np.sum((initial.astype(float)-carved)*geom['area_km2'])*1e6),
            witness_is_authored_geography=False, optimal_projection=False)
    return result,stages,report


def local_receiving_perturbation(desired_m, available_m):
    """Smooth one-sided geometric bound; no physical erosion interpretation.

    Positive excursions and unrelated cells remain unchanged. Negative ones
    approach their local headroom asymptotically, without a clipped plateau.
    Finite-precision saturation at -headroom is covered by the caller's explicit
    numerical reserve. The same exponential bound already limits widening.
    """
    desired=np.asarray(desired_m,dtype=float);available=np.asarray(available_m,dtype=float)
    if (desired.shape!=available.shape or not np.isfinite(desired).all()
            or not np.isfinite(available).all() or np.any(available<=0)):
        raise ValueError('Finite registered perturbations and positive local headroom required')
    result=desired.copy();negative=desired<0
    result[negative]=available[negative]*np.expm1(desired[negative]/available[negative])
    return result

def district_latlon_geometry(frame, shape):
    """Validate a fine spherical frame without silently accepting mean spacing."""
    import cearoi_s12_sheet_geom_v3 as geometry
    required={'H','W','lat_n','lon_w','dlat_deg','dlon_deg'}
    if not isinstance(frame,dict) or set(frame)!=required:
        raise ValueError('Explicit six-field latitude/longitude metric required')
    if any(type(frame[k]) is not int or frame[k]<3 for k in ('H','W')) or tuple(shape)!=(frame['H'],frame['W']):
        raise ValueError('Metric frame shape mismatch')
    if any(type(frame[k]) not in (int,float) or not np.isfinite(frame[k]) for k in required-{'H','W'}):
        raise ValueError('Finite metric coordinates required')
    if (frame['dlat_deg']<=0 or frame['dlon_deg']<=0 or
            not -84.375<=frame['lat_n']-frame['H']*frame['dlat_deg']<frame['lat_n']<=84.375 or
            frame['W']*frame['dlon_deg']>=180):
        raise ValueError('Unsupported spherical frame extent')
    g=geometry.sheet_geom('lp',frame=frame)
    rows=g.geom_grid(np.arange(frame['H']),np.array([0.]))
    steps=np.concatenate([np.hypot(rows['gyy'],rows['gxy']).ravel(),
                          np.hypot(rows['gyx'],rows['gxx']).ravel()])*1000.
    if not np.isfinite(steps).all() or steps.min()<=0 or steps.max()>50.000001:
        raise ValueError('Metric cardinal spacing must be positive and at most 50 m')
    metric={k:np.broadcast_to(v,shape) for k,v in rows.items()}
    return g,metric


def district_nearest_metric(source, geometry):
    """Existing unit-sphere nearest-distance method, retaining source indices.

    Chord and arc have the same nearest point. Chunk queries bound workspace;
    distances are to sample centres, not a continuous shoreline interpretation.
    """
    from scipy.spatial import cKDTree
    import cearoi_metric_v1 as metric
    source=np.asarray(source)
    if source.ndim!=2 or source.dtype!=bool or not source.any():
        raise ValueError('Nonempty registered source mask required')
    yy,xx=np.nonzero(source);la,lo=geometry.latlon(yy,xx)
    tree=cKDTree(metric.unit_xyz(la,lo))
    distances=np.empty(source.size,float);nearest=np.empty(source.size,np.int64)
    for offset in range(0,source.size,65536):
        ids=np.arange(offset,min(offset+65536,source.size));y,x=np.divmod(ids,source.shape[1])
        la,lo=geometry.latlon(y,x);chord,index=tree.query(metric.unit_xyz(la,lo),workers=1)
        distances[ids]=2000*metric.RADIUS_KM*np.arcsin(np.clip(chord/2,0,1))
        nearest[ids]=index
    return distances.reshape(source.shape),(yy[nearest].reshape(source.shape),xx[nearest].reshape(source.shape))


def dissect_metric(z, z_orig, acc, recv, depth_field, width_field, floor_frac, acc0, dshare, wshare, protect, land_floor, a, band_mult=None, *, geometry, minimum_width_m):
    H, W = z.shape
    rel = acc / acc0
    if band_mult is not None:
        rel = rel * np.asarray(band_mult, np.float64)   # v9 (R123-4, S3): --plain-erod-bands
    chan = (rel >= 1.0) & ~protect
    if not chan.any():
        return z, chan, 0.0
    dch = depth_field * a * dshare * np.clip(rel ** 0.35, 0, 1)
    wch = np.maximum(minimum_width_m, width_field * wshare * np.clip(rel, 1, 64) ** 0.25)
    dist, (iy, ix) = district_nearest_metric(chan, geometry)
    d_near = dch[iy, ix]; w_near = wch[iy, ix]; ff = floor_frac[iy, ix]
    del iy, ix
    t = np.clip(dist / np.maximum(w_near, 1e-6), 0, 1)
    prof = np.where(t < ff, 1.0, ((1.0 - t) / np.maximum(1.0 - ff, 1e-6)) ** 1.6)
    cut = np.where(dist <= w_near, d_near * prof, 0.0)
    del dist, t, prof, d_near, w_near, ff
    cut[protect] = 0.0
    z64 = z.astype(np.float64)
    out = z64 - cut
    out = np.where(land_floor & (out < 1.0), np.minimum(z64, 1.0), out)
    rr = recv.reshape(H, W); valid = rr >= 0
    flat = out.ravel()
    rz = np.where(valid.ravel(), flat[np.clip(rr.ravel(), 0, H * W - 1)], -1e9)
    lim = np.minimum(rz - 0.1, z64.ravel())
    m = (~protect.ravel()) & (flat < lim) & (cut.ravel() > 0)
    flat[m] = lim[m]
    out = np.minimum(flat.reshape(H, W), z_orig.astype(np.float64) + 1e-6)
    return out.astype(np.float32), chan, float(cut.max())



def district_boundary_distance(frame):
    """Distance in metres to the nearest boundary cell centre of a lat/lon frame.

    On each constant-latitude edge the closest longitude is the query column.
    On each meridian the dot-product maximum occurs at atan2(sin(phi),
    cos(phi)*cos(delta_lon)); the two enclosing sampled rows and endpoints
    suffice. This avoids a large KD-tree search for every interior cell.
    """
    import cearoi_metric_v1 as metric
    h,w=frame['H'],frame['W']
    district_latlon_geometry(frame,(h,w))
    lat_n=frame['lat_n']-.5*frame['dlat_deg']
    lat_s=frame['lat_n']-(h-.5)*frame['dlat_deg']
    lon_w=frame['lon_w']+.5*frame['dlon_deg']
    lon_e=frame['lon_w']+(w-.5)*frame['dlon_deg']
    longitude=frame['lon_w']+(np.arange(w)[None,:]+.5)*frame['dlon_deg']
    result=np.empty((h,w),float)
    for start in range(0,h,64):
        rows=np.arange(start,min(start+64,h))[:,None]
        latitude=frame['lat_n']-(rows+.5)*frame['dlat_deg']
        closest=np.broadcast_to(np.minimum(latitude-lat_s,lat_n-latitude)*metric.KM_PER_DEG,
                                (len(rows),w)).copy()
        for edge in (lon_w,lon_e):
            optimum=np.degrees(np.arctan2(np.sin(np.radians(latitude)),
                np.cos(np.radians(latitude))*np.cos(np.radians(longitude-edge))))
            fractional=(frame['lat_n']-optimum)/frame['dlat_deg']-.5
            low=np.clip(np.floor(fractional),0,h-1)
            high=np.clip(np.ceil(fractional),0,h-1)
            for candidate in (low,high,np.zeros_like(low),np.full_like(low,h-1)):
                target_lat=frame['lat_n']-(candidate+.5)*frame['dlat_deg']
                closest=np.minimum(closest,metric.gc_km(latitude,longitude,target_lat,edge))
        result[start:start+len(rows)]=closest*1000.
    return np.maximum(result,0.)


def district_metric_chart(frame):
    """Local orthographic metre coordinates with an explicit distortion bound.

    Tangential scale is one; radial scale is cos(angular distance). Refuse
    a frame outside one degree from its centre rather than silently stretching
    the nominal initialization wavelengths. This is a noise chart, not DEM data.
    """
    import cearoi_metric_v1 as M
    g,metric=district_latlon_geometry(frame,(frame['H'],frame['W']))
    lat,lon=g.latlon(np.arange(frame['H'])[:,None],np.arange(frame['W'])[None,:])
    phi=np.radians(lat);phi0=np.radians(frame['lat_n']-frame['H']*frame['dlat_deg']/2.)
    dl=np.radians(lon-(frame['lon_w']+frame['W']*frame['dlon_deg']/2.))
    cosine=np.sin(phi0)*np.sin(phi)+np.cos(phi0)*np.cos(phi)*np.cos(dl)
    minimum=float(cosine.min())
    if minimum < np.cos(np.radians(1.)):
        raise ValueError('Initialization chart exceeds one-degree angular radius')
    radius=M.KM_PER_DEG*180./np.pi*1000.
    east=radius*np.cos(phi)*np.sin(dl)
    north=radius*(np.cos(phi0)*np.sin(phi)-np.sin(phi0)*np.cos(phi)*np.cos(dl))
    return east,north,dict(projection='local orthographic',minimum_radial_scale=minimum,
        maximum_linear_distortion_fraction=1.-minimum,nominal_wavelength_units='chart metres')


def district_metric_noise(frame,seed,hurst,*,execution_scope=None):
    """Sample the existing seeded lattice through a bounded physical chart."""
    shape=(frame['H'],frame['W'])
    main_cap,chart_cap=district_execution_limits(shape,frame,execution_scope)
    if frame['H']*frame['W']>main_cap:
        raise ValueError('Component generation cap remains 262144 cells')
    east,north,record=district_metric_chart(frame)
    _,metric=district_latlon_geometry(frame,shape)
    pitch=float(min(np.min(np.hypot(metric['gyy'],metric['gxy'])),np.min(np.hypot(metric['gyx'],metric['gxx']))))*1000.
    xx=(east-east.min())/pitch+2.;yy=(north.max()-north)/pitch+2.
    chart_shape=(int(np.ceil(yy.max()))+3,int(np.ceil(xx.max()))+3)
    if np.prod(chart_shape)>chart_cap or (execution_scope is not None and list(chart_shape)!=execution_scope['chart_shape']):
        raise ValueError('Physical initialization chart exceeds bounded auxiliary grid')
    lattice=NZ.value_noise(chart_shape,4000./pitch,seed,'district-initialization',
        octaves=6,persistence=2.**(-hurst))
    noise=ndimage.map_coordinates(lattice.astype(float),[yy,xx],order=3,mode='nearest',prefilter=True)
    sd=float(noise.std())
    if not np.isfinite(sd) or sd<=0:raise ValueError('Degenerate initialization chart')
    noise=(noise-noise.mean())/sd
    record.update(chart_pitch_m=pitch,chart_shape=list(chart_shape),nominal_largest_lattice_m=4000.,
        native_source_patch=False,normalization='whole component zero mean and unit variance')
    return noise,record


def district_control_distance(authored,context,frame):
    """Spherical distance to fixed centres; fast rectangle plus sparse controls.

    The common numerical context is a rectangular collar. Its nearest cell to
    an interior query is on the first fixed ring. Generic small masks retain
    the existing spherical nearest-centre implementation.
    """
    import cearoi_metric_v1 as M
    shape=(frame['H'],frame['W']);g,_=district_latlon_geometry(frame,shape)
    authored=np.asarray(authored);context=np.asarray(context)
    if any(x.shape!=shape or x.dtype!=bool for x in (authored,context)):
        raise ValueError('Registered boolean distance controls required')
    fixed=authored|context
    if not fixed.any():raise ValueError('At least one fixed distance control required')
    y,x=np.nonzero(~context)
    if not len(y):return np.zeros(shape,float)
    y0,y1,x0,x1=map(int,(y.min(),y.max(),x.min(),x.max()))
    rectangle=np.zeros(shape,bool);rectangle[y0:y1+1,x0:x1+1]=True
    if (y0>0 and x0>0 and y1<shape[0]-1 and x1<shape[1]-1
            and np.array_equal(rectangle,~context) and np.count_nonzero(authored&~context)<=64):
        sub=dict(frame,H=y1-y0+3,W=x1-x0+3,lat_n=frame['lat_n']-(y0-1)*frame['dlat_deg'],lon_w=frame['lon_w']+(x0-1)*frame['dlon_deg'])
        distance=np.zeros(shape,float)
        distance[y0:y1+1,x0:x1+1]=district_boundary_distance(sub)[1:-1,1:-1]
        ay,ax=np.nonzero(authored&~context)
        for start in range(0,shape[0],64):
            ys=np.arange(start,min(start+64,shape[0]))[:,None]
            lat,lon=g.latlon(ys,np.arange(shape[1])[None,:])
            for cy,cx in zip(ay,ax):
                la,lo=g.latlon(cy,cx)
                distance[start:start+len(ys)]=np.minimum(distance[start:start+len(ys)],M.gc_km(lat,lon,la,lo)*1000.)
        return distance
    if np.prod(shape)>262144:raise ValueError('Large irregular context needs a measured distance bound')
    return district_nearest_metric(fixed,g)[0]


def district_metric_relief(height,mask,frame,window_m=1000.,stride_m=250.):
    """Complete physical windows without rounding a kilometre to cell counts.

    Meridian extent and centre-parallel extent are exactly window_m. The
    angular rectangle's east-west span varies with latitude; this definition
    follows the registered row metric. Evaluate extrema at interior grid knots
    and bilinear clipped boundaries. Every interpolation contributor must be
    eligible; excluded cells never contribute. Returns values and centre yx.
    """
    from numba import njit
    h=np.asarray(height);m=np.asarray(mask);shape=(frame['H'],frame['W'])
    _,metric=district_latlon_geometry(frame,shape)
    if h.shape!=shape or m.shape!=shape or m.dtype!=bool or not np.isfinite(h[m]).all():
        raise ValueError('Finite registered relief support required')
    if not np.isfinite([window_m,stride_m]).all() or min(window_m,stride_m)<=0:
        raise ValueError('Positive physical window and stride required')
    dy=float(np.hypot(metric['gyy'][0,0],metric['gxy'][0,0]))*1000.
    dx=np.hypot(metric['gyx'][:,0],metric['gxx'][:,0])*1000.
    @njit(cache=False)
    def measure(z,eligible,dy,dx,span,stride):
        values=[];ys=[];xs=[]
        for y in range(0,z.shape[0],max(1,int(round(stride/dy)))):
            ya=y-span/(2*dy);yb=y+span/(2*dy)
            if ya<0 or yb>z.shape[0]-1:continue
            iy0=int(np.floor(ya));iy1=int(np.ceil(yb))
            for x in range(0,z.shape[1],max(1,int(round(stride/dx[y])))):
                xa=x-span/(2*dx[y]);xb=x+span/(2*dx[y])
                if xa<0 or xb>z.shape[1]-1:continue
                ix0=int(np.floor(xa));ix1=int(np.ceil(xb));valid=True
                for iy in range(iy0,iy1+1):
                    for ix in range(ix0,ix1+1):
                        if not eligible[iy,ix]:valid=False
                if not valid:continue
                low=np.inf;high=-np.inf
                for iy in range(iy0,iy1+1):
                    qy=max(ya,min(yb,float(iy)));jy=int(np.floor(qy));fy=qy-jy;ky=min(jy+1,z.shape[0]-1)
                    for ix in range(ix0,ix1+1):
                        qx=max(xa,min(xb,float(ix)));jx=int(np.floor(qx));fx=qx-jx;kx=min(jx+1,z.shape[1]-1)
                        v=(1-fy)*((1-fx)*z[jy,jx]+fx*z[jy,kx])+fy*((1-fx)*z[ky,jx]+fx*z[ky,kx])
                        low=min(low,v);high=max(high,v)
                values.append(high-low);ys.append(y);xs.append(x)
        return values,ys,xs
    values,ys,xs=measure(np.where(m,h,0.).astype(float),m,dy,dx,float(window_m),float(stride_m))
    return np.asarray(values,float),np.column_stack((ys,xs)).astype(np.int64)


def district_receiving_roots(receiver, ports):
    """Declared-outlet roots, preserving -1 for unaccounted interior terminals.

    REUSE CHECK: route v3 owns topological order and terminal propagation.
    Raw steepest descent has no cycle; malformed or cyclic inputs refuse.
    This replaces the height-sort/Python walk without changing its semantics.
    """
    import cearoi_route_v3 as route
    r=np.asarray(receiver);p=np.asarray(ports)
    if (r.ndim!=1 or r.dtype.kind not in 'iu' or p.shape!=r.shape or p.dtype!=bool
            or not r.size or np.any(r>=r.size) or np.any(r < -1) or np.any(r[p]>=0)):
        raise ValueError('Registered raw receivers and terminal outlet flags required')
    order,acyclic=route.kahn_order(r,np.ones(r.size,bool))
    if not acyclic:raise ValueError('Raw receiving graph contains a cycle')
    roots=route.destinations(order,r,p)
    roots[~p[roots]]=-1
    return roots


def district_execution_limits(shape,frame,scope):
    """Exact approved profile dimensions, not a global cap increase.

    The adapter binds authority and identities. Small scopes permit analytical
    regressions; this producer independently refuses larger/unregistered shapes.
    """
    if scope is None:return 262144,1048576
    if (not isinstance(scope,dict) or set(scope)!={'metric_frame','main_shape','chart_shape'}
            or not isinstance(frame,dict) or scope['metric_frame']!=frame
            or not isinstance(scope['main_shape'],list) or list(shape)!=scope['main_shape']
            or len(shape)!=2 or any(type(x) is not int or x<3 for x in scope['main_shape'])
            or tuple(shape)!=(frame.get('H'),frame.get('W'))
            or not isinstance(scope['chart_shape'],list) or len(scope['chart_shape'])!=2
            or any(type(x) is not int or x<3 for x in scope['chart_shape'])):
        raise ValueError('Exact registered execution scope required')
    n=int(np.prod(shape));m=int(np.prod(scope['chart_shape']))
    if n>11864181 or m>12306987 or m<n:
        raise ValueError('Execution scope exceeds measured inland dimensions')
    return n,m


def carve_reference_district_network_first(base_m, authored_fixed=None, context_fixed=None,
                            outlets=None, targets=None, *, spacing_m=50., seed=0,
                            taper_m=1000., enabled=False, metric_frame=None, execution_scope=None, construction=None):
    """Network-first bounded component (v148), not scientific terrain acceptance.

    REUSE CHECK: world_model.network_first.construct owns the construction. This wrapper reuses the
    registered noise, control distance, metric geometry, execution limits and raw steepest-descent
    check of carve_reference_district_feasible. No projector is called and no error reference exists.
    ALL districts still require 7-15 qualified varied Earth landscapes and before/after morphology,
    topology and novelty review. Inputs are scalar targets, never Earth patches.
    Author 2026-11-15 D-8: authored water levels hold and relief is built upward from them.
    D-9: the raise limit is raise_relief_factor times the 1 km relief target (2 as approved) and the
    channel layout is designed for the relief target itself.
    KNOWN LIMIT: channel levels are inherited from fixed roots, so the coarse base must be near
    level across the component. A base with real fall across it is refused by the registered limits.
    """
    base = np.asarray(base_m)
    if not enabled:
        return base.copy(), {}, dict(enabled=False, terrain_changed=False)
    if metric_frame is None:
        raise ValueError('Network-first construction requires a registered metric frame')
    if base.ndim != 2 or base.dtype != np.float32 or not np.isfinite(base).all() or base.size > district_execution_limits(base.shape,metric_frame,execution_scope)[0] or min(base.shape) < 41:
        raise ValueError('Finite bounded float32 terrain with 1 km support required')
    if (not isinstance(construction, dict) or set(construction) != {'raise_relief_factor', 'max_lower_m'}
            or any(type(v) not in (int, float) or not np.isfinite(v) or v <= 0 for v in construction.values())
            or construction['raise_relief_factor'] < 1):
        raise ValueError('Explicit network-first construction required')
    metric_geometry, metric = district_latlon_geometry(metric_frame, base.shape)
    spacing_m=float(min(np.min(np.hypot(metric['gyy'],metric['gxy'])),np.min(np.hypot(metric['gyx'],metric['gxx']))))*1000.
    if type(seed) is not int or not np.isfinite(taper_m) or taper_m < spacing_m:
        raise ValueError('Explicit seed and physical context taper required')
    masks = [np.asarray(a) for a in (authored_fixed, context_fixed, outlets)]
    if any(m.shape != base.shape or m.dtype != bool for m in masks):
        raise ValueError('Registered boolean control masks required')
    authored, context, receiving = masks
    fixed = authored | context
    boundary = np.zeros(base.shape, bool); boundary[[0,-1],:] = True; boundary[:,[0,-1]] = True
    if not receiving.any() or not fixed[receiving].all() or (receiving & ~boundary).any() or not fixed[boundary].all():
        raise ValueError('Explicit fixed context boundary and receiving outlets required')
    keys = {'slope_p50_deg','slope_p90_deg','relief_1km_mw_m','structure_hurst'}
    if not isinstance(targets,dict) or set(targets) != keys or any(type(v) not in (int,float) or not np.isfinite(v) for v in targets.values()):
        raise ValueError('Only finite scalar conditioning targets accepted')
    if not (0 < targets['slope_p50_deg'] <= targets['slope_p90_deg'] < 90 and targets['relief_1km_mw_m'] > 0 and 0 < targets['structure_hurst'] < 1):
        raise ValueError('Unsupported slope, relief or roughness target')
    if fixed.all():
        raise ValueError('No editable component support')
    from world_model import network_first
    noise, noise_geometry = district_metric_noise(metric_frame, seed, targets['structure_hurst'],execution_scope=execution_scope)
    distance = district_control_distance(authored,context,metric_frame)
    design = float(targets['relief_1km_mw_m'])
    limit = float(construction['raise_relief_factor'])*design
    # A cell in both masks is fixed either way; the constructor wants the two roles disjoint.
    result, built, constructor = network_first.construct(base, authored & ~context, context, receiving, metric, noise, distance,
        targets=targets, max_raise_m=limit, max_lower_m=float(construction['max_lower_m']), taper_m=float(taper_m),
        design_relief_m=design)
    g = [metric[k].astype(np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
    raw_receiver, lengths = E5.steepest_receivers(result.astype(float).ravel(),receiving.ravel(),*g,*base.shape,False)
    raw_receiver = np.asarray(raw_receiver).reshape(base.shape).astype(np.int32, copy=False)
    linked = raw_receiver.ravel() >= 0
    raw_downhill = bool(np.all(result.ravel()[linked] > result.ravel()[raw_receiver.ravel()[linked]]))
    terminals = (raw_receiver < 0) & ~receiving
    if not np.array_equal(result[fixed],base[fixed]):
        raise ValueError('Fixed control custody failed')
    rise = result.astype(float)-base
    stages = dict(receiver=raw_receiver, forest_receiver=built['receiver'], drainage_area_m2=built['drainage_area_m2'],
        channel=built['channel'], root=built['root'], root_level_m=built['root_level_m'], channel_rise_m=built['channel_rise_m'],
        hillslope_cells=built['hillslope_cells'], hillslope_travel_m=built['hillslope_travel_m'],
        upper_m=built['upper_m'], lower_m=built['lower_m'], capped=built['capped'])
    report = dict(enabled=True,terrain_changed=not np.array_equal(result,base),
        method='network_first_trunks_forest_channels_hillslopes',
        source_patch_inputs=False,seed=seed,seed_schema=SS.SEED_SCHEMA,
        realized_seed=SS.feature_seed(NZ.PROJECT_SEED,'noise-v1',seed,'district-initialization',0),
        targets=targets,spacing_m=spacing_m,context_taper_m=taper_m,construction=dict(construction),
        raise_limit_m=limit,design_relief_m=design,constructor=constructor,
        metric_kind='registered_latlon',metric_frame=metric_frame,noise_geometry=noise_geometry,
        noise_role='routing cost and hillslope gradient factor; never a height',
        mean_rise_editable_m=float(rise[~fixed].mean()),maximum_rise_m=float(rise.max()),maximum_lowering_m=float(-rise.min()),
        lifted_pits=constructor['lifted_pits'], breached_cells=constructor['breached_cells'],
        conditioning_applied=bool(constructor['lifted_pits'] or constructor['breached_cells']),
        final_conditioning_raises=constructor['lifted_pits'], projection_applied=False, error_reference=None,
        raw_interior_terminals=int(terminals.sum()),raw_edges_downhill=raw_downhill,
        fixed_cells=int(fixed.sum()),authored_fixed_cells=int(authored.sum()),
        context_boundary_is_authored_geography=False,physical_erosion_steps=0,
        component_drainage_pass=bool(constructor['drains_by_construction']) and not terminals.any() and raw_downhill,
        author_decisions=['2026-11-15 D-8 authored river level holds','2026-11-15 D-9 raise limit twice the relief target'],
        production_authorized=False,scientific_acceptance=False,novelty_qualified=False,
        required_recomputation=['hydrology','climate','refinement','joins','morphology','gis_export'])
    return result,stages,report


# Named plains forms of the network-first route (v149). Values are those run on the frozen fixture
# (evidence/nf15 probe_r49); 0.6667 is kept as written there so the producer reproduces those heights.
NETWORK_FIRST_PLAINS_FORMS = {
    'plains_feathered_graded_v1': dict(channel_relief_share=0.6667, channel_profile='saturating', upland_ratio=0.65,
        design_over_relief_target=1.5, cost_contrast=2., hillslope_form='graded'),
    'plains_continuous_v1': dict(channel_relief_share=0.6667, channel_profile='saturating', upland_ratio=0.65,
        design_over_relief_target=1.5, cost_contrast=2., hillslope_form='envelope'),
}

def carve_reference_district_network_first_form(base_m, authored_fixed=None, context_fixed=None,
                            outlets=None, targets=None, *, spacing_m=50., seed=0,
                            taper_m=1000., enabled=False, metric_frame=None, execution_scope=None, construction=None):
    """Network-first bounded component in a named plains form (v149), not scientific terrain acceptance.

    construction['form'] names one entry of NETWORK_FIRST_PLAINS_FORMS; no free settings are accepted.
    plains_feathered_graded_v1 is the form the author chose on the fixture plates (D-21, D-22, D-23):
    saturating channels levelling off at 0.65 of the design relief, design relief 1.5 times the 1 km
    relief target (both measured on five qualified plains examples, D-19), routing contrast 2, and
    hillsides joined to their valley with the jumps cut back to ramps at the local gradient.
    plains_continuous_v1 is the kept variant (one continuous surface, no roll-over).

    REUSE CHECK: world_model.network_first.construct owns the construction. This wrapper reuses the
    registered noise, control distance, metric geometry, execution limits and raw steepest-descent
    check of carve_reference_district_feasible. No projector is called and no error reference exists.
    ALL districts still require 7-15 qualified varied Earth landscapes and before/after morphology,
    topology and novelty review. Inputs are scalar targets, never Earth patches.
    Author 2026-11-15 D-8: authored water levels hold and relief is built upward from them.
    D-9: the raise limit is raise_relief_factor times the 1 km relief target (2 as approved) and the
    channel layout is designed for the relief target itself.
    KNOWN LIMIT: channel levels are inherited from fixed roots, so the coarse base must be near
    level across the component. A base with real fall across it is refused by the registered limits.
    """
    base = np.asarray(base_m)
    if not enabled:
        return base.copy(), {}, dict(enabled=False, terrain_changed=False)
    if metric_frame is None:
        raise ValueError('Network-first construction requires a registered metric frame')
    if base.ndim != 2 or base.dtype != np.float32 or not np.isfinite(base).all() or base.size > district_execution_limits(base.shape,metric_frame,execution_scope)[0] or min(base.shape) < 41:
        raise ValueError('Finite bounded float32 terrain with 1 km support required')
    if (not isinstance(construction, dict) or set(construction) != {'raise_relief_factor', 'max_lower_m', 'form'}
            or construction['form'] not in NETWORK_FIRST_PLAINS_FORMS
            or any(type(v) not in (int, float) or not np.isfinite(v) or v <= 0 for k, v in construction.items() if k != 'form')
            or construction['raise_relief_factor'] < 1):
        raise ValueError('Explicit network-first construction required')
    metric_geometry, metric = district_latlon_geometry(metric_frame, base.shape)
    spacing_m=float(min(np.min(np.hypot(metric['gyy'],metric['gxy'])),np.min(np.hypot(metric['gyx'],metric['gxx']))))*1000.
    if type(seed) is not int or not np.isfinite(taper_m) or taper_m < spacing_m:
        raise ValueError('Explicit seed and physical context taper required')
    masks = [np.asarray(a) for a in (authored_fixed, context_fixed, outlets)]
    if any(m.shape != base.shape or m.dtype != bool for m in masks):
        raise ValueError('Registered boolean control masks required')
    authored, context, receiving = masks
    fixed = authored | context
    boundary = np.zeros(base.shape, bool); boundary[[0,-1],:] = True; boundary[:,[0,-1]] = True
    if not receiving.any() or not fixed[receiving].all() or (receiving & ~boundary).any() or not fixed[boundary].all():
        raise ValueError('Explicit fixed context boundary and receiving outlets required')
    keys = {'slope_p50_deg','slope_p90_deg','relief_1km_mw_m','structure_hurst'}
    if not isinstance(targets,dict) or set(targets) != keys or any(type(v) not in (int,float) or not np.isfinite(v) for v in targets.values()):
        raise ValueError('Only finite scalar conditioning targets accepted')
    if not (0 < targets['slope_p50_deg'] <= targets['slope_p90_deg'] < 90 and targets['relief_1km_mw_m'] > 0 and 0 < targets['structure_hurst'] < 1):
        raise ValueError('Unsupported slope, relief or roughness target')
    if fixed.all():
        raise ValueError('No editable component support')
    from world_model import network_first
    noise, noise_geometry = district_metric_noise(metric_frame, seed, targets['structure_hurst'],execution_scope=execution_scope)
    distance = district_control_distance(authored,context,metric_frame)
    form = dict(NETWORK_FIRST_PLAINS_FORMS[construction['form']])
    relief = float(targets['relief_1km_mw_m'])
    design = float(form.pop('design_over_relief_target'))*relief
    limit = float(construction['raise_relief_factor'])*relief
    # A cell in both masks is fixed either way; the constructor wants the two roles disjoint.
    result, built, constructor = network_first.construct(base, authored & ~context, context, receiving, metric, noise, distance,
        targets=targets, max_raise_m=limit, max_lower_m=float(construction['max_lower_m']), taper_m=float(taper_m),
        design_relief_m=design, **form)
    g = [metric[k].astype(np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
    raw_receiver, lengths = E5.steepest_receivers(result.astype(float).ravel(),receiving.ravel(),*g,*base.shape,False)
    raw_receiver = np.asarray(raw_receiver).reshape(base.shape).astype(np.int32, copy=False)
    linked = raw_receiver.ravel() >= 0
    raw_downhill = bool(np.all(result.ravel()[linked] > result.ravel()[raw_receiver.ravel()[linked]]))
    terminals = (raw_receiver < 0) & ~receiving
    if not np.array_equal(result[fixed],base[fixed]):
        raise ValueError('Fixed control custody failed')
    rise = result.astype(float)-base
    stages = dict(receiver=raw_receiver, forest_receiver=built['receiver'], drainage_area_m2=built['drainage_area_m2'],
        channel=built['channel'], root=built['root'], root_level_m=built['root_level_m'], channel_rise_m=built['channel_rise_m'],
        hillslope_cells=built['hillslope_cells'], hillslope_travel_m=built['hillslope_travel_m'],
        upper_m=built['upper_m'], lower_m=built['lower_m'], capped=built['capped'])
    report = dict(enabled=True,terrain_changed=not np.array_equal(result,base),
        method='network_first_trunks_forest_channels_hillslopes',
        form=construction['form'],form_settings=dict(NETWORK_FIRST_PLAINS_FORMS[construction['form']]),
        source_patch_inputs=False,seed=seed,seed_schema=SS.SEED_SCHEMA,
        realized_seed=SS.feature_seed(NZ.PROJECT_SEED,'noise-v1',seed,'district-initialization',0),
        targets=targets,spacing_m=spacing_m,context_taper_m=taper_m,construction=dict(construction),
        raise_limit_m=limit,design_relief_m=design,constructor=constructor,
        metric_kind='registered_latlon',metric_frame=metric_frame,noise_geometry=noise_geometry,
        noise_role='routing cost and hillslope gradient factor; never a height',
        mean_rise_editable_m=float(rise[~fixed].mean()),maximum_rise_m=float(rise.max()),maximum_lowering_m=float(-rise.min()),
        lifted_pits=constructor['lifted_pits'], breached_cells=constructor['breached_cells'],
        conditioning_applied=bool(constructor['lifted_pits'] or constructor['breached_cells']),
        final_conditioning_raises=constructor['lifted_pits'], projection_applied=False, error_reference=None,
        raw_interior_terminals=int(terminals.sum()),raw_edges_downhill=raw_downhill,
        fixed_cells=int(fixed.sum()),authored_fixed_cells=int(authored.sum()),
        context_boundary_is_authored_geography=False,physical_erosion_steps=0,
        component_drainage_pass=bool(constructor['drains_by_construction']) and not terminals.any() and raw_downhill,
        author_decisions=['2026-11-15 D-8 authored river level holds','2026-11-15 D-9 raise limit twice the relief target',
            '2026-11-15 D-19 measured upland ratios','2026-11-15 D-22 steps removed','2026-11-15 D-23 integrate the form'],
        production_authorized=False,scientific_acceptance=False,novelty_qualified=False,
        required_recomputation=['hydrology','climate','refinement','joins','morphology','gis_export'])
    return result,stages,report


# v150: the chosen plains form with valley floors following the coarse surface (network_first
# floor_mode='surface'). For a base with real fall across the component, which the two forms above
# refuse; on a near-level base it stays within a few decimetres of plains_feathered_graded_v1
# (evidence/nf15 probe_r56). The KNOWN LIMIT in the function's docstring does not apply to this form.
NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_v1'] = dict(
    NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_v1'], floor_mode='surface')


# v151: the floors-follow form with large channels running on the coarse surface. Channels at or above
# a drainage area solved for each frame do not climb, so the summed rise of the smaller ones fits under
# the level-off height on a frame of any size (evidence/ri16 probe_r9, probe_r10). Tested cost: valleys
# stand closer together than on the qualified examples. plains_feathered_graded_follow_v1 is unchanged.
NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_level_v1'] = dict(
    NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_v1'], level_channel_quantile=0.9)


# v152: the level-plain interior form, the level-channel form plus a bounded height texture from the
# registered noise (network_first texture_share, 0.2 of the design relief). Built for the registered
# level-plain class ranges (D-50), whose slope p90 floor and Hurst ceiling the untextured form misses
# by about 2 percent (evidence/lb19 probe_r6); with the texture all four ranges pass on the frozen
# fixture and the 509 by 509 plane (evidence/lf20 probe_r1). plains_feathered_graded_follow_level_v1
# is unchanged.
NETWORK_FIRST_PLAINS_FORMS['plains_level_interior_v1'] = dict(
    NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_level_v1'], texture_share=0.2)


def carve_reference_district_network_first_native(base_m, authored_fixed=None, context_fixed=None,
                            outlets=None, targets=None, *, spacing_m=50., seed=0,
                            taper_m=1000., enabled=False, metric_frame=None, execution_scope=None, construction=None, pit_repair_parent_m):
    """Build a bounded floors-follow component on its native float64 parent."""
    base = np.asarray(base_m)
    if not enabled:
        return base.copy(), {}, dict(enabled=False, terrain_changed=False)
    parent = np.asarray(pit_repair_parent_m)
    if (parent.dtype != np.float64 or parent.shape != base.shape or base.dtype != np.float32
            or not np.isfinite(parent).all() or not np.array_equal(parent.astype(np.float32).view(np.uint32), base.view(np.uint32))):
        raise ValueError('Native parent must round bit-exactly to the float32 base')
    if execution_scope is not None:
        raise ValueError('Native repair is bounded-component only')
    if metric_frame is None:
        raise ValueError('Network-first construction requires a registered metric frame')
    if base.ndim != 2 or base.dtype != np.float32 or not np.isfinite(base).all() or base.size > district_execution_limits(base.shape,metric_frame,execution_scope)[0] or min(base.shape) < 41:
        raise ValueError('Finite bounded float32 terrain with 1 km support required')
    if (not isinstance(construction, dict) or set(construction) != {'raise_relief_factor', 'max_lower_m', 'form'}
            or construction['form'] not in NETWORK_FIRST_PLAINS_FORMS
            or any(type(v) not in (int, float) or not np.isfinite(v) or v <= 0 for k, v in construction.items() if k != 'form')
            or construction['raise_relief_factor'] < 1):
        raise ValueError('Explicit network-first construction required')
    metric_geometry, metric = district_latlon_geometry(metric_frame, base.shape)
    spacing_m=float(min(np.min(np.hypot(metric['gyy'],metric['gxy'])),np.min(np.hypot(metric['gyx'],metric['gxx']))))*1000.
    if type(seed) is not int or not np.isfinite(taper_m) or taper_m < spacing_m:
        raise ValueError('Explicit seed and physical context taper required')
    masks = [np.asarray(a) for a in (authored_fixed, context_fixed, outlets)]
    if any(m.shape != base.shape or m.dtype != bool for m in masks):
        raise ValueError('Registered boolean control masks required')
    authored, context, receiving = masks
    fixed = authored | context
    boundary = np.zeros(base.shape, bool); boundary[[0,-1],:] = True; boundary[:,[0,-1]] = True
    if not receiving.any() or not fixed[receiving].all() or (receiving & ~boundary).any() or not fixed[boundary].all():
        raise ValueError('Explicit fixed context boundary and receiving outlets required')
    keys = {'slope_p50_deg','slope_p90_deg','relief_1km_mw_m','structure_hurst'}
    if not isinstance(targets,dict) or set(targets) != keys or any(type(v) not in (int,float) or not np.isfinite(v) for v in targets.values()):
        raise ValueError('Only finite scalar conditioning targets accepted')
    if not (0 < targets['slope_p50_deg'] <= targets['slope_p90_deg'] < 90 and targets['relief_1km_mw_m'] > 0 and 0 < targets['structure_hurst'] < 1):
        raise ValueError('Unsupported slope, relief or roughness target')
    if fixed.all():
        raise ValueError('No editable component support')
    from world_model import network_first_v2
    noise, noise_geometry = district_metric_noise(metric_frame, seed, targets['structure_hurst'],execution_scope=execution_scope)
    distance = district_control_distance(authored,context,metric_frame)
    form = dict(NETWORK_FIRST_PLAINS_FORMS[construction['form']])
    relief = float(targets['relief_1km_mw_m'])
    design = float(form.pop('design_over_relief_target'))*relief
    limit = float(construction['raise_relief_factor'])*relief
    # A cell in both masks is fixed either way; the constructor wants the two roles disjoint.
    result, built, constructor = network_first_v2.construct(base, authored & ~context, context, receiving, metric, noise, distance,
        targets=targets, max_raise_m=limit, max_lower_m=float(construction['max_lower_m']), taper_m=float(taper_m),
        design_relief_m=design, pit_repair_parent_m=parent, **form)
    g = [metric[k].astype(np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
    raw_receiver, lengths = E5.steepest_receivers(result.astype(float).ravel(),receiving.ravel(),*g,*base.shape,False)
    raw_receiver = np.asarray(raw_receiver).reshape(base.shape).astype(np.int32, copy=False)
    linked = raw_receiver.ravel() >= 0
    raw_downhill = bool(np.all(result.ravel()[linked] > result.ravel()[raw_receiver.ravel()[linked]]))
    terminals = (raw_receiver < 0) & ~receiving
    if not np.array_equal(result[fixed].view(np.uint64), parent[fixed].view(np.uint64)):
        raise ValueError('Fixed control custody failed')
    rise = result-parent
    stages = dict(receiver=raw_receiver, forest_receiver=built['receiver'], drainage_area_m2=built['drainage_area_m2'],
        channel=built['channel'], root=built['root'], root_level_m=built['root_level_m'], channel_rise_m=built['channel_rise_m'],
        hillslope_cells=built['hillslope_cells'], hillslope_travel_m=built['hillslope_travel_m'],
        upper_m=built['upper_m'], lower_m=built['lower_m'], capped=built['capped'])
    report = dict(enabled=True,terrain_changed=not np.array_equal(result,parent),
        method='network_first_native',
        form=construction['form'],form_settings=dict(NETWORK_FIRST_PLAINS_FORMS[construction['form']]),
        source_patch_inputs=False,seed=seed,seed_schema=SS.SEED_SCHEMA,
        realized_seed=SS.feature_seed(NZ.PROJECT_SEED,'noise-v1',seed,'district-initialization',0),
        targets=targets,spacing_m=spacing_m,context_taper_m=taper_m,construction=dict(construction),
        raise_limit_m=limit,design_relief_m=design,constructor=constructor,
        metric_kind='registered_latlon',metric_frame=metric_frame,noise_geometry=noise_geometry,
        noise_role='routing cost and hillslope gradient factor; never a height',
        mean_rise_editable_m=float(rise[~fixed].mean()),maximum_rise_m=float(rise.max()),maximum_lowering_m=float(-rise.min()),
        lifted_pits=constructor['lifted_pits'], breached_cells=constructor['breached_cells'],
        conditioning_applied=bool(constructor['lifted_pits'] or constructor['breached_cells']),
        final_conditioning_raises=constructor['lifted_pits'], projection_applied=False, error_reference=None,
        raw_interior_terminals=int(terminals.sum()),raw_edges_downhill=raw_downhill,
        fixed_cells=int(fixed.sum()),authored_fixed_cells=int(authored.sum()),
        context_boundary_is_authored_geography=False,physical_erosion_steps=0,
        component_drainage_pass=bool(constructor['drains_by_construction']) and not terminals.any() and raw_downhill,
        author_decisions=['2026-11-15 D-8 authored river level holds','2026-11-15 D-9 raise limit twice the relief target',
            '2026-11-15 D-19 measured upland ratios','2026-11-15 D-22 steps removed','2026-11-15 D-23 integrate the form'],
        production_authorized=False,scientific_acceptance=False,novelty_qualified=False,
        required_recomputation=['hydrology','climate','refinement','joins','morphology','gis_export'])
    return result,stages,report
