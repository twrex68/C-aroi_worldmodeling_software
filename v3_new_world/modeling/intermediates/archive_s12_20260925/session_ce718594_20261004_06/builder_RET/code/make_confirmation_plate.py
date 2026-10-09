"""builder_RET STEP 5 -- confirmation plates (one per district: ET, KE, AU-F1, AU-F2, AU-F3), format modelled on
builder_W2/make_l2a2_plate.py (read-only reference, reimplemented not copied): BEFORE = Stage-D baseline (the
SAME array the carve step actually ran against -- zD, not the final drainage_integrity candidate the author drew
on; L2-a2 used the same zD-for-both-panels convention, flagged in the caption here too) + the author's raw strokes
in true colour + the control's tiered centrelines (thin black = authored_stroke, dark grey = generated_secondary).
AFTER = the SAMPLE carve (carve_batch.py's bounded, evenly-sampled proof-of-pipeline batch -- NOT the full
composition; captioned explicitly) with a depth wash. Two zooms at the densest carved clusters found in the sample
(falls back to the densest DRAWN clusters if the sample carve has no >1 m deepened px in a small region, since a
sparse sample may legitimately not touch the busiest hand-drawn area).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
sys.path.insert(0, str(RET / "code"))
import plate_lib_ret as PL
import carve_lib as CV
import control_lib as CL

CONTROLS = RET / "controls"
EXTRACT = RET / "extractions"
MERGED = RET / "merged"
CARVES = RET / "carves"
OUT = RET / "plates"
OUT.mkdir(exist_ok=True)

COL_AUTHORED_BLACK = (15, 15, 15)
COL_GENERATED_GREY = (120, 120, 120)
COL_RED_STROKE = (227, 24, 45)
COL_ORANGE_STROKE = (243, 99, 35)
COL_R134_TRIM = (30, 100, 220)       # blue
COL_R134_REROUTE = (0, 180, 190)     # teal -- distinct from REMOVED's magenta (the two were too similar as drawn)
COL_R134_DRAINAGE = (20, 160, 60)    # green
COL_R134_REMOVED = (255, 0, 255)     # bright magenta dotted -- the ORIGINAL (now-removed) extent
COL_WATER = (188, 203, 214)  # same pale water blue make_marking_plates.py's COL_SEA uses -- coordinator addendum item 2

PARTITION_GEN = {
    "ela_tarem": "partition_20260925_v17e_ela_tarem",
    "kethara": "partition_20260924_v17d_kethara",
    "arisca_ulthwain": "partition_20260924_v17d_arisca_ulthwain",
    "lp": "partition_20260924_v17d_lp",
    "kal_torith": "partition_20260924_v17d_kal_torith",
}

# Each district's lem.npy GLOBAL extent (y0,x0,h,w), from its own report.json's 'window' field. ET's is the
# medium-chain CROPPED window (not full-sheet, unlike KE/AU) -- the control window (from the union of the marking
# plates' own padded bboxes) can run slightly past this extent; the plate clips to the intersection.
LEM_EXTENT = {
    "ET": (6556, 2365, 1297, 1968),
    "KE": (0, 0, 8192, 8156),
    "AU-F1": (0, 0, 4722, 8192), "AU-F2": (0, 0, 4722, 8192), "AU-F3": (0, 0, 4722, 8192),
    "LP": (23, 12, 3306, 8127),   # R135 cropped Stage-D LEM (see make_cropped_lem.py)
    "KT": (34, 269, 2859, 2932),  # R135 cropped Stage-D LEM
}


def load_water_mask(slug, y0, y1, x0, x1):
    """Coordinator addendum item 2: authored lakes/channels (partition cls 2+3), hard mask, same pale water blue,
    overlaid on BOTH before/after panels so the author judges the network against the real water bodies."""
    p = CL.RF / PARTITION_GEN[slug] / f"{slug}_partition.npz"
    cls = np.load(p, mmap_mode="r")["cls"]
    sub = np.array(cls[y0:y1, x0:x1])
    return np.isin(sub, (2, 3))

DISTRICT_CONTROL = {
    "ET": "control_ETF-b1_full.json", "KE": "control_KEF-b1_full.json",
    "AU-F1": "control_AUF1-b1_full.json", "AU-F2": "control_AUF2-b1_full.json", "AU-F3": "control_AUF3-b1_full.json",
    "KT": "control_KTF-b1_full.json", "LP": "control_LPF-b1_full.json",
}
QUESTION_NAME = {"ET": "Ela Tarëm", "KE": "Kethara", "AU-F1": "Arisca-Ulthwain region 1",
                 "AU-F2": "Arisca-Ulthwain region 2", "AU-F3": "Arisca-Ulthwain region 3",
                 "KT": "Kal Torith", "LP": "Lishan-Palantine north coast"}


def load_raw_components(district):
    if district in ("ET", "KE", "LP"):
        m = json.loads((MERGED / f"{district}_merged.json").read_text(encoding="utf-8"))
        return m["red"], m["orange"]
    if district == "KT":
        d = json.loads((EXTRACT / "KT-F1_extracted.json").read_text(encoding="utf-8"))
        return d["red"]["components"], d["orange"]["components"]
    d = json.loads((EXTRACT / f"{district}_extracted.json").read_text(encoding="utf-8"))
    return d["red"]["components"], d["orange"]["components"]


def draw_raw(draw, components, color, width, y0, x0):
    for c in components:
        polys = [c["main_poly_native"]] + [b["poly_native"] for b in c["branches"]]
        for poly in polys:
            pts = [(p[1] - x0, p[0] - y0) for p in poly]
            if len(pts) > 1:
                draw.line(pts, fill=color, width=width)


COL_R137_EXTENSION = (0, 220, 0)  # bright green, distinct from every other overlay colour on this plate


def draw_r137_extensions(draw, control, y0, x0):
    """R137-2: draw every mouth_extension segment distinctly (bright green) -- the new, author-vetoable points
    appended/prepended to a flagged trunk to reach the nearest shore. Draws only the extension's own points plus
    one original point so the join is visible, not the whole trunk (that's already drawn by draw_tiered)."""
    n = 0
    for f in control["features"]:
        ext = f.get("mouth_extension")
        if ext is None:
            continue
        cl = f["centreline_native"]
        n_new = ext["n_new_points"]
        if ext["extended_end"] == "p0":
            seg = cl[:n_new + 1]
        else:
            seg = cl[-(n_new + 1):]
        pts = [(p["x"] - x0, p["y"] - y0) for p in seg]
        if len(pts) >= 2:
            draw.line(pts, fill=COL_R137_EXTENSION, width=3)
            n += 1
    return n


def draw_tiered(draw, control, y0, x0):
    for f in control["features"]:
        pts = [(p["x"] - x0, p["y"] - y0) for p in f["centreline_native"]]
        if len(pts) < 2:
            continue
        tier = f.get("tier")
        if tier == "authored_stroke":
            draw.line(pts, fill=COL_AUTHORED_BLACK, width=1)
        elif tier == "generated_secondary":
            draw.line(pts, fill=COL_GENERATED_GREY, width=1)


_R134_BACKUP_CACHE = {}


def draw_r134_corrections(draw, control, y0, x0, scale=1.0, only_near=None, near_radius_native=None):
    """R134: draw every Kethara lake correction distinctly -- the CORRECTED centreline for each trim/reroute/
    drainage feature (colour by action), plus the ORIGINAL (pre-correction, now-removed) extent for every
    fully-submerged/too-short removal, pulled from the pristine backup. Only called for KE. `scale` lets this be
    reused for a zoom crop (native coords -> zoom pixel coords); `only_near`=(ny,nx) + near_radius_native limits
    drawing to features whose first point is within that native-cell radius (keeps a zoom crop's overlay cheap)."""
    if "r134_correction_log" not in control:
        return

    def keep(poly0):
        if only_near is None:
            return True
        return abs(poly0[0] - only_near[0]) < near_radius_native and abs(poly0[1] - only_near[1]) < near_radius_native

    action_colour = {"trim": COL_R134_TRIM, "reroute": COL_R134_REROUTE, "drainage": COL_R134_DRAINAGE}
    corrected_by_id = {f["id"]: f for f in control["features"] if "r134_correction" in f}
    for c in control["r134_correction_log"]:
        f = corrected_by_id.get(c["id"])
        if f is None:
            continue
        cl = f["centreline_native"]
        if not keep((cl[0]["y"], cl[0]["x"])):
            continue
        pts = [((p["x"] - x0) * scale, (p["y"] - y0) * scale) for p in cl]
        if len(pts) < 2:
            continue
        width = max(2, int(round(3 * scale))) if c["action"] == "drainage" else max(1, int(round(2 * scale)))
        draw.line(pts, fill=action_colour.get(c["action"], (0, 0, 0)), width=width)
        if c["action"] == "drainage":
            cy, cx = pts[-1][1], pts[-1][0]
            r = max(3, int(round(5 * scale)))
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=COL_R134_DRAINAGE, width=2)

    backup_path = CONTROLS / "control_KEF-b1_full_PRECORRECTION.json"
    key = str(backup_path)
    if key not in _R134_BACKUP_CACHE and backup_path.exists():
        _R134_BACKUP_CACHE[key] = json.loads(backup_path.read_text(encoding="utf-8"))
    orig = _R134_BACKUP_CACHE.get(key)
    if orig is not None:
        orig_by_id = {f["id"]: f for f in orig["features"]}
        for c in control.get("r134_removed", []):
            of = orig_by_id.get(c["id"])
            if of is None:
                continue
            cl = of["centreline_native"]
            if not keep((cl[0]["y"], cl[0]["x"])):
                continue
            pts = [((p["x"] - x0) * scale, (p["y"] - y0) * scale) for p in cl]
            if len(pts) < 2:
                continue
            for i in range(0, len(pts) - 1, 2):
                draw.line([pts[i], pts[min(i + 1, len(pts) - 1)]], fill=COL_R134_REMOVED,
                          width=max(1, int(round(2 * scale))))


