"""Final merge + evidence-plate step for the KT exhaustive re-carve harness. Safe to run at ANY point (on a
partial result set mid-run, or after the full 9,406-feature batch completes) -- it only reads
<out-dir>/results/*.json + <out-dir>/runs/<id>/kal_torith_glacial.npy, never touches the harness's own state.

Produces:
  <out-dir>/merged/kal_torith_carved_merged.npy   -- elementwise-min combine of every ok=True feature's glacial.npy
                                                      against the Stage-D baseline (same method as the prior
                                                      round's carve_batch.py combine step)
  <out-dir>/merged/merge_summary.json             -- n_ok/n_failed/touched_px/depth stats
  <out-dir>/merged/PLATE_KT_before_after_profiles.png   -- real long-profiles, one trunk per R141 zone (+ KT_trunk_3)
  <out-dir>/merged/PLATE_KT_carve_vs_markings_real.png  -- the placement overlay (R140-5 panel A) with the REAL
                                                      carved depth wash now added (panel B), wherever carved
"""
import argparse
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
RF = PROJECT / "v3_new_world" / "modeling" / "intermediates" / "rf1"
SCRIPTS = PROJECT / "v3_new_world" / "modeling" / "scripts"
ARCHIVE_CODE = PROJECT / "v3_new_world" / "modeling" / "intermediates" / "archive_s12_20260925" / "session_ce718594_20261004_06" / "builder_RET"


