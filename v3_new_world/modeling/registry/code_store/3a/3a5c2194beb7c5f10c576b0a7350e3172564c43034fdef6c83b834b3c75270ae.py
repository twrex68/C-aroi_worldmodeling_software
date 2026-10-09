#!/usr/bin/env python3
"""
make_mountain_lem_v26.py -- driver v26 = v25 + (--region-kinds) THE LONES ON A REGION KEEP v24's TYPE CLOCK AND START
(the coordinator's decision on the v25 side effect, 2026-09-27: the per-kind dissection is for the region's rough country,
not for the lone massifs standing on it).

Why (agent_E, W1 LP-5 at hill and valley 0.35 / 50 Myr): under v24's nearest-upland-cell rule a lone touching an upland
runs on the clock of its nearest upland cell and stands on the plateau background (bgp, the 10-km mean of the raised
start). With v25's per-kind table the lones on a non-default region took the region's T (50 Myr: radial ravines) and a
background from the region's lower pre-raise: the W1 lone massifs' mean fell 1,704 -> 1,359 m.

The change (only when a non-default kind setting is in effect; the flag off, or the default table = v25 = v24 bit-exact):
  * the lones' plateau background is v24's: the type-2 pre-raise at UPL_Q0[2] (the pass-col factor included) gives a
    second start zs_v24 on the upland cells, and the lone start (the floor and the record cone) stands on its 10-km mean;
  * a lone whose nearest upland cell is a non-default region cell runs on the TYPE clock, T_my[2] / T_run (at least
    LONE_T_MIN_MYR), exactly v24's value;
  * the plateau hills (hill stamps touching an upland) keep v25's region clock and background (they are rough country);
  * the tile signature's affected set is EXACT: the non-default region cells and the plateau hills whose background or
    clock they change (v25 dilated the non-default cells by the bgp reach, a superset that re-rolled 2 extra of LP's 178
    tiles at hill and valley 0.35 / 50: 19 re-rolled, 17 holding non-default region cells);
  * the report's region_kinds_v25 block gains lones_v26 (px, components, the background change) and tiles_v26 (the tiles
    the kind settings re-roll vs the tiles whose bbox holds a non-default region cell).

    python make_mountain_lem_v26.py [--src scripts/l3_mountain_lem_v25.py] [--out scripts/l3_mountain_lem_v26.py]
"""
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "v26 (2026-09-27, agent_E; the coordinator's decision on v25): with --region-kinds, the LONES standing on a region keep\n"
            "v24's treatment -- their plateau background from the type-2 pre-raise at UPL_Q0[2] and, where their nearest upland cell\n"
            "is a non-default region cell, the TYPE clock T_my[2] (>= LONE_T_MIN_MYR); the region's rough country (its cells and\n"
            "the plateau hills) keeps v25's per-kind q0 / T. The tile signature's affected set is exact (the non-default region\n"
            "cells and the plateau hills whose background or clock they change). Report region_kinds_v25.lones_v26 / tiles_v26.\n"
            "Flag off, or the default table == v25 == v24 bit-exact.\n")

