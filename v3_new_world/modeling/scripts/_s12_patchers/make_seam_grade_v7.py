#!/usr/bin/env python3
r"""make_seam_grade_v7.py -- builder_D47FIX (R129/D47, AUTHOR_RULINGS_2026-10-04_R129.md; plan
CEAROI_S13_FINAL_TERRAIN_PLAN_2026-10-03.md r2 Sec 4.1e): l3_seam_grade_v6 -> v7 = v6 + ONE new default-OFF
flag, so the NULL path (flag off) is v6 BIT-FOR-BIT.

  --stamp-upland-seam [SET] (default off): grades the stamp(partition cls 4/5)-to-upland(upl_type != 0)
  boundary -- the join R129/D47 names (the author: "you aren't blending them in... you appear to be setting
  them with boundaries, then uplifting terrain around it, then never going back and... grading the mountain
  base/foothill to the plain/upland").

  INTEGRATION NOTE (read before judging scope): this file's existing R106-2 machinery (`grade_cluster`, the
  ramp-placement/clustering pipeline between `S["top_s"]`/`w_s`/`a_s` and the call at the "interior grade"
  loop) is deeply built around ONE apron_frac for ALL FRONT_CLASSES-involving clusters at once, and at the
  medium chain's own --apron-frac 0 (ADQ-137; "range fronts measured, not graded") that mechanism's own
  front-unit target degenerates to the foot's OWN sampled level (Ra = footn when apron_frac=0: a near no-op
  for exactly the classes R129 is about). Splicing a SECOND, independently-parametrised apron pass through
  the full ramp-placement/clustering/valley-fill/river-shift orchestration, correctly, inside this task's
  budget, was judged too large a blind surgery on a 2,572-line producer to do safely. --stamp-upland-seam
  therefore REUSES this file's PRIMITIVES directly (`smoothstep` for the exact same blend-fade shape
  `grade_cluster` uses; the SAME calibrated `steps_scan`/`Tmat`/`S["extreme"]` methodology for before/after
  extreme-share; the same frozen/water exclusions) in a smaller, self-contained, clearly-separated pass
  (`stamp_upland_grade`), rather than threading through `grade_cluster` itself. This is flagged as an open
  question for the integrator: a later version could fold this into `grade_cluster` with its own apron_frac
  if the author wants the full ramp machinery (water/river shifting, valley fill) applied to this seam too.

  What it does: for every stamp cell (cls 4/5), the nearest-neighbour (EDT) extension of its OWN edge
  elevation, gaussian-smoothed over `smooth` km [PROPOSED 3, matching this file's own TEX_KM texture scale],
  is the local grading TARGET for nearby UPLAND cells (upl_type != 0, non-stamp, non-frozen) within `band` km
  [PROPOSED 8] of the stamp, using 1 - smoothstep(dist / band) as the blend weight (this file's own
  `smoothstep`, the same shape `grade_cluster` fades its ramps with). Grading is gated to cells where the
  pre-existing jump |target - current| exceeds `thresh` m [PROPOSED 30, the diagnosis's own moat margin] --
  an already-smooth join is left alone. The stamp side itself (cls 4/5) is NEVER modified (matching
  FROZEN_CLASSES' shape-preservation policy for lone stamps, extended here to ranges for this specific seam).

  Reporting: boundary-cell length and extreme-share before/after for exactly the stamp-to-upland seam (cls
  4/5 boundary cells within `adj` px [PROPOSED 1] of an upl_type != 0 cell, on FRONT_CLASSES units, interior
  only), computed with this file's own `steps_scan`/`Tmat` on the surface after this pass -- in
  `rep["stamp_upland_seam_v7"]`, kept OUT of `gates["extreme_share_graded_classes_le_0p15"]` and out of
  `per_class`/`graded_cls` (R106-2's own 10-15% gate is for the plateau/cliff joins only, per the brief).

  Flag off (--stamp-upland-seam omitted) = v6 BIT-FOR-BIT (the whole new block is skipped).

Null proof: this patcher runs with --check (byte-compare + sha256) and the integrator/builder asserts
np.array_equal of a v7 (flag omitted) run against v6 on the same argv (only --out differs). Every REPL
anchor occurs exactly once (asserted in build()).

    python make_seam_grade_v7.py --src l3_seam_grade_v6_src.py --out l3_seam_grade_v7.py [--check]
"""
import argparse
import hashlib
from pathlib import Path

