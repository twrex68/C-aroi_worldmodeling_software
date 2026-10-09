"""Step 4 of the brief: measure how far the author's own line sits from the FINAL label boundary (after
two_sided_split's nearest-seed assignment), in both native px and plate DISPLAY px (native / f). For every
native row in the author's drawn range, search a window around the authored column for the nearest 1<->2 label
transition and record the offset. Reports per-sheet max/mean/percentiles, in both units, plus the worst rows
for inspection."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cid_lib2 as L
from plate_geom import downsample_factor

WORKDIR = Path(__file__).resolve().parent
SEARCH_WINDOW_PX = 1500  # native px either side of the authored column to look for the nearest 1<->2 transition

SHEETS = ["lp", "arisca_ulthwain"]


def nearest_transition_col(cid_row: np.ndarray, target_col: float, window: int):
    W = len(cid_row)
    c0 = max(0, int(round(target_col)) - window)
    c1 = min(W, int(round(target_col)) + window + 1)
    seg = cid_row[c0:c1]
    # transition between consecutive cells where one is 1 and the other is 2 (adjacent, both land, opposite labels)
    is1 = seg == 1
    is2 = seg == 2
    trans = (is1[:-1] & is2[1:]) | (is2[:-1] & is1[1:])
    idx = np.where(trans)[0]
    if len(idx) == 0:
        return None
    # boundary position = midpoint between the two transitioning cells, in native col coords
    positions = c0 + idx + 0.5
    best = positions[np.argmin(np.abs(positions - target_col))]
    return float(best)


def main():
    report = json.loads((WORKDIR / "run_report2.json").read_text(encoding="utf-8"))
    out = {}
    for slug in SHEETS:
        cid = np.load(WORKDIR / f"{slug}_continent_ids.npy")
        H, W = cid.shape
        f = downsample_factor(H, W)
        extract = report["sheets"][slug]["line_extraction"]
        gap = report["sheets"][slug]["gap_and_extension"]
        r_lo, r_hi = gap["drawn_row_range"]

        # rebuild the dense per-row authored column for the drawn range (same interpolation as the build step)
        # by re-extracting knots directly (cheap, and keeps this script independent/auditable)
        if slug == "lp":
            corrected = L.ROOT / "Review" / "Cearoi reference images" / "lp_continent_split_plate- corrected.png"
        else:
            corrected = L.ROOT / "Review" / "Cearoi reference images" / "arisca_ulthwain_continent_split_plate corrected.png"
        draft_dir = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_CID")
        draft_plate = draft_dir / f"{slug}_continent_split_plate.png"
        corr_rgb, draft_rgb, diff, _ = L.registration_diff(corrected, draft_plate)
        row_native, col_native, _ = L.authored_knots_native(slug, H, W, corr_rgb, diff)

        rows = np.arange(r_lo, r_hi + 1)
        cols = np.interp(rows, row_native, col_native)

        deviations_native = []
        worst = []
        no_transition_rows = []
        for r, c in zip(rows, cols):
            tcol = nearest_transition_col(cid[r], c, SEARCH_WINDOW_PX)
            if tcol is None:
                no_transition_rows.append(int(r))
                continue
            dev = abs(tcol - c)
            deviations_native.append(dev)
            worst.append((dev, int(r), float(c), tcol))
        deviations_native = np.array(deviations_native)
        worst.sort(key=lambda t: -t[0])
        out[slug] = dict(
            f=f, n_rows_checked=len(rows), n_rows_no_transition_found=len(no_transition_rows),
            no_transition_rows_sample=no_transition_rows[:10],
            dev_native_px=dict(
                max=float(deviations_native.max()) if len(deviations_native) else None,
                mean=float(deviations_native.mean()) if len(deviations_native) else None,
                p50=float(np.percentile(deviations_native, 50)) if len(deviations_native) else None,
                p95=float(np.percentile(deviations_native, 95)) if len(deviations_native) else None,
                p99=float(np.percentile(deviations_native, 99)) if len(deviations_native) else None,
            ),
            dev_display_px=dict(
                max=float(deviations_native.max() / f) if len(deviations_native) else None,
                mean=float(deviations_native.mean() / f) if len(deviations_native) else None,
                p50=float(np.percentile(deviations_native, 50) / f) if len(deviations_native) else None,
                p95=float(np.percentile(deviations_native, 95) / f) if len(deviations_native) else None,
                p99=float(np.percentile(deviations_native, 99) / f) if len(deviations_native) else None,
            ),
            worst_5=[dict(dev_native_px=w[0], row=w[1], authored_col=w[2], boundary_col=w[3]) for w in worst[:5]],
        )
    with open(WORKDIR / "deviation_report.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
