"""S13 W2 STEP 3 -- carve previews through the REAL pipeline: the installed, UNMODIFIED l3_glacial_v7.py
(sha256 de8cd11c..., hash-checked in ws_common) on builder_P1/outD_b (the real Stage D baseline for this window),
once per design feature (trunk or tributary), combined by elementwise MIN.

WHY per-feature, not per-layout: l3_glacial_v7.py's --control contract (plan r2 Sec4.1c/4.1d) is narrow BY
CONSTRUCTION -- for a given npz it reads exactly ONE dense centreline under the fixed key "trunk_centre_y/x/frac"
for every feature of kind trunk_valley in the json, and exactly one under "trib_centre_y/x/frac" for every
tributary_valley. Two trunk_valley features in one json would both be rasterized from the SAME npz arrays
(indistinguishable). This is a real, load-bearing limitation of the installed producer, not a bug introduced here
-- confirmed by reading l3_glacial_v7.py's source (KIND_TO_NPZ_PREFIX maps by KIND, not by feature id). THE
WORKAROUND used here, entirely from the unmodified installed script: run v7 once per feature (one trunk_valley OR
one tributary_valley per npz/json pair), each against the IDENTICAL baseline (builder_P1/outD_b), and combine the
N resulting <slug>_glacial.npy surfaces by an elementwise MINIMUM together with the untouched baseline. This is
mathematically identical to what v7's OWN internal Gap#1 fix already does to combine its native-trunk pass with
its control-only pass (plan r2 Sec4.1c item 1: "the two surfaces are combined by a POINTWISE MIN") extended from
2 to N independent passes: each single-feature control-only carve is a pure function of (zD, that one feature's
geometry/depth), so z_final = min(zD, z_ctrl_1, ..., z_ctrl_N) is exactly what a (hypothetical) N-feature-aware
version of v7 would produce via the same combination rule, PROVIDED features don't need to interact (they don't:
divides are not carved here, and the native Stage-D trunk network itself is held fixed since Stage D never reruns
in this preview -- the baseline's own channels are already in zD). This is new ORCHESTRATION code in this
workspace, not a modification of the installed producer; l3_glacial_v7.py itself is invoked byte-for-byte as
shipped, once per feature, and its own per-run gates/report are kept and aggregated, not discarded.

TRACTABILITY CAP (reported): every layout's FULL measured-density trunk set (sum = 24+51+35 = 110 across the three
layouts here) is in the persistent control JSON (the actual design). Carving all 110 trunks plus every one of
their 120+120+49=289 tributaries (399 total v7 runs) is possible at ~5-8s/run (~40-55 min) but was judged
excessive for a SMOKE TEST; PREVIEW_CAP=16 trunks per layout (evenly sampled by along-coast order, so the carved
subset spans the FULL coast, not one end) are carved WITH ALL of their own tributaries. Every run's elapsed time
and peak working set is recorded (ws_common.run_timed, the wmic-based method already established by
builder_G6/G7/P1/V42 -- no psutil/resource on this Windows host).
"""
import json
import time
from pathlib import Path

import numpy as np

import ws_common as C
import raster_lib as RL

OUT = C.WS / "carves"
OUT.mkdir(exist_ok=True)
PREVIEW_CAP = 16


def evenly_sample(trunks, cap):
    trunks_sorted = sorted(trunks, key=lambda f: f["centreline_local"][0]["y"] * 10000 + f["centreline_local"][0]["x"])
    # sort by along-coast arc order instead: use the mouth's position index as stored order (build_layout already
    # appends trunks in arc-position order since arc_positions is produced in increasing order by gamma_spacing's
    # cumulative sum) -- so plain list order IS arc order; just evenly subsample it.
    n = len(trunks)
    if n <= cap:
        return list(range(n))
    idxs = np.linspace(0, n - 1, cap)
    return sorted(set(int(round(i)) for i in idxs))


def write_pair(feat, out_dir, geom):
    prefix = "trunk" if feat["kind"] == "trunk_valley" else "trib"
    pts_local = [(p["y"], p["x"]) for p in feat["centreline_local"]]
    ys, xs, frac, total = C.densify_polyline(pts_local, geom, step_km=0.3)
    gy = ys + geom.win["y0"]; gx = xs + geom.win["x0"]
    npz_path = out_dir / f"{feat['id']}.npz"
    json_path = out_dir / f"{feat['id']}.json"
    np.savez(npz_path, **{f"{prefix}_centre_y": gy, f"{prefix}_centre_x": gx, f"{prefix}_centre_frac": frac})
    mini = dict(features=[{k: feat[k] for k in ("id", "kind", "stations", "floor_depth_m_below_local_upland",
                                                  "length_km_measured") if k in feat}])
    json_path.write_text(json.dumps(mini, indent=1), encoding="utf-8")
    return npz_path, json_path


