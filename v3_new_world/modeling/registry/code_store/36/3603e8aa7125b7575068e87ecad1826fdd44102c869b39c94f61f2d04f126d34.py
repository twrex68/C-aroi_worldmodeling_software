from pathlib import Path

ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
D = ROOT / "v3_new_world/modeling/scripts"

# 1. geometry/paths v2 (v1 was imported by producing runs; v2 points LP at the authored rim)
s = (D / "cearoi_sheet_geom_v1.py").read_text(encoding="utf-8")
s = s.replace('"""cearoi_sheet_geom_v1.py -- one geometry interface', '"""cearoi_sheet_geom_v2.py -- v1 with LP pointed at the AUTHORED Riftlands rim (R78-2): heights_v16_20260923_v12,\n'
              'partition_20260923_v16, lp_rift_canyon_20260923_v13; canyon_path() added.\n\ncearoi_sheet_geom_v1.py -- one geometry interface', 1)
for a, b in [('        return RF / "partition_20260923_v5/lp_partition.npz"', '        return RF / "partition_20260923_v16/lp_partition.npz"'),
             ('        return RF / "heights_v16_20260923_v1/lp_elev_v16.npy"', '        return RF / "heights_v16_20260923_v12/lp_elev_v16.npy"'),
             ('    """Approved partition: Polnaria v4 (R33-2); LP v5 (R78-1 organic rift class); others v3."""',
              '    """Approved partition: Polnaria v4 (R33-2); LP v16 (R78-2 authored rift class); others v3."""'),
             ('    """Approved final heights: LP v16 (R78-1 organic rim on v15), ET v14 corrected (R39), others v14."""',
              '    """Approved final heights: LP v16 (R78-2 authored rim, heights_v16_20260923_v12), ET v14 corrected (R39), others v14."""')]:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
s = s.replace("def graph_path(slug):", 'def canyon_path():\n    """R35-1 hard canyon, remapped to the authored rim (R78-2)."""\n    return RF / "lp_rift_canyon_20260923_v13.npz"\n\n\ndef graph_path(slug):', 1)
(D / "cearoi_sheet_geom_v2.py").write_text(s, encoding="utf-8")

# 2. driver v10 / plate v3 / LP graph script have never run: point them at geometry v2
for fn in ("c1_l8_route_sheet_v10.py", "c1_l8_plate_v3.py"):
    t = (D / fn).read_text(encoding="utf-8")
    assert t.count("import cearoi_sheet_geom_v1 as SG") == 1, fn
    (D / fn).write_text(t.replace("import cearoi_sheet_geom_v1 as SG", "import cearoi_sheet_geom_v2 as SG"), encoding="utf-8")
g = (D / "c1_l8_lp_graph_v1.py").read_text(encoding="utf-8")
for a, b in [("import cearoi_sheet_geom_v1 as SG", "import cearoi_sheet_geom_v2 as SG"),
             ('''    h16 = RF / "heights_v16_20260923_v1/lp_elev_v16.npy"
    hp = h16 if h16.exists() else RF / "heights_v15_20260921_v1/lp_elev_v15.npy"
    pp = RF / "partition_20260923_v5/lp_partition.npz"
    pp = pp if pp.exists() else RF / "partition_20260920_v3/lp_partition.npz"''',
              '''    hp = SG.elev_path("lp")                     # heights_v16_20260923_v12 (R78-2 authored rim)
    pp = SG.partition_path("lp")                # partition_20260923_v16'''),
             ("terrain L8 routes on (heights v16 if present, else v15)", "terrain L8 routes on (SG v2: heights_v16_20260923_v12, the authored rim)")]:
    assert g.count(a) == 1, a[:60]
    g = g.replace(a, b)
(D / "c1_l8_lp_graph_v1.py").write_text(g, encoding="utf-8")

# 3. records
r = ROOT / "AUTHOR_RULINGS_2026-09-23_R78.md"
t = r.read_text(encoding="utf-8")
assert "R78-2" not in t
t = t.rstrip("\n") + """

## R78-2 (2026-09-23): the author's AUTHORED Riftlands outline

The author: *"use the outline in yellow on Rift outline_lp_rift_organic_diff_plate.png in the rf1 intermediates folder"*.
The yellow line was drawn on the right (v6) panel. It is now the Riftlands FLOOR outline: authored geometry, with no
added noise.

**Built by `l3_rift_authored_v1…v6.py`** (tracked; all outputs kept). Each version fixed what the previous check plate
showed:
- v1: cosine taper clipped 25% of rays.
- v2: linear taper.
- v3: hills (class 6) may deform; they are variance, not mountains.
- v4: vacated strip where the room before a true mountain is short.
- v5: sliver clean-up, capped strip heights.
- **v6:** the remap weight is flat between the old rim and the target, so the edge lands ON the line; fill zones are
  blended.

**Result (v6):** `heights_v16_20260923_v12` + `partition_20260923_v16` + `lp_rift_canyon_20260923_v13`.
- Match to the yellow line: **p50 0.0 px, p95 1.4 px**. The 67 px maximum is the frozen NW authored pass corridor
  (R15-8), which still cuts the rim.
- Floor area −1.96% vs v15 (the drawn region is −2.11%).
- Every mountain pixel, the Sil craters and everything outside the band are bit-identical.
- The author's PNG is copied into the generation (`author_rift_outline_input.png`) and hashed in PROVENANCE.json.

Check plate: `Review/overlays and ai output/R78-2_lp_rift_authored_check_plate_v6.png`.
`cearoi_sheet_geom_v2` points LP at it (heights, partition, canyon).
"""
r.write_text(t, encoding="utf-8")
sr = ROOT / "CEAROI_S10_SESSION_RECORD_2026-09-22.md"
u = sr.read_text(encoding="utf-8")
assert "entry 46" not in u
u = u.rstrip("\n") + """
- **Author, 2026-09-23 (entry 46):** *"use the outline in yellow on Rift outline_lp_rift_organic_diff_plate.png"* → **R78-2**.
  - `l3_rift_authored_v6`: the floor edge lies on the author's line (p50 0.0 / p95 1.4 px); area −1.96%.
  - `cearoi_sheet_geom_v2` points LP at `heights_v16_20260923_v12`.
"""
sr.write_text(u, encoding="utf-8")
print("SG v2 + wiring + records done")
