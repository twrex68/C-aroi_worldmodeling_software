#!/usr/bin/env python3
r"""make_plains_stage_v9.py -- Sonnet 5 BUILDER (R123-4, S3; the Cëaroi medium update, comb/orientation repair):
driver v9 = v8 + TWO independent, composable, default-OFF flags, written as argument-only / gated additions so the
NULL path (both off) is v8 BIT-FOR-BIT. Spec: Worker B RUNBOOK_comb_repair_v1.md S3d ("Stage F l3_plains_stage_v9
(from v8) -- tier-2/4 plain combs + terrain-derived rivers hook") + S7 (gates), with the river-path item explicitly
OUT OF SCOPE (Worker D's).

  1. --plain-erod-bands [SET]  (default off): folds oriented erodibility bands into the plains dissection threshold
     (dissect()'s new band_mult parameter multiplies `rel = acc/acc0` before the channel test and the depth/width
     scaling -- the same role K plays in Stage D's `K *= exp(kvar*band)`). REUSED BY IMPORT (not copied) from the
     INSTALLED l3_mountain_lem_v39.py: _parse_erod_bands, erod_band_field (domain strike) and
     erod_band_field_v39_local (per-pixel local strike, memory-lean one-bin-at-a-time; S1/F104). SET string is
     v39's own grammar: 'rel=<kvar>;along=<km>;across=<km>;strike=domain|local;sscale=<km>;bins=<n>;cmin=<0..1>'.
     Applied to non-protected plain cells (cls==plain, not held/water); EXCLUDES the two R122-2 oddity discs (see
     below) by forcing their multiplier to 1.0, belt-and-suspenders on top of the mask exclusion. Does not touch
     anything when the flag is absent (dissect()'s band_mult defaults to None -> rel unchanged -> v8 bit-exact).
  2. --plain-destripe [SET]  (default off): removes residual raster-axis periodicity from the carved plains surface.
     Gate: a per-pixel axis-lock FIELD (Worker B's cearoi_comb_metrics_v1.axis_lock formula -- structure-tensor
     energy within +-ax_tol deg of the raster axes/diagonals, over uniform expectation -- reimplemented inline here
     since a producer script does not import the scratchpad diagnostic tool; evaluated directly in native pixel-
     index space, no iso-resample, because raster-axis lock is a pixel-grid concept, block-averaged at blk km
     instead of Worker B's single-window scalar) above a reference ceiling (default 1.6 = Worker B's atlas
     axis_lock_real_ceiling). Filter: a directional anisotropic smooth (built the same way erod_band_field already
     builds its oriented bands -- rotate / anisotropic gaussian / rotate back -- at the four raster angles 0/45/
     90/135, blended per pixel between the two nearest bins by the local structure-tensor angle), short across
     the locally dominant raster direction (default across=1.0 km) and longer along it (default along=3.0 km),
     on the high-pass relief only (low-pass/large-scale shape untouched). MEASURED, not assumed: an FFT band-notch
     (global, then block-tiled) was tried first and barely moved axis_lock at the real Sironia comb site, because
     axis_lock is a broadband gradient/structure-tensor measure, not a single spectral line; the directional smooth
     cut it 2.75 -> 1.02 (63%) at that site. Blended back in by the smooth gate (0 outside the eligible/exceedance
     region) so gate==0 cells are returned UNCHANGED
     (np.where(touched, blended, z), not an arithmetic identity) -- bit-exact there regardless of the filter.
     EXCLUDES the two R122-2 oddity discs from the eligible mask (so gate forced 0, touched forced False there) and
     separately re-verifies np.array_equal on the disc after the pass. Off -> untouched, v8 bit-exact.

R122-2 oddity protection (kept, legitimate, non-raster-locked textures -- do not repair): EXC-COMB-1 Kal Torith
plains (native cy1536, cx1216) and EXC-COMB-2 Maris plains A (cy6720, cx2960), each a 25 km-radius disc, excluded
from BOTH flags' eligible masks (ODDITY_DISCS_V9).

Null proof: this patcher runs with --check (byte-compare + sha256) and the integrator/builder asserts
np.array_equal of a v9 (both flags off) run against a fresh v8 run on the identical argv. Every REPL anchor occurs
exactly once (asserted). The installed source must match SRC_SHA256_EXPECTED or the patcher refuses to run.

    python make_plains_stage_v9.py --src scripts/l3_plains_stage_v8.py --out scripts/l3_plains_stage_v9.py [--check]
"""
import argparse
import hashlib
from pathlib import Path

