"""D3 decision plates (Claude advisory, 12 November 2026). Read-only rendering with PIL.

Inputs: FACTS.json + crops.npz from d3_facts_v1.py, and retained Earth windows (read only).
Writes one PNG per LP district class plus an overview plate and PLATES.json to --out.

Usage: python d3_plates_v1.py --root <project> --facts <facts out dir> --work <fresh> --out <fresh>
"""
import argparse
import hashlib
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

EARTH = {  # class -> (bank, source id, relative path, loader, status)
    "D09": ("A1 rolling dendritic plains", "nebraska_loess",
            "ChatGPT/world_model/evidence/LP_R04_20261025/trio_widened_readback_20261109/nebraska_loess.npz",
            "npz", "QUALIFIED bank (8 examples, 4 continents), author-confirmed mask"),
    "D15": ("E1 deep fjord coasts", "clyde_inlet_baffin",
            "ChatGPT/world_model/evidence/LP_R04_20261025/district_polar_cog_20261110/out/clyde_inlet_baffin.tif",
            "tif", "RAW bank (10 windows), none qualified"),
    "D01": ("M-ALP-GM glaciated massifs", "north_cascades",
            "ChatGPT/world_model/evidence/LP_R04_20261025/district_extra_cog_20261110/out/north_cascades.tif",
            "tif", "RAW bank (9 windows), none qualified"),
}
RAW_BANKS = {"D09": "A1 qualified; A2-A5 raw (7-9 windows each)", "D15": "E1-E3 raw (7-10 each)",
             "D01": "M-ALP-GM/MV/UP raw (7-9 each)"}
NO_BANK = {"D02": "collision family: proposed, not approved", "D05": "Appalachian/eroded uplands: proposed",
           "D06": "family placement unresolved", "D07": "I rift corridors: proposed",
           "D08": "C plateaus and canyons: proposed", "D11": "D piedmont and foothills: proposed",
           "D13": "H lake-rich lowlands: proposed", "D16": "F ordinary coasts: proposed",
           "D17": "G river-mouth and lake-margin: proposed"}
WATER_M = {"D15": 8.0}
# Authored-stroke overlaps per class (LP-b1 north-coast fjordland composition), from LP_COVERAGE_BINDING_2026-11-08.md.
AUTHORED = {"D01": 599, "D02": 0, "D05": 0, "D06": 0, "D07": 0, "D08": 171, "D09": 18440, "D11": 39,
            "D13": 1513, "D15": 21552, "D16": 1019, "D17": 1598}
STATUS_COLOR = {"qualified": (46, 140, 87), "raw": (222, 160, 40), "none": (190, 70, 70)}

W, H = 1800, 1120
PANEL = 400


def font(sz):
    for p in (os.path.join(os.environ.get("WINDIR", ""), "Fonts", "arial.ttf"),):
        if os.path.isfile(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def hillshade(z, dy_m, dx_m, az=315.0, alt=45.0):
    gy, gx = np.gradient(z.astype(np.float64), dy_m, dx_m)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    a, l = np.radians(az), np.radians(alt)
    hs = np.sin(l) * np.cos(slope) + np.cos(l) * np.sin(slope) * np.cos(a - aspect)
    return np.clip(hs, 0, 1)


def tint(z, lo, hi, water=None):
    t = np.clip((z - lo) / max(hi - lo, 1e-6), 0, 1)
    stops = np.array([[0.0, 70, 120, 60], [0.25, 150, 170, 90], [0.5, 200, 180, 120],
                      [0.75, 160, 120, 90], [1.0, 245, 245, 245]])
    rgb = np.stack([np.interp(t, stops[:, 0], stops[:, i]) for i in (1, 2, 3)], -1)
    if water is not None:
        rgb[water] = (120, 150, 185)
    return rgb


def shade_img(z, dy_m, dx_m, lo, hi, water=None):
    hs = hillshade(z, dy_m, dx_m)
    rgb = tint(z, lo, hi, water) * (0.35 + 0.65 * hs[..., None])
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


def slope_pct(z, dy_m, dx_m):
    gy, gx = np.gradient(z.astype(np.float64), dy_m, dx_m)
    s = np.degrees(np.arctan(np.hypot(gx, gy)))
    return float(np.percentile(s, 50)), float(np.percentile(s, 90))


def scalebar(d, x, y, km_per_px, f, km=None):
    if km is None:
        target = 0.3 * PANEL * km_per_px
        km = min((v for v in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000) if v >= target * 0.5), default=2000)
    px = km / km_per_px
    d.rectangle([x, y, x + px, y + 6], fill=(20, 20, 20))
    d.text((x, y + 9), f"{km:g} km", fill=(20, 20, 20), font=f)


