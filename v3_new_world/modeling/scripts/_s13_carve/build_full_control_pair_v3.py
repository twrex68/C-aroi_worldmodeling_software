"""write_pair v3: emits ALL features of a control (or a given --feature-ids subset) into ONE npz pair with
fid-prefixed dense-array keys ("{id}__centre_y/__centre_x/__centre_frac"), for l3_glacial_v10.py's per-feature
npz contract. The per-feature control-json entries carry the SAME datum/receiving_level_m logic as the reviewed
carve_lib.py candidate (carve_lib_patch/), applied per feature -- preserved, not re-decided.
"""
import argparse
import json
from pathlib import Path

import numpy as np

WORK = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\7a3d7531-f397-4655-8683-474bf2a60517\scratchpad\s13_ke_kt_work")
DELIV = WORK / "deliverables"


def densify_for_npz(poly, step_km, mean_step):
    poly = np.asarray(poly, dtype=np.float64)
    seg_km = np.hypot(np.diff(poly[:, 0]), np.diff(poly[:, 1])) * mean_step
    cum = np.concatenate([[0.0], np.cumsum(seg_km)])
    total = cum[-1] if cum[-1] > 0 else 1e-6
    n = max(int(total / step_km), len(poly) * 2, 4)
    targets = np.linspace(0, total, n)
    ys = np.interp(targets, cum, poly[:, 0])
    xs = np.interp(targets, cum, poly[:, 1])
    frac = targets / total
    return ys, xs, frac


def feat_json_dict(feat):
    fj = {k: feat[k] for k in ("id", "kind", "stations", "floor_depth_m_below_local_upland") if k in feat}
    r2c = feat.get("r136_2c")
    if r2c is not None and "receiving_level_m" in r2c:
        fj["datum"] = "receiving"
        fj["receiving_level_m"] = r2c["receiving_level_m"]
    return fj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--control", required=True)
    ap.add_argument("--out-prefix", required=True, help="writes <out-prefix>.npz and <out-prefix>.json")
    ap.add_argument("--feature-ids", nargs="*", default=None)
    args = ap.parse_args()

    control = json.loads(Path(args.control).read_text(encoding="utf-8"))
    mean_step = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
    feats = control["features"]
    if args.feature_ids:
        wanted = set(args.feature_ids)
        feats = [f for f in feats if f["id"] in wanted]
    feats = sorted(feats, key=lambda f: f["id"])

    npz_arrays = {}
    json_feats = []
    n_trunk = n_trib = 0
    for f in feats:
        poly = np.array([[p["y"], p["x"]] for p in f["centreline_native"]])
        ys, xs, frac = densify_for_npz(poly, 0.3, mean_step)
        fid = f["id"]
        npz_arrays[f"{fid}__centre_y"] = ys
        npz_arrays[f"{fid}__centre_x"] = xs
        npz_arrays[f"{fid}__centre_frac"] = frac
        json_feats.append(feat_json_dict(f))
        if f["kind"] == "trunk_valley":
            n_trunk += 1
        else:
            n_trib += 1

    npz_path = Path(f"{args.out_prefix}.npz")
    json_path = Path(f"{args.out_prefix}.json")
    npz_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(npz_path, **npz_arrays)
    json_path.write_text(json.dumps(dict(features=json_feats), indent=1), encoding="utf-8")
    print(f"wrote {npz_path} ({npz_path.stat().st_size/1e6:.1f} MB, {len(npz_arrays)} arrays) and {json_path}")
    print(f"features: {len(feats)} total ({n_trunk} trunk_valley, {n_trib} tributary_valley)")


if __name__ == "__main__":
    main()
