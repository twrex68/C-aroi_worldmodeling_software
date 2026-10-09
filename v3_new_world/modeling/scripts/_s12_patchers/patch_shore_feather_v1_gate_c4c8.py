from pathlib import Path
p = Path("cearoi_shore_feather_v1.py")
s = p.read_text(encoding="utf-8")
a = s.index("        # ---- topology gate")
b = s.index("        nv = int(viol.sum())")
new_gate = '''        # ---- topology gate, under BOTH 8- and 4-connectivity (a diagonal pinch is a feature change under one
        # of them). Localised: a violation marks only the pixels that caused it.
        nbody = np.where(new_water, np.where(water, body, nb), 0).astype(body.dtype)
        viol = np.zeros_like(land)
        gstats = {}
        for cname, conn in (("c8", S8), ("c4", S4)):
            v_, st_ = _gate(water, new_water, body, nb, nbody, land_lab[cname], land_near[cname], wstruct0[cname], conn)
            viol |= v_
            gstats[cname] = st_
        gained_w = new_water & ~water
        lost_w = water & ~new_water
'''
s = s[:a] + new_gate + s[b:]
s = s.replace('''        log(f"  round {rnd}: changed {int((gained_w | lost_w).sum()):,} px (+water {int(gained_w.sum()):,} / "
            f"-water {int(lost_w.sum()):,}); violations {nv} (ponds {ponds.size}, islets {islets.size}, "
            f"bodies {len(bad_b)}, land comps {len(bad_l)})")''',
'''        log(f"  round {rnd}: changed {int((gained_w | lost_w).sum()):,} px (+water {int(gained_w.sum()):,} / "
            f"-water {int(lost_w.sum()):,}); violations {nv} {gstats}")''')
s = s.replace('''        rep.setdefault("rounds_log", []).append(dict(round=rnd, violations_px=nv, ponds=int(ponds.size),
                                                     islets=int(islets.size), bad_bodies=len(bad_b),
                                                     bad_land_comps=len(bad_l)))''',
'''        rep.setdefault("rounds_log", []).append(dict(round=rnd, violations_px=nv, **gstats))''')
# original structures, per connectivity; land labels + nearest-land ids need iL
s = s.replace('''    dW, iL = ndimage.distance_transform_edt(water, sampling=(dy, dx), return_indices=True)
    nl_lab, n_land = ndimage.label(land, S8)
    nl = nl_lab[iL[0], iL[1]]                      # nearest land component (own for land px)
    del iL''',
'''    dW, iL = ndimage.distance_transform_edt(water, sampling=(dy, dx), return_indices=True)
    nl_lab, n_land = ndimage.label(land, S8)
    nl = nl_lab[iL[0], iL[1]]                      # nearest land component (own for land px)
    nl4_lab, _ = ndimage.label(land, S4)
    land_lab = {"c8": nl_lab, "c4": nl4_lab}
    land_near = {"c8": nl, "c4": nl4_lab[iL[0], iL[1]]}
    del iL''')
s = s.replace('''    wl0, _ = ndimage.label(water, S8)
    wb_n0, wb_multi0, _ = _comp_structure(wl0, body, water)
    del wl0
''', '''    wstruct0 = {}
    for cname, conn in (("c8", S8), ("c4", S4)):
        wl0, _ = ndimage.label(water, conn)
        wstruct0[cname] = _comp_structure(wl0, body, water)[:2]
        del wl0
''')
s = s.replace("S8 = np.ones((3, 3), bool)\n", "S8 = np.ones((3, 3), bool)\nS4 = ndimage.generate_binary_structure(2, 1)\n")
helper = '''def _gate(water, new_water, body, nb, nbody, land_lab, land_near, wstruct0, conn):
    """One connectivity's topology check. Returns (violation pixels, counts)."""
    wb_n0, wb_multi0 = wstruct0
    viol = np.zeros(water.shape, bool)
    gained_w = new_water & ~water
    lost_w = water & ~new_water
    wl, _ = ndimage.label(new_water, conn)
    n_per_body, multi, comps_with_orig = _comp_structure(wl, body, water & new_water)
    ponds = np.setdiff1d(np.unique(wl[gained_w]), np.fromiter(comps_with_orig, np.int64, len(comps_with_orig)))
    if ponds.size:
        viol |= np.isin(wl, ponds)
    m = min(len(n_per_body), len(wb_n0))
    split_b = set(np.flatnonzero(n_per_body[:m] > wb_n0[:m]).tolist())
    erased_b = set(np.flatnonzero((n_per_body[:m] == 0) & (wb_n0[:m] > 0)).tolist())
    erased_b |= {int(i) + m for i in np.flatnonzero(wb_n0[m:])}
    merged_b = multi - wb_multi0
    for s_ in (split_b, erased_b, merged_b):
        s_.discard(0)
    if split_b:
        viol |= _minor_pieces(wl, body, water & new_water, split_b)
    if erased_b:
        viol |= np.isin(body, np.fromiter(erased_b, np.int64, len(erased_b)))
    if merged_b:
        viol |= _bridges(new_water, nbody) & gained_w
    del wl
    new_land = ~new_water
    land = ~water
    n_land = int(land_lab.max())
    ll, _ = ndimage.label(new_land, conn)
    n_per_lc, lmulti, lcomps_with_orig = _comp_structure(ll, land_lab, land & new_land)
    islets = np.setdiff1d(np.unique(ll[lost_w]), np.fromiter(lcomps_with_orig, np.int64, len(lcomps_with_orig)))
    if islets.size:
        viol |= np.isin(ll, islets)
    n_lc = np.zeros(n_land + 1, np.int64)
    k_ = min(len(n_per_lc), n_land + 1)
    n_lc[:k_] = n_per_lc[:k_]
    split_l = {int(b) + 1 for b in np.flatnonzero(n_lc[1:] > 1)}
    erased_l = {int(b) + 1 for b in np.flatnonzero(n_lc[1:] == 0)}
    merged_l = set(lmulti)
    merged_l.discard(0)
    if split_l:
        viol |= _minor_pieces(ll, land_lab, land & new_land, split_l)
    if erased_l:
        viol |= np.isin(land_lab, np.fromiter(erased_l, np.int64, len(erased_l)))
    if merged_l:
        viol |= _bridges(new_land, land_near) & lost_w
    del ll
    return viol, dict(ponds=int(ponds.size), islets=int(islets.size), split_bodies=len(split_b),
                      erased_bodies=len(erased_b), merged_bodies=len(merged_b), split_land=len(split_l),
                      erased_land=len(erased_l), merged_land=len(merged_l))


def feather(body,'''
s = s.replace("def feather(body,", helper, 1)
p.write_text(s, encoding="utf-8")
print("patched")
