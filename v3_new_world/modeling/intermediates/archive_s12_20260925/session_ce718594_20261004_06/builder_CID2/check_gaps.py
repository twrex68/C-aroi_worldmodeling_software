"""Check whether the author's drawn line (its native row_native range, from extract_line_diag.json) stops short
of land that still needs a side assignment, on LP and Arisca-Ulthwain. For each sheet, look at rows OUTSIDE the
drawn row range and report how much land is there, and the great-circle distance (cearoi_metric_v1.gc_km) from
the line's nearest drawn endpoint to the first/last row that still has land in that gap (what the extension, if
any, would have to cover)."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
MOD = ROOT / "v3_new_world" / "modeling"
SCRIPTS = MOD / "scripts"
sys.path.insert(0, str(SCRIPTS))
import cearoi_s12_sheet_geom_v3 as SG
import cearoi_metric_v1 as M

RF = MOD / "intermediates" / "rf1"
WORKDIR = Path(__file__).resolve().parent

PARTITIONS = {
    "lp": RF / "partition_20261001_b1_cc_lp" / "lp_partition.npz",
    "arisca_ulthwain": RF / "partition_20261001_b1_cc_arisca_ulthwain" / "arisca_ulthwain_partition.npz",
}


def main():
    diag = json.loads((WORKDIR / "extract_line_diag.json").read_text(encoding="utf-8"))
    out = {}
    for slug, p in PARTITIONS.items():
        d = np.load(p, allow_pickle=True)
        land = np.asarray(d["land_final"], dtype=bool)
        H, W = land.shape
        g = SG.sheet_geom(slug, H, W)
        rr = diag[slug]["row_native_range"]
        r_lo = int(np.floor(max(0, rr[0])))
        r_hi = int(np.ceil(min(H - 1, rr[1])))

        def land_rows_land_count(r0, r1):
            if r0 > r1:
                return 0, []
            sub = land[r0:r1 + 1]
            counts = sub.sum(axis=1)
            rows_with_land = np.where(counts > 0)[0] + r0
            return int(counts.sum()), rows_with_land.tolist()

        above_total, above_rows = land_rows_land_count(0, r_lo - 1)
        below_total, below_rows = land_rows_land_count(r_hi + 1, H - 1)

        entry = dict(H=H, W=W, line_row_native_range=[r_lo, r_hi])
        if above_rows:
            first_land_row = min(above_rows)
            last_land_row = max(above_rows)
            # distance from the line's own top endpoint (r_lo) to the farthest land row needing coverage (first_land_row,
            # the land nearest the gap edge away from the line) and to the nearest land row (last_land_row, closest to line)
            mid_col = W // 2
            lat_line, lon_line = g.latlon(np.array([float(r_lo)]), np.array([float(mid_col)]))
            lat_far, lon_far = g.latlon(np.array([float(first_land_row)]), np.array([float(mid_col)]))
            lat_near, lon_near = g.latlon(np.array([float(last_land_row)]), np.array([float(mid_col)]))
            entry["above_gap"] = dict(
                n_land_px_in_gap=above_total,
                land_rows_in_gap_count=len(above_rows),
                first_land_row_from_top=first_land_row,
                last_land_row_before_line=last_land_row,
                gc_km_line_to_nearest_land=float(M.gc_km(lat_line[0], lon_line[0], lat_near[0], lon_near[0])),
                gc_km_line_to_farthest_land=float(M.gc_km(lat_line[0], lon_line[0], lat_far[0], lon_far[0])),
            )
        else:
            entry["above_gap"] = dict(n_land_px_in_gap=0, note="no land above the line's drawn extent")
        if below_rows:
            first_land_row = min(below_rows)
            last_land_row = max(below_rows)
            mid_col = W // 2
            lat_line, lon_line = g.latlon(np.array([float(r_hi)]), np.array([float(mid_col)]))
            lat_near, lon_near = g.latlon(np.array([float(first_land_row)]), np.array([float(mid_col)]))
            lat_far, lon_far = g.latlon(np.array([float(last_land_row)]), np.array([float(mid_col)]))
            entry["below_gap"] = dict(
                n_land_px_in_gap=below_total,
                land_rows_in_gap_count=len(below_rows),
                first_land_row_after_line=first_land_row,
                last_land_row_from_bottom=last_land_row,
                gc_km_line_to_nearest_land=float(M.gc_km(lat_line[0], lon_line[0], lat_near[0], lon_near[0])),
                gc_km_line_to_farthest_land=float(M.gc_km(lat_line[0], lon_line[0], lat_far[0], lon_far[0])),
            )
        else:
            entry["below_gap"] = dict(n_land_px_in_gap=0, note="no land below the line's drawn extent")
        out[slug] = entry
    with open(WORKDIR / "gap_check.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
