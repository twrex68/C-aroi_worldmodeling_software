"""R117-2 plate furniture, built self-contained (PIL + cearoi_s12_sheet_geom_v3) because the installed shared
renderer, scripts/cearoi_diag_render_v3.py, imports `from cearoi_diag_render_v1 import *` and v1 does not exist
anywhere under scripts/ or the archive (checked: `python -c "import cearoi_diag_render_v3"` raises
ModuleNotFoundError for cearoi_diag_render_v1 on this host) -- a preservation gap (MEMORY.md's
'cearoi-preservation-gaps'), reported in the final response, not fixed here (scripts/ is out of bounds for a
builder). R117-2 requires on every author plate: a locator inset, a readable extent with scale bar and lat/lon, a
legend, before/after, and a caption stating what is shown and what is being decided; overview before zoom.
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import ws_common as C

FONT = None
FONT_B = None
try:
    FONT = ImageFont.truetype("arial.ttf", 15)
    FONT_B = ImageFont.truetype("arialbd.ttf", 17)
except Exception:
    FONT = ImageFont.load_default()
    FONT_B = FONT

# [PROPOSED, found by inspection]: the district's valley corridors cover only ~4% of its 1.13M km2 land (the
# authored trunk widths/counts at THIS district's real size), so a "quiet area" polygon (district land minus every
# corridor minus drawn stamps) is typically 95-98% of the land -- its boundary is then visually just the coastline
# again, drawn in COL_QUIET, which reads as a thick green coastline outline rather than useful information. Quiet
# polygons at or above this size are kept in the JSON/npz (the quiet_area_fraction number is still reported on
# every plate) but are not drawn on the overview map; a genuinely small interior quiet pocket (below this) still
# draws normally.
QUIET_DRAW_MAX_KM2 = 50000.0

COL_TRUNK = (210, 20, 20)
COL_TRIB = (255, 150, 0)
COL_DIVIDE = (30, 60, 210)
COL_QUIET = (40, 160, 70)
COL_FOCAL = (150, 20, 160)
COL_DEPTH_TINT = (25, 90, 230)   # the AFTER overview's translucent "composition carve depth" wash

# [coordinator plate-fix round] the first draft's overview strokes (trunk width 3, tributary width 2 px on a
# ~2000x1300 px canvas) read as thin scattered dashes at whole-district scale. Thickened for the overview only
# (trunk clearly the thicker/primary line, tributary a touch thinner but still legible) -- the ZOOM panels below
# draw at native-cell fidelity regardless of this, so the strokes' true corridor width is never implied here.
TRUNK_W_OVERVIEW, TRIB_W_OVERVIEW = 6, 3


def base_hillshade_rgb(z, land, step_km, sea=(120, 160, 195)):
    hs = C.hillshade(z, step_km)
    base = (0.35 + 0.65 * hs)
    rgb = np.zeros(z.shape + (3,), np.float64)
    land_tint = np.array([0.80, 0.74, 0.58])
    for c in range(3):
        rgb[..., c] = np.where(land, base * land_tint[c] * 255.0, 0.0)
    img = rgb.astype(np.uint8)
    img[~land] = sea
    return img


def draw_graticule(draw: ImageDraw.ImageDraw, geom: C.ETGeom, h, w, lat_step=2.0, lon_step=4.0, color=(255, 255, 255)):
    lat0, lat1 = geom.latlon_local(np.array([0, h - 1]), np.array([0, 0]))[0]
    lat_top, lat_bot = float(min(lat0, lat1)), float(max(lat0, lat1))
    lat_vals = np.arange(np.ceil(lat_top / lat_step) * lat_step, lat_bot, lat_step)
    g3 = geom.g
    lon0 = geom.latlon_local(np.array([0]), np.array([0]))[1][0]
    lon1 = geom.latlon_local(np.array([0]), np.array([w - 1]))[1][0]
    lon_lo, lon_hi = (float(lon0), float(lon1)) if lon0 < lon1 else (float(lon1), float(lon0))
    for lat_v in lat_vals:
        lons = np.linspace(lon_lo - 2, lon_hi + 2, 300)
        lats = np.full_like(lons, lat_v)
        y_f, x_f = g3.inverse(lats, lons)
        y_loc = y_f - geom.win["y0"]; x_loc = x_f - geom.win["x0"]
        pts = [(float(x_), float(y_)) for x_, y_ in zip(x_loc, y_loc) if 0 <= x_ <= w and 0 <= y_ <= h]
        if len(pts) > 1:
            draw.line(pts, fill=color, width=1)
            draw.text((pts[0][0] + 3, pts[0][1] - 14), f"{lat_v:.0f}S", fill=color, font=FONT)
    lon_vals = np.arange(np.ceil(lon_lo / lon_step) * lon_step, lon_hi, lon_step)
    for lon_v in lon_vals:
        lats = np.linspace(lat_top - 2, lat_bot + 2, 300)
        lons = np.full_like(lats, lon_v)
        y_f, x_f = g3.inverse(lats, lons)
        y_loc = y_f - geom.win["y0"]; x_loc = x_f - geom.win["x0"]
        pts = [(float(x_), float(y_)) for x_, y_ in zip(x_loc, y_loc) if 0 <= x_ <= w and 0 <= y_ <= h]
        if len(pts) > 1:
            draw.line(pts, fill=color, width=1)
            draw.text((pts[0][0] + 3, pts[0][1] + 2), f"{lon_v:.0f}E", fill=color, font=FONT)


def draw_scale_bar(draw, geom: C.ETGeom, x0, y0, bar_km=100.0):
    dy_mean, dx_mean = geom.mean_steps()
    px_len = bar_km / dx_mean
    draw.line([(x0, y0), (x0 + px_len, y0)], fill=(0, 0, 0), width=4)
    for frac, lab in ((0.0, "0"), (0.5, f"{bar_km/2:.0f}"), (1.0, f"{bar_km:.0f} km")):
        xx = x0 + frac * px_len
        draw.line([(xx, y0 - 5), (xx, y0 + 5)], fill=(0, 0, 0), width=2)
        draw.text((xx - 10, y0 + 8), lab, fill=(0, 0, 0), font=FONT)


def locator_inset(district_slug, win, max_h=170):
    """Sized by a fixed MAX HEIGHT, not width: the Ela Taräm sheet is tall/narrow (8192x4914, H/W=1.67), so a
    width-fixed thumbnail (the first draft's bug) is ~370 px tall and overlaps the main panel below a 90 px top
    margin. A height-fixed thumbnail stays narrow and fits a modest top margin regardless of a sheet's aspect."""
    cls_full = np.load(C.PARTITION_DIR / f"{C.SLUG}_partition.npz")["cls"]
    land_full = cls_full != 0
    f = 12
    H, W = land_full.shape
    Hd, Wd = H // f, W // f
    small = land_full[:Hd * f, :Wd * f].reshape(Hd, f, Wd, f).any(axis=(1, 3))
    img = np.where(small[..., None], np.array([225, 220, 200]), np.array([120, 160, 195])).astype(np.uint8)
    out_w = max(60, int(round(max_h * Wd / Hd)))
    im = Image.fromarray(img).resize((out_w, max_h), Image.NEAREST)
    d = ImageDraw.Draw(im)
    sx, sy = out_w / Wd, max_h / Hd
    x0, y0, h, w = win["x0"] / f, win["y0"] / f, win["h"] / f, win["w"] / f
    d.rectangle([x0 * sx, y0 * sy, (x0 + w) * sx, (y0 + h) * sy], outline=(220, 20, 20), width=2)
    d.rectangle([0, 0, im.width - 1, im.height - 1], outline=(0, 0, 0), width=1)
    d.text((4, 2), "Ela Taräm sheet", fill=(0, 0, 0), font=FONT)
    return im


def draw_legend(draw, x0, y0, items, line_h=20):
    for i, (color, label, kind) in enumerate(items):
        y = y0 + i * line_h
        if kind == "line":
            draw.line([(x0, y + 7), (x0 + 24, y + 7)], fill=color, width=3)
        elif kind == "fill":
            draw.rectangle([x0, y, x0 + 24, y + 14], fill=color, outline=(0, 0, 0))
        elif kind == "outline":
            draw.rectangle([x0, y, x0 + 24, y + 14], outline=color, width=2)
        draw.text((x0 + 32, y), label, fill=(0, 0, 0), font=FONT)


def depth_tint(img_rgb, depth_m, sat_m=400.0, max_alpha=0.75, color=COL_DEPTH_TINT):
    """[coordinator plate-fix round] translucent blue wash over img_rgb wherever depth_m > 0 (ref-minus-carved,
    i.e. how much THIS composition's carve deepened the native-only reference), alpha scaled linearly by depth_m
    and saturating at sat_m. Pure numpy alpha blend, no PIL compositing surprises."""
    a = np.clip(depth_m / sat_m, 0.0, 1.0) * max_alpha
    out = img_rgb.astype(np.float64).copy()
    col = np.array(color, np.float64)
    for c in range(3):
        out[..., c] = out[..., c] * (1 - a) + col[c] * a
    return np.clip(out, 0, 255).astype(np.uint8)


def largest_deepened_clusters(z_native, carved, min_depth_m=1.0, n=2, min_sep_px=150):
    """Connected components of (z_native - carved) > min_depth_m, ranked by AREA (the coordinator's 'or better the
    largest-area deepened component'). Returns up to n centroids (y, x, size_px, max_depth_m), each at least
    min_sep_px from any already-picked centroid (so a second pick is a genuinely different cluster, not a
    neighbour of the first -- used to look for a junction/hanging-tributary pair)."""
    diff = z_native.astype(np.float64) - carved.astype(np.float64)
    deepened = diff > min_depth_m
    lab, nlab = ndimage.label(deepened, structure=np.ones((3, 3), bool))
    if not nlab:
        return []
    sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, nlab + 1))
    order = np.argsort(sizes)[::-1]
    picks = []
    for i0 in order:
        i = int(i0) + 1
        m = lab == i
        ys, xs = np.nonzero(m)
        cy, cx = float(ys.mean()), float(xs.mean())
        if any(np.hypot(cy - p["y"], cx - p["x"]) < min_sep_px for p in picks):
            continue
        picks.append(dict(y=cy, x=cx, size_px=int(sizes[i0]), max_depth_m=round(float(diff[m].max()), 1)))
        if len(picks) >= n:
            break
    return picks


