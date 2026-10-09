import io, os, shutil, ast
os.chdir(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
src = 'v3_new_world/modeling/scripts/c1_l4_ocean_repointed_v5.py'
dst = 'v3_new_world/modeling/scripts/c1_l4_ocean_repointed_v6.py'
shutil.copy(src, dst)
s = io.open(dst, encoding='utf-8').read()

def rep(old, new):
    global s
    assert old in s, "NOT FOUND: " + old[:90]
    s = s.replace(old, new, 1)

rep('the v20 solver RE-POINTED at the new map, v5 (ADQ-36; hold RELEASED R62).',
    'the v20 solver RE-POINTED at the new map, v6 (hold RELEASED R62).\n\n'
    'v6 (R63) REMOVES AN ARTIFICIAL ZERO-CIRCUMPOLAR CONSTRAINT. The first v5\n'
    'solve returned psi = 0.000 Sv, spread 0.000, along the entire north-pole\n'
    'row: the net eastward transport across every meridian was EXACTLY zero.\n'
    'Cause: the pole row (89.86 N) is ocean but |cos lat| <= COS_SAFE excludes it\n'
    'from the unknowns, so it sat at psi = 0 -- the SAME value as the south\n'
    'gauge. Two boundaries at one psi carry no net flow between them, so the\n'
    'pole-to-pole transport, i.e. the ACC, was forced to zero by construction.\n'
    'The 258 sub-floor landmasses (< MIN_ISLAND_CELLS) were likewise pinned to\n'
    'psi = 0 WITH the gauge. The legacy l4_ocean_v20_islands.py has both.\n'
    'v6 gives the polar hole and EVERY landmass its own free constant and\n'
    'island-rule row; only the body containing the south pole is the gauge.')

rep('GEN = GEN_ROOT / f"l4_ocean_20260922_v5_{tag}"',
    'GEN = GEN_ROOT / f"l4_ocean_20260922_v6_{tag}"')

# ---- bodies = land + the unusable polar hole; every body but the gauge free
old_lab = s[s.index('    lab, n = ndimage.label(land, structure=np.ones((3, 3)))'):
            s.index('    land_frac = land.mean(axis=1)')]
new_lab = '''    # ---- R63: BODIES are land PLUS the unusable polar ocean rows ----------
    # The pole rows cannot be unknowns (|cos lat| <= COS_SAFE), but leaving
    # them at psi = 0 made them part of the gauge. As their own body they take
    # a free constant set by a circulation constraint, which is the standard
    # regularisation of the coordinate singularity.
    polar_hole = ocean & ~(np.abs(cosp) > COS_SAFE)[:, None]
    body = land | polar_hole
    lab, n = ndimage.label(body, structure=np.ones((3, 3)))
    for i in range(MR):
        a, bb = lab[i, 0], lab[i, -1]
        if a and bb and a != bb:
            lab[lab == bb] = a
    ids, counts = np.unique(lab[lab > 0], return_counts=True)
    GAUGE = int(lab[MR - 1, 0])        # the body containing the south pole
    cent = {k: LATm[np.where(lab == k)[0]].mean() for k in ids}
    # R63: NO landmass is pinned with the gauge any more. MIN_ISLAND_CELLS is
    # retained only as a reporting threshold.
    islands = [int(k) for k in ids if k != GAUGE]
    isl_index = {k: i for i, k in enumerate(islands)}
    n_sub = int(sum(1 for k, c in zip(ids, counts) if c < MIN_ISLAND_CELLS))
    NPOLE = int(lab[0, 0]) if polar_hole[0].any() else None
    print(f"{len(ids)} bodies ({n_sub} below the old {MIN_ISLAND_CELLS}-cell "
          f"floor, now FREE); gauge = body {GAUGE} (south pole); north polar "
          f"hole = body {NPOLE}; {len(islands)} island constants")

'''
s = s.replace(old_lab, new_lab, 1)

rep('    bnd = usable & ndimage.binary_dilation(land, np.ones((3, 3)))',
    '    bnd = usable & ndimage.binary_dilation(body, np.ones((3, 3)))   # R63')

# ---- ACC diagnostic: net circumpolar + gate by MIN WIDTH
old_acc = s[s.index('    # ---- ACC: meridional sections from the gauge'):
            s.index('    # ---- gyres: flow across a zonal ocean segment')]
new_acc = '''    # ---- ACC (R63). Two definitions, both physically defined:
    # (1) NET CIRCUMPOLAR TRANSPORT = psi(north polar body) - psi(gauge): the
    #     net eastward flow across ANY complete pole-to-pole meridian.
    # (2) the GATE: meridional sections from the south cap north to the first
    #     landmass, taken across 329-349 E where R47 located the southern
    #     corridor (~1,480 km near 339 E). The gate is the NARROWEST section.
    #     An earlier diagnostic took the minimum |transport| instead, which
    #     simply finds a longitude whose bounding body has psi near zero and
    #     reported an 8,307 km "channel" -- withdrawn.
    net_circ = (float(v[n_oc + isl_index[NPOLE]] / SV)
                if NPOLE in isl_index else 0.0)
    print(f"  NET CIRCUMPOLAR (pole-to-pole) transport: {net_circ:+.1f} Sv")

    def acc_section(c):
        col = lab[:, c]
        i = MR - 1
        while i >= 0 and col[i] == GAUGE:
            i -= 1
        if i < 0 or land[i, c]:
            return None
        i_s = i
        while i >= 0 and not land[i, c]:
            i -= 1
        if i < 0:
            return None
        k = int(lab[i, c])
        val = float(v[n_oc + isl_index[k]] / SV) if k in isl_index else 0.0
        return dict(lon=round(float(lon_s[c]), 2),
                    width_km=round((i_s - i) * dy / 1000.0, 0),
                    north_land_lat=round(float(LATm[i]), 2),
                    bounding_body=k, transport_Sv=round(val, 2))
    gate_cols = [c for c in range(MC) if 329.0 <= lon_s[c] <= 349.0]
    acc_secs = [x for x in (acc_section(c) for c in gate_cols) if x]
    acc_gate = min(acc_secs, key=lambda x: x["width_km"]) if acc_secs else None
    if acc_gate:
        print(f"  ACC gate (narrowest 329-349E): {acc_gate['transport_Sv']:+.1f} "
              f"Sv at {acc_gate['lon']:.1f}E, {acc_gate['width_km']:.0f} km wide")

'''
s = s.replace(old_acc, new_acc, 1)

# ---- gyres: de-dup on a circle using the actual column sets
rep('''                best.append((tr, float(LATm[i]), float(lon_s[seg[0]]),
                             float(lon_s[seg[-1]])))''',
    '''                best.append((tr, float(LATm[i]), float(lon_s[seg[0]]),
                             float(lon_s[seg[-1]]), frozenset(seg.tolist())))''')
rep('''        kept = []
        for b in best:
            if all(not (b[2] <= k[3] and k[2] <= b[3]) for k in kept):
                kept.append(b)
            if len(kept) == 4:
                break
        gyres[name] = [dict(transport_Sv=round(t, 1), lat=round(la, 1),
                            lon_from=round(l0, 1), lon_to=round(l1, 1))
                       for t, la, l0, l1 in kept]''',
    '''        # R63: overlap tested on the actual column SETS, so segments that wrap
        # past 360 are de-duplicated too (v5 listed one gyre three times).
        kept = []
        for b in best:
            if all(not (b[4] & k[4]) for k in kept):
                kept.append(b)
            if len(kept) == 4:
                break
        gyres[name] = [dict(transport_Sv=round(t, 1), lat=round(la, 1),
                            lon_from=round(l0, 1), lon_to=round(l1, 1))
                       for t, la, l0, l1, _ in kept]''')

rep('"producer": "c1_l4_ocean_repointed_v5.py"', '"producer": "c1_l4_ocean_repointed_v6.py"')
rep('"acc_gate": acc_gate, "acc_sections": acc_secs,',
    '"net_circumpolar_Sv": net_circ, "acc_gate": acc_gate, "acc_sections": acc_secs,\n'
    '           "bodies": {"total": int(len(ids)), "below_old_floor_now_free": n_sub,\n'
    '                      "gauge": GAUGE, "north_polar_hole": NPOLE},')
rep('"units": "SI", "producer_version": 5},', '"units": "SI", "producer_version": 6},')
rep('''           "known_open": ["F05 no f/H topographic steering - cannot test the "
                          "ridge isobath mechanism",
                          "sub-floor landmasses (<40 cells) are pinned psi=0 "
                          "with the gauge (legacy behaviour)",
                          "resolution sensitivity not yet run"]}''',
    '''           "known_open": ["F05 no f/H topographic steering - cannot test the "
                          "ridge isobath mechanism",
                          "resolution sensitivity not yet run"],
           "fixed_in_v6": ["north polar hole was pinned psi=0 with the gauge, "
                           "forcing zero net circumpolar transport",
                           "sub-floor landmasses were pinned psi=0 with the "
                           "gauge"]}''')
io.open(dst, 'w', encoding='utf-8').write(s)
ast.parse(s)
print("port v6 written and parses")
