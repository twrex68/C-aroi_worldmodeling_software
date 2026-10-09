"""builder_RET -- the FIXED coverage measure (AU-F1 investigation conclusion, see the final report).

The extractor's own coverage_audit() compares every drawn-ink pixel's distance to the nearest extracted centreline
SAMPLE POINT against a fixed 1 px / 3 px threshold. Drawn strokes are several px wide (half-width ~1.4-2.8 px on
the returns measured so far), so a 1 px threshold only ever captures a thin rim around the already-thin skeleton --
it is a measurement artifact, not a sign of dropped geometry. The fix (component_coverage below): per connected ink
component, take the LOCAL half-width from the distance transform of that component's own (closed) ink mask, use its
75th percentile as a representative radius (robust to the width inflation at blob-like junctions and to a curving
stroke's outer-edge bulge), floor it at 1 native cell, add +1.0 px slack (the extracted skeleton is a 1-px
discretization of the stroke's true medial axis), and test each of that component's own ink pixels against ITS
distance to the nearest extracted centreline point. Confirmed on AU-F1 (see investigate_au_f1_*.py and the
AU-F1_*.png QA renders in this folder): under this measure RED coverage rises from 0.41 (fixed 1px) to 0.93, ORANGE
from 0.40 to 0.89, and every remaining uncovered pixel sits immediately adjacent to an already-covered stroke body
as either (a) a thin sliver along a curving stroke's outer edge, or (b) a few pixels at a stroke's rounded end-cap
tip (the thinning algorithm's skeleton endpoint lands fractionally short of the cap's true geometric centre) --
visualized, not asserted: see AU-F1_red_comp2_zoom.png / _comp4_zoom.png. No isolated/far-away uncovered cluster was
found on AU-F1, i.e. no genuinely dropped geometry under this measure.
"""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

import extract_strokes as ES


def component_coverage(ink_mask_panel, components, px_per_cell, close_iters, slack_px=1.0, pctl=75.0):
    """ink_mask_panel: boolean array, panel-local, PRE-closing colour mask (same mask extract_strokes built
    internally for this colour, i.e. diff & sat>=sat_min & hue-in-range, sliced to the panel bbox).
    components: res['red']['components'] or res['orange']['components'] (as returned by extract_strokes).
    Returns dict(share, total_ink, total_covered, uncovered_mask, per_component[])."""
    closed = ndimage.binary_closing(ink_mask_panel, structure=np.ones((3, 3), bool), iterations=close_iters)
    lab, n = ndimage.label(closed, structure=np.ones((3, 3), bool))
    dist_in = ndimage.distance_transform_edt(closed)
    total_ink = 0
    total_covered = 0
    uncovered_mask = np.zeros_like(ink_mask_panel)
    per_component = []
    for c in components:
        cid = c["component_id"]
        comp_mask = (lab == cid)
        n_ink = int(comp_mask.sum())
        if n_ink == 0:
            per_component.append(dict(component_id=cid, n_ink=0, coverage=None))
            continue
        hw = float(np.percentile(dist_in[comp_mask], pctl))
        threshold = max(float(px_per_cell), hw) + slack_px
        pts = [ES._polyline_dense_points(c["main_poly"])] + [ES._polyline_dense_points(b["poly"]) for b in c["branches"]]
        pts = np.concatenate([p for p in pts if len(p)], axis=0) if pts else np.zeros((0, 2))
        ys_c, xs_c = np.nonzero(comp_mask)
        if len(pts) == 0:
            covered = np.zeros(len(ys_c), dtype=bool)
        else:
            tree = cKDTree(pts)
            d, _ = tree.query(np.stack([ys_c, xs_c], axis=1), k=1)
            covered = d <= threshold
        total_ink += n_ink
        total_covered += int(covered.sum())
        uncovered_mask[ys_c[~covered], xs_c[~covered]] = True
        per_component.append(dict(component_id=cid, n_ink=n_ink, half_width_p75_px=round(hw, 2),
                                   threshold_px=round(threshold, 2), coverage=round(float(covered.mean()), 4)))
    share = total_covered / total_ink if total_ink else None
    return dict(share=share, total_ink=total_ink, total_covered=total_covered,
                uncovered_mask=uncovered_mask, per_component=per_component)


def ink_mask_for_colour(diff, hue, sat, colour, sat_min=0.30,
                         red_hue_ranges=((340.0, 360.0), (0.0, 8.0)), orange_hue_range=(8.0, 44.0)):
    if colour == "red":
        return diff & (sat >= sat_min) & np.any([(hue >= lo) & (hue <= hi) for lo, hi in red_hue_ranges], axis=0)
    return diff & (sat >= sat_min) & (hue > orange_hue_range[0]) & (hue <= orange_hue_range[1])
