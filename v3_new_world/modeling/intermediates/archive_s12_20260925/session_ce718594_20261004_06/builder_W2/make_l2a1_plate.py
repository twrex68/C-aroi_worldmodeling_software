"""S13 W2 round 3 (R130) -- the L2-a1 confirmation plate. BEFORE = base hillshade + the author's OWN strokes
(faithful extraction: the raw, unsmoothed red/orange centrelines, in their true colours) + the L2-a1 elaborated
centrelines in thin black on top (so any deviation from the author's hand is directly visible, not just reported as
a number). AFTER = the real carve preview + the composition-carve-depth wash (vs the native-only reference, same
method as the L1/L2/L3 round). Two zooms at the densest authored clusters. Reuses plate_lib's primitives (hillshade,
graticule, scale bar, locator, legend, depth tint, zoom-row layout) rather than duplicating them.
"""
import json
import textwrap

import numpy as np
from PIL import Image, ImageDraw

import ws_common as C
import plate_lib as PL
import norway_panel as NP

HERE = C.WS
QUESTION = "L2-a1 as elaborated from your strokes -- carve this in the pilot? Sketch further corrections if not."


def draw_raw_lines(draw, lines_panel, color, width):
    for ln in lines_panel:
        pts = [(p[1], p[0]) for p in ln["path_panel"]]
        if len(pts) > 1:
            draw.line(pts, fill=color, width=width)


def draw_black_centrelines(draw, design, width=1):
    for f in design["features"]:
        if f["kind"] not in ("trunk_valley", "tributary_valley"):
            continue
        pts = [(p["x"], p["y"]) for p in f["centreline_local"]]
        if len(pts) > 1:
            draw.line(pts, fill=(20, 20, 20), width=width)


def main():
    ctx = C.load_context()
    geom = ctx["geom"]
    land = ctx["land_district"]
    H, W = land.shape
    zD = np.load(C.OUTD_B / f"{C.SLUG}_lem.npy").astype(np.float32)
    z_native = np.load(C.WS / "native_only_ref" / f"{C.SLUG}_glacial.npy")
    design = json.loads((HERE / "control_L2-a1_full.json").read_text(encoding="utf-8"))
    strokes = json.loads((HERE / "author_strokes_lines.json").read_text(encoding="utf-8"))
    carved = np.load(HERE / "carves_l2a1" / "L2-a1_carved.npy")
    carve_summary = json.loads((HERE / "carves_l2a1" / "L2-a1_carve_summary.json").read_text(encoding="utf-8"))
    measure = json.loads((HERE / "measure_report.json").read_text(encoding="utf-8"))

    step_km = 0.5 * sum(geom.mean_steps())
    base_img = PL.base_hillshade_rgb(zD, land, step_km)

    # ---- BEFORE: base + faithful author strokes (true colours, raw/unsmoothed) + L2-a1 elaborated in thin black
    before = Image.fromarray(base_img.copy())
    bd = ImageDraw.Draw(before)
    draw_raw_lines(bd, strokes["red_lines"], (227, 24, 45), 3)      # the author's own red, as drawn
    draw_raw_lines(bd, strokes["orange_lines"], (243, 99, 35), 2)   # the author's own orange, as drawn
    draw_black_centrelines(bd, design, width=1)                     # L2-a1's elaborated centrelines, thin black
    PL.draw_graticule(bd, geom, H, W, color=(255, 255, 255))
    PL.draw_scale_bar(bd, geom, 20, H - 30)

    # ---- AFTER: carved + composition-carve-depth wash (vs native-only reference)
    after_plain = PL.base_hillshade_rgb(carved, land, step_km)
    depth_m = np.clip(z_native.astype(np.float64) - carved.astype(np.float64), 0, None)
    depth_m = np.where(depth_m > 1.0, depth_m, 0.0)
    after_tinted = PL.depth_tint(after_plain, depth_m)
    n_deep = int((depth_m > 1.0).sum())
    max_depth = float(depth_m.max()) if n_deep else 0.0

    zoom_centers = PL.largest_deepened_clusters(z_native, carved, min_depth_m=1.0, n=2, min_sep_px=150)

    # ---- caption / metrics text
    dev = design.get("deviation_km_smoothing", {})
    flags = design.get("flags", {})
    metrics_lines = [
        f"L2-a1 (L2 with the author's fjord sketch, R130): authored trunks {design['n_trunks_built']}, "
        f"authored branches {design['n_branches_built']} ({len(flags.get('orange_orphans', []))} with no red "
        f"parent within tolerance -- forced to the nearest trunk, not dropped).",
        f"L2's originally-generated systems: {design['l2_generated_trunks_total']} trunks total, "
        f"{design['l2_generated_trunks_surviving']} RETAINED (> 40 km from any author trunk mouth) with their own tributaries.",
        f"Total features in L2-a1: {design['n_trunks_built'] + design['l2_generated_trunks_surviving']} trunks + "
        f"the rest tributaries = {len(design['features'])} objects.",
        f"Elaboration deviation from the raw extracted stroke (smoothing only, no added sinuosity): "
        f"median {dev.get('median')} km, p90 {dev.get('p90')} km, max {dev.get('max')} km (n={dev.get('n')} samples).",
        f"{len(flags.get('red_not_near_coast', []))} authored red trunks have a raw (pre-snap) mouth endpoint "
        f">15 km from the coast (flagged, not invented a fix) -- worst cases: " +
        ", ".join(f"comp{d['component_id']}={d['raw_mouth_to_coast_km']}km"
                  for d in sorted(flags.get('red_not_near_coast', []), key=lambda d: -d['raw_mouth_to_coast_km'])[:4]),
        f"Carve preview: ALL {carve_summary['n_runs']} features carved (no branch sampling needed -- "
        f"{carve_summary['total_elapsed_s']}s elapsed, under the ~45 min budget), {carve_summary['touched_px']} px touched vs raw baseline.",
        f"This plate: {n_deep:,} px deepened > 1 m vs the native-only reference (max depth {max_depth:.0f} m).",
    ]
    metrics_text = "\n".join(textwrap.fill(l, 165) for l in metrics_lines)

    caption = (f"What this shows: ET fjord district ({C.SLUG}), window rows {C.WIN['y0']}-{C.WIN['y0']+C.WIN['h']}, "
               f"cols {C.WIN['x0']}-{C.WIN['x0']+C.WIN['w']} (R125 base/extent/drawn ranges unchanged). BEFORE: the "
               f"real Stage D baseline with the author's OWN strokes overlaid faithfully (true colours, raw/"
               f"unsmoothed, extracted from PLATE_L2_overlay_carve.png sha 41f5342f...) and the L2-a1 elaborated "
               f"centrelines in thin black on top, so any smoothing deviation is directly visible, not just a "
               f"number. AFTER: the carve preview (installed, unmodified l3_glacial_v7.py --control, sha "
               f"de8cd11c..., one run per feature, elementwise-min combine) with the composition-carve-depth wash "
               f"(vs v7's native-only carve, >1 m, alpha saturating 400 m). Stage D texture is the BASELINE "
               f"regime's -- the final chain regrows it; this shows COMPOSITION, not final texture.")

    out_path = HERE / "PLATE_L2-a1_confirmation.png"
    _render(before_img=np.array(before), after_img=after_tinted, after_plain=after_plain, z_native=z_native,
            carved=carved, land=land, geom=geom, zoom_centers=zoom_centers, caption=caption, question=QUESTION,
            metrics_text=metrics_text, out_path=out_path)
    print("wrote", out_path, C.sha256_file(out_path))


