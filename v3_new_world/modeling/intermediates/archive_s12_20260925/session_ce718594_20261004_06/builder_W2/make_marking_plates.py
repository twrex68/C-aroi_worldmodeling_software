"""S13 R133 -- fresh marking plates for every fjord district, for the author to draw fjords on at higher detail.
ONE large clean paint panel per plate: muted hillshade + gentle hypsometric tint, pale-blue water, dashed district
boundary, a labelled 100-km grid, a scale bar, lat/lon frame ticks, a locator inset, a Norway reference inset at
matching scale, a baseline-provenance line, and the drawing convention printed on the plate. NO saturated red/
orange/green anywhere in the panel so the author's strokes extract cleanly later.

Revision 2 (same-session fixes after the coordinator's spot-check, folded together):
  (a) LP region 1 re-split from 4 to 5 segments, all at 2x upsample (the 4-way split put LP-F2/F3 over the
      MAX_LONG_SIDE_PX cap and silently dropped them to 1x, under the ~1 px/km target on the sheet the author
      will draw the most on). The LP-3 extension plate is renamed F5 -> F6 so ids stay unambiguous.
  (b) Spelling: "Ela Taraem" -> "Ela Tarem" (e-diaeresis) in the ET titles -- the only canon-name mismatch found
      checking every title against Ela Tarem / Kethara / Kal Torith / Arisca-Ulthwain / Lishan-Palantine.
  (c) LAYOUT RULE: no furniture may overlap the paint panel. Two root causes fixed:
        - the scale bar and every km-grid/graticule LABEL (not the grid LINES, which stay on the panel as drawing
          guides) were being drawn directly onto the panel's own draw context, landing wherever a gridline
          happened to cross the panel edge -- on small/odd-aspect plates (AU-F3) that put several labels and the
          scale bar in the same corner, overlapping each other and the boundary dash.
        - the Norway inset was sized by a FIXED WIDTH (220 px) with floating height (the same bug the locator
          inset had, already fixed there by capping height); on a portrait-aspect Norway crop this could overflow
          past the top margin and onto the panel.
      Fix: the panel now carries grid/graticule LINES and the boundary dashes only -- zero text, zero scale bar.
      All labels moved into dedicated margin lanes outside the panel rectangle (left lane for row/lat labels with
      short frame ticks at the panel edge, bottom lanes for column/lon labels, its own lane for the scale bar);
      both insets capped to a fixed height and stacked vertically in an enlarged top margin, so neither can grow
      into the panel regardless of source aspect ratio.
  (d) Label collisions + clipping: fixed by (c)'s lane separation, plus wrapping the provenance and convention
      captions to the actual canvas pixel width (measured via textlength, not a fixed character count) so long
      lines are never clipped at the right edge.
  Because (c) changes the shared rendering function, every plate is re-rendered this round (not just the ones
  visibly broken in the spot-check) -- see the delivery report for why that is the safer choice than running two
  layout code paths side by side.

Read-only against rf1 (never written to). Output: this workspace's fjord_marking/ only (not staged to Review/).
All segmentation/padding/palette/margin choices are [PROPOSED] -- R133 rules the district list and the drawing
convention, not a specific pixel layout.
"""
import json
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import ws_common as C
import norway_panel as NP

RF = C.MOD / "intermediates" / "rf1"
OUT = C.WS / "fjord_marking"
OUT.mkdir(exist_ok=True)

# Each sheet's own partition generation, read from that sheet's rf1/fjord_regions_*/fjord_regions.json 'partition'
# field (read-only). cls==2 (lake) and cls==3 (channel) are confirmed by direct cross-check against each sheet's
# own partition.json 'class_px' counts -- consistent across both the v17d and v17e partition producer versions.
SHEET_PARTITION_GEN = {
    "ela_tarem": "partition_20260925_v17e_ela_tarem",
    "lp": "partition_20260924_v17d_lp",
    "kethara": "partition_20260924_v17d_kethara",
    "kal_torith": "partition_20260924_v17d_kal_torith",
    "arisca_ulthwain": "partition_20260924_v17d_arisca_ulthwain",
}
WATER_CLASSES = (2, 3)  # lake, channel

