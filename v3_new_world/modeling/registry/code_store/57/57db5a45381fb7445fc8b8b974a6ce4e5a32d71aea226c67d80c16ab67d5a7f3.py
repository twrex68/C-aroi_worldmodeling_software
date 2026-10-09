from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
dst = D / "c1_l8_route_sheet_v13.py"
assert not dst.exists()
s = (D / "c1_l8_route_sheet_v12.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


R('"""\nc1_l8_route_sheet_v12.py -- v11 +', '''"""
c1_l8_route_sheet_v13.py -- v12 + the R80-3 RIFTLANDS FALLS (LP only). v12's divide worked, but there were no falls: no
authored pass touches the rim. The author chose the rim saddles 1 (WSW, crest 358 m), 2 (W, 542 m) and the eastern pair,
taken at site 4 (E, 619 m), from l8_rift_falls_candidates_20260923_v1, with "Capture a river". For each site:
  * CAPTURE POINT: among outside river pixels of the v12 LP routing (Q >= 20 m3/s, relaxed to 5 if none) within 200 px of
    the saddle and >= 20 m ABOVE its crest (so the river can flow over by gravity), the one maximising Q / (1 + d / 50 px);
  * COURSE: a least-cost 8-connected path (step length x (1 + uphill m / 10)) from the capture point to the saddle crest,
    then straight down to the nearest interior pixel beyond the wall;
  * burned into the ROUTING COPY as an edge (kind "falls", monotone profile), and its pixels open the rim wall (they are
    falls lips where they touch the interior). The captured river and its whole upstream catchment pour onto the floor
    and into the local aquifer system. Approved heights are untouched.

c1_l8_route_sheet_v12.py -- v11 +''')
R('GEN = RF / f"l8_routing_20260923_v12_{a.tag}"', 'GEN = RF / f"l8_routing_20260923_v13_{a.tag}"')
R('PASS_CLS = (7, 9)\n', '''PASS_CLS = (7, 9)
FALLS_CAND = RF / "l8_rift_falls_candidates_20260923_v1/candidates.json"
FALLS_SITES = (1, 2, 4)                          # R80-3: the author's choice (4 = the better of the eastern pair 4/5)
FALLS_Q_BASIS = RF / "l8_routing_20260923_v12_r4_lp/lp_l8.npz"
''')
R('''    # ---- 2. conditioned copy -------------------------------------------------------------
    zc = z.copy()''', '''    # ---- R80-3: synthetic FALLS edges (LP) -----------------------------------------------------
    falls_info = []
    if a.slug == "lp":
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import dijkstra
        cand = {c["id"]: c for c in json.loads(FALLS_CAND.read_text(encoding="utf-8"))["candidates"]}
        Qb = np.load(FALLS_Q_BASIS)["Q_ann_m3s"]
        clsF = Pz["cls"]
        intF = ndimage.binary_fill_holes((clsF == 10) & land)
        wallF = ndimage.binary_dilation(intF, np.ones((3, 3), bool), iterations=2) & ~intF
        dti, (tiy, tix) = ndimage.distance_transform_edt(~intF, return_indices=True)
        for sid in FALLS_SITES:
            c = cand[sid]
            cy_, cx_ = c["crest_yx"]
            zc_crest = float(z[cy_, cx_])
            win = 200
            wy0, wy1 = max(0, cy_ - win), min(Hh, cy_ + win + 1)
            wx0, wx1 = max(0, cx_ - win), min(Ww, cx_ + win + 1)
            Qw = Qb[wy0:wy1, wx0:wx1]; zw_ = z[wy0:wy1, wx0:wx1]
            ok_ = land[wy0:wy1, wx0:wx1] & ~intF[wy0:wy1, wx0:wx1] & ~wallF[wy0:wy1, wx0:wx1] & (zw_ >= zc_crest + 20.0)
            Yw, Xw = np.mgrid[wy0:wy1, wx0:wx1]
            dd = np.hypot(Yw - cy_, Xw - cx_)
            pick = None
            for qmin in (20.0, 5.0):
                m_ = ok_ & (Qw >= qmin) & (dd <= win)
                if m_.any():
                    sc = np.where(m_, Qw / (1.0 + dd / 50.0), -1.0)
                    k_ = int(np.argmax(sc)); pick = (Yw.ravel()[k_], Xw.ravel()[k_], float(Qw.ravel()[k_]), qmin)
                    break
            if pick is None:
                falls_info.append(dict(site=sid, status="no capturable river", crest_yx=[cy_, cx_]))
                continue
            py_, px_, qcap, qmin = pick
            # least-cost path capture -> crest on the window
            hh, ww = wy1 - wy0, wx1 - wx0
            idx = np.arange(hh * ww).reshape(hh, ww)
            rows, cols, vals = [], [], []
            for dy_, dx_ in ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)):
                sa = (slice(max(0, -dy_), hh - max(0, dy_)), slice(max(0, -dx_), ww - max(0, dx_)))
                sb = (slice(max(0, dy_), hh - max(0, -dy_)), slice(max(0, dx_), ww - max(0, -dx_)))
                up = np.maximum(zw_[sb] - zw_[sa], 0.0)
                blocked = intF[wy0:wy1, wx0:wx1][sb]
                cost = np.hypot(dy_, dx_) * (1.0 + up / 10.0) + np.where(blocked, 1e6, 0.0)
                rows.append(idx[sa].ravel()); cols.append(idx[sb].ravel()); vals.append(cost.ravel())
            G_ = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(hh * ww, hh * ww)).tocsr()
            src = (py_ - wy0) * ww + (px_ - wx0); dstn = (cy_ - wy0) * ww + (cx_ - wx0)
            dist, pred = dijkstra(G_, indices=src, return_predecessors=True)
            path = [dstn]
            while path[-1] != src and pred[path[-1]] >= 0:
                path.append(int(pred[path[-1]]))
            path = path[::-1]
            pts = [[float(p // ww + wy0), float(p % ww + wx0)] for p in path]
            ey_, ex_ = int(tiy[cy_, cx_]), int(tix[cy_, cx_])        # nearest interior pixel to the crest
            pts.append([float(ey_), float(ex_)])
            floor_z = float(np.percentile(z[intF & (dti == 0)][::50], 50)) if False else float(z[ey_, ex_])
            gr["edges"].append(dict(edge=len(gr["edges"]), kind="falls", src=f"capture:{sid}", dst="riftlands",
                                    src_level_m=float(z[py_, px_]), dst_level_m=floor_z, course_yx=pts))
            la_, lo_ = nt.latlon(float(cy_), float(cx_))
            falls_info.append(dict(site=sid, crest_yx=[cy_, cx_], crest_m=round(zc_crest, 0), lat=round(float(la_), 2), lon=round(float(lo_), 2),
                                   capture_yx=[int(py_), int(px_)], capture_z_m=round(float(z[py_, px_]), 0),
                                   captured_q_basis_m3s=round(qcap, 1), q_threshold=qmin, course_px=len(pts),
                                   drop_crest_to_floor_m=round(zc_crest - floor_z, 0)))
        print(f"  R80-3 falls edges: " + "; ".join(f"site {f_['site']}: capture {f_.get('captured_q_basis_m3s')} m3/s, "
                                                    f"{f_.get('course_px')} px" for f_ in falls_info))

    # ---- 2. conditioned copy -------------------------------------------------------------
    zc = z.copy()''')
# falls pixels open the wall
R('''        passes_ = np.isin(clsP_, PASS_CLS) & land & ~interior''', '''        falls_mask = np.zeros((Hh, Ww), bool)
        for e in gr["edges"]:
            if e.get("kind") == "falls":
                for (yy__, xx__) in raster_course(e["course_yx"], Hh, Ww):
                    falls_mask[yy__, xx__] = True
        falls_mask = ndimage.binary_dilation(falls_mask, np.ones((3, 3), bool))
        passes_ = (np.isin(clsP_, PASS_CLS) | falls_mask) & land & ~interior''')
R('''               riftlands_aquifer=aquifer, riftlands_r80=rift_info,''', '''               riftlands_aquifer=aquifer, riftlands_r80=rift_info, riftlands_falls_r80_3=falls_info,''')
dst.write_text(s, encoding="utf-8")
print("wrote c1_l8_route_sheet_v13.py")
