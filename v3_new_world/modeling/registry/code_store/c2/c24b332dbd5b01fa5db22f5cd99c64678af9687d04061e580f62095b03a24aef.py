"""Per-sheet gazetteer plates for the ten non-LP sheets (S6 Phase A, R14-4/R16/R18).

For each sheet (flat art base, R16-1): numbered range outlines (XX-Rnn, red), great-lake
outlines (XX-LAKE-nn, blue; R15-1 great-lakes rule), authored pass marks (XX-Pnn, orange;
per R15-8 these are the strategically important, airship-viable ones), and the three largest
lone/cluster stamps (XX-Mnn, white dots) for optional naming. Also the LP pass plate
(LP-P01..07 from author_pass_id).

Asks per the standing conventions: names by ID; drainage arrows where intended (R15-7);
size/closure confirmations for boundary-scale features (R15-1). Emits gazetteer_rows.md for
AUTHOR_GAZETTEER_TABLES.md. Publishes to Review/overlays and ai output/ (R16-6).
"""
import argparse, json, shutil
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path(__file__).resolve().parents[3]
REVIEW = PROJECT / "Review"
RANGES = PROJECT / "v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3"
GEN = "inner_foothills_v4_20260918_01"
OUT = PROJECT / "v3_new_world/modeling/intermediates/rf1/plates_sheets_20260919_v1"
PUB = REVIEW / "overlays and ai output"

ART = {
    "alturasia": "Altruëasia v2 flat hill extent.png",
    "arisca_ulthwain": "Arisca and ulthwain flat hill extent.png",
    "ela_tarem": "Ela Tarëm hill extent.png",
    "kal_torith": "Kal Torith flat hill extent.png",
    "kal_ushar": "Kal Ushar update flat zoom hill extent.png",
    "karas_guran": "Karas Guran flat hill extent.png",
    "kethara": "Kethara Detail flat hill extent.png",
    "maris": "Maris Flat hill extent.png",
    "sironia": "Sironia flat hill extent.png",
    "polnaria": "Polnaria V2 with hills.png",
    "lp": "Lishan and Palantine V2 flat hill extent.png",
}
PFX = {"alturasia": "ALT", "arisca_ulthwain": "AU", "ela_tarem": "ET",
       "kal_torith": "KT", "kal_ushar": "KU", "karas_guran": "KG", "kethara": "KE",
       "maris": "MA", "sironia": "SI", "polnaria": "PO", "lp": "LP"}
S8 = np.ones((3, 3), bool)
LAKE_MIN_RED4 = 500          # a great lake at 1/4 resolution (R15-1: continent-scale only)


def font(sz, bold=True):
    return ImageFont.truetype(f"C:/Windows/Fonts/{'arialbd' if bold else 'arial'}.ttf", sz)


def marker(d, xy, text, f, edge=(0, 0, 0), r=8, dot=(220, 30, 30), label_dy=0,
           placed=None):
    x, y = xy
    d.ellipse([x - r, y - r, x + r, y + r], fill=dot, outline=edge, width=2)
    tb = d.textbbox((0, 0), text, font=f)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    W, Hh = d.im.size if hasattr(d, "im") else (10 ** 9, 10 ** 9)
    bx0, by0 = x + r + 4, y - th / 2 - 4 + label_dy
    if bx0 + tw + 6 > W:
        bx0 = x - r - 10 - tw

    def overlaps(box):
        ax0, ay0, ax1, ay1 = box
        return any(ax0 < px1 and ax1 > px0 and ay0 < py1 and ay1 > py0
                   for px0, py0, px1, py1 in (placed or []))

    bx, by = bx0, by0
    for dy in (0, 30, -30, 60, -60, 90, -90, 120, -120):    # dodge earlier labels
        by = min(max(2, by0 + dy), Hh - th - 12)
        if not overlaps((bx - 3, by - 2, bx + tw + 5, by + th + 8)):
            break
    box = (bx - 3, by - 2, bx + tw + 5, by + th + 8)
    if placed is not None:
        placed.append(box)
    d.rectangle(box, fill=(255, 255, 255), outline=edge, width=1)
    d.text((bx, by), text, font=f, fill=(0, 0, 0))