PAD_KM = 30.0            # [PROPOSED] context padding around each authored bbox
GRID_KM = 100.0          # [PROPOSED] labelled km-grid spacing
LAT_STEP = 2.0           # [PROPOSED] graticule spacing (deg); widened per-sheet below if the window is large
LON_STEP = 4.0
MAX_LONG_SIDE_PX = 4800

# [PROPOSED] margin layout -- all furniture lives here, never on the panel itself
MARGIN_TOP = 480         # title + stacked Norway inset + stacked locator inset, each height-capped
MARGIN_LEFT = 170        # two label lanes (km-row, lat-row) + frame ticks, left of the panel
MARGIN_RIGHT = 60
INSET_MAX_H = 170        # both insets capped to this height (fixes the Norway-inset overflow bug)
TICK_LEN = 8
TEXT_PAD = 20            # side padding for wrapped caption text blocks

FONT = FONT_B = None
try:
    FONT = ImageFont.truetype("arial.ttf", 16)
    FONT_B = ImageFont.truetype("arialbd.ttf", 20)
except Exception:
    FONT = ImageFont.load_default(); FONT_B = FONT

COL_SEA = (188, 203, 214)
COL_LOW = (198, 193, 168)
COL_MID = (173, 158, 129)
COL_HIGH = (227, 224, 217)
COL_BOUNDARY = (70, 70, 70)
COL_GRID = (120, 120, 120)

_MEASURE_DRAW = ImageDraw.Draw(Image.new("RGB", (4, 4)))


def hypsometric_rgb(z, land, hs, water_overlay=None):
    """Muted hillshade + a 3-stop elevation tint (no reds/oranges/greens: khaki -> brown-tan -> light grey).

    water_overlay (optional bool array, same shape as z): authored water (partition classes 2=lake, 3=channel)
    that sits above sea level and so isn't caught by land=z>0 -- painted the same flat COL_SEA as the ocean, hard
    mask, no blending, exactly like the existing land/sea edge. None (the default) reproduces the old behaviour
    byte-for-byte, which is what happens automatically on any window with zero authored-water pixels in it."""
    bands = [0.0, 300.0, 1200.0, 3200.0]
    cols = [np.array(COL_LOW, float), np.array(COL_LOW, float), np.array(COL_MID, float), np.array(COL_HIGH, float)]
    zc = np.clip(z, bands[0], bands[-1])
    rgb = np.zeros(z.shape + (3,), float)
    for i in range(len(bands) - 1):
        lo, hi = bands[i], bands[i + 1]
        t = np.clip((zc - lo) / max(hi - lo, 1e-6), 0, 1)
        seg = cols[i] * (1 - t[..., None]) + cols[i + 1] * t[..., None]
        mask = (zc >= lo) & (zc <= hi)
        rgb[mask] = seg[mask]
    shade = 0.45 + 0.55 * hs
    out = rgb * shade[..., None]
    show_sea = ~land
    if water_overlay is not None:
        show_sea = show_sea | water_overlay
    out = np.where(show_sea[..., None], np.array(COL_SEA, float), out)
    return np.clip(out, 0, 255).astype(np.uint8)


def load_window(slug, baseline_path, y0, x0, h, w):
    z = np.load(baseline_path, mmap_mode="r")[y0:y0 + h, x0:x0 + w].astype(np.float32)
    return np.array(z)


