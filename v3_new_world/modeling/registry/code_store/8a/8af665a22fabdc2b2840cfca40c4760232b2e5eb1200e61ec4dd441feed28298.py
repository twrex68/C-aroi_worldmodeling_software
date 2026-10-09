"""Agent K: the R107-2 (ADQ-140) BEFORE / AFTER plates at native 1 km, one per completed island, from an outline
producer run (l3_world_island_outline_v1 on the group frame). Panels: (1) the world art at its own 8-km pixel with the
straight clipped edge and the +-30% envelope; (2) BEFORE: the art outline sampled at 1 km; (3) the completed outline
(pre-feather) with the art outline and the envelope over it; (4) AFTER: the Stage G feathered outline (R86-1 2x).
    python k31_completion_plates.py <outline run dir> <frame.json> <out dir> <suffix>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
ART = PROJECT / "Review/Cearoi reference images/Cëaroi New World Map flat no grid.png"
RUN, FRAME, OUT, SUF = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
OUT.mkdir(parents=True, exist_ok=True)
F = {s: ImageFont.truetype("C:/Windows/Fonts/arial.ttf", s) for s in (12, 13, 14, 16)}
FB = {s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s) for s in (14, 16, 18)}
LM = 84.375; ADLAT = 168.75 / 3848; ADLON = 360 / 8192; KMD = 183.4703
rep = json.loads((RUN / "report.json").read_text(encoding="utf-8"))
rec = json.loads(FRAME.read_text(encoding="utf-8"))
z = np.load(RUN / "outline.npz")
art_1km, pre, post = z["island_art_1km"], z["island_pre"], z["island_post"]
H, W = pre.shape
lat_r = rec["lat_n"] - (np.arange(H) + 0.5) * rec["dlat_deg"]
lon_c = rec["lon_w"] + (np.arange(W) + 0.5) * rec["dlon_deg"]
art = Image.open(ART).convert("RGB")
IDS = {"W-ISL-02": 2, "W-ISL-06": 6}


def rc(lat, lon):
    return (rec["lat_n"] - lat) / rec["dlat_deg"] - 0.5, (lon - rec["lon_w"]) / rec["dlon_deg"] - 0.5


for wid, iid in IDS.items():
    cr = rep["completions"][wid]
    e, pr = cr["edge"], cr["profile"]
    L = e["L_km"]; cap = 0.30 * L
    m_all = (art_1km == iid) | (pre == iid) | (post == iid)
    ys, xs = np.nonzero(m_all)
    pad = 60
    r0, r1 = max(0, ys.min() - pad), min(H, ys.max() + pad + 1)
    c0, c1 = max(0, xs.min() - pad), min(W, xs.max() + pad + 1)
    k = 1 if max(r1 - r0, c1 - c0) > 700 else (2 if max(r1 - r0, c1 - c0) < 420 else 1)

    def envelope_pts():
        """the straight segment and the +-30% envelope as (row, col) polylines in the frame"""
        segs = []
        s = np.linspace(0, L, 200)
        for off in (0.0, cap, -cap):
            if e["edge"] == "south":
                la = e["lat_e"] - off / KMD + 0 * s
                lo = e["lon_a"] + s / (KMD * np.cos(np.radians(e["lat_e"])))
            else:
                la = e["lat_top"] - s / KMD
                lo = e["lon_e"] + off / (KMD * np.cos(np.radians(la)))
            rr, cc = rc(la, lo)
            segs.append((off, list(zip(rr, cc))))
        return segs

    def panel(mask, title, overlay_art=False, env=False, colour=(152, 198, 124)):
        sub = mask[r0:r1, c0:c1]
        rgb = np.full(sub.shape + (3,), (205, 226, 240), np.uint8)
        rgb[sub] = colour
        other = (pre[r0:r1, c0:c1] > 0) & (pre[r0:r1, c0:c1] != iid) & ~sub
        rgb[other] = (205, 205, 205)
        im = Image.fromarray(rgb).resize(((c1 - c0) * k, (r1 - r0) * k), Image.NEAREST)
        d = ImageDraw.Draw(im)
        if overlay_art:
            a = art_1km[r0:r1, c0:c1] == iid
            ed = a & ~ndimage.binary_erosion(a)
            yy, xx = np.nonzero(ed)
            for y, x in zip(yy[::1], xx[::1]):
                d.point((x * k, y * k), fill=(0, 0, 0))
        if env:
            for off, pts in envelope_pts():
                pts = [((c - c0) * k, (r - r0) * k) for r, c in pts]
                col = (220, 0, 200) if off == 0 else (120, 0, 160)
                for i in range(0, len(pts) - 1, 1 if off == 0 else 2):
                    d.line([pts[i], pts[i + 1]], fill=col, width=2)
        d.rectangle([0, 0, im.size[0], 18], fill=(255, 255, 250))
        d.text((4, 2), title, font=F[13], fill=(0, 0, 0))
        # scale bar 100 km
        d.line([(10, im.size[1] - 12), (10 + 100 * k, im.size[1] - 12)], fill=(0, 0, 0), width=3)
        d.text((12, im.size[1] - 30), "100 km", font=F[12], fill=(0, 0, 0))
        return im

    # the art at 8 km, with the straight edge
    la_n, la_s = lat_r[r0], lat_r[r1 - 1]; lo_w, lo_e = lon_c[c0], lon_c[c1 - 1]
    ay0, ay1 = int((LM - la_n) / ADLAT), int((LM - la_s) / ADLAT) + 1
    ax0, ax1 = int(lo_w / ADLON), int(lo_e / ADLON) + 1
    ac = art.crop((ax0, ay0, ax1, ay1)).resize(((c1 - c0) * k, (r1 - r0) * k), Image.NEAREST)
    da = ImageDraw.Draw(ac)
    for off, pts in envelope_pts():
        pts = [((c - c0) * k, (r - r0) * k) for r, c in pts]
        col = (220, 0, 200) if off == 0 else (120, 0, 160)
        for i in range(0, len(pts) - 1, 1 if off == 0 else 2):
            da.line([pts[i], pts[i + 1]], fill=col, width=2)
    da.rectangle([0, 0, ac.size[0], 18], fill=(255, 255, 250))
    da.text((4, 2), "(1) the world art at its own 8-km pixel; magenta = the straight inset edge, purple = +-30%", font=F[13],
            fill=(0, 0, 0))
    p2 = panel(art_1km == iid, "(2) BEFORE: the art outline at 1 km (landness >= 0.5)")
    p3 = panel(pre == iid, "(3) completed (pre-feather); black = the art outline; purple = +-30% envelope", True, True,
               colour=(150, 190, 120))
    p4 = panel(post == iid, "(4) AFTER: + the Stage G feather (R86-1 2x); black = the art outline", True, False,
               colour=(130, 180, 110))
    tiles = [ac, p2, p3, p4]
    tw, th = tiles[0].size
    gap = 10
    head = 92
    foot = 150
    plate = Image.new("RGB", (max(2 * tw + 3 * gap, 1700), 2 * th + 3 * gap + head + foot), (248, 246, 240))
    for i, t in enumerate(tiles):
        plate.paste(t, (gap + (i % 2) * (tw + gap), head + gap + (i // 2) * (th + gap)))
    dp = ImageDraw.Draw(plate)
    isl = rep["islands"][wid]
    dp.text((10, 8), f"R107-2 (ADQ-140) — {wid}: the straight inset edge made natural (BEFORE / AFTER, native 1 km) — "
                     f"for the author's confirmation", font=FB[18], fill=(0, 0, 0))
    dp.text((10, 34), f"edge: {e['edge']} at {e.get('lat_e', e.get('lon_e')):.3f}°, length L = {L:.1f} km ({e['art_px']} art px); "
                      f"cap 0.30 L = {cap:.1f} km. Realized: max OUTWARD {pr['d_max_out_km']:.1f} km "
                      f"({100 * pr['d_max_out_share']:.1f}% of L), max INWARD {abs(max(pr['d_max_in_km'], 0.0)):.1f} km "
                      f"({abs(100 * max(pr['d_max_in_share'], 0.0)):.1f}%)", font=F[14], fill=(0, 0, 0))
    dp.text((10, 54), f"profile: rounded closure b(1-(2u-1)^2)^{pr.get('closure_p', 0.6)}, b = {pr['bulge_km']:.1f} km; lobes "
                      f"(centre, km) {[(l_['centre'], l_['amp_km']) for l_ in pr['lobes']]}; fractal RMS {pr['fractal_rms_km']:.1f} km, "
                      f"octaves {pr['fractal_lams_km']} km (to the Stage G floor); soft cap 0.30 L; corners rounded "
                      f"({cr['corner_cells_changed']} cells)", font=F[13], fill=(30, 30, 30))
    dp.text((10, 72), f"seeds: cearoi_seeds_v1 {pr['seeds']}", font=F[12], fill=(60, 60, 60))
    y = head + 2 * th + 3 * gap + 6
    lines = [f"area: art at 1 km {isl['area_km2_art_1km']:,.0f} km2 -> completed {isl['area_km2_completed_pre_feather']:,.0f} km2 "
             f"({cr['area_change_km2']:+,.0f} km2, {cr['area_change_pct']:+.2f}%) -> feathered {isl['area_km2_feathered']:,.0f} km2 "
             f"({isl['area_sqmi_feathered']:,.0f} sq mi)",
             f"coast: {isl['coast_km_art_1km']:,.0f} -> {isl['coast_km_completed_pre_feather']:,.0f} -> {isl['coast_km_feathered']:,.0f} km "
             f"(Crofton, 1 km)"]
    if wid == "W-ISL-06":
        lines.append(f"inside the LP refit frame's footprint (east of {cr['lp_frame_west_lon']:.3f}°E, where the LP sheet draws "
                     f"blank ocean): {cr['land_in_lp_frame_footprint_km2_art']:,.0f} km2 already on the art -> "
                     f"{cr['land_in_lp_frame_footprint_km2_completed']:,.0f} km2 completed; land beyond the art clip "
                     f"{cr['land_beyond_art_clip_km2']:,.0f} km2. R5-4 / R107-2: the world island takes its own body at the stitch.")
    else:
        lines.append(f"south of the AU refit frame's north edge (10.70°S, the AU sheet draws ocean there): "
                     f"{cr['land_south_of_au_frame_edge_km2_completed']:,.0f} km2 completed; land beyond the art clip "
                     f"{cr['land_beyond_art_clip_km2']:,.0f} km2. R5-4 / R107-2: the world island takes its own body.")
    lines.append("Reading of '30%' (the integrator's, R107-2 impl): a departure bound of 0.30 x the segment length, inward and "
                 "outward, tapering to zero where the drawn coast resumes. Shown for the author's confirmation.")
    for ln in lines:
        dp.text((10, y), ln, font=F[13], fill=(0, 0, 0)); y += 20
    p = OUT / f"stageH_{wid}_completion_{SUF}.png"
    plate.save(p)
    print(p, plate.size)