def run_one(feat, geom, run_dir):
    npz_path, json_path = write_pair(feat, run_dir, geom)
    out_dir = run_dir / f"out_{feat['id']}"
    cmd = ["python", str(C.GLACIAL_V7), "--slug", C.SLUG, "--field", str(C.FIELD_DIR), "--lem", str(C.OUTD_B),
           "--out", str(out_dir), "--control", str(npz_path), "--control-set", "control_rcap=0.7;mono_max_extra_m=50"]
    log_path = run_dir / f"log_{feat['id']}.txt"
    meta = C.run_timed(cmd, log_path)
    meta["feature_id"] = feat["id"]; meta["kind"] = feat["kind"]
    report_path = out_dir / "control_carve_report.json"
    glacial_path = out_dir / f"{C.SLUG}_glacial.npy"
    ok = meta["return_code"] == 0 and glacial_path.exists()
    meta["ok"] = ok
    if ok and report_path.exists():
        meta["carve_report"] = json.loads(report_path.read_text(encoding="utf-8"))
    return meta, (glacial_path if ok else None)


def carve_layout(layout_id, design, geom, zD):
    trunks = [f for f in design["features"] if f["kind"] == "trunk_valley"]
    sel_idx = evenly_sample(trunks, PREVIEW_CAP)
    selected_trunks = [trunks[i] for i in sel_idx]
    sel_ids = set(f["id"] for f in selected_trunks)
    tribs = [f for f in design["features"] if f["kind"] == "tributary_valley" and f.get("joins") in sel_ids]
    to_carve = selected_trunks + tribs
    run_dir = OUT / layout_id
    run_dir.mkdir(parents=True, exist_ok=True)
    combined = zD.copy()
    runs_meta = []
    t_layout0 = time.time()
    for i, feat in enumerate(to_carve):
        meta, glacial_path = run_one(feat, geom, run_dir)
        runs_meta.append(meta)
        if glacial_path is not None:
            z = np.load(glacial_path)
            combined = np.minimum(combined, z)
        print(f"[{layout_id}] {i+1}/{len(to_carve)} {feat['id']} ({feat['kind']}) ok={meta['ok']} "
              f"elapsed={meta['elapsed_seconds']}s peak={meta['peak_ws_gb']}GB")
    total_elapsed = time.time() - t_layout0
    return dict(layout_id=layout_id, n_trunks_total=len(trunks), n_trunks_selected=len(selected_trunks),
                selected_trunk_ids=[f["id"] for f in selected_trunks], n_tribs_carved=len(tribs),
                n_runs=len(to_carve), total_elapsed_s=round(total_elapsed, 1), runs=runs_meta), combined


def main():
    geom = C.ETGeom()
    zD = np.load(C.OUTD_B / f"{C.SLUG}_lem.npy").astype(np.float32)
    print("zD shape", zD.shape, "sha256", C.sha256_array(zD)[:16])
    summary = {}
    for layout_id in ("L1", "L2", "L3"):
        design = json.loads((C.WS / f"control_{layout_id}_full.json").read_text(encoding="utf-8"))
        RL.assign_floor_depths(design, zD, geom)
        (C.WS / f"control_{layout_id}_full.json").write_text(json.dumps(design, indent=1), encoding="utf-8")
        info, combined = carve_layout(layout_id, design, geom, zD)
        out_path = OUT / f"{layout_id}_carved.npy"
        np.save(out_path, combined.astype(np.float32))
        info["carved_sha256"] = C.sha256_array(combined.astype(np.float32))
        info["touched_px"] = int((combined != zD).sum())
        info["lowered_m_p50"] = float(np.median(zD[combined != zD] - combined[combined != zD])) if info["touched_px"] else 0.0
        info["lowered_m_max"] = float(np.max(zD[combined != zD] - combined[combined != zD])) if info["touched_px"] else 0.0
        summary[layout_id] = info
        (OUT / f"{layout_id}_carve_summary.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
        print(layout_id, "DONE touched_px", info["touched_px"], "elapsed_s", info["total_elapsed_s"])
    (OUT / "all_carve_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print("ALL DONE")


if __name__ == "__main__":
    main()