def upsample(arr, factor, is_bool=False):
    """Integer factors take the exact original code path (np.kron / plain resize) -- byte-identical to before
    this function was touched. A fractional factor (e.g. 1.5, added for KE-F1 which can't hold 2x under the long-
    side cap but needs more than 1x) falls back to a PIL resize sized by round(dim*factor), matching the rounding
    make_plate() uses for the colour panel so the two stay pixel-for-pixel the same size."""
    if factor == 1:
        return arr
    h, w = arr.shape
    new_w, new_h = int(round(w * factor)), int(round(h * factor))
    if is_bool:
        if float(factor).is_integer():
            return np.kron(arr, np.ones((int(factor), int(factor)), arr.dtype))
        im = Image.fromarray((arr.astype(np.uint8) * 255))
        im2 = im.resize((new_w, new_h), Image.NEAREST)  # NEAREST keeps it a hard 0/1 mask, no blended edge
        return (np.array(im2) > 127).astype(arr.dtype)
    im = Image.fromarray(arr.astype(np.float32))
    return np.array(im.resize((new_w, new_h), Image.BILINEAR))


def step_at(slug, y_global_center):
    import sys
    sys.path.insert(0, str(C.SCRIPTS))
    import cearoi_s12_sheet_geom_v3 as G3
    g = G3.sheet_geom(slug)
    dy, dx = g.mean_step_km()
    return g, dy, dx


def _inverse(g, lats, lons):
    try:
        y, x = g.inverse(lats, lons)
        return y, x
    except Exception:
        return None


def draw_graticule_lines(draw, g, y0, x0, h, w, factor, lat_step, lon_step):
    """Draws graticule LINES on the panel only. Returns (lat_labels, lon_labels) for the margin lanes:
    lat_labels = [(y_local_px, text)], lon_labels = [(x_local_px, text)] -- positioned at the line's crossing
    nearest the panel's left edge (lat) / bottom edge (lon) so the margin label lines up with where it's cut."""
    lat_labels, lon_labels = [], []
    lat0, lon0 = g.latlon(np.array([float(y0)]), np.array([float(x0)]))
    lat1, lon1 = g.latlon(np.array([float(y0 + h)]), np.array([float(x0 + w)]))
    lat_top, lat_bot = sorted([float(lat0[0]), float(lat1[0])])
    lon_lo, lon_hi = sorted([float(lon0[0]) % 360, float(lon1[0]) % 360])
    lat_vals = np.arange(np.ceil(lat_top / lat_step) * lat_step, lat_bot, lat_step)
    lon_vals = np.arange(np.ceil(lon_lo / lon_step) * lon_step, lon_hi, lon_step)
    for lat_v in lat_vals:
        lons = np.linspace(lon_lo - 2, lon_hi + 2, 400)
        lats = np.full_like(lons, lat_v)
        yx = _inverse(g, lats, lons)
        if yx is None:
            continue
        yy, xx = yx
        yl = (yy - y0) * factor; xl = (xx - x0) * factor
        pts = [(float(xv), float(yv)) for xv, yv in zip(xl, yl) if 0 <= xv <= w * factor and 0 <= yv <= h * factor]
        if len(pts) > 1:
            draw.line(pts, fill=COL_GRID, width=1)
            i_left = min(range(len(pts)), key=lambda i: pts[i][0])
            lat_labels.append((pts[i_left][1], f"{abs(lat_v):.0f}{'S' if lat_v < 0 else 'N'}"))
    for lon_v in lon_vals:
        lats = np.linspace(lat_top - 2, lat_bot + 2, 400)
        lons = np.full_like(lats, lon_v)
        yx = _inverse(g, lats, lons)
        if yx is None:
            continue
        yy, xx = yx
        yl = (yy - y0) * factor; xl = (xx - x0) * factor
        pts = [(float(xv), float(yv)) for xv, yv in zip(xl, yl) if 0 <= xv <= w * factor and 0 <= yv <= h * factor]
        if len(pts) > 1:
            draw.line(pts, fill=COL_GRID, width=1)
            i_bot = max(range(len(pts)), key=lambda i: pts[i][1])
            lon_labels.append((pts[i_bot][0], f"{lon_v:.0f}E"))
    return lat_labels, lon_labels


