"""Gazetteer & calibration review plates (S6 Phase A, R14-4 conventions).

Generates numbered author-review plates:
  --plate lp      LP gazetteer: lakes (Carrand lobes), fjords, falls, rift, ranges, drain
  --plate world   World frame: continents, Minith strait candidate, seas (provisional),
                  hotspot island (R15-5), peninsula candidate
  --plate anchor  Calibration anchor set: 7 crops (ANCHOR-A..G), provisionally ranked

IDs match AUTHOR_GAZETTEER_TABLES.md. Markers are proposals for the author to confirm,
rename or correct by ID (R14-4); nothing here adopts an interpretation.

Diagnostic/review only: writes PNG plates + a JSON report into a NEW run directory.
"""
import argparse, json, sys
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
REFIT = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918"
WORLD_LAND = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
GEN = "inner_foothills_v4_20260918_01"
OUT = PROJECT / "v3_new_world/modeling/intermediates/rf1/plates_20260919_v1"

ART = {  # slug -> source art (no grid) in Review/
    "lp": "Lishan and Palantine V2 no grid.png",
    "alturasia": "Altruëasia v2 no grid.png",
    "arisca_ulthwain": "Arisca and ulthwain no Grid.png",
    "ela_tarem": None, "karas_guran": None, "kal_torith": None,
    "kal_ushar": None, "kethara": None, "maris": "Maris no grid.png",
    "sironia": "Sironia No grid.png", "polnaria": "Polnaria V2.png",
}
KEY = {"ela_tarem": "ela", "karas_guran": "karas", "kal_torith": "torith",
       "kal_ushar": "ushar", "kethara": "kethara"}
S8 = np.ones((3, 3), bool)


def art_path(slug):
    if ART.get(slug):
        return REVIEW / ART[slug]
    k = KEY[slug]
    cands = [p for p in REVIEW.glob("*.png")
             if k.lower() in p.name.lower() and "grid" in p.name.lower()
             and "no grid" in p.name.lower() and "hill" not in p.name.lower()]
    if not cands:
        cands = [p for p in REVIEW.glob("*.png") if k.lower() in p.name.lower()]
    return sorted(cands, key=lambda p: len(p.name))[0]


def font(sz, bold=True):
    name = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(f"C:/Windows/Fonts/{name}", sz)


def marker(d, xy, text, f, fill=(255, 255, 255), edge=(0, 0, 0), r=9,
           dot=(220, 30, 30), label_dy=0):
    x, y = xy
    d.ellipse([x - r, y - r, x + r, y + r], fill=dot, outline=edge, width=2)
    tb = d.textbbox((0, 0), text, font=f)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    W, Hh = d.im.size if hasattr(d, "im") else (10 ** 9, 10 ** 9)
    bx, by = x + r + 4, y - th / 2 - 4 + label_dy
    if bx + tw + 6 > W:                     # label would clip: flip to the left side
        bx = x - r - 10 - tw
    by = min(max(2, by), Hh - th - 12)
    d.rectangle([bx - 3, by - 2, bx + tw + 5, by + th + 8], fill=(255, 255, 255, 230),
                outline=edge, width=1)
    d.text((bx, by), text, font=f, fill=(0, 0, 0))


def outline(mask):
    er = ndimage.binary_erosion(mask, S8, border_value=1)
    return mask & ~er


def load_resolved(slug):
    return np.load(PROJECT / "ChatGPT/physical_model/outputs" / GEN / slug /
                   "resolved_fields.npz", allow_pickle=False)


def biggest(lab, n, k=1):
    a = np.bincount(lab.ravel(), minlength=n + 1); a[0] = 0
    return np.argsort(-a)[:k], a


