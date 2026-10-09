"""Patcher (S12, R102-6, 2026-09-26): l3_mountain_lem_v19 -> v20. Written by a parallel Opus agent (agent_A); the
integrator checks it before any tracked use. No new flags: every change sits behind v19's --pass-saddles or
--lone-prominence, so both flags off stay v18 bit-for-bit.

(1) ADQ-122 (a) / v19 limit L7 -- the LP wind gaps (--pass-saddles).
    Symptom (v19, LP window 2050/5400/400x550): complexes 2, 3 and 4 had a lower crossing through the range within 15 km
    of the crest (1,311.5 / 1,324.4 / 1,756.4 m against controls of 2,072.8 / 2,069.8 / 2,105.0 m).
    Cause (agent_A v20/diag_frame.py): the bypass leaves a released approach through the range cells along the complex's
    own mountain boundary, crosses a range valley (1,400-1,900 m in v18 as well, sealed there by the held plate) and
    re-enters on the other side. v19 held the divide only along the crest's extension, 5 km into the mountains, and its
    erosion-only approaches incised ~0.8-1.0 km below the saddle start during the model (fit scale 0.08-0.19):
    low base levels that the range streams cut back to.
    Change:
     - the held DIVIDE runs along the whole mountain boundary of the pass system (the complex and its two approach zones)
       out to the foot distance: every range / lone cell within PASS_RIM_PX of it and within PASS_FOOT_KM (15 km) of the
       crest is held at the crest height + tol + a seeded 0..PASS_RIM_UND_M undulation, like the crest (v19's 5 km medial
       spur is kept where it is higher). No path from one side to the other within 15 km can enter the mountains below
       the col;
     - the APPROACH DROP is capped during the model: the released approach cells take PASS_APP_K (0.1) x the
       erodibility, the ratio the v19 fit applied anyway (it kept 0.08-0.19 of the model's carving), so they no longer
       act as kilometre-deep base levels. The saddle start, the fit and the side blend are v19's. (Alternative, not
       built: an absolute floor at control - max(300 m, 25% of the control) -- on LP that is 1,555 m against side low
       ground of 365-450 m, so the drop would be forced into a ~1.1 km step at the polygon edge and the frozen 25 % route
       step would fail.)
     - with the approaches capped, the model's DEPOSITS dominate their change (draft 1, LP complex 4: deposit p90 1,817 m,
       kept x0.8 by v19's linear rule, 44 % of the approach pinned on the grade cap): the pass fit scales the deposits to
       the carving target too, never above the carving's scale (v19's rule is the case rk_dep = rk).
    The tile signature prefix becomes '|ps20:' (v19 --pass-saddles tiles never resume into v20).
(2) v19 limit L3: the driver's own flatness test is the MASKED 3x3 relief (< PASS_FLAT_M) over the original polygon's
    own cells (v19: a 5x5 window that read outside small polygons); the old value is kept in the report (flat_share_v19).
(3) v19 limit L8 (--lone-prominence): a lone the rule re-based whose raise exceeds its modelled relief (the model's summit
    above the stamp's edge median; the R102-6 wording) OR whose modelled summit lies more than LONE_CORE_OFF (1.0) x r_eq off
    the stamp core (measured: on LP 148 the model already reaches 560.4 m against the 542.2 m target, raise -18 m against a
    128.6 m relief; on ET 16 the raise is 195 m against 276 m -- the wording alone does not reach the tilted ridges it was
    meant for) is built as a CONE CENTRED ON THE STAMP CORE (the cell nearest the stamp's centroid among
    those >= 90 % of the maximum distance from its edge) -- base + (target - base)(1 - d/r_c)^1.5, r_c = r_eq +
    max(2 cells, r_eq/2), carrying the model's own incisions (its detrended relief, <= 0, clipped at 25 % of the relief)
    -- instead of the additive correction, which lifted the model's off-core maximum into a tilted ridge (v19: LP 148's
    summit 15.8 km from its core, ET 16's 11.0 km).
Where v20 with a flag on may differ from v19: (1) every tile whose bbox holds a pass-frame cell (a new realisation of the
whole tile, v19 limit L1) and the report; (2) the flatness value and the pass_route_proof gate only; (3) only the lones
the rule raises beyond their modelled relief and their cone skirts.
Authority: R102-6 (ADQ-122 a), R102-5 (the frozen proof), R102-4 / R102-7 (the v19 shape and lone rule as built).
"""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_mountain_lem_v19.py").read_text(encoding="utf-8")
HEAD = '"""' + NL + 'l3_mountain_lem_v19.py --'
assert p.count(HEAD) == 1
p = p.replace(HEAD, '"""' + NL + 'l3_mountain_lem_v20.py -- v19 with (R102-6) the held divide along the whole mountain boundary of a shaped pass (its complex and' + NL
              + 'approach zones) out to 15 km from the crest and the released approaches\' erosion capped (x0.1) during the model (the LP' + NL
              + 'wind gaps), the masked 3x3 flatness test, and a raised lone built as a cone centred on its stamp core when the raise exceeds' + NL
              + 'its modelled relief. No new flags; both off = v18 bit-for-bit.' + NL + NL + 'l3_mountain_lem_v19.py --', 1)

