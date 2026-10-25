# REUSE CHECK: Stage D v52 supplies _fill_from_edge and its rows-up inverse;
# the v52 checkpoint, trace, and prior H7 records are reused, not regenerated.
"""Read-only analysis of the one approved LP H7 suboperator trace."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import l3_mountain_lem_v52 as D  # noqa: E402

B = ROOT / "v3_new_world/modeling/intermediates/rf1"
T = B / "h7_suboperator_trace_20261024_lp_g53_v1/trace.npz"
NEW = B / "mountain_lem_20261024_lp_h7_suboperator_v52"
OLD = B / "mountain_lem_20261024_lp_h7_crop_pittrace_v52"
TILE = B / "_work_mountain_lem_20261024_lp_h7_suboperator_v52/tile_0000.npz"
DEST = ROOT / "ChatGPT/world_model/evidence/LP_H7_20261024/h7_suboperator_readback_v1.json"
POINTS = {"F": (54, 142), "R": (66, 149)}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def native(z):
    h = z.shape[0]
    fy = h / 192
    q = (np.arange(192) + 0.5) * fy - 0.5
    q0 = np.clip(np.floor(q).astype(int), 0, h - 1)
    q1 = np.clip(q0 + 1, 0, h - 1)
    v = np.clip(q - q0, 0, 1)[:, None]
    b = ndimage.gaussian_filter1d(z.astype(np.float32).astype(np.float64), 0.5 * fy, axis=0, mode="nearest")
    return (b[q0] * (1 - v) + b[q1] * v).astype(np.float32)


def readings(z, points):
    fill = D._fill_from_edge(z, np.ones(z.shape, bool))
    return {key: dict(height_m=float(z[y, x]), spill_m=float(fill[y, x]),
                      depth_m=float(fill[y, x] - z[y, x]))
            for key, (y, x) in points.items()}


def main():
    if DEST.exists():
        raise SystemExit("REFUSED: readback result already exists")
    with np.load(T) as f:
        stack, steps, stages = f["z"], f["step"], f["stage"]
        meta = json.loads(str(f["metadata"]))
    expected = [(0, "model_start")] + [(s, name) for s in range(1, 6) for name in
        ("post_uplift", "post_incise", "post_sediment", "post_diffusion", "post_ceiling")]
    assert list(zip(steps.tolist(), stages.tolist())) == expected
    assert stack.shape == (26, 394, 192) and meta["window_yxhw"] == [1592, 4400, 192, 192]
    with np.load(TILE) as f:
        checkpoint = f["z"]
    domain = np.load(NEW / "lp_lem_domain.npy").astype(bool)
    raw = np.load(NEW / "lp_lem_raw.npy")
    last = native(stack[-1])
    assert np.array_equal(last, checkpoint)
    assert domain.shape == (192, 192) and domain.sum() == 13228
    assert np.array_equal(last[domain], raw[domain])
    names = ("lp_lem_start.npy", "lp_lem_raw.npy", "lp_lem.npy", "lp_lem_domain.npy")
    hashes = {name: dict(new=digest(NEW / name), prior=digest(OLD / name)) for name in names}
    assert all(v["new"] == v["prior"] for v in hashes.values())
    fy = 394 / 192
    mp = {key: (int(np.rint((y + 0.5) * fy - 0.5)), x) for key, (y, x) in POINTS.items()}
    rows = []
    for step, stage, z in zip(steps, stages, stack):
        n = native(z)
        rows.append(dict(step=int(step), stage=str(stage), model=readings(z, mp),
                         native=readings(n, POINTS)))
    result = dict(status="diagnostic_only", trace_sha256=digest(T),
                  source_sha256=meta["source_sha256"], checkpoint_sha256=digest(TILE),
                  output_sha256=hashes, owned_cells=int(domain.sum()),
                  checkpoint_full_equal=True, assembled_raw_owned_equal=True,
                  model_points_yx=mp, native_points_yx=POINTS, rows=rows)
    DEST.write_bytes((json.dumps(result, indent=2) + "\n").encode("utf-8"))
    print("readback", DEST, "rows", len(rows), "trace", result["trace_sha256"])
    for row in rows:
        print(row["step"], row["stage"], *(f"{grid}:{key}={row[grid][key]['depth_m']:.3f}m"
              for grid in ("model", "native") for key in POINTS))


if __name__ == "__main__":
    main()