def draw_feature(draw, design_feat, geom, color, width=2, label_heads=False):
    pts = [(p["x"], p["y"]) for p in design_feat["centreline_local"]]
    if len(pts) > 1:
        draw.line(pts, fill=color, width=width)


def draw_polygon_feature(draw, feat, color, fill_alpha_img=None, outline_width=2):
    poly = feat.get("polygon_local")
    if not poly:
        return
    pts = [(p["x"], p["y"]) for p in poly]
    draw.line(pts + [pts[0]], fill=color, width=outline_width)


LINE_H = 19   # px per wrapped text line at FONT size (measured generously; see make_overlay_plate's dynamic footer)


def footer_text_blocks(design, question, metrics_text, wrap_chars=165, depth_stats=None):
    cap = (f"What this shows: the ET fjord district ({C.SLUG}), window rows {geom_win_note(design)} "
           f"(R125 base/extent/drawn ranges unchanged); BEFORE is the real Stage D baseline "
           f"(builder_P1/outD_b); the overlay is the '{design['layout_id']}' composition's persistent control "
           f"graph (plan r2 Sec4.2); AFTER (when shown) is a carve preview on a capped, evenly-sampled subset of "
           f"this design's trunks via the installed, unmodified l3_glacial_v7.py --control (sha256 de8cd11c...), "
           f"run once per feature and combined by elementwise minimum (see run_carves.py), with a translucent blue "
           f"'composition carve depth' wash where this composition deepened v7's own native-only carve by more "
           f"than 1 m (alpha saturating at 400 m). Stage D texture in this preview is the BASELINE regime's -- the "
           f"final chain regrows it; this shows COMPOSITION, not final texture.")
    if depth_stats:
        cap += (f" This layout: {depth_stats['n_deepened_px']:,} px deepened > 1 m vs the native-only reference "
                f"(max depth {depth_stats['max_depth_m']:.0f} m, deepest/largest-area cluster at native "
                f"y={depth_stats['y']},x={depth_stats['x']}).")
    cap_wrapped = wrap_text(cap, wrap_chars)
    q_wrapped = wrap_text("QUESTION: " + question, wrap_chars)
    metrics_wrapped = metrics_text or ""
    return cap_wrapped, q_wrapped, metrics_wrapped