# ---- constants ---------------------------------------------------------------------------------------------------------
OLD = "LONE_MOAT_M = 10.0                         # moat: a closed depression > 10 m deep in the 2-cell ring around the footprint" + NL
NEW = OLD + NL.join([
    "# v20 (R102-6, ADQ-122 a): the divide along the whole mountain boundary; the approach drop capped during the model",
    "PASS_RIM_PX = 1                            # the held rim: mountain cells within 1 cell (8-connected) of the complex or its zones",
    "PASS_RIM_KM = 15.0                         # ... out to the foot distance from the crest (R102-6; = PASS_FOOT_KM)",
    "PASS_RIM_UND_M = 60.0                      # ... held at crest + tol + a seeded 0..60 m undulation (6 km), never below crest + tol",
    "PASS_APP_K = 0.1                           # the released approaches' erodibility during the model (v19 kept 0.08-0.19 of its carving)",
    "PASS_FOOT30_KM = 30.0                      # information only (not gated): the lowest crossing within 30 km of the crest",
    "LONE_CORE_FRAC = 0.9                       # v20 (L8): the stamp core = the cell nearest the centroid among those >= 90% of the max edge distance",
    "LONE_INC_FRAC = 0.25                       # v20 (L8): the centred cone carries the model's incisions down to 25% of its relief",
    "LONE_CORE_OFF = 1.0                        # v20 (L8): ... or when its modelled summit lies > 1 x r_eq off the stamp core (the tilt)",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# ---- (1) the rim in pass_geometry --------------------------------------------------------------------------------------
OLD = '        row["spur_floor"] = np.where(spur, Hc[icy_, icx_] + tol + PASS_SPUR_G * dcr_ * 1000.0, -np.inf)' + NL
NEW = OLD + NL.join([
    "        # v20 (R102-6): the held divide along the whole MOUNTAIN BOUNDARY of the pass system out to the foot distance: every",
    "        # range / lone cell within PASS_RIM_PX of the complex or its zones and within PASS_FOOT_KM of the crest",
    "        sysm_ = cx.copy()",
    "        for z_ in zones:",
    "            sysm_ |= z_",
    "        rim = mtn[bs] & ~cx & (dcr_ <= PASS_RIM_KM) & ndimage.binary_dilation(sysm_, S8_, PASS_RIM_PX)",
    "        row['rim'] = rim",
    "        row['rim_floor'] = np.where(rim, Hc[icy_, icx_] + tol, -np.inf)",
    "        row['dcr'] = dcr_",
    "        row['foot30'] = ~wat[bs] & (dcr_ <= PASS_FOOT30_KM)",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# ---- (2) the masked flatness test in pass_route_proof, and the 30 km bottleneck (information) ---------------------------
OLD = NL.join([
    '    rel5 = ndimage.maximum_filter(zb, 5) - ndimage.minimum_filter(zb, 5)',
    '    out["flat_share"] = round(float((rel5[cx] < PASS_FLAT_M).mean()), 4)',
    '    out["flat_share_original_polygon"] = round(float((rel5[r["cx0"]] < PASS_FLAT_M).mean()), 4)',
    ''])
NEW = NL.join([
    '    rel5 = ndimage.maximum_filter(zb, 5) - ndimage.minimum_filter(zb, 5)',
    '    out["flat_share_v19"] = round(float((rel5[cx] < PASS_FLAT_M).mean()), 4)          # v19: 5x5, read outside the polygon',
    '    out["flat_share_v19_original_polygon"] = round(float((rel5[r["cx0"]] < PASS_FLAT_M).mean()), 4)',
    '    c0_ = r["cx0"]                     # v20 (L3): the MASKED 3x3 relief over the original polygon\'s own cells',
    '    mx_ = ndimage.maximum_filter(np.where(c0_, zb, -np.inf), 3); mn_ = ndimage.minimum_filter(np.where(c0_, zb, np.inf), 3)',
    '    out["flat_share"] = round(float(((mx_ - mn_)[c0_] < PASS_FLAT_M).mean()), 4)',
    ''])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
OLD = NL.join([
    '    L = bottleneck(reg)',
    '    Lf = bottleneck(reg | r["foot"])          # through ANY land within PASS_FOOT_KM (the flank feet included)',
    ''])
NEW = OLD + NL.join([
    '    Lf30 = bottleneck(reg | r["foot30"]) if "foot30" in r else None   # v20: information only (not gated)',
    '    out["bottleneck_foot30_m"] = round(Lf30, 1) if Lf30 is not None else None',
    '    out["rim_px"] = int(r["rim"].sum()) if "rim" in r else None',
    ''])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# ---- (1) the release: the approach erodibility cap and the held rim; the new signature prefix ---------------------------
OLD = NL.join([
    "                for arr_ in (km, dmf, accf, fam):",
    "                    ab_ = arr_[bs_]; ab_[rl_] = arr_[uy_, ux_]",
    ""])
NEW = OLD + NL.join([
    "                kb_ = km[bs_]; kb_[rl_] = kb_[rl_] * PASS_APP_K      # v20 (R102-6): the approach drop capped during the model",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
OLD = NL.join([
    "                zsb[sp_] = sv_[sp_].astype(np.float32); ceb[sp_] = sv_[sp_]; pb_[sp_] = True",
    "                ps_spur[bs_] |= sp_",
    ""])
NEW = OLD + NL.join([
    "                # v20 (R102-6): the held divide along the whole mountain boundary (the rim), out to the foot distance",
    "                rm_ = r_['rim'] & dom[bs_] & ~ps_spur[bs_] & ~ps_rel[bs_] & ~ps_crest[bs_]",
    "                if upl is not None:",
    "                    rm_ &= upl[bs_] == 0",
    "                rv_ = r_['rim_floor'] + PASS_RIM_UND_M * rimu[bs_]",
    "                zsb[rm_] = rv_[rm_].astype(np.float32); ceb[rm_] = rv_[rm_]; pb_[rm_] = True",
    "                ps_spur[bs_] |= rm_",
    "                r_['rim_held_px'] = int(rm_.sum())",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
OLD = "            for r_ in ps_rows:" + NL + "                bs_ = r_[\"bs\"]; cx_ = r_[\"cx\"]; cr_ = r_[\"crest\"]; rl_ = cx_ & ~cr_" + NL
NEW = NL.join([
    "            f_ = NZ.value_noise((Hf, Wf), max(2.0, 6.0 / step), slug, 'lem_v20', 'pass_rim', 6, octaves=2)[sw].astype(np.float64)",
    "            rimu = np.clip(0.5 + 0.25 * (f_ - f_.mean()) / max(float(f_.std()), 1e-9), 0.0, 1.0)   # v20: the rim's seeded 0..1 undulation",
    "            del f_",
    ""]) + OLD
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
OLD = '            ps_sig = f"|ps19:{PASS_TOL_FRAC}:'
NEW = '            ps_sig = f"|ps20:{PASS_RIM_PX}:{PASS_RIM_UND_M}:{PASS_APP_K}:{PASS_RIM_KM}:{PASS_TOL_FRAC}:'
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
OLD = "            del ny_, nx_, relp" + NL
NEW = "            del ny_, nx_, relp, rimu" + NL
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# the pass fit: with the approach erodibility capped the model's DEPOSITS dominate (draft 1, LP complex 4: deposit p90
# 1,817 m kept x0.8 by the linear rule, 44 % of the approach pinned on the grade cap); the deposits take their own scale,
# never above the carving's, so their p90 also meets the target (the v19 rule is the special case rk_dep = rk)
OLD = "            new_ = z0 + rk_ * w_ * (zb_ - z0) + e_ * _smooth01(r_[\"q\"])" + NL
NEW = NL.join([
    "            wd_ = (w_ * dep_)[rl_]",
    "            pd90_ = float(np.percentile(wd_, 90)) if wd_.size else 0.0",
    "            rkd_ = min(rk_, dt_ / max(pd90_, 1.0))            # v20: the deposits scaled to the target too (<= rk)",
    "            new_ = z0 + w_ * (rk_ * np.minimum(zb_ - z0, 0.0) + rkd_ * np.maximum(zb_ - z0, 0.0)) + e_ * _smooth01(r_[\"q\"])",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
OLD = "            ps_fit.append(dict(id=r_[\"id\"], raw_carve_p90_m=round(p90_, 1), target_m=round(dt_, 1), scale=round(rk_, 3),"
NEW = "            ps_fit.append(dict(id=r_[\"id\"], raw_carve_p90_m=round(p90_, 1), target_m=round(dt_, 1), scale=round(rk_, 3), deposit_scale_v20=round(rkd_, 3),"
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# the report: the rim and the cap per complex
OLD = '                for k_ in ("side_px", "d_flank_crest_max_km", "zone_px", "crest_in_pocket_px"):'
NEW = '                for k_ in ("side_px", "d_flank_crest_max_km", "zone_px", "crest_in_pocket_px", "rim_held_px"):'
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
OLD = '                    ent_[k_] = r_[k_]' + NL
NEW = '                    ent_[k_] = r_.get(k_)' + NL
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
OLD = "app_km=PASS_APP_KM), fit=ps_fit,"
NEW = "app_km=PASS_APP_KM, rim_px=PASS_RIM_PX, rim_km=PASS_RIM_KM, rim_und_m=PASS_RIM_UND_M, app_k=PASS_APP_K, foot_km=PASS_FOOT_KM, flat_test='masked 3x3 on the original polygon (v20)'), fit=ps_fit,"
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

# ---- (3) the lone cone centred on the stamp core --------------------------------------------------------------------------
OLD = "    def lp_rebase(i_, sll_, top_):" + NL
NEW = r'''    def lone_centred_cone(i_, sll_, m_, top_):
        """v20 (L8): a lone the rule re-based is built as a cone centred on the stamp core, carrying the model's own
        incisions, when the raise exceeds its modelled relief (its summit above the stamp's edge median; the R102-6 wording)
        OR its modelled summit lies more than LONE_CORE_OFF x r_eq off the core (the tilted ridge the wording was meant to
        catch: on LP 148 and ET 16 the raise does NOT exceed the modelled relief -- agent_A's v20 probe). False = the v8-v14 fit."""
        row_ = lp_rows[i_]
        base_ = float(row_["base_fit"])
        dyk_, dxk_ = lp_step(i_)
        px_ = int(m_.sum()); r_eq_ = float(np.sqrt(px_ * dyk_ * dxk_ / np.pi))
        r_c = r_eq_ + max(LONE_SKIRT_CELLS * 0.5 * (dyk_ + dxk_), LONE_SKIRT_FRAC * r_eq_)
        pad_ = int(np.ceil(r_c / min(dyk_, dxk_))) + 3
        ya_, yb_ = max(0, sll_[0].start - pad_), min(H, sll_[0].stop + pad_)
        xa_, xb_ = max(0, sll_[1].start - pad_), min(W, sll_[1].stop + pad_)
        s3_ = (slice(ya_, yb_), slice(xa_, xb_))
        mm_ = (lab_l[s3_] == i_) & ~prot[s3_]
        de_ = ndimage.distance_transform_edt(mm_, sampling=(dyk_, dxk_))
        ys_, xs_ = np.nonzero(mm_ & (de_ >= LONE_CORE_FRAC * float(de_.max())))
        yc_, xc_ = np.nonzero(mm_)
        cy0_, cx0_ = float(yc_.mean()), float(xc_.mean())
        k_ = int(np.argmin(np.hypot((ys_ - cy0_) * dyk_, (xs_ - cx0_) * dxk_)))
        cy_, cx_ = int(ys_[k_]), int(xs_[k_])
        zb_ = zz[s3_]
        ed_ = mm_ & ~ndimage.binary_erosion(mm_)
        bl_ = float(np.median(zb_[ed_])) if ed_.any() else float(zb_[mm_].min())
        ach_ = float(zb_[mm_].max())
        rel_mod = max(ach_ - bl_, 0.0)
        ty_, tx_ = np.unravel_index(np.argmax(np.where(mm_, zb_, -np.inf)), mm_.shape)
        off_ = float(np.hypot((ty_ - cy_) * dyk_, (tx_ - cx_) * dxk_))
        row_["centred_cone_test"] = dict(raise_m=round(top_ - ach_, 1), modelled_relief_m=round(rel_mod, 1), modelled_summit_off_core_km=round(off_, 1),
                                         r_eq_km=round(r_eq_, 2), raise_exceeds_relief=bool(top_ - ach_ > rel_mod), off_core=bool(off_ > LONE_CORE_OFF * r_eq_))
        if not (top_ - ach_ > rel_mod or off_ > LONE_CORE_OFF * r_eq_):
            return False
        Yc_, Xc_ = np.mgrid[0:mm_.shape[0], 0:mm_.shape[1]]
        d_ = np.hypot((Yc_ - cy_) * dyk_, (Xc_ - cx_) * dxk_)
        T_ = base_ + (top_ - base_) * np.clip(1.0 - d_ / max(r_c, 1e-6), 0.0, 1.0) ** 1.5
        inc_ =np.clip(zb_ - ndimage.gaussian_filter(zb_, 1.5), -LONE_INC_FRAC * (top_ - base_), 0.0)   # the model's incisions only
        tgt_ = T_ + inc_
        tgt_[cy_, cx_] = top_
        skirt_ = (d_ < r_c) & dom[s3_] & ~(lab_l[s3_] > 0)
        if ps_rel is not None:
            skirt_ &= ~ps_rel[s3_] & ~ps_crest[s3_] & ~ps_spur[s3_]
        up_ = mm_ | (skirt_ & (tgt_ > zb_))
        z_old_ = zb_.copy()
        zb_[up_] = tgt_[up_]
        # the carried incisions must drain: closed depressions inside the rebuilt cone are filled to their spill level
        # (draft 3: craters of 6.8 m on LP 148 and 118.1 m on ET 16 where a model valley was cut off by the raised skirt)
        fz_ = _fill_from_edge(zb_, ndimage.binary_dilation(up_, S8_, 2))
        zb_[up_] = np.maximum(zb_[up_], fz_[up_])
        rz_ = (zb_ - z_old_)[up_]
        tgt_ = zb_.copy()
        cb_ = ceil[s3_]; cb_[up_] = np.maximum(cb_[up_], tgt_[up_])
        ld_ = lp_done[s3_]; ld_[up_] = True
        row_["centred_cone"] = dict(core_yx=[int(ya_ + cy_ + y0w), int(xa_ + cx_ + x0w)], r_cone_km=round(r_c, 2), modelled_relief_m=round(rel_mod, 1),
                                    raise_m=round(top_ - ach_, 1), modelled_summit_off_core_km=round(off_, 1), lone_px=int(mm_.sum()), skirt_px=int((up_ & ~mm_).sum()),
                                    changed_m_p50_min_max=[round(float(np.median(rz_)), 1), round(float(rz_.min()), 1), round(float(rz_.max()), 1)])
        return True

''' + OLD
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)
OLD = NL.join([
    "        for i_, top_ in lp_deferred:",
    "            sll_ = lobj[i_ - 1]",
    "            m_ = (lab_l[sll_] == i_) & ~prot[sll_]",
    "            lone_fit(i_, sll_, m_, lp_rebase(i_, sll_, top_))",
    ""])
NEW = NL.join([
    "        for i_, top_ in lp_deferred:",
    "            sll_ = lobj[i_ - 1]",
    "            m_ = (lab_l[sll_] == i_) & ~prot[sll_]",
    "            new_ = lp_rebase(i_, sll_, top_)",
    "            if new_ > top_ + 0.5 and lone_centred_cone(i_, sll_, m_, new_):     # v20 (L8): the cone centred on the stamp core",
    "                continue",
    "            lone_fit(i_, sll_, m_, new_)",
    ""])
assert p.count(OLD) == 1
p = p.replace(OLD, NEW)

if __name__ == "__main__":      # (imported, the module only builds the text `p`: the scratch tests ran it as a draft first)
    out = S / "l3_mountain_lem_v20.py"
    assert not out.exists(), "v20 exists: never regenerate a driver in use"
    out.write_text(p, encoding="utf-8")
    print("wrote", out)
