from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
dst = D / "c1_l8_route_sheet_v15.py"
assert not dst.exists()
s = (D / "c1_l8_route_sheet_v14.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


R('"""\nc1_l8_route_sheet_v14.py -- v13 with the falls capture made BINDING.', '''"""
c1_l8_route_sheet_v15.py -- v14 with the binding capture applied LAST. The trace of v14 showed that the reservoir-node
re-pointing and the endorheic re-route (both later than v14's override) re-pointed falls-course pixels lying in depressions
and breached valleys: the site-1 river went to the sea. v15 re-applies the course pointers immediately before the final
topological order. Also: each site's capture point must lie >= 60 px from earlier capture points (v14's sites 1 and 2 took
the same river, 16 px apart), and the falls are reported PER SITE (lip nearest each site's crest), not sorted by discharge.

c1_l8_route_sheet_v14.py -- v13 with the falls capture made BINDING.''')
R('GEN = RF / f"l8_routing_20260923_v14_{a.tag}"', 'GEN = RF / f"l8_routing_20260923_v15_{a.tag}"')
R('''        for sid in FALLS_SITES:
            c = cand[sid]''', '''        taken = []                                            # v15: distinct rivers per falls
        for sid in FALLS_SITES:
            c = cand[sid]''')
R('''            ok_ = land[wy0:wy1, wx0:wx1] & ~intF[wy0:wy1, wx0:wx1] & ~wallF[wy0:wy1, wx0:wx1] & (zw_ >= zc_crest + 20.0)
            Yw, Xw = np.mgrid[wy0:wy1, wx0:wx1]''', '''            ok_ = land[wy0:wy1, wx0:wx1] & ~intF[wy0:wy1, wx0:wx1] & ~wallF[wy0:wy1, wx0:wx1] & (zw_ >= zc_crest + 20.0)
            Yw, Xw = np.mgrid[wy0:wy1, wx0:wx1]
            for (ty, tx) in taken:
                ok_ &= np.hypot(Yw - ty, Xw - tx) >= 60.0''')
R('''            py_, px_, qcap, qmin = pick''', '''            py_, px_, qcap, qmin = pick
            taken.append((py_, px_))''')
# re-apply binding right before the final order
R('''    order2, acyc2 = RT.kahn_order(rcv, land.ravel())''', '''    if a.slug == "lp":                                      # v15: binding falls capture, applied LAST
        for e in gr["edges"]:
            if e.get("kind") == "falls":
                cp = raster_course(e["course_yx"], Hh, Ww)
                for (ya, xa), (yb, xb) in zip(cp[:-1], cp[1:]):
                    if land[ya, xa] and not interior[ya, xa]:
                        rcv[ya * Ww + xa] = yb * Ww + xb
    order2, acyc2 = RT.kahn_order(rcv, land.ravel())''')
# per-site falls report
R('''        falls.sort(key=lambda f_: -f_["q_m3s"])''', '''        for f_ in falls_info:                                # v15: discharge per site (course entry into the interior)
            if "crest_yx" in f_ and "capture_yx" in f_:
                e_ = next(e for e in gr["edges"] if e.get("kind") == "falls" and e["src"] == f"capture:{f_['site']}")
                cp = raster_course(e_["course_yx"], Hh, Ww)
                q_ = [float(acc[yy_ * Ww + xx_].sum(dtype=np.float64)) / sec_y for (yy_, xx_) in cp if land[yy_, xx_] and not interior[yy_, xx_]]
                f_["falls_q_m3s"] = round(max(q_) if q_ else 0.0, 1)
        falls.sort(key=lambda f_: -f_["q_m3s"])''')
R('''              "; ".join(f"{f_['q_m3s']:,.0f} m3/s at {f_['lat']},{f_['lon']} drop {f_['drop_m']} m" for f_ in falls[:6]))''',
  '''              "; ".join(f"site {f_['site']}: {f_.get('falls_q_m3s')} m3/s, drop {f_.get('drop_crest_to_floor_m')} m" for f_ in falls_info))''')
dst.write_text(s, encoding="utf-8")
p = D / "c1_l8_rollout_lp_v5.ps1"
t = p.read_text(encoding="utf-8").replace("c1_l8_route_sheet_v14.py", "c1_l8_route_sheet_v15.py").replace(
    "l8_routing_20260923_v14_", "l8_routing_20260923_v15_").replace('$tag = "r6_lp"', '$tag = "r7_lp"').replace(
    "# c1_l8_rollout_lp_v5.ps1 (driver v14: binding falls capture)", "# c1_l8_rollout_lp_v6.ps1 (driver v15: capture applied last, distinct rivers)")
(D / "c1_l8_rollout_lp_v6.ps1").write_text(t, encoding="utf-8")
print("wrote v15 + rollout_lp_v6")