def outline(mask):
    return mask & ~ndimage.binary_erosion(mask, S8, border_value=1)


def sheet_plate(slug, rep, rows):
    Q = 4
    px = PFX[slug]
    img = Image.open(REVIEW / ART[slug]).convert("RGB").reduce(Q)
    W, Hh = img.size
    z = np.load(RANGES / f"{slug}_ranges.npz", allow_pickle=False)
    rid = z["range_id"][::Q, ::Q]
    lone = z["lone_mnt"][::Q, ::Q]
    meta = json.loads(str(z["_meta"]))
    if slug == "polnaria":
        m = np.load(PROJECT / "v3_new_world/modeling/intermediates/rf1/"
                    "polnaria_20260918_v5/polnaria_rf1_masks.npz", allow_pickle=False)
        lakes = np.zeros_like(rid, bool)
        passes = np.zeros_like(rid, bool)
    else:
        m = np.load(PROJECT / "ChatGPT/physical_model/outputs" / GEN / slug /
                    "resolved_fields.npz", allow_pickle=False)
        lakes = m["lakes"][::Q, ::Q]
        passes = m["passes"][::Q, ::Q]

    ov = np.zeros((Hh, W, 4), np.uint8)
    for k in range(1, rid.max() + 1):
        ov[outline(rid == k)] = (230, 40, 40, 255)
    ov[outline(lakes)] = (0, 90, 255, 255)
    ov[ndimage.binary_dilation(passes, S8, 2)] = (255, 140, 0, 230)
    img = Image.alpha_composite(img.convert("RGBA"), Image.fromarray(ov)).convert("RGB")
    d = ImageDraw.Draw(img)
    f, fs = font(26), font(20)
    pl = []

    for r in meta["ranges"]:
        k = r["range_id"]
        mk = rid == k
        if not mk.any():
            continue
        cy, cx = ndimage.center_of_mass(mk)
        iid = f"{px}-R{k:02d}"
        marker(d, (cx, cy), iid, fs, dot=(230, 40, 40), r=6, placed=pl)
        rep[slug][iid] = [int(cx) * Q, int(cy) * Q, f"width {r['width_in_stamps']} stamps"]
        rows.append(f"| {iid} | range | width {r['width_in_stamps']} stamps | | |")

    llab, ln = ndimage.label(lakes, S8)
    a = np.bincount(llab.ravel(), minlength=ln + 1); a[0] = 0
    big = [i for i in np.argsort(-a) if a[i] >= LAKE_MIN_RED4]
    for j, li in enumerate(big, start=1):
        cy, cx = ndimage.center_of_mass(llab == li)
        iid = f"{px}-LAKE-{j:02d}"
        marker(d, (cx, cy), iid, f, dot=(0, 90, 255), placed=pl)
        rep[slug][iid] = [int(cx) * Q, int(cy) * Q]
        rows.append(f"| {iid} | great lake | | | fresh/salt? name? |")

    plab, pn = ndimage.label(ndimage.binary_dilation(passes, S8, 2), S8)
    pa = np.bincount(plab.ravel(), minlength=pn + 1); pa[0] = 0
    pj = 0
    for pi in np.argsort(-pa):
        if pa[pi] < 30:
            break
        pj += 1
        cy, cx = ndimage.center_of_mass(plab == pi)
        iid = f"{px}-P{pj:02d}"
        marker(d, (cx, cy), iid, fs, dot=(255, 140, 0), r=6, placed=pl)
        rep[slug][iid] = [int(cx) * Q, int(cy) * Q]
        rows.append(f"| {iid} | authored pass | airship-viable per R15-8? | | |")

    ml, mn = ndimage.label(lone, S8)
    ma = np.bincount(ml.ravel(), minlength=mn + 1); ma[0] = 0
    for j, mi in enumerate(np.argsort(-ma)[:3], start=1):
        if ma[mi] < 100:
            break
        cy, cx = ndimage.center_of_mass(ml == mi)
        iid = f"{px}-M{j:02d}"
        marker(d, (cx, cy), iid, fs, dot=(250, 250, 250), r=6, placed=pl)
        rep[slug][iid] = [int(cx) * Q, int(cy) * Q, "large lone/cluster stamp"]
        rows.append(f"| {iid} | large lone/cluster stamp | name optional | | |")

    d.rectangle([10, 10, 900, 96], fill=(255, 255, 255), outline=(0, 0, 0))
    d.text((18, 14), f"{slug} gazetteer plate — reply by ID (names optional; "
                     "R15-1 great lakes only)", font=f, fill=(0, 0, 0))
    d.text((18, 46), "red=ranges(R7)  blue=great lakes  orange=your pass marks  "
                     "white=largest lone stamps. Add drainage arrows (R15-7) and any "
                     "size/closure corrections (R15-1) on a copy.",
           font=font(18, False), fill=(0, 0, 0))
    name = f"plate_{px}_gazetteer_v1.png"
    img.save(OUT / name)
    return name


