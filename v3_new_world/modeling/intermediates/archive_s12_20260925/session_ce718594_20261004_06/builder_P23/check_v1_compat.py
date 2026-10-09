#!/usr/bin/env python3
"""Compares a v1 run directory against a v2 run (same real-sheet inputs, v2's optional mask/continent-id inputs
absent -- the null path): (1) every v1-named summary.json key must match exactly; (2) every v1 CSV column, for
every row keyed by component id, must match exactly; (3) the depression_labels.npz arrays (labels, depth_m) must
be np.array_equal. Usage: python check_v1_compat.py <v1_out_dir> <v2_out_dir> <slug>"""
import csv
import json
import sys

import numpy as np

V1_SUMMARY_KEYS = ["producer", "date", "slug", "label", "heights", "heights_sha256", "partition", "basins",
                   "shape", "params", "land_km2", "depression_land_share", "components_total", "all",
                   "ge_1000km2", "ge_1000km2_mountain", "ge_1000km2_mixed", "ge_1000km2_lowland", "ge_100km2",
                   "deeper_than_100m", "deeper_than_100m_and_ge_1000km2", "producer_overlap"]
# "producer"/"date"/"label"/"heights" legitimately differ (v2 says its own name; label text differs by run;
# "date" is today's date either way) -- compared separately / not required equal.
V1_SUMMARY_KEYS_MUST_MATCH = ["heights_sha256", "partition", "basins", "shape", "params", "land_km2",
                              "depression_land_share", "components_total", "all", "ge_1000km2",
                              "ge_1000km2_mountain", "ge_1000km2_mixed", "ge_1000km2_lowland", "ge_100km2",
                              "deeper_than_100m", "deeper_than_100m_and_ge_1000km2", "producer_overlap"]
V1_CSV_COLUMNS = ["id", "sink_y", "sink_x", "lat", "lon", "area_km2", "max_depth_m", "volume_km3",
                  "mountain_share", "kind", "range_km2", "lone_km2", "hill_km2", "margin_km2", "plain_km2",
                  "valley_km2", "corridor_km2", "rift_km2", "producer_sanctioned_share", "producer_unresolved_share",
                  "producer_label"]


def load_csv(p):
    with open(p, newline="", encoding="utf-8") as f:
        return {row["id"]: row for row in csv.DictReader(f)}


def main():
    v1_dir, v2_dir, slug = sys.argv[1], sys.argv[2], sys.argv[3]
    ok = True

    s1 = json.loads(open(f"{v1_dir}/summary.json", encoding="utf-8").read())
    s2 = json.loads(open(f"{v2_dir}/summary.json", encoding="utf-8").read())
    print("=== summary.json v1-named keys ===")
    for k in V1_SUMMARY_KEYS_MUST_MATCH:
        a, b = s1.get(k), s2.get(k)
        same = a == b
        ok &= same
        print(f"  {k}: {'MATCH' if same else 'DIFFER'}" + ("" if same else f"  v1={a!r} v2={b!r}"))

    print("\n=== basin_inventory.csv v1 columns (keyed by component id) ===")
    r1 = load_csv(f"{v1_dir}/basin_inventory.csv")
    r2 = load_csv(f"{v2_dir}/basin_inventory.csv")
    same_ids = set(r1) == set(r2)
    ok &= same_ids
    print(f"  row id sets equal: {same_ids} (v1 n={len(r1)}, v2 n={len(r2)})")
    n_diff = 0
    for rid in r1:
        row1, row2 = r1[rid], r2.get(rid, {})
        for col in V1_CSV_COLUMNS:
            if col not in row1:
                continue
            if row1.get(col, "") != row2.get(col, ""):
                n_diff += 1
                if n_diff <= 10:
                    print(f"  DIFFER id={rid} col={col}: v1={row1.get(col)!r} v2={row2.get(col)!r}")
    ok &= (n_diff == 0)
    print(f"  total differing (id, column) pairs across v1's own columns: {n_diff}")

    print("\n=== depression_labels.npz (np.array_equal) ===")
    d1 = np.load(f"{v1_dir}/{slug}_depression_labels.npz")
    d2 = np.load(f"{v2_dir}/{slug}_depression_labels.npz")
    lab_eq = np.array_equal(d1["labels"], d2["labels"])
    depth_eq = np.array_equal(d1["depth_m"], d2["depth_m"])
    ok &= lab_eq and depth_eq
    print(f"  labels np.array_equal: {lab_eq}")
    print(f"  depth_m np.array_equal: {depth_eq}")

    print(f"\n=== OVERALL V1-COMPAT: {'PASS' if ok else 'FAIL'} ===")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
