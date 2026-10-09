"""builder_GV8 item 4: aggregate v9(zone off) vs v7 divergence across the 30 sampled sea/fjord trunk primaries,
binned by distance inland (arc length from the mouth), and plot the distribution."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs" / "migration_sample"
CONTROLS = HERE / "controls" / "migration_sample"
LP_Y0W, LP_X0W = 23, 12
BINS_KM = [0, 10, 25, 50, 100, 200, 10000]
BIN_LABELS = ["0-10", "10-25", "25-50", "50-100", "100-200", "200+"]


def sample(z, cy, cx):
    iy = np.clip(np.round(cy - LP_Y0W).astype(np.int64), 0, z.shape[0] - 1)
    ix = np.clip(np.round(cx - LP_X0W).astype(np.int64), 0, z.shape[1] - 1)
    return z[iy, ix]


def main():
    manifest = json.loads((HERE / "migration_sample_manifest.json").read_text(encoding="utf-8"))
    results = json.loads((HERE / "migration_sample_results.json").read_text(encoding="utf-8"))

    per_bin_diffs = {lbl: [] for lbl in BIN_LABELS}
    per_feature_stats = []
    n_ok = 0
    for m in manifest:
        fid = m["id"]
        r7 = results.get(f"{fid}_v7")
        r9 = results.get(f"{fid}_v9")
        if not (r7 and r7.get("ok") and r9 and r9.get("ok")):
            per_feature_stats.append(dict(id=fid, status="MISSING_OR_FAILED"))
            continue
        n_ok += 1
        out7 = RUNS / f"{fid}_v7" / "lp_glacial.npy"
        out9 = RUNS / f"{fid}_v9" / "lp_glacial.npy"
        z7 = np.load(out7)
        z9 = np.load(out9)
        d = np.load(CONTROLS / f"{fid}.npz")
        cy, cx, cf = d["trunk_centre_y"], d["trunk_centre_x"], d["trunk_centre_frac"]
        arc = cf * m["total_length_km"]
        v7v = sample(z7, cy, cx)
        v9v = sample(z9, cy, cx)
        diff = np.abs(v9v - v7v)
        for lo, hi, lbl in zip(BINS_KM[:-1], BINS_KM[1:], BIN_LABELS):
            sel = (arc >= lo) & (arc < hi)
            if sel.any():
                per_bin_diffs[lbl].extend(diff[sel].tolist())
        per_feature_stats.append(dict(id=fid, status="OK", total_length_km=m["total_length_km"],
                                       max_abs_diff_m=round(float(diff.max()), 2),
                                       mean_abs_diff_m=round(float(diff.mean()), 2),
                                       diff_within_10km_m=round(float(diff[arc <= 10].mean()), 3) if (arc <= 10).any() else None))

    print(f"{n_ok}/{len(manifest)} feature pairs usable")
    summary = {}
    for lbl in BIN_LABELS:
        arr = np.array(per_bin_diffs[lbl])
        if arr.size == 0:
            summary[lbl] = None
            continue
        summary[lbl] = dict(n=int(arr.size), median=round(float(np.median(arr)), 2),
                             p90=round(float(np.percentile(arr, 90)), 2), max=round(float(arr.max()), 2),
                             mean=round(float(arr.mean()), 2))
        print(f"  {lbl:>8} km: n={summary[lbl]['n']:6d}  median={summary[lbl]['median']:7.2f} m  "
              f"p90={summary[lbl]['p90']:7.2f} m  max={summary[lbl]['max']:7.2f} m")

    (HERE / "migration_sample_summary.json").write_text(
        json.dumps(dict(n_features_ok=n_ok, n_features_total=len(manifest), bins=summary, per_feature=per_feature_stats), indent=1),
        encoding="utf-8")

    # ---- plot: median/p90/max |diff| vs distance-inland bin ----
    fig, ax = plt.subplots(figsize=(9, 5.5))
    xs = np.arange(len(BIN_LABELS))
    med = [summary[l]["median"] if summary[l] else np.nan for l in BIN_LABELS]
    p90 = [summary[l]["p90"] if summary[l] else np.nan for l in BIN_LABELS]
    mx = [summary[l]["max"] if summary[l] else np.nan for l in BIN_LABELS]
    ax.plot(xs, med, "o-", color="#1f77b4", label="median |v9-v7|")
    ax.plot(xs, p90, "s-", color="#ff7f0e", label="p90 |v9-v7|")
    ax.plot(xs, mx, "^-", color="#d62728", label="max |v9-v7|")
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{l} km" for l in BIN_LABELS])
    ax.set_xlabel("distance inland from the mouth")
    ax.set_ylabel("|v9 - v7| floor elevation (m)")
    ax.set_title(f"Migration risk: v9(datum+per-station depth, zone OFF) vs v7, {n_ok} sampled sea/fjord trunk primaries")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(HERE / "PLATE_migration_sample_divergence.png", dpi=130)
    plt.close(fig)

    # ---- per-feature scatter: max diff vs length ----
    ok_feats = [f for f in per_feature_stats if f["status"] == "OK"]
    fig2, ax2 = plt.subplots(figsize=(8, 5.5))
    ax2.scatter([f["total_length_km"] for f in ok_feats], [f["max_abs_diff_m"] for f in ok_feats], color="#1f77b4")
    ax2.set_xlabel("feature total length (km)")
    ax2.set_ylabel("max |v9-v7| along the reach (m)")
    ax2.set_title("Per-feature max divergence vs stroke length")
    ax2.grid(alpha=0.3)
    fig2.tight_layout()
    fig2.savefig(HERE / "PLATE_migration_sample_by_length.png", dpi=130)
    plt.close(fig2)
    print("plots written")


if __name__ == "__main__":
    main()
