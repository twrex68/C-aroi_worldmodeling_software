"""Gazetteer & calibration review plates, v3 (S6 Phase A).

v3 supersedes v2 with the author's 2026-09-19 anchor corrections (R17): ANCHOR-D is now the
Ela Tarëm dramatic lone mountain the author circled in yellow (registered by ink-mask
correlation at 1.5x to native (3484, 6783) => ela_tarem lone component 67, centroid 17 px
from the circle center); the former D (LP lone cluster 252) is retained as ANCHOR-C2,
"modest range" as the author identified it. World plate carries the new names: Titha
(hotspot island), Angrathan Peninsula (N), Fera Peninsula (S). LP plate unchanged from v2.

Finals are copied to `Review/overlays and ai output/` (R16-6); the run directory remains the
reproducibility record.
"""
import argparse, json, shutil, sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "ChatGPT/physical_model/scripts"))

REVIEW = PROJECT / "Review"
RANGES = PROJECT / "v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3"
FJORD = PROJECT / "v3_new_world/modeling/intermediates/rf1/lp_fjord_override.npz"
GEN = "inner_foothills_v4_20260918_01"
OUT = PROJECT / "v3_new_world/modeling/intermediates/rf1/plates_20260919_v3"
PUB = REVIEW / "overlays and ai output"
ANNOT = REVIEW / "Cëaroi New World Map flat oceans and seas.png"
WORLD_BASE = REVIEW / "Cëaroi New World Map flat no grid.png"

ART = {  # R16-1 flat sheets, all verified == mask frames
    "lp": "Lishan and Palantine V2 flat hill extent.png",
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
}
LAKE_NAMES = {"LP-CARRAND-A": "Carrand Sea", "LP-CARRAND-B": "Wuran Lake",
              "LP-CARRAND-C": "Osul Lake", "LP-LAKE-02": "Huira Lasa",
              "LP-LAKE-03": "Lake Saral", "LP-LAKE-04": "Lake Lantyr",
              "LP-LAKE-05": "Dainbalu Lake"}
S8 = np.ones((3, 3), bool)


def font(sz, bold=True):
    return ImageFont.truetype(f"C:/Windows/Fonts/{'arialbd' if bold else 'arial'}.ttf", sz)


def marker(d, xy, text, f, edge=(0, 0, 0), r=9, dot=(220, 30, 30), label_dy=0):
    x, y = xy
    d.ellipse([x - r, y - r, x + r, y + r], fill=dot, outline=edge, width=2)
    tb = d.textbbox((0, 0), text, font=f)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    W, Hh = d.im.size if hasattr(d, "im") else (10 ** 9, 10 ** 9)
    bx, by = x + r + 4, y - th / 2 - 4 + label_dy
    if bx + tw + 6 > W:
        bx = x - r - 10 - tw
    by = min(max(2, by), Hh - th - 12)
    d.rectangle([bx - 3, by - 2, bx + tw + 5, by + th + 8], fill=(255, 255, 255),
                outline=edge, width=1)
    d.text((bx, by), text, font=f, fill=(0, 0, 0))


def outline(mask):
    return mask & ~ndimage.binary_erosion(mask, S8, border_value=1)


def load_resolved(slug):
    return np.load(PROJECT / "ChatGPT/physical_model/outputs" / GEN / slug /
                   "resolved_fields.npz", allow_pickle=False)


def biggest(lab, n, k=1):
    a = np.bincount(lab.ravel(), minlength=n + 1); a[0] = 0
    return np.argsort(-a)[:k], a