HEAD_OLD = '"""\nl3_seam_grade_v6.py ('
HEAD_NEW = ('"""\n'
            'l3_seam_grade_v7.py -- v6 + ONE new default-OFF flag (builder_D47FIX, R129/D47, the author\'s\n'
            'stamp-moat ruling 2026-10-04; plan r2 Sec 4.1e): --stamp-upland-seam [SET] -- grades the stamp\n'
            '(cls 4/5)-to-upland(upl_type != 0) boundary: a self-contained pass (NOT threaded through\n'
            'grade_cluster\'s full ramp-placement orchestration -- see the module docstring for why and what\n'
            'that means) that reuses this file\'s own smoothstep blend shape and steps_scan/Tmat extreme-share\n'
            'methodology; the stamp side is never modified; reported separately in\n'
            'rep["stamp_upland_seam_v7"], never folded into gates["extreme_share_graded_classes_le_0p15"].\n'
            'Flag off = v6 bit-for-bit.\n'
            '\n'
            'l3_seam_grade_v6.py (')

HELPERS = '''def parse_stamp_upland_seam_set(spec):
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


'''

REPL = [
    # 1. the new CLI flag, before parse_args
    ('    ap.add_argument("--auto-crops", type=int, default=0, help="add N review crops: the most-graded units, and the longest water-facing cliff with a graded stretch (R106-4)")\n'
     '    a = ap.parse_args()\n',
     '    ap.add_argument("--auto-crops", type=int, default=0, help="add N review crops: the most-graded units, and the longest water-facing cliff with a graded stretch (R106-4)")\n'
     '    ap.add_argument("--stamp-upland-seam", nargs="?", const="", default=None, help="v7 (R129/D47, builder_D47FIX): grade the stamp(cls4/5)-to-upland(upl_type!=0) boundary toward the stamp\'s own (frozen) edge elevation, a self-contained pass (see the module docstring); optional SET \'band=8;smooth=3;thresh=30;adj=1\' (off = v6 bit-exact)")\n'
     '    a = ap.parse_args()\n'),

    # 2. the helper functions, immediately before def main()
    ('def main():\n    ap = argparse.ArgumentParser()\n    ap.add_argument("--slug", required=True)\n',
     HELPERS + 'def main():\n    ap = argparse.ArgumentParser()\n    ap.add_argument("--slug", required=True)\n'),

    # 3. the pass itself + its report block, right before the output elevation is saved
    ('    del dz\n'
     '    # ---- outputs (the drop-in folder)\n'
     '    out.mkdir(parents=True)\n'
     '    if dbg:\n'
     '        y0_, y1_, x0_, x1_ = dbg["window"]\n'
     '        np.savez_compressed(out / f"{slug}_seam_debug_window.npz", final=z[y0_:y1_, x0_:x1_], **dbg)\n'
     '    np.save(out / f"{slug}_seam_graded.npy", z)\n',
     '    del dz\n'
     '    # ---- outputs (the drop-in folder)\n'
     '    out.mkdir(parents=True)\n'
     '    if dbg:\n'
     '        y0_, y1_, x0_, x1_ = dbg["window"]\n'
     '        np.savez_compressed(out / f"{slug}_seam_debug_window.npz", final=z[y0_:y1_, x0_:x1_], **dbg)\n'
     '    sbr2_rep = None\n'
     '    if a.stamp_upland_seam is not None:   # v7 (R129/D47, builder_D47FIX): off = v6 bit-exact (this whole block never runs)\n'
     '        sbr2_cfg = parse_stamp_upland_seam_set(a.stamp_upland_seam)\n'
     '        sbr2_upl_type = F["upl_type"][sw] if "upl_type" in F.files else np.zeros((H, W), np.uint8)\n'
     '        sbr2_z_before = z.copy()\n'
     '        z, sbr2_mask, sbr2_info = stamp_upland_grade(z, cls, sbr2_upl_type, land, frozen, dy, dx, sbr2_cfg)\n'
     '        sbr2_adj = max(1, int(round(sbr2_cfg["adj_px"]))) if sbr2_cfg["adj_px"] > 0 else 1\n'
     '        sbr2_near_upl = np.isin(cls, (4, 5)) & ndimage.binary_dilation(sbr2_upl_type != 0, np.ones((3, 3), bool), sbr2_adj)\n'
     '        sbr2_sel = np.nonzero(interior & sbr2_near_upl[ys, xs] & np.isin(S["cls"], FRONT_CLASSES))[0]\n'
     '        if sbr2_sel.size:\n'
     '            sbr2_ds_after = steps_scan(z, U, land, frontmask, ys[sbr2_sel], xs[sbr2_sel], ny[sbr2_sel], nx[sbr2_sel], dy, dx, front_seam=front[sbr2_sel])\n'
     '            sbr2_ratio_after = np.where(np.isfinite(sbr2_ds_after), sbr2_ds_after / Tmat[sbr2_sel], 0.0).max(1)\n'
     '            sbr2_extreme_after = sbr2_ratio_after > 1.0\n'
     '            sbr2_extreme_before = S["extreme"][sbr2_sel]\n'
     '            sbr2_L = float(S["len"][sbr2_sel].sum())\n'
     '            sbr2_by_class = {}\n'
     '            for c_ in FRONT_CLASSES:\n'
     '                cm_ = S["cls"][sbr2_sel] == c_\n'
     '                if not cm_.any():\n'
     '                    continue\n'
     '                Lc_ = float(S["len"][sbr2_sel][cm_].sum())\n'
     '                sbr2_by_class[CLASS_NAME[c_]] = dict(seam_km=round(Lc_, 1),\n'
     '                    extreme_share_before=round(float(S["len"][sbr2_sel][cm_ & sbr2_extreme_before].sum()) / Lc_, 4) if Lc_ > 0 else None,\n'
     '                    extreme_share_after=round(float(S["len"][sbr2_sel][cm_ & sbr2_extreme_after].sum()) / Lc_, 4) if Lc_ > 0 else None)\n'
     '            sbr2_rep = dict(enabled=True, config=sbr2_cfg,\n'
     '                note="R129/D47 builder_D47FIX: a standalone grade of the UPLAND side of the stamp-to-upland seam toward the stamp\\\'s own frozen edge (see the module docstring on why this is not threaded through grade_cluster); reported separately, NOT folded into gates[\\\'extreme_share_graded_classes_le_0p15\\\'] or per_class/graded_cls",\n'
     '                boundary_cells=int(sbr2_sel.size), seam_km=round(sbr2_L, 1),\n'
     '                extreme_share_before=round(float(S["len"][sbr2_sel][sbr2_extreme_before].sum()) / sbr2_L, 4) if sbr2_L > 0 else None,\n'
     '                extreme_share_after=round(float(S["len"][sbr2_sel][sbr2_extreme_after].sum()) / sbr2_L, 4) if sbr2_L > 0 else None,\n'
     '                by_class=sbr2_by_class, grade_info=sbr2_info, cells_changed=int((z != sbr2_z_before).sum()),\n'
     '                frozen_bit_exact=bool(np.array_equal(z[frozen], z_in[frozen])))\n'
     '        else:\n'
     '            sbr2_rep = dict(enabled=True, config=sbr2_cfg, grade_info=sbr2_info, boundary_cells=0,\n'
     '                           note="no interior stamp(cls4/5)-to-upland boundary cells found on FRONT_CLASSES units")\n'
     '        del sbr2_z_before\n'
     '        print("v7 stamp-upland-seam (D47/R129):", {k_: v_ for k_, v_ in sbr2_rep.items() if k_ not in ("by_class",)}, flush=True)\n'
     '    rep["stamp_upland_seam_v7"] = sbr2_rep\n'
     '    np.save(out / f"{slug}_seam_graded.npy", z)\n'),
]


def build(text):
    for old, new in REPL:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:160]!r}"
        text = text.replace(old, new, 1)
    idx = text.find(HEAD_OLD)
    assert 0 <= idx < 40, "head docstring anchor not at the head"
    text = text[:idx] + HEAD_NEW + text[idx + len(HEAD_OLD):]
    assert text.count("def parse_stamp_upland_seam_set(") == 1
    assert text.count("def stamp_upland_grade(") == 1
    assert text.count('rep["stamp_upland_seam_v7"] = sbr2_rep') == 1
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
    text = src.read_text(encoding="utf-8")
    assert text.startswith('#!/usr/bin/env python3\n"""\nl3_seam_grade_v6.py ('), f"unexpected source head: {text[:60]!r}"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == out_text
        print("identical" if same else "DIFFERS", out)
        print("src sha256", hashlib.sha256(raw).hexdigest(), src.name)
        if out.exists():
            print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest(), out.name)
        raise SystemExit(0 if same else 1)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_text, encoding="utf-8", newline=nl)
    print(f"wrote {out} from {src}")
    print("src sha256", hashlib.sha256(raw).hexdigest())
    print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