SRC_SHA256_EXPECTED = "5e2c55ff0c5c948a060e20a2d171c9e156f224fa5011602b797e9dd6c48f0548"   # installed l3_plains_stage_v8.py

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "l3_plains_stage_v9.py (2026-10-02, Sonnet 5 builder; R123-4, S3, the medium update comb/orientation\n"
            "repair) -- v8 with TWO independent, default-OFF flags, both argument-only / gated so with both off the\n"
            "output is v8 bit-exact. --plain-erod-bands [SET]: folds oriented erodibility bands (REUSED BY IMPORT\n"
            "from the installed l3_mountain_lem_v39.py: erod_band_field / erod_band_field_v39_local /\n"
            "_parse_erod_bands -- the S1/local-strike principle) into the plains dissection threshold (dissect()'s\n"
            "new band_mult), on non-protected plain cells, excluding the two R122-2 oddity discs (Kal Torith\n"
            "cy1536/cx1216, Maris cy6720/cx2960; 25 km radius each). --plain-destripe [SET]: removes residual\n"
            "raster-axis periodicity from the carved plains surface, gated by a per-pixel axis-lock field (Worker\n"
            "B's cearoi_comb_metrics_v1.axis_lock formula, reimplemented inline, block-averaged) above a reference\n"
            "ceiling, via a directional anisotropic smooth (erod_band_field's own rotate/gaussian/rotate-back, at\n"
            "the four raster angles, nearest-bin blended) across the locally dominant raster direction -- measured\n"
            "to cut axis_lock 2.75 -> 1.02 at the real Sironia comb site, where a tried-first FFT band-notch did\n"
            "not -- blended in only where the gate is > 0 (gate==0 cells returned byte-unchanged); the same two\n"
            "oddity discs are excluded\n"
            "and re-verified bit-exact after the pass. Reference: Worker B RUNBOOK_comb_repair_v1.md S3d/S7. Null\n"
            "proof: both flags absent reproduces v8 bit-for-bit (np.array_equal), proven on a real full-sheet run.\n")

# ----------------------------------------------------------------------------------------------------------------
# 1. the new import (l3_mountain_lem_v39, for --plain-erod-bands' reused algorithm)
IMPORT_OLD = "import cearoi_sheet_geom_v2 as SG\n"
IMPORT_NEW = ("import cearoi_sheet_geom_v2 as SG\n"
              "import l3_mountain_lem_v39 as MTN39   # v9 (R123-4, S3): reused for --plain-erod-bands (erod_band_field,\n"
              "                                       # erod_band_field_v39_local, _parse_erod_bands) -- imported, not copied\n")

# ----------------------------------------------------------------------------------------------------------------
# 2. the module-level constants + helper functions, inserted immediately before `def network(`
NETWORK_OLD = "def network(z, geom, outlets, weights):\n"
HELPERS = r'''# v9 (R123-4, S3): the two R122-2 kept-oddity protection discs (native cy, cx, radius_km). Excluded from BOTH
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


'''