def draw_km_grid_lines(draw, dy, dx, h, w, factor, grid_km=GRID_KM):
    """Draws the km grid LINES on the panel only. Returns (row_labels, col_labels) for the margin lanes."""
    row_labels, col_labels = [], []
    ny = int(h * dy / grid_km) + 1
    nx = int(w * dx / grid_km) + 1
    for i in range(1, ny + 1):
        y_km = i * grid_km
        y_px = (y_km / dy) * factor
        if y_px >= h * factor:
            break
        draw.line([(0, y_px), (w * factor, y_px)], fill=(150, 150, 150), width=1)
        row_labels.append((y_px, f"{y_km:.0f} km"))
    for j in range(1, nx + 1):
        x_km = j * grid_km
        x_px = (x_km / dx) * factor
        if x_px >= w * factor:
            break
        draw.line([(x_px, 0), (x_px, h * factor)], fill=(150, 150, 150), width=1)
        col_labels.append((x_px, f"{x_km:.0f} km"))
    return row_labels, col_labels


def build_locator(land_full, y0, x0, h, w, max_h=INSET_MAX_H):
    H, W = land_full.shape
    f = max(1, int(round(max(H, W) / 700)))
    Hd, Wd = H // f, W // f
    small = land_full[:Hd * f, :Wd * f].reshape(Hd, f, Wd, f).any(axis=(1, 3))
    img = np.where(small[..., None], np.array(COL_LOW), np.array(COL_SEA)).astype(np.uint8)
    out_w = max(60, int(round(max_h * Wd / Hd)))
    im = Image.fromarray(img).resize((out_w, max_h), Image.NEAREST)
    d = ImageDraw.Draw(im)
    sx, sy = out_w / Wd, max_h / Hd
    d.rectangle([x0 / f * sx, y0 / f * sy, (x0 + w) / f * sx, (y0 + h) / f * sy], outline=(200, 30, 30), width=2)
    d.rectangle([0, 0, im.width - 1, im.height - 1], outline=(0, 0, 0), width=1)
    return im


def build_norway_inset(norway_step, measure, max_h=INSET_MAX_H):
    """Height-capped like build_locator -- fixes the fixed-WIDTH/floating-height bug that let a portrait-aspect
    Norway crop overflow the top margin and land on the panel (the AU-F3 report)."""
    nim = NP.make_norway_panel(norway_step, measure)
    out_w = max(60, int(round(max_h * nim.width / nim.height)))
    return nim.resize((out_w, max_h), Image.BILINEAR)


def _wrap_px(text, font, max_width_px):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if cur and _MEASURE_DRAW.textlength(trial, font=font) > max_width_px:
            lines.append(cur)
            cur = wd
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def _right_text(draw, x_right, y_center, text, font, fill):
    tw = draw.textlength(text, font=font)
    x = max(2, x_right - tw)
    draw.text((x, y_center - 8), text, fill=fill, font=font)


def _center_text(draw, x_center, y_top, text, font, fill, canvas_w):
    tw = draw.textlength(text, font=font)
    x = max(2, min(canvas_w - tw - 2, x_center - tw / 2))
    draw.text((x, y_top), text, fill=fill, font=font)


CONVENTION_TEXT = ("Draw main fjords in RED, branches in ORANGE (sub-branches also orange). Lines are rough "
                    "guides; the system adds organic bends and minor detail (R131).")