# ------------------------------------------------------------------ LP plate
def plate_lp(rep):
    Q = 4                                    # native -> plate downscale
    img = Image.open(REVIEW / ART["lp"]).convert("RGB").reduce(Q)
    W, Hh = img.size
    rf = load_resolved("lp")
    lakes, rift, drain = rf["lakes"][::Q, ::Q], rf["rift"][::Q, ::Q], rf["drain"][::Q, ::Q]
    with np.load(FJORD, allow_pickle=False) as o:
        fj = o["fjord"][::Q, ::Q]
    lakes = lakes & ~fj
    rz = np.load(RANGES / "lp_ranges.npz", allow_pickle=False)
    rid = rz["range_id"][::Q, ::Q]

    ov = np.zeros((Hh, W, 4), np.uint8)      # tint overlay
    ov[drain] = (255, 210, 0, 170)           # author's drawn channels, yellow
    ov[outline(rift)] = (150, 0, 200, 255)
    for k in range(1, rid.max() + 1):
        ov[outline(rid == k)] = (230, 40, 40, 255)
    ov[outline(lakes)] = (0, 90, 255, 255)
    ov[outline(fj)] = (0, 200, 220, 255)
    img = Image.alpha_composite(img.convert("RGBA"), Image.fromarray(ov)).convert("RGB")
    d = ImageDraw.Draw(img)
    f, fs = font(30), font(22)

    # lakes: 5 bodies by size; body 1 = Carrand system -> 3 lobes by erosion split
    llab, ln = ndimage.label(lakes, S8)
    order, areas = biggest(llab, ln, 5)
    body1 = llab == order[0]
    lob = body1.copy(); it = 0
    while it < 60:
        lob2 = ndimage.binary_erosion(lob, S8)
        l2, n2 = ndimage.label(lob2, S8)
        big = (np.bincount(l2.ravel(), minlength=n2 + 1)[1:] > 400).sum()
        if big >= 3:
            lob, (l2, n2) = lob2, (l2, n2); break
        lob = lob2; it += 1
    l2, n2 = ndimage.label(lob, S8)
    lidx, _ = biggest(l2, n2, 3)
    for tag, li in zip("ABC", lidx):
        cy, cx = ndimage.center_of_mass(l2 == li)
        marker(d, (cx, cy), f"LP-CARRAND-{tag}", f, dot=(0, 90, 255))
        rep["lp"][f"LP-CARRAND-{tag}"] = [int(cx) * Q, int(cy) * Q]
    for i, li in enumerate(order[1:], start=2):
        cy, cx = ndimage.center_of_mass(llab == li)
        marker(d, (cx, cy), f"LP-LAKE-{i:02d}", f, dot=(0, 90, 255))
        rep["lp"][f"LP-LAKE-{i:02d}"] = [int(cx) * Q, int(cy) * Q]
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
        marker(d, (fx / Q, fy / Q), "LP-FALLS-01", f, dot=(255, 140, 0), r=11,
               label_dy=36)
        rep["lp"]["LP-FALLS-01"] = [fx, fy]
    if rift.any():
        cy, cx = ndimage.center_of_mass(rift)
        marker(d, (cx, cy), "LP-RIFT", f, dot=(150, 0, 200))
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
    d.rectangle([10, 10, 760, 118], fill=(255, 255, 255, 235), outline=(0, 0, 0))
    d.text((20, 16), "LP gazetteer plate — reply by ID (AUTHOR_GAZETTEER_TABLES.md)",
           font=fs, fill=(0, 0, 0))
    d.text((20, 44), "blue=lakes  cyan=fjords(R13)  yellow=your drawn channels  "
                     "orange=falls  purple=Riftlands  red=range outlines (R7 circles)",
           font=font(20, False), fill=(0, 0, 0))
    d.text((20, 70), "CARRAND-A/B/C are the three-lobe split of the largest body (R15-2):"
                     " please name the lobes / correct the split.",
           font=font(20, False), fill=(0, 0, 0))
    img.save(OUT / "plate_LP_gazetteer.png")


