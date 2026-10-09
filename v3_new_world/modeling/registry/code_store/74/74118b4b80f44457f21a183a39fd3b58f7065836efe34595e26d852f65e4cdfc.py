"""Patcher (S12, R94 / R95 / R98 -- "raise heights ... then carve the fjords and rough geography into that uplift";
"uplift a plain and then carve dramatic features in it"): l3_mountain_lem_v11 -> v12.

The v10/v11 uplands GREW from the record plain under Stage C's uplift to near steady state (600 steps) and were then
scaled to the ruled means. On the LP fjord window the growth overshot about tenfold (scale factors 0.08-0.12), so the
fit flattened every valley wall tenfold: a uniform low-contrast texture, not Norway's plateau cut by deep valleys
(prototype p_D, 2026-09-25). Lone footprints were rescaled separately and left ring scarps.

v12 TRANSIENT UPLAND MODE (--upland-mode transient, the default; "grow" is v11):
 (1) RAISE: every upland cell starts on a pre-carve surface. For fjord and lone-cluster regions this is the record
     plus (UPL_C_PRE x the ruled mean - record), shaped by Stage C's organic upland field (its coastal ramp, seeded
     noise and stamp massifs) normalised by its 30 km local mean. For islands it rises to UPL_ISL_PRE x the ruled peak
     along the island's own shape. Lones touching an upland start on the plateau (their stamp stands on it), so
     there is no footprint step.
 (2) CARVE: the upland's erodibility, diffusivity and rock uplift are scaled by f = T / (max_steps x dt), so over the run
     each upland evolves for its own time T (UPL_T_MYR: fjord 4 Myr, lone cluster 2, island 2). This is a time
     compression, exact for the linear n = 1 system. Knickpoints run inland from the fjords and the sea and cut deep
     valleys while plateau remnants survive. Rock uplift keeps UPL_U_FRAC of Stage C's upland uplift, so the valley
     floors grade upward inland.
 (3) Tiles holding upland cells run the full step count, with no balance stop, so T is honoured.
 (4) The v10 fit (group means, smoothed factors, soft knee under the peak) is unchanged; it now scales by about 1
     instead of 0.1.
The tile signature carries the mode, so grow-mode checkpoints are never reused. Null path: --upland-mode grow = v11."""
from pathlib import Path

S = Path(__file__).resolve().parents[1]
NL = chr(10)
p = (S / "l3_mountain_lem_v11.py").read_text(encoding="utf-8")
assert p.count('"""' + NL + 'l3_mountain_lem_v11.py --') == 1
p = p.replace('"""' + NL + 'l3_mountain_lem_v11.py --',
              '"""' + NL + 'l3_mountain_lem_v12.py -- v11 with the TRANSIENT UPLAND MODE (R94/R95/R98 "raise, then carve"): upland cells start on' + NL
              + 'a raised pre-carve surface and are carved for their own time T by a time-compressed landscape model (no ring' + NL
              + 'scarps at lone footprints); --upland-mode grow = v11.' + NL + NL
              + 'l3_mountain_lem_v11.py --', 1)
R = []
R.append(("    ltgt = F[\"lone_target\"][sw] if \"lone_target\" in F.files else None" + NL,
          "    ltgt = F[\"lone_target\"][sw] if \"lone_target\" in F.files else None" + NL
          + "    pcol = F[\"pass_col\"][sw] if \"pass_col\" in F.files else None             # v12: Stage C v10 passes released as plateau cols" + NL))