def hillshade(z, dy_km, dx_km, az_deg=315.0, alt_deg=45.0):
    gy, gx = np.gradient(z.astype(np.float64), dy_km * 1000.0, dx_km * 1000.0)
    a_ = np.radians(az_deg); h_ = np.radians(alt_deg)
    v = (np.sin(h_) + np.cos(h_) * (gx * np.cos(a_) - gy * np.sin(a_))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(v, 0, 1)


def merge(out_dir: Path, lem_dir: Path, slug="kal_torith"):
    """The harness (kt_exhaustive_carve_harness.py) folds each feature's glacial.npy into a RUNNING combine
    immediately after that feature succeeds, then deletes the bulky per-feature array (disk footprint -- a
    full per-feature output is ~41 MB; at 9,406 features that is ~385 GB if kept, so the harness never keeps
    more than the one running array on disk). This function therefore reads that running array directly
    rather than re-scanning per-feature .npy files, which mostly no longer exist by the time this runs. It
    still scans results/*.json for the ok/fail counts (those small JSON reports ARE kept, as the audit trail)."""
    results_dir = out_dir / "results"
    baseline = np.load(lem_dir / f"{slug}_lem.npy").astype(np.float32)
    running_path = out_dir / "merged" / f"{slug}_carved_running.npy"
    if running_path.exists():
        combined = np.load(running_path).astype(np.float32)
    else:
        combined = baseline.copy()
    n_ok = n_fail = 0
    ok_ids = []
    for rp in sorted(results_dir.glob("*.json")):
        try:
            meta = json.loads(rp.read_text(encoding="utf-8"))
        except Exception:
            n_fail += 1
            continue
        if meta.get("ok"):
            n_ok += 1
            ok_ids.append(meta["feature_id"])
        else:
            n_fail += 1
    touched = int((combined != baseline).sum())
    depth = np.clip(baseline - combined, 0, None)
    summary = dict(n_ok=n_ok, n_failed_or_missing=n_fail, touched_px=touched,
                   max_deepening_m=float(depth.max()) if touched else 0.0,
                   mean_deepening_m_where_touched=float(depth[depth > 0].mean()) if touched else 0.0,
                   ok_feature_ids_sample=ok_ids[:20], n_ok_feature_ids_total=len(ok_ids))
    out = out_dir / "merged"
    out.mkdir(exist_ok=True)
    np.save(out / f"{slug}_carved_merged.npy", combined)
    (out / "merge_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    return combined, baseline, summary, ok_ids


def plot_profiles(control, out_dir, lem_dir, baseline, combined, ok_ids, slug="kal_torith"):
    rep = json.loads((lem_dir / "report.json").read_text(encoding="utf-8"))
    cy0, cx0 = rep["window"][0], rep["window"][1]
    by_id = {f["id"]: f for f in control["features"]}
    step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
    prof = control.get("r141_density_profile", {}).get("trunk_profile", {})

    picks = []
    seen_zones = set()
    for tid, v in prof.items():
        if v["zone"] not in seen_zones and tid in ok_ids:
            picks.append(tid); seen_zones.add(v["zone"])
    for extra in ["KT_trunk_3"]:
        if extra in ok_ids and extra not in picks:
            picks.append(extra)
    picks = picks[:6]
    if not picks:
        print("no carved trunks available yet for the profile plate (nothing ok in results/ matches a trunk)")
        return

    fig, axes = plt.subplots(len(picks), 1, figsize=(11, 3.2 * len(picks)), dpi=120, squeeze=False)
    for ax, tid in zip(axes[:, 0], picks):
        f = by_id[tid]
        poly = np.array([[p["y"], p["x"]] for p in f["centreline_native"]])
        iy = np.clip(np.round(poly[:, 0] - cy0).astype(int), 0, baseline.shape[0] - 1)
        ix = np.clip(np.round(poly[:, 1] - cx0).astype(int), 0, baseline.shape[1] - 1)
        z_before = baseline[iy, ix]; z_after = combined[iy, ix]
        cum = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(poly[:, 0]), np.diff(poly[:, 1])) * step_km)])
        ax.plot(cum, z_before, color="saddlebrown", linewidth=1.8, label="before (Stage-D baseline)")
        ax.plot(cum, z_after, color="navy", linewidth=1.8, label="after (real v9 carve, merged)")
        ax.axhline(0, color="deepskyblue", linestyle=":", linewidth=1)
        target = -f["floor_depth_m_below_local_upland"]
        ax.axhline(target, color="red", linestyle="--", linewidth=1, label=f"design mouth target {target:.1f} m")
        zone = prof.get(tid, {}).get("zone", "n/a")
        ax.set_title(f"{tid}  (zone={zone})", fontsize=10)
        ax.set_xlabel("arc length from mouth (km)"); ax.set_ylabel("elevation (m)")
        ax.legend(fontsize=7); ax.grid(alpha=0.3)
    fig.suptitle("KT exhaustive re-carve -- real before/after long-profiles (R140-5)", fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    out_path = out_dir / "merged" / "PLATE_KT_before_after_profiles.png"
    fig.savefig(out_path, facecolor="white")
    print("wrote", out_path)


def plot_markings_vs_real_carve(control, out_dir, lem_dir, baseline, combined, slug="kal_torith"):
    rep = json.loads((lem_dir / "report.json").read_text(encoding="utf-8"))
    cy0, cx0 = rep["window"][0], rep["window"][1]
    ch, cw = baseline.shape
    dy_km, dx_km = control["mean_step_km"]["dy"], control["mean_step_km"]["dx"]
    land = baseline > 0.0
    hs = hillshade(baseline, dy_km, dx_km)
    base = 0.35 + 0.65 * hs
    rgb = np.zeros(baseline.shape + (3,), np.float64)
    land_tint = np.array([0.80, 0.74, 0.58])
    for c in range(3):
        rgb[..., c] = np.where(land, base * land_tint[c] * 255.0, 0.0)
    img = rgb.astype(np.uint8)
    img[~land] = (120, 160, 195)
    depth = np.clip(baseline - combined, 0, None)
    a = np.clip(depth / 400.0, 0, 1) * 0.8
    col = np.array([30, 80, 200], np.float64)
    imgf = img.astype(np.float64)
    for c in range(3):
        imgf[..., c] = imgf[..., c] * (1 - a) + col[c] * a
    img = np.clip(imgf, 0, 255).astype(np.uint8)

    raw = json.loads((ARCHIVE_CODE / "extractions" / "KT-F1_extracted.json").read_text(encoding="utf-8"))
    fig, ax = plt.subplots(figsize=(16, 16), dpi=120)
    ax.imshow(img, origin="upper")
    for comp_list, color, lw in [(raw["red"]["components"], (0.89, 0.09, 0.18), 1.4),
                                  (raw["orange"]["components"], (0.95, 0.39, 0.14), 0.8)]:
        for c in comp_list:
            for poly in [c["main_poly_native"]] + [b["poly_native"] for b in c["branches"]]:
                pts = np.array(poly)
                if len(pts) > 1:
                    ax.plot(pts[:, 1] - cx0, pts[:, 0] - cy0, color=color, linewidth=lw, alpha=0.85)
    n_deep = int((depth > 1.0).sum())
    ax.set_title(f"KT real carve-vs-markings, depth wash (R140-5) -- {n_deep:,} px deepened >1 m so far", fontsize=12)
    out_path = out_dir / "merged" / "PLATE_KT_carve_vs_markings_real.png"
    fig.tight_layout()
    fig.savefig(out_path, facecolor="white")
    print("wrote", out_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--control", required=True)
    ap.add_argument("--lem", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    lem_dir = Path(args.lem)
    control = json.loads(Path(args.control).read_text(encoding="utf-8"))

    combined, baseline, summary, ok_ids = merge(out_dir, lem_dir)
    print("merge summary:", json.dumps(summary, indent=1))
    plot_profiles(control, out_dir, lem_dir, baseline, combined, ok_ids)
    plot_markings_vs_real_carve(control, out_dir, lem_dir, baseline, combined)


if __name__ == "__main__":
    main()