# --------------------------------------------------------------- world plate
def placed_land(slug):
    import c1_registration_review_v1 as geom
    from connected_components_v2 import components
    geom.components = components
    t = json.loads((REFIT / slug / "candidate_transform.json").read_text(encoding="utf-8"))
    tr = geom.Transform(tuple(t["source_shape"]), tuple(t["reduced_shape"]), t["reflect"],
                        t["rotation_deg"], tuple(t["crop_yxyx"]), tuple(t["scaled_shape"]),
                        tuple(t["offset_yx"]), tuple(t["world_shape"]), t["nominal_scale"])
    with np.load(PROJECT / "ChatGPT/physical_model/outputs" / GEN / slug /
                 "resolved_fields.npz", allow_pickle=False) as z:
        return tr.apply(z["land"])


def plate_world(rep):
    Q = 3
    img = Image.open(REVIEW / "Cëaroi New World Map no grid.png").convert("RGB").reduce(Q)
    d = ImageDraw.Draw(img)
    f, fs, fi = font(34), font(24), font(22, False)
    world = np.load(WORLD_LAND, allow_pickle=False)
    Hr, Wr = world.shape
    SC = 8192 / Wr / Q                      # red8 -> plate

    slugs = sorted(p.name for p in REFIT.iterdir()
                   if p.is_dir() and (p / "candidate_transform.json").exists())
    cent = {}
    lp_m = ua_m = None
    for s in slugs:
        m = placed_land(s)
        cy, cx = ndimage.center_of_mass(m)
        cent[s] = (cx, cy)
        if s == "lp":
            lp_m = m
        if s == "arisca_ulthwain":
            ua_m = m
        d.text((cx * SC - 40, cy * SC - 14), s.replace("_", " ").upper(), font=fs,
               fill=(40, 20, 0), stroke_width=2, stroke_fill=(255, 255, 255))

    ocean = ~world
    dlp = ndimage.distance_transform_edt(~lp_m)
    dua = ndimage.distance_transform_edt(~ua_m)

    def snap_water(x, y):
        x = int(np.clip(x, 0, Wr - 1)); y = int(np.clip(y, 0, Hr - 1))
        if ocean[y, x]:
            return x, y
        oy, ox = np.nonzero(ocean)
        i = np.argmin((ox - x) ** 2 + (oy - y) ** 2)
        return int(ox[i]), int(oy[i])

    # Libera: the enclosed sea BETWEEN LP and UA (R14-2); largest water component
    # near both landmasses.
    between = ocean & (dlp < 60) & (dua < 60)
    bl, bn = ndimage.label(between, S8)
    bidx, _ = biggest(bl, bn, 1)
    lib = bl == bidx[0]
    ly_, lx_ = ndimage.center_of_mass(lib)
    lx, ly = int(lx_), int(ly_)

    # Minith strait: the easternmost narrow LP-UA crossing inside/east of Libera
    # (Kunis lies east of Libera through the channel, R15-3).
    narrow = lib & (dlp + dua <= (dlp + dua)[lib].min() + 8)
    ny_, nx_ = np.nonzero(narrow)
    east = nx_ > np.percentile(nx_, 80)
    if east.any():
        sy, sx = int(np.mean(ny_[east])), int(np.mean(nx_[east]))
    else:
        sy, sx = int(np.mean(ny_)), int(np.mean(nx_))
    marker(d, (sx * SC, sy * SC), "W-STRAIT-MINITH? (R15-3 fixed open — confirm spot)",
           fs, dot=(0, 200, 220), r=10, label_dy=-58)
    rep["world"]["W-STRAIT-MINITH_red8"] = [int(sx), int(sy)]

    land_gap = np.where(world, dlp + dua, np.inf)
    py, px = np.unravel_index(np.argmin(land_gap), land_gap.shape)
    marker(d, (px * SC, py * SC), "W-PEN-01? (connecting peninsula — confirm)",
           fs, dot=(160, 120, 40), r=8, label_dy=-44)
    rep["world"]["W-PEN-01_red8"] = [int(px), int(py)]

    kx, ky = snap_water(sx + 60, sy)
    # Jenti: open ocean WEST of LP/UA (wraps toward Ela Tarem / Sironia).
    lu_x = np.nonzero(lp_m.any(0) | ua_m.any(0))[0]
    jx = int((lu_x.min() - 55) % Wr)
    jy = int((cent["lp"][1] + cent["arisca_ulthwain"][1]) / 2)
    jx, jy = snap_water(jx, jy)
    for xid, (x, y), dy in [("W-SEA-LIBERA?", (lx, ly), 0),
                            ("W-SEA-KUNIS?", (kx, ky), 28),
                            ("W-OCN-JENTI?", (jx, jy), 0)]:
        marker(d, (x * SC, y * SC), xid + " (provisional — confirm/correct)", fs,
               dot=(30, 60, 200), r=9, label_dy=dy)
        rep["world"][xid + "_red8"] = [int(x), int(y)]

    # hotspot island, 5S 13E (R15-5); world map spans +-84.375 lat, 0..360E left->right
    hx = int(13.0 / 360.0 * Wr)
    hy = int((84.375 - (-5.0)) / 168.75 * Hr)
    lab, n = ndimage.label(world, S8)
    a = np.bincount(lab.ravel(), minlength=n + 1); a[0] = 0
    win = lab[max(0, hy - 25):hy + 25, max(0, hx - 25):hx + 25]
    ids = [i for i in np.unique(win) if i and a[i] < 400]
    if ids:
        best = min(ids, key=lambda i: a[i] * 0 + abs(
            ndimage.center_of_mass(lab == i)[1] - hx))
        cy, cx = ndimage.center_of_mass(lab == best)
        hx, hy = cx, cy
        note = "snapped to island"
    else:
        note = "raw 5S 13E — no small island within window, confirm position"
    marker(d, (hx * SC, hy * SC), "W-ISL-HOTSPOT (R15-5, 5S 13E)", fs,
           dot=(255, 60, 0), r=10)
    rep["world"]["W-ISL-HOTSPOT_red8"] = [int(hx), int(hy), note]

    d.rectangle([10, 10, 1180, 96], fill=(255, 255, 255), outline=(0, 0, 0))
    d.text((20, 16), "World frame plate — sea/ocean markers are PROVISIONAL placements "
                     "from R14-2 relative geography.", font=fs, fill=(0, 0, 0))
    d.text((20, 52), "Confirm, move (describe or mark on this image), or rename by ID. "
                     "Strait/peninsula are computed candidates (narrowest LP-UA crossing).",
           font=fi, fill=(0, 0, 0))
    img.save(OUT / "plate_WORLD_gazetteer.png")