# ------------------------------------------------------------------ LP plate
def plate_lp(rep):
    Q = 4
    img = Image.open(REVIEW / ART["lp"]).convert("RGB").reduce(Q)
    W, Hh = img.size
    rf = load_resolved("lp")
    lakes, rift, drain = rf["lakes"][::Q, ::Q], rf["rift"][::Q, ::Q], rf["drain"][::Q, ::Q]
    with np.load(FJORD, allow_pickle=False) as o:
        fj = o["fjord"][::Q, ::Q]
    lakes = lakes & ~fj
    rz = np.load(RANGES / "lp_ranges.npz", allow_pickle=False)
    rid = rz["range_id"][::Q, ::Q]

    ov = np.zeros((Hh, W, 4), np.uint8)
    ov[drain] = (255, 210, 0, 190)
    ov[outline(rift)] = (150, 0, 200, 255)
    for k in range(1, rid.max() + 1):
        ov[outline(rid == k)] = (230, 40, 40, 255)
    ov[outline(lakes)] = (0, 90, 255, 255)
    ov[outline(fj)] = (0, 200, 220, 255)
    img = Image.alpha_composite(img.convert("RGBA"), Image.fromarray(ov)).convert("RGB")
    d = ImageDraw.Draw(img)
    f, fs = font(30), font(22)

    llab, ln = ndimage.label(lakes, S8)
    order, _ = biggest(llab, ln, 5)
    body1 = llab == order[0]
    lob = body1.copy()
    for _ in range(60):
        lob2 = ndimage.binary_erosion(lob, S8)
        l2, n2 = ndimage.label(lob2, S8)
        if (np.bincount(l2.ravel(), minlength=n2 + 1)[1:] > 400).sum() >= 3:
            lob = lob2; break
        lob = lob2
    l2, n2 = ndimage.label(lob, S8)
    lidx, _ = biggest(l2, n2, 3)
    # order lobes: A = largest, then remaining by area (B middle/junction, C northern)
    for tag, li in zip("ABC", lidx):
        cy, cx = ndimage.center_of_mass(l2 == li)
        iid = f"LP-CARRAND-{tag}"
        marker(d, (cx, cy), f"{iid} — {LAKE_NAMES[iid]}", f, dot=(0, 90, 255))
        rep["lp"][iid] = [int(cx) * Q, int(cy) * Q, LAKE_NAMES[iid]]
    for i, li in enumerate(order[1:], start=2):
        cy, cx = ndimage.center_of_mass(llab == li)
        iid = f"LP-LAKE-{i:02d}"
        marker(d, (cx, cy), f"{iid} — {LAKE_NAMES[iid]}", f, dot=(0, 90, 255))
        rep["lp"][iid] = [int(cx) * Q, int(cy) * Q, LAKE_NAMES[iid]]
    flab, fn = ndimage.label(fj, S8)
    fidx, _ = biggest(flab, fn, 2)
    for tag, li in zip("AB", fidx):
        cy, cx = ndimage.center_of_mass(flab == li)
        marker(d, (cx, cy), f"LP-FJORD-{tag}", f, dot=(0, 200, 220))
        rep["lp"][f"LP-FJORD-{tag}"] = [int(cx) * Q, int(cy) * Q]

    st = json.loads((PROJECT / "ChatGPT/physical_model/outputs" / GEN /
                     "lp/intermediates/rf1/lp_rf1_stats.json").read_text(encoding="utf-8"))
    if st.get("falls_xy"):
        fx, fy = st["falls_xy"]
        marker(d, (fx / Q, fy / Q), "LP-FALLS-01", f, dot=(255, 140, 0), r=11, label_dy=36)
        rep["lp"]["LP-FALLS-01"] = [fx, fy]
    if rift.any():
        cy, cx = ndimage.center_of_mass(rift)
        marker(d, (cx, cy), "LP-RIFT — The Riftlands", f, dot=(150, 0, 200))
        rep["lp"]["LP-RIFT"] = [int(cx) * Q, int(cy) * Q]
    meta = json.loads(str(rz["_meta"]))
    for r in meta["ranges"]:
        k = r["range_id"]
        m = rid == k
        if not m.any():
            continue
        cy, cx = ndimage.center_of_mass(m)
        marker(d, (cx, cy), f"LP-R{k:02d}", fs, dot=(230, 40, 40), r=7)
        rep["lp"][f"LP-R{k:02d}"] = [int(cx) * Q, int(cy) * Q,
                                     f"width {r['width_in_stamps']} stamps"]
    d.rectangle([10, 10, 860, 118], fill=(255, 255, 255), outline=(0, 0, 0))
    d.text((20, 16), "LP gazetteer v2 (flat sheet) — names per R16-3; reply by ID to correct",
           font=fs, fill=(0, 0, 0))
    d.text((20, 44), "blue=lakes  cyan=fjords(R13)  yellow=your drawn channels  "
                     "orange=falls  purple=Riftlands basin  red=range outlines (R7)",
           font=font(20, False), fill=(0, 0, 0))
    d.text((20, 70), "Corruption extent per R16-2: full basin + ~1 mile seep. Check the "
                     "A/B/C lobe split matches Carrand/Wuran/Osul.",
           font=font(20, False), fill=(0, 0, 0))
    img.save(OUT / "plate_LP_gazetteer_v2.png")


