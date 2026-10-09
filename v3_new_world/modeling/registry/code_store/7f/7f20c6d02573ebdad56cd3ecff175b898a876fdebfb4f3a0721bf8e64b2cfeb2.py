#!/usr/bin/env python3
"""
make_mountain_lem_v27.py -- driver v27 = v26 + (--upland-peak-fit) THE ISLAND PEAK FIT: the type-3 groups' knee cap lifted
above the plateau level (flag off = v26 bit-exact; types 1, 2 and 4 unchanged).

Why (agent_F's Stage C v18 island plateau contract, the coordinator 2026-09-27): v10's island fit scales each type-3
group so that its p99 meets max(upl_peak) = the plateau level L (base = the p5 of the start), then a tanh knee under
each cell's upl_peak from 80% of the span: the uncarved plateau top is held on a smooth cap at ~0.92 L (Kamsanding p99
1,574 m for L 1,712 on every variant) and the p99 never reaches the level -- the D27 / D28 mechanism on islands.

The change, inside --upland-peak-fit (after v21's type-2 fit):
  * the p99-to-peak scale is kept as it is (v10's rs);
  * the knee cap of the type-3 cells becomes cap' = the cell's upl_peak + (capL - L), capL = L + UPL_ISL_K x (L - base),
    UPL_ISL_K = 0.15 (single cells may stand up to 15% of the island's relief above the level: R100-3's "a few seeded high
    hills or promontories"), capL never above UPL_ISL_MAX_M = 3,000 m (the contract's maximum) and never above the target
    of a drawn stamp (lone: lone_target; range: its ceiling) touching the island where that stamp is higher than L;
    never below L (an island already above 3,000 m keeps v26's cap);
    for a one-level island cap' = capL on every cell at the level; a multi-block island keeps its blocks' spacing;
  * the ceiling of those cells is lifted to cap';
  * report island_peak_fit_v27: per group level, base, capL, the stamp target, p99 before / after, the cells within 5 m of
    the field's peak and of the new ceiling, the cells above L (before / after).

    python make_mountain_lem_v27.py [--src scripts/l3_mountain_lem_v26.py] [--out scripts/l3_mountain_lem_v27.py]
"""
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "v27 (2026-09-27, agent_E; the island plateau contract, Stage C v18): --upland-peak-fit also fits the ISLAND (type-3)\n"
            "groups' top: v10's p99-to-level scale kept, the knee cap of their cells lifted to the cell's upl_peak + (capL - L),\n"
            "capL = L + UPL_ISL_K (L - base) (0.15; <= 3,000 m; <= a higher drawn stamp's own target; >= L), the ceiling lifted to\n"
            "it (the uncarved plateau top was held at ~0.92 L under the old knee). Report island_peak_fit_v27. Flag off == v26\n"
            "bit-exact; types 1, 2, 4 unchanged.\n")

