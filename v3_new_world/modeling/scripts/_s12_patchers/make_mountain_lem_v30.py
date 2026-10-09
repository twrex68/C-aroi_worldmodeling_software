#!/usr/bin/env python3
"""
make_mountain_lem_v30.py -- driver v30 = v29 + THE LOW-HEADROOM FALLBACK of the type-2 group fit (no flag: a type-2 group
whose mean-fit scale stays <= UPL_SCALE_MAX is fitted exactly as v29).

Why (the coordinator, 2026-09-28; Kethara's rollout baseline mountain_lem_20260927_v1_kethara): region KE-2 (group 40001,
2,039,732 cells, hill and valley at q0 0.35 / T 50, headroom p50 75 m -> run-uplift multiplier 0.075) ends with 42.4% of
its cells within 5 m of the ceiling, mean rel err 7.3% (hills 20%), e99 1.4 = the cap. With the small pre-raise, the tiny
uplift and 50 Myr of erosion the model's net rise over the group is -8 m, so v10's mean-fit scale
r_g = (mean target - mean start) / max(mean model - mean start, 1) = 104 hit its clip 20: the model's relief x 20, e99 87
before v21's peak fit, whose p99 compression and clipped multiplicative adj passes left the cap pinned.
agent_E's dry emulation on the baseline arrays (group-constant factors; scratch dry_ke2.py / emulate_v30.py):
  v29 reproduced (rel err 7.3%, 41.9% within 5 m of the cap);
  the spec read literally (an additive lift, then v21's p99 step and adj passes): 18.6% on the cap with a CONSTANT lift,
  8.6% with a SHAPED lift (lambda x the target rise), and 43-53% of the cells at the field's peak (the above-mean half
  squeezed into [tm, tm + 1.4 margin] while the valleys keep their depth: plateau tops between canyons);
  the lift + the p99 step on BOTH sides of the target (the mean kept, no adj pass): 1.4% on the cap, 3.1% at the peak,
  rel err 0.0, the region's 5-cell relief p50 68 m (hills 90 m; record 35 / 87 m; the model 217 / 194 m).

The change (in v10's group fit):
  * a type-2 group with r_g > UPL_SCALE_MAX (3.0) takes the FALLBACK: the SHAPED ADDITIVE LIFT z_l = z_model +
    lambda (upl_mean - start)+, lambda meeting the group mean with the model's relief unscaled (the region fringe, where the
    target is the record, is not raised: a constant lift raised it by the full lift, then the knee pinned it); then
    UPL_FALLBACK_MODE = "symmetric" (default): the relief around the target scaled to the peak margin,
    z = upl_mean + s (z_l - upl_mean), s = min(1, 1 / e99(z_l)) (the mean exactly kept), then the knee (under upl_peak;
    with --upland-peak-fit under v21's cap upl_mean + UPL_PEAK_K (upl_peak - upl_mean), the ceiling lifted to it as v21's);
    the adj passes and v21's p99 step skip these groups; or "v21" (the spec's literal reading, for comparison): z_l, then
    v21's p99 step and adj passes as for any group;
  * the fallback groups enter the 15-km spread of r_g at 1 (their effective scale): their x 20 no longer bleeds into the
    neighbouring groups' border cells (the only change outside a fallback group, and only within the spread's reach);
  * the domain the fit already uses (the pass frame and the protected cells are outside it) is unchanged;
  * report upland_fit_v30: every type-2 group's r_g (raw), the fallback taken, and for a fallback group lambda, the lift
    (mean / p10 / p50 / p90 m), s, the e99 of the lift, rel err before (the model) / after, e99 after, the share within 5 m of
    the fit's cap and of upl_peak.

    python make_mountain_lem_v30.py [--src scripts/l3_mountain_lem_v29.py] [--out scripts/l3_mountain_lem_v30.py]
"""
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "v30 (2026-09-28, agent_E; Kethara KE-2): THE LOW-HEADROOM FALLBACK of the type-2 group fit -- a group whose mean-fit\n"
            "scale r_g exceeds UPL_SCALE_MAX (3.0) is not scaled: a shaped additive lift (lambda x the target rise) meets its mean\n"
            "with the model's relief, then (UPL_FALLBACK_MODE 'symmetric') the relief around the target is scaled to the peak margin\n"
            "(s = min(1, 1 / e99), the mean kept) and the knee applied (v21's cap with --upland-peak-fit); the fallback groups enter\n"
            "the r_g spread at 1. Report upland_fit_v30. Groups with r_g <= 3 (and no fallback group within the spread) == v29.\n")

