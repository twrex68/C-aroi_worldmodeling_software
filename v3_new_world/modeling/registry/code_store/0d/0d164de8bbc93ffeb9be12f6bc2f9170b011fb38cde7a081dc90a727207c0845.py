"""Agent K: the R109 BEFORE / AFTER plates on the group frame (native 1 km):
  * stageH_W-ISL-01_v_inlet_v3.png -- ADQ-155: Titha's V before (v1 outline: enclosed water) and after (v2: the 3-km inlet
    through the seam, held through the feather), pre- and post-feather, the art landness under it, the reef record;
  * stageH_W-ISL-02_bays_v3.png, stageH_W-ISL-06_bays_v3.png -- ADQ-158: the completed coast before (v1) and after (v2:
    the inward bays), the straight art edge and the 30% envelope, pre-feather and feathered; the area change.
    python k45_r109_plates.py <v1 outline dir> <v2 outline dir> <plates dir> <suffix>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

V1, V2, PL, SUF = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
PL.mkdir(parents=True, exist_ok=True)
F = {s: ImageFont.truetype("C:/Windows/Fonts/arial.ttf", s) for s in (12, 13, 14)}
FB = {s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s) for s in (14, 16, 18)}
a = np.load(V1 / "outline.npz"); b = np.load(V2 / "outline.npz")
ra = json.loads((V1 / "report.json").read_text(encoding="utf-8")); rb = json.loads((V2 / "report.json").read_text(encoding="utf-8"))
fr = rb["frame_record"]
H, W = int(fr["H"]), int(fr["W"])
lat_r = fr["lat_n"] - fr["dlat_deg"] * (np.arange(H) + 0.5)
lon_c = fr["lon_w"] + fr["dlon_deg"] * (np.arange(W) + 0.5)
area_r = 1.0 * np.cos(np.radians(lat_r)) / np.cos(np.radians(fr["phi_c"])) * 0.9999999999998426


def rc(lat, lon):
    return int(round((fr["lat_n"] - lat) / fr["dlat_deg"] - 0.5)), int(round((lon - fr["lon_w"]) / fr["dlon_deg"] - 0.5))


def tile(arr_old, arr_new, iid, sl, Z, label, extra=None):
    o = arr_old[sl] == iid; n = arr_new[sl] == iid
    rgb = np.full(o.shape + (3,), (205, 226, 240), np.uint8)
    rgb[o & n] = (170, 205, 150); rgb[n & ~o] = (30, 110, 40); rgb[o & ~n] = (225, 110, 40)
    if extra is not None:
        for m_, col in extra:
            rgb[m_[sl]] = col
    im = Image.fromarray(rgb).resize((rgb.shape[1] * Z, rgb.shape[0] * Z), Image.NEAREST)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, im.size[0], 20], fill=(255, 255, 250))
    d.text((4, 3), label, font=FB[14], fill=(0, 0, 0))
    return im


def area(m):
    return float((m * area_r[:, None]).sum())


# ---- ADQ-155: the V inlet
inl = rb.get("inlet_v2") or {}
cy, cx = rc(*inl["centre_latlon"])
r0, r1, c0, c1 = max(0, cy - 110), min(H, cy + 110), max(0, cx - 90), min(W, cx + 170)
sl = (slice(r0, r1), slice(c0, c1))
Z = 3
lnd = b["landness"].astype(np.float32)
art = np.stack([255 - (lnd[sl] * 120).astype(np.uint8)] * 3, -1)
art[lnd[sl] < 0.5] = (205, 226, 240)
artim = Image.fromarray(art).resize(((c1 - c0) * Z, (r1 - r0) * Z), Image.NEAREST)
ImageDraw.Draw(artim).text((4, 3), "the art landness at 1 km (dark = full brush; the seam strokes)", font=FB[14], fill=(0, 0, 0))
reef = b["reef_coast"]
t1 = tile(a["island_pre"], b["island_pre"], 1, sl, Z, "pre-feather: v1 (enclosed V) -> v2 (inlet opened; orange = land removed)")
t2 = tile(a["island_post"], b["island_post"], 1, sl, Z, "feathered: v1 (core v3) -> v2 (core v4, the feather fix); the inlet held",
          extra=[(reef == 3, (230, 60, 160))])
Wp = 2 * (c1 - c0) * Z + 30
Hp = 70 + 2 * ((r1 - r0) * Z + 10) + 150
plate = Image.new("RGB", (max(Wp, 1500), Hp), (248, 246, 240))
d = ImageDraw.Draw(plate)
d.text((10, 8), f"R109 / ADQ-155 (Agent K, v3): Titha's V -- a sea BAY joined to the NW bay by a NARROW INLET ({inl['width_km']:.0f} km = "
                f"{inl['width_km']:.0f} cells, the narrowest crossing of the seam)", font=FB[16], fill=(0, 0, 0))
d.text((10, 32), "light green kept land, orange land opened to the sea, magenta = the reef record on the feathered coast (code 3: Titha's authored "
                 "NW-bay reef, which the V opens off); native 1 km x3", font=F[13], fill=(30, 30, 30))
plate.paste(artim, (10, 60)); plate.paste(t1, (20 + (c1 - c0) * Z, 60))
plate.paste(t2, (10, 70 + (r1 - r0) * Z))
bs = inl.get("bay_shore", {})
txt = [f"inlet centre {inl['centre_latlon'][0]:.3f} S-lat, {inl['centre_latlon'][1]:.3f} E; crossing (channel length through the seam) {inl['crossing_km']} km; "
       f"width {inl['width_km']} km; cells opened {inl['cells_opened']}; bay {inl['bay_km2']:,.0f} km2 (now sea, 0 m)",
       f"after the feather: open {inl.get('open_after_feather')}; channel cells still water {inl.get('channel_cells_water_after_feather')} of {inl['channel_cells']}",
       f"the bay's shore in the reef record: {bs.get('reef_cells')} coast cells, codes {bs.get('codes')}; rule A (T_winter >= 18 C) eligible share "
       f"{bs.get('rule_A_eligible_share')}, T_winter {bs.get('T_winter_C')} C"]
x2 = 20 + (c1 - c0) * Z
for i, s_ in enumerate(txt):
    d.text((x2, 80 + (r1 - r0) * Z + 20 * i), s_, font=F[13], fill=(0, 0, 0))
p = PL / f"stageH_W-ISL-01_v_inlet_{SUF}.png"
plate.save(p); print(p, plate.size)
# ---- ADQ-158: the inward bays
for iid, nm in ((2, "W-ISL-02"), (6, "W-ISL-06")):
    cpa = ra["completions"][nm]; cpb = rb["completions"][nm]
    e = cpb["edge"]
    m = (b["island_pre"] == iid) | (a["island_pre"] == iid)
    ys, xs = np.nonzero(m)
    Lk = cpb["profile"]["L_km"]
    if e["edge"] == "south":
        rr0 = rc(e["lat_e"], 0)[0] - 120; rr1 = max(ys.max() + 20, rc(e["lat_e"], 0)[0] + int(0.3 * Lk) + 12); cc0, cc1 = xs.min() - 15, xs.max() + 16
    else:
        cc0 = rc(0, e["lon_e"])[1] - 120; cc1 = max(xs.max() + 20, rc(0, e["lon_e"])[1] + int(0.3 * Lk) + 12); rr0, rr1 = ys.min() - 15, ys.max() + 16
    rr0, rr1, cc0, cc1 = max(0, rr0), min(H, rr1), max(0, cc0), min(W, cc1)
    sl = (slice(rr0, rr1), slice(cc0, cc1))
    Z = 2
    vert = (cc1 - cc0) > 600
    line = np.zeros((H, W), bool); env = np.zeros((H, W), bool)
    L = cpb["profile"]["L_km"]
    if e["edge"] == "south":
        r_ = rc(e["lat_e"], 0)[0]; ca = rc(0, e["lon_a"])[1]; cb = ca + int(round(L / 0.987))
        line[r_, ca:cb] = True; env[r_ + int(round(0.3 * L)), ca:cb] = True; env[max(0, r_ - int(round(0.3 * L))), ca:cb] = True
    else:
        c_ = rc(0, e["lon_e"])[1]; ra_ = rc(e["lat_top"], 0)[0]; rb_ = ra_ + int(round(L))
        line[ra_:rb_, c_] = True; env[ra_:rb_, min(W - 1, c_ + int(round(0.3 * L)))] = True; env[ra_:rb_, max(0, c_ - int(round(0.3 * L)))] = True
    ex = [(line, (0, 0, 0)), (env, (120, 120, 200))]
    t1 = tile(a["island_pre"], b["island_pre"], iid, sl, Z, "pre-feather: v1 completion -> v2 (+ inward bays)", extra=ex)
    t2 = tile(a["island_post"], b["island_post"], iid, sl, Z, "feathered: v1 (core v3) -> v2 (core v4, the feather fix)", extra=ex)
    ga, gb = ra["islands"][nm]["area_km2_completed_pre_feather"], rb["islands"][nm]["area_km2_completed_pre_feather"]
    fa, fb = ra["islands"][nm]["area_km2_feathered"], rb["islands"][nm]["area_km2_feathered"]
    Wp = ((1 if vert else 2) * (cc1 - cc0) * Z) + 30
    Hp = 70 + (2 if vert else 1) * ((rr1 - rr0) * Z + 10) + 190
    plate = Image.new("RGB", (max(Wp, 1400), Hp), (248, 246, 240))
    d = ImageDraw.Draw(plate)
    d.text((10, 8), f"R109 / ADQ-158 (Agent K, v3): {nm} -- the completed {e['edge']} coast with a few INWARD bays (R107-2's 30% envelope kept)",
           font=FB[16], fill=(0, 0, 0))
    d.text((10, 32), "black = the straight art edge (the inset clip), blue = +-30% L; light green kept, dark green added, orange removed (v1 -> v2); "
                     f"native 1 km x{Z}", font=F[13], fill=(30, 30, 30))
    plate.paste(t1, (10, 60))
    if vert:
        plate.paste(t2, (10, 70 + (rr1 - rr0) * Z)); y_ = 80 + 2 * (rr1 - rr0) * Z
    else:
        plate.paste(t2, (20 + (cc1 - cc0) * Z, 60)); y_ = 70 + (rr1 - rr0) * Z
    lines_ = [f"bays (v2): " + "; ".join(f"u {q['centre_u']} ({q['centre_km']} km), half-width {q['half_width_km']} km, {q['depth_inward_of_line_km']} km inward of the line, "
                                          f"{q['depth_below_completed_coast_km']} km below the v1 completed coast" for q in cpb["profile"]["bays"]),
              f"departure: v1 max out {cpa['profile']['d_max_out_km']} km / in {cpa['profile']['d_max_in_km']} km; v2 max out {cpb['profile']['d_max_out_km']} km / in "
              f"{cpb['profile']['d_max_in_km']} km ({100 * cpb['profile']['d_max_in_share']:.1f}% of L inward; cap 30% = {cpb['profile']['cap_km']} km)",
              f"area pre-feather: v1 {ga:,.0f} km2 -> v2 {gb:,.0f} km2 ({gb - ga:+,.0f} km2, {100 * (gb - ga) / ga:+.2f}%); feathered: v1 {fa:,.0f} -> v2 {fb:,.0f} km2 "
              f"({fb - fa:+,.0f} km2, {100 * (fb - fa) / fa:+.2f}%); the completion vs the art: v1 {cpa['area_change_km2']:+,.0f} km2 -> v2 {cpb['area_change_km2']:+,.0f} km2"]
    for i, s_ in enumerate(lines_):
        d.text((10, y_ + 18 * i), s_[:260], font=F[12], fill=(0, 0, 0))
    p = PL / f"stageH_{nm}_bays_{SUF}.png"
    plate.save(p); print(p, plate.size)
    print("  ", nm, "pre", round(ga), "->", round(gb), round(gb - ga), "feathered", round(fa), "->", round(fb), round(fb - fa))
