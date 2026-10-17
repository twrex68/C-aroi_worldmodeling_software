upl_tr = None; tr_report = None; zs_fit = None; lab_l0 = None; plateau_lones = None; canyon_rep = None
rk_q0 = None; rk_T = None; rk_cells = None; rk_nd = None; rk_aff = None; rk_sig = ''   # v25 (--region-kinds)
rk_rep = dict(enabled=True, applied=False) if a.region_kinds else None
rk_mt = None; rk_pre2 = None; bgp_l = None   # v26: v24's type-2 pre-raise, kept for the lones' plateau background
phc_hills = None; phc_rep = None    # v16 (D27): the plateau hills whose ceiling was lifted
phc_bgp = None; phc_efs = None      # v18 (D27): the per-cell base of the plateau hills (raise level + plateau fit change)
fjd_aff = None; fjd_sig = ''; fjd_dw = None     # v28 (--fjord-detail): the changed cells, the tile signature suffix, the distance to water
fjd_lm1 = None; fjd_t_prev = None               # v29: the plateau stamps on a fjord cell's clock; the type clock t replaced
fjd_rep = dict(enabled=True, applied=False, set=fjd_cfg) if fjd_cfg is not None else None
if upl is not None and a.upland_mode == 'transient':
    u = np.array(u, np.float32); km = np.array(km, np.float32); dmf = np.array(dmf, np.float32)
    UM = dom & (upl > 0)
    upl_tr = UM
    if UM.any():
        T_run = a.max_steps * a.dt / 1e6
        zs0 = zs.copy(); zs_fit = zs0             # the fit scales about the RECORD start (the raise is part of the landscape)
        sg_ = max(1.0, UPL_BG_KM / step)
        den_ = ndimage.gaussian_filter(UM.astype(np.float32), sg_)
        ubar = ndimage.gaussian_filter(np.where(UM, u, 0.0).astype(np.float32), sg_) / np.maximum(den_, 1e-6)
        shape_ = u / np.maximum(ubar, 1e-6)
        pre = zs.copy()
        T_my = dict(UPL_T_MYR)
        for kv_ in [q_ for q_ in a.upl_t.split(',') if q_]:
            k_, v_ = kv_.split(':'); T_my[int(k_)] = float(v_)
        if fjd_cfg is not None and fjd_cfg['t'] > 0:
            fjd_t_prev = T_my.get(1)
            T_my[1] = float(fjd_cfg['t'])       # v29: the fjord dissection time from the set (the base signature keeps --upl-t)
        if a.region_kinds:
            # v25 (R104-3, ADQ-131 a): the bound regions' pre-raise q0 and run time T by region kind (per cell)
            rk_q0, rk_T, rk_cells, rk_nd, rk_aff, rk_sig, rk_rep = region_kinds_setup(a, slug, table, ugrp, upl, UM, T_my, T_run, step, y0w, x0w)
        m1 = UM & (upl == 1)
        if m1.any():
            # fjord plateau: a steep rise from the nearest water (fjords, sea, lakes) and a gentle regional dome, with
            # seeded undulation on the full sheet grid (window runs see the same noise) and the drawn stamps as massifs
            wat_ = effective_water
            wy_, wx_ = water_indices
            g_r = nt.geom_rows(np.arange(H) + y0w, x0w + W / 2.0, np.arange(x0w, x0w + W, dtype=np.float64))   # v34: (H, 1); azeq (H, W)
            sy_ = np.hypot(np.asarray(g_r['gyy'], np.float64), np.asarray(g_r['gxy'], np.float64))
            sx_ = np.hypot(np.asarray(g_r['gyx'], np.float64), np.asarray(g_r['gxx'], np.float64))
            Yr = np.arange(H)[:, None]
            dw_ = np.hypot((Yr - wy_) * sy_, (np.arange(W)[None, :] - wx_) * sx_)
            del wy_, wx_
            nzs_ = []
            for sc_km, amp in FJ_NOISE:
                f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_km / step), slug, 'lem_v12', 'fjord_plateau', int(sc_km), octaves=3)[sw].astype(np.float32)
                nzs_.append(amp * np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5))
            wbig_ = FJ_WARP_BIG if not a.fj_warp else tuple(float(v_) for v_ in a.fj_warp.split(':'))
            if wbig_[1] > 0:
                fb_ = NZ.value_noise((Hf, Wf), max(2.0, wbig_[0] / step), slug, 'lem_v12', 'fjord_plateau_big', int(wbig_[0]), octaves=2)[sw].astype(np.float32)
                nzs_[0] = nzs_[0] + wbig_[1] * np.clip((fb_ - fb_.mean()) / max(float(fb_.std()), 1e-9), -2.5, 2.5)
                del fb_
            dw_ = dw_ * np.maximum(1.0 + nzs_[0], 0.2)     # the warps bend the distance (a monotone-safe undulation)
            rr_ = (1 - FJ_BETA) * (1 - np.exp(-dw_ / FJ_R_FAST_KM)) + FJ_BETA * (1 - np.exp(-dw_ / FJ_R_SLOW_KM))
            nz_ = nzs_[1]
            st_ = stamp_density
            q1 = np.clip(UPL_Q0[1] * rr_ * (1.0 + nz_) + 0.05 * st_, 0.0, 1.0)
            pre[m1] = zs[m1] + np.maximum(upeak[m1] - zs[m1], 0.0) * q1[m1]
            del dw_, rr_, nz_, st_, q1
        for tcode in (2,):
            mt = UM & (upl == tcode)
            if mt.any():
                # a light seeded undulation (12 km, 4 km) so the carved channels wander (on the smooth ramp they ran as
                # parallel straight scratches, prototype pet4)
                un_ = np.zeros((H, W), np.float32)
                for sc_km, amp in ((12.0, 0.06), (4.0, 0.03)):
                    f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_km / step), slug, 'lem_v12', 'upland_rough', int(sc_km), octaves=2)[sw].astype(np.float32)
                    un_ += amp * np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5)
                q0_ = UPL_Q0[tcode] if rk_q0 is None else rk_q0[mt]     # v25: the bound regions' pre-raise fraction by kind
                pre[mt] = zs[mt] + np.maximum(upeak[mt] - zs[mt], 0.0) * np.clip(q0_ + UPL_QA * (shape_[mt] - 1.0) + un_[mt], 0.0, 1.0)
                del q0_
                if rk_aff is not None:     # v26: v24's pre-raise (UPL_Q0), for the lones' plateau background only
                    rk_mt = mt.copy()
                    rk_pre2 = zs[mt] + np.maximum(upeak[mt] - zs[mt], 0.0) * np.clip(UPL_Q0[tcode] + UPL_QA * (shape_[mt] - 1.0) + un_[mt], 0.0, 1.0)
                del un_
        mi = UM & (upl == 3)
        if mi.any():
            gi = ugrp[mi]; ui = u[mi]
            gmax = np.zeros(int(gi.max()) + 1, np.float32); np.maximum.at(gmax, gi, ui)
            pre[mi] = zs[mi] + np.maximum(CARRAND.island_pre_target(upeak[mi], UPL_ISL_PRE, None if carrand_feature_shift is None else carrand_feature_shift[mi]) - zs[mi], 0.0) * (ui / np.maximum(gmax[gi], 1e-6))
        n_pcol = 0
        if pcol is not None:
            pc_ = UM & pcol
            pre[pc_] = zs[pc_] + (pre[pc_] - zs[pc_]) * PASS_COL_FRAC
            n_pcol = int(pc_.sum())
        zs_l26 = None
        if rk_pre2 is not None:
            pre_d = pre.copy(); pre_d[rk_mt] = rk_pre2
            if pcol is not None:
                pc2_ = rk_mt & pcol
                pre_d[pc2_] = zs[pc2_] + (pre_d[pc2_] - zs[pc2_]) * PASS_COL_FRAC
            zs_l26 = np.where(UM, np.maximum(zs, pre_d), zs).astype(np.float32)     # v26: v24's start
            del pre_d, rk_pre2
            rk_pre2 = None
        zs = np.where(UM, np.maximum(zs, pre), zs).astype(np.float32)
        # lones touching an upland stand on the plateau: the start under the stamp is at least the local plateau
        lab_l0, n_l0 = ndimage.label(cls == 5, np.ones((3, 3), bool))
        lone_up = 0; lm = np.zeros((H, W), bool); plateau_lones = None
        sl_ = max(1.0, LONE_BG_KM / step)
        num_ = ndimage.gaussian_filter(np.where(UM, zs, 0.0).astype(np.float32), sl_)
        dd_ = ndimage.gaussian_filter(UM.astype(np.float32), sl_)
        bgp = np.where(dd_ > 1e-3, num_ / np.maximum(dd_, 1e-3), zs)
        del num_, dd_
        bgp_l = bgp
        if zs_l26 is not None:     # v26: the lones stand on v24's plateau background (the type-2 pre-raise at UPL_Q0)
            num_ = ndimage.gaussian_filter(np.where(UM, zs_l26, 0.0).astype(np.float32), sl_)
            dd_ = ndimage.gaussian_filter(UM.astype(np.float32), sl_)
            bgp_l = np.where(dd_ > 1e-3, num_ / np.maximum(dd_, 1e-3), zs_l26)
            del num_, dd_, zs_l26
        if n_l0:
            touch = np.zeros(n_l0 + 1, bool)
            near_up = ndimage.binary_dilation(UM, np.ones((3, 3), bool), 3)
            touch[np.unique(lab_l0[near_up & (lab_l0 > 0)])] = True
            touch[0] = False
            lm = touch[lab_l0] & dom
            if lm.any():
                zs = np.where(lm, np.maximum(zs, np.minimum(bgp_l, np.where(np.isfinite(ceil), ceil, np.inf) - 1.0)), zs).astype(np.float32)   # v26: bgp_l
                # the lone stands on the plateau as its RECORD cone, from the plateau up to its target summit
                for li_, sll_ in enumerate(ndimage.find_objects(lab_l0), 1):
                    if sll_ is None or not touch[li_]:
                        continue
                    mm_ = (lab_l0[sll_] == li_) & dom[sll_]
                    if mm_.sum() < 3:
                        continue
                    edge_ = mm_ & ~ndimage.binary_erosion(mm_)
                    zr_ = z_rec[sll_].astype(np.float64)
                    rb_ = float(np.median(zr_[edge_])) if edge_.any() else float(zr_[mm_].min()); rt_ = float(zr_[mm_].max())
                    tg_ = float((ltgt[sll_][mm_].max() if ltgt is not None else rt_))
                    shp_ = np.clip((zr_ - rb_) / max(rt_ - rb_, 1.0), 0.0, 1.0)
                    bg_ = bgp_l[sll_].astype(np.float64)     # v26: v24's background
                    cone_ = bg_ + shp_ * np.maximum(tg_ - 1.0 - bg_, 0.0)
                    zsub_ = zs[sll_]
                    zsub_[mm_] = np.maximum(zsub_[mm_], cone_[mm_]).astype(np.float32)
                plateau_lones = touch.copy()
                lone_up = int(touch.sum())
        # plateau HILLS: hill stamps touching an upland stand on the plateau with their authored relief and share
        # its clock (outside the upland mask they grew on the fast clock and were then fitted back to their record
        # heights: kilometre-deep pits in the plateau, prototype pf2)
        lab_h0, n_h0 = ndimage.label(cls == 6, np.ones((3, 3), bool))
        n_hup = 0
        if n_h0:
            near_h = ndimage.binary_dilation(UM, np.ones((3, 3), bool), 3)
            th_ = np.zeros(n_h0 + 1, bool); th_[np.unique(lab_h0[near_h & (lab_h0 > 0)])] = True; th_[0] = False
            hm_ = th_[lab_h0] & dom & ~UM
            if hm_.any():
                hb_ = np.asarray(ndimage.minimum(z_rec, lab_h0, np.arange(n_h0 + 1)), np.float32)
                zs_before_ = zs.copy() if a.plateau_hill_ceiling else None
                zs = np.where(hm_, np.maximum(zs, bgp + np.maximum(z_rec - hb_[lab_h0], 0.0)), zs).astype(np.float32)
                if rk_aff is not None:     # v26: a plateau hill whose background the region kinds changed
                    rk_aff[hm_] |= bgp[hm_] != bgp_l[hm_]
                if a.plateau_hill_ceiling:
                    # v16 (D27): the R19 cap (record + 100 m) rises with the start, by the same amount; the plateau hills
                    # keep their authored headroom above their raised start instead of being clamped onto the old cap
                    phc_lift_ = np.where(hm_ & np.isfinite(ceil), np.maximum(zs.astype(np.float64) - zs_before_.astype(np.float64), 0.0), 0.0)
                    ceil = ceil + phc_lift_
                    phc_hills = hm_.copy()
                    phc_bgp = np.asarray(bgp, np.float64).copy()      # v18: the per-cell plateau level under the raise
                    phc_rep = dict(px=int(hm_.sum()), components=int(th_.sum()),
                                   lift_m=dict(p50=round(float(np.median(phc_lift_[hm_])), 1), p90=round(float(np.percentile(phc_lift_[hm_], 90)), 1), max=round(float(phc_lift_[hm_].max()), 1)))
                    del phc_lift_
                del zs_before_
                lm = lm | hm_
                n_hup = int(th_.sum())
            del near_h
        ft = np.ones((H, W), np.float32)
        for tcode, Tm in T_my.items():
            ft[UM & (upl == tcode)] = Tm / T_run
        if rk_T is not None:
            ft[rk_cells] = rk_T[rk_cells].astype(np.float64) / T_run     # v25: the bound regions' run time by kind (per cell)
            rk_q0 = None; rk_T = None
        if lm.any():
            # lones on a plateau run on the plateau's clock (the nearest upland cell's time), so their footprint
            # erodes with its surroundings: no moat ring at the stamp edge
            ny_, nx_ = upland_indices
            ft[lm] = ft[ny_[lm], nx_[lm]]
            if fjd_cfg is not None and fjd_cfg['t'] > 0:
                fjd_lm1 = np.zeros((H, W), bool); fjd_lm1[lm] = upl[ny_[lm], nx_[lm]] == 1     # v29: on a fjord cell's clock
            lone_lm = lm & (cls == 5)
            ft[lone_lm] = np.maximum(ft[lone_lm], LONE_T_MIN_MYR / T_run)
            if rk_aff is not None:     # v25: a plateau stamp on the clock of a non-default region-kind cell
                hl26_ = lm & ~lone_lm     # v26: only the plateau hills take a non-default clock (the lones keep the type clock)
                rk_aff[hl26_] |= rk_nd[ny_[hl26_], nx_[hl26_]]
                del hl26_
                # v26: a lone whose nearest upland cell is a non-default region cell keeps the TYPE clock (v24's value)
                sel26_ = rk_nd[ny_[lone_lm], nx_[lone_lm]]
                fl26_ = ft[lone_lm]
                fl26_[sel26_] = np.maximum(np.float32(T_my[2] / T_run), np.float32(LONE_T_MIN_MYR / T_run))
                ft[lone_lm] = fl26_
                l26_ = np.zeros((H, W), bool); l26_[lone_lm] = sel26_
                dbg_ = (bgp_l - bgp)[l26_] if l26_.any() else np.zeros(1)
                rk_rep['lones_v26'] = dict(px=int(l26_.sum()), components=int(np.unique(lab_l0[l26_]).size) if l26_.any() else 0, T_myr=T_my[2],
                                           time_factor=round(float(np.float32(T_my[2] / T_run)), 5), q0_background=UPL_Q0[2],
                                           background_v24_minus_v25_m_p10_p50_p90=[round(float(np.percentile(dbg_, q_)), 1) for q_ in (10, 50, 90)])
                print('v26 lones on the type clock:', rk_rep['lones_v26'], flush=True)
                del sel26_, fl26_, l26_, dbg_
            del ny_, nx_
            UL = UM | lm
        else:
            UL = UM
        km = np.where(UL, km * ft, km).astype(np.float32)
        dmf = np.where(UL, dmf * ft, dmf).astype(np.float32)
        u = np.where(UL, u * UPL_U_FRAC * ft, u).astype(np.float32)
        upl_tr = UL
        if fjd_cfg is not None:
            # ---- v28 (R104-8, --fjord-detail): MULTIPLE LEVELS OF DETAIL in the R94 fjord upland, through the landscape
            # model (not noise laid on the final surface). The pre-carve plateau above is v27's; on its type-1 domain cells:
            # (a) a seeded START RELIEF at nested scales (FJD_REL: scale km, fraction of the local pre-raise zs - record
            #     start), so the plateau the network carves is not level between the valleys (D25's smooth remnants);
            # (b) LITHOLOGIC ERODIBILITY variation K x exp(kvar n), n nested at FJD_KSC km (family roughness v2's mechanism):
            #     resistant and weak ground at several scales, so the carve leaves a hierarchy of ridges and basins;
            # (c) optionally a lower channel-initiation area (acc km2, beyond accd km of the water);
            # (d) the fjord time stays --upl-t 1:NN. The noise is a km-isotropic lattice on the sheet's fjord-row mean steps,
            # so the native ~2:1 cells do not stretch it N-S. The R94 fit below (the group means per axis band, FJ_E_COMP,
            # the knee) is v27's, unchanged.
            mfd = UM & (upl == 1)
            if ps_rel is not None:
                mfd &= ~ps_rel & ~ps_crest & ~ps_spur
            if mfd.any():
                nr28 = (F["upl_type"] == 1).sum(axis=1).astype(np.float64)     # the sheet's fjord rows (window-independent)
                rr28 = np.nonzero(nr28 > 0)[0]
                g28 = nt.geom_rows(rr28.astype(np.float64), Wf / 2.0, np.arange(Wf, dtype=np.float64))   # v34: (n, 1); azeq (n, Wf)
                sy28 = np.hypot(np.asarray(g28['gyy'], np.float64), np.asarray(g28['gxy'], np.float64))
                sx28 = np.hypot(np.asarray(g28['gyx'], np.float64), np.asarray(g28['gxx'], np.float64))
                if sy28.shape[1] == 1:     # the ten sheets: v33's rows weighted by their fjord cells
                    sy_ref = float(np.average(sy28[:, 0], weights=nr28[rr28])); sx_ref = float(np.average(sx28[:, 0], weights=nr28[rr28]))
                else:                      # azeq: the mean over the fjord cells themselves
                    wf28 = F["upl_type"][rr28] == 1
                    sy_ref = float(sy28[wf28].mean()); sx_ref = float(sx28[wf28].mean())
                    del wf28
                del nr28, rr28, g28, sy28, sx28
                raise28 = np.maximum(zs.astype(np.float64) - zs0.astype(np.float64), 0.0)
                rel28 = np.zeros((H, W), np.float64)
                for sc_km, fr_ in fjd_cfg['rel']:
                    if fr_ > 0:
                        rel28 += fr_ * fjd_noise(slug, 'fjord_rel', sc_km, Hf, Wf, y0w, x0w, mfd, sy_ref, sx_ref)
                zs_old28 = zs.astype(np.float64)
                zs = np.where(mfd, np.maximum(zs_old28 + raise28 * rel28, zs0.astype(np.float64)), zs).astype(np.float32)
                dz28 = zs.astype(np.float64) - zs_old28
                kmul28 = np.ones((H, W), np.float64)
                if fjd_cfg['kvar'] > 0 and fjd_cfg['ksc']:
                    nk28 = np.zeros((H, W), np.float64); wk28 = 0.0
                    for i_k, sc_k in enumerate(fjd_cfg['ksc']):
                        nk28 += (0.5 ** i_k) * fjd_noise(slug, 'fjord_k', sc_k, Hf, Wf, y0w, x0w, mfd, sy_ref, sx_ref)
                        wk28 += 0.25 ** i_k
                    nk28 = np.clip(nk28 / np.sqrt(wk28), -2.5, 2.5)
                    kmul28 = np.where(mfd, np.exp(fjd_cfg['kvar'] * nk28), 1.0)
                    km = (km * kmul28).astype(np.float32)
                    del nk28
                wat28 = np.isin(cls, (0, 1, 2))
                _, (wy28, wx28) = ndimage.distance_transform_edt(~wat28, return_indices=True)
                gw28 = nt.geom_rows(np.arange(H) + y0w, x0w + W / 2.0, np.arange(x0w, x0w + W, dtype=np.float64))   # v34: (H, 1); azeq (H, W)
                syw28 = np.hypot(np.asarray(gw28['gyy'], np.float64), np.asarray(gw28['gxy'], np.float64))
                sxw28 = np.hypot(np.asarray(gw28['gyx'], np.float64), np.asarray(gw28['gxx'], np.float64))
                fjd_dw = np.hypot((np.arange(H)[:, None] - wy28) * syw28, (np.arange(W)[None, :] - wx28) * sxw28).astype(np.float32)
                del wat28, wy28, wx28, gw28, syw28, sxw28
                acc28 = dict(km2=fjd_cfg['acc'], beyond_km=fjd_cfg['accd'], px=0, before_p50=None)
                if fjd_cfg['acc'] > 0:
                    sa28 = mfd & (fjd_dw > fjd_cfg['accd'])
                    accf = np.array(accf, np.float32)
                    if sa28.any():
                        acc28['before_p50'] = round(float(np.median(accf[sa28])), 3)
                    accf[sa28] = np.float32(fjd_cfg['acc'])
                    acc28['px'] = int(sa28.sum())
                    del sa28
                u_run28 = [round(float(np.percentile(u[mfd], q_)) * a.u0 * a.max_steps * a.dt, 1) for q_ in (10, 50, 90)]   # m over the run (v27)
                if fjd_cfg['ufrac'] != 1.0:
                    # (e) the fjord cells' run uplift x ufrac: v27's transient uplift (u x UPL_U_FRAC x the clock) raises the
                    # uncarved remnants +500..1,200 m over the pre-raise (already 0.95 of the way to upl_peak), so the fit's
                    # knee under upl_peak crushes them onto a smooth cap (the D28 mechanism on the fjord upland, D25)
                    u = np.where(mfd, u * np.float32(fjd_cfg['ufrac']), u).astype(np.float32)
                fjd_aff = mfd.copy()
                t29 = None
                if fjd_cfg['t'] > 0:
                    fjd_aff |= UM & (upl == 1)          # v29: every type-1 domain cell's clock changes (pass cells included)
                    if fjd_lm1 is not None:
                        fjd_aff |= fjd_lm1
                    t29 = dict(t_myr=fjd_cfg['t'], type_clock_replaced_myr=fjd_t_prev, type1_px=int((UM & (upl == 1)).sum()),
                               plateau_stamps_on_fjord_clock_px=int(fjd_lm1.sum()) if fjd_lm1 is not None else 0, affected_px=int(fjd_aff.sum()))
                fjd_sig = '|fd29:' + json.dumps({k_: v_ for k_, v_ in fjd_cfg.items() if k_ not in ('peakfit', 'peakk')}, sort_keys=True)   # the model's inputs only, t included (v29; the peak fit is post-model)

                def _p28(v_):
                    return [round(float(np.percentile(v_, q_)), 3) for q_ in (10, 50, 90)] if v_.size else None
                fjd_rep = dict(enabled=True, applied=True, set=fjd_cfg, px=int(mfd.sum()), ref_steps_km=[round(sy_ref, 4), round(sx_ref, 4)],
                               raise_m_p10_p50_p90=_p28(raise28[mfd]), start_relief_m_p10_p50_p90=_p28(dz28[mfd]),
                               start_relief_abs_m_p50_p90_max=[round(float(np.median(np.abs(dz28[mfd]))), 1), round(float(np.percentile(np.abs(dz28[mfd]), 90)), 1), round(float(np.abs(dz28[mfd]).max()), 1)],
                               k_mult_p10_p50_p90=_p28(kmul28[mfd]), channel_initiation=acc28,
                               run_uplift=dict(ufrac=fjd_cfg['ufrac'], v27_run_uplift_m_p10_p50_p90=u_run28), fjord_time_v29=t29, signature=fjd_sig)
                print('v28 fjord detail (R104-8):', {k_: v_ for k_, v_ in fjd_rep.items() if k_ not in ('set', 'signature')}, flush=True)
                del raise28, rel28, dz28, zs_old28, kmul28
        ceil = np.where(UM & np.isfinite(ceil), np.maximum(ceil, zs + 1.0), ceil)
        tr_report = dict(mode='transient', T_myr=T_my, T_run_myr=T_run, fjord_ramp_km=[FJ_R_FAST_KM, FJ_R_SLOW_KM, FJ_BETA], fjord_noise=FJ_NOISE, u_frac=UPL_U_FRAC, q0=UPL_Q0, qa=UPL_QA, island_pre=UPL_ISL_PRE,
                         lones_on_plateau=lone_up, hills_on_plateau=n_hup, pass_col_px=n_pcol, pass_col_frac=PASS_COL_FRAC)
        for tcode, tname in ((1, 'fjord'), (2, 'lone_cluster'), (3, 'island')):
            mt = UM & (upl == tcode)
            if mt.any():
                tr_report[tname] = dict(px=int(mt.sum()), record_mean=round(float(zs0[mt].mean()), 1), precarve_mean=round(float(zs[mt].mean()), 1),
                                        target_mean=round(float(umean[mt].mean()), 1), precarve_p99=round(float(np.percentile(zs[mt], 99)), 1),
                                        target_peak_p99=round(float(np.percentile(upeak[mt], 99)), 1), time_factor=round(T_my[tcode] / T_run, 5))
        print('v12 transient uplands:', tr_report, flush=True)
        del den_, ubar, shape_, pre, ft