REPL = [
    # 1. the constants
    ("REGION_G0_V21 = 40000                      # the bound regions' fit groups (Stage C v16+ REGION_GROUP0): report only\n",
     "REGION_G0_V21 = 40000                      # the bound regions' fit groups (Stage C v16+ REGION_GROUP0): report only\n"
     "UPL_SCALE_MAX = 3.0                        # v30: a type-2 group whose mean-fit scale r_g exceeds this takes the additive-lift fallback\n"
     "UPL_FALLBACK_MODE = \"symmetric\"            # v30: 'symmetric' = the lift, then the relief around the target scaled to the peak margin\n"
     "                                           #   (the mean kept); 'v21' = the lift, then v21's p99 step and adj passes (the literal spec)\n"),
    # 2. the state
    ("    isl27_rep = None                    # v27: --upland-peak-fit on the island (type-3) groups\n",
     "    isl27_rep = None                    # v27: --upland-peak-fit on the island (type-3) groups\n"
     "    fit30_rep = None                    # v30: the type-2 low-headroom fallback\n"),
    # 3. the fallback: the lift (and the symmetric scale) per group, the spread at 1, the fit surface
    ("            r_g = np.clip(r_g, 0.02, 20.0)\n            rs = spread(r_g)\n            zu2 = knee(zsu + np.maximum(zu - zsu, 0.0) * rs + np.minimum(zu - zsu, 0.0), zsu, tp)\n",
     '''            # ---- v30: THE LOW-HEADROOM FALLBACK. A type-2 group whose mean-fit scale r_g exceeds UPL_SCALE_MAX is not scaled
            # (Kethara KE-2: the model's net rise -8 m, r_g 104 -> clip 20, the relief x 20, the cap pinned on 42%): a SHAPED
            # additive lift z_l = z + lambda (upl_mean - start)+ meets its mean with the model's relief unscaled; 'symmetric': the
            # relief around the target then scaled to the peak margin, z = upl_mean + s (z_l - upl_mean), s = min(1, 1 / e99)
            # (the mean kept), the knee below; 'v21': z_l, then v21's p99 step and adj passes. The group enters the spread at 1.
            fb_g = np.array([bool(tyu[order_[s0]] == 2 and r_g[j] > UPL_SCALE_MAX) for j, s0 in enumerate(st_)], bool)
            fbs30 = fb_g if UPL_FALLBACK_MODE == "symmetric" else np.zeros_like(fb_g)
            fit30_rep = dict(scale_max=UPL_SCALE_MAX, mode=UPL_FALLBACK_MODE, groups=[])
            rg_raw30 = r_g.copy()
            fb30 = None; zfb30 = None; fbs_on30 = False
            if fb_g.any():
                fb30 = fb_g[np.searchsorted(gs_, gid)]
                fbs_on30 = bool(fbs30.any())
                zfb30 = zu.copy()
            for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                idx = order_[s0:s0 + c0_]
                if tyu[idx[0]] != 2:
                    continue
                row30 = dict(group=int(gs_[j]), px=int(c0_), r_g=round(float(rg_raw30[j]), 3), fallback=bool(fb_g[j]))
                if fb_g[j]:
                    rise_ = np.maximum(tm[idx] - zsu[idx], 0.0)
                    lam_ = float((tm[idx].mean() - zu[idx].mean()) / max(float(rise_.mean()), 1e-6))
                    zl_ = zu[idx] + lam_ * rise_
                    mgj_ = np.maximum(tp[idx] - tm[idx], 1e-3)
                    ab_ = zl_ > tm[idx]
                    el_ = float(np.percentile(((zl_ - tm[idx]) / mgj_)[ab_], 99)) if ab_.any() else 0.0
                    s_ = (min(1.0, 1.0 / el_) if el_ > 0.0 else 1.0) if fbs30[j] else 1.0
                    zfb30[idx] = tm[idx] + s_ * (zl_ - tm[idx]) if fbs30[j] else zl_
                    lf_ = lam_ * rise_
                    row30.update(net_model_rise_m=round(float(zu[idx].mean() - zsu[idx].mean()), 1), lam=round(lam_, 4),
                                 lift_m_mean=round(float(lf_.mean()), 1), lift_m_p10_p50_p90=[round(float(np.percentile(lf_, q_)), 1) for q_ in (10, 50, 90)],
                                 e99_lift=round(el_, 3), s=round(s_, 4),
                                 rel_err_before=round(abs(float(zu[idx].mean()) - float(tm[idx].mean())) / max(float(tm[idx].mean()), 1.0), 4))
                    del rise_, zl_, mgj_, ab_, lf_
                fit30_rep['groups'].append(row30)
            r_g = np.clip(r_g, 0.02, 20.0)
            if fb_g.any():
                r_g[fb_g] = 1.0     # v30: the fallback groups' effective scale (no x 20 bleed into their neighbours)
                print('v30 low-headroom fallback:', [{k_: r_[k_] for k_ in ('group', 'px', 'r_g', 'lam', 'lift_m_mean', 'e99_lift', 's')}
                                                     for r_ in fit30_rep['groups'] if r_['fallback']], flush=True)
            rs = spread(r_g)
            zfit30 = zsu + np.maximum(zu - zsu, 0.0) * rs + np.minimum(zu - zsu, 0.0)
            if fb30 is not None:
                zfit30 = np.where(fb30, zfb30, zfit30)
            zu2 = knee(zfit30, zsu, tp)
            del zfit30
'''),
    # 4. v10's adj passes skip the symmetric fallback groups; their cells restored after each pass
    ("                    if tyu[idx[0]] in (3, 4):\n                        continue\n",
     "                    if tyu[idx[0]] in (3, 4) or fbs30[j]:     # v30: the symmetric fallback keeps its mean\n                        continue\n"),
    ("                zu2 = knee(zsu + np.maximum(zu2 - zsu, 0.0) * ra + np.minimum(zu2 - zsu, 0.0), zsu, tp)\n",
     "                zu2 = knee(zsu + np.maximum(zu2 - zsu, 0.0) * ra + np.minimum(zu2 - zsu, 0.0), zsu, tp)\n"
     "                if fbs_on30:\n"
     "                    zu2 = np.where(fb30 & fbs30[np.searchsorted(gs_, gid)], knee(zfb30, zsu, tp), zu2)     # v30: no neighbour adj bleed\n"),
    # 5. v21: the fallback surface enters the peak fit; the symmetric groups skip its p99 step and adj passes
    ("                    zb = zsu + np.maximum(zu - zsu, 0.0) * rs + np.minimum(zu - zsu, 0.0)     # the mean fit, no knee\n",
     "                    zb = zsu + np.maximum(zu - zsu, 0.0) * rs + np.minimum(zu - zsu, 0.0)     # the mean fit, no knee\n"
     "                    if fb30 is not None:\n"
     "                        zb = np.where(fb30, zfb30, zb)     # v30: the fallback groups' lifted (and, symmetric, margin-scaled) surface\n"),
    ("                        if tyu[idx[0]] != 2:\n                            continue\n                        ab_ = idx[zb[idx] > tm[idx]]\n",
     "                        if tyu[idx[0]] != 2 or fbs30[j]:     # v30: the symmetric fallback is already scaled to the margin\n"
     "                            continue\n"
     "                        ab_ = idx[zb[idx] > tm[idx]]\n"),
    ("                            if tyu[idx[0]] != 2:\n                                continue\n                            b_ = zsu[idx].mean()\n",
     "                            if tyu[idx[0]] != 2 or fbs30[j]:     # v30\n"
     "                                continue\n"
     "                            b_ = zsu[idx].mean()\n"),
    ("                    zu2 = np.where(t2, zb, zu2)\n",
     "                    if fbs_on30:\n"
     "                        zb = np.where(fb30 & fbs30[np.searchsorted(gs_, gid)], knee(zfb30, zsu, capp), zb)     # v30: the knee at v21's cap\n"
     "                    zu2 = np.where(t2, zb, zu2)\n"),
    # 6. the report rows after the fits
    ("            zz[U] = zu2\n",
     '''            if fit30_rep is not None and fb30 is not None:
                cfin30 = ceil[U]
                for row30 in fit30_rep['groups']:
                    if not row30['fallback']:
                        continue
                    j = int(np.searchsorted(gs_, row30['group']))
                    idx = order_[st_[j]:st_[j] + ct_[j]]
                    mgj_ = np.maximum(tp[idx] - tm[idx], 1e-3); ab_ = zu2[idx] > tm[idx]
                    row30.update(rel_err_after=round(abs(float(zu2[idx].mean()) - float(tm[idx].mean())) / max(float(tm[idx].mean()), 1.0), 4),
                                 e99_after=round(float(np.percentile(((zu2[idx] - tm[idx]) / mgj_)[ab_], 99)), 3) if ab_.any() else None,
                                 within5_cap_fit=round(float((zu2[idx] >= np.where(np.isfinite(cfin30[idx]), cfin30[idx], np.inf) - 5.0).mean()), 4),
                                 within5_field_peak_fit=round(float((zu2[idx] >= tp[idx] - 5.0).mean()), 4))
                print('v30 fallback fit:', [{k_: r_.get(k_) for k_ in ('group', 'rel_err_before', 'rel_err_after', 'e99_after', 'within5_cap_fit', 'within5_field_peak_fit')}
                                            for r_ in fit30_rep['groups'] if r_['fallback']], flush=True)
                del cfin30
            zz[U] = zu2
'''),
    # 7. the report key
    ("upland_peak_fit_v21=upf_rep,", "upland_peak_fit_v21=upf_rep, **({'upland_fit_v30': fit30_rep} if fit30_rep is not None else {}),"),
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
    ap.add_argument("--src", default=str(SCRIPTS / "l3_mountain_lem_v29.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_mountain_lem_v30.py"))
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\n"), "unexpected head"
    assert "FJD_T = " in text and "isl27_rep" in text, "the source is not v29"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_text, encoding="utf-8", newline="\n")
    print(f"wrote {out} from {src}")


if __name__ == "__main__":
    main()
