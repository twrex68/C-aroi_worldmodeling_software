#!/usr/bin/env python3
"""Synthetic proof harness for c1_s13_basin_inventory_v2 (builder P23). Calls compute() directly with hand-built
uniform-km2 arrays (bypassing the real-sheet geometry adapter, which only knows real continent/world-island
slugs) -- this exercises exactly the new logic (spill chase, enclosure ring, lake-as-node second fill) that the
real-sheet CLI runs also exercise, just without the file I/O. v1's own primary-pass fields (kind, mountain_share,
depression cell count) are READ OFF compute()'s own output, since that code path is v1's, copied verbatim; the
real-sheet runs separately prove that copied path is bit-identical to actually invoking v1.py (see
run_real_proofs.py / the final report)."""
import json
import time

import numpy as np

import c1_s13_basin_inventory_v2 as V2


def within(yy, xx, cy, cx, k):
    """A centred square of SIDE 2*k (half-open [cy-k, cy+k) x [cx-k, cx+k)), so area_km2 = (2k)**2 on a 1 km2/cell
    synthetic grid exactly -- the brief's sizes (e.g. 50x50 = 2500 km2 for k=25) are literal with this definition."""
    return (yy >= cy - k) & (yy < cy + k) & (xx >= cx - k) & (xx < cx + k)


def case1():
    """Synthetic 1: flat plain 200 m, a 2,500 km2 floor at 150 m enclosed by a 20 km wide 1,000 m mountain rim,
    sea outside. v1 must miss it (floor mountain share 0); v2 must flag mountain_enclosed via the rim."""
    H = W = 320
    yy, xx = np.indices((H, W))
    z = np.zeros((H, W), np.float64)
    cls = np.zeros((H, W), np.uint8)   # default sea
    land_core = (yy >= 10) & (yy < 310) & (xx >= 10) & (xx < 310)
    z[land_core] = 200.0; cls[land_core] = 12
    cy = cx = 160
    floor = within(yy, xx, cy, cx, 25)           # 50x50 = 2500 cells
    ring = within(yy, xx, cy, cx, 45) & ~floor    # 20 px (=20 km) wide, outer side 90 -> 90^2-50^2=5600 cells
    z[ring] = 1000.0; cls[ring] = 4
    z[floor] = 150.0; cls[floor] = 12
    land_final = cls != 0
    lake_id = np.zeros((H, W), np.int16)
    area = np.ones((H, W), np.float32)

    rows, lake_rows, summ, lab, depth = V2.compute(z, cls, lake_id, land_final, area, min_depth_m=0.5,
                                                     min_area_km2=10.0, rim_km=30.0, slug="synth1_basin")
    assert len(rows) == 1, rows
    r = rows[0]
    print("CASE 1 row:", json.dumps(r, indent=1))
    assert r["area_km2"] == 2500.0, r["area_km2"]
    assert r["mountain_share"] == 0.0, r["mountain_share"]
    assert r["kind"] == "lowland", r["kind"]           # v1 (unchanged code path): NOT mountain
    assert 800.0 <= r["max_depth_m"] <= 900.0, r["max_depth_m"]
    assert r["kind_v2"] == "mountain_enclosed", r["kind_v2"]   # v2: caught via the rim
    assert r["rim_mountain_share"] >= 0.5, r["rim_mountain_share"]
    assert 800.0 <= r["spill_depth_m"] <= 900.0, r["spill_depth_m"]
    assert r["spill_target"] in ("sea",), r["spill_target"]
    print("CASE 1 PASS: v1 kind=lowland (share 0.0) vs v2 kind_v2=mountain_enclosed "
          f"(rim_mountain_share={r['rim_mountain_share']}), spill_depth_m={r['spill_depth_m']}")
    return summ


