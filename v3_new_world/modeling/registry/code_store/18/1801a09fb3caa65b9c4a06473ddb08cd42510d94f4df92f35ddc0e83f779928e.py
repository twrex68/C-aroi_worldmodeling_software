"""Patcher (S12, the v6 ET full-sheet lone defects, 2026-09-26): l3_mountain_lem_v21 (or v20) -> v22. Written by a
parallel Opus agent (agent_A2); the integrator checks it before any tracked use. No new flags: every change sits inside
v19's --lone-prominence path, so the flag off stays the source driver bit-for-bit, and with the flag on the lones the
source did not act on are not touched (their surfaces; a neighbour's cone skirt can still enter their ring, as in v20).

It anchors ONLY on text inside the lone code (the lone_checks definition, the CONES loop of the LOWERING / CONES block
and the final lone-check block), so it applies to v20 as well as to v21 (whose other patch touches the upland-group
fit, the transient-upland block, argparse and report keys).

The defects (run mountain_lem_20260926_v6_ela_tarem, gates one_summit_per_lone 2, lone_prominence 1,
lone_no_spike_crater_moat 4):
 1. lones 41 / 45: a SPIKE cone keeps the summit height but was centred on the stamp core, so its apex tied the
    existing summit elsewhere in the footprint (two tops 5.3 / 9.0 km apart); their pre-existing moats (61.5 / 97.9 m)
    stayed; and the loop cone was a perfectly smooth analytic surface (none of the model's incisions);
 2. lone 25: the final check's ring excludes the cells the cone raised, so the base rose (385 -> 444 m) and the
    prominence fell to 140.7 m < 200 m after the cone; its crater (114 m) was never filled; nothing re-checked;
 3. lones 3 / 70: one-pixel SPECKS (the author ruled specks stay lones); no cone can pass the frozen spike test on
    lone 3's gorge rim without filling the gorge.
The changes (the check constants LONE_SPIKE_M/FRAC, LONE_CRATER_M, LONE_MOAT_M, LONE_PROM_M/SLOPE, LONE_RING_KM are
NOT changed):
 (A1) the loop cone's APEX: on the current summit cell (the footprint argmax, domain cells) when its top is at most the
      current top + 0.5 m (spike cones, capped raises); on the stamp core (v20) only when the top exceeds every existing
      footprint cell. After every cone ONE TOP is asserted: any other footprint / changed cell within 0.5 m of the apex
      is lowered to apex - SUMMIT_BAND_M (reported as single_top_fixes);
 (A2) the loop cone carries the model's incisions (as the v20 centred cone): inc = clip(z - gaussian(z, 1.5),
      -LONE_INC_FRAC x relief, 0) added to the cone, the apex exact; the apex's 8 neighbours carry them only down to
      0.8 x the spike limit (a scale on their incisions, reported; the frozen spike test is not relaxed);
 (A3) after each cone the closed depressions of the footprint, its 2-cell ring and the raised cells are filled to their
      spill level (the spill surface is taken over the footprint dilated by the check's ring (LONE_RING_KM) plus the
      raised cells dilated by 2: a fill over a region smaller than the check's own leaves depressions that spill across
      its 2-cell boundary); the filled cells' ceilings are lifted and the knee skips them; reported per lone (px,
      p50/max depth, blocked = cells outside the domain / other lones / pass cells);
 (A4) a SECOND PASS after all cones: lone_checks re-run (the same exclude=lp_done); a lone whose prominence now fails
      takes the target max(base + P_min, ring p90) + 1 m (capped by lone_cap; never below its top) and its cone is
      rebuilt once (A1-A3). The cone's own cells leave the ring, so the target is searched: after a trial the ring is
      re-measured and, if the prominence still fails, the trial is undone and the target raised by the shortfall (at
      most LONE_PASS2_TRIES trials; the surface keeps one rebuild). An acted lone (not a speck) whose crater / moat
      fails after the later cones is re-filled (A3 alone). Reported as second_pass;
 (A5) SPECKS (px < LONE_SMALL_PX = 5, the v8 loop's threshold) are exempt from the SHAPE gate only: they keep the
      prominence rule and are still coned; their rows go to speck_shape_findings.
Report: lone_prominence_v19 keeps the v20 keys and gains version, speck_px_lt, speck_shape_findings,
shape_fail_acted_non_speck, second_pass, single_top_fixes (also inside fit), held_depressions. Tile arithmetic and
signature unchanged.
 (A6) the coordinator's decision on ET lone 45 (option a): the SHAPE GATE counts closed depressions in Stage D DOMAIN cells
      only. lone_checks takes dom= (the final check and the second pass pass it) and adds to the row, beside the full
      crater_m / moat_m / shape_ok (unchanged): crater_dom_m / moat_dom_m -- the same spill surface (every cell, held
      ones included, still forms the rims and the region boundary), the depth measured over domain cells only --,
      shape_ok_dom = not spike and crater_dom <= LONE_CRATER_M and moat_dom <= LONE_MOAT_M, and the held cells in a closed
      depression (footprint + 2-cell ring: count, count over the limit, the deepest one's yx and depth).
      lone_no_spike_crater_moat = shape_ok_dom over the acted non-speck lones; an acted lone with shape_ok False and
      shape_ok_dom True is listed under held_depressions (held-cell depressions are Stage F's and the integrity
      pass's: ET lone 45's 97.9 m moat is a Stage C plain pit, class 12, (4323,3822) at 259.3 m spilling at 357.2 m
      through held cells; filling it would break held_bit_exact; a breach through the lone's flank was tried and
      rejected -- a 2-cell notch 340-382 m deep, and the next pit had no path through domain cells).

usage: python make_mountain_lem_v22.py [--src <driver.py>] [--out <driver.py>]
       defaults: --src <scripts>/l3_mountain_lem_v21.py, --out <scripts>/l3_mountain_lem_v22.py (relative paths are taken
       from the current directory). Refuses to overwrite --out.
"""
import argparse
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)


