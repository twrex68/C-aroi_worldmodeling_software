from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
dst = D / "c1_l8_route_sheet_v12.py"
assert not dst.exists()
s = (D / "c1_l8_route_sheet_v11.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


R('"""\nc1_l8_route_sheet_v11.py -- v10 with', '''"""
c1_l8_route_sheet_v12.py -- v11 + the RIFTLANDS HYDROLOGY the author specified (R80), LP only:
  "the majority of the rivers and streams coming out of the surrounding mountains should route around the riftlands due
  to the rim around it, a few penetrate in stunning falls near areas where the rim is lower/eroded, these are also the
  usual locations where there are passes allowing descent and ascent into and out of the riftlands without climbing gear
  needed, within the riftlands their should be two aquifer systems, and underground river/lake systems each penetrated
  by one of the sil crater canyons." + ADQ-51: Eterna + Noxa primary windows, Inferma and Arctinis secondary windows.
  * INTERIOR = the rift class (partition v16) filled. A 2-px WALL just outside it is removed from the flood domain, so
    neither the sea flood nor the interior flood can cross the rim. Outside water routes AROUND the Riftlands.
  * FALLS LIPS = pass-corridor / authored-pass pixels (class 9/7) touching the interior: the only openings. They are
    outlets of the outside flood, and each lip's receiver is re-pointed to its lowest interior neighbour, so their local
    catchments fall onto the floor.
  * The interior is flooded ONLY from the four crater WINDOWS (gate: interior entered only from inside). Every floor pixel
    drains to a window. Windows map to TWO AQUIFER SYSTEMS (R80_SYSTEMS); window terminals are aquifer export, not salt
    basins. No reservoirs inside the interior.
  * Wall pixels drain to their lowest outside neighbour (no water lost).
Other sheets: identical to v11.

c1_l8_route_sheet_v11.py -- v10 with''')
R('GEN = RF / f"l8_routing_20260923_v11_{a.tag}"', 'GEN = RF / f"l8_routing_20260923_v12_{a.tag}"')
R('A_SIG_KM2 = 100.0\n', '''A_SIG_KM2 = 100.0
R80_SYSTEMS = {"west (Noxa + Inferma)": ["Sil Noxa", "Sil Inferma"],
               "centre-east (Eterna + Arctinis)": ["Sil Eterna", "Sil Arctinis"]}
PASS_CLS = (7, 9)
''')
# ---- setup before the flood
R('''    # ---- 3. flood + receivers -----------------------------------------------------------
    t = time.time()
    outl = RT.outlets(land)
    F, parent, order, seen = RT.priority_flood(zc, land, outl, ring_block, lake > 0)''', '''    # ---- R80 Riftlands: interior, wall, falls lips, crater windows (LP only) ----------------
    interior = np.zeros((Hh, Ww), bool)
    wall = np.zeros((Hh, Ww), bool)
    lips = np.zeros((Hh, Ww), bool)
    windows = np.zeros((Hh, Ww), bool)
    win_sys = np.zeros((Hh, Ww), np.int8)
    rift_info = None
    if a.slug == "lp":
        clsP_ = Pz["cls"]
        interior = ndimage.binary_fill_holes((clsP_ == 10) & land)
        passes_ = np.isin(clsP_, PASS_CLS) & land & ~interior
        lips = passes_ & ndimage.binary_dilation(interior, np.ones((3, 3), bool))
        wall = ndimage.binary_dilation(interior, np.ones((3, 3), bool), iterations=2) & ~interior & land & ~passes_
        crs = json.loads(SG.elev_path(a.slug).with_suffix(".json").read_text(encoding="utf-8"))["craters"]
        cmap = {}
        for si, (sname, members) in enumerate(R80_SYSTEMS.items(), 1):
            for c_ in crs:
                if c_["name"] in members:
                    wy0, wx0, wy1, wx1 = c_["window"]
                    blk = np.zeros((Hh, Ww), bool); blk[wy0:wy1 + 1, wx0:wx1 + 1] = True
                    blk &= interior & (z <= np.percentile(z[wy0:wy1 + 1, wx0:wx1 + 1], 25))
                    windows |= blk
                    win_sys[blk] = si
                    cmap[c_["name"]] = dict(system=sname, px=int(blk.sum()))
        lip_lab, n_lips = ndimage.label(lips, np.ones((3, 3), bool))
        rift_info = dict(interior_px=int(interior.sum()), wall_px=int(wall.sum()), n_falls=int(n_lips), windows=cmap)
        print(f"  R80 Riftlands: interior {int(interior.sum()):,} px; wall {int(wall.sum()):,} px; {n_lips} falls lips "
              f"({int(lips.sum())} px); windows {cmap}")
    dom = land & ~wall
    gate_c = ring_block | interior
    inside_c = (lake > 0) | interior

    # ---- 3. flood + receivers -----------------------------------------------------------
    t = time.time()
    outl = (RT.outlets(land) & ~interior & ~wall) | windows | lips
    F, parent, order, seen = RT.priority_flood(zc, dom, outl, gate_c, inside_c)''')
R('''    rcv = RT.receivers(F, parent, land, outl, dyk, dxk)
    unreached = int((land.ravel() & ~seen).sum())''', '''    rcv = RT.receivers(F, parent, dom, outl, dyk, dxk)
    unreached = int((dom.ravel() & ~seen).sum())''')
R('''    dep = land & np.isfinite(Ff) & (Ff > zc + 0.01)''', '''    dep = land & np.isfinite(Ff) & (Ff > zc + 0.01) & ~interior & ~wall''')
R('''    excl = (lab > 0) | (lake > 0) | ring_block | port_zone | course_px''', '''    excl = (lab > 0) | (lake > 0) | ring_block | port_zone | course_px | interior | wall | lips''')
R('''    F2, parent2, order_n, seen2 = RT.priority_flood(zc_n, land, outl, ring_block, lake > 0)''',
  '''    F2, parent2, order_n, seen2 = RT.priority_flood(zc_n, dom, outl, gate_c, inside_c)''')
R('''    rcv = RT.receivers(F2, parent2, land, outl, dyk, dxk)''', '''    rcv = RT.receivers(F2, parent2, dom, outl, dyk, dxk)
    if a.slug == "lp":
        # falls: each lip drains to its lowest interior neighbour; wall px drain to their lowest outside neighbour
        zf = zc.ravel()
        for msk, target in ((lips, interior), (wall, dom & ~interior)):
            yy_, xx_ = np.nonzero(msk)
            best = np.full(yy_.size, -1, np.int64); bz = np.full(yy_.size, np.inf)
            for k in range(8):
                ny, nx = yy_ + RT.DY[k], xx_ + RT.DX[k]
                okk = (ny >= 0) & (nx >= 0) & (ny < Hh) & (nx < Ww)
                ny, nx = np.where(okk, ny, 0), np.where(okk, nx, 0)
                j = ny * Ww + nx
                cand = okk & target[ny, nx] & (zf[j] < bz)
                bz = np.where(cand, zf[j], bz); best = np.where(cand, j, best)
            ii = yy_ * Ww + xx_
            rcv[ii[best >= 0]] = best[best >= 0]
        # window terminals are the aquifers (counted apart from salt basins)
        aq_term = interior.ravel() & (rcv == -1)
        rcv[aq_term] = -2''')
# ---- mass/stats: separate aquifer export
R('''    sea = rcv == -1
    term = rcv == -2''', '''    sea = rcv == -1
    term = rcv == -2
    aq = term & interior.ravel()''')
R('''    dk = np.where(rcv[dest[flat]] == -1, 1, 2)''', '''    dk = np.where(rcv[dest[flat]] == -1, 1, np.where(interior.ravel()[dest[flat]], 3, 2))   # 3 = drains to a Riftlands aquifer''')
R('''    endo_area = float(area[dk == 2].sum())''', '''    endo_area = float(area[dk == 2].sum())
    if rift_info is not None:
        sysacc = {}
        aqi = np.nonzero(aq)[0]
        wsy = win_sys.ravel()
        acc_ann_aq = acc[aqi].sum(1, dtype=np.float64)
        for si, sname in enumerate(R80_SYSTEMS, 1):
            m_ = wsy[aqi] == si
            sysacc[sname] = round(float(acc_ann_aq[m_].sum()) / 1e9, 2)
        stray = round(float(acc_ann_aq[wsy[aqi] == 0].sum()) / 1e9, 3)
        falls = []
        lip_lab2, nl2 = ndimage.label(lips, np.ones((3, 3), bool))
        sec_y = H.YEAR_ED * 86400.0
        for li in range(1, nl2 + 1):
            pix = np.nonzero((lip_lab2 == li).ravel())[0]
            q = float(acc[pix].sum(1, dtype=np.float64).max()) / sec_y
            py_, px_ = pix[0] // Ww, pix[0] % Ww
            la_, lo_ = nt.latlon(float(py_), float(px_))
            drop = float(zc.ravel()[pix].max() - np.percentile(zc[interior & (ndimage.distance_transform_edt(~(lip_lab2 == li)) < 60)], 5)) \\
                if (interior & (ndimage.distance_transform_edt(~(lip_lab2 == li)) < 60)).any() else None
            falls.append(dict(lip=li, px=int(pix.size), q_m3s=round(q, 1), lat=round(float(la_), 2), lon=round(float(lo_), 2),
                              drop_m=round(drop, 0) if drop is not None else None))
        falls.sort(key=lambda f_: -f_["q_m3s"])
        rift_info.update(aquifer_export_km3_yr=sysacc, aquifer_unassigned_km3_yr=stray, falls=falls,
                         interior_area_km2=round(float(area[interior[ly, lx]].sum())))
        print(f"  R80 aquifer export (km3/yr): {sysacc} (unassigned {stray}); falls: " +
              "; ".join(f"{f_['q_m3s']:,.0f} m3/s at {f_['lat']},{f_['lon']} drop {f_['drop_m']} m" for f_ in falls[:6]))''')
R('''               riftlands_aquifer=aquifer,''', '''               riftlands_aquifer=aquifer, riftlands_r80=rift_info,''')
dst.write_text(s, encoding="utf-8")
print("wrote c1_l8_route_sheet_v12.py")