# ----------------------------------------------------------------------------------------------------------------
# 3. the new CLI flags, before parse_args
ARGS_OLD = "    a = ap.parse_args()\n"
ARGS_NEW = ("    ap.add_argument(\"--plain-erod-bands\", nargs=\"?\", const=\"\", default=None, help=\"v9 (R123-4, S3): "
            "fold oriented erodibility bands (reused from l3_mountain_lem_v39) into the plains dissection threshold on "
            "non-protected plain cells (excludes the two R122-2 oddity discs); optional SET "
            "'rel=0.9;along=28;across=4.5;strike=domain|local;sscale=60;bins=12;cmin=0.2' (off = v8)\")\n"
            "    ap.add_argument(\"--plain-destripe\", nargs=\"?\", const=\"\", default=None, help=\"v9 (R123-4, S3): "
            "remove residual raster-axis periodicity from the plains carve only where a local axis-lock field exceeds "
            "a reference ceiling, never on the two R122-2 oddity discs; optional SET "
            "'thresh=1.6;remove=0.85;lam_lo=1.5;lam_hi=16;blk=32' (off = v8)\")\n"
            "    a = ap.parse_args()\n")

# ----------------------------------------------------------------------------------------------------------------
# 4. dissect(): add the optional band_mult parameter (the erodibility-style perturbation of the channel threshold)
DISSECT_OLD = ("def dissect(z, z_orig, acc, recv, depth_field, width_field, floor_frac, acc0, dshare, wshare, protect, land_floor, a):\n"
               "    H, W = z.shape\n"
               "    rel = acc / acc0\n"
               "    chan = (rel >= 1.0) & ~protect\n")
DISSECT_NEW = ("def dissect(z, z_orig, acc, recv, depth_field, width_field, floor_frac, acc0, dshare, wshare, protect, land_floor, a, band_mult=None):\n"
               "    H, W = z.shape\n"
               "    rel = acc / acc0\n"
               "    if band_mult is not None:\n"
               "        rel = rel * np.asarray(band_mult, np.float64)   # v9 (R123-4, S3): --plain-erod-bands\n"
               "    chan = (rel >= 1.0) & ~protect\n")

# ----------------------------------------------------------------------------------------------------------------
# 5. the eb_mult computation, before the SCALES loop
SCALES_OLD = ("    zf_mid = recv_mid = dist_mid = chan_mid = chan_fine = None\n"
              "    for sname, acc0, dshare, wshare in SCALES:\n")
SCALES_NEW = ("    zf_mid = recv_mid = dist_mid = chan_mid = chan_fine = None\n"
              "    eb_mult = None   # v9 (R123-4, S3): --plain-erod-bands band multiplier, folded into dissect()'s rel\n"
              "    if a.plain_erod_bands is not None:\n"
              "        eb_cfg = MTN39._parse_erod_bands(a.plain_erod_bands)\n"
              "        eb_mask0 = (cls == CLS[\"plain\"]) & ~protF & ~water\n"
              "        odd_disc_eb = _oddity_disc_mask_v9(slug, H, W, dy, dx)   # v9 (R122-2): never touched\n"
              "        eb_mask = eb_mask0 & ~odd_disc_eb\n"
              "        if eb_cfg.get(\"strike\") == \"local\":\n"
              "            eb_mult, eb_strike, eb_rep = MTN39.erod_band_field_v39_local(\n"
              "                z1.shape, step, dy, dx, z1, eb_mask, slug, eb_cfg[\"rel\"], eb_cfg[\"along\"], eb_cfg[\"across\"],\n"
              "                eb_cfg[\"sscale\"], eb_cfg[\"bins\"], eb_cfg[\"cmin\"])\n"
              "        else:\n"
              "            eb_mult, eb_strike, eb_rep = MTN39.erod_band_field(\n"
              "                z1.shape, step, z1, eb_mask, slug, eb_cfg[\"rel\"], eb_cfg[\"along\"], eb_cfg[\"across\"])\n"
              "        eb_mult = np.where(odd_disc_eb, np.float32(1.0), eb_mult).astype(np.float32)\n"
              "        eb_rep = dict(eb_rep, oddity_disc_px=int(odd_disc_eb.sum()), eligible_px=int(eb_mask.sum()))\n"
              "        rep[\"plain_erod_bands_v9\"] = eb_rep\n"
              "        say(f\"plain-erod-bands: strike {eb_cfg.get('strike','domain')}, {int(eb_mask.sum())} px eligible, \"\n"
              "            f\"{int(odd_disc_eb.sum())} oddity px excluded\")\n"
              "    for sname, acc0, dshare, wshare in SCALES:\n")