def read_earth(root, spec):
    path = os.path.join(root, spec[2])
    if spec[3] == "npz":
        z = np.load(path)["height_m"].astype(np.float32)
        res = 25.0
    else:
        import rasterio
        with rasterio.open(path) as r:
            z = r.read(1).astype(np.float32)
            res = abs(r.transform.a)
            nd = r.nodata
        if nd is not None:
            z[z == nd] = np.nan
    n = int(round(52000.0 / res))
    cy, cx = z.shape[0] // 2, z.shape[1] // 2
    z = z[max(cy - n // 2, 0):cy + n // 2, max(cx - n // 2, 0):cx + n // 2]
    return z, res, path


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def class_status(c):
    if c == "D09":
        return "qualified"
    if c in RAW_BANKS:
        return "raw"
    return "none"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--facts", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    for dd in (a.work, a.out):
        os.makedirs(dd, exist_ok=False)
    facts = json.load(open(os.path.join(a.facts, "FACTS.json"), encoding="utf-8"))
    crops = np.load(os.path.join(a.facts, "crops.npz"))
    total = sum(v["legacy_area_km2_sum"] for v in facts["classes"].values())
    F1, F2, F3, F4 = font(30), font(20), font(16), font(14)
    record = {"facts_sha256": sha(os.path.join(a.facts, "FACTS.json")), "plates": {}, "earth": {}}

    # Overview plate.
    ov = crops["overview_elev"]
    blk = crops["overview_class_blk"]
    codes = facts["overview"]["class_codes"]
    inv = {v: k for k, v in codes.items()}
    stride = facts["overview"]["stride"]
    bp = 96
    hs = hillshade(np.where(ov > 0, ov, 0), 2000.0 * stride, 1800.0 * stride)
    rgb = np.full(ov.shape + (3,), (120, 150, 185), float)
    yy, xx = np.mgrid[0:ov.shape[0], 0:ov.shape[1]]
    by = np.clip((yy * stride) // bp, 0, blk.shape[0] - 1)
    bx = np.clip((xx * stride) // bp, 0, blk.shape[1] - 1)
    cb = blk[by, bx]
    land = ov > 0
    for code, c in inv.items():
        m = (cb == code) & land
        rgb[m] = STATUS_COLOR[class_status(c)]
    rgb[land & (cb == 0)] = (170, 170, 170)
    rgb = rgb * (0.45 + 0.55 * hs[..., None])
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    img.thumbnail((1100, 1000))
    canvas = Image.new("RGB", (W, H), (250, 250, 247))
    d = ImageDraw.Draw(canvas)
    d.text((30, 20), "D3 overview: LP district classes by Earth-bank status", fill=(10, 10, 10), font=F1)
    d.text((30, 60), "Parent: accepted LP sheet candidate (F80, drainage_integrity_20261001_c2_lp), native cells about "
           "2 km. Districts: LP districts v9 (105 instances, 12 classes).", fill=(40, 40, 40), font=F3)
    canvas.paste(img, (30, 95))
    x0 = 30 + img.width + 30
    y = 100
    d.text((x0, y), "Legend", fill=(10, 10, 10), font=F2); y += 34
    for k, lab in (("qualified", "Qualified Earth bank (A1 only; 1 instance bound: LP-E024)"),
                   ("raw", "Raw Earth bank collected, not qualified"), ("none", "No Earth bank approved or collected")):
        d.rectangle([x0, y, x0 + 22, y + 22], fill=STATUS_COLOR[k]); d.text((x0 + 32, y + 2), lab, fill=(10, 10, 10), font=F3); y += 32
    d.rectangle([x0, y, x0 + 22, y + 22], fill=(170, 170, 170)); d.text((x0 + 32, y + 2), "Land outside district blocks", fill=(10, 10, 10), font=F3); y += 50
    d.text((x0, y), "Class        inst.  area M km2  share  bank", fill=(10, 10, 10), font=F3); y += 26
    for c in sorted(facts["classes"], key=lambda k: -facts["classes"][k]["legacy_area_km2_sum"]):
        v = facts["classes"][c]
        st = class_status(c)
        d.rectangle([x0, y + 3, x0 + 12, y + 15], fill=STATUS_COLOR[st])
        d.text((x0 + 18, y), f"{c} {v['name'][:24]:<24} {v['instances']:>3}  {v['legacy_area_km2_sum']/1e6:6.2f}  "
               f"{100*v['legacy_area_km2_sum']/total:5.1f}%", fill=(10, 10, 10), font=F4); y += 22
    y += 14
    shares = {k: sum(v["legacy_area_km2_sum"] for c, v in facts["classes"].items() if class_status(c) == k) / total
              for k in STATUS_COLOR}
    d.text((x0, y), f"Area by status: qualified-class {100*shares['qualified']:.1f}% (but only LP-E024 is bound),",
           fill=(10, 10, 10), font=F3); y += 22
    d.text((x0, y), f"raw-bank classes {100*shares['raw']:.1f}%, no-bank classes {100*shares['none']:.1f}%.",
           fill=(10, 10, 10), font=F3); y += 34
    d.text((x0, y), "Question: which branch of the D3 decision tree should", fill=(140, 30, 30), font=F2); y += 26
    d.text((x0, y), "each status group take for the first LP test plate?", fill=(140, 30, 30), font=F2)
    canvas.save(os.path.join(a.out, "D3_00_overview.png"))
    record["plates"]["overview"] = {"file": "D3_00_overview.png", "status_area_share": shares}

    # Per-class plates.
    order = sorted(facts["classes"], key=lambda k: -facts["classes"][k]["legacy_area_km2_sum"])
    for i, c in enumerate(order, 1):
        v = facts["classes"][c]
        rep = v["representative"]
        st = class_status(c)
        canvas = Image.new("RGB", (W, H), (250, 250, 247))
        d = ImageDraw.Draw(canvas)
        d.rectangle([0, 0, W, 8], fill=STATUS_COLOR[st])
        d.text((30, 20), f"D3 plate {i:02d}: {c} {v['name']}  ({v['instances']} LP instances, "
               f"{v['legacy_area_km2_sum']/1e6:.2f} M km2, {100*v['legacy_area_km2_sum']/total:.1f}% of LP district area)",
               fill=(10, 10, 10), font=F2)
        lat, lon = rep["interior_lat_lon"]
        d.text((30, 50), f"Representative instance {rep['id']} (largest of the class); interior point {lat:.2f} N, "
               f"{lon:.2f} E (Cëaroi sheet coordinates). Hillshade azimuth 315, altitude 45, no vertical exaggeration.",
               fill=(40, 40, 40), font=F3)
        top = 90
        # Panel A: locator.
        mloc = (crops["overview_class_blk"] == codes[c])
        ovA = crops["overview_elev"]
        yyA, xxA = np.mgrid[0:ovA.shape[0], 0:ovA.shape[1]]
        mm = mloc[np.clip((yyA * stride) // bp, 0, mloc.shape[0] - 1), np.clip((xxA * stride) // bp, 0, mloc.shape[1] - 1)]
        rgbA = np.where((ovA > 0)[..., None], np.array([200, 200, 195.0]), np.array([150, 175, 205.0]))
        rgbA[mm & (ovA > 0)] = STATUS_COLOR[st]
        imA = Image.fromarray(rgbA.astype(np.uint8)); imA.thumbnail((PANEL, PANEL))
        dA = ImageDraw.Draw(imA)
        sy_, sx_ = imA.height / ovA.shape[0], imA.width / ovA.shape[1]
        ry, rx = rep["interior_px"][0] / stride * sy_, rep["interior_px"][1] / stride * sx_
        dA.ellipse([rx - 6, ry - 6, rx + 6, ry + 6], outline=(0, 0, 0), width=2)
        canvas.paste(imA, (30, top + 30))
        d.text((30, top), "A. Locator: all instances of this class on LP", fill=(10, 10, 10), font=F3)
        # Panel B: context window around representative.
        ctx = crops[c + "_ctx"]; msk = crops[c + "_ctxmask"]
        sy, sx = rep["native_step_km"]
        st_ = rep["ctx_stride"]
        land = ctx > 0
        lo, hi = (np.percentile(ctx[land], 2), np.percentile(ctx[land], 98)) if land.any() else (0, 1)
        imB = shade_img(np.where(land, ctx, 0), sy * 1000 * st_, sx * 1000 * st_, lo, hi, ~land)
        ob = np.zeros(msk.shape, bool)
        ob[1:-1, 1:-1] = msk[1:-1, 1:-1] & ~(msk[:-2, 1:-1] & msk[2:, 1:-1] & msk[1:-1, :-2] & msk[1:-1, 2:])
        arrB = np.array(imB); arrB[ob[:arrB.shape[0], :arrB.shape[1]]] = (0, 0, 0); imB = Image.fromarray(arrB)
        scaleB = PANEL / max(imB.width, imB.height)
        imB = imB.resize((max(1, int(imB.width * scaleB)), max(1, int(imB.height * scaleB))), Image.BILINEAR)
        canvas.paste(imB, (30 + PANEL + 40, top + 30))
        d.text((30 + PANEL + 40, top), "B. Parent surface around the instance (outline)", fill=(10, 10, 10), font=F3)
        scalebar(d, 30 + PANEL + 40, top + 40 + imB.height, sx * st_ / scaleB, F4)
        # Panel C: parent 52 km at native cells.
        win = crops[c + "_win52"]
        landw = win > 0
        loC, hiC = (np.nanmin(win[landw]), np.nanmax(win[landw])) if landw.any() else (0, 1)
        imC = shade_img(np.where(landw, win, 0), sy * 1000, sx * 1000, loC, hiC, ~landw)
        imC = imC.resize((PANEL, PANEL), Image.NEAREST)
        xC = 30 + 2 * (PANEL + 40)
        canvas.paste(imC, (xC, top + 30))
        d.text((xC, top), "C. Parent, 52 x 52 km at its native cells", fill=(10, 10, 10), font=F3)
        scalebar(d, xC, top + 40 + PANEL, 52.0 / PANEL, F4, km=10)
        p_s50, p_s90 = slope_pct(win, sy * 1000, sx * 1000)
        # Panel D: Earth example or placeholder.
        xD = 30 + 3 * (PANEL + 40)
        if c in EARTH:
            z, res, path = read_earth(a.root, EARTH[c])
            wthr = WATER_M.get(c, 0.5)
            ok = np.isfinite(z)
            zf = np.where(ok, z, np.nanmedian(z))
            e_s50, e_s90 = slope_pct(zf, res, res)
            gy_, gx_ = np.gradient(zf.astype(np.float64), res, res)
            sl_ = np.degrees(np.arctan(np.hypot(gx_, gy_)))
            lm_ = ok & (zf > wthr)
            if lm_.any():
                e_s50, e_s90 = float(np.percentile(sl_[lm_], 50)), float(np.percentile(sl_[lm_], 90))
            k = max(1, int(round(zf.shape[0] / PANEL)))
            wat = (~ok) | (zf <= wthr)
            landz = z[ok & ~wat] if (ok & ~wat).any() else zf.ravel()
            imD = shade_img(np.where(wat, 0, zf), res, res, np.percentile(landz, 2), np.percentile(landz, 98), wat)
            imD = imD.resize((PANEL, PANEL), Image.LANCZOS)
            canvas.paste(imD, (xD, top + 30))
            d.text((xD, top), f"D. Earth: {EARTH[c][1]} ({EARTH[c][0]})", fill=(10, 10, 10), font=F3)
            d.text((xD + 90, top + 42 + PANEL), f"{res:g} m data, 52 x 52 km, relative tint, water blue (<= {wthr:g} m)", fill=(60, 60, 60), font=F4)
            scalebar(d, xD, top + 40 + PANEL, 52.0 / PANEL, F4, km=10)
            record["earth"][c] = {"source": EARTH[c][1], "path": EARTH[c][2], "sha256": sha(path),
                                  "res_m": res, "valid_fraction": float(ok.mean()),
                                  "slope_deg_p50": e_s50, "slope_deg_p90": e_s90}
            earth_line = (f"Earth {EARTH[c][1]} at {res:g} m: slope p50 {e_s50:.2f} deg, p90 {e_s90:.2f} deg. "
                          f"(cells above {wthr:g} m only). Bank status: {EARTH[c][4]}." +
                          (" ArcticDEM surface heights put the fjord water at about 3-5 m (datum not converted); "
                           "the 8 m display threshold is a plate convention, not a qualified mask." if c == "D15" else ""))
        else:
            d.rectangle([xD, top + 30, xD + PANEL, top + 30 + PANEL], outline=(150, 60, 60), width=3)
            d.text((xD + 20, top + 160), "No Earth bank for this class.", fill=(150, 60, 60), font=F2)
            d.text((xD + 20, top + 195), NO_BANK.get(c, ""), fill=(80, 80, 80), font=F3)
            d.text((xD, top), "D. Earth example", fill=(10, 10, 10), font=F3)
            earth_line = f"No Earth bank: {NO_BANK.get(c, '')}."
        # Facts.
        y = top + PANEL + 90
        e = v["parent_land_elev_m"]; s = v["parent_slope_deg_native"]
        ids = v['instance_ids']
        id_lines = [", ".join(ids[k:k + 18]) for k in range(0, len(ids), 18)]
        lines = [("Instances: " if k == 0 else "   ") + t for k, t in enumerate(id_lines)] + [
            f"Bank binding: {len(v['bank_bound_instances'])} of {v['instances']} instances bound to a bank; "
            f"{v['needs_binding_instances']} marked needs_binding in manifest v6. Bank state: {RAW_BANKS.get(c, NO_BANK.get(c, ''))}.",
            f"Parent land elevation over all instances: p5 {e['p5']:.0f} m, p50 {e['p50']:.0f} m, p95 {e['p95']:.0f} m. "
            f"Parent slope at native spacing: p50 {s['p50']:.2f} deg, p90 {s['p90']:.2f} deg.",
            f"Panel C window slope (native, about {sy:.2f} x {sx:.2f} km cells): p50 {p_s50:.2f} deg, p90 {p_s90:.2f} deg. "
            f"Each native cell becomes about {sy*sx/0.0025:,.0f} cells at 50 m.",
            earth_line,
            f"Authored strokes intersecting this class (LP-b1 composition, bounding-box count): {AUTHORED.get(c, 0):,}. "
            "Authored features stay fixed under every branch.",
        ]
        if c == "D13":
            lines.append("Note: LP-E037 is the Carrand lakes region; 71% of its cells sit at the 85 m lake surface, so panel C and the "
                         "zero slopes are lake water above sea level, not flat land. Lake beds are a separate L8 product.")
        import textwrap
        for ln in lines:
            for part in textwrap.wrap(ln, 175) or [""]:
                d.text((30, y), part, fill=(20, 20, 20), font=F3); y += 24
        y += 10
        q = {"qualified": "Question: carve this class Earth-informed now (bind each D09 instance to A1-A5 first), "
                          "or treat unbound D09 instances like the raw-bank branch?",
             "raw": "Question: qualify this class's raw bank before the plate (branch 2a), plate now with labelled fill and "
                    "re-carve later (2b), or borrow a nearby qualified envelope (2c)?",
             "none": "Question: labelled fill from parent and neighbours (3a), approve and collect a bank first (3b), "
                     "or leave this class at parent detail on the first plate (3c)?"}[st]
        d.text((30, y), q, fill=(140, 30, 30), font=F2)
        name = f"D3_{i:02d}_{c}.png"
        canvas.save(os.path.join(a.out, name))
        record["plates"][c] = {"file": name, "status": st, "panel_c_slope_p50_p90": [p_s50, p_s90]}
    for fn in sorted(os.listdir(a.out)):
        if fn.endswith(".png"):
            record["plates"].setdefault("_hashes", {})[fn] = sha(os.path.join(a.out, fn))
    with open(os.path.join(a.out, "PLATES.json"), "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2); f.write("\n")
    print("ok")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        out = sys.argv[sys.argv.index("--out") + 1]
        if os.path.isdir(out):
            with open(os.path.join(out, "ERROR.txt"), "w", encoding="utf-8") as f:
                f.write(traceback.format_exc())
        raise
