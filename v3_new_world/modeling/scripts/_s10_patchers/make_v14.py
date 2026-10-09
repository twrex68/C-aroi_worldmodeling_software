from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
dst = D / "c1_l8_route_sheet_v14.py"
assert not dst.exists()
s = (D / "c1_l8_route_sheet_v13.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


R('"""\nc1_l8_route_sheet_v13.py -- v12 + the R80-3', '''"""
c1_l8_route_sheet_v14.py -- v13 with the falls capture made BINDING. In v13 the site-1 falls got 0 m3/s: at the capture
point the steepest-descent receiver chose the river's natural downstream slope over the burned course (similar gradients).
v14 re-points every falls-course pixel to the next pixel along its course, from the capture point to the interior entry.
The course is a simple path ending in the interior, which drains only to the aquifer windows, so no cycle can form;
kahn_order re-checks it. The falls drop is now reported from the APPROVED heights (crest - floor), not the routing copy.

c1_l8_route_sheet_v13.py -- v12 + the R80-3''')
R('GEN = RF / f"l8_routing_20260923_v13_{a.tag}"', 'GEN = RF / f"l8_routing_20260923_v14_{a.tag}"')
R('''        # window terminals are the aquifers (counted apart from salt basins)''', '''        # v14: binding capture -- each falls-course pixel routes to the next along its course
        for e in gr["edges"]:
            if e.get("kind") == "falls":
                cp = raster_course(e["course_yx"], Hh, Ww)
                for (ya, xa), (yb, xb) in zip(cp[:-1], cp[1:]):
                    if land[ya, xa] and not interior[ya, xa]:
                        rcv[ya * Ww + xa] = yb * Ww + xb
        # window terminals are the aquifers (counted apart from salt basins)''')
R('''            drop = float(zc.ravel()[pix].max() - np.percentile(zc[interior & (ndimage.distance_transform_edt(~(lip_lab2 == li)) < 60)], 5)) \\
                if (interior & (ndimage.distance_transform_edt(~(lip_lab2 == li)) < 60)).any() else None''', '''            near_ = ndimage.distance_transform_edt(~(lip_lab2 == li)) < 60
            drop = float(z[near_ & ~interior].max() - np.percentile(z[interior & near_], 5)) if (interior & near_).any() else None''')
dst.write_text(s, encoding="utf-8")
p = D / "c1_l8_rollout_lp_v4.ps1"
t = p.read_text(encoding="utf-8").replace("c1_l8_route_sheet_v13.py", "c1_l8_route_sheet_v14.py").replace(
    "l8_routing_20260923_v13_", "l8_routing_20260923_v14_").replace('$tag = "r5_lp"', '$tag = "r6_lp"').replace(
    "# c1_l8_rollout_lp_v4.ps1 (driver v13: R80-3 falls)", "# c1_l8_rollout_lp_v5.ps1 (driver v14: binding falls capture)").replace(
    '--why "L8 on LP: R80-3 captured falls at rim saddles 1, 2, 4"', '--why "L8 on LP: R80-3 captured falls, binding capture"')
(D / "c1_l8_rollout_lp_v5.ps1").write_text(t, encoding="utf-8")
print("wrote v14 + rollout_lp_v5")