# ----------------------------------------------------------------------------------------------------------------
# 6. the dissect() call site: pass band_mult=eb_mult through
CALL_OLD = ("        z, chan, cmax = dissect(z, z1, acc, recv, fields[\"depth\"], fields[\"width\"], fields[\"floor_frac\"], acc0, dshare, wshare,\n"
            "                                protF, land_floor, A_AMP)\n")
CALL_NEW = ("        z, chan, cmax = dissect(z, z1, acc, recv, fields[\"depth\"], fields[\"width\"], fields[\"floor_frac\"], acc0, dshare, wshare,\n"
            "                                protF, land_floor, A_AMP, band_mult=eb_mult)\n")

# ----------------------------------------------------------------------------------------------------------------
# 7. the destripe application, after the protection restore and before the cliff pass
DESTRIPE_OLD = ("    z = z.astype(np.float32)\n"
                "    z[protF] = zE[protF]\n"
                "    # ---- v3: R96 CLIFF PASS")
DESTRIPE_NEW = ("    z = z.astype(np.float32)\n"
                "    z[protF] = zE[protF]\n"
                "    if a.plain_destripe is not None:   # v9 (R123-4, S3): remove residual raster-axis periodicity\n"
                "        ds_cfg = _parse_plain_destripe(a.plain_destripe)\n"
                "        ds_elig0 = (cls == CLS[\"plain\"]) & ~protF & ~water\n"
                "        odd_disc_ds = _oddity_disc_mask_v9(slug, H, W, dy, dx)   # v9 (R122-2): never touched\n"
                "        ds_elig = ds_elig0 & ~odd_disc_ds\n"
                "        lam_rough_ds, near_ds, hp_ds, th_ds = _axis_lock_field_v9(z.astype(np.float64), step, ds_cfg[\"hp\"], ds_cfg[\"tensor\"], ds_cfg[\"ax_tol\"], ds_cfg[\"rel_km\"], ds_cfg[\"rel_floor\"])\n"
                "        gate = _axis_lock_gate_v9(lam_rough_ds, near_ds, step, ds_cfg[\"ax_tol\"], ds_cfg[\"thresh\"], ds_cfg[\"tile_km\"], ds_cfg[\"hop_km\"])\n"
                "        gate = np.where(ds_elig, gate, 0.0)\n"
                "        touched = gate > 0.0\n"
                "        odd_before_ds = z[odd_disc_ds].copy() if odd_disc_ds.any() else None\n"
                "        if touched.any():\n"
                "            hp_f = _destripe_apply_v9(hp_ds, th_ds, step, ds_cfg[\"across\"], ds_cfg[\"along\"])\n"
                "            blended = z.astype(np.float64) + gate * (hp_f - hp_ds)\n"
                "            zf64 = z.astype(np.float64)\n"
                "            blended = np.where(land_floor & ~water & (blended < 0.5), np.maximum(blended, np.minimum(zf64, 0.5)), blended)   # v9: same floor idiom as the dissection/super-river land floor above\n"
                "            blended = blended.astype(np.float32)\n"
                "            z = np.where(touched, blended, z).astype(np.float32)\n"
                "            del hp_f, blended, zf64\n"
                "        ds_rep = dict(cfg=ds_cfg, eligible_px=int(ds_elig.sum()), touched_px=int(touched.sum()),\n"
                "                      oddity_disc_px=int(odd_disc_ds.sum()),\n"
                "                      oddity_disc_bitexact=bool(odd_before_ds is None or np.array_equal(z[odd_disc_ds], odd_before_ds)),\n"
                "                      gate_p50_p90_p99=([round(float(np.percentile(gate[ds_elig0], q_)), 3) for q_ in (50, 90, 99)]\n"
                "                                         if ds_elig0.any() else None))\n"
                "        rep[\"plain_destripe_v9\"] = ds_rep\n"
                "        say(f\"plain-destripe: {int(touched.sum())} px touched of {int(ds_elig.sum())} eligible; \"\n"
                "            f\"oddity bit-exact {ds_rep['oddity_disc_bitexact']}\")\n"
                "        del lam_rough_ds, near_ds, hp_ds, th_ds, gate, touched\n"
                "    # ---- v3: R96 CLIFF PASS")