REPL = [
    # 1. the state
    ("    rk_rep = dict(enabled=True, applied=False) if a.region_kinds else None\n",
     "    rk_rep = dict(enabled=True, applied=False) if a.region_kinds else None\n"
     "    rk_mt = None; rk_pre2 = None; bgp_l = None   # v26: v24's type-2 pre-raise, kept for the lones' plateau background\n"),
    # 2. v24's type-2 pre-raise (only when a non-default setting is in effect)
    ("                    del q0_\n                    del un_\n",
     "                    del q0_\n"
     "                    if rk_aff is not None:     # v26: v24's pre-raise (UPL_Q0), for the lones' plateau background only\n"
     "                        rk_mt = mt.copy()\n"
     "                        rk_pre2 = zs[mt] + np.maximum(upeak[mt] - zs[mt], 0.0) * np.clip(UPL_Q0[tcode] + UPL_QA * (shape_[mt] - 1.0) + un_[mt], 0.0, 1.0)\n"
     "                    del un_\n"),
    # 3. the v24 start on the upland cells (the pass-col factor as for pre)
    ("            zs = np.where(UM, np.maximum(zs, pre), zs).astype(np.float32)\n",
     "            zs_l26 = None\n"
     "            if rk_pre2 is not None:\n"
     "                pre_d = pre.copy(); pre_d[rk_mt] = rk_pre2\n"
     "                if pcol is not None:\n"
     "                    pc2_ = rk_mt & pcol\n"
     "                    pre_d[pc2_] = zs[pc2_] + (pre_d[pc2_] - zs[pc2_]) * PASS_COL_FRAC\n"
     "                zs_l26 = np.where(UM, np.maximum(zs, pre_d), zs).astype(np.float32)     # v26: v24's start\n"
     "                del pre_d, rk_pre2\n"
     "                rk_pre2 = None\n"
     "            zs = np.where(UM, np.maximum(zs, pre), zs).astype(np.float32)\n"),
    # 4. the lones' background = v24's
    ("            bgp = np.where(dd_ > 1e-3, num_ / np.maximum(dd_, 1e-3), zs)\n            del num_, dd_\n",
     "            bgp = np.where(dd_ > 1e-3, num_ / np.maximum(dd_, 1e-3), zs)\n"
     "            del num_, dd_\n"
     "            bgp_l = bgp\n"
     "            if zs_l26 is not None:     # v26: the lones stand on v24's plateau background (the type-2 pre-raise at UPL_Q0)\n"
     "                num_ = ndimage.gaussian_filter(np.where(UM, zs_l26, 0.0).astype(np.float32), sl_)\n"
     "                dd_ = ndimage.gaussian_filter(UM.astype(np.float32), sl_)\n"
     "                bgp_l = np.where(dd_ > 1e-3, num_ / np.maximum(dd_, 1e-3), zs_l26)\n"
     "                del num_, dd_, zs_l26\n"),
    ("                    zs = np.where(lm, np.maximum(zs, np.minimum(bgp, np.where(np.isfinite(ceil), ceil, np.inf) - 1.0)), zs).astype(np.float32)\n",
     "                    zs = np.where(lm, np.maximum(zs, np.minimum(bgp_l, np.where(np.isfinite(ceil), ceil, np.inf) - 1.0)), zs).astype(np.float32)   # v26: bgp_l\n"),
    ("                        bg_ = bgp[sll_].astype(np.float64)\n",
     "                        bg_ = bgp_l[sll_].astype(np.float64)     # v26: v24's background\n"),
    # 5. the lones' clock = the type clock
    ("                    rk_aff[lm] |= rk_nd[ny_[lm], nx_[lm]]\n                del ny_, nx_\n",
     "                    hl26_ = lm & ~lone_lm     # v26: only the plateau hills take a non-default clock (the lones keep the type clock)\n"
     "                    rk_aff[hl26_] |= rk_nd[ny_[hl26_], nx_[hl26_]]\n"
     "                    del hl26_\n"
     "                    # v26: a lone whose nearest upland cell is a non-default region cell keeps the TYPE clock (v24's value)\n"
     "                    sel26_ = rk_nd[ny_[lone_lm], nx_[lone_lm]]\n"
     "                    fl26_ = ft[lone_lm]\n"
     "                    fl26_[sel26_] = np.maximum(np.float32(T_my[2] / T_run), np.float32(LONE_T_MIN_MYR / T_run))\n"
     "                    ft[lone_lm] = fl26_\n"
     "                    l26_ = np.zeros((H, W), bool); l26_[lone_lm] = sel26_\n"
     "                    dbg_ = (bgp_l - bgp)[l26_] if l26_.any() else np.zeros(1)\n"
     "                    rk_rep['lones_v26'] = dict(px=int(l26_.sum()), components=int(np.unique(lab_l0[l26_]).size) if l26_.any() else 0, T_myr=T_my[2],\n"
     "                                               time_factor=round(float(np.float32(T_my[2] / T_run)), 5), q0_background=UPL_Q0[2],\n"
     "                                               background_v24_minus_v25_m_p10_p50_p90=[round(float(np.percentile(dbg_, q_)), 1) for q_ in (10, 50, 90)])\n"
     "                    print('v26 lones on the type clock:', rk_rep['lones_v26'], flush=True)\n"
     "                    del sel26_, fl26_, l26_, dbg_\n"
     "                del ny_, nx_\n"),
    # 6. the tile signature: the EXACT set of cells whose tile inputs the kind settings change (v25 used the bgp reach, a
    #    superset; with the lones on v24's background and clock only the region cells and the plateau hills remain)
    ("        # the tiles' inputs a non-default cell reaches: its own start / clock and the plateau-under-a-lone mean (bgp,\n"
     "        # gaussian LONE_BG_KM truncated at 4 sd) that sets the start of the plateau lones and hills near it; the plateau\n"
     "        # stamps on its clock are added where their clock is taken\n"
     "        reach = int(4.0 * max(1.0, LONE_BG_KM / step) + 0.5) + 2\n"
     "        aff = ndimage.maximum_filter(nd.astype(np.uint8), size=2 * reach + 1) > 0\n",
     "        # v26: the EXACT set of cells whose tile inputs the kind settings change: the non-default cells here; the plateau\n"
     "        # hills whose background or clock they change are added where those are set (the lones keep v24's, v26)\n"
     "        reach = 0\n"
     "        aff = nd.copy()\n"),
    ("                    zs = np.where(hm_, np.maximum(zs, bgp + np.maximum(z_rec - hb_[lab_h0], 0.0)), zs).astype(np.float32)\n",
     "                    zs = np.where(hm_, np.maximum(zs, bgp + np.maximum(z_rec - hb_[lab_h0], 0.0)), zs).astype(np.float32)\n"
     "                    if rk_aff is not None:     # v26: a plateau hill whose background the region kinds changed\n"
     "                        rk_aff[hm_] |= bgp[hm_] != bgp_l[hm_]\n"),
    # 7. which tiles the kind settings re-roll (report)
    ("    todo.sort(key=lambda ti: -size_of(ti))\n",
     "    if rk_rep is not None and rk_rep.get('applied') and rk_nd is not None:\n"
     "        # v26 (report): the tiles the kind settings re-roll (rk_aff: the non-default region cells and the plateau hills whose\n"
     "        # background or clock they change, anywhere in a tile's bbox) against the tiles whose bbox holds a non-default region cell\n"
     "        t_aff_ = [ti for ti, t_ in enumerate(tiles) if rk_aff is not None and rk_aff[t_['bbox'][0]:t_['bbox'][1], t_['bbox'][2]:t_['bbox'][3]].any()]\n"
     "        t_nd_ = [ti for ti, t_ in enumerate(tiles) if rk_nd[t_['bbox'][0]:t_['bbox'][1], t_['bbox'][2]:t_['bbox'][3]].any()]\n"
     "        rk_rep['tiles_v26'] = dict(tiles=len(tiles), rerolled=len(t_aff_), holding_non_default=len(t_nd_),\n"
     "                                   rerolled_without_non_default=sorted(set(t_aff_) - set(t_nd_)), holding_but_not_rerolled=sorted(set(t_nd_) - set(t_aff_)))\n"
     "        print('v26 tiles:', {k_: v_ for k_, v_ in rk_rep['tiles_v26'].items()}, flush=True)\n"
     "    todo.sort(key=lambda ti: -size_of(ti))\n"),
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
    ap.add_argument("--src", default=str(SCRIPTS / "l3_mountain_lem_v25.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_mountain_lem_v26.py"))
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\n"), "unexpected head"
    assert "REGION_KIND_DISSECTION" in text, "the source is not v25 (no REGION_KIND_DISSECTION)"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_text, encoding="utf-8", newline="\n")
    print(f"wrote {out} from {src}")


if __name__ == "__main__":
    main()
