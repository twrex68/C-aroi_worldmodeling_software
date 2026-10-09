"""builder_GV8 item 4: ~30 randomly sampled sea/fjord-mouth trunk_valley primaries (stratified by total_length_km
into three terciles, 10 each), to quantify v9(datum+per-station depth, mouth-zone flag OFF) vs v7 divergence by
distance inland -- bounding the migration risk for the ~1,205 sea/fjord primaries (and their ~145k wired children)
beyond the single LP_trunk_1 case already in the acceptance round. Restricted to NUMERIC receiving_level_m (sea/
fjord primaries only) so the R138 pending-lake-raise string never enters this sample -- a deliberate, documented
scope choice, not an oversight (the lake system is covered separately by acceptance test A).
"""
import json
import random
from pathlib import Path

import numpy as np

import extract_lib as L

HERE = Path(__file__).resolve().parent
OUT = HERE / "controls" / "migration_sample"
OUT.mkdir(parents=True, exist_ok=True)
LP_MEAN_STEP_KM = 0.5 * (2.246173509136839 + 1.8429919900679752)
RESIDUAL_FLOOR_M = 10.0
SEED = 20261006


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
    return ys, xs, frac, total


def backgrade_depth_m(feat, frac_array):
    r136 = feat["r136_2c"]
    rate = float(r136["backgrade_rate_m_per_km"])
    mouth_depth = float(feat["floor_depth_m_below_local_upland"])
    total_km = float(r136["total_length_km"])
    dist_km = frac_array * total_km  # trunk_valley only in this sample: frac=0 is the mouth
    return np.maximum(mouth_depth - rate * dist_km, RESIDUAL_FLOOR_M)


def build_single_trunk_pair(feat, out_dir):
    name = feat["id"]
    npz_path = out_dir / f"{name}.npz"
    json_path = out_dir / f"{name}.json"
    poly = np.array([[p["y"], p["x"]] for p in feat["centreline_native"]])
    ys, xs, frac, total = densify_for_npz(poly, step_km=0.3, mean_step=LP_MEAN_STEP_KM)
    np.savez(npz_path, trunk_centre_y=ys, trunk_centre_x=xs, trunk_centre_frac=frac)
    r136 = feat["r136_2c"]
    st_frac = np.array([s_["frac"] for s_ in feat["stations"]])
    st_depth = backgrade_depth_m(feat, st_frac)
    mini = dict(id=feat["id"], kind="trunk_valley", floor_depth_m_below_local_upland=feat["floor_depth_m_below_local_upland"],
                datum="receiving", receiving_level_m=float(r136["receiving_level_m"]),
                length_km_measured=float(r136["total_length_km"]),
                stations=[dict(frac=float(s_["frac"]), label=s_["label"], width_km=float(s_["width_km"]), depth_m=round(float(d_), 2))
                          for s_, d_ in zip(feat["stations"], st_depth)])
    json_path.write_text(json.dumps(dict(features=[mini]), indent=1), encoding="utf-8")
    return npz_path, json_path, (ys, xs, frac, total)


def main():
    data = L.read_verified()
    obj = json.loads(data.decode("utf-8"))
    cands = []
    for f in obj["features"]:
        if f.get("kind") != "trunk_valley":
            continue
        r136 = f.get("r136_2c")
        if not r136 or r136.get("role") != "primary":
            continue
        rk = r136.get("receiving_kind", "")
        rl = r136.get("receiving_level_m")
        if not isinstance(rl, (int, float)) or "SEA" not in str(rk).upper():
            continue
        cands.append(f)
    print(f"candidate sea/fjord trunk primaries (numeric receiving_level_m): {len(cands)}")

    lengths = np.array([c["r136_2c"]["total_length_km"] for c in cands])
    order = np.argsort(lengths)
    n = len(cands)
    terciles = [order[:n // 3], order[n // 3:2 * n // 3], order[2 * n // 3:]]
    rng = random.Random(SEED)
    chosen_idx = []
    for i, bucket in enumerate(terciles):
        pick = rng.sample(list(bucket), k=min(10, len(bucket)))
        chosen_idx.extend(pick)
        bl = lengths[bucket]
        print(f"tercile {i}: n={len(bucket)} length range [{bl.min():.1f}, {bl.max():.1f}] km -> picked {len(pick)}")

    chosen = [cands[i] for i in chosen_idx]
    manifest = []
    for feat in chosen:
        npz_path, json_path, dense = build_single_trunk_pair(feat, OUT)
        manifest.append(dict(id=feat["id"], total_length_km=feat["r136_2c"]["total_length_km"],
                              receiving_level_m=feat["r136_2c"]["receiving_level_m"],
                              mouth_depth_m=feat["floor_depth_m_below_local_upland"],
                              npz=str(npz_path), json=str(json_path)))
    (HERE / "migration_sample_manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(f"\n{len(manifest)} features sampled; manifest written to migration_sample_manifest.json")
    for m in manifest:
        print(" ", m["id"], f"{m['total_length_km']:.1f} km")


if __name__ == "__main__":
    main()
