#!/usr/bin/env python3
"""
make_mountain_lem_v31.py -- driver v31 = v30 + ONE flag --small-cell-case [SET] (R105): THE SMALL-CELL CASE. Flag off = v30
bit-exact (every array and the report); flag on = the case ACTIVE only on a sheet whose mean cell step `step` (the driver's
step: the mean of the N-S and E-W mean steps) is under SC_STEP_KM = 1.0 km -- Kal Torith 0.73, Sironia 0.55, Maris 0.44
(active); Kal Ushar 1.24, Alturasia 1.49, Ela Tarem 1.76, Kethara 1.77, Karas Guran 1.78, LP 2.04, Arisca-Ulthwain 2.10
(inactive: every array bit-exact with v30, the report gains small_cell_case_v31 with the decision and the step).

Why (the author, R105: "correct the issues found with kal toriths lesser variety on the smaller cells for maris and sironia
... add a case in the driver that can add details to those smaller cells without overcarving the bigger ones like Karas
Guran"; audit F58, D30, D31; agent_G2, 2026-09-28): on Kal Torith's 0.56 x 0.90 km cells the transient model's free relief
reaches a p99 of 25-30 km over the base against envelopes of 4.0-4.5 km; the range rescale floored at 0.2 and the soft
ceiling clipped the overshoot (5.1% of the range cells within 5 m of the ceiling, the fine band 2-6 km at 0.32 of Earth);
the "hill and valley" region KT-1 (ruled peak margin p50 32.6 m) was scaled by v30's fallback to s = 0.0073.

The case (active only):
  PART 1 (D30) -- THE TEXTURE-PRESERVING ENVELOPE FIT, in the per-range rescale. A range component whose plain ratio
    q = (target - bl) / (p99 - bl) is < rtex (SC_R_TEX 0.40) splits its free growth g = max(z - bl, 0) into a broad part
    g_lo = the masked Gaussian low-pass at lo km (SC_LO_KM 12; sigma per axis on the sheet's mean steps: physical km) and
    the texture g_hi = g - g_lo, and is fitted as bl + r_lo g_lo + r_hi g_hi, r_hi = max(r_lo, rtex), r_lo by bisection so
    that the composite's p99 meets the envelope (target - bl); if even r_lo = 0 overshoots, the plain fit q without the
    0.2 floor. split = 'soft' (SC_SPLIT, default): where g_hi < 0 the extra deepening (r_hi - r_lo)(-g_hi) beyond the
    linear r_lo g is softened as a exp(-e / a), a = r_lo g (== the additive form to first order; never below the base:
    agent_G2's full-sheet emulation of the literal additive form ('add') on Kal Torith put 36% of component 32's cells
    below its base, min -3.2 km); split = 'pos': r_lo g + (r_hi - r_lo) max(g_hi, 0) -- only the relief above the local
    mean is kept at r_hi, the valleys and their along-channel descent scale with the broad part (fewer and shallower
    closed depressions than 'soft'); the negative part min(z - bl, 0) is v30's. The R91 margins of a case component take
    the same split about their own start with that component's (r_lo, r_hi) per cell, faded by v19's ps_wapp; the broad
    part of the components and their margins is ONE masked low-pass over their union (fitted apart, a component's edge and
    the margin beside it took different broad heights: a ~500 m seam on the W1 window). Components with q >= rtex, every
    component when the case is inactive, and the margins of non-case components (the whole margin block when no case
    component exists): v30's code literally.
  PART 2 (D31) -- THE HILL KINDS' PEAK MARGIN FLOOR, in v30's group fit. The type-2 groups of the bound regions whose kind
    (v25's --region-kinds table) is "hill and valley" or "rolling": upl_peak' = max(upl_peak, upl_mean + margin)
    (SC_MARGIN_M 150 m) in the group fit (v30's fallback margin / e99, the v10 knee cap, v21's capp and the ceiling lift);
    hill = 'keep' (SC_HILL_MODE, default): a group that takes v30's low-headroom fallback is fitted with the MODEL'S LOCAL
    RELIEF KEPT ON THE RULED MEAN FIELD: hp = (z_model - upl_mean) minus its masked Gaussian low-pass at hlo km over the group
    (SC_HILL_LO_KM 6: the model's broad departures from the ruled mean dropped), x = c + gain hp (SC_HILL_GAIN 1), z =
    upl_mean + x below the mean and the RATIONAL SOFT CAP z = upl_mean + M x / (M + x) above it, M = UPL_PEAK_K (upl_peak' -
    upl_mean) (slope 1 at the mean; never reaches the cap: no cell pinned), c by bisection so the group mean is met exactly;
    a guard lowers the gain if more than capshare (SC_CAP_SHARE 0.04) of the group's cells, or of its hill cells, lie
    within 5 m of the cap. agent_G2's full-sheet emulation of v30's KT-1 fit (exact: lambda 0.7047, e99 136.24, s 0.0073):
    e99 is set by the top 1% of the above-mean cells (margins ~5 m, excess ~2 km: region cells within ~3 km of the stamps and
    a high-target south-east lobe); the floor alone gives s 0.055 and a 5-cell relief p50 of 8 m on the plain cells, e99
    over the plain cells alone 9 m; the whole model relief kept with v30's lift and v10's knee pins 11% (a tanh from the
    mean 5.1%, hills 10%; a rational cap 0% but the lift then sits +270 m on the high-rise cells and -45 m on the low); the
    local relief: 0% pinned, residual vs upl_mean p50 +8..+17 m in every rise band, plain 5-cell relief 47 m (gain 1.5: 63 m).
    'floor' = the margin floor only (v30's symmetric scale on the widened margin); 'off' = no part 2. Every widened group
    is reported (ruled / widened margins). Part 2 runs behind ONE internal switch, sc_hill_on (its settings sc_hcfg, its
    report sc_hrep), which today only the small-cell case sets (R105); the flattening is the ruled band's, not the cell
    size's (Arisca-Ulthwain's UA-4 on 2.4 x 1.8 km cells: v30 s 0.0212), so a later version can set the switch alone.
  PART 3 (optional) -- FINER DETAIL through the model on the case's range, margin and bound region cells: kvar > 0 (SC_KVAR,
    default 0 = off) multiplies K by exp(kvar n), n nested at ksc km (32/16/8/4, weights 0.5^i, unit sd, clipped +-2.5;
    v28's window-exact km-isotropic lattice noise on the sheet's mean steps); acc > 0 (SC_ACC, default 0 = off) lowers the
    channel-initiation area to acc km2 (v28's (c)); the tiles holding such a cell gain "|sc31:<kvar, ksc, acc>" in their
    signature (the rest resume). kvar = acc = 0: the model is untouched (the case is post-model).
  --small-cell-case "rtex=0.4;lo=12;split=soft;margin=150;hill=keep;hlo=6;gain=1;capshare=0.04;kvar=0;ksc=32/16/8/4;acc=0" overrides; the
  threshold SC_STEP_KM is not overridable. Report small_cell_case_v31 (the decision, the step, the tiles' steps, part 1
  per component and margins, part 2 per group, part 3, the final measures).

    python make_mountain_lem_v31.py [--src scripts/l3_mountain_lem_v30.py] [--out scripts/l3_mountain_lem_v31.py] [--check]
(--check: rebuild the text and compare it with the existing --out; nothing is written; prints the sha256 of both.)
"""
import argparse
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "v31 (2026-09-28, agent_G2; R105, the small-cell sheets): --small-cell-case [SET] -- THE SMALL-CELL CASE, active only when\n"
            "the sheet's mean cell step < SC_STEP_KM (1.0 km: Kal Torith, Sironia, Maris; every other sheet == v30 bit-exact):\n"
            "(1, D30) a range component whose envelope ratio q < SC_R_TEX is fitted as a broad part (masked Gaussian low-pass at\n"
            "SC_LO_KM) scaled to fit the envelope and a texture kept at r_hi = max(r_lo, SC_R_TEX), the valleys' extra deepening\n"
            "softened above the base; its R91 margins likewise; (2, D31) the 'hill and valley' / 'rolling' regions' peak margin\n"
            "floored at SC_MARGIN_M and, on v30's fallback, the model's relief kept (a rational soft cap, the mean met, s <= 1 guarded by SC_CAP_SHARE);\n"
            "(3) optional erodibility variation SC_KVAR / channel-initiation area SC_ACC on the case's range / region cells. Report\n"
            "small_cell_case_v31. Flag off == v30 bit-exact.\n")

