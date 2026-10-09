"""Step 1 (brief): registration proof. Compare the author's corrected plate images to the predecessor's draft
plates (same images before the author's paint). Confirms (a) identical pixel dimensions, (b) pixel-identical
content OUTSIDE the author's paint, (c) reports the changed-pixel count and the colour distribution at the
changed pixels (expected: yellow strokes +/- antialiasing, and possibly the old red fitted-line pixels the
author painted over)."""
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
    im = Image.open(path).convert("RGB")
    return np.asarray(im, dtype=np.uint8)


def main():
    report = {}
    for slug, p in PAIRS.items():
        corr = load_rgb(p["corrected"])
        draft = load_rgb(p["draft"])
        same_shape = corr.shape == draft.shape
        entry = dict(corrected_shape=list(corr.shape), draft_shape=list(draft.shape), same_shape=same_shape)
        if same_shape:
            diff_any = np.any(corr != draft, axis=-1)
            n_diff = int(diff_any.sum())
            total = diff_any.size
            ys, xs = np.where(diff_any)
            entry["n_changed_px"] = n_diff
            entry["total_px"] = int(total)
            entry["frac_changed"] = n_diff / total
            if n_diff:
                entry["changed_bbox_px_xyxy"] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
                changed_colors_corrected = corr[diff_any]  # (n_diff, 3)
                # color histogram: round to nearest 8 to keep the table small, report top 20
                keys = (changed_colors_corrected.astype(np.int32) // 8 * 8)
                uniq, counts = np.unique(keys, axis=0, return_counts=True)
                order = np.argsort(counts)[::-1]
                top = [dict(rgb_bin=uniq[i].tolist(), count=int(counts[i])) for i in order[:20]]
                entry["top_changed_colors_corrected_image_binned8"] = top
                # also: how many changed pixels are "yellow-ish" under the brief's example rule, raw
                r, g, b = changed_colors_corrected[:, 0].astype(int), changed_colors_corrected[:, 1].astype(int), changed_colors_corrected[:, 2].astype(int)
                yellow_raw = (r > 180) & (g > 180) & (b < 120)
                entry["n_yellow_by_example_rule_r180_g180_b120"] = int(yellow_raw.sum())
                entry["n_changed_not_yellow_by_example_rule"] = int((~yellow_raw).sum())
                # what color were those non-yellow changed pixels in the DRAFT (to see if the author erased the
                # old red fitted-line, antialiasing fringes of it, or something else)
                draft_colors_at_changed = draft[diff_any]
                not_yellow_draft_colors = draft_colors_at_changed[~yellow_raw]
                if len(not_yellow_draft_colors):
                    keys2 = (not_yellow_draft_colors.astype(np.int32) // 8 * 8)
                    uniq2, counts2 = np.unique(keys2, axis=0, return_counts=True)
                    order2 = np.argsort(counts2)[::-1]
                    entry["top_draft_colors_at_non_yellow_changed_px_binned8"] = [
                        dict(rgb_bin=uniq2[i].tolist(), count=int(counts2[i])) for i in order2[:20]]
        report[slug] = entry
    with open(WORKDIR / "registration_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in (
        "top_changed_colors_corrected_image_binned8", "top_draft_colors_at_non_yellow_changed_px_binned8")}
                       for k, v in report.items()}, indent=2))


if __name__ == "__main__":
    main()