# v12: FAMILY ROUGHNESS for the families without a directional fabric (the dissected ranges combed into straight D8
# scratches on their smooth start, ET-R07): seeded 3-12 km start relief and uplift variation, full-sheet noise
fam_rough_rep = {}
if a.family_rough:
    zs = np.array(zs, np.float32); u = np.array(u, np.float32)
    nzr = None
    nzk = None
    for fcode, spec_fr in (FAM_ROUGH if a.family_rough_v == 1 else FAM_ROUGH2).items():
        amp_m, uvar = spec_fr[0], spec_fr[1]; kvar = spec_fr[2] if len(spec_fr) > 2 else 0.0
        mf = dom & core_mask & (fam == fcode) & ~((upl > 0) if upl is not None else False)
        if ps_rel is not None:
            mf = mf & ~ps_rel          # v19: the released pass cells keep their own seeded saddle start
        if not mf.any():
            continue
        if nzr is None:
            nzr = []
            for sc_km in (12.0, 6.0, 3.0):
                f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_km / step), slug, 'lem_v12', 'family_rough', int(sc_km), octaves=2)[sw].astype(np.float32)
                nzr.append(np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5))
        rel_ = 0.5 * nzr[0] + 0.3 * nzr[1] + 0.2 * nzr[2]
        zs[mf] = zs[mf] + amp_m * rel_[mf]
        if uvar > 0:
            u[mf] = u[mf] * np.clip(1.0 + uvar * nzr[0][mf], 0.3, 2.0)
        if kvar > 0:          # v13: lithologic variation of erodibility (16/8/4 km)
            if nzk is None:
                nzk = np.zeros((H, W), np.float32); wk_ = 0.0
                for i_k, sc_k in enumerate((16.0, 8.0, 4.0)):
                    f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_k / step), slug, 'lem_v13', 'family_k', int(sc_k), octaves=2)[sw].astype(np.float32)
                    nzk += (0.5 ** i_k) * (f_ - f_.mean()) / max(float(f_.std()), 1e-9); wk_ += 0.25 ** i_k
                nzk = np.clip(nzk / np.sqrt(wk_), -2.5, 2.5)
            km = np.array(km, np.float32)
            km[mf] = km[mf] * np.exp(kvar * nzk[mf])
        fam_rough_rep[int(fcode)] = dict(px=int(mf.sum()), start_amp_m=amp_m, uplift_var=uvar, k_var=kvar, version=a.family_rough_v)
    del nzr
    print('v12 family roughness:', fam_rough_rep, flush=True)