def case2():
    """Synthetic 2: three nested closed basins -- inner(120m)/outer(150m floor, contains inner)/basin3(30m,
    contains outer) -- rims increasing inward (basin3_rim 180 < outer_rim 220 < inner_rim 300) so each stays a
    separate labelled component. Chain must resolve inner->outer->basin3->sea with basin3 flagged as receiving
    outer's overflow (a non-terminal receiver: it passes the flow on to the sea itself)."""
    H = W = 320
    yy, xx = np.indices((H, W))
    z = np.zeros((H, W), np.float64)
    cls = np.zeros((H, W), np.uint8)
    land_core = (yy >= 10) & (yy < 310) & (xx >= 10) & (xx < 310)
    z[land_core] = 50.0; cls[land_core] = 12       # ambient plain, open to the sea
    cy = cx = 160
    bands = [(85, 180.0), (70, 30.0), (45, 220.0), (35, 150.0), (20, 300.0), (15, 120.0)]
    for k, elev in bands:          # largest k first so smaller (inner) masks overwrite last
        m = within(yy, xx, cy, cx, k)
        z[m] = elev; cls[m] = 12
    land_final = cls != 0
    lake_id = np.zeros((H, W), np.int16)
    area = np.ones((H, W), np.float32)

    rows, lake_rows, summ, lab, depth = V2.compute(z, cls, lake_id, land_final, area, min_depth_m=0.5,
                                                     min_area_km2=10.0, rim_km=30.0, slug="synth2_nested")
    by_id = {r["id"]: r for r in rows}
    rows_sorted = sorted(rows, key=lambda r: r["area_km2"])
    print("CASE 2 rows (by area):")
    for r in rows_sorted:
        print(f"  id={r['id']} area_km2={r['area_km2']} max_depth_m={r['max_depth_m']} "
              f"spill_target={r['spill_target']} spill_chain={r['spill_chain']} "
              f"receives_spill_from={r['receives_spill_from']}")
    assert len(rows) == 3, len(rows)
    inner, outer, basin3 = rows_sorted    # areas: inner 900 < outer 3300 < basin3 11500
    assert abs(inner["area_km2"] - 900.0) < 1.0, inner["area_km2"]
    assert abs(outer["area_km2"] - 3300.0) < 1.0, outer["area_km2"]
    assert abs(basin3["area_km2"] - 11500.0) < 1.0, basin3["area_km2"]
    chain_inner = inner["spill_chain"].split("->")
    assert chain_inner == [str(inner["id"]), str(outer["id"]), str(basin3["id"]), "sea"], inner["spill_chain"]
    chain_outer = outer["spill_chain"].split("->")
    assert chain_outer == [str(outer["id"]), str(basin3["id"]), "sea"], outer["spill_chain"]
    chain_basin3 = basin3["spill_chain"].split("->")
    assert chain_basin3 == [str(basin3["id"]), "sea"], basin3["spill_chain"]
    # basin3 is a non-terminal receiver: it receives outer's overflow AND passes its own flow on to the sea
    assert str(outer["id"]) in basin3["receives_spill_from"].split(";"), basin3["receives_spill_from"]
    assert str(inner["id"]) in outer["receives_spill_from"].split(";"), outer["receives_spill_from"]
    print(f"CASE 2 PASS: chain inner({inner['id']})->outer({outer['id']})->basin3({basin3['id']})->sea; "
          f"basin3 receives_spill_from={basin3['receives_spill_from']} (non-terminal: its own chain continues to sea)")
    return summ


def case3():
    """Synthetic 3: Synthetic 1's basin with a lake (cls 2, lake_id 1) at its centre, same flat 150 m level.
    v1's main pass must show zero depression cells there (the lake seeds the fill); v2's lake table must expose
    the lake as outlet_found=False with its true spill ~850 m above its mapped surface."""
    H = W = 320
    yy, xx = np.indices((H, W))
    z = np.zeros((H, W), np.float64)
    cls = np.zeros((H, W), np.uint8)
    land_core = (yy >= 10) & (yy < 310) & (xx >= 10) & (xx < 310)
    z[land_core] = 200.0; cls[land_core] = 12
    cy = cx = 160
    floor = within(yy, xx, cy, cx, 25)
    ring = within(yy, xx, cy, cx, 45) & ~floor
    z[ring] = 1000.0; cls[ring] = 4
    z[floor] = 150.0; cls[floor] = 12
    lake = within(yy, xx, cy, cx, 5)      # 10x10 patch at the centre, SAME elevation as the floor
    cls[lake] = 2
    z[lake] = 150.0
    lake_id = np.zeros((H, W), np.int16)
    lake_id[lake] = 1
    land_final = cls != 0
    area = np.ones((H, W), np.float32)

    rows, lake_rows, summ, lab, depth = V2.compute(z, cls, lake_id, land_final, area, min_depth_m=0.5,
                                                     min_area_km2=10.0, rim_km=30.0, slug="synth3_lake_blind")
    dep_cells_in_basin = int((depth > 0.5)[floor].sum())
    print(f"CASE 3: main-pass depression cells inside the basin floor = {dep_cells_in_basin} "
          f"(v1's own seeds/fill, lake included as a seed)")
    print(f"CASE 3: main-pass retained rows = {len(rows)} -> {[r['id'] for r in rows]}")
    assert dep_cells_in_basin == 0, dep_cells_in_basin   # v1's blind spot reproduced
    assert len(rows) == 0, rows                          # the whole basin vanishes from v1's inventory

    assert len(lake_rows) == 1, lake_rows
    lr = lake_rows[0]
    print("CASE 3 lake row:", json.dumps(lr, indent=1))
    assert lr["surface_level_m"] == 150.0, lr["surface_level_m"]
    assert lr["flat_ok"] is True, lr
    assert lr["outlet_found"] is False, lr["outlet_found"]
    assert 800.0 <= lr["spill_depth_m"] <= 900.0, lr["spill_depth_m"]   # ~850 m above the mapped surface
    assert lr["spill_target"] == "sea", lr["spill_target"]
    print(f"CASE 3 PASS: v1 shows {dep_cells_in_basin} depression cells / {len(rows)} inventory rows for this "
          f"basin (blind); v2's lake table shows lake_id=1 outlet_found=False, spill_depth_m={lr['spill_depth_m']} "
          f"(true spill ~850 m above the surface), spill_target={lr['spill_target']}")
    return summ


if __name__ == "__main__":
    t0 = time.time()
    s1 = case1()
    s2 = case2()
    s3 = case3()
    dt = time.time() - t0
    peak = V2.peak_mem_mb()
    print(f"\nALL SYNTHETIC CASES PASSED in {dt:.2f} s; peak_mem_mb={peak}")