def geom_win_note(design):
    w = design["window"]
    return f"{w['y0']}-{w['y0']+w['h']}, cols {w['x0']}-{w['x0']+w['w']}"


def make_overlay_plate(zD, land, geom, design, title, question, out_path, carved=None, norway_panel=None,
                        metrics_text=None, z_native=None, zoom_centers=None):
    H, W = zD.shape
    step_km = 0.5 * sum(geom.mean_steps())
    base_img = base_hillshade_rgb(zD, land, step_km)
    depth_stats = None
    after_img_plain = None
    before_zoom_src = None
    if carved is not None:
        after_img_plain = base_hillshade_rgb(carved, land, step_km)
        after_img = after_img_plain
        # the fair zoom BASELINE is v7's own native-only carve (what the glacial stage does with NO composition at
        # all), not raw zD -- zD vs carved would show v7's huge pre-existing native carve, not this layout's own
        # effect (the same correction honesty_checks.py already made; see its docstring)
        before_zoom_src = z_native if z_native is not None else zD
        if z_native is not None:
            # [coordinator plate-fix round] tint the AFTER OVERVIEW by how much THIS composition deepened v7's
            # own native-only carve (NOT vs raw zD, which is dominated by v7's pre-existing native carve regardless
            # of --control -- see honesty_checks.py's own correction) so the carved systems are locatable at
            # whole-district scale even though the raw hillshade difference is too subtle to see there.
            depth_m = np.clip(z_native.astype(np.float64) - carved.astype(np.float64), 0, None)
            depth_m = np.where(depth_m > 1.0, depth_m, 0.0)
            after_img = depth_tint(after_img, depth_m)
            n_deep = int((depth_m > 1.0).sum())
            max_depth = float(depth_m.max()) if n_deep else 0.0
            if zoom_centers:
                depth_stats = dict(n_deepened_px=n_deep, max_depth_m=max_depth,
                                    y=int(round(zoom_centers[0]["y"])) + geom.win["y0"],
                                    x=int(round(zoom_centers[0]["x"])) + geom.win["x0"])

    # ---- dynamic footer height: legend + caption + question + metrics, each sized from its ACTUAL line count,
    # not a fixed guess (a fixed-offset first draft clipped the metrics block off the bottom of the canvas) ----
    cap_wrapped, q_wrapped, metrics_wrapped = footer_text_blocks(design, question, metrics_text, depth_stats=depth_stats)
    n_legend_lines = 6 if (carved is not None and z_native is not None) else 5
    n_cap_lines = cap_wrapped.count("\n") + 1
    n_q_lines = q_wrapped.count("\n") + 1
    n_metrics_lines = (metrics_wrapped.count("\n") + 1) if metrics_wrapped else 0
    footer_h = (10 + n_legend_lines * 20 + 16 + n_cap_lines * LINE_H + 16 + n_q_lines * LINE_H + 16 +
                (n_metrics_lines * LINE_H if metrics_wrapped else 0) + 20)

    MARGIN_TOP, MARGIN_SIDE = 200, 20
    MARGIN_BOT = footer_h
    panel_w = W
    n_panels = 1 + (1 if carved is not None else 0)
    canvas_w = panel_w * n_panels + MARGIN_SIDE * (n_panels + 1) + (260 if norway_panel is not None else 0)
    # a ZOOM row (R117-2: overview first, zoom second): at whole-district scale (~1.2-1.9 km/px over a ~1300x2000
    # px frame) a few-km-wide carved corridor is invisible in the AFTER panel -- the corridors are real (the carve
    # summary's touched_px / lowered_m are not), just too narrow to see from orbit. Added after a first full-size
    # render made BEFORE and AFTER visually indistinguishable at this zoom.
    ZOOM_PX, ZOOM_SCALE, ZOOM_VEXAG = 260, 2, 4.0
    n_zoom_rows = (len(zoom_centers) if zoom_centers else (1 if carved is not None else 0))
    ZOOM_ROW_H = n_zoom_rows * (ZOOM_PX * ZOOM_SCALE + 60) if carved is not None else 0
    canvas_h = H + MARGIN_TOP + ZOOM_ROW_H + MARGIN_BOT
    canvas = Image.new("RGB", (canvas_w, canvas_h), (250, 250, 248))
    d = ImageDraw.Draw(canvas)
    d.text((MARGIN_SIDE, 8), title, fill=(0, 0, 0), font=FONT_B)

    def paste_panel(img_arr, x0, y0, subtitle):
        im = Image.fromarray(img_arr)
        canvas.paste(im, (x0, y0))
        d.rectangle([x0, y0, x0 + W - 1, y0 + H - 1], outline=(0, 0, 0), width=1)
        d.text((x0 + 4, y0 + 4), subtitle, fill=(255, 255, 0), font=FONT_B)
        return x0, y0

    x = MARGIN_SIDE
    y = MARGIN_TOP
    x_before = x
    paste_panel(base_img, x, y, "BEFORE (Stage D baseline, unpainted)")
    panel_draw = ImageDraw.Draw(canvas)
    # overlay strokes drawn directly on the BEFORE panel (compose a temp image offset by x,y)
    overlay = Image.new("RGB", (W, H))
    overlay.paste(Image.fromarray(base_img), (0, 0))
    od = ImageDraw.Draw(overlay)
    for feat in design["features"]:
        if feat["kind"] == "trunk_valley":
            draw_feature(od, feat, geom, COL_TRUNK, TRUNK_W_OVERVIEW)
        elif feat["kind"] == "tributary_valley":
            draw_feature(od, feat, geom, COL_TRIB, TRIB_W_OVERVIEW)
        elif feat["kind"] == "divide_segment":
            draw_feature(od, feat, geom, COL_DIVIDE, 2)
        elif feat["kind"] == "quiet_area" and feat.get("area_km2", 0) < QUIET_DRAW_MAX_KM2:
            draw_polygon_feature(od, feat, COL_QUIET, outline_width=2)
        elif feat["kind"] == "focal_form":
            draw_polygon_feature(od, feat, COL_FOCAL, outline_width=3)
    draw_graticule(od, geom, H, W, color=(255, 255, 255))
    draw_scale_bar(od, geom, 20, H - 30)
    canvas.paste(overlay, (x, y))
    d.rectangle([x, y, x + W - 1, y + H - 1], outline=(0, 0, 0), width=1)
    d.text((x + 4, y + 4), "BEFORE + the composition overlay", fill=(255, 255, 0), font=FONT_B)
    x += W + MARGIN_SIDE

    if carved is not None:
        paste_panel(after_img, x, y, "AFTER (carve preview through the real v41-baseline + glacial v7 pipeline)")
        x += W + MARGIN_SIDE

    if norway_panel is not None:
        nim = norway_panel.resize((240, int(240 * norway_panel.height / norway_panel.width)))
        canvas.paste(nim, (x, y))
        d.rectangle([x, y, x + nim.width - 1, y + nim.height - 1], outline=(0, 0, 0), width=1)
        d.text((x + 4, y + 4), "Norway reference (equal footprint)", fill=(255, 255, 0), font=FONT_B)

    zoom_row_bottom = y + H
    if carved is not None:
        centers = zoom_centers
        if not centers:
            diff0 = before_zoom_src.astype(np.float64) - carved.astype(np.float64)
            picks = largest_deepened_clusters(before_zoom_src, carved, n=1)
            centers = picks if picks else [dict(y=H / 2, x=W / 2, size_px=0, max_depth_m=0.0)]
        zy = y + H + 30
        for zi, ctr in enumerate(centers):
            cy_, cx_ = ctr["y"], ctr["x"]
            half = ZOOM_PX // 2
            y0z = int(np.clip(cy_ - half, 0, max(0, H - ZOOM_PX))); x0z = int(np.clip(cx_ - half, 0, max(0, W - ZOOM_PX)))
            sl = (slice(y0z, y0z + ZOOM_PX), slice(x0z, x0z + ZOOM_PX))
            # [coordinator plate-fix round, 2nd pass] a plain hillshade at the overview's own light/step barely
            # shows a few-hundred-m-deep, several-km-wide trough once overdeepened+U-profiled (confirmed: a first
            # version of this zoom, sliced from the already-rendered full-window images, showed one cluster clearly
            # and the other almost not at all). BOTH zoom crops are re-rendered FRESH from their own elevation
            # arrays at ZOOM_VEXAG x steeper apparent slope (step_km / ZOOM_VEXAG fed to the same hillshade
            # function -- a standard, labelled vertical-exaggeration convention, not a different dataset).
            before_crop_img = base_hillshade_rgb(before_zoom_src[sl], land[sl], step_km / ZOOM_VEXAG)
            after_crop_img = base_hillshade_rgb(carved[sl], land[sl], step_km / ZOOM_VEXAG)
            # [coordinator plate-fix round, 3rd pass] a single-azimuth hillshade can make a trough running near-
            # parallel to the light direction nearly invisible even at 4x vertical exaggeration (confirmed: L2's
            # zoom 1, a real 397 m / 781-px deepened patch, barely showed in hillshade alone). Overlay the SAME
            # depth-tint used on the overview (lighter alpha so terrain texture stays visible) directly on the
            # AFTER-zoom crop too, so the exact deepened cells are unambiguous regardless of light-direction luck.
            depth_crop = np.clip(before_zoom_src[sl].astype(np.float64) - carved[sl].astype(np.float64), 0, None)
            depth_crop = np.where(depth_crop > 1.0, depth_crop, 0.0)
            after_crop_img = depth_tint(after_crop_img, depth_crop, max_alpha=0.45)
            zb = Image.fromarray(before_crop_img).resize((ZOOM_PX * ZOOM_SCALE, ZOOM_PX * ZOOM_SCALE), Image.NEAREST)
            za = Image.fromarray(after_crop_img).resize((ZOOM_PX * ZOOM_SCALE, ZOOM_PX * ZOOM_SCALE), Image.NEAREST)
            zx = MARGIN_SIDE
            label = ("deepest/largest carved cluster" if zi == 0 else "second cluster (junction/tributary check)")
            d.text((zx, zy - 20), f"ZOOM {zi+1}: {label} (native cells, {ZOOM_SCALE}x display blow-up, hillshade "
                                   f"vertical exaggeration {ZOOM_VEXAG:.0f}x for trough visibility -- elevation data "
                                   f"itself unchanged; box at native y={y0z+geom.win['y0']},x={x0z+geom.win['x0']}, "
                                   f"size {ctr.get('size_px','?')} px, max depth vs native-only {ctr.get('max_depth_m','?')} m):",
                   fill=(0, 0, 0), font=FONT)
            canvas.paste(zb, (zx, zy))
            d.rectangle([zx, zy, zx + zb.width - 1, zy + zb.height - 1], outline=(0, 0, 0), width=1)
            d.text((zx + 4, zy + 4), "BEFORE (zoom: native-only reference, no composition)", fill=(255, 255, 0), font=FONT_B)
            zx2 = zx + zb.width + MARGIN_SIDE
            canvas.paste(za, (zx2, zy))
            d.rectangle([zx2, zy, zx2 + za.width - 1, zy + za.height - 1], outline=(0, 0, 0), width=1)
            d.text((zx2 + 4, zy + 4), "AFTER (zoom: this composition, carved)", fill=(255, 255, 0), font=FONT_B)
            # scale bar for the ZOOMED (2x-upscaled) crop: px_per_km at native res x ZOOM_SCALE
            dy_mean_z, dx_mean_z = geom.mean_steps()
            bar_km_z = 10.0
            bar_px_z = bar_km_z / dx_mean_z * ZOOM_SCALE
            sbx, sby = zx2 + 10, zy + za.height - 22
            d.line([(sbx, sby), (sbx + bar_px_z, sby)], fill=(0, 0, 0), width=3)
            d.text((sbx, sby + 4), f"{bar_km_z:.0f} km", fill=(0, 0, 0), font=FONT)
            zoom_row_bottom = zy + zb.height
            zy = zoom_row_bottom + 50

    # locator inset (top-right of the whole canvas)
    loc = locator_inset(C.SLUG, geom.win)
    canvas.paste(loc, (canvas_w - loc.width - 10, 8))

    # legend, caption, question, metrics -- each Y computed from the END of the previous block (actual line
    # count), so the footer_h reserved above always exactly contains them (no fixed-offset guessing / clipping)
    legend_y = zoom_row_bottom + 10
    legend_items = [(COL_TRUNK, "trunk", "line"), (COL_TRIB, "tributary", "line"), (COL_DIVIDE, "divide (not carved)", "line"),
                     (COL_QUIET, "quiet area", "outline"), (COL_FOCAL, "focal form", "outline")]
    if carved is not None and z_native is not None:
        legend_items.append((COL_DEPTH_TINT, "composition carve depth (vs native-only, >1m, sat. 400m)", "fill"))
    draw_legend(d, MARGIN_SIDE, legend_y, legend_items)
    cap_y = legend_y + n_legend_lines * 20 + 16
    d.multiline_text((MARGIN_SIDE, cap_y), cap_wrapped, fill=(0, 0, 0), font=FONT, spacing=LINE_H - 11)
    q_y = cap_y + n_cap_lines * LINE_H + 16
    d.multiline_text((MARGIN_SIDE, q_y), q_wrapped, fill=(150, 0, 0), font=FONT_B, spacing=LINE_H - 11)
    if metrics_wrapped:
        metrics_y = q_y + n_q_lines * LINE_H + 16
        d.multiline_text((MARGIN_SIDE, metrics_y), metrics_wrapped, fill=(0, 0, 80), font=FONT, spacing=LINE_H - 11)
    canvas.save(out_path)
    return out_path


