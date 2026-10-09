"""Agent K: (1) the frame-agnostic proof -- the outline producer's per-body results against its group-frame result,
island by island (each per-body cell centre mapped to the nearest group cell; areas each in its own frame); (2) the
AREAS table (R107-13): the R45 figures, the 64-km stitch, the art at 8 km, the art at 1 km, the completed outline
before the feather and the feathered outline at 1 km, in km2 and sq mi; (3) the group-frame outline plate (_v2).
    python k33_areas_and_proof.py <group run dir> <frames dir> <plates out dir>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

RUN, FRAMES, PL = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
PL.mkdir(parents=True, exist_ok=True)
OUT = Path(__file__).resolve().parent
SQ = 2.589988
F = {s: ImageFont.truetype("C:/Windows/Fonts/arial.ttf", s) for s in (12, 13, 14, 16)}
FB = {s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s) for s in (14, 16, 18, 20)}
K03 = json.loads((OUT / "k03_identify.json").read_text(encoding="utf-8"))
IDS = {1: "W-ISL-01", 2: "W-ISL-02", 3: "W-ISL-03", 5: "W-ISL-05", 6: "W-ISL-06"}
SLUG = {1: "w_isl_01_titha", 2: "w_isl_02", 3: "w_isl_03", 5: "w_isl_05_mon_alar", 6: "w_isl_06"}
R45_SQMI = {1: 378000, 5: 307000, 6: 20800, 2: 120000, 3: 36000}
R45_SRC = {1: "R45-5 (~378,000 sq mi = 237 stitch cells)", 5: "R45-3 (~307,000 sq mi = 192 cells)",
           6: "R45-3 (~20,800 sq mi = 13 cells)", 2: "gazetteer rough 120,000 sq mi", 3: "gazetteer rough 2 x ~18,000 sq mi"}
STITCH = {1: (237, 978703), 5: (192, 796154), 2: (73, 299099), 3: (22, 91263), 6: (13, 53878)}

g_rep = json.loads((RUN / "report.json").read_text(encoding="utf-8"))
g_rec = json.loads((FRAMES / "farhold_group/frame.json").read_text(encoding="utf-8"))
gz = np.load(RUN / "outline.npz")


def frame_axes(rec):
    H, W = rec["H"], rec["W"]
    return (rec["lat_n"] - (np.arange(H) + 0.5) * rec["dlat_deg"], rec["lon_w"] + (np.arange(W) + 0.5) * rec["dlon_deg"])


def area_rows(rec):
    lat, _ = frame_axes(rec)
    return np.cos(np.radians(lat)) / np.cos(np.radians(rec["phi_c"]))     # == LatLonSheet.area_km2 (k30 proof)


g_lat, g_lon = frame_axes(g_rec)
g_ar = area_rows(g_rec)
proof = {}
for iid, wid in IDS.items():
    run = OUT / f"outline_pb_{SLUG[iid]}"
    if not (run / "outline.npz").exists():
        continue
    rec = json.loads((FRAMES / SLUG[iid] / "frame.json").read_text(encoding="utf-8"))
    pz = np.load(run / "outline.npz")
    lat, lon = frame_axes(rec)
    ar = area_rows(rec)
    gr = np.clip(np.rint((g_rec["lat_n"] - lat) / g_rec["dlat_deg"] - 0.5).astype(int), 0, g_rec["H"] - 1)
    gc = np.clip(np.rint((lon - g_rec["lon_w"]) / g_rec["dlon_deg"] - 0.5).astype(int), 0, g_rec["W"] - 1)
    row = dict(per_body_frame=[rec["H"], rec["W"]])
    for key in ("island_art_1km", "island_pre", "island_post"):
        a = pz[key] == iid
        b = gz[key][np.ix_(gr, gc)] == iid
        A_pb = float((a * ar[:, None]).sum())
        A_g = float(((gz[key] == iid) * g_ar[:, None]).sum())
        sd = float(((a ^ b) * ar[:, None]).sum())
        inter = float(((a & b) * ar[:, None]).sum()); uni = float(((a | b) * ar[:, None]).sum())
        row[key] = dict(area_per_body_km2=round(A_pb, 1), area_group_km2=round(A_g, 1),
                        area_diff_pct=round(100 * (A_pb - A_g) / A_g, 4), symdiff_km2=round(sd, 1),
                        symdiff_pct_of_area=round(100 * sd / A_g, 3), iou=round(inter / uni, 5))
    pr = json.loads((run / "report.json").read_text(encoding="utf-8"))
    row["feather_topology_ok"] = pr["feather"]["report"]["topology_ok"] if pr.get("feather") else None
    row["completion_d_max_out_km"] = pr["completions"].get(wid, {}).get("profile", {}).get("d_max_out_km")
    proof[wid] = row
    print(wid, {k: (v if not isinstance(v, dict) else (v["area_diff_pct"], v["symdiff_pct_of_area"], v["iou"])) for k, v in row.items()})

# ---- the areas table
art8 = {b["id"]: b["area_km2_art_B180"] for b in K03["bodies"]}
art8_rng = {b["id"]: (b["area_km2_art_B160"], b["area_km2_art_B200"]) for b in K03["bodies"]}
areas = {}
for iid, wid in IDS.items():
    isl = g_rep["islands"][wid]
    a8 = art8[wid]
    areas[wid] = dict(
        name=isl["name"],
        r45_sqmi=R45_SQMI[iid], r45_km2=round(R45_SQMI[iid] * SQ), r45_source=R45_SRC[iid],
        stitch_cells=STITCH[iid][0], stitch_km2=STITCH[iid][1], stitch_sqmi=round(STITCH[iid][1] / SQ),
        art_8km_km2=round(a8), art_8km_sqmi=round(a8 / SQ), art_8km_range_km2=[round(v) for v in art8_rng[wid]],
        art_1km_km2=isl["area_km2_art_1km"], art_1km_sqmi=isl["area_sqmi_art_1km"],
        completed_pre_feather_km2=isl["area_km2_completed_pre_feather"], completed_pre_feather_sqmi=isl["area_sqmi_completed_pre_feather"],
        feathered_km2=isl["area_km2_feathered"], feathered_sqmi=isl["area_sqmi_feathered"],
        delta_vs_r45_pct=round(100 * (isl["area_sqmi_feathered"] / R45_SQMI[iid] - 1), 1),
        delta_vs_stitch_pct=round(100 * (isl["area_km2_feathered"] / STITCH[iid][1] - 1), 1),
        coast_km=dict(art_1km=isl["coast_km_art_1km"], completed=isl["coast_km_completed_pre_feather"],
                      feathered=isl["coast_km_feathered"]))
    if iid == 1:
        areas[wid]["north_lobe_km2_feathered"] = isl["north_lobe_km2_feathered"]
        areas[wid]["main_body_km2_feathered"] = round(isl["area_km2_feathered"] - isl["north_lobe_km2_feathered"], 1)
        encl = [e for e in g_rep["enclosed_water"] if e["action"].startswith("KEPT")]
        areas[wid]["enclosed_water_kept"] = encl
    if iid == 3:
        s4 = isl["south_lobe_W-ISL-04_km2_feathered"]
        areas[wid]["south_lobe_W-ISL-04_km2_feathered"] = s4
        areas[wid]["north_part_W-ISL-03_km2_feathered"] = round(isl["area_km2_feathered"] - s4, 1)
        areas[wid]["neck"] = isl["neck"]
tot = sum(v["feathered_km2"] for v in areas.values())
res = dict(group_run=str(RUN), proof_per_body_vs_group=proof, areas=areas, total_feathered_km2=round(tot, 1),
           total_feathered_sqmi=round(tot / SQ, 1), sqmi_per_km2=1 / SQ,
           measure="each cell's own area from cearoi_s12_sheet_geom_v2.LatLonSheet (equirectangular cell = 1 km x "
                   "cos(lat)/cos(phi_c) km; = the exact spherical cell area to 4e-10, k30 proof); R = 10,512.07 km")
(OUT / "k33_areas_and_proof.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
for k, v in areas.items():
    print(k, v["r45_sqmi"], v["stitch_km2"], v["art_8km_km2"], v["art_1km_km2"], v["completed_pre_feather_km2"],
          v["feathered_km2"], v["feathered_sqmi"], v["delta_vs_r45_pct"], v["delta_vs_stitch_pct"])
print("total feathered", round(tot), round(tot / SQ))

# ---- the group-frame outline plate (pre vs post, reef coast codes, foreign land, enclosed water)
pre, post, rc_, fo = gz["island_pre"], gz["island_post"], gz["reef_coast"], gz["foreign"]
H, W = pre.shape
s = 3
ys = np.arange(0, H, s); xs = np.arange(0, W, s)
rgb = np.full((len(ys), len(xs), 3), (205, 226, 240), np.uint8)
P = post[np.ix_(ys, xs)]
rgb[P > 0] = (150, 196, 122)
rgb[fo[np.ix_(ys, xs)]] = (200, 200, 200)
wl, _ = ndimage.label(pre == 0, np.ones((3, 3), bool))
ocean = np.argmax(np.bincount(wl.ravel())[1:]) + 1
enc = (pre == 0) & (wl != ocean)
rgb[enc[np.ix_(ys, xs)]] = (60, 120, 200)
# reef codes (dilated for visibility)
for code, col in ((1, (0, 190, 210)), (3, (230, 0, 160))):
    m = ndimage.maximum_filter((rc_ == code).astype(np.uint8), size=5)[np.ix_(ys, xs)] > 0
    rgb[m & (P == 0)] = col
im = Image.fromarray(rgb)
d = ImageDraw.Draw(im)
pe = (pre > 0) & ~ndimage.binary_erosion(pre > 0)
yy, xx = np.nonzero(pe[np.ix_(ys, xs)])
for y, x in zip(yy, xx):
    d.point((x, y), fill=(0, 0, 0))
for la in range(-11, 7):
    r = (g_rec["lat_n"] - la) / g_rec["dlat_deg"] / s
    d.line([(0, r), (im.size[0], r)], fill=(170, 185, 200)); d.text((2, r + 1), f"{la}°", font=F[12], fill=(70, 80, 90))
for lo in range(7, 19):
    c = (lo - g_rec["lon_w"]) / g_rec["dlon_deg"] / s
    d.line([(c, 0), (c, im.size[1])], fill=(170, 185, 200)); d.text((c + 2, 2), f"{lo}°E", font=F[12], fill=(70, 80, 90))
for iid, wid in IDS.items():
    m = post == iid
    yy_, xx_ = np.nonzero(m)
    a = areas[wid]
    t = f"{wid} {a['name'][:22]}: {a['feathered_km2']:,.0f} km2 ({a['feathered_sqmi']:,.0f} sq mi)"
    x, y = xx_.mean() / s - 110, yy_.mean() / s
    bb = d.textbbox((x, y), t, font=F[13])
    d.rectangle([bb[0] - 3, bb[1] - 2, bb[2] + 3, bb[3] + 2], fill=(255, 255, 250), outline=(80, 80, 80))
    d.text((x, y), t, font=F[13], fill=(0, 0, 0))
d.line([(20, im.size[1] - 20), (20 + 200 / s, im.size[1] - 20)], fill=(0, 0, 0), width=3)
d.text((22, im.size[1] - 38), "200 km", font=F[12], fill=(0, 0, 0))
RPW = 840
plate = Image.new("RGB", (im.size[0] + RPW + 30, max(im.size[1] + 110, 1250)), (248, 246, 240))
plate.paste(im, (10, 100))
dp = ImageDraw.Draw(plate)
dp.text((10, 8), "STAGE H v2 (Agent K) — the Farhold world-island OUTLINES on the GROUP FRAME (R107-10 / ADQ-148 b), "
                 "1.0 km/px: R107-1/2/3 applied, the Stage G 2x feather (R107-11)", font=FB[18], fill=(0, 0, 0))
dp.text((10, 34), f"frame farhold_group {g_rec['H']} x {g_rec['W']} = {g_rec['H'] * g_rec['W'] / 1e6:.2f} M cells, local "
                  f"equirectangular (phi_c {g_rec['phi_c']:.2f}°; lat {g_rec['lat_n']:.2f}..{g_rec['lat_s']:.2f}, lon "
                  f"{g_rec['lon_w']:.2f}..{g_rec['lon_e']:.2f}E); plate 1 px = {s} km", font=F[14], fill=(30, 30, 30))
dp.text((10, 54), "green = the feathered islands; black = the pre-feather outline; grey = land of the LP / AU sheets inside "
                  "the frame (foreign, left to them); blue = enclosed water kept (Titha's V inlet); cyan = reef-eligible "
                  "coast (rule A); magenta = Titha's authored NW-bay reef", font=F[13], fill=(30, 30, 30))
X = im.size[0] + 25
y = 100
dp.text((X, y), "Areas (R107-13): km2 / sq mi", font=FB[16], fill=(0, 0, 0)); y += 26
hdr = ["id", "R45 sq mi", "stitch 64 km", "art 8 km", "art 1 km", "completed", "FEATHERED"]
xs_ = [X, X + 75, X + 190, X + 295, X + 380, X + 470, X + 565]
for xh, h in zip(xs_, hdr):
    dp.text((xh, y), h, font=FB[14], fill=(0, 0, 0))
y += 20
for wid, a in areas.items():
    vals = [wid, f"{a['r45_sqmi']:,}", f"{a['stitch_km2']:,}", f"{a['art_8km_km2']:,}", f"{a['art_1km_km2']:,.0f}",
            f"{a['completed_pre_feather_km2']:,.0f}", f"{a['feathered_km2']:,.0f}"]
    for xh, v in zip(xs_, vals):
        dp.text((xh, y), v, font=F[13], fill=(0, 0, 0))
    y += 17
    vals = ["", f"= {a['r45_km2']:,} km2", f"{a['stitch_sqmi']:,} sq mi", f"{a['art_8km_sqmi']:,}", f"{a['art_1km_sqmi']:,.0f}",
            f"{a['completed_pre_feather_sqmi']:,.0f}", f"{a['feathered_sqmi']:,.0f} sq mi"]
    for xh, v in zip(xs_, vals):
        dp.text((xh, y), v, font=F[12], fill=(80, 80, 80))
    y += 20
y += 6
notes = [f"Total feathered: {tot:,.0f} km2 ({tot / SQ:,.0f} sq mi).",
         f"Titha: north lobe {areas['W-ISL-01']['north_lobe_km2_feathered']:,.0f} km2 (R107-3: part of Titha); enclosed water kept: "
         f"{', '.join(str(e['km2']) + ' km2 at ' + str(e['lat']) + ', ' + str(e['lon']) for e in areas['W-ISL-01']['enclosed_water_kept'])} "
         "(the V inlet: the art draws it as a closed water body, an author question).",
         f"W-ISL-03: south lobe W-ISL-04 {areas['W-ISL-03']['south_lobe_W-ISL-04_km2_feathered']:,.0f} km2, north part "
         f"{areas['W-ISL-03']['north_part_W-ISL-03_km2_feathered']:,.0f} km2; neck {areas['W-ISL-03']['neck']['width_km']} km at "
         f"{areas['W-ISL-03']['neck']['lat']}° (R107-1).",
         "The feather conserves each island's area to the pixel quantum (the core's per-key offset); the completions add "
         f"{areas['W-ISL-02']['completed_pre_feather_km2'] - areas['W-ISL-02']['art_1km_km2']:,.0f} km2 (W-ISL-02) and "
         f"{areas['W-ISL-06']['completed_pre_feather_km2'] - areas['W-ISL-06']['art_1km_km2']:,.0f} km2 (W-ISL-06).",
         "R45's figures are the 64-km stitch's cell areas; the stitch misses coast cells of these small bodies, so it "
         "reads 6-36% low against the art."]
for nt in notes:
    words, line = nt.split(), ""
    for w_ in words:
        t = (line + " " + w_).strip()
        if dp.textbbox((0, 0), t, font=F[13])[2] > RPW - 10:
            dp.text((X, y), line, font=F[13], fill=(20, 20, 20)); y += 17; line = w_
        else:
            line = t
    dp.text((X, y), line, font=F[13], fill=(20, 20, 20)); y += 23
if proof:
    dp.text((X, y), "Frame-agnostic proof: per-body frame vs the group frame", font=FB[16], fill=(0, 0, 0)); y += 24
    for wid, row in proof.items():
        t = (f"{wid}: art 1 km IoU {row['island_art_1km']['iou']:.4f}; completed IoU {row['island_pre']['iou']:.4f}; "
             f"feathered IoU {row['island_post']['iou']:.4f}, area diff {row['island_post']['area_diff_pct']:+.3f}%")
        dp.text((X, y), t, font=F[13], fill=(0, 0, 0)); y += 18
plate.save(PL / "stageH_outlines_group_frame_v2.png")
print("plate", plate.size)