def make_plate(district, sub_window=None, plate_suffix=""):
    control = json.loads((CONTROLS / DISTRICT_CONTROL[district]).read_text(encoding="utf-8"))
    win = sub_window if sub_window is not None else control["window"]
    cy0, cx0, ch, cw = win["y0"], win["x0"], win["h"], win["w"]
    base = CV.DISTRICT_BASELINE[district]
    slug = base["slug"]
    ly0, lx0, lh, lw = LEM_EXTENT[district]  # the lem.npy's own GLOBAL extent (ET: cropped window; KE/AU: full sheet)

    # clip the control's display window to what the lem baseline array actually covers (ET's control window, built
    # from the padded union of two marking plates, runs slightly past outD_b's own cropped extent)
    gy0 = max(cy0, ly0); gx0 = max(cx0, lx0)
    gy1 = min(cy0 + ch, ly0 + lh); gx1 = min(cx0 + cw, lx0 + lw)
    y0, x0, y1, x1 = gy0, gx0, gy1, gx1  # GLOBAL sheet coords of the clipped display window
    clipped = (gy0, gx0, gy1, gx1) != (cy0, cx0, cy0 + ch, cx0 + cw)

    lem_full = np.load(base["lem_dir"] / f"{slug}_lem.npy", mmap_mode="r")
    # local coords into lem_full (== global for KE/AU since ly0=lx0=0; offset for ET)
    zD = np.array(lem_full[y0 - ly0:y1 - ly0, x0 - lx0:x1 - lx0], dtype=np.float32)
    land = zD > 0.0
    step_km = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])

    # sample-carve combined array -- carve_batch.py built this from the SAME lem_full array, so it shares the
    # identical local coordinate frame
    carve_dir = CARVES / district
    carved_path = carve_dir / f"{district}_carved_sample.npy"
    carved_full = np.load(carved_path, mmap_mode="r") if carved_path.exists() else None
    carved = (np.array(carved_full[y0 - ly0:y1 - ly0, x0 - lx0:x1 - lx0], dtype=np.float32)
              if carved_full is not None else zD.copy())

    red_comp, orange_comp = load_raw_components(district)
    water = load_water_mask(slug, y0, y1, x0, x1)
    n_water_px = int(water.sum())

    # R135-3: clear_sea boxes (LP only) -- land display-only becomes sea INSIDE each box for the AFTER panel
    # preview; the underlying zD/carved arrays are NOT modified (no terrain/mask change made here, per the ruling --
    # this is a confirmation-plate preview of the land-mask correction that the chain would apply later).
    clear_sea_boxes = control.get("r135_clear_sea_boxes", []) if district == "LP" else []
    land_after_preview = land.copy()
    for b in clear_sea_boxes:
        by0, by1, bx0, bx1 = b["native_bbox"]["y0"], b["native_bbox"]["y1"], b["native_bbox"]["x0"], b["native_bbox"]["x1"]
        ly0b, lx0b = int(by0 - y0), int(bx0 - x0); ly1b, lx1b = int(by1 - y0), int(bx1 - x0)
        ly0b, lx0b = max(ly0b, 0), max(lx0b, 0); ly1b, lx1b = min(ly1b, land.shape[0]), min(lx1b, land.shape[1])
        if ly1b > ly0b and lx1b > lx0b:
            land_after_preview[ly0b:ly1b, lx0b:lx1b] = False

    # ---- BEFORE ----
    before_img = PL.base_hillshade_rgb(zD, land, step_km)
    before_img[water] = COL_WATER
    before = Image.fromarray(before_img.copy())
    bd = ImageDraw.Draw(before)
    draw_raw(bd, red_comp, COL_RED_STROKE, 2, y0, x0)
    draw_raw(bd, orange_comp, COL_ORANGE_STROKE, 1, y0, x0)
    draw_tiered(bd, control, y0, x0)
    for b in clear_sea_boxes:
        by0, by1, bx0, bx1 = b["native_bbox"]["y0"], b["native_bbox"]["y1"], b["native_bbox"]["x0"], b["native_bbox"]["x1"]
        bd.rectangle([bx0 - x0, by0 - y0, bx1 - x0, by1 - y0], outline=(230, 200, 0), width=3)
    if district == "KE":
        draw_r134_corrections(bd, control, y0, x0)
    n_r137_ext = draw_r137_extensions(bd, control, y0, x0) if district == "LP" else 0

    # ---- AFTER ----
    after_plain = PL.base_hillshade_rgb(carved, land_after_preview, step_km)
    depth_m = np.clip(zD.astype(np.float64) - carved.astype(np.float64), 0, None)
    depth_m = np.where(depth_m > 1.0, depth_m, 0.0)
    after_tinted = PL.depth_tint(after_plain, depth_m)
    after_tinted[water] = COL_WATER
    n_deep = int((depth_m > 1.0).sum())
    max_depth = float(depth_m.max()) if n_deep else 0.0
    if clear_sea_boxes or n_r137_ext:
        after_img_tmp = Image.fromarray(after_tinted)
        ad = ImageDraw.Draw(after_img_tmp)
        for b in clear_sea_boxes:
            by0, by1, bx0, bx1 = b["native_bbox"]["y0"], b["native_bbox"]["y1"], b["native_bbox"]["x0"], b["native_bbox"]["x1"]
            ad.rectangle([bx0 - x0, by0 - y0, bx1 - x0, by1 - y0], outline=(230, 200, 0), width=3)
        if n_r137_ext:
            draw_r137_extensions(ad, control, y0, x0)
        after_tinted = np.array(after_img_tmp)

    zoom_centers = PL.largest_deepened_clusters(zD, carved, min_depth_m=1.0, n=2, min_sep_px=max(20, int(50 / step_km)))
    zoom_source = "carved sample"
    if not zoom_centers:
        # fall back to densest drawn-ink clusters (red+orange raw strokes rasterized) so the zoom still shows
        # something meaningful even where the small sample carve didn't reach
        mask = np.zeros_like(land)
        for comp_list in (red_comp, orange_comp):
            for c in comp_list:
                for poly in [c["main_poly_native"]] + [b["poly_native"] for b in c["branches"]]:
                    for p in poly:
                        iy, ix = int(round(p[0] - y0)), int(round(p[1] - x0))
                        if 0 <= iy < mask.shape[0] and 0 <= ix < mask.shape[1]:
                            mask[iy, ix] = True
        from scipy import ndimage
        dil = ndimage.binary_dilation(mask, iterations=max(2, int(3 / step_km)))
        lab, nlab = ndimage.label(dil, structure=np.ones((3, 3), bool))
        if nlab:
            sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, nlab + 1))
            order = np.argsort(sizes)[::-1][:2]
            zoom_centers = []
            for i0 in order:
                ys, xs = np.nonzero(lab == int(i0) + 1)
                zoom_centers.append(dict(y=float(ys.mean()), x=float(xs.mean()), size_px=int(sizes[i0]), max_depth_m=0.0))
        zoom_source = "densest drawn-ink cluster (sample carve did not reach this area)"

    if district == "KE" and "r134_correction_log" in control:
        # R134 explicitly asks every correction to be shown distinctly -- guarantee at least one zoom is centred
        # on an actual lake correction (the first drainage pick) rather than leaving it to chance which cluster
        # the generic deepened/drawn-ink pickers land on.
        corrected_by_id = {f["id"]: f for f in control["features"] if "r134_correction" in f}
        drainage_log = [c for c in control["r134_correction_log"] if c["action"] == "drainage"]
        if drainage_log:
            f0 = corrected_by_id.get(drainage_log[0]["id"])
            if f0 is not None:
                p = f0["centreline_native"][-1]  # the trimmed, lake-adjacent end
                zoom_centers = [dict(y=p["y"] - y0, x=p["x"] - x0, size_px=0, max_depth_m=0.0,
                                      label=f"R134 drainage: {f0['id']}")] + zoom_centers
                zoom_source = "R134 lake-correction zoom (first) + " + zoom_source

    counts = control["counts_by_tier"]

    def fmt_counts(tag):
        c = counts.get(tag, {})
        return "+".join(f"{v} {k}" for k, v in c.items()) or "0"

    # dedup / unattached flags (multi-plate districts only have dedup reports)
    dedup_line = ""
    if district in ("ET", "KE", "LP"):
        mrep = json.loads((MERGED / f"{district}_merge_report.json").read_text(encoding="utf-8"))
        n_dedup = sum(mrep["colours"][c]["n_dedup_matches"] for c in ("red", "orange"))
        dedup_line = f"{len(mrep.get('overlaps', [mrep.get('district')]))}-seam overlap dedup: {n_dedup} matched pairs collapsed to 1 (full decisions in {district}_merge_report.json). "

    n_unattached = len(control["unattached_orange"])
    coverage_summary_path = EXTRACT / "extraction_summary.json"
    cov_note = ""
    plate_ids_map = {"ET": ["ET-F1", "ET-F2"], "KE": ["KE-F1", "KE-F2"],
                      "AU-F1": ["AU-F1"], "AU-F2": ["AU-F2"], "AU-F3": ["AU-F3"],
                      "KT": ["KT-F1"], "LP": ["LP-F1", "LP-F2", "LP-F3", "LP-F4", "LP-F5"]}
    cov_path_v2 = EXTRACT / "extraction_summary_v2.json"
    if coverage_summary_path.exists() or cov_path_v2.exists():
        esum = json.loads(coverage_summary_path.read_text(encoding="utf-8")) if coverage_summary_path.exists() else []
        if cov_path_v2.exists():
            esum = esum + json.loads(cov_path_v2.read_text(encoding="utf-8"))
        plate_ids = plate_ids_map[district]
        covs = [e for e in esum if e["id"] in plate_ids]
        cov_note = "; ".join(f"{e['id']} red coverage(v2) {e['red_cov_v2']:.1%}, orange {e['orange_cov_v2']:.1%}" for e in covs)

    total_features = sum(sum(v.values()) for v in counts.values())
    carve_summary_path = carve_dir / "carve_summary.json"
    n_ok = n_fail = 0
    if carve_summary_path.exists():
        csum = json.loads(carve_summary_path.read_text(encoding="utf-8"))
        n_ok = sum(1 for r in csum["runs"] if r.get("ok"))
        n_fail = sum(1 for r in csum["runs"] if not r.get("ok"))

    metrics_lines = [
        f"{district} tiers: authored_stroke {fmt_counts('authored_stroke')}; generated_secondary {fmt_counts('generated_secondary')}. "
        f"Total features in the full control: {total_features}.",
        f"{dedup_line}Unattached-orange flags (>{CL.UNATTACHED_KM:.0f} km from any red trunk, NOT force-attached): {n_unattached}.",
        f"Stroke-extraction coverage (component-aware, width-dilated measure -- see the report's AU-F1 coverage "
        f"investigation): {cov_note}.",
        f"CARVE SAMPLE (proof-of-pipeline, NOT the full composition -- see the report for why exhaustive per-feature "
        f"carving does not fit this session): {n_ok} of {n_ok + n_fail} sampled runs OK through the installed, "
        f"unmodified l3_glacial_v7.py --control (sha256 {CV.GLACIAL_V7_SHA256[:12]}...), elementwise-min combined "
        f"against the Stage-D baseline shown in BOTH panels (rf1/{base['lem_dir'].name}/{slug}_lem.npy -- NOT the "
        f"final drainage_integrity candidate the author actually drew on; flagged, see the report).",
        f"This plate: {n_deep:,} px deepened > 1 m by the sample vs the Stage-D baseline (max depth {max_depth:.0f} m). "
        f"Zoom source: {zoom_source}.",
        f"Authored water overlay (partition cls 2/3, hard mask, pale blue, coordinator addendum item 2): "
        f"{n_water_px:,} px in this window.",
    ]
    if clipped:
        metrics_lines.append(
            f"NOTE: the control's own window (y{cy0}-{cy0+ch}, x{cx0}-{cx0+cw}, from the padded union of the "
            f"marking plates) runs past the Stage-D baseline array's extent (y{ly0}-{ly0+lh}, x{lx0}-{lx0+lw}); "
            f"this plate is CLIPPED to the intersection (y{y0}-{y1}, x{x0}-{x1}) -- the control json itself is "
            f"NOT clipped, only this plate's display.")
    if district in ("LP", "KT") and "r136_2c_summary" in control:
        s2a = control.get("r136_2a_orientation_fix", {})
        s2b = control.get("r136_2b_snap_summary", {})
        s2c = control["r136_2c_summary"]
        metrics_lines.append(
            f"R136 GEOMETRIC ROUND: 2a orientation fix reoriented {s2a.get('n_flipped','?')}/"
            f"{s2a.get('n_trunks','?')} trunks so poly[0] is consistently the shore-near mouth. 2b shoreline snap: "
            f"{s2b.get('already_ok','?')} trunks already within {s2b.get('snap_tol_km','?')}km, "
            f"{s2b.get('newly_snapped','?')} newly snapped, {s2b.get('had_extension','?')} already extended by the "
            f"earlier 34-trunk remedy (district-dependent). 2c depth/width: {s2c['n_sea_fjord_primary']} sea/fjord "
            f"primaries + {s2c['n_lake_primary']} lake primaries given mouth depth 100-125m (by drainage rank, "
            f"gamma={s2c['gamma']}) and width 1-15km; {s2c['n_children_wired']} branches inherit their parent's "
            f"depth at the junction then backgrade at 5m/{s2c['backgrade_km_choice']}km inland (no branch gets its "
            f"own mouth snap) -- {s2c['n_unreached']} unreached (orphan joins, flagged not silently dropped). ALL "
            f"[PROPOSED]. Freedom boundary (R136-3) respected: only secondary/tertiary number+placement and "
            f"shape/carve-along-trend were touched by generation; trunk count, topology, and drawn mouth locations "
            f"are untouched by this pass.")
    if district == "KE" and "r134_correction_log" in control:
        log = control["r134_correction_log"]
        removed = control.get("r134_removed", [])
        import collections
        by_action = collections.Counter(c["action"] for c in log)
        drainage_items = [c for c in log if c["action"] == "drainage"]
        drainage_txt = "; ".join(f"{c['id']} (lake {c['lake_id']}, score {c['score']})" for c in drainage_items)
        metrics_lines.append(
            f"R134 LAKE CORRECTION (supersedes the earlier flag-only check): {len(log)} colliding strokes "
            f"corrected -- {by_action.get('trim', 0)} trim (BLUE), {by_action.get('reroute', 0)} reroute "
            f"(MAGENTA line), {by_action.get('drainage', 0)} kept as lake drainage (GREEN, circled head): "
            f"{drainage_txt}. {len(removed)} further colliding strokes had no usable land margin to trim/reroute "
            f"to (short R131 sub-branches sitting entirely on now-mapped lake fill, drawn before the lake was "
            f"visible, R133) -- REMOVED, not silently: shown as a dotted bright-magenta original extent, listed "
            f"in full in the report and in control_KEF-b1_full.json's r134_removed. Every item is the integrator's "
            f"[PROPOSED] judgement call per R134's own impl note -- veto any of it.")
    if district == "LP":
        nc = control.get("norway_calibration")
        if nc:
            metrics_lines.append(
                f"NORWAY CALIBRATION (measured, rf1/etopo2022_windows_20260924_v1/norway_fjords.npz; see the report "
                f"for method): secondary length median {nc['secondary_length_km_stats']['median']} km "
                f"(p25/p75 {nc['secondary_length_km_stats']['p25']}/{nc['secondary_length_km_stats']['p75']}), "
                f"tertiary length median {nc['tertiary_length_km_stats']['median']} km. Base spacing: secondary "
                f"{nc['sec_spacing_base_km']} km, tertiary {nc['tert_spacing_base_km']} km, x density multiplier "
                f"(1.0=densest LP-F2/3/4, 2.5=sparser LP-F1/5, 3.3=KT) [PROPOSED].")
        lake_flags = control.get("lp_lake_flags", [])
        if lake_flags:
            n_trim = control.get("lp_lake_n_trimmed", 0)
            n_flag = sum(1 for f in lake_flags if f["action"].startswith("FLAG_ONLY"))
            flag_ids = "; ".join(f"{f['id']} ({f['category']}, {f['penetration_km']} km)" for f in lake_flags if f["action"].startswith("FLAG_ONLY"))
            metrics_lines.append(
                f"LP LAKES (R134 auto-correction does NOT apply -- drawn with lakes visible): {len(lake_flags)} "
                f"strokes touch a lake; {n_trim} tiny overshoot(s) (<=5 km) trimmed; {n_flag} FLAGGED ONLY, no "
                f"auto-correction, no drainage pick without a ruling: {flag_ids}.")
        boxes = control.get("r135_clear_sea_boxes", [])
        if boxes:
            box_txt = "; ".join(f"{b['label']} native y{b['native_bbox']['y0']:.0f}-{b['native_bbox']['y1']:.0f} "
                                 f"x{b['native_bbox']['x0']:.0f}-{b['native_bbox']['x1']:.0f}" for b in boxes)
            note3 = " *** 3 DISTINCT boxes found but the author said TWO sections -- FLAGGED, not guessed (see report). ***" if len(boxes) != 2 else ""
            metrics_lines.append(
                f"R135-3 YELLOW CLEAR-SEA BOXES (shown as open sea in AFTER, outlined in both panels; NOT applied "
                f"to any terrain/mask here -- the chain applies this later): {box_txt}.{note3}")
        ext_feats = [f for f in control["features"] if f.get("mouth_extension")]
        if ext_feats:
            added_kms = [f["mouth_extension"]["added_km"] for f in ext_feats]
            metrics_lines.append(
                f"R137-2 MOUTH EXTENSIONS (bright green on both panels): {len(ext_feats)} trunks extended from "
                f"their coast-nearer end to the nearest shore (sea/fjord/lake/channel) via a terrain-guided "
                f"shore-distance-gradient path -- [PROPOSED], record-only within the SAME feature (not new "
                f"features), mean {np.mean(added_kms):.1f} km added (range {min(added_kms):.1f}-{max(added_kms):.1f} km). "
                "Veto any single one if it looks wrong.")
        if boxes and len(boxes) == 2:
                metrics_lines.append(
                    "RESOLVED (author, 2026-10-05): 'three boxes marking two spots, I copied a section from one to "
                    "the other to line up fjords at the plate crossover.' Forensic SSD template-matching confirmed "
                    "box A and box B genuine (clean match to their own plate's pristine terrain, SSD/px ~52) and "
                    "identified the former 'box C' as the copy-paste-affected residue (no clean match anywhere "
                    "searched, 20x worse SSD) -- it has been REMOVED. Box B's own LP-F5 appearance was itself "
                    "confirmed as a pixel-perfect paste of LP-F4's content (the actual copy the author describes); "
                    "its genuine source is LP-F4.")
    metrics_text = "\n".join(PL.wrap_text(l, 165) for l in metrics_lines)

    caption = (f"What this shows: {QUESTION_NAME[district]} fjord district, native window y{y0}-{y1}, x{x0}-{x1}. "
               f"BEFORE: Stage-D baseline + the author's OWN raw strokes (true colours, unsmoothed) + this "
               f"control's centrelines on top in THIN BLACK (authored_stroke) and DARK GREY (generated_secondary, "
               f"R131 elaboration). AFTER: the carve SAMPLE (installed l3_glacial_v7.py --control, one run per "
               f"feature, elementwise-min combine) with a depth wash (>1 m, saturating at 400 m).")
    question = f"{district} -- carve this in the pilot? Sketch corrections if not."

    out_path = OUT / f"PLATE_{district}{plate_suffix}_confirmation.png"
    _render(before_img=np.array(before), after_img=after_tinted, zD=zD, carved=carved, land=land, step_km=step_km,
            zoom_centers=zoom_centers, caption=caption, question=question, metrics_text=metrics_text,
            district=district, out_path=out_path, water=water, control=control, win_y0=y0, win_x0=x0)
    return out_path