def lp_pass_plate(rep, rows):
    Q = 4
    img = Image.open(REVIEW / ART["lp"]).convert("RGB").reduce(Q)
    m = np.load(PROJECT / "ChatGPT/physical_model/outputs" / GEN / "lp/resolved_fields.npz",
                allow_pickle=False)
    ap = m["author_pass_id"][::Q, ::Q]
    z = np.load(RANGES / "lp_ranges.npz", allow_pickle=False)
    rid = z["range_id"][::Q, ::Q]
    ov = np.zeros((*ap.shape, 4), np.uint8)
    for k in range(1, rid.max() + 1):
        ov[outline(rid == k)] = (230, 40, 40, 160)
    ov[ndimage.binary_dilation(ap > 0, S8, 3)] = (255, 140, 0, 255)
    img = Image.alpha_composite(img.convert("RGBA"), Image.fromarray(ov)).convert("RGB")
    d = ImageDraw.Draw(img)
    f = font(26)
    pl = []
    for k in range(1, int(ap.max()) + 1):
        mk = ap == k
        if not mk.any():
            continue
        cy, cx = ndimage.center_of_mass(mk)
        iid = f"LP-P{k:02d}"
        marker(d, (cx, cy), iid, f, dot=(255, 140, 0), placed=pl)
        rep["lp_passes"][iid] = [int(cx) * Q, int(cy) * Q]
        rows.append(f"| {iid} | authored pass | airship-viable per R15-8? | | |")
    d.rectangle([10, 10, 960, 78], fill=(255, 255, 255), outline=(0, 0, 0))
    d.text((18, 14), "LP authored passes (your marks, numbered by your pass id)",
           font=f, fill=(0, 0, 0))
    d.text((18, 46), "Per R15-8 these are the strategic, airship-viable passes. Confirm the "
                     "set: all viable? any missing? Names welcome by ID.",
           font=font(18, False), fill=(0, 0, 0))
    img.save(OUT / "plate_LP_passes_v1.png")
    return "plate_LP_passes_v1.png"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None, help="single slug, or 'lp_passes'")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    PUB.mkdir(parents=True, exist_ok=True)
    slugs = [s for s in ART if s != "lp"]
    rep = {"producer": Path(__file__).name, "date": str(date.today()),
           "authority": "R14-4; R15/R16/R17/R18; proposals only",
           "lp_passes": {}, **{s: {} for s in slugs}}
    rows = []
    made = []
    if a.only and a.only != "lp_passes":
        slugs = [a.only]
    if not a.only or a.only != "lp_passes":
        for s in slugs:
            rows.append(f"\n### {s} ({PFX[s]})\n")
            rows.append("| ID | class | provisional / question | Name | Answer / notes |")
            rows.append("|---|---|---|---|---|")
            made.append(sheet_plate(s, rep, rows))
            print(s, "done")
    if not a.only or a.only == "lp_passes":
        rows.append("\n### LP passes\n")
        rows.append("| ID | class | provisional / question | Name | Answer / notes |")
        rows.append("|---|---|---|---|---|")
        made.append(lp_pass_plate(rep, rows))
        print("lp passes done")
    (OUT / "plates_report.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
    (OUT / "gazetteer_rows.md").write_text("\n".join(rows), encoding="utf-8")
    for mname in made:
        shutil.copy2(OUT / mname, PUB / mname)
    print(f"PLATES_OK {len(made)} plates ->", OUT, "| published to", PUB)


if __name__ == "__main__":
    main()