R.append(("import cearoi_native_geom_v1 as G" + NL, "import cearoi_native_geom_v1 as G" + NL + "import cearoi_noise_v1 as NZ" + NL))
R.append(("HILL_CLIP = (0.002, 5.0)",
          "UPL_T_MYR = {1: 4.0, 2: 2.0, 3: 2.0}     # v12: transient carving time of the upland regions (fjord, lone cluster, island)" + NL
          + "UPL_U_FRAC = 0.06                         # v12: rock uplift kept during the transient (fraction of Stage C's upland uplift)" + NL
          + "UPL_Q0, UPL_QA = {1: 0.95, 2: 0.75}, 0.5  # v12: the pre-carve plateau sits Q0 of the way from the record to the ruled high points," + NL          + "                                          #      +- QA x Stage C's local upland shape (coastal ramp, noise, stamp massifs)" + NL
          + "UPL_ISL_PRE = 0.85                        # v12: island pre-carve high point / ruled peak" + NL
          + "PASS_COL_FRAC = 0.8                        # v12: a released pass starts as a col at this fraction of the local plateau raise" + NL
          + "FJ_R_FAST_KM, FJ_R_SLOW_KM, FJ_BETA = 4.0, 40.0, 0.2   # v12: fjord plateau rise from its water: a steep coastal rise and a gentle" + NL
          + "                                          #      regional dome, so every point drains toward its nearest water" + NL
          + "FJ_NOISE = ((25.0, 0.25), (8.0, 0.012))    # v12: seeded plateau undulation: a 25 km distance warp and a light 8 km relief" + NL
          + "UPL_BG_KM, LONE_BG_KM = 30.0, 10.0        # v12: local-mean scale of the upland shape; the plateau under a lone" + NL
          + "HILL_CLIP = (0.002, 5.0)"))
R.append(('    ap.add_argument("--workers", type=int, default=6, help="v11: parallel tile processes (1 = sequential)")' + NL,
          '    ap.add_argument("--workers", type=int, default=6, help="v11: parallel tile processes (1 = sequential)")' + NL
          + '    ap.add_argument("--upland-mode", choices=("transient", "grow"), default="transient", help="v12: raise-then-carve uplands (grow = v11)")' + NL
          + '    ap.add_argument("--upl-t", default="", help="v12: carving time override, e.g. 1:4,2:2,3:2 (Myr by upland type)")' + NL))
# the grow helper: an optional no-stop run
R.append(("def _grow(z_in, geom_, prot_, outl_, K_, D_, U_, acc_, track_, part_path, sig, max_steps, dt):",
          "def _grow(z_in, geom_, prot_, outl_, K_, D_, U_, acc_, track_, part_path, sig, max_steps, dt, no_stop=False):"))
R.append(("                            fill_mode='drain', uplift=U_, acc_crit_km2=acc_, stop=stop_, track_mask=track_)",
          "                            fill_mode='drain', uplift=U_, acc_crit_km2=acc_, stop=None if no_stop else stop_, track_mask=track_)"))
R.append(("    kalp, Dd, u0, acc_scale, dt, max_steps, iso_mode, sig = (job[k] for k in ('kalp', 'D', 'u0', 'acc_scale', 'dt', 'max_steps', 'iso_mode', 'sig'))",
          "    kalp, Dd, u0, acc_scale, dt, max_steps, iso_mode, sig = (job[k] for k in ('kalp', 'D', 'u0', 'acc_scale', 'dt', 'max_steps', 'iso_mode', 'sig'))" + NL
          + "    no_stop = bool(job.get('no_stop', False))"))
R.append(("                         u0 * np.where(own_c, up(u_t), 0.0), acc_scale * up(accf_t), own_c, part, sig, max_steps, dt)",
          "                         u0 * np.where(own_c, up(u_t), 0.0), acc_scale * up(accf_t), own_c, part, sig, max_steps, dt, no_stop)"))
R.append(("                         u0 * np.where(own_c, dn(u_t), 0.0), acc_scale * dn(accf_t), own_c, part, sig, max_steps, dt)",
          "                         u0 * np.where(own_c, dn(u_t), 0.0), acc_scale * dn(accf_t), own_c, part, sig, max_steps, dt, no_stop)"))
R.append(("                        u0 * u_t.astype(np.float64), (acc_scale * accf_t).astype(np.float64), own, part, sig, max_steps, dt)",
          "                        u0 * u_t.astype(np.float64), (acc_scale * accf_t).astype(np.float64), own, part, sig, max_steps, dt, no_stop)"))
