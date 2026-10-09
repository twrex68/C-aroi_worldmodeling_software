"""obfuscation.py -- R127-2 item 1: resolve the author's obfuscated/uncertain basin labels
programmatically from the ACTUAL rendered label positions on the R117-9 decision plates (same
figure/axes/font settings builder_ENDO's step2_build_plates.py used), by finding which labels'
bounding boxes overlap at the rendered font size. Only alturasia and arisca_ulthwain (Arisca) carry
obfuscation cases (directives_data.OBFUSCATION_CASES).

Method, matching step2_build_plates.py exactly so the positions are the ones actually on the
plate: label anchor = the centroid of the basin's depression-label mask, downsampled by
S = ceil(max(H,W)/1600); label text = plate_label (tag + index[1:] for split sheets, else index);
fontsize=6.6, bold, centered. The figure is built with the SAME figsize/dpi/axes rect step2 used so
matplotlib's actual text extents (via the Agg renderer) are the same pixel boxes the plate shows,
then mapped back into data (downsampled-pixel) coordinates with ax.transData.
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import directives_data as DD
import rt_lib as RT

FONTSIZE = 6.6


def block_any(a, s):
    H, W = a.shape
    H2, W2 = (H // s) * s, (W // s) * s
    a = a[:H2, :W2]
    return a.reshape(H2 // s, s, W2 // s, s).any(axis=(1, 3))


def compute_label_boxes(slug, lands_on_sheet, log):
    """lands_on_sheet: list of (continent_id, name, tag) for this sheet's land(s). Returns list of
    dict(index=plain C#, continent_id, name, plate_label, cy, cx, bbox=(x0,y0,x1,y1) in Hd/Wd
    (downsampled) data coords), plus Hd, Wd, S for reference."""
    with RT.Timer(f"{slug} obfuscation: load depression labels", log):
        dep = np.load(RT.depression_labels_path(slug))["labels"]
        H, W = dep.shape
    S = max(1, -(-max(H, W) // 1600))
    Hd, Wd = -(-H // S), -(-W // S)  # not exact (block_any truncates); fixed below from an actual call
    cbc = RT.load_candidates_by_continent()
    entries = []
    with RT.Timer(f"{slug} obfuscation: basin centroids", log):
        for cid, name, tag in lands_on_sheet:
            basins = None
            for c in cbc["continents"]:
                if c["sheet"] == slug and c["continent_id"] == cid:
                    basins = c["basins"]
                    break
            for b in basins:
                m_ds = block_any(dep == int(b["basin_id"]), S)
                if not m_ds.any():
                    continue
                ys, xs = np.nonzero(m_ds)
                cy, cx = float(ys.mean()), float(xs.mean())
                plate_label = f"{tag}{b['index'][1:]}" if tag else b["index"]
                entries.append(dict(index=b["index"], continent_id=cid, name=name,
                                     plate_label=plate_label, cy=cy, cx=cx, basin_id=b["basin_id"]))
    Hd_actual, Wd_actual = block_any(dep[:1, :1].repeat(2, 0).repeat(2, 1), 1).shape  # dummy, replaced below
    del dep
    # exact Hd, Wd (same formula block_any/block_mean use)
    Hd = (H // S)
    Wd = (W // S)
    return entries, Hd, Wd, S


def render_label_bboxes(entries, Hd, Wd):
    """Render the SAME figure/axes step2_build_plates.py uses and read back each label's real
    bounding box (in Hd/Wd data coordinates) from the Agg renderer."""
    fig = plt.figure(figsize=(15, 12.5), dpi=120)
    ax = fig.add_axes([0.06, 0.10, 0.74, 0.80])
    ax.set_xlim(0, Wd); ax.set_ylim(Hd, 0)
    fig.canvas.draw()  # realize the axes transform before placing text
    renderer = fig.canvas.get_renderer()
    out = []
    for e in entries:
        txt = ax.text(e["cx"], e["cy"], e["plate_label"], fontsize=FONTSIZE, ha="center",
                       va="center", fontweight="bold")
        bbox_disp = txt.get_window_extent(renderer=renderer)
        bbox_data = bbox_disp.transformed(ax.transData.inverted())
        out.append(dict(e, bbox=(bbox_data.x0, bbox_data.y0, bbox_data.x1, bbox_data.y1)))
        txt.remove()
    plt.close(fig)
    return out


def boxes_overlap(b1, b2):
    x0 = max(b1[0], b2[0]); x1 = min(b1[2], b2[2])
    y0 = max(min(b1[1], b1[3]), min(b2[1], b2[3])); y1 = min(max(b1[1], b1[3]), max(b2[1], b2[3]))
    if x1 <= x0 or y1 <= y0:
        return 0.0
    return (x1 - x0) * (y1 - y0)


def find_overlaps(entries_with_bbox):
    pairs = []
    n = len(entries_with_bbox)
    for i in range(n):
        for j in range(i + 1, n):
            a, b = entries_with_bbox[i], entries_with_bbox[j]
            ov = boxes_overlap(a["bbox"], b["bbox"])
            if ov > 0:
                pairs.append(dict(a=a["plate_label"], b=b["plate_label"], overlap_px2=round(ov, 1),
                                   a_index=a["index"], a_cid=a["continent_id"],
                                   b_index=b["index"], b_cid=b["continent_id"],
                                   centroid_dist=round(((a["cy"] - b["cy"]) ** 2 + (a["cx"] - b["cx"]) ** 2) ** 0.5, 1)))
    return pairs


def main_compute(log=None):
    if log is None:
        log = []
    report = {}

    # ---- alturasia (solo sheet; 3 hidden cases + 1 uncertain-label case) ---------------------
    entries, Hd, Wd, S = compute_label_boxes("alturasia", [(1, "Altruëasia", "")], log)
    boxed = render_label_bboxes(entries, Hd, Wd)
    pairs = find_overlaps(boxed)
    report["alturasia"] = dict(Hd=Hd, Wd=Wd, S=S, n_labels=len(boxed), n_overlap_pairs=len(pairs),
                                all_overlaps=pairs)
    by_label = {e["plate_label"]: e for e in boxed}

    cases = []
    for case in DD.OBFUSCATION_CASES:
        if case["land"][0] != "alturasia":
            continue
        near = case["near_index"]
        involved = [p for p in pairs if near in (p["a"], p["b"])]
        candidates = []
        for p in involved:
            other = p["b"] if p["a"] == near else p["a"]
            if case.get("excluded_index") and other == case["excluded_index"]:
                continue
            candidates.append(dict(other_label=other, overlap_px2=p["overlap_px2"],
                                    centroid_dist_px=p["centroid_dist"]))
        candidates.sort(key=lambda c: -c["overlap_px2"])
        cases.append(dict(case, near_label_position=dict(cy=by_label[near]["cy"], cx=by_label[near]["cx"]),
                           overlap_candidates=candidates))
    report["alturasia_cases"] = cases

    # ---- arisca_ulthwain (split sheet; 1 hidden case near A1/A12) ---------------------------
    entries2, Hd2, Wd2, S2 = compute_label_boxes(
        "arisca_ulthwain", [(1, "Ulthwain", "U"), (2, "Arisca", "A")], log)
    boxed2 = render_label_bboxes(entries2, Hd2, Wd2)
    pairs2 = find_overlaps(boxed2)
    report["arisca_ulthwain"] = dict(Hd=Hd2, Wd=Wd2, S=S2, n_labels=len(boxed2),
                                      n_overlap_pairs=len(pairs2), all_overlaps=pairs2)
    by_label2 = {e["plate_label"]: e for e in boxed2}
    cases2 = []
    for case in DD.OBFUSCATION_CASES:
        if case["land"][0] != "arisca_ulthwain":
            continue
        near = case["near_index"]
        involved = [p for p in pairs2 if near in (p["a"], p["b"])]
        candidates = []
        for p in involved:
            other = p["b"] if p["a"] == near else p["a"]
            if case.get("excluded_index") and other == case["excluded_index"]:
                continue
            candidates.append(dict(other_label=other, overlap_px2=p["overlap_px2"],
                                    centroid_dist_px=p["centroid_dist"]))
        candidates.sort(key=lambda c: -c["overlap_px2"])
        cases2.append(dict(case, near_label_position=dict(cy=by_label2[near]["cy"], cx=by_label2[near]["cx"]),
                            overlap_candidates=candidates))
    report["arisca_ulthwain_cases"] = cases2
    return report


def main():
    log = []
    report = main_compute(log)
    with open(RT.WORKDIR / "obfuscation_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    with open(RT.WORKDIR / "obfuscation_timing.json", "w", encoding="utf-8") as f:
        json.dump(dict(log=log, peak_rss_mb=round(RT.peak_mb(), 1)), f, indent=2)
    print("peak_mb", round(RT.peak_mb(), 1))
    for slug_key in ("alturasia_cases", "arisca_ulthwain_cases"):
        print(f"=== {slug_key} ===")
        for c in report[slug_key]:
            print(c["kind"], "near", c["near_index"], "excl", c.get("excluded_index"), "->",
                  c["overlap_candidates"])


if __name__ == "__main__":
    main()