def build(src_text, src_name):
    p = src_text
    # ---- the head -------------------------------------------------------------------------------------------------
    HEAD = '"""' + NL
    k0 = p.find(HEAD)
    assert 0 <= k0 <= 40 and p[:k0].strip() in ("", "#!/usr/bin/env python3"), "the source driver does not open with its docstring"
    p = p[:k0] + HEAD + NL.join([
        "l3_mountain_lem_v22.py -- " + src_name + " with (v22, agent_A2) the --lone-prominence CONES loop repaired: the apex on the",
        "current summit unless the target exceeds every footprint cell, one top asserted, the model's incisions carried, the",
        "footprint / 2-cell ring / raised cells filled to their spill level, a second pass that re-checks every lone and rebuilds",
        "a cone whose prominence failed, specks (< 5 px) exempt from the shape gate only (reported), and the shape gate over",
        "closed depressions in Stage D domain cells only (the coordinator's option a; held-cell ones reported as held_depressions).",
        "No new flags; the flag off = " + src_name + " bit-for-bit.",
        "",
        ""]) + p[k0 + len(HEAD):]

    # ---- (A5) the speck threshold and the second-pass trials (module constants, next to the lone checks) -------------
    OLD = "def lone_checks(z, z_rec, cls, lab_l, i, sll, rpx, dyk, dxk, exclude=None):" + NL
    NEW = NL.join([
        "LONE_SMALL_PX = 5                          # v22 (A5): a speck (< 5 px, the v8 loop's threshold) is exempt from the SHAPE gate only",
        "LONE_PASS2_TRIES = 4                       # v22 (A4): the second pass's target search (the ring re-measured after each trial)",
        "",
        "",
        "def lone_checks(z, z_rec, cls, lab_l, i, sll, rpx, dyk, dxk, exclude=None, dom=None):   # v22 (A6): dom= adds the domain-only shape",
        ""])
    assert p.count(OLD) == 1
    p = p.replace(OLD, NEW)
    OLD = "    return dict(lone=int(i), y=int(s2[0].start + iy), x=int(s2[1].start + ix), px=px, top=round(top, 1), base=round(base, 1)," + NL
    NEW = "    out_ = dict(lone=int(i), y=int(s2[0].start + iy), x=int(s2[1].start + ix), px=px, top=round(top, 1), base=round(base, 1)," + NL
    assert p.count(OLD) == 1
    p = p.replace(OLD, NEW)
    OLD = "                shape_ok=bool(not spike and crater <= LONE_CRATER_M and moat <= LONE_MOAT_M))" + NL
    NEW = OLD + NL.join([
        "    if dom is not None:",
        "        # v22 (A6, option a): the shape measured over Stage D DOMAIN cells only. The spill surface is the same (every cell,",
        "        # held ones included, still forms the rims and the region boundary); held cells are left out of the depth measure",
        "        dm = np.asarray(dom[s2], bool)",
        "        cd = float(dep[m & dm].max()) if (m & dm).any() else 0.0",
        "        md = float(dep[inner & dm].max()) if (inner & dm).any() else 0.0",
        "        hc = (m | inner) & ~dm & (dep > 0.0)",
        "        hl = ~dm & ((m & (dep > LONE_CRATER_M)) | (inner & (dep > LONE_MOAT_M)))",
        "        out_.update(crater_dom_m=round(cd, 1), moat_dom_m=round(md, 1),",
        "                    shape_ok_dom=bool(not spike and cd <= LONE_CRATER_M and md <= LONE_MOAT_M),",
        "                    held_dep_px=int(hc.sum()), held_dep_over_limit_px=int(hl.sum()))",
        "        if hc.any():",
        "            hy, hx = np.unravel_index(np.argmax(np.where(hc, dep, -np.inf)), dep.shape)",
        "            out_.update(held_deepest_yx=[int(s2[0].start + hy), int(s2[1].start + hx)], held_deepest_m=round(float(dep[hy, hx]), 1),",
        "                        held_deepest_cls=int(cls[s2][hy, hx]))",
        "    return out_",
        ""])
    assert p.count(OLD) == 1
    p = p.replace(OLD, NEW)

    # ---- (A1-A4) the CONES loop and the second pass -----------------------------------------------------------------
    OLD = NL.join([
        '        coned_ = []',
        '        lone_any_ = cls == 5',
        '        for i_, sll_ in enumerate(lobj, 1):',
        '            if sll_ is None:',
        '                continue',
        '            dyk_, dxk_ = lp_step(i_)',
        '            ck_ = lone_checks(zz, z_rec, cls, lab_l, i_, sll_, lp_rpx, dyk_, dxk_, exclude=lp_done)',
        '            lowered_lone = "lowering" in lp_rows.get(i_, {})',
        '            if ck_["prom_ok"] and not ck_["spike"] and not lowered_lone:',
        '                continue',
        '            row_ = lp_rows.setdefault(i_, dict(lone=int(i_), px=ck_["px"], target_old=ck_["top"], base_fit=ck_["base"],',
        '                                                record_relief=ck_["record_relief"], p_min=ck_["p_min"], action="none"))',
        '            if lowered_lone:',
        '                top_c = row_.get("target_new_exact", row_["target_old"])   # lower mode / capped: the lone keeps its (capped) target',
        '                if top_c <= ck_["base"] + 1.0:',
        '                    row_["lower_infeasible"] = dict(target_m=round(top_c, 1), base_after_lowering_m=ck_["base"],',
        '                                                    note="the upland cannot be lowered below the record: the lone stays under its surroundings")',
        '                    continue',
        '            elif ck_["prom_ok"]:',
        '                top_c = ck_["top"]                               # a spike: keep the summit, widen the footprint',
        '            else:',
        '                want_ = ck_["want"]',
        '                top_c = min(want_, lone_cap(ck_["record_top"], row_.get("target_new_exact", ck_["top"])))',
        '                top_c = max(top_c, ck_["top"])',
        '            r_eq_ = ck_["r_eq_km"]',
        '            r_c = r_eq_ + max(LONE_SKIRT_CELLS * 0.5 * (dyk_ + dxk_), LONE_SKIRT_FRAC * r_eq_)',
        '            pad_ = int(np.ceil(r_c / min(dyk_, dxk_))) + 2',
        '            ya_, yb_ = max(0, sll_[0].start - pad_), min(H, sll_[0].stop + pad_)',
        '            xa_, xb_ = max(0, sll_[1].start - pad_), min(W, sll_[1].stop + pad_)',
        '            s3_ = (slice(ya_, yb_), slice(xa_, xb_))',
        '            mm_ = lab_l[s3_] == i_',
        '            dcore_ = ndimage.distance_transform_edt(mm_)',
        '            cy_, cx_ = np.unravel_index(np.argmax(np.where(mm_, dcore_ + 1e-3 * zz[s3_], -np.inf)), mm_.shape)',
        '            Yc_, Xc_ = np.mgrid[0:mm_.shape[0], 0:mm_.shape[1]]',
        '            d_ = np.hypot((Yc_ - cy_) * dyk_, (Xc_ - cx_) * dxk_)',
        '            T_ = ck_["base"] + (top_c - ck_["base"]) * np.clip(1.0 - d_ / max(r_c, 1e-6), 0.0, 1.0) ** 1.5',
        '            cells_ = (d_ < r_c) & dom[s3_] & (mm_ | ~lone_any_[s3_])',
        '            if ps_rel is not None:',
        '                cells_ &= ~ps_rel[s3_] & ~ps_crest[s3_]',
        '            zb_ = zz[s3_]',
        '            up_ = cells_ & (T_ > zb_)',
        '            if lowered_lone:             # the lone is rebuilt as the cone to its target (its cells above the cone come down too)',
        '                up_ = up_ | (cells_ & mm_)',
        '            rz_ = (T_ - zb_)[up_]',
        '            zb_[up_] = T_[up_]',
        '            cb_ = ceil[s3_]; cb_[up_] = np.maximum(cb_[up_], T_[up_])',
        '            ld_ = lp_done[s3_]; ld_[up_] = True',
        '            coned_.append(dict(lone=int(i_), reason=("prominence" if not ck_["prom_ok"] else "spike"), top_m=round(top_c, 1),',
        '                               base_m=ck_["base"], r_cone_km=round(r_c, 2), raised_px=int(up_.sum()),',
        '                               raised_m_p50_max=[round(float(np.median(rz_)), 1), round(float(rz_.max()), 1)] if rz_.size else None))',
        '            row_["cone"] = coned_[-1]',
        '            if "target_new_exact" not in row_ or top_c > row_["target_new_exact"]:',
        '                row_["target_new_exact"] = float(top_c); row_["target_new"] = round(top_c, 1)',
        '        lp_rep_fit = dict(deferred=len(lp_deferred), lowered=lowered_, coned=len(coned_))',
        ''])
    NEW = '''        coned_ = []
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
'''
    assert p.count(OLD) == 1, "the CONES loop differs from v20's"
    p = p.replace(OLD, NEW)

    # ---- (A4-A6) the final lone checks: the domain-only shape (A6), second-pass lones are acted, specks leave the SHAPE
    # gate (reported), held-cell depressions reported ----------------------------------------------------------------------
    OLD = '            c_ = lone_checks(z, z_rec, cls, lab_l, i_, sll_, lp_rpx, dyk_, dxk_, exclude=lp_done)' + NL
    NEW = '            c_ = lone_checks(z, z_rec, cls, lab_l, i_, sll_, lp_rpx, dyk_, dxk_, exclude=lp_done, dom=dom)   # v22 (A6): + the domain-only shape' + NL
    assert p.count(OLD) == 1
    p = p.replace(OLD, NEW)
    OLD = '            c_["acted"] = bool(c_["rule"].get("action") not in (None, "none") or "cone" in c_["rule"] or "lowering" in c_["rule"])' + NL
    NEW = NL.join([
        '            c_["acted"] = bool(c_["rule"].get("action") not in (None, "none") or "cone" in c_["rule"] or "lowering" in c_["rule"] or "second_pass" in c_["rule"])',
        '            if "held_deepest_yx" in c_:',
        '                c_["held_deepest_yx"][0] += y0w; c_["held_deepest_yx"][1] += x0w',
        ''])
    assert p.count(OLD) == 1
    p = p.replace(OLD, NEW)
    OLD = '        g["lone_no_spike_crater_moat"] = all(c_["shape_ok"] for c_ in chk_ if c_["acted"])   # every lone the rule shaped' + NL
    NEW = ('        g["lone_no_spike_crater_moat"] = all(c_["shape_ok_dom"] for c_ in chk_ if c_["acted"] and c_["px"] >= LONE_SMALL_PX)   # v22 (A5, A6): every lone the rule shaped, specks aside; domain cells only' + NL)
    assert p.count(OLD) == 1
    p = p.replace(OLD, NEW)
    OLD = '                      fit=lp_rep_fit, all_rows=chk_)' + NL
    NEW = NL.join([
        '                      fit=lp_rep_fit, all_rows=chk_,',
        '                      version="v22 (agent_A2): loop cones apexed on the current summit unless the target exceeds every footprint cell; one top asserted; the model\'s incisions carried; footprint / 2-cell ring / raised cells filled to their spill level; a second pass (re-check, rebuild on a prominence failure, re-fill); specks exempt from the shape gate only; the shape gate over Stage D domain cells only (option a: held-cell depressions reported under held_depressions)",',
        '                      speck_px_lt=LONE_SMALL_PX,',
        '                      shape_gate_measure="crater_dom_m / moat_dom_m: closed depressions in Stage D domain cells only (the spill surface over every cell)",',
        '                      speck_shape_findings=[c_ for c_ in chk_ if c_["acted"] and c_["px"] < LONE_SMALL_PX and not c_["shape_ok"]],',
        '                      shape_fail_acted_non_speck=sum(1 for c_ in chk_ if c_["acted"] and c_["px"] >= LONE_SMALL_PX and not c_["shape_ok_dom"]),',
        '                      held_depressions=[{k_: c_.get(k_) for k_ in ("lone", "y", "x", "px", "crater_m", "moat_m", "crater_dom_m", "moat_dom_m", "held_dep_px",',
        '                                                                    "held_dep_over_limit_px", "held_deepest_yx", "held_deepest_m", "held_deepest_cls")}',
        '                                        for c_ in chk_ if c_["acted"] and not c_["shape_ok"] and c_["shape_ok_dom"]],',
        '                      second_pass=lp_rep_fit.get("second_pass") if lp_rep_fit else None,',
        '                      single_top_fixes=lp_rep_fit.get("single_top_fixes") if lp_rep_fit else None)',
        ''])
    assert p.count(OLD) == 1
    p = p.replace(OLD, NEW)
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(S / "l3_mountain_lem_v21.py"))
    ap.add_argument("--out", default=str(S / "l3_mountain_lem_v22.py"))
    a = ap.parse_args()
    src, out = Path(a.src), Path(a.out)
    p = build(src.read_text(encoding="utf-8"), src.stem)
    assert not out.exists(), f"{out} exists: never regenerate a driver in use"
    out.write_text(p, encoding="utf-8")
    print("wrote", out, "from", src)


if __name__ == "__main__":
    main()
