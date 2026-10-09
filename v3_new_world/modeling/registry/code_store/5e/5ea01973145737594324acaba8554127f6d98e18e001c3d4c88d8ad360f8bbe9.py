"""agent_F: the v20 plate -- a plain-kept island (v17's recipe) beside a contract island of the same size bin on the same
sheet: record | v20 field -> Stage D v27, native cells 1:1, fixed light, and an E-W transect through each island's
centroid. Untracked scratch.

    python plate_v20.py --slug ela_tarem --field <v20 dir> --out <png> --island BODY y0 x0 h w LEMDIR LABEL --island ...
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import cearoi_sheet_geom_v2 as SG
from measure_window import tint_shade, RF, PART

F13 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
F15 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 15)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True); ap.add_argument("--field", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--island", nargs=7, action="append", required=True)
    a = ap.parse_args()
    slug = a.slug
    P = np.load(RF / PART[slug] / f"{slug}_partition.npz")
    land = ~np.isin(P["cls"], (0, 1, 2, 3)) & (P["lake_id"] == 0)
    lab, _ = ndimage.label(land, np.ones((3, 3), bool))
    zr_all = np.load(RF / PART[slug] / f"{slug}_elev_feathered.npy", mmap_mode="r")
    F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")
    tab = json.loads((Path(a.field) / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["uplands_v9"]["island_contract_v18"]
    rows = {r["body"]: r for r in tab["list"]}
    plain = {e["body"]: e for e in (tab.get("plain_kept") or {}).get("list", [])}
    inv = {r["body"]: r for r in json.loads((RF / "island_inventory_20260926_v2" / "inventory.json").read_text(encoding="utf-8"))["islands"] if r["sheet"] == slug}
    dy, dx = SG.sheet_geom(slug).mean_step_km()
    blocks = []; meas = {}
    for b, y0, x0, h, w, lem, label in a.island:
        b, y0, x0, h, w = int(b), int(y0), int(x0), int(h), int(w)
        sw = (slice(y0, y0 + h), slice(x0, x0 + w))
        isl = lab[sw] == b
        water = np.isin(P["cls"][sw], (0, 1, 2)) | (P["lake_id"][sw] > 0)
        zr = zr_all[sw].astype(np.float64)
        z = np.load(Path(lem) / f"{slug}_lem.npy").astype(np.float64)
        rp = json.loads((Path(lem) / "report.json").read_text(encoding="utf-8"))
        up = F["upl_peak"][sw].astype(np.float64); ug = F["upl_group"][sw]; ut = F["upl_type"][sw]
        cc = isl & (ut == 3)
        r5 = ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)
        ys, xs = np.nonzero(isl); ty = int(round(ys.mean()))
        r_inv = inv[b]
        mode = "PLAIN-KEPT (v17 island recipe, group %d)" % int(np.bincount(ug[cc] - 20000).argmax() + 20000) if b in plain else "CONTRACT (group %d, level %.0f m, texture %s)" % (25000 + b, rows[b]["level_m"], rows[b]["texture"])
        m = dict(body=b, name=r_inv.get("name"), bin=r_inv["size_bin"], cls_m=r_inv.get("plateau_class_m"), texture=r_inv.get("feature_category"), mode=mode,
                 mean=round(float(z[cc].mean()), 1), p50=round(float(np.median(z[cc])), 1), p99=round(float(np.percentile(z[cc], 99)), 1), max=round(float(z[isl].max()), 1),
                 field_peak=round(float(np.median(up[cc])), 1), r5_p50=round(float(np.median(r5[cc])), 1), r5_p90=round(float(np.percentile(r5[cc], 90)), 1),
                 green=rp.get("all_green"), transect_row=ty + y0)
        meas[b] = m
        im0 = tint_shade(np.where(water, 0, zr), water, dy, dx); im1 = tint_shade(np.where(water, 0, z), water, dy, dx)
        for im in (im0, im1):
            im[ty, ::2] = (255, 0, 0)
        blocks.append((label, m, im0, im1, z[ty], zr[ty], water[ty], w, h))
    pad, th = 8, 200
    Wc = max(2 * (bl[7] + pad) + pad + 520 for bl in blocks)
    Hc = 40 + sum(max(bl[8], th) + 60 for bl in blocks)
    cv = Image.new("RGB", (Wc, Hc), (250, 250, 250)); d = ImageDraw.Draw(cv)
    d.text((pad, 6), f"{slug}: v20 --island-contract-plain-share 0.225 -> Stage D v27 (rollout line). Native cells 1:1 ({dy:.2f} x {dx:.2f} km), light 315/45, tint 0-3000 m; red = transect", font=F15, fill=(0, 0, 0))
    y = 36
    for label, m, im0, im1, zt, zrt, wt, w, h in blocks:
        d.text((pad, y), f"{label}: body {m['body']} {m['name'] or ''} ({m['bin']}, class {m['cls_m']:.0f} m, texture {m['texture']}) -- {m['mode']}", font=F13, fill=(0, 0, 0))
        d.text((pad, y + 16), f"final: mean {m['mean']:.0f} p50 {m['p50']:.0f} p99 {m['p99']:.0f} max {m['max']:.0f} m; field upl_peak p50 {m['field_peak']:.0f} m; 5-cell relief p50/p90 {m['r5_p50']:.0f}/{m['r5_p90']:.0f} m; gates {'GREEN' if m['green'] else 'RED'}", font=F13, fill=(0, 0, 0))
        cv.paste(Image.fromarray(im0), (pad, y + 36)); cv.paste(Image.fromarray(im1), (2 * pad + w, y + 36))
        x_a = 3 * pad + 2 * w + 10; x_b = Wc - pad; y_a = y + 36
        zmx = 2600.0
        def yy(v):
            return y_a + th - v / zmx * th
        d.rectangle([x_a, y_a, x_b, y_a + th], outline=(160, 160, 160))
        for lv in (500, 1000, 1500, 2000, 2500):
            d.line([(x_a, yy(lv)), (x_b, yy(lv))], fill=(225, 225, 225)); d.text((x_a + 2, yy(lv) - 13), str(lv), font=F13, fill=(150, 150, 150))
        xsn = np.linspace(x_a, x_b, len(zt))
        d.line(list(zip(xsn.tolist(), [yy(v) for v in np.where(wt, 0, zrt)])), fill=(120, 120, 120), width=2)
        d.line(list(zip(xsn.tolist(), [yy(v) for v in np.where(wt, 0, zt)])), fill=(210, 40, 30), width=2)
        d.text((x_a, y_a + th + 4), f"E-W transect row {m['transect_row']}: grey record, red v20 -> v27", font=F13, fill=(0, 0, 0))
        y += max(h, th) + 60
    cv.save(a.out)
    Path(a.out.replace(".png", ".json")).write_text(json.dumps(meas, indent=1), encoding="utf-8")
    print(json.dumps(meas, indent=1)); print("wrote", a.out)


if __name__ == "__main__":
    main()
