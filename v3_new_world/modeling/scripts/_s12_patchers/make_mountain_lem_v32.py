#!/usr/bin/env python3
"""
make_mountain_lem_v32.py -- driver v32 = v31 + ONE flag --hill-headroom [SET] (R106-1, ADQ-135 a): THE HILL KINDS FIXED AT
SOURCE, on every sheet (not gated by the cell size). Flag off = v31 bit-exact (every array and the report).

Why (the author, R106-1: "lets do a, point 1 is accepted"; audit F57-F59, D31, D33; agent_H, 2026-09-29): the "hill and
valley" and "rolling" regions whose ruled band is thin came out flat or pinned -- KT-1 (Kal Torith, ruled peak margin 33 m
over the mean) s = 0.0073 under v30's fallback, UA-4 (Arisca-Ulthwain, 24 m) s 0.0212, KE-2 (Kethara, 75 m) s 0.22; v31's
stand-in (the small-cell case's part 2) made KT-1 hummocky and pinned SI-2a (Sironia, r_g 1.95, not a v30 fallback): 20.6%
of its cells within 5 m of the widened cap (v10's mean fit doubled the model's relief, v21's p99 step compressed it to the
knee, the adjustment passes pushed it back). agent_G2's KT-1 diagnosis: the e99 that set the fallback's scale came from the
region cells near the lone stamps and a high-target lobe, not from the region's own dissection.

The flag, for every type-2 upland group bound to a region whose kind (v25's --region-kinds table) is "hill and valley" or
"rolling" (HH_KINDS):
  (1) THE RUN UPLIFT ON A REAL MARGIN: v21's --upland-u-headroom multiplier of those cells is computed with the WIDENED
      peak, mult = clip((max(upl_peak, upl_mean + margin) - record) / href, UPL_U_MIN, 1) (HH_MARGIN_M 150, HH_U_HREF 1,000
      = v21's UPL_U_HREF), so the transient run carves valleys at about that amplitude instead of a large uplift squashed
      afterwards (without --upland-u-headroom part 1 is inactive: v20's uplift). This changes the model's input on those
      cells only: the tiles whose bbox holds a cell whose multiplier changed gain "|hh32:<margin, href, umin>" in their
      signature (v26's per-tile mechanism); every other tile keeps v31's signature and resumes.
  (2) THE LONE SURROUNDINGS EXCLUDED from the group fit's statistics: the group cells within excl km (HH_EXCL_KM = LONE_BG_KM
      = 10 km, the plateau-under-a-lone scale) of any lone stamp (partition class 5; the distance on the sheet's mean N-S /
      E-W steps, over the full sheet's partition padded around a window, so a window sees the full sheet's mask) -- and any
      cell a field mask marks as a raised lone surrounding (HH_LONE_MASK_KEYS; the Stage C v20 fields carry none) -- are
      left out of lambda's means and of e99' (a group with < HH_MIN_PX other cells takes every cell); they take the same
      transform as their neighbours (no seam by construction).
  (3) ONE FIT FOR EVERY HILL-KIND GROUP, whatever its r_g: v30's shaped additive lift z_l = z + lambda (upl_mean - start)+
      meeting the group mean (over the non-excluded cells), then the symmetric scale about the mean z = tm + s (z_l - tm),
      s = min(1, 1 / e99'), e99' = the p99 of (z_l - tm) / margin' over the non-excluded cells above the mean, margin' =
      max(upl_peak - upl_mean, margin) per cell; the groups then take v30's symmetric-fallback path: NO adjustment pass, NO
      v21 p99 step, the 15-km spread of r_g at 1; the knee at tm + UPL_PEAK_K margin' (with or without --upland-peak-fit;
      == v21's cap when it is on), the ceiling lifted to that cap. With --small-cell-case, the case's part 2 (sc_hill_on:
      the hill kinds' margin floor / keep fit) is DISABLED -- v32 supersedes it; the case's parts 1 and 3 stay (reported
      under small_cell_case_v31.part2).
  OPTION (not the ruling's default; for the author's decision, agent_H's windows): sloc > 0 (HH_SLOC_KM, default 0) makes the
      symmetric scale LOCAL -- s per sloc-km block of the sheet's grid (the p99 over its 3x3-block neighbourhood's above-mean
      kept cells, >= HH_SLOC_NMIN, else the group's s), log s smoothed over one block and sampled bilinearly (continuous: no
      seam), lambda re-met for it (HH_SLOC_ITER alternations; the kept cells' mean exact): one group-wide s is set by the
      group's worst sub-area (a lone dome, a contact strip) and flattens the rest of a region up to 1,000 km across.
  --hill-headroom "margin=150;href=1000;excl=10;sloc=0" overrides the constants. Report hill_headroom_v32: the set, part 1 per group
  (the multiplier before / after), the tiles re-rolled, and per group the kind, px, excluded px, the ruled and widened
  margins, lambda, e99', s, the mean error, the within-5-m shares of the cap and the ceiling at the fit and on the final
  surface, the plain (non-hill, non-excluded) 5-cell and ~9 km relief, the smooth share, the texture coherence (the probe's
  structure-tensor measure over the region's own cells) and the 4-neighbour step across the excluded / kept boundary.

    python make_mountain_lem_v32.py [--src scripts/l3_mountain_lem_v31.py] [--out scripts/l3_mountain_lem_v32.py] [--check]
(--check: rebuild the text and compare it with the existing --out; nothing is written; prints the sha256 of both.)
"""
import argparse
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "v32 (2026-09-29, agent_H; R106-1, ADQ-135 a): --hill-headroom [SET] -- THE HILL KINDS FIXED AT SOURCE on every sheet: for\n"
            "the type-2 groups of the 'hill and valley' / 'rolling' regions (1) v21's run-uplift multiplier on the widened peak\n"
            "max(upl_peak, upl_mean + HH_MARGIN_M) (the tiles holding a changed cell re-roll, '|hh32:...'; the rest resume), (2) the\n"
            "cells within HH_EXCL_KM of a lone stamp left out of the fit's statistics, (3) one fit whatever r_g: v30's shaped lift\n"
            "meeting the mean, the symmetric scale on margin' = max(upl_peak - upl_mean, HH_MARGIN_M), no adjustment pass, no v21\n"
            "p99 step, the knee at upl_mean + UPL_PEAK_K margin'; the small-cell case's part 2 disabled; option sloc (a local s,\n"
            "default off). Report hill_headroom_v32.\n"
            "Flag off == v31 bit-exact.\n")