REPL = [
    # 1. the constants (before v25's kind table)
    ("# v25 (R104-3, ADQ-131 a): the transient uplands' dissection PER REGION KIND (--region-kinds): kind -> (q0 = the pre-raise\n",
     "# v31 (R105, --small-cell-case): THE SMALL-CELL CASE, active only on a sheet whose mean cell step `step` < SC_STEP_KM\n"
     "SC_STEP_KM = 1.0                           # the trigger (not overridable): KT 0.73, Sironia 0.55, Maris 0.44 on; Kal Ushar 1.24 .. AU 2.10 off\n"
     "SC_R_TEX = 0.40                            # part 1: q = (envelope - base) / (p99 free - base) < SC_R_TEX -> the split fit, r_hi = max(r_lo, SC_R_TEX)\n"
     "SC_LO_KM = 12.0                            # part 1: the broad part = a masked Gaussian low-pass, sigma SC_LO_KM per axis (physical km)\n"
     "SC_SPLIT = \"soft\"                          # part 1: 'soft' = the valleys' extra deepening softened above the base; 'add' = the literal additive split; 'pos' = only the relief above the local mean kept at r_hi\n"
     "SC_MARGIN_M = 150.0                        # part 2: the hill kinds' peak margin floor: upl_peak' = max(upl_peak, upl_mean + SC_MARGIN_M)\n"
     "SC_HILL_KINDS = (\"hill and valley\", \"rolling\")\n"
     "SC_HILL_MODE = \"keep\"                      # part 2: 'keep' = a fallback group keeps the model's local relief on upl_mean under a rational soft cap; 'floor'; 'off'\n"
     "SC_CAP_SHARE = 0.04                        # part 2 (keep): a guard -- the gain lowered until at most this share of the group (and of its hills) lies within 5 m of its cap\n"
     "SC_HILL_LO_KM = 6.0                        # part 2 (keep): the local relief kept = the model's departure from upl_mean above a masked low-pass at this km\n"
     "SC_HILL_GAIN = 1.0                         # part 2 (keep): the kept local relief x this (1 = the model's own)\n"
     "SC_KVAR = 0.0                              # part 3: K x exp(SC_KVAR n) on the case's range / margin / region cells (0 = off: the model untouched)\n"
     "SC_KSC = (32.0, 16.0, 8.0, 4.0)            # part 3: n nested at these km, weights 0.5^i, unit sd, clipped +-2.5 (v28's lattice noise)\n"
     "SC_ACC = 0.0                               # part 3: the channel-initiation area (km2) on the same cells, only lowered (0 = off)\n"
     "# v25 (R104-3, ADQ-131 a): the transient uplands' dissection PER REGION KIND (--region-kinds): kind -> (q0 = the pre-raise\n"),
    # 2. the set parser and the case's fits (before the v25 kind-set parser)
    ("def parse_region_kind_set(spec, table):\n",
     r'''def parse_small_cell_set(spec):
    """v31: --small-cell-case [SET]: 'rtex=0.4;lo=12;split=soft;margin=150;hill=keep;hlo=6;gain=1;capshare=0.04;kvar=0;ksc=32/16/8/4;acc=0' over SC_*."""
    cfg = dict(rtex=float(SC_R_TEX), lo=float(SC_LO_KM), split=SC_SPLIT, margin=float(SC_MARGIN_M), hill=SC_HILL_MODE,
               capshare=float(SC_CAP_SHARE), kvar=float(SC_KVAR), ksc=[float(s_) for s_ in SC_KSC], acc=float(SC_ACC),
               hlo=float(SC_HILL_LO_KM), gain=float(SC_HILL_GAIN))
    for item in [s_.strip() for s_ in (spec or "").split(";") if s_.strip()]:
        k_, eq_, v_ = item.partition("=")
        k_ = k_.strip(); v_ = v_.strip()
        try:
            if not eq_:
                raise ValueError("no '='")
            if k_ in ("rtex", "lo", "margin", "capshare", "kvar", "acc", "hlo", "gain"):
                cfg[k_] = float(v_)
            elif k_ == "ksc":
                cfg["ksc"] = [float(p_) for p_ in v_.split("/") if p_.strip()]
            elif k_ == "split":
                if v_ not in ("soft", "add", "pos"):
                    raise ValueError("split is soft, add or pos")
                cfg["split"] = v_
            elif k_ == "hill":
                if v_ not in ("keep", "floor", "off"):
                    raise ValueError("hill is keep, floor or off")
                cfg["hill"] = v_
            else:
                raise ValueError("unknown key")
        except (ValueError, IndexError) as e_:
            raise SystemExit(f"REFUSED v31: --small-cell-case item {item!r}: {e_} (keys rtex, lo, split, margin, hill, capshare, hlo, gain, kvar, ksc, acc)")
    if not (0.0 <= cfg["rtex"] <= 1.0) or cfg["lo"] <= 0.0 or cfg["margin"] < 0.0 or not (0.0 < cfg["capshare"] < 0.5):
        raise SystemExit(f"REFUSED v31: rtex in [0, 1], lo > 0 km, margin >= 0 m, capshare in (0, 0.5) (got {cfg})")
    if cfg["hlo"] <= 0.0 or not (0.0 <= cfg["gain"] <= 3.0):
        raise SystemExit(f"REFUSED v31: hlo > 0 km, gain in [0, 3] (got {cfg})")
    if not (0.0 <= cfg["kvar"] <= 2.0) or any(s_ <= 0.0 for s_ in cfg["ksc"]) or (cfg["kvar"] > 0 and not cfg["ksc"]) or cfg["acc"] < 0.0:
        raise SystemExit(f"REFUSED v31: kvar in [0, 2], ksc > 0 km, acc >= 0 km2 (got {cfg})")
    return cfg


def sc_lowpass(g, m, sig):
    """v31: the masked Gaussian low-pass of g over the cells m (filter(g m) / filter(m); mode constant, so a bbox == the full grid)."""
    den = ndimage.gaussian_filter(m.astype(np.float64), sig, mode="constant")
    num = ndimage.gaussian_filter(np.where(m, g, 0.0), sig, mode="constant")
    return np.where(m, num / np.maximum(den, 1e-12), 0.0)


def sc_split_apply(g, glo, ghi, rl, rh, split):
    """v31 part 1: the composite of the split fit (rl, rh scalars or per cell). 'add' = rl g_lo + rh g_hi; 'soft' = the same
    where g_hi >= 0, and where g_hi < 0 the linear a = rl g with the extra deepening e = (rh - rl)(-g_hi) softened as
    a exp(-e / a) (== the additive form to first order; >= 0: never below the base; == rl g exactly when rh == rl);
    'pos' = rl g + (rh - rl) max(g_hi, 0): the relief above the local mean kept at rh, everything below it -- the valleys
    and their along-channel descent -- scaled with the broad part (a uniform scale keeps the channels monotone: agent_G2's
    W1 window, closed depressions > 1 m on 2.0% of the range cells at lo 4 against 3.2% for 'soft' at lo 2, v30 1.3%)."""
    if split == "add":
        return rl * glo + rh * ghi
    if split == "pos":
        return rl * g + (rh - rl) * np.maximum(ghi, 0.0)
    a_ = rl * g
    e_ = (rh - rl) * np.maximum(-ghi, 0.0)
    return np.where(ghi >= 0.0, a_ + (rh - rl) * ghi, a_ * np.exp(-e_ / np.maximum(a_, 1e-6)))


def sc_tex_fit(zi, m, bl, target, q, sig, cfg, glo_m=None):
    """v31 part 1 (D30): the texture-preserving envelope fit of one range component, IN PLACE on zi[m] (zi = the bbox view of
    the surface, m = the component's cells); glo_m = the broad part on m (the union low-pass over the case components and
    their margins, so the component and its margins share one broad surface: no seam), else the component's own low-pass.
    Returns (r_lo, r_hi, report row)."""
    T = target - bl
    zv = zi[m].astype(np.float64)
    neg = np.minimum(zv - bl, 0.0)
    g = np.where(m, np.maximum(zi - bl, 0.0), 0.0)
    glo = sc_lowpass(g, m, sig)[m] if glo_m is None else np.asarray(glo_m, np.float64)
    gm = g[m]
    ghi = gm - glo
    rt = cfg["rtex"]; sp = cfg["split"]

    def p99c(rl):
        return float(np.percentile(sc_split_apply(gm, glo, ghi, rl, max(rl, rt), sp), 99))
    if p99c(0.0) > T:
        rl = rh = float(q); comp = rl * gm; mode = "plain_unfloored"     # even r_lo = 0 overshoots: the plain fit, no 0.2 floor
    else:
        lo_, hi_ = 0.0, 5.0
        for _ in range(48):
            mid = 0.5 * (lo_ + hi_)
            if p99c(mid) > T:
                hi_ = mid
            else:
                lo_ = mid
        rl = lo_; rh = max(rl, rt); mode = "split"
        comp = sc_split_apply(gm, glo, ghi, rl, rh, sp)
    zi[m] = bl + comp + neg
    row = dict(q=round(float(q), 4), mode=mode, r_lo=round(rl, 5), r_hi=round(rh, 5), envelope_above_base_m=round(T, 1),
               composite_p99_over_envelope=round(float(np.percentile(comp, 99)) / max(T, 1e-6), 4),
               g_hi_p99_m=round(float(np.percentile(ghi, 99)), 1), g_lo_p99_m=round(float(np.percentile(glo, 99)), 1),
               near_base_50m_share=round(float((comp + neg < 50.0).mean()), 4))
    return rl, rh, row


def sc_keep_fit(zu_, zsu_, tm_, tpw_, K, share, gain, hill_, yy_, xx_, sig):
    """v31 part 2 (D31, hill = keep): a fallback hill-kind group fitted with the MODEL'S LOCAL RELIEF KEPT on the ruled mean
    field: d = zu - tm; hp = d - the masked Gaussian low-pass of d over the group (sigma sig px per axis: the local relief,
    the model's broad departures from the ruled mean dropped); x = c + gain hp; z = tm + x below the mean and the RATIONAL
    soft cap z = tm + M x / (M + x) above it, M = K (tp' - tm) (the cap v21 uses; slope 1 at the mean, never reaching the
    cap: no pinned cell); c by bisection so the group mean == the mean of tm; gain as set, or (a guard) the largest gain with
    at most `share` of the cells -- and of the hill cells hill_ -- within 5 m of the cap. yy_, xx_: the cells' grid rows /
    columns (the low-pass). Returns (z, info)."""
    M_ = np.maximum(K * (tpw_ - tm_), 1e-3)
    cap_ = tm_ + M_
    tgt_ = float(tm_.mean())
    a0_, b0_ = int(yy_.min()), int(xx_.min())
    mk_ = np.zeros((int(yy_.max()) + 1 - a0_, int(xx_.max()) + 1 - b0_), bool); mk_[yy_ - a0_, xx_ - b0_] = True
    dg_ = np.zeros(mk_.shape); dg_[yy_ - a0_, xx_ - b0_] = zu_ - tm_
    dlo_ = sc_lowpass(dg_, mk_, sig)[yy_ - a0_, xx_ - b0_]
    del mk_, dg_
    hp_ = (zu_ - tm_) - dlo_

    def fit_(g_, c_):
        x_ = c_ + g_ * hp_
        xp_ = np.maximum(x_, 0.0)
        return tm_ + np.where(x_ > 0.0, M_ * xp_ / (M_ + xp_), x_)

    def c_for(g_):
        lo_, hi_ = -1000.0, 1000.0; n_ = 0
        while float(fit_(g_, lo_).mean()) > tgt_ and n_ < 30:
            lo_ *= 2.0; n_ += 1
        while float(fit_(g_, hi_).mean()) < tgt_ and n_ < 60:
            hi_ *= 2.0; n_ += 1
        for _ in range(60):
            mid = 0.5 * (lo_ + hi_)
            if float(fit_(g_, mid).mean()) < tgt_:
                lo_ = mid
            else:
                hi_ = mid
        return 0.5 * (lo_ + hi_)

    def share_(g_):
        c_ = c_for(g_)
        z_ = fit_(g_, c_)
        at_ = z_ >= cap_ - 5.0
        return max(float(at_.mean()), float(at_[hill_].mean()) if hill_.any() else 0.0), z_, c_
    sh_, z_, c_ = share_(gain)
    g_ = float(gain); sh1_ = sh_
    if sh_ > share:
        lo_, hi_ = 0.0, float(gain)
        best_ = None
        for _ in range(22):
            mid = 0.5 * (lo_ + hi_)
            r_ = share_(mid)
            if r_[0] > share:
                hi_ = mid
            else:
                lo_ = mid; best_ = (mid, r_)
        if best_ is None:
            best_ = (0.0, share_(0.0))
        g_, (sh_, z_, c_) = best_
    at_ = z_ >= cap_ - 5.0
    rise_ = tm_ - zsu_; res_ = z_ - tm_
    bins_ = {}
    for lo_, hi_ in ((-1e9, 5.0), (5.0, 20.0), (20.0, 50.0), (50.0, 150.0), (150.0, 1e9)):
        k_ = (rise_ >= lo_) & (rise_ < hi_)
        if k_.any():
            bins_[f"{lo_:g}..{hi_:g}"] = dict(px=int(k_.sum()), resid_m_p10_p50_p90=[round(float(np.percentile(res_[k_], q_)), 1) for q_ in (10, 50, 90)])
    return z_, dict(gain=round(g_, 5), gain_set=float(gain), c_m=round(float(c_), 2), cap_share_max_all_hills=round(sh_, 4), cap_share_at_gain_set=round(sh1_, 4),
                    within5_cap_all=round(float(at_.mean()), 4), within5_cap_hills=round(float(at_[hill_].mean()), 4) if hill_.any() else None,
                    soft_cap="rational: tm + M x / (M + x), M = K (tp' - tm)",
                    local_relief_m_p10_p50_p90=[round(float(np.percentile(hp_, q_)), 1) for q_ in (10, 50, 90)],
                    broad_departure_dropped_m_p10_p50_p90=[round(float(np.percentile(dlo_, q_)), 1) for q_ in (10, 50, 90)],
                    residual_vs_upl_mean_by_rise=bins_)


def parse_region_kind_set(spec, table):
'''),
    # 3. the flag (the last argument before the parse)
    ("    a = ap.parse_args()\n",
     "    ap.add_argument(\"--small-cell-case\", nargs=\"?\", const=\"\", default=None, help=\"v31 (R105): the small-cell case, active only when the sheet's mean cell step < SC_STEP_KM (1 km): (1) the texture-preserving envelope fit of the range components with q < rtex, (2) the hill kinds' peak margin floor (keep: the model's relief kept on v30's fallback), (3) optional erodibility variation / channel-initiation area; optional SET 'rtex=0.4;lo=12;split=soft;margin=150;hill=keep;hlo=6;gain=1;capshare=0.04;kvar=0;ksc=32/16/8/4;acc=0' (off = v30)\")\n"
     "    a = ap.parse_args()\n"),
    # 4. refuse a bad set before any work
    ("    fjd_cfg = parse_fjord_detail_set(a.fjord_detail_set) if a.fjord_detail else None     # v28: refuse a bad set before any work\n",
     "    fjd_cfg = parse_fjord_detail_set(a.fjord_detail_set) if a.fjord_detail else None     # v28: refuse a bad set before any work\n"
     "    sc_cfg = parse_small_cell_set(a.small_cell_case) if a.small_cell_case is not None else None     # v31: refuse a bad set before any work\n"),
    # 5. the decision (the sheet's mean cell step)
    ("    step = float(np.mean(nt.mean_step_km()))\n",
     "    step = float(np.mean(nt.mean_step_km()))\n"
     "    sc_on = False; sc_rep = None; sc_dyx = None; sc_sig_px = None     # v31 (R105, --small-cell-case)\n"
     "    if sc_cfg is not None:\n"
     "        sc_dyx = tuple(float(v_) for v_ in nt.mean_step_km())\n"
     "        sc_on = bool(step < SC_STEP_KM)\n"
     "        sc_sig_px = (sc_cfg['lo'] / sc_dyx[0], sc_cfg['lo'] / sc_dyx[1])\n"
     "        sc_rep = dict(enabled=True, active=sc_on, step_km=round(step, 4), step_yx_km=[round(v_, 4) for v_ in sc_dyx], threshold_km=SC_STEP_KM,\n"
     "                      rule='active iff the sheet mean cell step (the driver step: the mean of the N-S and E-W mean steps) < SC_STEP_KM', set=sc_cfg,\n"
     "                      lowpass_sigma_px_yx=[round(v_, 3) for v_ in sc_sig_px], hill_kinds=list(SC_HILL_KINDS))\n"
     "        print('v31 small-cell case:', {k_: v_ for k_, v_ in sc_rep.items() if k_ != 'rule'}, flush=True)\n"
     "    # v31 part 2 (D31): THE HILL-KIND HEADROOM FLOOR is ONE internal switch with its own settings; today only the small-cell\n"
     "    # case sets it (R105), but it does not depend on the cell size (Arisca-Ulthwain's UA-4, 2.4 x 1.8 km cells, was flattened\n"
     "    # by v30 the same way: s 0.0212), so a later switch can set sc_hill_on alone (sc_hcfg then from the SC_* constants)\n"
     "    sc_hill_on = bool(sc_on and sc_cfg['hill'] != 'off')\n"
     "    sc_hcfg = None; sc_hrep = None\n"
     "    if sc_hill_on:\n"
     "        _hs = sc_cfg if sc_cfg is not None else dict(margin=SC_MARGIN_M, hill=SC_HILL_MODE, capshare=SC_CAP_SHARE, hlo=SC_HILL_LO_KM, gain=SC_HILL_GAIN)\n"
     "        sc_hcfg = dict(margin=float(_hs['margin']), hill=_hs['hill'], capshare=float(_hs['capshare']), hlo=float(_hs['hlo']), gain=float(_hs['gain']),\n"
     "                       kinds=list(SC_HILL_KINDS), dyx=tuple(float(v_) for v_ in nt.mean_step_km()))\n"),
    # 6. part 3: the erodibility variation (before the tiles are built)
    ("    lab, tog, tiles = make_tiles(dom, H, W)\n",
     r'''    sc_aff = None; sc_sig = ''     # v31 part 3 (--small-cell-case kvar / acc > 0): the changed cells, the tile signature suffix
    if sc_on and (sc_cfg['kvar'] > 0 or sc_cfg['acc'] > 0):
        # ---- v31 PART 3: FINER DETAIL on the small cells through the landscape model, on the case's range and margin cells
        # (outside the uplands) and the bound regions' type-2 cells: (kvar) K x exp(kvar n), n nested at ksc km (v28's
        # km-isotropic cubic B-spline lattice on the sheet's mean steps: a window sees the full sheet's values); (acc) the
        # channel-initiation area lowered to acc km2 (v28's (c); only lowers). The dissected family's cells already carry
        # family roughness v2's variation (excluded from kvar) and the pass frame keeps its own. Tiles holding such a cell re-roll.
        m3 = dom & np.isin(cls, (4, 11))
        if upl is not None:
            m3 = (m3 & (upl == 0)) | (dom & (upl == 2) & (ugrp >= REGION_G0_V21))
        if ps_rel is not None:
            m3 = m3 & ~ps_rel & ~ps_crest & ~ps_spur
        fr3_ = [int(c_) for c_, v_ in FAM_ROUGH2.items() if len(v_) > 2 and v_[2] > 0] if (a.family_rough and a.family_rough_v == 2) else []
        if m3.any():
            p3_ = dict(kvar=sc_cfg['kvar'], ksc=sc_cfg['ksc'], acc=sc_cfg['acc'], px=int(m3.sum()))
            if sc_cfg['kvar'] > 0:
                mk3 = m3 & ~np.isin(fam, fr3_) if fr3_ else m3
                nk3 = np.zeros((H, W), np.float64); wk3 = 0.0
                for i_k, sc_k in enumerate(sc_cfg['ksc']):
                    nk3 += (0.5 ** i_k) * fjd_noise(slug, 'sc31_k', sc_k, Hf, Wf, y0w, x0w, mk3, sc_dyx[0], sc_dyx[1])
                    wk3 += 0.25 ** i_k
                nk3 = np.clip(nk3 / np.sqrt(wk3), -2.5, 2.5)
                km3 = np.where(mk3, np.exp(sc_cfg['kvar'] * nk3), 1.0)
                km = (np.asarray(km, np.float32) * km3).astype(np.float32)
                p3_.update(kvar_px=int(mk3.sum()), excluded_families=fr3_,
                           k_mult_p10_p50_p90=[round(float(np.percentile(km3[mk3], q_)), 3) for q_ in (10, 50, 90)] if mk3.any() else None,
                           noise='fjd_noise (v28 lattice), seed (FJD_SEED, lem_v28, slug, sc31_k, scale m)')
                del nk3, km3, mk3
            if sc_cfg['acc'] > 0:
                accf = np.array(accf, np.float32)
                p3_['acc_before_km2_p10_p50_p90'] = [round(float(np.percentile(accf[m3], q_)), 3) for q_ in (10, 50, 90)]
                accf[m3] = np.minimum(accf[m3], np.float32(sc_cfg['acc']))
            sc_aff = m3.copy()
            sc_sig = '|sc31:' + json.dumps(dict(kvar=sc_cfg['kvar'], ksc=sc_cfg['ksc'], acc=sc_cfg['acc']), sort_keys=True)
            p3_['signature'] = sc_sig
            sc_rep['kvar_v31'] = p3_
            print('v31 part 3 (finer detail):', {k_: v_ for k_, v_ in p3_.items() if k_ not in ('signature', 'noise')}, flush=True)
        del m3
    lab, tog, tiles = make_tiles(dom, H, W)
'''),
    # 7. the tile signature
    ("            s_ = s_ + fjd_sig     # v28/v29: a tile holding a fjord cell (or a plateau stamp on its clock) the detail changed re-rolls (the rest keep v27's signature)\n        return s_\n",
     "            s_ = s_ + fjd_sig     # v28/v29: a tile holding a fjord cell (or a plateau stamp on its clock) the detail changed re-rolls (the rest keep v27's signature)\n"
     "        if sc_aff is not None and sc_aff[y0_:y1_, x0_:x1_].any():\n"
     "            s_ = s_ + sc_sig      # v31 part 3: a tile holding a cell whose erodibility the case varied re-rolls (the rest resume)\n"
     "        return s_\n"),
    # 8. part 1: the per-component state
    ("    r_of = np.ones(n_r + 1)\n",
     r'''    r_of = np.ones(n_r + 1)
    sc_rlo = np.full(n_r + 1, np.nan); sc_rhi = np.full(n_r + 1, np.nan); sc_comp_rows = []     # v31 part 1: the case components' (r_lo, r_hi)
    sc_pre31 = {}; sc_glo31 = None
    if sc_on and n_r:
        # ---- v31 PART 1 pre-pass: the case components (the loop's own test, q < rtex) and ONE broad surface for them and their
        # R91 margins -- the masked low-pass of the growth (components about their base, margins about their own start) over
        # their union, so a component and its margins share the broad part across their contact (fitted apart, the
        # component's edge and the margin beside it took different broad heights: a seam of ~500 m p50 on the W1 window)
        for i, slr in enumerate(ndimage.find_objects(lab_r), 1):
            if slr is None:
                continue
            m = (lab_r[slr] == i) & ~prot[slr] & dom[slr]
            if m.sum() < 50:
                continue
            cap_i = ceil[slr][m]; fin = np.isfinite(cap_i)
            if not fin.any():
                continue
            target = float(np.median(cap_i[fin])); bl = float(zs[slr][m].min()); ach = float(np.percentile(zz[slr][m], 99))
            if (ach - bl) < 0.10 * (target - bl):
                continue
            if (target - bl) / max(ach - bl, 1.0) < sc_cfg['rtex']:
                sc_pre31[i] = (bl, slr)
        if sc_pre31:
            Gf31 = np.zeros((H, W)); Mf31 = np.zeros((H, W), bool)
            for i, (bl, slr) in sc_pre31.items():
                m = (lab_r[slr] == i) & ~prot[slr] & dom[slr]
                gv_ = Gf31[slr]; gv_[m] = np.maximum(zz[slr][m] - bl, 0.0)
                mv_ = Mf31[slr]; mv_[m] = True
            mg31 = dom & (cls == 11) & ((upl == 0) if upl is not None else True)     # v30's margin set (below)
            if ps_rel is not None:
                mg31 = mg31 & ~ps_rel & ~ps_crest
            if mg31.any():
                _, (iy31, ix31) = ndimage.distance_transform_edt(lab_r == 0, return_indices=True)
                cm_ = mg31 & np.isin(lab_r[iy31, ix31], sorted(sc_pre31))
                Gf31[cm_] = np.maximum(zz[cm_] - zs[cm_].astype(np.float64), 0.0); Mf31[cm_] = True
                del iy31, ix31, cm_
            ys31, xs31 = np.nonzero(Mf31)
            a031, a131, b031, b131 = int(ys31.min()), int(ys31.max()) + 1, int(xs31.min()), int(xs31.max()) + 1
            sc_glo31 = (a031, b031, sc_lowpass(Gf31[a031:a131, b031:b131], Mf31[a031:a131, b031:b131], sc_sig_px))
            del Gf31, Mf31, mg31, ys31, xs31
'''),
    # 9. part 1: the split fit of a case component (the rest: v30's line)
    ("        r = float(np.clip((target - bl) / max(ach - bl, 1.0), 0.2, 5.0))\n"
     "        zi[m] = bl + np.maximum(zi[m] - bl, 0.0) * r + np.minimum(zi[m] - bl, 0.0)\n",
     "        r = float(np.clip((target - bl) / max(ach - bl, 1.0), 0.2, 5.0))\n"
     "        q31 = (target - bl) / max(ach - bl, 1.0)\n"
     "        if sc_on and q31 < sc_cfg['rtex']:\n"
     "            # ---- v31 PART 1 (D30): THE TEXTURE-PRESERVING ENVELOPE FIT (the broad part scaled to the envelope, the texture kept)\n"
     "            assert i in sc_pre31, f'v31: component {i} is a case component but not in the pre-pass'\n"
     "            glo31_ = sc_glo31[2][slr[0].start - sc_glo31[0]:slr[0].stop - sc_glo31[0], slr[1].start - sc_glo31[1]:slr[1].stop - sc_glo31[1]][m]\n"
     "            rl31, rh31, row31 = sc_tex_fit(zi, m, bl, target, q31, sc_sig_px, sc_cfg, glo_m=glo31_)\n"
     "            sc_rlo[i] = rl31; sc_rhi[i] = rh31\n"
     "            sc_comp_rows.append(dict(comp=i, px=int(m.sum()), base=round(bl), p99_free=round(ach), envelope=round(target), v30_scale=round(r, 3), **row31))\n"
     "        else:\n"
     "            zi[m] = bl + np.maximum(zi[m] - bl, 0.0) * r + np.minimum(zi[m] - bl, 0.0)\n"),
    # 10. part 1: the margins -- the nearest component
    ("        rn = r_of[lab_r[iy[marg], ix[marg]]]\n",
     "        rn = r_of[lab_r[iy[marg], ix[marg]]]\n"
     "        nc31 = lab_r[iy[marg], ix[marg]] if (sc_on and bool(np.isfinite(sc_rlo).any())) else None     # v31: the nearest range component\n"),
    # 11. part 1: the margins of the case components (after v30's rescale of every margin)
    ("        zz[marg] = zs[marg] + np.maximum(zz[marg] - zs[marg], 0.0) * rn + np.minimum(zz[marg] - zs[marg], 0.0)\n",
     r'''        zm31 = zz[marg].copy() if nc31 is not None else None     # v31: the margins' grown surface before the rescale
        zz[marg] = zs[marg] + np.maximum(zz[marg] - zs[marg], 0.0) * rn + np.minimum(zz[marg] - zs[marg], 0.0)
        if nc31 is not None:
            # ---- v31 PART 1: the R91 margins of a CASE component take its split (r_lo, r_hi per cell) about their own start, the
            # broad part from the pre-pass's union low-pass (shared with the component), both parts faded toward a pass (v19's
            # ps_wapp); the rest: v30's
            cmv31 = np.isfinite(sc_rlo[nc31])
            if cmv31.any():
                ym31, xm31 = np.nonzero(marg)
                yc31, xc31 = ym31[cmv31], xm31[cmv31]
                zsv31 = zs[marg][cmv31].astype(np.float64); zpv31 = zm31[cmv31]
                gv31 = np.maximum(zpv31 - zsv31, 0.0); nv31 = np.minimum(zpv31 - zsv31, 0.0)
                glo31 = sc_glo31[2][yc31 - sc_glo31[0], xc31 - sc_glo31[1]]
                rl31_ = sc_rlo[nc31[cmv31]]; rh31_ = sc_rhi[nc31[cmv31]]
                cp31 = sc_split_apply(gv31, glo31, gv31 - glo31, rl31_, rh31_, sc_cfg['split'])
                w31 = ps_wapp[marg][cmv31] if ps_wapp is not None else 1.0
                zmv31 = zz[marg]; zmv31[cmv31] = zsv31 + w31 * cp31 + nv31; zz[marg] = zmv31
                sc_rep['part1_margins'] = dict(px=int(cmv31.sum()), components=int(np.unique(nc31[cmv31]).size),
                                               r_lo_p10_p50_p90=[round(float(np.percentile(rl31_, q_)), 4) for q_ in (10, 50, 90)],
                                               r_hi_p50=round(float(np.median(rh31_)), 4),
                                               growth_kept_m_p50_p90=[round(float(np.percentile(w31 * cp31, q_)), 1) for q_ in (50, 90)],
                                               faded_px=int((np.asarray(w31) < 0.999).sum()) if ps_wapp is not None else 0)
                del ym31, xm31, yc31, xc31, zsv31, zpv31, gv31, nv31, glo31, rl31_, rh31_, cp31, w31, zmv31
            del cmv31
        del zm31
'''),
    # 12. part 2: the hill kinds' peak margin floor (after the FJ_E_COMP line)
    ("                tm = np.where(tyu == 1, np.minimum(tm * FJ_E_COMP, 0.97 * tp), tm)\n",
     "                tm = np.where(tyu == 1, np.minimum(tm * FJ_E_COMP, 0.97 * tp), tm)\n"
     "            sc_hm31 = None; sc_tpr31 = None; sc_hg31 = {}     # v31 part 2 (D31): the hill kinds' peak margin floor (switch: sc_hill_on)\n"
     "            if sc_hill_on:\n"
     "                sc_hg31 = {int(r_['group']): r_ for r_ in ((rk_rep or {}).get('regions') or []) if r_.get('kind') in sc_hcfg['kinds']}\n"
     "                if sc_hg31:\n"
     "                    sc_hm31 = (tyu == 2) & np.isin(gid, sorted(sc_hg31))\n"
     "                    if sc_hm31.any():\n"
     "                        sc_tpr31 = tp.copy()\n"
     "                        tp = np.where(sc_hm31, np.maximum(tp, tm + sc_hcfg['margin']), tp)     # upl_peak' (the hill-kind cells only)\n"
     "                    else:\n"
     "                        sc_hm31 = None\n"
     "                sc_hrep = dict(switch='sc_hill_on (set by the small-cell case)', mode=sc_hcfg['hill'], margin_floor_m=sc_hcfg['margin'], kinds=sc_hcfg['kinds'],\n"
     "                               cap_k=UPL_PEAK_K, hlo_km=sc_hcfg['hlo'], gain=sc_hcfg['gain'], capshare=sc_hcfg['capshare'],\n"
     "                               hill_groups=sorted(sc_hg31), px=int(sc_hm31.sum()) if sc_hm31 is not None else 0, groups=[],\n"
     "                               note=None if rk_rep is not None else 'no --region-kinds: the kinds are unknown, part 2 inactive')\n"
     "                if sc_rep is not None:\n"
     "                    sc_rep['part2'] = sc_hrep\n"),
    # 13. part 2: the kept-relief fit of the fallback hill groups (after v30's per-group rows, before the clip of r_g)
    ("            r_g = np.clip(r_g, 0.02, 20.0)\n",
     r'''            sc_keep31 = None; sc_zk31 = None; sc_rows31 = {}
            if sc_hm31 is not None:
                # ---- v31 PART 2 (D31): every hill-kind group is fitted on the widened margin (upl_peak' above); with hill = keep a
                # group that takes v30's symmetric fallback is refitted with the model's relief KEPT (sc_keep_fit) -- its values
                # replace v30's (and the knees applied to v30's fallback surface) just before the fit's report rows
                clsU31 = cls[U]; yU31, xU31 = np.nonzero(U)
                for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                    idx = order_[s0:s0 + c0_]
                    if not sc_hm31[idx[0]]:
                        continue
                    mr_ = sc_tpr31[idx] - tm[idx]; mw_ = tp[idx] - tm[idx]
                    row_ = dict(group=int(gs_[j]), region=sc_hg31[int(gs_[j])].get('region'), kind=sc_hg31[int(gs_[j])].get('kind'), px=int(c0_),
                                fallback_v30=bool(fb_g[j]), r_g=round(float(rg_raw30[j]), 3),
                                margin_ruled_m_p10_p50_p90=[round(float(np.percentile(mr_, q_)), 1) for q_ in (10, 50, 90)],
                                margin_widened_m_p10_p50_p90=[round(float(np.percentile(mw_, q_)), 1) for q_ in (10, 50, 90)],
                                widened_share=round(float((mw_ > mr_ + 1e-9).mean()), 4))
                    if fb_g[j] and fbs30[j] and sc_hcfg['hill'] == 'keep':
                        zk_, inf_ = sc_keep_fit(zu[idx], zsu[idx], tm[idx], tp[idx], UPL_PEAK_K, sc_hcfg['capshare'], sc_hcfg['gain'], clsU31[idx] == 6,
                                                yU31[idx], xU31[idx], (sc_hcfg['hlo'] / sc_hcfg['dyx'][0], sc_hcfg['hlo'] / sc_hcfg['dyx'][1]))
                        if sc_keep31 is None:
                            sc_keep31 = np.zeros(gid.size, bool); sc_zk31 = np.zeros(gid.size)
                        sc_keep31[idx] = True; sc_zk31[idx] = zk_
                        row_.update(fit=f"keep: the model's local relief (its departure from the ruled mean above a {sc_hcfg['hlo']:g} km low-pass) x gain on upl_mean, under the rational soft cap toward tm + UPL_PEAK_K (tp' - tm), the mean met by a constant", **inf_)
                        del zk_
                    elif fb_g[j]:
                        row_.update(fit="floor: v30's symmetric fallback on the widened margin")
                    else:
                        row_.update(fit="floor: v10 / v21 on the widened margin")
                    sc_rows31[j] = row_
                print('v31 part 2 (hill kinds):', [{k_: r_.get(k_) for k_ in ('group', 'region', 'px', 'fallback_v30', 'margin_ruled_m_p10_p50_p90', 'gain', 'c_m', 'within5_cap_all', 'within5_cap_hills')}
                                                   for r_ in sc_rows31.values()], flush=True)
            r_g = np.clip(r_g, 0.02, 20.0)
'''),
    # 14. part 2: the kept-relief values replace v30's on those groups; the case cells' ceiling; the group rows
    ("            if fit30_rep is not None and fb30 is not None:\n                cfin30 = ceil[U]\n",
     r'''            if sc_hm31 is not None:
                if sc_keep31 is not None:
                    zu2 = np.where(sc_keep31, sc_zk31, zu2)     # v31 part 2: the kept-relief fit (it carries its own soft cap)
                cap31 = tm + UPL_PEAK_K * (tp - tm) if a.upland_peak_fit else tp.copy()
                if sc_keep31 is not None:
                    cap31 = np.where(sc_keep31, tm + UPL_PEAK_K * (tp - tm), cap31)
                cU_ = ceil[U]; cU_[sc_hm31] = np.maximum(cU_[sc_hm31], cap31[sc_hm31]); ceil[U] = cU_     # the ceiling lifted to the case cap
                for j, row_ in sc_rows31.items():
                    idx = order_[st_[j]:st_[j] + ct_[j]]
                    mw_ = np.maximum(tp[idx] - tm[idx], 1e-3); ab_ = zu2[idx] > tm[idx]
                    row_.update(rel_err_mean=round(abs(float(zu2[idx].mean()) - float(tm[idx].mean())) / max(float(tm[idx].mean()), 1.0), 5),
                                e99_widened=round(float(np.percentile(((zu2[idx] - tm[idx]) / mw_)[ab_], 99)), 3) if ab_.any() else None,
                                within5_case_cap=round(float((zu2[idx] >= cap31[idx] - 5.0).mean()), 4),
                                within5_ceiling=round(float((zu2[idx] >= cU_[idx] - 5.0).mean()), 4),
                                above_ruled_peak_share=round(float((zu2[idx] > sc_tpr31[idx] + 0.01).mean()), 4))
                sc_hrep['groups'] = [sc_rows31[j] for j in sorted(sc_rows31)]
                print('v31 part 2 fit:', [{k_: r_.get(k_) for k_ in ('group', 'fit', 'rel_err_mean', 'e99_widened', 'within5_case_cap', 'within5_ceiling')}
                                          for r_ in sc_hrep['groups']], flush=True)
                del cap31
            if fit30_rep is not None and fb30 is not None:
                cfin30 = ceil[U]
'''),
    # 15. the final measures (before v28's)
    ("    if fjd_rep is not None and fjd_rep.get('applied'):\n        # v28: the fjord upland on the FINAL Stage D surface",
     r'''    if sc_rep is not None:
        # v31: the case on the FINAL Stage D surface (read-only): the tiles' own cell steps (evidence of the trigger), part 1 per
        # component (the share within 5 m of the ceiling, the hypsometry (mean - base) / (envelope - base), the share within
        # 50 m of the base, the bands), part 2 per hill group (the 5-cell and ~9 km relief over its plain and hill cells, the
        # smooth share), part 3's tiles
        ts31 = []
        for t_ in tiles:
            yc_, xc_ = (t_['bbox'][0] + t_['bbox'][1]) / 2.0 + y0w, (t_['bbox'][2] + t_['bbox'][3]) / 2.0 + x0w
            lat_ = float(np.asarray(nt.latlon(yc_, xc_)[0]))
            ts31.append(float(np.mean([float(v_) for v_ in nt.step_km(lat_)])))
        sc_rep['tile_steps_km'] = dict(tiles=len(ts31), min=round(min(ts31), 4) if ts31 else None, p50=round(float(np.median(ts31)), 4) if ts31 else None,
                                       max=round(max(ts31), 4) if ts31 else None, below_threshold=int(sum(1 for v_ in ts31 if v_ < SC_STEP_KM)),
                                       note='evidence only: the decision is the sheet step')
        if sc_on:
            sc_rep['part1'] = dict(rtex=sc_cfg['rtex'], lo_km=sc_cfg['lo'], split=sc_cfg['split'], components=len(sc_comp_rows),
                                   px=int(sum(r_['px'] for r_ in sc_comp_rows)), v30_floored=int(sum(1 for r_ in sc_comp_rows if r_['v30_scale'] <= 0.2)),
                                   plain_unfloored=int(sum(1 for r_ in sc_comp_rows if r_['mode'] == 'plain_unfloored')), rows=sc_comp_rows,
                                   margins=sc_rep.pop('part1_margins', None))
            fin31 = {}
            objs31 = ndimage.find_objects(lab_r)
            pad31 = int(np.ceil(max(b_[1] for b_ in BANDS) / step)) + 4     # >= the band filters' reach: the bbox bands == the full grid's
            for r_ in sc_comp_rows:
                sl_ = objs31[r_['comp'] - 1]
                m_ = (lab_r[sl_] == r_['comp']) & ~prot[sl_] & dom[sl_]
                zc_ = z[sl_][m_].astype(np.float64); fc_ = np.isfinite(ceil[sl_][m_])
                e_ = dict(at_ceiling=round(float((zc_[fc_] >= ceil[sl_][m_][fc_] - 5.0).mean()), 4) if fc_.any() else None,
                          hyps=round((float(zc_.mean()) - r_['base']) / max(r_['envelope'] - r_['base'], 1.0), 3),
                          near_base_50m=round(float((zc_ < r_['base'] + 50.0).mean()), 4), mean_m=round(float(zc_.mean()), 1))
                if r_['px'] >= 2000:
                    y0b_, y1b_ = max(0, sl_[0].start - pad31), min(H, sl_[0].stop + pad31)
                    x0b_, x1b_ = max(0, sl_[1].start - pad31), min(W, sl_[1].stop + pad31)
                    mb_ = np.zeros((y1b_ - y0b_, x1b_ - x0b_), bool)
                    mb_[sl_[0].start - y0b_:sl_[0].stop - y0b_, sl_[1].start - x0b_:sl_[1].stop - x0b_] = m_
                    b_ = F5.band_rms(z[y0b_:y1b_, x0b_:x1b_], step, BANDS, mb_)
                    e_['bands_m'] = {k_: round(v_, 1) for k_, v_ in b_.items()}
                fin31[r_['comp']] = e_
            sc_rep['part1']['final'] = fin31
            ac_ = [(r_['px'], fin31[r_['comp']]['at_ceiling']) for r_ in sc_comp_rows if fin31[r_['comp']]['at_ceiling'] is not None]
            sc_rep['part1']['at_ceiling_px_weighted'] = round(sum(p_ * s_ for p_, s_ in ac_) / max(sum(p_ for p_, _ in ac_), 1), 4) if ac_ else None
            print('v31 part 1:', {k_: v_ for k_, v_ in sc_rep['part1'].items() if k_ not in ('rows', 'final', 'margins')}, flush=True)
            if sc_aff is not None:
                sc_rep['kvar_v31']['tiles'] = dict(tiles=len(tiles), rerolled=int(sum(1 for t_ in tiles if sc_aff[t_['bbox'][0]:t_['bbox'][1], t_['bbox'][2]:t_['bbox'][3]].any())))
    if sc_hrep is not None and sc_hrep.get('groups'):
        # v31 part 2 on the FINAL surface (read-only): per hill-kind group the 5-cell and ~9 km relief over its plain and hill
        # cells and their smooth share (5-cell relief < 10 m)
        r5_31 = ndimage.maximum_filter(z, 5).astype(np.float64) - ndimage.minimum_filter(z, 5).astype(np.float64)
        n9_ = max(5, int(round(9.0 / step)) | 1)
        r9_31 = ndimage.maximum_filter(z, n9_).astype(np.float64) - ndimage.minimum_filter(z, n9_).astype(np.float64)
        for row_ in sc_hrep['groups']:
            sel_ = dom & (upl == 2) & (ugrp == row_['group'])
            fr_ = {}
            for nm_, s_ in (('plain', sel_ & ~np.isin(cls, (4, 5, 6, 11))), ('hills', sel_ & (cls == 6))):
                if s_.any():
                    fr_[nm_] = dict(px=int(s_.sum()), relief_5cell_m_p10_p50_p90=[round(float(np.percentile(r5_31[s_], q_)), 1) for q_ in (10, 50, 90)],
                                    relief_9km_m_p50=round(float(np.median(r9_31[s_])), 1), window_9km_cells=n9_,
                                    smooth_share_lt_10m=round(float((r5_31[s_] < 10.0).mean()), 4))
            row_['final'] = fr_
        print('v31 part 2 (final):', {r_['group']: r_.get('final') for r_ in sc_hrep['groups']}, flush=True)
        del r5_31, r9_31
    if fjd_rep is not None and fjd_rep.get('applied'):
        # v28: the fjord upland on the FINAL Stage D surface'''),
    # 16. the report key
    ("**({'fjord_detail_v28': fjd_rep} if fjd_rep is not None else {}), gates=g,",
     "**({'fjord_detail_v28': fjd_rep} if fjd_rep is not None else {}), **({'small_cell_case_v31': sc_rep} if sc_rep is not None else {}), "
     "**({'hill_floor_v31': sc_hrep} if (sc_hrep is not None and sc_rep is None) else {}), gates=g,"),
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
    ap.add_argument("--src", default=str(SCRIPTS / "l3_mountain_lem_v30.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_mountain_lem_v31.py"))
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\n"), "unexpected head"
    assert "fit30_rep" in text and "sc_cfg" not in text, "the source is not v30 (no fit30_rep, or already v31)"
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
