"""Read-only: per-sheet (1) exact relative error of the production midpoint cell area vs the
exact affine-cell integral (1 - sinc(a/2) sinc(b/2)); (2) land cells whose footprint corner
passes beyond +-90 deg (or beyond the 84.375 world frame)."""
import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "v3_new_world/modeling/scripts"))
import cearoi_native_geom_v1 as G
import cearoi_metric_v1 as M

RF = ROOT / "v3_new_world/modeling/intermediates/rf1"
REFIT = RF / "c1/refit_drymatched_20260918"
slugs = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith", "kal_ushar", "karas_guran",
         "kethara", "lp", "maris", "sironia"]

def land_of(slug):
    for p in [RF / f"partition_20260924_v17b_{slug}/{slug}_partition.npz",
              RF / f"partition_20260920_v3/{slug}_partition.npz"]:
        if p.exists():
            z = np.load(p, allow_pickle=False)
            return p.relative_to(RF).as_posix(), z["land_final"]
    return None, None

def sinc(x):
    return np.sinc(x / np.pi)

out = []
for s in slugs:
    nt = G.NativeTransform.from_json(REFIT / s / "candidate_transform.json")
    c0, cy, cx = nt.lat_affine()           # lat(y,x) of cell centres, degrees
    a, b = np.radians(cx), np.radians(cy)  # latitude increment per column / per row (rad)
    mid_rel = 1 - sinc(a / 2) * sinc(b / 2)
    H, W = (int(v) for v in nt.source)
    src, land = land_of(s)
    # corner latitude extremes for every cell: centre +- (|cy|+|cx|)/2
    half = (abs(cy) + abs(cx)) / 2
    over90 = over_frame = 0; k_corner = None
    if land is not None:
        for y0 in range(0, H, 512):
            yy = np.arange(y0, min(H, y0 + 512))[:, None]
            xx = np.arange(W)[None, :]
            lat = c0 + cy * yy + cx * xx
            ext = np.abs(lat) + half
            L = land[y0:y0 + len(yy)]
            over90 += int((L & (ext > 90)).sum())
            over_frame += int((L & (ext > M.WORLD_LAT_MAX)).sum())
        if s == "kethara":
            k_corner = dict(land=bool(land[0, 8155]),
                            centre_lat=float(c0 + cx * 8155),
                            land_cells_in_top_row=int(land[0].sum()),
                            land_within_50px_of_corner=int(land[:50, -50:].sum()))
    lat_rng = [float(c0 + cy * y + cx * x) for y in (0, H - 1) for x in (0, W - 1)]
    out.append(dict(sheet=s, shape=[H, W], partition=src, step_km=[round(v, 4) for v in nt.mean_step_km()],
                    lat_corner_centres=[round(v, 3) for v in lat_rng],
                    midpoint_area_rel_error=float(mid_rel),
                    land_cells_footprint_beyond_90=over90,
                    land_cells_beyond_world_frame_84_375=over_frame, kethara_corner=k_corner))
print(json.dumps(out, indent=1))