# ---- v21 (D28, --upland-u-headroom): the type-2 uplands' RUN UPLIFT scaled by their headroom. The lone-cluster / bound
# region cells are pre-raised toward upl_peak and then uplifted at u x UPL_U_FRAC over their clock (25 Myr), which adds
# several hundred metres whatever the headroom (ET's regions want +110-220 m); the mean fit then brings the surface down
# and the knee pins its tail under the thin peak margin (D28). The uplift x clip((upl_peak - record) / UPL_U_HREF,
# UPL_U_MIN, 1): the big uplands (>= UPL_U_HREF of headroom) keep theirs; the pass frame keeps its own.
hh_rep = None; hh_groups = set(); hh_excl = None; hh_uaff = None; hh_sig = ''     # v32 (R106-1, --hill-headroom)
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
    uhr_rep = dict(enabled=True, href_m=UPL_U_HREF, u_min=UPL_U_MIN, px=0, groups=[])
    if upl is not None:
        mu_ = dom & (upl == 2)
        if ps_rel is not None:
            mu_ &= ~ps_rel & ~ps_crest & ~ps_spur
        if mu_.any():
            hr_ = upeak[mu_].astype(np.float64) - z_rec[mu_].astype(np.float64)
            mult_ = np.clip(hr_ / UPL_U_HREF, UPL_U_MIN, 1.0)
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
            u = np.array(u, np.float32)
            u[mu_] = (u[mu_].astype(np.float64) * mult_).astype(np.float32)
            g_ = ugrp[mu_]
            for gv_ in np.unique(g_):
                s_ = g_ == gv_
                uhr_rep['groups'].append(dict(group=int(gv_), px=int(s_.sum()), headroom_m_p50=round(float(np.median(hr_[s_])), 1),
                                              mult_p50=round(float(np.median(mult_[s_])), 4),
                                              mult_p10_p90=[round(float(np.percentile(mult_[s_], q_)), 4) for q_ in (10, 90)]))
            uhr_rep['px'] = int(mu_.sum())
            uhr_rep['mult_p10_p50_p90'] = [round(float(np.percentile(mult_, q_)), 4) for q_ in (10, 50, 90)]
            del hr_, mult_, g_
        del mu_
    print('v21 upland u headroom (D28):', dict(px=uhr_rep['px'], mult_p10_p50_p90=uhr_rep.get('mult_p10_p50_p90'),
                                               group_mult_p50={r_['group']: r_['mult_p50'] for r_ in uhr_rep['groups']}), flush=True)
else:
    print('v21 upland u headroom (D28): off', flush=True)
if hh_rep is not None and 'part1' not in hh_rep:
    hh_rep['part1'] = dict(active=False, note=('needs --upland-u-headroom (v21): the hill kinds keep v20 uplift' if not a.upland_u_headroom else 'no hill-kind cell in the uplift set'))