# --------------------------------------------------------------- world plate
def plate_world(rep):
    Q = 3
    img = Image.open(WORLD_BASE).convert("RGB").reduce(Q)
    d = ImageDraw.Draw(img)
    f, fs, fi = font(30), font(24), font(20, False)

    an = np.asarray(Image.open(ANNOT).convert("RGB")).astype(np.int16)
    r, g, b = an[..., 0], an[..., 1], an[..., 2]

    # author's yellow line = Minith narrowest point (R16-4)
    yl = (r > 170) & (g > 140) & (b < 120)
    if yl.any():
        ys, xs = np.nonzero(yl)
        mx, my = float(xs.mean()), float(ys.mean())
    else:
        mx, my = 1370.0, 2177.0
    # author's red hotspot dot: most compact small red blob in the west window
    red = (r > 180) & (g < 90) & (b < 90)
    win = np.zeros_like(red); win[1800:2300, :700] = True
    rl, rn = ndimage.label(red & win, S8)
    ra = np.bincount(rl.ravel(), minlength=rn + 1); ra[0] = 0
    hx, hy = 308.0, 2030.0
    best = 0.0
    for i in range(1, rn + 1):
        if not 150 <= ra[i] <= 4000:
            continue
        ys, xs = np.nonzero(rl == i)
        fill = ra[i] / ((xs.max() - xs.min() + 1) * (ys.max() - ys.min() + 1))
        if fill > best:
            best, hx, hy = fill, float(xs.mean()), float(ys.mean())

    # magenta peninsula circles (R16-5)
    mag = (r > 190) & (g < 80) & (b > 190)
    mag = ndimage.binary_dilation(mag, S8, iterations=2)   # bridge stroke gaps
    ml, mn = ndimage.label(mag, S8)
    ma = np.bincount(ml.ravel(), minlength=mn + 1); ma[0] = 0
    pens = []
    for i in np.argsort(-ma)[:2]:
        ys, xs = np.nonzero(ml == i)
        pens.append((xs.min(), ys.min(), xs.max(), ys.max()))
    pens.sort(key=lambda t: t[1])          # northern first

    SC = 1 / Q
    pen_names = {"W-PEN-LP-N": "Angrathan Peninsula", "W-PEN-AU-S": "Fera Peninsula"}
    for (x0, y0, x1, y1), iid in zip(pens, ["W-PEN-LP-N", "W-PEN-AU-S"]):
        d.ellipse([x0 * SC, y0 * SC, x1 * SC, y1 * SC], outline=(235, 20, 240), width=4)
        d.text((x0 * SC + 8, y0 * SC + 8), f"{iid} — {pen_names[iid]}", font=fs,
               fill=(120, 0, 130), stroke_width=2, stroke_fill=(255, 255, 255))
        rep["world"][iid] = [int(x0), int(y0), int(x1), int(y1), pen_names[iid]]

    seas = [  # label anchors read from the author's annotation (R16-4)
        ("W-SEA-IRIDESCENT", "The Iridescent Sea (spans the north)", 2050, 330),
        ("W-OCN-JENTI", "Jenti Ocean (wraps map edge)", 420, 1180),
        ("W-OCN-RUNIRIC", "Runiric Ocean", 3137, 1464),
        ("W-OCN-GORAS", "The Endless Ocean / Goras Ocean", 5560, 2013),
        ("W-SEA-CYERAS", "The Great Southern Sea / Cyeras Sea", 5105, 3391),
        ("W-SEA-PALAN", "Palan Sea", 2399, 1669),
        ("W-SEA-LIBERA", "Libera Sea", 685, 2170),
        ("W-SEA-KUNIS", "Kunis Sea", 1900, 2214),
        ("W-SEA-HOLSEIN", "Holsein Sea", 3395, 2477),
    ]
    for iid, name, x, y in seas:
        marker(d, (x * SC, y * SC), f"{iid} — {name}", fs, dot=(30, 60, 200), r=8)
        rep["world"][iid] = [x, y, name]
    marker(d, (mx * SC, my * SC), "W-STRAIT-MINITH — Minith Strait (your yellow line)",
           fs, dot=(255, 220, 0), r=10, label_dy=-44)
    rep["world"]["W-STRAIT-MINITH"] = [int(mx), int(my)]
    marker(d, (hx * SC, hy * SC), "W-ISL-HOTSPOT — Titha (R15-5)", fs, dot=(255, 60, 0),
           r=10, label_dy=30)
    rep["world"]["W-ISL-HOTSPOT"] = [int(hx), int(hy), "Titha"]

    d.rectangle([10, 10, 1240, 78], fill=(255, 255, 255), outline=(0, 0, 0))
    d.text((20, 14), "World frame v2 — registration of your oceans-and-seas annotation "
                     "(R16-4/5).", font=fs, fill=(0, 0, 0))
    d.text((20, 46), "Markers echo your names and marks back for confirmation; circles are "
                     "naming regions, not borders. Correct anything by ID.",
           font=fi, fill=(0, 0, 0))
    img.save(OUT / "plate_WORLD_gazetteer_v3.png")