# -------------------------------------------------------------- anchor plate
def crop_tile(slug, bbox, pad, tile_h=430, ring=True):
    y0, y1, x0, x1 = bbox
    src = Image.open(art_path(slug)).convert("RGB")
    Wn, Hn = src.size
    cy0, cx0 = max(0, y0 - pad), max(0, x0 - pad)
    cy1, cx1 = min(Hn, y1 + pad), min(Wn, x1 + pad)
    c = src.crop((cx0, cy0, cx1, cy1))
    w = int(c.width * tile_h / c.height)
    c = c.resize((w, tile_h))
    if ring:                               # circle the intended feature
        s = tile_h / (cy1 - cy0)
        d = ImageDraw.Draw(c)
        d.ellipse([(x0 - cx0) * s - 14, (y0 - cy0) * s - 14,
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
        for r in m["ranges"]:
            allr.append((m["slug"], r["range_id"], r["width_in_stamps"], r["poly_px"]))
    allr.sort(key=lambda t: -t[2])
    a_sl, a_id = allr[0][0], allr[0][1]                       # largest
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

    add_range("A", a_sl, a_id, "largest / most imposing range (proposed rank 1)")
    add_range("B", b_sl, b_id, "ordinary major range (proposed rank 2)")
    add_range("C", c_sl, c_id, "substantially smaller range (proposed rank 3)")

    z = np.load(RANGES / "lp_ranges.npz", allow_pickle=False)
    lone = z["lone_mnt"][::2, ::2]
    rmask = z["range_id"][::2, ::2] > 0
    dr = ndimage.distance_transform_edt(~rmask)
    ll, ln = ndimage.label(lone, S8)
    areas = np.bincount(ll.ravel(), minlength=ln + 1); areas[0] = 0
    far = ndimage.mean(dr, ll, np.arange(ln + 1))
    cand = [(i, areas[i], far[i]) for i in range(1, ln + 1) if areas[i] > 200]
    d_i = max(cand, key=lambda t: t[1] * (1 + t[2] / dr.max()))[0]
    e_sorted = sorted(cand, key=lambda t: t[1])
    e_i = e_sorted[len(e_sorted) // 2][0]
    for tag, i, label in [("D", d_i, "dramatic lone mountain (rank 4)"),
                          ("E", e_i, "modest lone mountain (rank 5)")]:
        bb = [v * 2 for v in bbox_of(ll == i)]
        tiles.append(crop_tile("lp", bb, 260))
        caps.append(f"ANCHOR-{tag}  {label}\nlp lone component {i}")
        rep["anchor"][f"ANCHOR-{tag}"] = ["lp", f"lone {i}", label]

    rf = load_resolved("kal_torith")
    hill = (rf["hill"] | rf["inner_foothills"])[::4, ::4]
    mnt = (rf["ranges"] | rf["lone"])[::4, ::4]
    dens = (ndimage.uniform_filter(hill.astype(np.float32), 120)
            - 3.0 * ndimage.uniform_filter(mnt.astype(np.float32), 120))
    hy, hx = np.unravel_index(np.argmax(dens), dens.shape)
    bb = [hy * 4 - 900, hy * 4 + 900, hx * 4 - 900, hx * 4 + 900]
    tiles.append(crop_tile("kal_torith", bb, 60, ring=False))
    caps.append("ANCHOR-F  typical rough country (rank 6)\nkal_torith hill field")
    rep["anchor"]["ANCHOR-F"] = ["kal_torith", "hill field", "rough country"]

    rlp = load_resolved("lp")
    pas = rlp["passes"]
    if pas.any():
        # pick the authored pass closest to a red-circle range, not the largest blob
        zlp = np.load(RANGES / "lp_ranges.npz", allow_pickle=False)
        rr = zlp["range_id"][::2, ::2] > 0
        drr = ndimage.distance_transform_edt(~rr)
        pl, pn = ndimage.label(pas[::2, ::2], S8)
        pa = np.bincount(pl.ravel(), minlength=pn + 1)
        dmin = ndimage.minimum(drr, pl, np.arange(pn + 1))
        cand = [i for i in range(1, pn + 1) if pa[i] > 60]
        pk = min(cand, key=lambda i: dmin[i])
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
    d.text((pad, 8), "Calibration anchor plate (ADQ-2, R14-3)", font=font(30), fill=(0, 0, 0))
    d.text((pad, 46), "Confirm or reorder ranks 1-6 (+the pass); add property-specific\n"
                      "comparisons if useful. Your ordinal answer drives the height fit.",
           font=fc, fill=(0, 0, 0))
    y = 120
    for t, c in zip(tiles, caps):
        sheet.paste(t, (pad, y))
        d.rectangle([pad, y, pad + t.width, y + t.height], outline=(0, 0, 0), width=2)
        d.text((pad + 4, y + t.height + 4), c, font=fs, fill=(0, 0, 0))
        y += t.height + cap_h + pad
    sheet.save(OUT / "plate_ANCHOR_calibration.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plate", choices=["lp", "world", "anchor", "all"], default="all")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    rep = {"producer": Path(__file__).name, "date": str(date.today()),
           "authority": "R14-4 conventions; R15 rulings; proposals only, adopts nothing",
           "lp": {}, "world": {}, "anchor": {}}
    if a.plate in ("lp", "all"):
        plate_lp(rep)
        print("lp plate done")
    if a.plate in ("world", "all"):
        plate_world(rep)
        print("world plate done")
    if a.plate in ("anchor", "all"):
        plate_anchor(rep)
        print("anchor plate done")
    (OUT / "plates_report.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
    print("PLATES_OK", OUT)


if __name__ == "__main__":
    main()