def _render(before_img, after_img, after_plain, z_native, carved, land, geom, zoom_centers, caption, question,
            metrics_text, out_path):
    H, W = land.shape
    step_km = 0.5 * sum(geom.mean_steps())
    ZOOM_PX, ZOOM_SCALE, ZOOM_VEXAG = 260, 2, 4.0
    cap_wrapped = PL.wrap_text(caption, 165)
    q_wrapped = PL.wrap_text("QUESTION: " + question, 165)
    n_legend_lines = 7
    n_cap_lines = cap_wrapped.count("\n") + 1
    n_q_lines = q_wrapped.count("\n") + 1
    n_metrics_lines = metrics_text.count("\n") + 1
    footer_h = (10 + n_legend_lines * 20 + 16 + n_cap_lines * PL.LINE_H + 16 + n_q_lines * PL.LINE_H + 16 +
                n_metrics_lines * PL.LINE_H + 20)
    MARGIN_TOP, MARGIN_SIDE = 200, 20
    ZOOM_ROW_H = len(zoom_centers) * (ZOOM_PX * ZOOM_SCALE + 60)
    canvas_w = W * 2 + MARGIN_SIDE * 3 + 260
    canvas_h = H + MARGIN_TOP + ZOOM_ROW_H + footer_h
    canvas = Image.new("RGB", (canvas_w, canvas_h), (250, 250, 248))
    d = ImageDraw.Draw(canvas)
    d.text((MARGIN_SIDE, 8), "ET fjord district -- L2-a1 confirmation (author sketch, R130)", fill=(0, 0, 0), font=PL.FONT_B)

    x, y = MARGIN_SIDE, MARGIN_TOP
    canvas.paste(Image.fromarray(before_img), (x, y))
    d.rectangle([x, y, x + W - 1, y + H - 1], outline=(0, 0, 0), width=1)
    d.text((x + 4, y + 4), "BEFORE: baseline + author's own strokes (true colours) + L2-a1 (thin black)", fill=(255, 255, 0), font=PL.FONT_B)
    x += W + MARGIN_SIDE
    canvas.paste(Image.fromarray(after_img), (x, y))
    d.rectangle([x, y, x + W - 1, y + H - 1], outline=(0, 0, 0), width=1)
    d.text((x + 4, y + 4), "AFTER: carve preview + composition carve depth", fill=(255, 255, 0), font=PL.FONT_B)
    x += W + MARGIN_SIDE

    measure = json.loads((HERE / "measure_report.json").read_text(encoding="utf-8"))
    norway_im = NP.make_norway_panel(step_km, measure)
    nim = norway_im.resize((240, int(240 * norway_im.height / norway_im.width)))
    canvas.paste(nim, (x, y))
    d.rectangle([x, y, x + nim.width - 1, y + nim.height - 1], outline=(0, 0, 0), width=1)
    d.text((x + 4, y + 4), "Norway reference", fill=(255, 255, 0), font=PL.FONT_B)

    zy = y + H + 30
    for zi, ctr in enumerate(zoom_centers):
        cy_, cx_ = ctr["y"], ctr["x"]
        half = ZOOM_PX // 2
        y0z = int(np.clip(cy_ - half, 0, max(0, H - ZOOM_PX))); x0z = int(np.clip(cx_ - half, 0, max(0, W - ZOOM_PX)))
        sl = (slice(y0z, y0z + ZOOM_PX), slice(x0z, x0z + ZOOM_PX))
        before_crop = PL.base_hillshade_rgb(z_native[sl], land[sl], step_km / ZOOM_VEXAG)
        after_crop = PL.base_hillshade_rgb(carved[sl], land[sl], step_km / ZOOM_VEXAG)
        depth_crop = np.clip(z_native[sl].astype(np.float64) - carved[sl].astype(np.float64), 0, None)
        depth_crop = np.where(depth_crop > 1.0, depth_crop, 0.0)
        after_crop = PL.depth_tint(after_crop, depth_crop, max_alpha=0.45)
        zb = Image.fromarray(before_crop).resize((ZOOM_PX * ZOOM_SCALE, ZOOM_PX * ZOOM_SCALE), Image.NEAREST)
        za = Image.fromarray(after_crop).resize((ZOOM_PX * ZOOM_SCALE, ZOOM_PX * ZOOM_SCALE), Image.NEAREST)
        zx = MARGIN_SIDE
        d.text((zx, zy - 20), f"ZOOM {zi+1}: densest authored cluster (native cells, {ZOOM_SCALE}x blow-up, "
                               f"{ZOOM_VEXAG:.0f}x vertical exaggeration; box native y={y0z+geom.win['y0']},"
                               f"x={x0z+geom.win['x0']}, {ctr.get('size_px')} px, max depth {ctr.get('max_depth_m')} m):",
               fill=(0, 0, 0), font=PL.FONT)
        canvas.paste(zb, (zx, zy)); d.rectangle([zx, zy, zx + zb.width - 1, zy + zb.height - 1], outline=(0, 0, 0), width=1)
        d.text((zx + 4, zy + 4), "BEFORE (native-only reference)", fill=(255, 255, 0), font=PL.FONT_B)
        zx2 = zx + zb.width + MARGIN_SIDE
        canvas.paste(za, (zx2, zy)); d.rectangle([zx2, zy, zx2 + za.width - 1, zy + za.height - 1], outline=(0, 0, 0), width=1)
        d.text((zx2 + 4, zy + 4), "AFTER (carved)", fill=(255, 255, 0), font=PL.FONT_B)
        dy_mean_z, dx_mean_z = geom.mean_steps()
        bar_px_z = 10.0 / dx_mean_z * ZOOM_SCALE
        sbx, sby = zx2 + 10, zy + za.height - 22
        d.line([(sbx, sby), (sbx + bar_px_z, sby)], fill=(0, 0, 0), width=3)
        d.text((sbx, sby + 4), "10 km", fill=(0, 0, 0), font=PL.FONT)
        zy = zy + zb.height + 50

    loc = PL.locator_inset(C.SLUG, geom.win)
    canvas.paste(loc, (canvas_w - loc.width - 10, 8))

    legend_y = zy + 10 if zoom_centers else (y + H + 10)
    PL.draw_legend(d, MARGIN_SIDE, legend_y, [
        ((227, 24, 45), "author's red stroke (main fjord, as drawn)", "line"),
        ((243, 99, 35), "author's orange stroke (branch, as drawn)", "line"),
        ((20, 20, 20), "L2-a1 elaborated centreline (thin black)", "line"),
        (PL.COL_TRUNK, "(unused here)", "line"),
        (PL.COL_DEPTH_TINT, "composition carve depth (vs native-only, >1m, sat. 400m)", "fill"),
    ])
    cap_y = legend_y + n_legend_lines * 20 + 16
    d.multiline_text((MARGIN_SIDE, cap_y), cap_wrapped, fill=(0, 0, 0), font=PL.FONT, spacing=PL.LINE_H - 11)
    q_y = cap_y + n_cap_lines * PL.LINE_H + 16
    d.multiline_text((MARGIN_SIDE, q_y), q_wrapped, fill=(150, 0, 0), font=PL.FONT_B, spacing=PL.LINE_H - 11)
    m_y = q_y + n_q_lines * PL.LINE_H + 16
    d.multiline_text((MARGIN_SIDE, m_y), metrics_text, fill=(0, 0, 80), font=PL.FONT, spacing=PL.LINE_H - 11)
    canvas.save(out_path)


if __name__ == "__main__":
    main()