R.append(("                sig=sig, iso_factor=round(fiso, 3), iso_mode=iso_mode,",
          "                sig=sig, no_stop=no_stop, iso_factor=round(fiso, 3), iso_mode=iso_mode,"))
# the signature carries the mode
R.append(("|{a.iso_mode}|{sorted(a.family_carve)}\"",
          "|{a.iso_mode}|{sorted(a.family_carve)}|upl:{a.upland_mode}:{a.upl_t}\""))
# jobs carry the no-stop flag
R.append(("                    cls=np.ascontiguousarray(cls[sl]))",
          "                    cls=np.ascontiguousarray(cls[sl]), no_stop=bool(upl_tr is not None and (upl_tr[sl] & own).any()))"))
R.append(("        bl = float(zs[sll][m].min()); ach = float(zi[m].max())",
          "        if upl_tr is not None and upl_tr[sll][m].any():   # v12: a plateau lone scales about its fitted footprint edge" + NL
          + "            ed_ = m & ~ndimage.binary_erosion(m)" + NL
          + "            bl = float(np.median(zi[ed_])) if ed_.any() else float(zi[m].min()); ach = float(zi[m].max())" + NL
          + "        else:" + NL
          + "            bl = float(zs[sll][m].min()); ach = float(zi[m].max())"))
R.append(("            zz[U] = zu2" + NL,
          "            zz[U] = zu2" + NL + "            if upl_tr is not None:" + NL + "                # v12: lones standing on the plateau take the plateau's local effective fit (about the record start)," + NL + "                # so the footprint edge meets its surroundings; the lone rescale then sets the summit about that base" + NL + "                LM = upl_tr & ~U & dom" + NL + "                if LM.any():" + NL + "                    dzu = zu - zsu" + NL + "                    eff = np.where(dzu > 1.0, (zu2 - zsu) / np.maximum(dzu, 1.0), 1.0)" + NL + "                    ef_ = np.zeros((H, W), np.float32); ef_[U] = eff" + NL + "                    wt_ = np.zeros((H, W), np.float32); wt_[U] = 1.0" + NL + "                    sg2 = max(1.0, LONE_BG_KM / step)" + NL + "                    efs = ndimage.gaussian_filter(ef_, sg2) / np.maximum(ndimage.gaussian_filter(wt_, sg2), 1e-6)" + NL + "                    zb_ = zs_fit[LM].astype(np.float64)" + NL + "                    zz[LM] = zb_ + np.maximum(zz[LM] - zb_, 0.0) * efs[LM] + np.minimum(zz[LM] - zb_, 0.0)" + NL + "                    del dzu, eff, ef_, wt_, efs" + NL))
R.append(("    t_grow = time.perf_counter() - t0" + NL + "    zz = z.astype(np.float64)" + NL,
          "    t_grow = time.perf_counter() - t0" + NL + "    z_raw = z.copy()                                   # v12: the landscape model before the fits" + NL + "    zz = z.astype(np.float64)" + NL))
R.append(("    np.save(out / f\"{slug}_lem_domain.npy\", dom)" + NL,
          "    np.save(out / f\"{slug}_lem_domain.npy\", dom)" + NL + "    np.save(out / f\"{slug}_lem_start.npy\", zs)          # v12: the (pre-carve) start" + NL + "    np.save(out / f\"{slug}_lem_raw.npy\", z_raw)         # v12: the landscape model before the rescales and fits" + NL))
R.append(("    report = dict(producer=Path(__file__).name,",
          "    carve_rep = None" + NL + "    if upl_tr is not None and upl_tr.any():" + NL + "        cv_ = np.maximum(zs - z_raw, 0.0)[upl_tr]" + NL + "        carve_rep = dict(carved_m=dict(p50=round(float(np.median(cv_)), 1), p90=round(float(np.percentile(cv_, 90)), 1)," + NL + "                                      p99=round(float(np.percentile(cv_, 99)), 1), max=round(float(cv_.max()), 1))," + NL + "                         share_gt_100m=round(float((cv_ > 100).mean()), 4), share_gt_500m=round(float((cv_ > 500).mean()), 4)," + NL + "                         share_gt_1000m=round(float((cv_ > 1000).mean()), 4), mean_start=round(float(zs[upl_tr].mean()), 1)," + NL + "                         mean_lem=round(float(z_raw[upl_tr].mean()), 1), mean_final=round(float(z[upl_tr].mean()), 1))" + NL + "        print('v12 upland carve:', carve_rep, flush=True)" + NL + "    report = dict(producer=Path(__file__).name,"))
