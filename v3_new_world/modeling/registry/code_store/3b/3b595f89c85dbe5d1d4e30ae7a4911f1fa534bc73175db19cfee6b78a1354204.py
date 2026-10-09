#!/usr/bin/env python3
"""
make_mountain_lem_v28.py -- driver v28 = v27 + --fjord-detail (R104-8): MULTIPLE LEVELS OF DETAIL in the R94 fjord upland
(upland type 1) through the landscape model. Flag off = v27 bit-exact (the surface, the start, the raw model, the report).

Why (the author, R104-8: "with kethara's fjords, attempt greater detail carving then was done for LP as a comparitor, make
sure to compare to the norway reference, and if to flat on the interior of fjord area, take another pass to add multiple
levels of detail"): the fjord upland is pre-raised toward upl_peak as a smooth ramp-and-dome with a 25 km distance warp and a
light 8 km relief (FJ_NOISE), then carved for T = 35 Myr; the network reaches the interior only along a few trunks and the
uncarved plateau between them stays level (defect D25; LP's interior carve p50 ~33 m). Family roughness v2 (start relief +
lithologic erodibility variation) is applied to the dissected family only.

The change, behind --fjord-detail, on the type-1 domain cells (after v27's pre-raise, the plateau lones / hills and the
clocks; before the transient ceiling lift):
  (a) a seeded START RELIEF at nested scales, FJD_REL = (24 km, 0.04), (12, 0.03), (6, 0.02), (3, 0.01): each unit field
      times its fraction times the local pre-raise (zs - the record start), added to the pre-carve plateau (the raise kept;
      never below the record start);
  (b) LITHOLOGIC ERODIBILITY variation: K x exp(FJD_KVAR n), FJD_KVAR = 0.5, n nested at FJD_KSC = 32 / 16 / 8 / 4 km with
      weights 0.5^i, renormalised to unit sd, clipped +-2.5 (family roughness v2's mechanism);
  (c) optionally a lower CHANNEL-INITIATION area FJD_ACC km2 on the fjord cells beyond FJD_ACCD km of the water (default 0 =
      the field's 10 km2 kept);
  (d) the fjord time stays the existing --upl-t 1:NN;
  (e) the fjord cells' RUN UPLIFT x FJD_UFRAC (default 1 = v27): v27's transient uplift raises the uncarved remnants
      +500..1,200 m above the pre-raise (itself 0.95 of the way to upl_peak);
  (f) FJD_PEAKFIT = 1: THE FJORD PEAK FIT -- v21's D28 fit applied to the type-1 groups: from v10's mean fit before any knee,
      the above-mean excess scaled by 1 / e99 (e99 = the p99 of (z - tm) / (tp - tm) above tm) so its p99 meets the peak
      margin, the group means re-met by v10's two adj passes with the knee capped at tm + FJD_PEAK_K (tp - tm) (1.4, v21's),
      the ceiling lifted to that cap. Why: measured on the Kethara windows (agent_G, 2026-09-27), the landscape model's raw
      fjord surface has NO smooth cells (5x5 relief < 10 m: 0.0; relief 540 m p50 on the cells that end smooth); the v10
      knee (from 80% of the span record -> upl_peak, i.e. just above the fjord's own mean target) crushes the grown remnants
      onto a smooth cap: every smooth final cell lies above the knee start. D25 is D28 on the fjord upland.
      (Tested and NOT carried: a "joint solve" -- 8 alternations of the p99 excess scale and a knee-free mean re-fit before
      the knee passes. It meets the group means to ~1%, but converges on squeezing the whole above-mean excess toward zero:
      the tops flatten again -- Kethara interior window: smooth share 0.18-0.33, relief at 2.5 km p50 8-13 m.)
  The noise is new: a km-ISOTROPIC lattice (spacing = the scale on the sheet's fjord-row mean steps, so the native ~2:1 cells
  do not stretch it N-S), evaluated with a cubic B-spline (local support: a window run sees exactly the full sheet's values),
  normalised by the B-spline's sd over white noise (151/315), seeded (20260918, "lem_v28", slug, key, scale).
  --fjord-detail-set "rel=24:0.04/12:0.03/6:0.02/3:0.01;kvar=0.5;ksc=32/16/8/4;acc=0;accd=0;ufrac=1;peakfit=0;peakk=1.4"
  overrides any of them.
  The R94 mean fit (the v10 group means per axis band x FJ_E_COMP) is v27's code, unchanged: the detail does not move the
  group means or the profile's ends; with peakfit=1 the means are re-met the v10 way and only the knee above them changes.
  The tile signature of a tile whose bbox holds a changed fjord cell gains "|fd28:<the model's inputs of the set>" (those
  tiles re-roll; the rest keep v27's signature and resume; peakfit / peakk are post-model and do not enter it).
  Report fjord_detail_v28: the set, the reference steps, the raise, the start relief, the
  erodibility multiplier, the channel-initiation change, and on the final Stage D surface the smooth share (5x5 relief
  < 10 m) and the 5-cell relief over the fjord cells and their interior (> 30 km from the water), the carve, the tiles.

    python make_mountain_lem_v28.py [--src scripts/l3_mountain_lem_v27.py] [--out scripts/l3_mountain_lem_v28.py]
"""
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "v28 (2026-09-27, agent_G; R104-8, Kethara's fjords): --fjord-detail -- MULTIPLE LEVELS OF DETAIL in the R94 fjord upland\n"
            "(type 1) through the landscape model: (a) a seeded start relief at nested scales (FJD_REL, fractions of the local\n"
            "pre-raise) on the pre-carve plateau, (b) lithologic erodibility variation K x exp(FJD_KVAR n) at FJD_KSC km, (c) an\n"
            "optional lower channel-initiation area (FJD_ACC beyond FJD_ACCD km of the water), (d) the fjord time via --upl-t 1:NN,\n"
            "(e) the fjord run uplift x FJD_UFRAC, (f) FJD_PEAKFIT: v21's D28 peak fit on the type-1 groups (the above-mean excess\n"
            "scaled to the peak margin, the means re-met, the knee cap at upl_mean + FJD_PEAK_K x margin: the v10 knee crushed the\n"
            "grown remnants onto a smooth cap, D25); the noise a km-isotropic cubic B-spline lattice (window == full sheet).\n"
            "--fjord-detail-set overrides. The R94 mean fit is v27's. Tiles holding a changed fjord cell carry |fd28:<model inputs>.\n"
            "Report fjord_detail_v28. Flag off == v27 bit-exact.\n")