REPL = [
    # 1. the constants
    ("REGION_G0_V21 = 40000                      # the bound regions' fit groups (Stage C v16+ REGION_GROUP0): report only\n",
     "REGION_G0_V21 = 40000                      # the bound regions' fit groups (Stage C v16+ REGION_GROUP0): report only\n"
     "UPL_ISL_K = 0.15                           # v27 (--upland-peak-fit): the island knee cap stands UPL_ISL_K x (L - base) above the level L\n"
     "UPL_ISL_MAX_M = 3000.0                     # v27: ... never above the island contract's maximum (R100-3)\n"),
    # 2. the state
    ("    upf_rep = None                      # v21 (D28): --upland-peak-fit\n",
     "    upf_rep = None                      # v21 (D28): --upland-peak-fit\n"
     "    isl27_rep = None                    # v27: --upland-peak-fit on the island (type-3) groups\n"),
    # 3. the island peak fit
    ("                    del zb, mg21, capp, f_g, fs21\n            zz[U] = zu2\n",
     '''                    del zb, mg21, capp, f_g, fs21
                # ---- v27 (--upland-peak-fit): THE ISLAND PEAK FIT. v10 scales each island group so that its p99 meets the level
                # L = max(upl_peak) (base = p5 of the start) and caps every cell with a tanh knee under its own upl_peak from 80% of
                # the span: the uncarved plateau top sat on a smooth cap at ~0.92 L. The scale is kept; the knee's cap becomes the
                # cell's upl_peak + (capL - L), capL = L + UPL_ISL_K (L - base), <= UPL_ISL_MAX_M, <= a higher drawn stamp's own
                # target (lone_target / a range's ceiling) touching the island, >= L; the ceiling of those cells is lifted to it.
                t3 = tyu == 3
                if t3.any():
                    isl27_rep = dict(enabled=True, k=UPL_ISL_K, max_m=UPL_ISL_MAX_M, px=int(t3.sum()), groups=[])
                    zb3 = zsu + np.maximum(zu - zsu, 0.0) * rs + np.minimum(zu - zsu, 0.0)     # v10's p99-to-level scale, no knee
                    cap3 = tp.copy()
                    yU27, xU27 = np.nonzero(U)
                    st_lab27, n_st27 = ndimage.label(np.isin(cls, (4, 5)), np.ones((3, 3), bool))
                    st_top27 = None
                    if n_st27:
                        tgt27 = np.where(cls == 5, ltgt if ltgt is not None else z_rec, np.where(np.isfinite(ceil), ceil, -np.inf)).astype(np.float64)
                        st_top27 = np.asarray(ndimage.maximum(np.where(np.isin(cls, (4, 5)), tgt27, -np.inf), st_lab27, np.arange(n_st27 + 1)), np.float64)
                        del tgt27
                    rows27 = {}
                    for j, (s0, c0_) in enumerate(zip(st_, ct_)):
                        idx = order_[s0:s0 + c0_]
                        if tyu[idx[0]] != 3:
                            continue
                        L27 = float(tp[idx].max()); b27 = float(np.percentile(zsu[idx], 5))
                        capL = min(L27 + UPL_ISL_K * max(L27 - b27, 0.0), UPL_ISL_MAX_M)
                        S27 = None
                        if st_top27 is not None:
                            ys_, xs_ = yU27[idx], xU27[idx]
                            a0_, a1_ = max(0, int(ys_.min()) - 3), min(H, int(ys_.max()) + 4); b0_, b1_ = max(0, int(xs_.min()) - 3), min(W, int(xs_.max()) + 4)
                            gm_ = np.zeros((a1_ - a0_, b1_ - b0_), bool); gm_[ys_ - a0_, xs_ - b0_] = True
                            gm_ = ndimage.binary_dilation(gm_, np.ones((3, 3), bool), 2)
                            ls_ = np.unique(st_lab27[a0_:a1_, b0_:b1_][gm_]); ls_ = ls_[ls_ > 0]
                            if ls_.size:
                                S27 = float(st_top27[ls_].max())
                                if np.isfinite(S27) and S27 > L27:
                                    capL = min(capL, S27)
                            del gm_
                        capL = max(capL, L27)
                        cap3[idx] = tp[idx] + (capL - L27)
                        rows27[j] = dict(group=int(gs_[j]), px=int(c0_), level_m=round(L27, 1), base_m=round(b27, 1), cap_m=round(capL, 1),
                                         stamp_target_m=round(S27, 1) if S27 is not None and np.isfinite(S27) else None,
                                         p99_before=round(float(np.percentile(zu2[idx], 99)), 1),
                                         within5_field_peak_before=round(float((zu2[idx] >= tp[idx] - 5.0).mean()), 4),
                                         above_level_before=round(float((zu2[idx] > L27 + 0.5).mean()), 4))
                    zk3 = knee(zb3, zsu, cap3)
                    zu2 = np.where(t3, zk3, zu2)
                    cU_ = ceil[U]; cU_[t3] = np.maximum(cU_[t3], cap3[t3]); ceil[U] = cU_
                    for j, r27 in rows27.items():
                        idx = order_[st_[j]:st_[j] + ct_[j]]
                        L27 = r27['level_m']
                        r27.update(p99_after=round(float(np.percentile(zu2[idx], 99)), 1), max_after=round(float(zu2[idx].max()), 1),
                                   within5_field_peak_after=round(float((zu2[idx] >= tp[idx] - 5.0).mean()), 4),
                                   within5_new_ceiling_after=round(float((zu2[idx] >= cap3[idx] - 5.0).mean()), 4),
                                   above_level_after=round(float((zu2[idx] > tp[idx].max() + 0.5).mean()), 4))
                    isl27_rep['groups'] = [rows27[j] for j in sorted(rows27)]
                    print('v27 island peak fit:', [{k_: r_[k_] for k_ in ('group', 'level_m', 'cap_m', 'p99_before', 'p99_after', 'within5_field_peak_before', 'within5_field_peak_after', 'above_level_after')}
                                                   for r_ in isl27_rep['groups'][:12]], ('... %d groups' % len(rows27)) if len(rows27) > 12 else '', flush=True)
                    del zb3, cap3, zk3, yU27, xU27, st_lab27
            zz[U] = zu2
'''),
    # 4. the report key
    ("**({'region_kinds_v25': rk_rep} if a.region_kinds else {}), gates=g,",
     "**({'region_kinds_v25': rk_rep} if a.region_kinds else {}), **({'island_peak_fit_v27': isl27_rep} if isl27_rep is not None else {}), gates=g,"),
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
    ap.add_argument("--src", default=str(SCRIPTS / "l3_mountain_lem_v26.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_mountain_lem_v27.py"))
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\n"), "unexpected head"
    assert "rk_pre2" in text, "the source is not v26 (no rk_pre2)"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_text, encoding="utf-8", newline="\n")
    print(f"wrote {out} from {src}")


if __name__ == "__main__":
    main()