R.append(("            zu = zz[U].astype(np.float64); zsu = zs[U].astype(np.float64)",
          "            zu = zz[U].astype(np.float64); zsu = (zs_fit if zs_fit is not None else zs)[U].astype(np.float64)   # v12"))
R.append(("                  hill_at_cap_share=g_hill_atc, uplands_v10=upl_report, parallel_v11=dict(workers=a.workers, pool_breaks=pool_breaks),",
          "                  hill_at_cap_share=g_hill_atc, uplands_v10=upl_report, upland_transient_v12=tr_report, upland_carve_v12=carve_rep, parallel_v11=dict(workers=a.workers, pool_breaks=pool_breaks),"))
for o, n in R:
    assert p.count(o) == 1, o[:80]
    p = p.replace(o, n)

BLOCK = NL.join([
    "    # ---- v12: TRANSIENT UPLANDS (R94/R95/R98: raise the surface, then carve into it) ------------------------------------",
    "    upl_tr = None; tr_report = None; zs_fit = None; lab_l0 = None; plateau_lones = None",
    "    if upl is not None and a.upland_mode == 'transient':",
    "        u = np.array(u, np.float32); km = np.array(km, np.float32); dmf = np.array(dmf, np.float32)",
    "        UM = dom & (upl > 0)",
    "        upl_tr = UM",
    "        if UM.any():",
    "            T_run = a.max_steps * a.dt / 1e6",
    "            zs0 = zs.copy(); zs_fit = zs0             # the fit scales about the RECORD start (the raise is part of the landscape)",
    "            sg_ = max(1.0, UPL_BG_KM / step)",
    "            den_ = ndimage.gaussian_filter(UM.astype(np.float32), sg_)",
    "            ubar = ndimage.gaussian_filter(np.where(UM, u, 0.0).astype(np.float32), sg_) / np.maximum(den_, 1e-6)",
    "            shape_ = u / np.maximum(ubar, 1e-6)",
    "            pre = zs.copy()",
    "            T_my = dict(UPL_T_MYR)",
    "            for kv_ in [q_ for q_ in a.upl_t.split(',') if q_]:",
    "                k_, v_ = kv_.split(':'); T_my[int(k_)] = float(v_)",
    "            m1 = UM & (upl == 1)",
    "            if m1.any():",
    "                # fjord plateau: a steep rise from the nearest water (fjords, sea, lakes) and a gentle regional dome, with",
    "                # seeded undulation on the full sheet grid (window runs see the same noise) and the drawn stamps as massifs",
    "                wat_ = np.isin(cls, (0, 1, 2))",
    "                _, (wy_, wx_) = ndimage.distance_transform_edt(~wat_, return_indices=True)",
    "                lat_r = c0 + cy * (np.arange(H) + y0w) + cx * (x0w + W / 2.0)",
    "                g_r = E5.geom_from_affine(J, dlat_km, dlon_km, lat_r[:, None])",
    "                sy_ = np.hypot(np.asarray(g_r['gyy'], np.float64), np.asarray(g_r['gxy'], np.float64))[:, 0]",
    "                sx_ = np.hypot(np.asarray(g_r['gyx'], np.float64), np.asarray(g_r['gxx'], np.float64))[:, 0]",
    "                Yr = np.arange(H)[:, None]",
    "                dw_ = np.hypot((Yr - wy_) * sy_[:, None], (np.arange(W)[None, :] - wx_) * sx_[:, None])",
    "                del wy_, wx_",
    "                nzs_ = []",
    "                for sc_km, amp in FJ_NOISE:",
    "                    f_ = NZ.value_noise((Hf, Wf), max(2.0, sc_km / step), slug, 'lem_v12', 'fjord_plateau', int(sc_km), octaves=3)[sw].astype(np.float32)",
    "                    nzs_.append(amp * np.clip((f_ - f_.mean()) / max(float(f_.std()), 1e-9), -2.5, 2.5))",
    "                dw_ = dw_ * (1.0 + nzs_[0])                   # the large scale warps the distance (a monotone-safe undulation)",
    "                rr_ = (1 - FJ_BETA) * (1 - np.exp(-dw_ / FJ_R_FAST_KM)) + FJ_BETA * (1 - np.exp(-dw_ / FJ_R_SLOW_KM))",
    "                nz_ = nzs_[1]",
    "                st_ = ndimage.gaussian_filter(np.isin(cls, (5, 6)).astype(np.float32), max(1.0, 15.0 / step))",
    "                st_ = st_ / max(float(st_.max()), 1e-6)",
    "                q1 = np.clip(UPL_Q0[1] * rr_ * (1.0 + nz_) + 0.05 * st_, 0.0, 1.0)",
    "                pre[m1] = zs[m1] + np.maximum(upeak[m1] - zs[m1], 0.0) * q1[m1]",
    "                del dw_, rr_, nz_, st_, q1",
    "            for tcode in (2,):",
    "                mt = UM & (upl == tcode)",
    "                if mt.any():",
    "                    pre[mt] = zs[mt] + np.maximum(upeak[mt] - zs[mt], 0.0) * np.clip(UPL_Q0[tcode] + UPL_QA * (shape_[mt] - 1.0), 0.0, 1.0)",
    "            mi = UM & (upl == 3)",
    "            if mi.any():",
    "                gi = ugrp[mi]; ui = u[mi]",
    "                gmax = np.zeros(int(gi.max()) + 1, np.float32); np.maximum.at(gmax, gi, ui)",
    "                pre[mi] = zs[mi] + np.maximum(UPL_ISL_PRE * upeak[mi] - zs[mi], 0.0) * (ui / np.maximum(gmax[gi], 1e-6))",
    "            n_pcol = 0",
    "            if pcol is not None:",
    "                pc_ = UM & pcol",
    "                pre[pc_] = zs[pc_] + (pre[pc_] - zs[pc_]) * PASS_COL_FRAC",
    "                n_pcol = int(pc_.sum())",
    "            zs = np.where(UM, np.maximum(zs, pre), zs).astype(np.float32)",
    "            # lones touching an upland stand on the plateau: the start under the stamp is at least the local plateau",
    "            lab_l0, n_l0 = ndimage.label(cls == 5, np.ones((3, 3), bool))",
    "            lone_up = 0; lm = np.zeros((H, W), bool); plateau_lones = None",
    "            if n_l0:",
    "                touch = np.zeros(n_l0 + 1, bool)",
    "                near_up = ndimage.binary_dilation(UM, np.ones((3, 3), bool), 3)",
    "                touch[np.unique(lab_l0[near_up & (lab_l0 > 0)])] = True",
    "                touch[0] = False",
    "                lm = touch[lab_l0] & dom",
    "                if lm.any():",
    "                    sl_ = max(1.0, LONE_BG_KM / step)",
    "                    num_ = ndimage.gaussian_filter(np.where(UM, zs, 0.0).astype(np.float32), sl_)",
    "                    dd_ = ndimage.gaussian_filter(UM.astype(np.float32), sl_)",
    "                    bgp = np.where(dd_ > 1e-3, num_ / np.maximum(dd_, 1e-3), zs)",
    "                    zs = np.where(lm, np.maximum(zs, np.minimum(bgp, np.where(np.isfinite(ceil), ceil, np.inf) - 1.0)), zs).astype(np.float32)",
    "                    # the lone stands on the plateau as its RECORD cone, from the plateau up to its target summit",
    "                    for li_, sll_ in enumerate(ndimage.find_objects(lab_l0), 1):",
    "                        if sll_ is None or not touch[li_]:",
    "                            continue",
    "                        mm_ = (lab_l0[sll_] == li_) & dom[sll_]",
    "                        if mm_.sum() < 3:",
    "                            continue",
    "                        edge_ = mm_ & ~ndimage.binary_erosion(mm_)",
    "                        zr_ = z_rec[sll_].astype(np.float64)",
    "                        rb_ = float(np.median(zr_[edge_])) if edge_.any() else float(zr_[mm_].min()); rt_ = float(zr_[mm_].max())",
    "                        tg_ = float((ltgt[sll_][mm_].max() if ltgt is not None else rt_))",
    "                        shp_ = np.clip((zr_ - rb_) / max(rt_ - rb_, 1.0), 0.0, 1.0)",
    "                        bg_ = bgp[sll_].astype(np.float64)",
    "                        cone_ = bg_ + shp_ * np.maximum(tg_ - 1.0 - bg_, 0.0)",
    "                        zsub_ = zs[sll_]",
    "                        zsub_[mm_] = np.maximum(zsub_[mm_], cone_[mm_]).astype(np.float32)",
    "                    plateau_lones = touch.copy()",
    "                    lone_up = int(touch.sum())",
    "            ft = np.ones((H, W), np.float32)",
    "            for tcode, Tm in T_my.items():",
    "                ft[UM & (upl == tcode)] = Tm / T_run",
    "            if n_l0 and lone_up:",
    "                # lones on a plateau run on the plateau's clock (the nearest upland cell's time), so their footprint",
    "                # erodes with its surroundings: no moat ring at the stamp edge",
    "                _, (ny_, nx_) = ndimage.distance_transform_edt(~UM, return_indices=True)",
    "                ft[lm] = ft[ny_[lm], nx_[lm]]",
    "                del ny_, nx_",
    "                UL = UM | lm",
    "            else:",
    "                UL = UM",
    "            km = np.where(UL, km * ft, km).astype(np.float32)",
    "            dmf = np.where(UL, dmf * ft, dmf).astype(np.float32)",
    "            u = np.where(UL, u * UPL_U_FRAC * ft, u).astype(np.float32)",
    "            upl_tr = UL",
    "            ceil = np.where(UM & np.isfinite(ceil), np.maximum(ceil, zs + 1.0), ceil)",
    "            tr_report = dict(mode='transient', T_myr=T_my, T_run_myr=T_run, fjord_ramp_km=[FJ_R_FAST_KM, FJ_R_SLOW_KM, FJ_BETA], fjord_noise=FJ_NOISE, u_frac=UPL_U_FRAC, q0=UPL_Q0, qa=UPL_QA, island_pre=UPL_ISL_PRE,",
    "                             lones_on_plateau=lone_up, pass_col_px=n_pcol, pass_col_frac=PASS_COL_FRAC)",
    "            for tcode, tname in ((1, 'fjord'), (2, 'lone_cluster'), (3, 'island')):",
    "                mt = UM & (upl == tcode)",
    "                if mt.any():",
    "                    tr_report[tname] = dict(px=int(mt.sum()), record_mean=round(float(zs0[mt].mean()), 1), precarve_mean=round(float(zs[mt].mean()), 1),",
    "                                            target_mean=round(float(umean[mt].mean()), 1), precarve_p99=round(float(np.percentile(zs[mt], 99)), 1),",
    "                                            target_peak_p99=round(float(np.percentile(upeak[mt], 99)), 1), time_factor=round(T_my[tcode] / T_run, 5))",
    "            print('v12 transient uplands:', tr_report, flush=True)",
    "            del den_, ubar, shape_, pre, ft",
    "    lab, tog, tiles = make_tiles(dom, H, W)",
])
assert p.count("    lab, tog, tiles = make_tiles(dom, H, W)" + NL) == 1
p = p.replace("    lab, tog, tiles = make_tiles(dom, H, W)" + NL, BLOCK + NL, 1)
out = S / "l3_mountain_lem_v12.py"
assert not out.exists(), "REFUSED: v12 exists"
out.write_text(p, encoding="utf-8")
print("wrote", out)