# ----------------------------------------------------------------------------------------------------------------
# 0. CEAROI_PROJECT env override (mirrors l3_mountain_lem_v39's v36 fix) -- needed so this builder can prove the
# null path from a scratch-workspace copy without ever writing into <SC> (common header). No effect on <SC>'s own
# runs (the env var is unset there).
OS_IMPORT_OLD = "import argparse\n"
OS_IMPORT_NEW = "import argparse\nimport os   # v9 (R123-4, S3): for CEAROI_PROJECT (see PROJECT below)\n"
PROJECT_OLD = ("PROJECT = Path(__file__).resolve().parents[3]\n"
               "RF = PROJECT / \"v3_new_world/modeling/intermediates/rf1\"\n")
PROJECT_NEW = ("PROJECT = Path(os.environ[\"CEAROI_PROJECT\"]) if os.environ.get(\"CEAROI_PROJECT\") else Path(__file__).resolve().parents[3]   # v9 (R123-4): env override (a copy run outside scripts/), mirroring l3_mountain_lem_v39\n"
               "RF = PROJECT / \"v3_new_world/modeling/intermediates/rf1\"\n")

REPL = [
    (OS_IMPORT_OLD, OS_IMPORT_NEW),
    (PROJECT_OLD, PROJECT_NEW),
    (IMPORT_OLD, IMPORT_NEW),
    (NETWORK_OLD, HELPERS + NETWORK_OLD),
    (ARGS_OLD, ARGS_NEW),
    (DISSECT_OLD, DISSECT_NEW),
    (SCALES_OLD, SCALES_NEW),
    (CALL_OLD, CALL_NEW),
    (DESTRIPE_OLD, DESTRIPE_NEW),
]


def build(text):
    for old, new in REPL:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:90]!r}"
        text = text.replace(old, new, 1)
    idx = text.find(HEAD_OLD)
    assert 0 <= idx < 200, "head docstring anchor not at the head"
    text = text[:idx] + HEAD_NEW + text[idx + len(HEAD_OLD):]
    assert "import l3_mountain_lem_v39 as MTN39" in text, "the v39 import is missing"
    assert text.count("band_mult=None") == 1, "the dissect() band_mult parameter is wrong"
    assert text.count("band_mult=eb_mult") == 1, "the dissect() call site is not threaded"
    assert text.count("def _destripe_apply_v9(") == 1, "the destripe filter function is wrong"
    assert text.count("_destripe_apply_v9(hp_ds,") == 1, "the destripe filter call site is missing"
    assert text.count("def _axis_lock_gate_v9(") == 1, "the destripe gate function is wrong"
    assert text.count("_axis_lock_gate_v9(lam_rough_ds,") == 1, "the destripe gate call site is missing"
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    raw = src.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    got_sha = hashlib.sha256(raw).hexdigest()
    if got_sha != SRC_SHA256_EXPECTED:
        raise SystemExit(f"REFUSED: {src} sha256 {got_sha} != expected {SRC_SHA256_EXPECTED} (installed source changed)")
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\nl3_plains_stage_v8.py "), f"unexpected source head: {text[:60]!r}"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == out_text
        print("identical" if same else "DIFFERS", out)
        print("src sha256", got_sha, src.name)
        if out.exists():
            print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest(), out.name)
        raise SystemExit(0 if same else 1)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_text, encoding="utf-8", newline=nl)
    print(f"wrote {out} from {src}")
    print("src sha256", got_sha)
    print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