def _render(before_img, after_img, zD, carved, land, step_km, zoom_centers, caption, question, metrics_text,
            district, out_path, water=None, control=None, win_y0=0, win_x0=0):
    H, W = land.shape
    ZOOM_PX, ZOOM_SCALE, ZOOM_VEXAG = min(220, H, W), 2, 3.0
    cap_wrapped = PL.wrap_text(caption, 165)
    q_wrapped = PL.wrap_text("QUESTION: " + question, 165)
    n_legend_lines = 9 if district == "KE" else (7 if district == "LP" else 5)
    n_cap_lines = cap_wrapped.count("\n") + 1
    n_q_lines = q_wrapped.count("\n") + 1
    n_metrics_lines = metrics_text.count("\n") + 1
    footer_h = (10 + n_legend_lines * 20 + 16 + n_cap_lines * PL.LINE_H + 16 + n_q_lines * PL.LINE_H + 16 +
                n_metrics_lines * PL.LINE_H + 20)
    MARGIN_TOP, MARGIN_SIDE = 40, 20
    ZOOM_ROW_H = len(zoom_centers) * (ZOOM_PX * ZOOM_SCALE + 60) if zoom_centers else 0
    canvas_w = max(W * 2 + MARGIN_SIDE * 3, 1200)
    canvas_h = H + MARGIN_TOP + ZOOM_ROW_H + footer_h
    canvas = Image.new("RGB", (canvas_w, canvas_h), (250, 250, 248))
    d = ImageDraw.Draw(canvas)
    d.text((MARGIN_SIDE, 8), f"{district} fjord district -- confirmation plate (builder_RET, R131/R132/R133)",
           fill=(0, 0, 0), font=PL.FONT_B)

    x, y = MARGIN_SIDE, MARGIN_TOP
    canvas.paste(Image.fromarray(before_img), (x, y))
    d.rectangle([x, y, x + W - 1, y + H - 1], outline=(0, 0, 0), width=1)
    d.text((x + 4, y + 4), "BEFORE: Stage-D baseline + raw strokes + tiered centrelines", fill=(255, 255, 0), font=PL.FONT_B)
    x += W + MARGIN_SIDE
    canvas.paste(Image.fromarray(after_img), (x, y))
    d.rectangle([x, y, x + W - 1, y + H - 1], outline=(0, 0, 0), width=1)
    d.text((x + 4, y + 4), "AFTER: carve SAMPLE + depth wash", fill=(255, 255, 0), font=PL.FONT_B)

    zy = y + H + 30
    for zi, ctr in enumerate(zoom_centers):
        cy_, cx_ = ctr["y"], ctr["x"]
        half = ZOOM_PX // 2
        y0z = int(np.clip(cy_ - half, 0, max(0, H - ZOOM_PX))); x0z = int(np.clip(cx_ - half, 0, max(0, W - ZOOM_PX)))
        sl = (slice(y0z, y0z + ZOOM_PX), slice(x0z, x0z + ZOOM_PX))
        before_crop = PL.base_hillshade_rgb(zD[sl], land[sl], step_km / ZOOM_VEXAG)
        after_crop = PL.base_hillshade_rgb(carved[sl], land[sl], step_km / ZOOM_VEXAG)
        depth_crop = np.clip(zD[sl].astype(np.float64) - carved[sl].astype(np.float64), 0, None)
        depth_crop = np.where(depth_crop > 1.0, depth_crop, 0.0)
        after_crop = PL.depth_tint(after_crop, depth_crop, max_alpha=0.45)
        if water is not None:
            before_crop[water[sl]] = COL_WATER
            after_crop[water[sl]] = COL_WATER
        zb = Image.fromarray(before_crop).resize((ZOOM_PX * ZOOM_SCALE, ZOOM_PX * ZOOM_SCALE), Image.NEAREST)
        za = Image.fromarray(after_crop).resize((ZOOM_PX * ZOOM_SCALE, ZOOM_PX * ZOOM_SCALE), Image.NEAREST)
        if district == "KE" and control is not None and "r134_correction_log" in control:
            zd_draw = ImageDraw.Draw(zb)
            draw_r134_corrections(zd_draw, control, win_y0 + y0z, win_x0 + x0z, scale=ZOOM_SCALE,
                                   only_near=(win_y0 + y0z + ZOOM_PX / 2, win_x0 + x0z + ZOOM_PX / 2),
                                   near_radius_native=ZOOM_PX * 0.75)
        zx = MARGIN_SIDE
        label = ctr.get("label", f"{ctr.get('size_px')} px, max depth {ctr.get('max_depth_m')} m")
        d.text((zx, zy - 20), f"ZOOM {zi+1}: native y={y0z},x={x0z} ({ZOOM_SCALE}x, {ZOOM_VEXAG:.0f}x vexag; "
                               f"{label})", fill=(0, 0, 0), font=PL.FONT)
        canvas.paste(zb, (zx, zy)); d.rectangle([zx, zy, zx + zb.width - 1, zy + zb.height - 1], outline=(0, 0, 0), width=1)
        d.text((zx + 4, zy + 4), "BEFORE", fill=(255, 255, 0), font=PL.FONT_B)
        zx2 = zx + zb.width + MARGIN_SIDE
        canvas.paste(za, (zx2, zy)); d.rectangle([zx2, zy, zx2 + za.width - 1, zy + za.height - 1], outline=(0, 0, 0), width=1)
        d.text((zx2 + 4, zy + 4), "AFTER", fill=(255, 255, 0), font=PL.FONT_B)
        zy = zy + zb.height + 50

    legend_y = zy + 10 if zoom_centers else (y + H + 10)
    legend_items = [
        (COL_RED_STROKE, "author's red stroke (main fjord, as drawn)", "line"),
        (COL_ORANGE_STROKE, "author's orange stroke (branch, as drawn)", "line"),
        (COL_AUTHORED_BLACK, "authored_stroke centreline (thin black)", "line"),
        (COL_GENERATED_GREY, "generated_secondary centreline (dark grey, R131)", "line"),
        (COL_WATER, "authored lake/channel (partition cls 2/3, hard mask)", "fill"),
    ]
    if district == "KE":
        legend_items += [
            (COL_R134_TRIM, "R134: trimmed short of the lake", "line"),
            (COL_R134_REROUTE, "R134: re-routed around the lake", "line"),
            (COL_R134_DRAINAGE, "R134: kept as the lake's drainage route (circled head)", "line"),
            (COL_R134_REMOVED, "R134: REMOVED -- original extent, no land margin (dotted)", "line"),
        ]
    if district == "LP":
        legend_items += [((230, 200, 0), "R135-3: author's yellow clear-sea box (preview only)", "outline"),
                          (COL_R137_EXTENSION, "R137-2: mouth extension to nearest shore (34 trunks, PROPOSED)", "line")]
    PL.draw_legend(d, MARGIN_SIDE, legend_y, legend_items)
    cap_y = legend_y + n_legend_lines * 20 + 16
    d.multiline_text((MARGIN_SIDE, cap_y), cap_wrapped, fill=(0, 0, 0), font=PL.FONT, spacing=PL.LINE_H - 11)
    q_y = cap_y + n_cap_lines * PL.LINE_H + 16
    d.multiline_text((MARGIN_SIDE, q_y), q_wrapped, fill=(150, 0, 0), font=PL.FONT_B, spacing=PL.LINE_H - 11)
    m_y = q_y + n_q_lines * PL.LINE_H + 16
    d.multiline_text((MARGIN_SIDE, m_y), metrics_text, fill=(0, 0, 80), font=PL.FONT, spacing=PL.LINE_H - 11)
    canvas.save(out_path)


if __name__ == "__main__":
    import hashlib
    which = sys.argv[1:] or list(DISTRICT_CONTROL.keys())
    for d in which:
        if d == "LP":
            # LP's native window is ~8,000 cells wide -- too wide for one canvas at 1:1; split west/east at the
            # window midpoint (R133's own allowance: "if one canvas gets absurd, LP may be two plates").
            win = json.loads((CONTROLS / DISTRICT_CONTROL["LP"]).read_text(encoding="utf-8"))["window"]
            mid_w = win["w"] // 2
            west = dict(y0=win["y0"], x0=win["x0"], h=win["h"], w=mid_w)
            east = dict(y0=win["y0"], x0=win["x0"] + mid_w, h=win["h"], w=win["w"] - mid_w)
            for suffix, sw in (("_west", west), ("_east", east)):
                p = make_plate("LP", sub_window=sw, plate_suffix=suffix)
                print("LP" + suffix, "wrote", p, hashlib.sha256(p.read_bytes()).hexdigest())
            continue
        p = make_plate(d)
        print(d, "wrote", p, hashlib.sha256(p.read_bytes()).hexdigest())
