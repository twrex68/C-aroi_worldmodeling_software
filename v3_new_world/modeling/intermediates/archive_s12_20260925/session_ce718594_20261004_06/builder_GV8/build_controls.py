"""builder_GV8: build the three acceptance control_design.npz/.json pairs (v7's one-trunk[+one-tributary]
contract) from real features extracted out of control_LPF-b1_full.json, with the new v8 "datum"/"receiving_level_m"
fields added from each feature's own r136_2c block. Densification method (step_km=0.3, single mean-step isotropic
arc-length approximation) reimplemented read-only from builder_RET/code/carve_lib.py's own docstring-credited
method (not imported from another builder's workspace at runtime).
"""
import json
from pathlib import Path

import numpy as np

import extract_lib as L

OUT = Path(__file__).resolve().parent / "controls"
OUT.mkdir(exist_ok=True)

LP_MEAN_STEP_KM = 0.5 * (2.246173509136839 + 1.8429919900679752)  # from control_LPF-b1_full.json's own header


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


def build_pair(name, feats, mean_step=LP_MEAN_STEP_KM, with_datum=True):
    """feats: list of raw feature dicts (as extracted from the control file). Writes <name>.npz / <name>.json
    under controls/. Returns (npz_path, json_path, dense_by_fid) where dense_by_fid[fid] = (ys, xs, frac, total_km)."""
    npz_path = OUT / f"{name}.npz"
    json_path = OUT / f"{name}.json"
    arrays = {}
    mini_feats = []
    dense_by_fid = {}
    seen_kinds = set()
    for feat in feats:
        kind = feat["kind"]
        if kind in seen_kinds:
            raise AssertionError(f"{name}: v7's contract takes at most ONE feature per kind; duplicate kind={kind!r}")
        seen_kinds.add(kind)
        prefix = "trunk" if kind == "trunk_valley" else "trib"
        poly = np.array([[p["y"], p["x"]] for p in feat["centreline_native"]])
        ys, xs, frac, total = densify_for_npz(poly, step_km=0.3, mean_step=mean_step)
        arrays[f"{prefix}_centre_y"] = ys
        arrays[f"{prefix}_centre_x"] = xs
        arrays[f"{prefix}_centre_frac"] = frac
        dense_by_fid[feat["id"]] = (ys, xs, frac, total)
        mini = {k: feat[k] for k in ("id", "kind", "stations", "floor_depth_m_below_local_upland") if k in feat}
        if with_datum:
            r136 = feat.get("r136_2c")
            if r136 is None or "receiving_level_m" not in r136:
                raise AssertionError(f"{name}: feature {feat['id']!r} has no r136_2c.receiving_level_m to migrate")
            mini["datum"] = "receiving"
            mini["receiving_level_m"] = float(r136["receiving_level_m"])
        mini_feats.append(mini)
    np.savez(npz_path, **arrays)
    json_path.write_text(json.dumps(dict(features=mini_feats), indent=1), encoding="utf-8")
    return npz_path, json_path, dense_by_fid


def main():
    data = L.read_verified()
    feats = {fid: L.extract_feature(data, fid) for fid in ("LP_trunk_1", "LP_trunk_771", "LP_branch_LP_trunk_771_r1")}
    for fid, f in feats.items():
        r136 = f["r136_2c"]
        print(fid, "role=", r136["role"], "receiving_level_m=", r136["receiving_level_m"],
              "floor_depth_m_below_local_upland=", f["floor_depth_m_below_local_upland"],
              "mouth_abs_elevation_m=", r136.get("mouth_abs_elevation_m"))

    # test A: lake-draining trunk alone
    build_pair("A_lake_LP_trunk_771", [feats["LP_trunk_771"]], with_datum=True)
    # test B: sea-mouth primary trunk alone
    build_pair("B_sea_LP_trunk_1", [feats["LP_trunk_1"]], with_datum=True)
    # test C: junction pair (trunk + its branch), both carrying the lake's receiving level
    build_pair("C_junction_LP_trunk_771_pair", [feats["LP_trunk_771"], feats["LP_branch_LP_trunk_771_r1"]], with_datum=True)
    print("controls written to", OUT)


if __name__ == "__main__":
    main()
