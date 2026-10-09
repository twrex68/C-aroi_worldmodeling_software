"""Tune the yellow-stroke colour test. For each sheet: restrict to the diff (changed) region found by
registration_check.py, convert the corrected image to HSV, inspect the hue/sat/val distribution of ALL diff
pixels (not just the ones that already pass the brief's example rule), and compare several candidate rules by
how many image ROWS (within the stroke's bbox) they leave with zero matched pixels (a proxy for gaps the
morphological closing would have to bridge, or for a rule that is too strict and loses real stroke extent)."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
PRED = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_CID")
WORKDIR = Path(__file__).resolve().parent

PAIRS = {
    "lp": dict(
        corrected=ROOT / "Review" / "Cearoi reference images" / "lp_continent_split_plate- corrected.png",
        draft=PRED / "lp_continent_split_plate.png",
    ),
    "arisca_ulthwain": dict(
        corrected=ROOT / "Review" / "Cearoi reference images" / "arisca_ulthwain_continent_split_plate corrected.png",
        draft=PRED / "arisca_ulthwain_continent_split_plate.png",
    ),
}


def load_rgb(path: Path):
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8)


def rgb_to_hsv(rgb_u8):
    arr = rgb_u8.astype(np.float32) / 255.0
    maxc = arr.max(axis=-1)
    minc = arr.min(axis=-1)
    v = maxc
    delta = maxc - minc
    s = np.where(maxc > 0, delta / np.where(maxc == 0, 1, maxc), 0.0)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    h = np.zeros_like(maxc)
    mask = delta > 1e-6
    rc = (maxc == r) & mask
    gc = (maxc == g) & mask & ~rc
    bc = (maxc == b) & mask & ~rc & ~gc
    h[rc] = ((g[rc] - b[rc]) / delta[rc]) % 6
    h[gc] = (b[gc] - r[gc]) / delta[gc] + 2
    h[bc] = (r[bc] - g[bc]) / delta[bc] + 4
    h = h * 60.0
    return h, s, v


def main():
    out = {}
    for slug, p in PAIRS.items():
        corr = load_rgb(p["corrected"])
        draft = load_rgb(p["draft"])
        diff = np.any(corr != draft, axis=-1)
        ys, xs = np.where(diff)
        y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        sub_corr = corr[y0:y1 + 1, x0:x1 + 1]
        sub_diff = diff[y0:y1 + 1, x0:x1 + 1]
        h, s, v = rgb_to_hsv(sub_corr)
        diff_h = h[sub_diff]
        diff_s = s[sub_diff]
        diff_v = v[sub_diff]
        pct = lambda a, qs: {str(q): float(np.percentile(a, q)) for q in qs}
        entry = dict(
            bbox_yxyx=[int(y0), int(x0), int(y1), int(x1)],
            n_diff=int(sub_diff.sum()),
            hue_percentiles=pct(diff_h, [1, 5, 10, 25, 50, 75, 90, 95, 99]),
            sat_percentiles=pct(diff_s, [1, 5, 10, 25, 50, 75, 90, 95, 99]),
            val_percentiles=pct(diff_v, [1, 5, 10, 25, 50, 75, 90, 95, 99]),
        )
        rows_total = y1 - y0 + 1
        candidates = {
            "example_rgb_rule": (sub_corr[..., 0] > 180) & (sub_corr[..., 1] > 180) & (sub_corr[..., 2] < 120),
            "hue_30_70_sat_30": (h >= 30) & (h <= 70) & (s >= 0.30),
            "hue_25_75_sat_20": (h >= 25) & (h <= 75) & (s >= 0.20),
            "hue_20_80_sat_15_val_30": (h >= 20) & (h <= 80) & (s >= 0.15) & (v >= 0.30),
        }
        cand_report = {}
        for name, mask in candidates.items():
            m_in_diffbbox = mask & sub_diff
            rows_with = np.unique(np.where(m_in_diffbbox)[0])
            n_rows_covered = len(rows_with)
            cand_report[name] = dict(
                n_match_within_diff=int(m_in_diffbbox.sum()),
                n_match_total_in_bbox=int(mask.sum()),
                rows_covered=n_rows_covered,
                rows_total_in_bbox=int(rows_total),
                row_gap_count=int(rows_total - n_rows_covered),
            )
        entry["candidate_rules"] = cand_report
        out[slug] = entry
    with open(WORKDIR / "yellow_rule_tuning.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
