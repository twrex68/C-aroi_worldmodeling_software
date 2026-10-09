from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
s = (D / "c1_l8_route_sheet_v10.py").read_text(encoding="utf-8")


def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)


R('"""\nc1_l8_route_sheet_v10.py -- v9 +', '"""\nc1_l8_route_sheet_v11.py -- v10 with the course rasterizer deduplicating only CONSECUTIVE repeats. v10 removed every\n'
  'repeated pixel, so a winding course that crosses its own path (LP head:5 -> pit:5, sinuosity 2.35) left a gap and\n'
  'failed the connectivity assertion (LP attempts 1-4, logs kept in the _FAILED_a* folders).\n\n'
  'c1_l8_route_sheet_v10.py -- v9 +')
R('GEN = RF / f"l8_routing_20260923_v10_{a.tag}"', 'GEN = RF / f"l8_routing_20260923_v11_{a.tag}"')
R('''    seen, res = set(), []
    for p in out:
        if p not in seen and 0 <= p[0] < H_ and 0 <= p[1] < W_:
            seen.add(p); res.append(p)''', '''    res = []
    for p in out:                                   # v11: drop only consecutive repeats (a course may cross itself)
        if 0 <= p[0] < H_ and 0 <= p[1] < W_ and (not res or res[-1] != p):
            res.append(p)''')
(D / "c1_l8_route_sheet_v11.py").write_text(s, encoding="utf-8")
p = D / "c1_l8_rollout_lp_v1.ps1"
t = p.read_text(encoding="utf-8")
q = t.replace("c1_l8_route_sheet_v10.py", "c1_l8_route_sheet_v11.py").replace("l8_routing_20260923_v10_", "l8_routing_20260923_v11_").replace(
    "# c1_l8_rollout_lp_v1.ps1", "# c1_l8_rollout_lp_v2.ps1 (v1 + driver v11)")
(D / "c1_l8_rollout_lp_v2.ps1").write_text(q, encoding="utf-8")
print("driver v11 + rollout_lp_v2 written")