def make_plate(cfg):
    slug = cfg["slug"]; y0, x0, h, w = cfg["y0"], cfg["x0"], cfg["h"], cfg["w"]
    factor = cfg["upsample"]
    baseline_path = RF / cfg["baseline_gen"] / f"{slug}_elev_integrity.npy"
    region_npz = np.load(RF / cfg["region_gen"] / f"{slug}_fjord_regions.npz", mmap_mode="r")
    z = load_window(slug, baseline_path, y0, x0, h, w)
    region_win = np.array(region_npz["region"][y0:y0 + h, x0:x0 + w])
    land = z > 0.0

    partition_gen = SHEET_PARTITION_GEN[slug]
    cls_npz = np.load(RF / partition_gen / f"{slug}_partition.npz", mmap_mode="r")
    cls_win = np.array(cls_npz["cls"][y0:y0 + h, x0:x0 + w])
    water_overlay = np.isin(cls_win, WATER_CLASSES)
    cfg["partition_gen"] = partition_gen  # side-channel back to the caller for the registry/report
    cfg["lake_channel_px"] = int(water_overlay.sum())

    g, dy, dx = step_at(slug, y0 + h // 2)
    hs = C.hillshade(z, 0.5 * (dy + dx))
    base_img = hypsometric_rgb(z, land, hs, water_overlay=water_overlay)
    if factor > 1:
        # int(round(...)) is a no-op for every existing integer factor (w*factor/h*factor are already exact
        # integers then) -- it only changes anything for a fractional factor like KE-F1's 1.5x.
        im0 = Image.fromarray(base_img).resize((int(round(w * factor)), int(round(h * factor))), Image.BILINEAR)
    else:
        im0 = Image.fromarray(base_img)
    region_up = upsample(region_win.astype(np.uint8), factor, is_bool=True) if factor > 1 else region_win
    boundary = (region_up > 0) & ~ndimage.binary_erosion(region_up > 0, iterations=1)

    # ---- the panel: terrain + grid/graticule LINES + boundary dashes ONLY. No text, no scale bar. ----------
    panel = im0.copy()
    d = ImageDraw.Draw(panel)
    bys, bxs = np.nonzero(boundary)
    for i in range(0, len(bys), 4):
        bx, by = int(bxs[i]), int(bys[i])
        d.rectangle([bx - 1, by - 1, bx + 1, by + 1], fill=COL_BOUNDARY)
    lat_step = LAT_STEP if h * dy < 2500 else 4.0
    lon_step = LON_STEP if w * dx < 3500 else 8.0
    row_labels, col_labels = draw_km_grid_lines(d, dy, dx, h, w, factor)
    lat_labels, lon_labels = draw_graticule_lines(d, g, y0, x0, h, w, factor, lat_step, lon_step)

    canvas_w = panel.width + MARGIN_LEFT + MARGIN_RIGHT

    # ---- dynamic caption sizing (measured against the real canvas width -- fixes right-edge clipping) --------
    prov = (f"Baseline: rf1/{cfg['baseline_gen']}/{slug}_elev_integrity.npy (sha256 {cfg['baseline_sha'][:12]}...); "
            f"fjord region: rf1/{cfg['region_gen']} region {cfg['region_id']}; native bbox y{y0}-{y0 + h}, "
            f"x{x0}-{x0 + w}; {factor}x upsample ({dy / factor:.3f}/{dx / factor:.3f} km/px panel).")
    avail_w = canvas_w - 2 * TEXT_PAD
    prov_lines = _wrap_px(prov, FONT, avail_w)
    conv_lines = _wrap_px(CONVENTION_TEXT, FONT_B, avail_w)

    BOT_TO_COLROW = 20
    BOT_TO_LONROW = 48
    BOT_TO_SCALE = 78
    SCALE_LINE_H = 24
    scale_block_h = SCALE_LINE_H * 3
    bot_to_prov = BOT_TO_SCALE + scale_block_h + 18
    prov_block_h = len(prov_lines) * 20
    conv_block_h = len(conv_lines) * 22
    MARGIN_BOT = bot_to_prov + prov_block_h + 12 + conv_block_h + 20

    canvas_h = MARGIN_TOP + panel.height + MARGIN_BOT
    canvas = Image.new("RGB", (canvas_w, canvas_h), (250, 250, 248))
    cd = ImageDraw.Draw(canvas)

    PANEL_X, PANEL_Y = MARGIN_LEFT, MARGIN_TOP
    panel_bottom = PANEL_Y + panel.height
    panel_right = PANEL_X + panel.width

    # ---- top margin: title, then Norway inset, then locator inset, stacked -- never over the panel ------------
    cd.text((TEXT_PAD, 15), cfg["title"], fill=(0, 0, 0), font=FONT_B)
    norway_step = 0.5 * (dy + dx) / factor
    nim2 = build_norway_inset(norway_step, cfg["measure"])
    cap1_y = 55
    cd.text((TEXT_PAD, cap1_y), f"Norway reference (~{norway_step:.2f} km/px, matched to panel)", fill=(0, 0, 0), font=FONT)
    norway_y = cap1_y + 22
    canvas.paste(nim2, (TEXT_PAD, norway_y))
    loc = build_locator(land_full=cfg["land_full"], y0=y0, x0=x0, h=h, w=w)
    cap2_y = norway_y + INSET_MAX_H + 12
    cd.text((TEXT_PAD, cap2_y), f"{slug} sheet locator", fill=(0, 0, 0), font=FONT)
    loc_y = cap2_y + 22
    canvas.paste(loc, (TEXT_PAD, loc_y))

    # ---- the panel itself, with its border ---------------------------------------------------------------------
    canvas.paste(panel, (PANEL_X, PANEL_Y))
    cd.rectangle([PANEL_X, PANEL_Y, panel_right - 1, panel_bottom - 1], outline=(0, 0, 0), width=2)

    # ---- left margin lanes: km-row labels (inner lane) and lat labels (outer lane), with frame ticks -----------
    KM_ROW_X_RIGHT = PANEL_X - 14
    LAT_ROW_X_RIGHT = PANEL_X - 95
    for y_local, text in row_labels:
        yc = PANEL_Y + y_local
        cd.line([(PANEL_X - TICK_LEN, yc), (PANEL_X, yc)], fill=COL_GRID, width=1)
        _right_text(cd, KM_ROW_X_RIGHT, yc, text, FONT, (60, 60, 60))
    for y_local, text in lat_labels:
        yc = PANEL_Y + y_local
        cd.line([(PANEL_X - TICK_LEN, yc), (PANEL_X, yc)], fill=(40, 40, 40), width=1)
        _right_text(cd, LAT_ROW_X_RIGHT, yc, text, FONT, (40, 40, 40))

    # ---- bottom margin lanes: km-col labels, lon labels, scale bar, captions -- each its own row ----------------
    for x_local, text in col_labels:
        xc = PANEL_X + x_local
        cd.line([(xc, panel_bottom), (xc, panel_bottom + TICK_LEN)], fill=COL_GRID, width=1)
        _center_text(cd, xc, panel_bottom + BOT_TO_COLROW, text, FONT, (60, 60, 60), canvas_w)
    for x_local, text in lon_labels:
        xc = PANEL_X + x_local
        cd.line([(xc, panel_bottom), (xc, panel_bottom + TICK_LEN)], fill=(40, 40, 40), width=1)
        _center_text(cd, xc, panel_bottom + BOT_TO_LONROW, text, FONT, (40, 40, 40), canvas_w)

    sb_x0 = PANEL_X
    for i, bkm in enumerate((50, 100, 250)):
        bar_px = bkm / dx
        yy = panel_bottom + BOT_TO_SCALE + i * SCALE_LINE_H
        cd.line([(sb_x0, yy), (sb_x0 + bar_px, yy)], fill=(20, 20, 20), width=4)
        cd.text((sb_x0 + bar_px + 8, yy - 7), f"{bkm} km", fill=(0, 0, 0), font=FONT)

    prov_y = panel_bottom + bot_to_prov
    cd.multiline_text((TEXT_PAD, prov_y), "\n".join(prov_lines), fill=(0, 0, 0), font=FONT, spacing=4)
    conv_y = prov_y + prov_block_h + 12
    cd.multiline_text((TEXT_PAD, conv_y), "\n".join(conv_lines), fill=(140, 0, 0), font=FONT_B, spacing=4)

    return canvas


def main():
    measure = json.loads((C.WS / "measure_report.json").read_text(encoding="utf-8"))
    registry = []

    # ---- segment table (computed from R133's bboxes; see the report for the split arithmetic) --------------
    segs = []
    # ET: split rows (long axis), 2 segments, 5% overlap
    et_y0, et_h = 6556, 1297; et_x0, et_w = 2365, 1968
    ov = round(et_h * 0.05)
    mid = et_y0 + et_h // 2
    segs.append(dict(id="ET-F1", slug="ela_tarem", region_gen="fjord_regions_20261003_m1_ela_tarem", region_id=1,
                      baseline_gen="drainage_integrity_20261001_c2_ela_tarem",
                      y0=et_y0, x0=et_x0, h=(mid + ov) - et_y0, w=et_w, upsample=2,
                      title="Ela Tarëm fjord district -- segment F1 of 2 (north)"))
    segs.append(dict(id="ET-F2", slug="ela_tarem", region_gen="fjord_regions_20261003_m1_ela_tarem", region_id=1,
                      baseline_gen="drainage_integrity_20261001_c2_ela_tarem",
                      y0=(mid - ov), x0=et_x0, h=(et_y0 + et_h) - (mid - ov), w=et_w, upsample=2,
                      title="Ela Tarëm fjord district -- segment F2 of 2 (south)"))

    # LP R1: split cols (long axis), 5 segments (revised from 4 -- see module docstring (a)), 5% overlap, all 2x
    lp_y0, lp_h = 96, 1727 - 96
    lp_x0, lp_x1 = 88, 8063
    lp_w_total = lp_x1 - lp_x0
    N_LP = 5
    ov = round(lp_w_total * 0.05 / 2)
    edges = [lp_x0 + round(lp_w_total * k / N_LP) for k in range(N_LP + 1)]
    for i in range(N_LP):
        x0s = max(lp_x0, edges[i] - (ov if i > 0 else 0))
        x1s = min(lp_x1, edges[i + 1] + (ov if i < N_LP - 1 else 0))
        segs.append(dict(id=f"LP-F{i+1}", slug="lp", region_gen="fjord_regions_20260926_v2_lp", region_id=1,
                          baseline_gen="drainage_integrity_20261001_c2_lp",
                          y0=lp_y0, x0=x0s, h=lp_h, w=x1s - x0s, upsample=2,
                          title=f"Lishan-Palantine north-coast fjordland -- segment F{i+1} of {N_LP}"))
    # LP R2 (LP-3 extension): single segment, renamed F5 -> F6 so ids stay unambiguous after the resplit above
    segs.append(dict(id="LP-F6", slug="lp", region_gen="fjord_regions_20260926_v2_lp", region_id=2,
                      baseline_gen="drainage_integrity_20261001_c2_lp",
                      y0=1938, x0=3685, h=2665 - 1938, w=4304 - 3685, upsample=2,
                      title="Lishan-Palantine LP-3 extension -- segment F6 (single)"))

    # Kethara: split cols, 2 segments
    ke_y0, ke_h = 88, 1687 - 88
    ke_x0, ke_x1 = 2568, 6135
    ke_w_total = ke_x1 - ke_x0
    ov = round(ke_w_total * 0.05 / 2)
    mid = ke_x0 + ke_w_total // 2
    segs.append(dict(id="KE-F1", slug="kethara", region_gen="fjord_regions_20260927_v1_kethara", region_id=1,
                      baseline_gen="drainage_integrity_20261001_r2_kethara",
                      y0=ke_y0, x0=ke_x0, h=ke_h, w=(mid + ov) - ke_x0, upsample=2,
                      title="Kethara fjord district -- segment F1 of 2 (west)"))
    segs.append(dict(id="KE-F2", slug="kethara", region_gen="fjord_regions_20260927_v1_kethara", region_id=1,
                      baseline_gen="drainage_integrity_20261001_r2_kethara",
                      y0=ke_y0, x0=(mid - ov), h=ke_h, w=ke_x1 - (mid - ov), upsample=2,
                      title="Kethara fjord district -- segment F2 of 2 (east)"))

    # Kal Torith: single segment, native 1x
    segs.append(dict(id="KT-F1", slug="kal_torith", region_gen="fjord_regions_20260927_v1_kal_torith", region_id=1,
                      baseline_gen="drainage_integrity_20261001_c2_kal_torith",
                      y0=127, x0=383, h=2800 - 127, w=3087 - 383, upsample=1,
                      title="Kal Torith fjord district -- segment F1 (single)"))

    # Arisca-Ulthwain: 3 regions, 1 segment each
    au_regions = [("AU-F1", 1, 3552, 3738, 6304, 6522), ("AU-F2", 2, 4224, 4452, 3520, 3943),
                  ("AU-F3", 3, 4292, 4607, 4490, 5252)]
    for sid, rid, y0_, y1_, x0_, x1_ in au_regions:
        segs.append(dict(id=sid, slug="arisca_ulthwain", region_gen="fjord_regions_20260927_v1_arisca_ulthwain",
                          region_id=rid, baseline_gen="drainage_integrity_20261001_c2_arisca_ulthwain",
                          y0=y0_, x0=x0_, h=y1_ - y0_, w=x1_ - x0_, upsample=2,
                          title=f"Arisca-Ulthwain fjord district -- region {rid} ({sid})"))

    # ---- apply PAD_KM context padding, clipped to each sheet's native frame, and render ----------------------
    import sys
    sys.path.insert(0, str(C.SCRIPTS))
    import cearoi_s12_sheet_geom_v3 as G3

    land_full_cache = {}
    sha_cache = {}
    for seg in segs:
        slug = seg["slug"]
        g = G3.sheet_geom(slug)
        H, W = g.frame_shape
        dy, dx = g.mean_step_km()
        pad_y = int(round(PAD_KM / dy)); pad_x = int(round(PAD_KM / dx))
        y0 = max(0, seg["y0"] - pad_y); x0 = max(0, seg["x0"] - pad_x)
        y1 = min(H, seg["y0"] + seg["h"] + pad_y); x1 = min(W, seg["x0"] + seg["w"] + pad_x)
        seg["y0"], seg["x0"], seg["h"], seg["w"] = y0, x0, y1 - y0, x1 - x0
        # cap long side after upsample to MAX_LONG_SIDE_PX (reduce upsample if needed rather than crop)
        long_side_native = max(seg["h"], seg["w"])
        if long_side_native * seg["upsample"] > MAX_LONG_SIDE_PX:
            seg["upsample"] = max(1, int(MAX_LONG_SIDE_PX / long_side_native))

        if slug not in land_full_cache:
            baseline_full_path = RF / seg["baseline_gen"] / f"{slug}_elev_integrity.npy"
            land_full_cache[slug] = np.load(baseline_full_path, mmap_mode="r")[::8, ::8] > 0.0
            sha_cache[slug] = C.sha256_file(baseline_full_path)
        seg["land_full"] = land_full_cache[slug]
        seg["baseline_sha"] = sha_cache[slug]
        seg["measure"] = measure

        t0 = time.time()
        canvas = make_plate(seg)
        out_path = OUT / f"PLATE_FJ_{seg['id']}.png"
        canvas.save(out_path)
        dt = time.time() - t0
        sha = C.sha256_file(out_path)
        registry.append(dict(id=seg["id"], file=out_path.name, sha256=sha, sheet=slug, region=seg["region_id"],
                              native_bbox=dict(y0=seg["y0"], x0=seg["x0"], h=seg["h"], w=seg["w"]),
                              upsample=seg["upsample"], px_per_cell=seg["upsample"],
                              baseline_generation=seg["baseline_gen"], image_size=list(canvas.size),
                              elapsed_s=round(dt, 1)))
        print(seg["id"], canvas.size, f"{dt:.1f}s", sha[:12])
        if long_side_native * seg["upsample"] > MAX_LONG_SIDE_PX:
            print("  WARNING: still over MAX_LONG_SIDE_PX at this upsample")

    (OUT / "REGISTRY.json").write_text(json.dumps(registry, indent=1), encoding="utf-8")
    print("DONE", len(segs), "plates")


if __name__ == "__main__":
    main()
