#!/usr/bin/env python3
"""
make_mountain_lem_v25.py -- driver v25 = v24 + --region-kinds <bindings json>: THE TRANSIENT UPLANDS' DISSECTION PER
REGION KIND (flag OFF by default; off = v24 bit-for-bit; on with the default table = v24 bit-for-bit).

Why (R104-3, ADQ-131 a; agent_E, 2026-09-27): every bound rough-country region (type-2 cells, upl_group >= 40000) is
pre-raised toward its peak envelope by the same q0 = UPL_Q0[2] = 0.75 and carved for the same T (--upl-t 2:25), so
every kind reads as plateau-and-canyon country. The author ruled: calibrate the pre-raise and the run time PER REGION
KIND on windows before the nine-sheet rollout -- the plateau kinds keep 25 Myr / 0.75; "hill and valley" and "rolling"
take a smaller pre-raise and a longer run (fully dissected hill country); the in-between kinds in between.

The change:
  * REGION_KIND_DISSECTION = {kind: (q0, T_myr)} (every kind 0.75 / 25 by default = v24's type-2 values with the chains'
    --upl-t 2:25); --region-kind-set "KIND:Q0:T,KIND:Q0:T" overrides it per kind (kind names may hold spaces and '/').
  * --region-kinds <bindings json>: each bound region's kind from the bindings (regions[<id>].kind), the region index ->
    bindings id from the field table (uplands_v9.regions_v16.regions: index, upl_group = 40000 + index) or, where the
    table has none, the bindings' regions of the sheet in file order (Stage C v16's enumeration). A region whose
    bindings give province_kinds takes each province's kind by its nearest core cell, the values blended over Stage C's
    kind-fraction scale (c1_rough_regions_v2.FRAC_SMOOTH_KM), exactly as Stage C blends the kind fractions.
  * the type-2 pre-raise takes the per-cell q0 (the shape term and the noise unchanged); the transient clock takes the
    per-cell T (ft = T / T_run, T_run = max_steps x dt; the tiles >= 90% upland still run --upland-steps with their
    clock rescaled); plateau lones and hills on a region follow their nearest upland cell's clock, as before. R95 lone
    clusters (groups 10000+), fjords, islands and canyon plateaus are unchanged.
  * the tile signature: a tile whose bbox a non-default region-kind cell reaches (its own cells; the plateau-under-a-lone
    mean's reach; plateau stamps on its clock) gains "|rk25:<region=q0:T;...>"; every other tile keeps v24's signature
    and resumes.
  * report region_kinds_v25: the mapping, the table, per region (id, index, group, kind, q0, T, time factor, px, the
    non-default px, province blend) and its final measures (cells / hills: mean rel err, e99, within 5 m of the ceiling
    and of upl_peak).

    python make_mountain_lem_v25.py [--src scripts/l3_mountain_lem_v24.py] [--out scripts/l3_mountain_lem_v25.py]
"""
import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent

HEAD_OLD = "\"\"\"\n"
HEAD_NEW = ("\"\"\"\n"
            "v25 (2026-09-27, agent_E; R104-3 / ADQ-131 a): --region-kinds <bindings json> -- the transient uplands' pre-raise\n"
            "fraction q0 and run time T PER REGION KIND for the bound rough-country regions (type-2 cells of upl_group >= 40000):\n"
            "each region's kind (and each province's, where the bindings give province_kinds, blended as Stage C blends the kind\n"
            "fractions) sets (q0, T) from REGION_KIND_DISSECTION (every kind 0.75 / 25 Myr by default = v24 with --upl-t 2:25;\n"
            "--region-kind-set \"KIND:Q0:T,...\" overrides). The per-cell T replaces the type clock of those cells (plateau lones\n"
            "and hills on them follow their nearest upland cell, as before); R95 lone clusters (10000+), fjords, islands and canyon\n"
            "plateaus are unchanged. Tiles a non-default kind setting reaches carry \"|rk25:...\" in their signature (the rest keep\n"
            "v24's and resume). Report region_kinds_v25. Flag off == v24 bit-exact; flag on with the default table == v24 bit-exact.\n")