def make_transparent_overlay(design, geom, h, w, out_path):
    """A registered, transparent-background PNG of JUST this layout's strokes (same pixel frame as the base plate's
    district panel: window-local native cells, no downsample), for the author to layer over the base plate in an
    external tool. PIL supports RGBA alpha trivially (Image.new('RGBA', ..., (0,0,0,0)))."""
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for feat in design["features"]:
        if feat["kind"] == "trunk_valley":
            draw_feature(od, feat, geom, COL_TRUNK + (255,), TRUNK_W_OVERVIEW)
        elif feat["kind"] == "tributary_valley":
            draw_feature(od, feat, geom, COL_TRIB + (255,), TRIB_W_OVERVIEW)
        elif feat["kind"] == "divide_segment":
            draw_feature(od, feat, geom, COL_DIVIDE + (255,), 2)
        elif feat["kind"] == "quiet_area" and feat.get("area_km2", 0) < QUIET_DRAW_MAX_KM2:
            draw_polygon_feature(od, feat, COL_QUIET + (255,), outline_width=2)
        elif feat["kind"] == "focal_form":
            draw_polygon_feature(od, feat, COL_FOCAL + (255,), outline_width=3)
    overlay.save(out_path)
    return out_path


def make_base_plate(zD, land, geom, out_path, caption):
    H, W = zD.shape
    base_img = base_hillshade_rgb(zD, land, 0.5 * sum(geom.mean_steps()))
    MARGIN_TOP, MARGIN_BOT, MARGIN_SIDE = 200, 140, 20
    canvas = Image.new("RGB", (W + 2 * MARGIN_SIDE + 240, H + MARGIN_TOP + MARGIN_BOT), (250, 250, 248))
    d = ImageDraw.Draw(canvas)
    d.text((MARGIN_SIDE, 8), "ET fjord district (ela_tarem) -- UNPAINTED BASE for sketched corrections", fill=(0, 0, 0), font=FONT_B)
    x, y = MARGIN_SIDE, MARGIN_TOP
    overlay = Image.new("RGB", (W, H)); overlay.paste(Image.fromarray(base_img), (0, 0))
    od = ImageDraw.Draw(overlay)
    draw_graticule(od, geom, H, W)
    draw_scale_bar(od, geom, 20, H - 30)
    canvas.paste(overlay, (x, y))
    d.rectangle([x, y, x + W - 1, y + H - 1], outline=(0, 0, 0), width=1)
    loc = locator_inset(C.SLUG, geom.win)
    canvas.paste(loc, (canvas.width - loc.width - 10, 8))
    d.multiline_text((MARGIN_SIDE, y + H + 10), wrap_text(caption, 190), fill=(0, 0, 0), font=FONT)
    canvas.save(out_path)
    return out_path


def wrap_text(text, width_chars):
    import textwrap
    return "\n".join(textwrap.wrap(text, width_chars))
