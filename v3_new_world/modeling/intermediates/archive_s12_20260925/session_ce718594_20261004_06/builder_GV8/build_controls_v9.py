"""builder_GV8: v9 control fixtures -- same features as build_controls.py (v8), now with per-station "depth_m"
[PROPOSED] derived from each feature's own r136_2c.backgrade_rate_m_per_km (the R136-2 "5 m per 8-15 km" rule,
already pre-computed per feature as a single rate in the live control -- see r136_2c_summary.backgrade_km_choice),
and with R138-aware receiving_level_m handling: AUTHOR_RULINGS_2026-10-06_R138.md raises the LP 4-lake system to
>=500 m; the live control marks affected features' r136_2c.receiving_level_m with a pending-resolution STRING
("design >=500m, resolve actual at chain time (R138)") and keeps the pre-raise number in a sibling
receiving_level_m_baseline_current field. Per the coordinator: use receiving_level_m_baseline_current for the
carve test, note that the level is pending the raise, and the v8/v9 engine mechanics are unaffected (only which
number reaches `--control` changes, never producer code).

Backgrade reference point per kind (mirrors l3_glacial_v9.py's own DOWNSTREAM_REVERSED convention, which is itself
read-only reused, not changed, by this script): a trunk_valley's distance-from-mouth = frac * total_length_km
(frac=0 is the mouth); a tributary_valley's distance-from-its-outlet(the junction) = (1 - frac) * total_length_km
(frac=1 is the junction, where it inherits the parent's depth). depth(dist_km) = max(mouth_depth -
backgrade_rate_m_per_km * dist_km, 10.0) -- the 10 m residual floor is r136_2c's own documented note.
"""
import json
from pathlib import Path

import numpy as np

import extract_lib as L

OUT = Path(__file__).resolve().parent / "controls"
OUT.mkdir(exist_ok=True)

LP_MEAN_STEP_KM = 0.5 * (2.246173509136839 + 1.8429919900679752)
RESIDUAL_FLOOR_M = 10.0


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


def resolve_receiving_level(feat, notes):
    r136 = feat["r136_2c"]
    rl = r136["receiving_level_m"]
    if isinstance(rl, (int, float)):
        return float(rl), None
    # pending-resolution string (R138): fall back to the recorded pre-raise baseline
    baseline = r136.get("receiving_level_m_baseline_current")
    if baseline is None:
        raise AssertionError(f"{feat['id']}: receiving_level_m is non-numeric ({rl!r}) and no receiving_level_m_baseline_current is present")
    note = f"R138 PENDING: live receiving_level_m={rl!r}; using receiving_level_m_baseline_current={baseline} for this carve test (the post-raise level is not yet resolved; engine mechanics unaffected per R138-1 impl note)"
    notes.append((feat["id"], note))
    return float(baseline), note


def backgrade_depth_m(feat, frac_array):
    r136 = feat["r136_2c"]
    rate = float(r136["backgrade_rate_m_per_km"])
    mouth_depth = float(feat["floor_depth_m_below_local_upland"])  # == r136_2c.mouth_depth_below_receiving_m
    total_km = float(r136["total_length_km"])
    if feat["kind"] == "trunk_valley":
        dist_km = frac_array * total_km            # frac=0 (mouth) -> dist 0
    else:
        dist_km = (1.0 - frac_array) * total_km     # frac=1 (junction) -> dist 0
    return np.maximum(mouth_depth - rate * dist_km, RESIDUAL_FLOOR_M)


def build_pair(name, feats, notes, mean_step=LP_MEAN_STEP_KM):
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

        mini = {k: feat[k] for k in ("id", "kind", "floor_depth_m_below_local_upland") if k in feat}
        receiving_level_m, note = resolve_receiving_level(feat, notes)
        mini["datum"] = "receiving"
        mini["receiving_level_m"] = receiving_level_m
        mini["length_km_measured"] = float(feat["r136_2c"]["total_length_km"])  # v9 item 3 needs this for the mouth-zone arc test
        if note:
            mini["_r138_note"] = note

        st_frac = np.array([s_["frac"] for s_ in feat["stations"]], np.float64)
        st_depth = backgrade_depth_m(feat, st_frac)
        mini["stations"] = [dict(frac=float(s_["frac"]), label=s_["label"], width_km=float(s_["width_km"]),
                                  depth_m=round(float(d_), 2))
                             for s_, d_ in zip(feat["stations"], st_depth)]
        mini_feats.append(mini)
    np.savez(npz_path, **arrays)
    json_path.write_text(json.dumps(dict(features=mini_feats), indent=1), encoding="utf-8")
    return npz_path, json_path, dense_by_fid


def main():
    data = L.read_verified()
    notes = []
    feats = {fid: L.extract_feature(data, fid) for fid in ("LP_trunk_1", "LP_trunk_771", "LP_branch_LP_trunk_771_r1")}
    for fid, f in feats.items():
        r136 = f["r136_2c"]
        rl, _ = resolve_receiving_level(f, [])
        print(fid, "role=", r136["role"], "receiving_level_m(raw)=", r136["receiving_level_m"], "-> resolved=", rl,
              "mouth_depth=", f["floor_depth_m_below_local_upland"], "backgrade_rate=", r136["backgrade_rate_m_per_km"],
              "total_km=", r136["total_length_km"])

    build_pair("A_lake_LP_trunk_771_v9", [feats["LP_trunk_771"]], notes)
    build_pair("B_sea_LP_trunk_1_v9", [feats["LP_trunk_1"]], notes)
    build_pair("C_junction_LP_trunk_771_pair_v9", [feats["LP_trunk_771"], feats["LP_branch_LP_trunk_771_r1"]], notes)

    print("\nR138 notes:")
    for fid, note in notes:
        print(" ", fid, "->", note)
    print("\ncontrols written to", OUT)


if __name__ == "__main__":
    main()
