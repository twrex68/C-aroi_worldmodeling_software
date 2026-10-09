"""agent_E scratch (v30 evidence, part iii): a DRY estimate on Kethara's full rollout baseline (mountain_lem_20260927_v1_kethara,
field uplift_field_20260927_v1_kethara) of the v10 + v21 group fit per type-2 group, emulated per group with a group-constant
scale (the 15-km spread ignored; exact in a group's interior): v29 (the scale r_g clipped [0.02, 20]) against v30's fallback
(r_g > UPL_SCALE_MAX = 3: an additive lift instead of the scale) in two lift shapes -- CONSTANT (every cell + (mean target -
mean model), the coordinator's wording) and SHAPED (every cell + lam (upl_mean - start)+, lam meeting the mean: the lift
follows Stage C's target rise, so the region fringe, where the target is the record, is not raised).
Inputs: zu = the model before the fits (kethara_lem_raw.npy), zsu = the fit's start (the field's z_start), tm / tp = upl_mean /
upl_peak, U = the run's domain & upl_type > 0 (the pass frame and protected cells are outside the domain)."""
import json
from pathlib import Path

import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
LEM = RF / "mountain_lem_20260927_v1_kethara"
FLD = RF / "uplift_field_20260927_v1_kethara"
K, SMAX = 1.4, 3.0
F = np.load(FLD / "kethara_uplift_field.npz")
dom = np.load(LEM / "kethara_lem_domain.npy")
ut = F["upl_type"]; ug = F["upl_group"]
U = dom & (ut > 0)
raw = np.load(LEM / "kethara_lem_raw.npy", mmap_mode="r")
fin = np.load(LEM / "kethara_lem.npy", mmap_mode="r")
zs0 = F["z_start"]
tmF = F["upl_mean"]; tpF = F["upl_peak"]


def knee(v, zsv, cap):
    k0 = zsv + 0.8 * (cap - zsv)
    span = np.maximum(cap - k0, 1e-3)
    return np.where(v > k0, k0 + span * np.tanh((v - k0) / span), v)


def peakfit(zb, zsu, tm, tp):
    """v21 on one group (group-constant factors): the p99 step, then two adj passes with the knee at the cap."""
    mg = np.maximum(tp - tm, 1e-3); capp = tm + K * (tp - tm)
    ab = zb > tm
    e99b = float(np.percentile(((zb - tm) / mg)[ab], 99)) if ab.any() else 0.0
    f = 1.0 / e99b if e99b > 1.0 else 1.0
    zb = np.where(ab, tm + (zb - tm) * f, zb)
    for _ in range(2):
        b_ = zsu.mean()
        adj = float(np.clip((tm.mean() - b_) / max(zb.mean() - b_, 1.0), 0.5, 2.0))
        zb = knee(zsu + np.maximum(zb - zsu, 0.0) * adj + np.minimum(zb - zsu, 0.0), zsu, capp)
    ab = zb > tm
    return zb, dict(e99_before=round(e99b, 2), rel_err=round(abs(float(zb.mean()) - float(tm.mean())) / max(float(tm.mean()), 1.0), 4),
                    e99_after=round(float(np.percentile(((zb - tm) / mg)[ab], 99)), 3) if ab.any() else None,
                    within5_cap=round(float((zb >= capp - 5.0).mean()), 4), within5_field_peak=round(float((zb >= tp - 5.0).mean()), 4))


out = {}
groups = np.unique(ug[U & (ut == 2)])
for g in groups:
    m = U & (ut == 2) & (ug == g)
    zu = raw[m].astype(np.float64); zsu = zs0[m].astype(np.float64); tm = tmF[m].astype(np.float64); tp = tpF[m].astype(np.float64)
    zf = fin[m].astype(np.float64)
    rg = (tm.mean() - zsu.mean()) / max(zu.mean() - zsu.mean(), 1.0)
    row = dict(px=int(m.sum()), target_mean=round(float(tm.mean()), 1), start_mean=round(float(zsu.mean()), 1), model_mean=round(float(zu.mean()), 1),
               net_model_rise=round(float(zu.mean() - zsu.mean()), 1), r_g_raw=round(float(rg), 3), fallback=bool(rg > SMAX),
               headroom_p50=round(float(np.median(tp - zs0[m])), 1), margin_p50=round(float(np.median(tp - tm)), 1),
               baseline_final=dict(rel_err=round(abs(float(zf.mean()) - float(tm.mean())) / max(float(tm.mean()), 1.0), 4),
                                   within5_field_peak=round(float((zf >= tp - 5.0).mean()), 4)))
    rv = float(np.clip(rg, 0.02, 20.0))
    _, row["emulated_v29"] = peakfit(zsu + np.maximum(zu - zsu, 0.0) * rv + np.minimum(zu - zsu, 0.0), zsu, tm, tp)
    if rg > SMAX:
        lift_c = float(tm.mean() - zu.mean())
        _, rc = peakfit(zu + lift_c, zsu, tm, tp)
        row["v30_constant"] = dict(lift_m=round(lift_c, 1), **rc)
        rise = np.maximum(tm - zsu, 0.0)
        lam = float((tm.mean() - zu.mean()) / max(rise.mean(), 1e-6))
        _, rs_ = peakfit(zu + lam * rise, zsu, tm, tp)
        row["v30_shaped"] = dict(lam=round(lam, 4), lift_m_mean=round(float((lam * rise).mean()), 1),
                                 lift_m_p10_p50_p90=[round(float(np.percentile(lam * rise, q)), 1) for q in (10, 50, 90)], **rs_)
        # v30 as delivered ('symmetric'): the shaped lift, the relief around the target scaled to the margin, the knee at v21's cap
        zl = zu + lam * rise
        mg = np.maximum(tp - tm, 1e-3); ab = zl > tm
        el = float(np.percentile(((zl - tm) / mg)[ab], 99)) if ab.any() else 0.0
        s_ = min(1.0, 1.0 / el) if el > 0 else 1.0
        zv = knee(tm + s_ * (zl - tm), zsu, tm + K * (tp - tm))
        ab = zv > tm
        row["v30_symmetric"] = dict(s=round(s_, 4), e99_lift=round(el, 2),
                                    rel_err=round(abs(float(zv.mean()) - float(tm.mean())) / max(float(tm.mean()), 1.0), 4),
                                    e99_after=round(float(np.percentile(((zv - tm) / mg)[ab], 99)), 3) if ab.any() else None,
                                    within5_cap=round(float((zv >= tm + K * (tp - tm) - 5.0).mean()), 4), within5_field_peak=round(float((zv >= tp - 5.0).mean()), 4))
        # the fringe: cells whose target rise is < 10 m (region_m ~ 0): the constant lift raises them anyway
        fr = rise < 10.0
        row["fringe_rise_lt10m_share"] = round(float(fr.mean()), 4)
    out[int(g)] = row
    print(int(g), json.dumps(row), flush=True)
(Path(__file__).resolve().parent / "runs" / "dry_ke2.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
