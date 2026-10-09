from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")


def patch(src, dst, reps):
    s = (D / src).read_text(encoding="utf-8")
    for a, b in reps:
        assert s.count(a) == 1, (src, s.count(a), a[:70])
        s = s.replace(a, b)
    (D / dst).write_text(s, encoding="utf-8")
    print("wrote", dst)


patch("c1_l8_route_sheet_v8.py", "c1_l8_route_sheet_v9.py", [
    ('"""\nc1_l8_route_sheet_v8.py -- v7 + a WIDER mountain test.',
     '"""\nc1_l8_route_sheet_v9.py -- v8 + ONE GEOMETRY INTERFACE (cearoi_sheet_geom_v1) so Polnaria\'s fitted\n'
     'south-polar azimuthal-equidistant sheet (R10-4) routes natively; partition v4 for Polnaria (R33-2).\n'
     'Numerics for the ten continent sheets are unchanged (same NativeTransform calls).\n\n'
     'c1_l8_route_sheet_v8.py -- v7 + a WIDER mountain test.'),
    ('GEN = RF / f"l8_routing_20260923_v8_{a.tag}"', 'GEN = RF / f"l8_routing_20260923_v9_{a.tag}"'),
    ('import cearoi_seeds_v1 as SS', 'import cearoi_seeds_v1 as SS\nimport cearoi_sheet_geom_v1 as SG'),
    ('    Pz = np.load(RF / "partition_20260920_v3" / f"{a.slug}_partition.npz")', '    Pz = np.load(SG.partition_path(a.slug))'),
    ('    nt = G.NativeTransform.from_json(REFIT / a.slug / "candidate_transform.json")', '    nt = SG.sheet_geom(a.slug)'),
    ('    area = nt.cell_area_km2(plat).astype(np.float64)                      # km2 per pixel',
     '    area = nt.area_km2(ly.astype(np.float64), lx.astype(np.float64))          # km2 per pixel (true cell area)'),
    ('partition=f"partition_20260920_v3/{a.slug}_partition.npz", air2d=a2m, precip=prm,',
     'partition=str(SG.partition_path(a.slug).relative_to(PROJECT)), air2d=a2m, precip=prm,'),
])
patch("c1_l8_plate_v2.py", "c1_l8_plate_v3.py", [
    ('"""\nc1_l8_plate_v2.py -- v1 + VALLEY LAKES', '"""\nc1_l8_plate_v3.py -- v2 + cearoi_sheet_geom_v1 (Polnaria plates).\n\nc1_l8_plate_v2.py -- v1 + VALLEY LAKES'),
    ('import cearoi_render_v1 as RD', 'import cearoi_render_v1 as RD\nimport cearoi_sheet_geom_v1 as SG'),
    ('    P = np.load(RF / "partition_20260920_v3" / f"{a.slug}_partition.npz")', '    P = np.load(SG.partition_path(a.slug))'),
    ('    nt = G.NativeTransform.from_json(REFIT / a.slug / "candidate_transform.json")', '    nt = SG.sheet_geom(a.slug)'),
])
# the summary has never run: switch it to the shared geometry in place
s = (D / "c1_l8_stage_summary_v1.py").read_text(encoding="utf-8")
for a, b in [("import cearoi_native_geom_v1 as G", "import cearoi_sheet_geom_v1 as SG"),
             ('        nt = G.NativeTransform.from_json(REFIT / slug / "candidate_transform.json")', "        nt = SG.sheet_geom(slug)"),
             ("        c0, cy, cx = nt.lat_affine()\n", "")]:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
(D / "c1_l8_stage_summary_v1.py").write_text(s, encoding="utf-8")
print("summary switched to cearoi_sheet_geom_v1 (never run before)")