# -------------------------------------------------------------- anchor plate
def crop_tile(slug, bbox, pad, tile_h=430, ring=True):
    y0, y1, x0, x1 = bbox
    src = Image.open(REVIEW / ART[slug]).convert("RGB")
    Wn, Hn = src.size
    cy0, cx0 = max(0, y0 - pad), max(0, x0 - pad)
    cy1, cx1 = min(Hn, y1 + pad), min(Wn, x1 + pad)
    c = src.crop((cx0, cy0, cx1, cy1))
    w = int(c.width * tile_h / c.height)
    c = c.resize((w, tile_h))
    if ring:
        s = tile_h / (cy1 - cy0)
        dd = ImageDraw.Draw(c)
        dd.ellipse([(x0 - cx0) * s - 14, (y0 - cy0) * s - 14,
                    (x1 - cx0) * s + 14, (y1 - cy0) * s + 14],
                   outline=(230, 30, 30), width=4)
    return c


def bbox_of(mask):
    ys, xs = np.nonzero(mask)
    return int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())


def plate_anchor(rep):
    allr = []
    for j in RANGES.glob("*_ranges.json"):
        m = json.loads(j.read_text(encoding="utf-8"))
        for rr in m["ranges"]:
            allr.append((m["slug"], rr["range_id"], rr["width_in_stamps"], rr["poly_px"]))
    allr.sort(key=lambda t: -t[2])
    a_sl, a_id = allr[0][0], allr[0][1]
    mids = [t for t in allr if 2.8 <= t[2] <= 4.2]
    b_sl, b_id = mids[len(mids) // 2][0], mids[len(mids) // 2][1]
    smalls = [t for t in allr if t[2] <= 2.0] or [allr[-1]]
    c_sl, c_id = smalls[len(smalls) // 2][0], smalls[len(smalls) // 2][1]

    tiles, caps = [], []

    def add_range(tag, sl, rk, label):
        z = np.load(RANGES / f"{sl}_ranges.npz", allow_pickle=False)
        m = z["range_id"][::2, ::2] == rk
        bb = [v * 2 for v in bbox_of(m)]
        tiles.append(crop_tile(sl, bb, 120, ring=False))
        w = next(t[2] for t in allr if t[0] == sl and t[1] == rk)
        caps.append(f"ANCHOR-{tag}  {label}\n{sl} range {rk}  (width {w} stamps)")
        rep["anchor"][f"ANCHOR-{tag}"] = [sl, f"range {rk}", label]

    add_range("A", a_sl, a_id, "largest / most imposing range (confirmed rank 1)")
    add_range("B", b_sl, b_id, "ordinary major range (confirmed rank 2)")
    add_range("C", c_sl, c_id, "substantially smaller range (confirmed rank 3)")

    # ANCHOR-C2 (R17): the LP stamp cluster formerly shown as "dramatic lone" — the author
    # identified it as a MODEST RANGE. Kept as the modest-range rung of the ladder.
    z = np.load(RANGES / "lp_ranges.npz", allow_pickle=False)
    lone = z["lone_mnt"][::2, ::2]
    ll, ln = ndimage.label(lone, S8)
    areas = np.bincount(ll.ravel(), minlength=ln + 1); areas[0] = 0
    rmask = z["range_id"][::2, ::2] > 0
    dr = ndimage.distance_transform_edt(~rmask)
    far = ndimage.mean(dr, ll, np.arange(ln + 1))
    cand = [(i, areas[i], far[i]) for i in range(1, ln + 1) if areas[i] > 200]
    c2_i = max(cand, key=lambda t: t[1] * (1 + t[2] / dr.max()))[0]
    bb = [v * 2 for v in bbox_of(ll == c2_i)]
    tiles.append(crop_tile("lp", bb, 260))
    caps.append("ANCHOR-C2  modest range (author-identified, R17)\n"
                f"lp stamp cluster {c2_i} — uncircled, reads as a small range")
    rep["anchor"]["ANCHOR-C2"] = ["lp", f"lone cluster {c2_i}", "modest range (R17)"]

    # ANCHOR-D (R17): the author's yellow-circled dramatic lone mountain on Ela Tarëm,
    # registered at native (3484, 6783) => ela_tarem lone component containing that point.
    ze = np.load(RANGES / "ela_tarem_ranges.npz", allow_pickle=False)
    le = ze["lone_mnt"]
    lle, lne = ndimage.label(le, S8)
    d_lab = lle[6787, 3467]
    if d_lab == 0:                        # fallback: nearest component to the point
        ys, xs = np.nonzero(le)
        d_lab = lle[ys[np.argmin((ys - 6783) ** 2 + (xs - 3484) ** 2)],
                    xs[np.argmin((ys - 6783) ** 2 + (xs - 3484) ** 2)]]
    bb = bbox_of(lle == d_lab)
    tiles.append(crop_tile("ela_tarem", bb, 520))
    caps.append("ANCHOR-D  dramatic lone mountain (your yellow circle, R17)\n"
                f"ela_tarem lone component {d_lab}")
    rep["anchor"]["ANCHOR-D"] = ["ela_tarem", f"lone {d_lab}",
                                 "dramatic lone (author-circled)"]

    e_sorted = sorted(cand, key=lambda t: t[1])
    e_i = e_sorted[len(e_sorted) // 2][0]
    bb = [v * 2 for v in bbox_of(ll == e_i)]
    tiles.append(crop_tile("lp", bb, 260))
    caps.append(f"ANCHOR-E  modest lone mountain (confirmed)\nlp lone component {e_i}")
    rep["anchor"]["ANCHOR-E"] = ["lp", f"lone {e_i}", "modest lone mountain"]

    rf = load_resolved("kal_torith")
    hill = (rf["hill"] | rf["inner_foothills"])[::4, ::4]
    mnt = (rf["ranges"] | rf["lone"])[::4, ::4]
    dens = (ndimage.uniform_filter(hill.astype(np.float32), 120)
            - 3.0 * ndimage.uniform_filter(mnt.astype(np.float32), 120))
    hy, hx = np.unravel_index(np.argmax(dens), dens.shape)
    bb = [hy * 4 - 900, hy * 4 + 900, hx * 4 - 900, hx * 4 + 900]
    tiles.append(crop_tile("kal_torith", bb, 60, ring=False))
    caps.append("ANCHOR-F  typical rough country (confirmed)\nkal_torith hill field")
    rep["anchor"]["ANCHOR-F"] = ["kal_torith", "hill field", "rough country"]

    rlp = load_resolved("lp")
    pas = rlp["passes"]
    if pas.any():
        zlp = np.load(RANGES / "lp_ranges.npz", allow_pickle=False)
        rr2 = zlp["range_id"][::2, ::2] > 0
        drr = ndimage.distance_transform_edt(~rr2)
        pl, pn = ndimage.label(pas[::2, ::2], S8)
        pa = np.bincount(pl.ravel(), minlength=pn + 1)
        dmin = ndimage.minimum(drr, pl, np.arange(pn + 1))
        cand2 = [i for i in range(1, pn + 1) if pa[i] > 60]
        pk = min(cand2, key=lambda i: dmin[i])
        bb = [v * 2 for v in bbox_of(pl == pk)]
        tiles.append(crop_tile("lp", bb, 320))
        caps.append("ANCHOR-G  representative pass (authored)\nlp authored pass at a range")
        rep["anchor"]["ANCHOR-G"] = ["lp", "authored pass", "representative pass"]

    fs, fc = font(26), font(20, False)
    pad, cap_h = 16, 66
    W = max(max(t.width for t in tiles) + 2 * pad, 820)
    Hh = sum(t.height + cap_h + pad for t in tiles) + pad + 120
    sheet = Image.new("RGB", (W, Hh), (245, 240, 230))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 8), "Calibration anchor plate v3 (author corrections applied, R17)",
           font=font(30), fill=(0, 0, 0))
    d.text((pad, 46), "Ranges: A > B > C > C2(modest). Lones: D dramatic > E modest.\n"
                      "D is your yellow-circled Ela Tarem mountain. Confirm this final set.",
           font=fc, fill=(0, 0, 0))
    y = 120
    for t, c in zip(tiles, caps):
        sheet.paste(t, (pad, y))
        d.rectangle([pad, y, pad + t.width, y + t.height], outline=(0, 0, 0), width=2)
        d.text((pad + 4, y + t.height + 4), c, font=fs, fill=(0, 0, 0))
        y += t.height + cap_h + pad
    sheet.save(OUT / "plate_ANCHOR_calibration_v3.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plate", choices=["lp", "world", "anchor", "all"], default="all")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    PUB.mkdir(parents=True, exist_ok=True)
    rep = {"producer": Path(__file__).name, "date": str(date.today()),
           "authority": "R14-4 conventions; R15/R16 rulings; registration + proposals only",
           "lp": {}, "world": {}, "anchor": {}}
    made = []
    rpt = OUT / "plates_report.json"
    if rpt.exists():                       # merge partial runs instead of clobbering
        old = json.loads(rpt.read_text(encoding="utf-8"))
        for k in ("lp", "world", "anchor"):
            if not rep[k]:
                rep[k] = old.get(k, {})
    if a.plate in ("lp", "all"):
        plate_lp(rep); made.append("plate_LP_gazetteer_v2.png"); print("lp done")
    if a.plate in ("world", "all"):
        plate_world(rep); made.append("plate_WORLD_gazetteer_v3.png"); print("world done")
    if a.plate in ("anchor", "all"):
        plate_anchor(rep); made.append("plate_ANCHOR_calibration_v3.png"); print("anchor done")
    rpt.write_text(json.dumps(rep, indent=2), encoding="utf-8")
    for m in made:                          # publish copies (R16-6)
        shutil.copy2(OUT / m, PUB / m)
    print("PLATES_OK", OUT, "| published to", PUB)


if __name__ == "__main__":
    main()