REPL = [
    # 1. the constants and the helpers
    ("REGION_G0_V21 = 40000                      # the bound regions' fit groups (Stage C v16+ REGION_GROUP0): report only\n",
     '''REGION_G0_V21 = 40000                      # the bound regions' fit groups (Stage C v16+ REGION_GROUP0): report only
# v25 (R104-3, ADQ-131 a): the transient uplands' dissection PER REGION KIND (--region-kinds): kind -> (q0 = the pre-raise
# fraction of the way from the record to upl_peak, T = the run time, Myr) for the bound regions' type-2 cells. Every kind
# defaults to v24's type-2 values (UPL_Q0[2] = 0.75 and the chains' --upl-t 2:25), so the flag on with this table is v24
# bit-exact; the calibrated values go on the command line (--region-kind-set) until the author picks them.
REGION_KIND_DISSECTION = {
    "raised plateau / canyonlands": (0.75, 25.0),
    "high plateau canyon and valley": (0.75, 25.0),
    "raised plateau": (0.75, 25.0),
    "raised ridge and hill": (0.75, 25.0),
    "canyon and hill": (0.75, 25.0),
    "hill and valley": (0.75, 25.0),
    "rolling": (0.75, 25.0),
}


def parse_region_kind_set(spec, table):
    """v25: --region-kind-set "KIND:Q0:T,KIND:Q0:T" over the kind table (a kind name may hold spaces and '/')."""
    t = {k_: (float(v_[0]), float(v_[1])) for k_, v_ in table.items()}
    for item in [s_.strip() for s_ in (spec or "").split(",") if s_.strip()]:
        parts = item.rsplit(":", 2)
        if len(parts) != 3:
            raise SystemExit(f"REFUSED v25: --region-kind-set item {item!r} is not KIND:Q0:T")
        k_ = parts[0].strip()
        try:
            q_, T_ = float(parts[1]), float(parts[2])
        except ValueError:
            raise SystemExit(f"REFUSED v25: --region-kind-set item {item!r}: Q0 and T must be numbers")
        if k_ not in t:
            raise SystemExit(f"REFUSED v25: unknown region kind {k_!r} (known: {sorted(t)})")
        if not (0.0 <= q_ <= 1.0) or not (T_ > 0.0):
            raise SystemExit(f"REFUSED v25: {k_!r}: Q0 must lie in [0, 1] and T > 0 (got {q_}, {T_})")
        t[k_] = (q_, T_)
    return t


def region_province_blend(slug, provs, prov_kinds, kind, kt, ledger, y0w, x0w, H, W, cache):
    """v25: the per-cell (q0, T) of a region whose provinces carry their own kinds: every cell takes the kind of the nearest
    core cell of the region's provinces and the values are blended over Stage C's kind-fraction scale, exactly as
    c1_rough_regions_v2.membership blends the kind fractions (the 1/Q grid, the membership bbox = the cores' bbox + the
    largest reach, FRAC_SMOOTH_KM, an order-1 map to native). Returns (q0, T) on the run's window (NaN outside the bbox)."""
    import c1_rough_provinces_v1 as RP
    import c1_rough_regions_v2 as RR
    if "PV" not in cache:
        cache["PV"] = RP.recompute(slug, ledger)
        if cache["PV"]["max_rel_err"] > 0.005 or not cache["PV"]["same_method"]:
            raise SystemExit(f"REFUSED v25: the recomputed provinces do not match the ledger (max rel err {cache['PV']['max_rel_err']})")
    PV = cache["PV"]
    Q, dy, dx = PV["Q"], PV["dy"], PV["dx"]
    labq, coreq = PV["labq"], PV["coreq"]
    Hn, Wn = PV["lab"].shape
    Hq, Wq = labq.shape
    lab_of = {}
    for pid in provs:
        if pid not in PV["patches"]:
            raise SystemExit(f"REFUSED v25: province {pid} is not in the ledger")
        lab_of[pid] = int(PV["patches"][pid]["label"])
    qf = np.full((H, W), np.nan); Tf = np.full((H, W), np.nan)
    core_q = coreq & np.isin(labq, list(lab_of.values()))
    if not core_q.any():
        return qf, Tf
    ys, xs = np.nonzero(core_q)
    my, mx = int(np.ceil(RR.REACH_MAX_KM / (dy * Q))) + 3, int(np.ceil(RR.REACH_MAX_KM / (dx * Q))) + 3
    qy0, qy1 = max(0, ys.min() - my), min(Hq, ys.max() + 1 + my)
    qx0, qx1 = max(0, xs.min() - mx), min(Wq, xs.max() + 1 + mx)
    y0, y1, x0, x1 = qy0 * Q, min(Hn, qy1 * Q), qx0 * Q, min(Wn, qx1 * Q)
    srcq = core_q[qy0:qy1, qx0:qx1]
    _, (jy, jx) = ndimage.distance_transform_edt(~srcq, return_indices=True)
    nearlab = labq[qy0:qy1, qx0:qx1][jy, jx]
    q0k, Tk = kt[kind]
    qq = np.full(srcq.shape, q0k); TT = np.full(srcq.shape, Tk)
    for pid, kk in prov_kinds.items():
        sel = nearlab == lab_of[pid]
        qq[sel] = kt[kk][0]; TT[sel] = kt[kk][1]
    sg = (RR.FRAC_SMOOTH_KM / (dy * Q), RR.FRAC_SMOOTH_KM / (dx * Q))
    qq = ndimage.gaussian_filter(qq, sg, mode="nearest"); TT = ndimage.gaussian_filter(TT, sg, mode="nearest")
    a0, a1 = max(y0, y0w), min(y1, y0w + H); b0, b1 = max(x0, x0w), min(x1, x0w + W)
    if a0 >= a1 or b0 >= b1:
        return qf, Tf
    YY, XX = np.meshgrid((np.arange(a0, a1) - y0 + 0.5) / Q - 0.5, (np.arange(b0, b1) - x0 + 0.5) / Q - 0.5, indexing="ij")
    qf[a0 - y0w:a1 - y0w, b0 - x0w:b1 - x0w] = ndimage.map_coordinates(qq, [YY, XX], order=1, mode="nearest")
    Tf[a0 - y0w:a1 - y0w, b0 - x0w:b1 - x0w] = ndimage.map_coordinates(TT, [YY, XX], order=1, mode="nearest")
    return qf, Tf


def region_kinds_setup(a, slug, table, ugrp, upl, UM, T_my, T_run, step, y0w, x0w):
    """v25 (--region-kinds): the per-cell pre-raise fraction and run time of the bound regions' type-2 cells by their kind.
    Returns q0 (float32, H x W; UPL_Q0[2] elsewhere), T (float32, H x W; T_my[2] elsewhere), the region cells, the cells
    that differ from v24, the cells whose tile inputs they reach (or None), the tile-signature suffix and the report."""
    H, W = ugrp.shape
    kt = parse_region_kind_set(a.region_kind_set, REGION_KIND_DISSECTION)
    B = json.loads(Path(a.region_kinds).read_text(encoding="utf-8"))
    breg = B.get("regions") or {}
    r16 = (table.get("uplands_v9") or {}).get("regions_v16") or {}
    if r16.get("regions"):
        g0 = int(r16.get("group0", REGION_G0_V21))
        idx2 = {int(r_["index"]): dict(id=r_["region"], group=int(r_["upl_group"]), kind_field=r_.get("kind")) for r_ in r16["regions"]}
        src = "the field table uplands_v9.regions_v16.regions (index -> region id; upl_group = group0 + index)"
    else:
        g0 = REGION_G0_V21
        ids_ = [k_ for k_, r_ in breg.items() if r_.get("sheet") == slug]
        idx2 = {i_: dict(id=k_, group=g0 + i_, kind_field=None) for i_, k_ in enumerate(ids_, 1)}
        src = "derived: the bindings' regions of this sheet in file order, index = position from 1, upl_group = 40000 + index (Stage C v16's enumeration)"
    q0d, Td = float(UPL_Q0[2]), float(T_my[2])
    q0c = np.full((H, W), q0d, np.float32); Tc = np.full((H, W), Td, np.float32)
    RC = UM & (upl == 2) & (ugrp >= g0)
    known = sorted({v_["group"] for v_ in idx2.values()})
    stray = np.unique(ugrp[RC & ~np.isin(ugrp, known)])
    if stray.size:
        raise SystemExit(f"REFUSED v25: region groups {stray.tolist()} of the field have no region in the mapping ({src})")
    ledger = r16.get("ledger")
    cache = {}; rows = []; warn = []; sig_parts = []
    for i_, inf_ in sorted(idx2.items()):
        rid_ = inf_["id"]
        if rid_ not in breg:
            raise SystemExit(f"REFUSED v25: region {rid_} (index {i_}) is not in {a.region_kinds}")
        br_ = breg[rid_]; kind = br_["kind"]
        if kind not in kt:
            raise SystemExit(f"REFUSED v25: {rid_}: kind {kind!r} has no dissection setting (known: {sorted(kt)})")
        if inf_["kind_field"] is not None and inf_["kind_field"] != kind:
            warn.append(f"{rid_}: the field was built with kind {inf_['kind_field']!r}, the bindings give {kind!r} (the bindings' kind is used)")
        pk = dict(br_.get("province_kinds") or {})
        for pid_, kk_ in pk.items():
            if kk_ not in kt:
                raise SystemExit(f"REFUSED v25: {rid_}: province {pid_} kind {kk_!r} has no dissection setting")
        q0k, Tk = kt[kind]
        if Tk > T_run:
            warn.append(f"{rid_}: T {Tk} Myr exceeds the run's clock (max_steps x dt = {T_run} Myr): time factor {Tk / T_run:.3f} > 1")
        cells = RC & (ugrp == inf_["group"])
        row = dict(region=rid_, index=int(i_), group=int(inf_["group"]), kind=kind, q0=q0k, T_myr=Tk, time_factor=round(Tk / T_run, 5), px=int(cells.sum()))
        if pk:
            row["province_kinds"] = {p_: dict(kind=k_, q0=kt[k_][0], T_myr=kt[k_][1]) for p_, k_ in pk.items()}
        blend_ = False
        if cells.any():
            q0c[cells] = q0k; Tc[cells] = Tk
            if pk and any(kt[k_] != (q0k, Tk) for k_ in pk.values()):
                import c1_rough_regions_v2 as RR
                provs_ = [p_ if isinstance(p_, str) else p_["id"] for p_ in br_["provinces"]]
                qf_, Tf_ = region_province_blend(slug, provs_, pk, kind, kt, ledger, y0w, x0w, H, W, cache)
                ok_ = cells & np.isfinite(qf_)
                q0c[ok_] = qf_[ok_]; Tc[ok_] = Tf_[ok_]
                blend_ = True
                row["province_blend"] = dict(px=int(ok_.sum()), frac_smooth_km=RR.FRAC_SMOOTH_KM,
                                             q0_p10_p50_p90=[round(float(np.percentile(q0c[cells], q_)), 4) for q_ in (10, 50, 90)],
                                             T_p10_p50_p90=[round(float(np.percentile(Tc[cells], q_)), 3) for q_ in (10, 50, 90)])
                del qf_, Tf_, ok_
        nd_ = cells & ((q0c != np.float32(q0d)) | (Tc != np.float32(Td)))
        row["px_non_default"] = int(nd_.sum())
        if nd_.any():
            sig_parts.append(f"{rid_}={q0k}:{Tk}" + ((":pk[" + ",".join(f"{p_}={kt[k_][0]}:{kt[k_][1]}" for p_, k_ in sorted(pk.items())) + f"]{row['province_blend']['frac_smooth_km']}") if blend_ else ""))
        rows.append(row)
        del cells, nd_
    nd = RC & ((q0c != np.float32(q0d)) | (Tc != np.float32(Td)))
    aff = None; rk_sig = ""; reach = None
    if nd.any():
        # the tiles' inputs a non-default cell reaches: its own start / clock and the plateau-under-a-lone mean (bgp,
        # gaussian LONE_BG_KM truncated at 4 sd) that sets the start of the plateau lones and hills near it; the plateau
        # stamps on its clock are added where their clock is taken
        reach = int(4.0 * max(1.0, LONE_BG_KM / step) + 0.5) + 2
        aff = ndimage.maximum_filter(nd.astype(np.uint8), size=2 * reach + 1) > 0
        rk_sig = "|rk25:" + ";".join(sorted(sig_parts))
    rep = dict(enabled=True, applied=True, bindings=str(a.region_kinds), kind_set=a.region_kind_set or None, mapping=src, group0=g0,
               table={k_: dict(q0=v_[0], T_myr=v_[1]) for k_, v_ in kt.items()}, v24_type2=dict(q0=q0d, T_myr=Td), T_run_myr=T_run,
               px=int(RC.sum()), px_non_default=int(nd.sum()), signature=rk_sig or None, signature_reach_px=reach, warnings=warn, regions=rows)
    print("v25 region kinds:", dict(mapping=src.split(" (")[0], px=rep["px"], px_non_default=rep["px_non_default"],
                                    regions=[(r_["region"], r_["kind"], r_["q0"], r_["T_myr"], r_["px"]) for r_ in rows if r_["px"]]), flush=True)
    for w_ in warn:
        print("WARNING v25:", w_, flush=True)
    return q0c, Tc, RC, nd, aff, rk_sig, rep
'''),
    # 2. the flags
    ("    a = ap.parse_args()\n",
     "    ap.add_argument(\"--region-kinds\", default=None, help=\"v25 (R104-3, ADQ-131 a): the rough-region bindings json; the bound regions' transient pre-raise q0 and run time T by region kind (REGION_KIND_DISSECTION; off = v24)\")\n"
     "    ap.add_argument(\"--region-kind-set\", default=\"\", help=\"v25: per-kind overrides KIND:Q0:T[,KIND:Q0:T...], e.g. 'hill and valley:0.45:40,rolling:0.35:45' (needs --region-kinds)\")\n"
     "    a = ap.parse_args()\n"
     "    if a.region_kind_set and not a.region_kinds:\n"
     "        raise SystemExit(\"REFUSED v25: --region-kind-set needs --region-kinds <bindings json>\")\n"
     "    if a.region_kinds:\n"
     "        parse_region_kind_set(a.region_kind_set, REGION_KIND_DISSECTION)     # v25: refuse a bad table before any work\n"),
    # 3. the state
    ("    upl_tr = None; tr_report = None; zs_fit = None; lab_l0 = None; plateau_lones = None; canyon_rep = None\n",
     "    upl_tr = None; tr_report = None; zs_fit = None; lab_l0 = None; plateau_lones = None; canyon_rep = None\n"
     "    rk_q0 = None; rk_T = None; rk_cells = None; rk_nd = None; rk_aff = None; rk_sig = ''   # v25 (--region-kinds)\n"
     "    rk_rep = dict(enabled=True, applied=False) if a.region_kinds else None\n"),
    # 4. the per-cell table, once the type clocks are known
    ("                k_, v_ = kv_.split(':'); T_my[int(k_)] = float(v_)\n",
     "                k_, v_ = kv_.split(':'); T_my[int(k_)] = float(v_)\n"
     "            if a.region_kinds:\n"
     "                # v25 (R104-3, ADQ-131 a): the bound regions' pre-raise q0 and run time T by region kind (per cell)\n"
     "                rk_q0, rk_T, rk_cells, rk_nd, rk_aff, rk_sig, rk_rep = region_kinds_setup(a, slug, table, ugrp, upl, UM, T_my, T_run, step, y0w, x0w)\n"),
    # 5. the pre-raise
    ("                    pre[mt] = zs[mt] + np.maximum(upeak[mt] - zs[mt], 0.0) * np.clip(UPL_Q0[tcode] + UPL_QA * (shape_[mt] - 1.0) + un_[mt], 0.0, 1.0)\n",
     "                    q0_ = UPL_Q0[tcode] if rk_q0 is None else rk_q0[mt]     # v25: the bound regions' pre-raise fraction by kind\n"
     "                    pre[mt] = zs[mt] + np.maximum(upeak[mt] - zs[mt], 0.0) * np.clip(q0_ + UPL_QA * (shape_[mt] - 1.0) + un_[mt], 0.0, 1.0)\n"
     "                    del q0_\n"),
    # 6. the clock
    ("                ft[UM & (upl == tcode)] = Tm / T_run\n",
     "                ft[UM & (upl == tcode)] = Tm / T_run\n"
     "            if rk_T is not None:\n"
     "                ft[rk_cells] = rk_T[rk_cells].astype(np.float64) / T_run     # v25: the bound regions' run time by kind (per cell)\n"
     "                rk_q0 = None; rk_T = None\n"),
    # 7. the plateau stamps on a non-default clock reach the tile signature
    ("                ft[lone_lm] = np.maximum(ft[lone_lm], LONE_T_MIN_MYR / T_run)\n                del ny_, nx_\n",
     "                ft[lone_lm] = np.maximum(ft[lone_lm], LONE_T_MIN_MYR / T_run)\n"
     "                if rk_aff is not None:     # v25: a plateau stamp on the clock of a non-default region-kind cell\n"
     "                    rk_aff[lm] |= rk_nd[ny_[lm], nx_[lm]]\n"
     "                del ny_, nx_\n"),
    # 8. the tile signature
    ("        if ps_mod is None:\n            return sig\n        y0_, y1_, x0_, x1_ = tiles[ti_]['bbox']\n        return sig + ps_sig if ps_mod[y0_:y1_, x0_:x1_].any() else sig\n",
     "        y0_, y1_, x0_, x1_ = tiles[ti_]['bbox']\n"
     "        s_ = sig if ps_mod is None else (sig + ps_sig if ps_mod[y0_:y1_, x0_:x1_].any() else sig)\n"
     "        if rk_aff is not None and rk_aff[y0_:y1_, x0_:x1_].any():\n"
     "            s_ = s_ + rk_sig      # v25: a tile whose start or clock a non-default region-kind setting reaches re-rolls\n"
     "        return s_\n"),
    # 9. the final measures per region
    ("    report = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()), tag=a.tag,\n",
     '''    if rk_rep is not None and rk_rep.get('applied'):
        # v25: the final surface per bound region (read-only): cells and hill cells -- the mean error against upl_mean,
        # the e99 of (z - upl_mean) / (upl_peak - upl_mean) above the mean, within 5 m of the driver's ceiling / of upl_peak
        for row_ in rk_rep['regions']:
            sel_ = dom & (upl == 2) & (ugrp == row_['group'])
            if not sel_.any():
                continue
            fin25_ = {}
            for nm_, s2_ in (('cells', sel_), ('hills', sel_ & (cls == 6))):
                if not s2_.any():
                    continue
                zf_ = z[s2_].astype(np.float64); tm_ = umean[s2_].astype(np.float64); tp_ = upeak[s2_].astype(np.float64)
                cf_ = np.where(np.isfinite(ceil[s2_]), ceil[s2_], np.inf); mg_ = np.maximum(tp_ - tm_, 1e-3); ab_ = zf_ > tm_
                fin25_[nm_] = dict(px=int(s2_.sum()), mean_rel_err=round(abs(float(zf_.mean()) - float(tm_.mean())) / max(float(tm_.mean()), 1.0), 4),
                                   e99=round(float(np.percentile(((zf_ - tm_) / mg_)[ab_], 99)), 3) if ab_.any() else None,
                                   within5_ceiling=round(float((zf_ >= cf_ - 5.0).mean()), 4), within5_field_peak=round(float((zf_ >= tp_ - 5.0).mean()), 4))
            row_['final'] = fin25_
        print('v25 region kinds (final):', {r_['region']: r_.get('final') for r_ in rk_rep['regions'] if r_.get('final')}, flush=True)
    report = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()), tag=a.tag,
'''),
    # 10. the report key
    ("upland_u_headroom_v21=uhr_rep, upland_peak_fit_v21=upf_rep, gates=g,",
     "upland_u_headroom_v21=uhr_rep, upland_peak_fit_v21=upf_rep, **({'region_kinds_v25': rk_rep} if a.region_kinds else {}), gates=g,"),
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
    ap.add_argument("--src", default=str(SCRIPTS / "l3_mountain_lem_v24.py"))
    ap.add_argument("--out", default=str(SCRIPTS / "l3_mountain_lem_v25.py"))
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    text = src.read_text(encoding="utf-8")
    assert text.startswith("#!/usr/bin/env python3\n\"\"\"\n"), "unexpected head"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_text, encoding="utf-8", newline="\n")
    print(f"wrote {out} from {src}")


if __name__ == "__main__":
    main()
