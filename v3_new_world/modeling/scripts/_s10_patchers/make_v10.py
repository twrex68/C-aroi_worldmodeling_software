from pathlib import Path

D = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")

# 1. shared paths in cearoi_sheet_geom_v1 (never used by a run yet)
s = (D / "cearoi_sheet_geom_v1.py").read_text(encoding="utf-8")
a = '''def partition_path(slug):
    return RF / ("partition_20260920_v4" if slug == "polnaria" else "partition_20260920_v3") / f"{slug}_partition.npz"
'''
b = '''def partition_path(slug):
    """Approved partition: Polnaria v4 (R33-2); LP v5 (R78-1 organic rift class); others v3."""
    if slug == "lp":
        return RF / "partition_20260923_v5/lp_partition.npz"
    return RF / ("partition_20260920_v4" if slug == "polnaria" else "partition_20260920_v3") / f"{slug}_partition.npz"


def elev_path(slug):
    """Approved final heights: LP v16 (R78-1 organic rim on v15), ET v14 corrected (R39), others v14."""
    if slug == "lp":
        return RF / "heights_v16_20260923_v1/lp_elev_v16.npy"
    if slug == "ela_tarem":
        return RF / "heights_v14_20260921_v2/ela_tarem_elev_v14.npy"
    return RF / f"heights_v14_20260920_v1/{slug}_elev_v14.npy"


def graph_path(slug):
    """Drainage graph: ET v2 (R39), LP v3 (+ Carrand falls, R77-1), others v1."""
    if slug == "ela_tarem":
        return RF / "drainage_graph_20260921_v2/ela_tarem_graph.json"
    if slug == "lp":
        return RF / "drainage_graph_20260923_v3/lp_graph.json"
    return RF / f"drainage_graph_20260920_v1/{slug}_graph.json"
'''
assert s.count(a) == 1
s = s.replace(a, b)
(D / "cearoi_sheet_geom_v1.py").write_text(s, encoding="utf-8")

# 2. plate v3 (never run): heights path from SG
s = (D / "c1_l8_plate_v3.py").read_text(encoding="utf-8")
a = "    z = np.load(elev_path(a.slug)).astype(np.float32)"
assert s.count(a) == 1
s = s.replace(a, "    z = np.load(SG.elev_path(a.slug)).astype(np.float32)")
(D / "c1_l8_plate_v3.py").write_text(s, encoding="utf-8")

# 3. driver v10
s = (D / "c1_l8_route_sheet_v9.py").read_text(encoding="utf-8")


def R(x, y):
    global s
    assert s.count(x) == 1, (s.count(x), x[:80])
    s = s.replace(x, y)


R('"""\nc1_l8_route_sheet_v9.py -- v8 + ONE GEOMETRY INTERFACE',
  '"""\nc1_l8_route_sheet_v10.py -- v9 + (i) heights / partition / graph paths from cearoi_sheet_geom_v1 (LP:\n'
  'heights v16 + partition v5 after R78-1, graph v3 with the Carrand falls R77-1); (ii) the RIFTLANDS AQUIFER\n'
  'rule (R15-6): an ENDORHEIC reservoir that contains Sil crater pixels (heights json "craters" windows)\n'
  'drains to the underground aquifers -- low salinity, no evaporative terminal lake; its inflow is\n'
  'reported as aquifer export. Other endorheic rift depressions stay terminal (salt flat / marsh). Rift\n'
  'class stays excluded from the mountain breach (R75-5).\n\n'
  'c1_l8_route_sheet_v9.py -- v8 + ONE GEOMETRY INTERFACE')
R('GEN = RF / f"l8_routing_20260923_v9_{a.tag}"', 'GEN = RF / f"l8_routing_20260923_v10_{a.tag}"')
R('    z = np.load(elev_path(a.slug)).astype(np.float64)', '    z = np.load(SG.elev_path(a.slug)).astype(np.float64)')
R('    gr = json.loads(graph_path(a.slug).read_text(encoding="utf-8"))', '    gr = json.loads(SG.graph_path(a.slug).read_text(encoding="utf-8"))')
R('''    print(f"  heights {elev_path(a.slug).relative_to(RF)}  {Hh}x{Ww}''', '''    print(f"  heights {SG.elev_path(a.slug).relative_to(RF)}  {Hh}x{Ww}''')
R('''    print(f"  lakes {levels}  graph {graph_path(a.slug).relative_to(RF)}''', '''    print(f"  lakes {levels}  graph {SG.graph_path(a.slug).relative_to(RF)}''')
R('''inputs=dict(heights=str(elev_path(a.slug).relative_to(PROJECT)), graph=str(graph_path(a.slug).relative_to(PROJECT)),''',
  '''inputs=dict(heights=str(SG.elev_path(a.slug).relative_to(PROJECT)), graph=str(SG.graph_path(a.slug).relative_to(PROJECT)),''')
# aquifer rule: after the terminal-lake block
R('''    mouths = np.nonzero(sea & land_f & (Qann >= RIVER_Q))[0]''', '''    # ---- R15-6 Riftlands aquifer rule ----------------------------------------------------------
    aquifer = []
    hj = SG.elev_path(a.slug).with_suffix(".json")
    craters = json.loads(hj.read_text(encoding="utf-8")).get("craters", []) if hj.exists() else []
    if craters and endo.size:
        cm = np.zeros(Nf, bool)
        for c_ in craters:
            wy0, wx0, wy1, wx1 = c_["window"]
            blk = np.zeros((Hh, Ww), bool); blk[wy0:wy1 + 1, wx0:wx1 + 1] = True
            cm |= blk.ravel()
        for r_ in endo:
            pix = lab_sorted[lab_start[r_ + 1]:lab_start[r_ + 2]]
            if cm[pix].any():
                tlake[pix] = False                               # no evaporative terminal lake: aquifer-drained
                names_ = [c_["name"] for c_ in craters if cm[pix].any()]
                aquifer.append(dict(reservoir=int(r_ + 1), inflow_km3_yr=round(float(inflow[r_]) / 1e9, 3),
                                    px=int(pix.size), rule="R15-6: drains to the underground aquifers via the Sil canyons (low salinity)"))
        if aquifer:
            print(f"  R15-6 aquifer-drained rift basins: {len(aquifer)}; export {sum(x['inflow_km3_yr'] for x in aquifer):.2f} km3/yr")
    mouths = np.nonzero(sea & land_f & (Qann >= RIVER_Q))[0]''')
R('''               mountain_breach=dict(''', '''               riftlands_aquifer=aquifer,
               mountain_breach=dict(''')
(D / "c1_l8_route_sheet_v10.py").write_text(s, encoding="utf-8")
print("SG paths, plate v3, driver v10 written")