REPL = [
    # 1. the import of the seeded generator (the lattice noise)
    ("import cearoi_noise_v1 as NZ\n",
     "import cearoi_noise_v1 as NZ\n"
     "import cearoi_seeds_v1 as SS\n"),
    # 2. the constants
    ("UPL_ISL_MAX_M = 3000.0                     # v27: ... never above the island contract's maximum (R100-3)\n",
     "UPL_ISL_MAX_M = 3000.0                     # v27: ... never above the island contract's maximum (R100-3)\n"
     "# v28 (R104-8, --fjord-detail): MULTIPLE LEVELS OF DETAIL in the R94 fjord upland (type 1), through the landscape model\n"
     "FJD_REL = ((24.0, 0.04), (12.0, 0.03), (6.0, 0.02), (3.0, 0.01))   # seeded start relief: (scale km, fraction of the local pre-raise)\n"
     "FJD_KVAR = 0.5                             # lithologic erodibility variation: K x exp(FJD_KVAR n), n nested at FJD_KSC km\n"
     "FJD_KSC = (32.0, 16.0, 8.0, 4.0)           # ... weights 0.5^i, renormalised to unit sd (family roughness v2's mechanism)\n"
     "FJD_ACC = 0.0                              # channel-initiation area on the fjord cells (km2); 0 = the field's (Stage C's fjord 10 km2) kept\n"
     "FJD_ACCD = 0.0                             # ... only beyond this distance from the water (km; 0 = every fjord cell)\n"
     "FJD_UFRAC = 1.0                            # the fjord cells' RUN uplift x this (1 = v27's u x UPL_U_FRAC x the clock: the uncarved remnants\n"
     "                                           #   grow +500..1,200 m above the pre-raise, far over upl_peak, and the fit's knee crushes them)\n"
     "FJD_PEAKFIT = 0                            # 1 = THE FJORD PEAK FIT (v21's D28 fit on the type-1 groups): the above-mean excess scaled so\n"
     "FJD_PEAK_K = 1.4                           #   its p99 meets the peak margin, the means re-met, the knee cap at upl_mean + K (upl_peak - upl_mean)\n"
     "FJD_SEED = 20260918                        # the project seed; the noise is a km-isotropic lattice (spacing = the scale on the sheet's\n"
     "FJD_BSPL_SD = 151.0 / 315.0                # fjord-row mean steps), cubic B-spline (local: a window sees the full sheet's field exactly);\n"
     "                                           # FJD_BSPL_SD = the sd of a 2-D cubic B-spline over unit white noise\n"),
    # 3. the set parser and the lattice noise (before the v25 kind-set parser)
    ("def parse_region_kind_set(spec, table):\n",
     r'''def parse_fjord_detail_set(spec):
    """v28: --fjord-detail-set 'rel=24:0.04/12:0.03/6:0.02/3:0.01;kvar=0.5;ksc=32/16/8/4;acc=0;accd=0' over the FJD_* defaults."""
    cfg = dict(rel=[[float(s_), float(f_)] for s_, f_ in FJD_REL], kvar=float(FJD_KVAR), ksc=[float(s_) for s_ in FJD_KSC],
               acc=float(FJD_ACC), accd=float(FJD_ACCD), ufrac=float(FJD_UFRAC), peakfit=float(FJD_PEAKFIT), peakk=float(FJD_PEAK_K))
    for item in [s_.strip() for s_ in (spec or "").split(";") if s_.strip()]:
        k_, eq_, v_ = item.partition("=")
        k_ = k_.strip()
        try:
            if not eq_:
                raise ValueError("no '='")
            if k_ == "rel":
                cfg["rel"] = [[float(p_.split(":")[0]), float(p_.split(":")[1])] for p_ in v_.split("/") if p_.strip()]
            elif k_ == "ksc":
                cfg["ksc"] = [float(p_) for p_ in v_.split("/") if p_.strip()]
            elif k_ in ("kvar", "acc", "accd", "ufrac", "peakfit", "peakk"):
                cfg[k_] = float(v_)
            else:
                raise ValueError("unknown key")
        except (ValueError, IndexError) as e_:
            raise SystemExit(f"REFUSED v28: --fjord-detail-set item {item!r}: {e_} (keys rel, kvar, ksc, acc, accd, ufrac, peakfit, peakk)")
    if not (0.0 <= cfg["ufrac"] <= 1.0) or cfg["peakfit"] not in (0.0, 1.0) or not (1.0 <= cfg["peakk"] <= 2.0):
        raise SystemExit(f"REFUSED v28: ufrac must lie in [0, 1], peakfit 0 or 1, peakk in [1, 2] (got {cfg})")
    if any(s_ <= 0.0 or not (0.0 <= f_ <= 0.5) for s_, f_ in cfg["rel"]):
        raise SystemExit(f"REFUSED v28: rel scales must be > 0 km and fractions in [0, 0.5] (got {cfg['rel']})")
    if not (0.0 <= cfg["kvar"] <= 2.0) or any(s_ <= 0.0 for s_ in cfg["ksc"]) or cfg["acc"] < 0.0 or cfg["accd"] < 0.0:
        raise SystemExit(f"REFUSED v28: kvar must lie in [0, 2], ksc > 0, acc >= 0, accd >= 0 (got {cfg})")
    return cfg


def fjd_noise(slug, key, sc_km, Hf, Wf, y0w, x0w, sel, sy_ref, sx_ref):
    """v28: a unit seeded noise at sc_km on a km-isotropic lattice (spacing sc_km on the sheet's fjord-row mean steps sy_ref,
    sx_ref), a cubic B-spline (local support: a window run sees exactly the full sheet's values), / FJD_BSPL_SD, clipped +-2.5;
    evaluated on sel only (0 elsewhere)."""
    gh = int(np.ceil(Hf * sy_ref / sc_km)) + 5
    gw = int(np.ceil(Wf * sx_ref / sc_km)) + 5
    lat_ = SS.rng(FJD_SEED, "lem_v28", slug, key, int(round(sc_km * 1000.0))).standard_normal((gh, gw))
    ys_, xs_ = np.nonzero(sel)
    v_ = ndimage.map_coordinates(lat_, [(ys_ + y0w) * (sy_ref / sc_km) + 1.0, (xs_ + x0w) * (sx_ref / sc_km) + 1.0],
                                 order=3, prefilter=False, mode="nearest")
    out_ = np.zeros(sel.shape, np.float32)
    out_[sel] = np.clip(v_ / FJD_BSPL_SD, -2.5, 2.5)
    return out_


def parse_region_kind_set(spec, table):
'''),
    # 4. the flags
    ("    ap.add_argument(\"--region-kind-set\", default=\"\", help=\"v25: per-kind overrides KIND:Q0:T[,KIND:Q0:T...], e.g. 'hill and valley:0.45:40,rolling:0.35:45' (needs --region-kinds)\")\n",
     "    ap.add_argument(\"--region-kind-set\", default=\"\", help=\"v25: per-kind overrides KIND:Q0:T[,KIND:Q0:T...], e.g. 'hill and valley:0.45:40,rolling:0.35:45' (needs --region-kinds)\")\n"
     "    ap.add_argument(\"--fjord-detail\", action=\"store_true\", help=\"v28 (R104-8): multiple levels of detail in the R94 fjord upland through the landscape model: nested seeded start relief (fractions of the local pre-raise), lithologic erodibility variation, an optional lower channel-initiation area (FJD_*); the R94 fit unchanged (off = v27)\")\n"
     "    ap.add_argument(\"--fjord-detail-set\", default=\"\", help=\"v28: overrides 'rel=24:0.04/12:0.03/6:0.02/3:0.01;kvar=0.5;ksc=32/16/8/4;acc=0;accd=0;ufrac=1;peakfit=0;peakk=1.4' (acc 0 = the field's channel-initiation area kept; ufrac = the fjord run uplift multiplier; peakfit 1 = the fjord peak fit; needs --fjord-detail)\")\n"),
    # 5. refuse a bad set before any work
    ("        parse_region_kind_set(a.region_kind_set, REGION_KIND_DISSECTION)     # v25: refuse a bad table before any work\n",
     "        parse_region_kind_set(a.region_kind_set, REGION_KIND_DISSECTION)     # v25: refuse a bad table before any work\n"
     "    if a.fjord_detail_set and not a.fjord_detail:\n"
     "        raise SystemExit(\"REFUSED v28: --fjord-detail-set needs --fjord-detail\")\n"
     "    fjd_cfg = parse_fjord_detail_set(a.fjord_detail_set) if a.fjord_detail else None     # v28: refuse a bad set before any work\n"),
    # 6. the state
    ("    phc_bgp = None; phc_efs = None      # v18 (D27): the per-cell base of the plateau hills (raise level + plateau fit change)\n",
     "    phc_bgp = None; phc_efs = None      # v18 (D27): the per-cell base of the plateau hills (raise level + plateau fit change)\n"
     "    fjd_aff = None; fjd_sig = ''; fjd_dw = None     # v28 (--fjord-detail): the changed cells, the tile signature suffix, the distance to water\n"
     "    fjd_rep = dict(enabled=True, applied=False, set=fjd_cfg) if fjd_cfg is not None else None\n"),
    # 7. the detail (after the pre-raise, the plateau stamps and the clocks; before the transient ceiling lift)
    ("            ceil = np.where(UM & np.isfinite(ceil), np.maximum(ceil, zs + 1.0), ceil)\n",
     r'''            if fjd_cfg is not None:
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
                    lat28 = c0 + cy * rr28.astype(np.float64) + cx * (Wf / 2.0)
                    g28 = E5.geom_from_affine(J, dlat_km, dlon_km, lat28[:, None])
                    sy28 = np.hypot(np.asarray(g28['gyy'], np.float64), np.asarray(g28['gxy'], np.float64))[:, 0]
                    sx28 = np.hypot(np.asarray(g28['gyx'], np.float64), np.asarray(g28['gxx'], np.float64))[:, 0]
                    sy_ref = float(np.average(sy28, weights=nr28[rr28])); sx_ref = float(np.average(sx28, weights=nr28[rr28]))
                    del nr28, rr28, lat28, g28, sy28, sx28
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
                    latw28 = c0 + cy * (np.arange(H) + y0w) + cx * (x0w + W / 2.0)
                    gw28 = E5.geom_from_affine(J, dlat_km, dlon_km, latw28[:, None])
                    syw28 = np.hypot(np.asarray(gw28['gyy'], np.float64), np.asarray(gw28['gxy'], np.float64))[:, 0]
                    sxw28 = np.hypot(np.asarray(gw28['gyx'], np.float64), np.asarray(gw28['gxx'], np.float64))[:, 0]
                    fjd_dw = np.hypot((np.arange(H)[:, None] - wy28) * syw28[:, None], (np.arange(W)[None, :] - wx28) * sxw28[:, None]).astype(np.float32)
                    del wat28, wy28, wx28, latw28, gw28, syw28, sxw28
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
                    fjd_sig = '|fd28:' + json.dumps({k_: v_ for k_, v_ in fjd_cfg.items() if k_ not in ('peakfit', 'peakk')}, sort_keys=True)   # the model's inputs only (the peak fit is post-model)

                    def _p28(v_):
                        return [round(float(np.percentile(v_, q_)), 3) for q_ in (10, 50, 90)] if v_.size else None
                    fjd_rep = dict(enabled=True, applied=True, set=fjd_cfg, px=int(mfd.sum()), ref_steps_km=[round(sy_ref, 4), round(sx_ref, 4)],
                                   raise_m_p10_p50_p90=_p28(raise28[mfd]), start_relief_m_p10_p50_p90=_p28(dz28[mfd]),
                                   start_relief_abs_m_p50_p90_max=[round(float(np.median(np.abs(dz28[mfd]))), 1), round(float(np.percentile(np.abs(dz28[mfd]), 90)), 1), round(float(np.abs(dz28[mfd]).max()), 1)],
                                   k_mult_p10_p50_p90=_p28(kmul28[mfd]), channel_initiation=acc28,
                                   run_uplift=dict(ufrac=fjd_cfg['ufrac'], v27_run_uplift_m_p10_p50_p90=u_run28), signature=fjd_sig)
                    print('v28 fjord detail (R104-8):', {k_: v_ for k_, v_ in fjd_rep.items() if k_ not in ('set', 'signature')}, flush=True)
                    del raise28, rel28, dz28, zs_old28, kmul28
            ceil = np.where(UM & np.isfinite(ceil), np.maximum(ceil, zs + 1.0), ceil)
'''),
    # 7b. the fjord peak fit (inside the v10 group fit, after v21 / v27; before the fitted values are written)
    ("            zz[U] = zu2\n",
     r'''            if fjd_cfg is not None and fjd_cfg['peakfit'] > 0 and (tyu == 1).any():
                # ---- v28 (--fjord-detail, peakfit=1): THE FJORD PEAK FIT (v21's D28 fit on the type-1 groups). v10 meets each fjord
                # group's MEAN (x FJ_E_COMP) and caps every cell with a tanh knee under upl_peak from 80% of the span record ->
                # peak; the fjord mean itself sits at ~0.8 of that span, so the whole above-mean half of the upland -- the
                # uncarved remnants, grown far above upl_peak by the transient uplift -- is crushed onto a smooth cap (D25; the
                # model's raw surface has no smooth cells). From the mean fit BEFORE any knee: per group e99 = the p99 of
                # (z - tm) / (tp - tm) over its cells above tm; e99 > 1 scales the above-mean excess by 1 / e99 (the factor spread
                # 15 km, as r_g); the mean is re-met by v10's two adj passes, their knee capping at tm + peakk (tp - tm); the
                # ceiling of those cells is lifted to that cap. The group means (the R94 profile) are re-met exactly as v10's.
                t1f = tyu == 1
                zb1 = zsu + np.maximum(zu - zsu, 0.0) * rs + np.minimum(zu - zsu, 0.0)     # v10's mean fit, no knee
                mg1 = np.maximum(tp - tm, 1e-3)
                cap1 = tm + fjd_cfg['peakk'] * (tp - tm)
                f1 = np.ones(gs_.size); rows28 = {}
                for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                    idx = order_[s0:s0 + c0_]
                    if tyu[idx[0]] != 1:
                        continue
                    ab_ = idx[zb1[idx] > tm[idx]]
                    e99_ = float(np.percentile((zb1[ab_] - tm[ab_]) / mg1[ab_], 99)) if ab_.size else 0.0
                    if e99_ > 1.0:
                        f1[j] = 1.0 / e99_
                    rows28[j] = dict(group=int(gs_[j]), px=int(c0_), e99_before=round(e99_, 3), factor=round(float(f1[j]), 4),
                                     p99_v27=round(float(np.percentile(zu2[idx], 99)), 1), peak_p99=round(float(np.percentile(tp[idx], 99)), 1),
                                     within5_peak_v27=round(float((zu2[idx] >= tp[idx] - 5.0).mean()), 4))
                fs1 = spread(f1)
                zb1 = np.where(t1f & (zb1 > tm), tm + (zb1 - tm) * fs1, zb1)
                for _ in range(2):
                    adj = np.ones(gs_.size)
                    for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                        idx = order_[s0:s0 + c0_]
                        if tyu[idx[0]] != 1:
                            continue
                        b_ = zsu[idx].mean()
                        adj[j] = np.clip((tm[idx].mean() - b_) / max(zb1[idx].mean() - b_, 1.0), 0.5, 2.0)
                    ra = spread(adj)
                    zb1 = knee(zsu + np.maximum(zb1 - zsu, 0.0) * ra + np.minimum(zb1 - zsu, 0.0), zsu, cap1)
                zu2 = np.where(t1f, zb1, zu2)
                cU_ = ceil[U]; cU_[t1f] = np.maximum(cU_[t1f], cap1[t1f]); ceil[U] = cU_
                for j, r_ in rows28.items():
                    idx = order_[st_[j]:st_[j] + ct_[j]]
                    ab_ = idx[zu2[idx] > tm[idx]]
                    r_.update(rel_err_mean_after=round(abs(float(zu2[idx].mean()) - float(tm[idx].mean())) / max(float(tm[idx].mean()), 1.0), 4),
                              e99_after=round(float(np.percentile((zu2[ab_] - tm[ab_]) / mg1[ab_], 99)), 3) if ab_.size else 0.0,
                              p99_after=round(float(np.percentile(zu2[idx], 99)), 1), within5_cap_after=round(float((zu2[idx] >= cap1[idx] - 5.0).mean()), 4))
                fjd_rep['peak_fit'] = dict(k=fjd_cfg['peakk'], groups=[rows28[j] for j in sorted(rows28)])
                print('v28 fjord peak fit:', [{k_: r_[k_] for k_ in ('group', 'px', 'e99_before', 'factor', 'p99_v27', 'p99_after', 'peak_p99', 'rel_err_mean_after')} for r_ in fjd_rep['peak_fit']['groups'][:10]], flush=True)
                del zb1, mg1, cap1, f1, fs1
            zz[U] = zu2
'''),
    # 8. the tile signature
    ("            s_ = s_ + rk_sig      # v25: a tile whose start or clock a non-default region-kind setting reaches re-rolls\n        return s_\n",
     "            s_ = s_ + rk_sig      # v25: a tile whose start or clock a non-default region-kind setting reaches re-rolls\n"
     "        if fjd_aff is not None and fjd_aff[y0_:y1_, x0_:x1_].any():\n"
     "            s_ = s_ + fjd_sig     # v28: a tile holding a fjord cell the detail changed re-rolls (the rest keep v27's signature)\n"
     "        return s_\n"),
    # 9. the final measures (before the report)
    ("    report = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()), tag=a.tag,\n",
     r'''    if fjd_rep is not None and fjd_rep.get('applied'):
        # v28: the fjord upland on the FINAL Stage D surface: the D27-style smooth share (5x5 relief < 10 m), the 5-cell relief
        # and the carve (start - model) over the type-1 domain cells and their interior (> 30 km from the water); the tiles
        mf28 = dom & (upl == 1)
        r5_28 = ndimage.maximum_filter(z, 5).astype(np.float64) - ndimage.minimum_filter(z, 5).astype(np.float64)
        cv28 = zs.astype(np.float64) - z_raw.astype(np.float64)
        fin28 = {}
        for nm_, s_ in (('fjord', mf28), ('interior_gt30km', mf28 & (fjd_dw > 30.0))):
            if s_.any():
                fin28[nm_] = dict(px=int(s_.sum()), smooth_share_lt_10m=round(float((r5_28[s_] < 10.0).mean()), 4),
                                  relief_5cell_m_p10_p50_p90=[round(float(np.percentile(r5_28[s_], q_)), 1) for q_ in (10, 50, 90)],
                                  carved_m_p50_p90=[round(float(np.percentile(cv28[s_], q_)), 1) for q_ in (50, 90)],
                                  mean_m=round(float(z[s_].astype(np.float64).mean()), 1))
        fjd_rep['final'] = fin28
        fjd_rep['tiles_v28'] = dict(tiles=len(tiles), rerolled=int(sum(1 for t_ in tiles if fjd_aff[t_['bbox'][0]:t_['bbox'][1], t_['bbox'][2]:t_['bbox'][3]].any())))
        print('v28 fjord detail (final):', fin28, fjd_rep['tiles_v28'], flush=True)
        del mf28, r5_28, cv28
    report = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()), tag=a.tag,
'''),
    # 10. the report key
    ("**({'island_peak_fit_v27': isl27_rep} if isl27_rep is not None else {}), gates=g,",
     "**({'island_peak_fit_v27': isl27_rep} if isl27_rep is not None else {}), **({'fjord_detail_v28': fjd_rep} if fjd_rep is not None else {}), gates=g,"),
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
    ap.add_argument("--src", default=str(SCRIPTS / "l3_mountain_lem_v27.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_mountain_lem_v28.py"))
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\n"), "unexpected head"
    assert "isl27_rep" in text and "fjd_cfg" not in text, "the source is not v27 (no isl27_rep, or already v28)"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_text, encoding="utf-8", newline="\n")
    print(f"wrote {out} from {src}")


if __name__ == "__main__":
    main()