REPL = [
    # 1. the constants (before v25's kind table)
    ("# v25 (R104-3, ADQ-131 a): the transient uplands' dissection PER REGION KIND (--region-kinds): kind -> (q0 = the pre-raise\n",
     "# v32 (R106-1, ADQ-135 a, --hill-headroom): THE HILL KINDS FIXED AT SOURCE, on every sheet (not gated by the cell size)\n"
     "HH_KINDS = (\"hill and valley\", \"rolling\")\n"
     "HH_MARGIN_M = 150.0                        # (1) the run uplift's widened peak max(upl_peak, upl_mean + HH_MARGIN_M); (3) margin' = max(upl_peak - upl_mean, HH_MARGIN_M)\n"
     "HH_U_HREF = 1000.0                         # (1) the hill kinds' run uplift x clip((peak' - record) / HH_U_HREF, UPL_U_MIN, 1) (= v21's UPL_U_HREF)\n"
     "HH_EXCL_KM = LONE_BG_KM                    # (2) the group cells within this of a lone stamp (cls 5) are left out of the fit's statistics\n"
     "HH_MIN_PX = 50                             # (2) a group with fewer non-excluded cells takes its statistics over every cell\n"
     "HH_LONE_MASK_KEYS = (\"lone_surround\", \"lone_raised\", \"lone_ring\")     # (2) a field mask of raised lone surroundings, if a field carries one (Stage C v20: none)\n"
     "HH_COH_HP_KM, HH_COH_WIN_KM = 6.0, 8.0     # report: the texture-coherence probe's high-pass and structure-tensor window (km)\n"
     "HH_SLOC_KM = 0.0                           # (3) option (not the ruling's default): > 0 = the symmetric scale LOCAL -- s per sloc-km block (its\n"
     "                                           #   3x3-block neighbourhood's p99), log s smoothed over a block, lambda re-met; 0 = ONE s per group (R106-1)\n"
     "HH_SLOC_NMIN = 200                         # (3) option: a block neighbourhood with fewer above-mean kept cells takes the group's s\n"
     "HH_SLOC_ITER = 3                           # (3) option: the local s and lambda solved alternately this many times (the mean exact for the last s)\n"
     "# v25 (R104-3, ADQ-131 a): the transient uplands' dissection PER REGION KIND (--region-kinds): kind -> (q0 = the pre-raise\n"),
    # 2. the set parser and the coherence measure (before the v25 kind-set parser)
    ("def parse_region_kind_set(spec, table):\n",
     r'''def parse_hill_headroom_set(spec):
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
'''),
    # 3. the flag (the last argument before the parse)
    ("    a = ap.parse_args()\n",
     "    ap.add_argument(\"--hill-headroom\", nargs=\"?\", const=\"\", default=None, help=\"v32 (R106-1, ADQ-135 a): the 'hill and valley' / 'rolling' regions fixed at source on every sheet: (1) their run uplift x clip((max(upl_peak, upl_mean + margin) - record) / href, UPL_U_MIN, 1) (with --upland-u-headroom; the tiles holding a changed cell re-roll), (2) the cells within excl km of a lone stamp left out of their fit statistics, (3) one fit for every hill-kind group: the shaped lift meeting the mean, the symmetric scale on margin' = max(upl_peak - upl_mean, margin), no adjustment passes, the knee at upl_mean + UPL_PEAK_K margin'; the small-cell case's part 2 disabled; optional SET 'margin=150;href=1000;excl=10;sloc=0' (sloc > 0 km: the symmetric scale local per sloc-km block, not the ruling's default) (off = v31)\")\n"
     "    a = ap.parse_args()\n"),
    # 4. refuse a bad set before any work
    ("    sc_cfg = parse_small_cell_set(a.small_cell_case) if a.small_cell_case is not None else None     # v31: refuse a bad set before any work\n",
     "    sc_cfg = parse_small_cell_set(a.small_cell_case) if a.small_cell_case is not None else None     # v31: refuse a bad set before any work\n"
     "    hh_cfg = parse_hill_headroom_set(a.hill_headroom) if a.hill_headroom is not None else None     # v32: refuse a bad set before any work\n"),
    # 5. the small-cell case's part 2 is disabled under v32 (it acts on the hill kinds only)
    ("    sc_hill_on = bool(sc_on and sc_cfg['hill'] != 'off')\n",
     "    sc_hill_on = bool(sc_on and sc_cfg['hill'] != 'off' and hh_cfg is None)     # v32: --hill-headroom supersedes part 2 (the hill kinds)\n"
     "    if sc_on and sc_cfg['hill'] != 'off' and hh_cfg is not None:\n"
     "        sc_rep['part2'] = dict(disabled=True, mode_set=sc_cfg['hill'], superseded_by='hill_headroom_v32 (--hill-headroom, R106-1): part 2 acts on the hill kinds only, which v32 fits')\n"
     "        print('v31 part 2 (hill kinds): DISABLED -- superseded by v32 --hill-headroom', flush=True)\n"),
    # 6. the hill kinds and the lone exclusion mask (before v21's run-uplift block)
    ("    uhr_rep = None\n    if a.upland_u_headroom:\n",
     r'''    hh_rep = None; hh_groups = set(); hh_excl = None; hh_uaff = None; hh_sig = ''     # v32 (R106-1, --hill-headroom)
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
            ln32 = P["cls"][ya32:yb32, xa32:xb32] == 5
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
'''),
    # 7. part 1: the hill kinds' run uplift on the widened peak (after v21's multiplier)
    ("                mult_ = np.clip(hr_ / UPL_U_HREF, UPL_U_MIN, 1.0)\n",
     r'''                mult_ = np.clip(hr_ / UPL_U_HREF, UPL_U_MIN, 1.0)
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
'''),
    # 8. part 1 without v21: inactive (reported); after v21's report print
    ("    else:\n        print('v21 upland u headroom (D28): off', flush=True)\n",
     "    else:\n        print('v21 upland u headroom (D28): off', flush=True)\n"
     "    if hh_rep is not None and 'part1' not in hh_rep:\n"
     "        hh_rep['part1'] = dict(active=False, note=('needs --upland-u-headroom (v21): the hill kinds keep v20 uplift' if not a.upland_u_headroom else 'no hill-kind cell in the uplift set'))\n"),
    # 9. the tile signature
    ("            s_ = s_ + sc_sig      # v31 part 3: a tile holding a cell whose erodibility the case varied re-rolls (the rest resume)\n        return s_\n",
     "            s_ = s_ + sc_sig      # v31 part 3: a tile holding a cell whose erodibility the case varied re-rolls (the rest resume)\n"
     "        if hh_uaff is not None and hh_uaff[y0_:y1_, x0_:x1_].any():\n"
     "            s_ = s_ + hh_sig      # v32 (1): a tile holding a hill-kind cell whose run uplift the widened peak changed re-rolls (the rest resume)\n"
     "        return s_\n"),
    # 10. the tiles v32 re-rolls (report)
    ("    todo.sort(key=lambda ti: -size_of(ti))\n",
     r'''    if hh_rep is not None:
        # v32 (report): the tiles whose signature the flag changes (a hill-kind cell whose multiplier changed in the bbox)
        t_hh32 = [ti for ti, t_ in enumerate(tiles) if hh_uaff is not None and hh_uaff[t_['bbox'][0]:t_['bbox'][1], t_['bbox'][2]:t_['bbox'][3]].any()]
        hh_rep['tiles_v32'] = dict(tiles=len(tiles), rerolled=len(t_hh32), rerolled_tiles=t_hh32[:500],
                                   rerolled_bbox_px=int(sum(size_of(ti) for ti in t_hh32)), all_bbox_px=int(sum(size_of(ti) for ti in range(len(tiles)))),
                                   rerolled_own_px=int(sum(int(((tog[lab[tiles[ti]['bbox'][0]:tiles[ti]['bbox'][1], tiles[ti]['bbox'][2]:tiles[ti]['bbox'][3]]] == ti)
                                                                & (lab[tiles[ti]['bbox'][0]:tiles[ti]['bbox'][1], tiles[ti]['bbox'][2]:tiles[ti]['bbox'][3]] > 0)).sum()) for ti in t_hh32)),
                                   signature=hh_sig or None, to_run_now=len(todo))
        print('v32 tiles:', {k_: v_ for k_, v_ in hh_rep['tiles_v32'].items() if k_ != 'rerolled_tiles'}, 'rerolled', t_hh32[:60], flush=True)
    todo.sort(key=lambda ti: -size_of(ti))
'''),
    # 11. part 3 (+2): one fit for every hill-kind group (before the clip of r_g; after v30's rows and v31's part 2)
    ("            r_g = np.clip(r_g, 0.02, 20.0)\n",
     r'''            hh_gU = None; hh_exU = None; hh_rows32 = {}; hh_yx32 = None     # v32 (3): the hill-kind groups' cells (U order), their exclusion, the rows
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
'''),
    # 12. part 3: the hill-kind groups' final fit surface (the knee at tm + K margin'), the ceiling, the rows at the fit
    ("            if fit30_rep is not None and fb30 is not None:\n                cfin30 = ceil[U]\n",
     r'''            if hh_gU is not None:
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
'''),
    # 13. the final measures (before v28's)
    ("    if fjd_rep is not None and fjd_rep.get('applied'):\n        # v28: the fjord upland on the FINAL Stage D surface",
     r'''    if hh_rep is not None and hh_rep.get('groups'):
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
                lat_ = float(np.asarray(nt.latlon((a0_ + a1_) / 2.0 + y0w, (b0_ + b1_) / 2.0 + x0w)[0]))
                dyk_, dxk_ = (float(v_) for v_ in nt.step_km(lat_))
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
        # v28: the fjord upland on the FINAL Stage D surface'''),
    # 14. the report key
    ("**({'hill_floor_v31': sc_hrep} if (sc_hrep is not None and sc_rep is None) else {}), gates=g,",
     "**({'hill_floor_v31': sc_hrep} if (sc_hrep is not None and sc_rep is None) else {}), **({'hill_headroom_v32': hh_rep} if hh_rep is not None else {}), gates=g,"),
]


def build(text):
    for old, new in REPL:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:70]!r}"
        text = text.replace(old, new, 1)
    idx = text.find(HEAD_OLD)                       # the head docstring: its opening quotes must be at the head
    assert 0 <= idx < 200, "head docstring anchor not at the head"
    return text[:idx] + HEAD_NEW + text[idx + len(HEAD_OLD):]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(SCRIPTS / "l3_mountain_lem_v31.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_mountain_lem_v32.py"))
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\n"), "unexpected head"
    assert "sc_hill_on" in text and "hh_cfg" not in text, "the source is not v31 (no sc_hill_on, or already v32)"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == out_text
        print("identical" if same else "DIFFERS", out)
        print("src sha256", hashlib.sha256(src.read_bytes()).hexdigest(), src.name)
        if out.exists():
            print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest(), out.name)
        raise SystemExit(0 if same else 1)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_text, encoding="utf-8", newline="\n")
    print(f"wrote {out} from {src}")
    print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
