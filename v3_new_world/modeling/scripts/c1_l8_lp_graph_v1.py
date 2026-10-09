#!/usr/bin/env python3
"""
c1_l8_lp_graph_v1.py -- LP drainage graph with the Carrand FALLS edge (R74-4, R77-1).

Copies drainage_graph_20260920_v1/lp_graph.json unchanged and ADDS:
  * edge  lake:1 (Carrand, 84.5 m) -> sea:0, kind "authored", the Carrand falls, along the lake's natural
    lowest spill path on the terrain L8 routes on (SG v2: heights_v16_20260923_v12, the authored rim): a priority flood
    from the sea with lakes flat and no gates; the first-visited lake-1 pixel is the spill entry, and
    its flood-parent chain is the course to the sea (R77-1: 62.5 N 73.4 E, 88 m sill, ~9 km);
  * port  lake 1, role "outflow", at the spill entry (the lake's only legal outflow crossing, R35-5).
Writes rf1/drainage_graph_20260923_v3/lp_graph.json (+ provenance by the tracked run).
"""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np

import cearoi_route_v2 as RT
import cearoi_sheet_geom_v2 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SRC = RF / "drainage_graph_20260920_v1/lp_graph.json"
OUT = RF / "drainage_graph_20260923_v3"


def main():
    if OUT.exists():
        raise SystemExit("REFUSED: exists")
    hp = SG.elev_path("lp")                     # heights_v16_20260923_v12 (R78-2 authored rim)
    pp = SG.partition_path("lp")                # partition_20260923_v16
    g = json.loads(SRC.read_text(encoding="utf-8"))
    assert not any(e["src"] == "lake:1" for e in g["edges"]), "lake 1 already has an outflow edge"
    P = np.load(pp)
    land, lake = P["land_final"].astype(bool), P["lake_id"]
    z = np.load(hp).astype(np.float64)
    lv = json.loads((RF / "final_rechecks_20260921_v1.json").read_text(encoding="utf-8"))["sheets"]["lp"]["lake_levels_m"]
    for k, v in lv.items():
        z[lake == int(k)] = float(v)
    H, W = z.shape
    outl = RT.outlets(land)
    nog = np.zeros_like(land)
    F, parent, order, seen = RT.priority_flood(z, land, outl, nog, nog)
    rank = np.full(H * W, -1, np.int64); rank[order] = np.arange(order.size)
    L = np.nonzero((lake == 1).ravel())[0]
    e = int(L[np.argmin(rank[L])])
    path = [e]
    while parent[path[-1]] >= 0:
        path.append(int(parent[path[-1]]))
    py, px = np.array(path) // W, np.array(path) % W
    geo = SG.sheet_geom("lp")
    la, lo = geo.latlon(py.astype(float), px.astype(float))
    dy, dx = geo.mean_step_km()
    length_km = float(np.hypot(np.diff(py) * dy, np.diff(px) * dx).sum())
    course = [[float(y), float(x)] for y, x in zip(py, px)]
    pz = z.ravel()[path]
    edge = dict(edge=len(g["edges"]), kind="authored", src="lake:1", dst="sea:0", length_px=float(len(path) - 1),
                sinuosity=None, monotone=bool(np.all(np.diff(pz[int(np.argmax(pz)):]) <= 1e-6)),
                src_level_m=float(lv["1"]), dst_level_m=0.0, course_yx=course,
                authored_route=dict(name="Carrand falls (R74-4, R77-1)", authority="R77-1: the author confirmed the "
                                    "locator-plate marking (natural lowest spill)", sill_m=round(float(pz.max()), 1),
                                    length_km=round(length_km, 1), entry_latlon=[round(float(la[0]), 2), round(float(lo[0]), 2)],
                                    mouth_latlon=[round(float(la[-1]), 2), round(float(lo[-1]), 2)], width_px=4.0))
    g["edges"].append(edge)
    g["ports"].append(dict(lake_id=1, edge=edge["edge"], role="outflow", yx=[int(py[0]), int(px[0])], within_6px_of_body=True,
                           rule="the Carrand's only legal OUTFLOW crossing: the falls (R77-1)"))
    g["n_edges"] = len(g["edges"]); g["n_ports"] = len(g["ports"])
    g.update(producer=Path(__file__).name, date=str(date.today()),
             authority=g.get("authority", "") + " | + Carrand falls edge (R74-4, R77-1)",
             derived_from=str(SRC.relative_to(PROJECT)), terrain_for_falls=str(hp.relative_to(PROJECT)))
    OUT.mkdir()
    (OUT / "lp_graph.json").write_text(json.dumps(g, indent=1), encoding="utf-8")
    print(f"falls edge: entry {course[0]} ({la[0]:.2f}N {lo[0]:.2f}E) -> mouth {course[-1]} ({la[-1]:.2f}N {lo[-1]:.2f}E); "
          f"sill {pz.max():.1f} m, {length_km:.1f} km, {len(path)} px; terrain {hp.name}")


if __name__ == "__main__":
    main()
