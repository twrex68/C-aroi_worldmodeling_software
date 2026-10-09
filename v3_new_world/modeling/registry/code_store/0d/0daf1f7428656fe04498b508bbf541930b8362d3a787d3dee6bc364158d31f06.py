"""agent_F: measures + plate for one island window, the v17 field's Stage D run (reference) against the v18 field's
(contract). Untracked scratch evidence.

    python measure_window.py --slug ela_tarem --body 6 --window y0 x0 h w --f17 <field dir> --f18 <field dir>
        --lem17 <lem dir> --lem18 <lem dir> --out <prefix> [--transect row|col|auto]
Measures (island = the inventory body; contract cells = its v18 group cells; L = the cell's block level = v18 upl_peak):
 final mean / p99 / max of the contract cells; cover = share of the island's dry-land area (physical row areas) with
 |z - L| <= 0.15 L on contract cells; core survival = share of the designed core (v18 upl_mean >= upl_peak - 0.5) at
 >= 0.85 L; shoulder fall = the distance from the core at which the binned median z/L of the non-core contract cells falls
 below 0.75 / 0.5 / 0.25; 5-cell relief p50 on the core and on the slopes (membership 0.1-0.9); at-ceiling = z >= upl_peak - 5 m.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import c1_dem_anchors_v1 as DA
import cearoi_sheet_geom_v2 as SG

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
PART = {"ela_tarem": "partition_20260925_v17e_ela_tarem", "lp": "partition_20260924_v17d_lp", "sironia": "partition_20260924_v17b_sironia"}
F13 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
F15 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 15)


def tint_shade(z, water, dy_km, dx_km, zmax=3000.0):
    gy, gx = np.gradient(z.astype(np.float64), dy_km * 1000.0, dx_km * 1000.0)
    a, h = np.radians(315.0), np.radians(45.0)
    s = np.clip((np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1)
    x = np.clip(z / zmax, 0, 1)
    r = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [70, 110, 160, 200, 185, 235, 255])
    g = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [130, 160, 180, 180, 150, 225, 255])
    b = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [80, 90, 110, 120, 125, 220, 255])
    rgb = np.stack([r, g, b], -1) * (0.45 + 0.75 * s[..., None])
    rgb[water] = (120, 160, 205)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def relief5(z):
    return ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)


def measures(z, zrec, isl, cc, core, L, up, ar, dcore, mem):
    out = {}
    zc = z[cc]
    out["mean_m"] = round(float(zc.mean()), 1); out["p50_m"] = round(float(np.median(zc)), 1)
    out["p99_m"] = round(float(np.percentile(zc, 99)), 1); out["max_m"] = round(float(zc.max()), 1)
    out["island_max_m_incl_stamps"] = round(float(z[isl].max()), 1)
    A = float(ar[isl].sum())
    pl = cc & (np.abs(z - L) <= 0.15 * L)
    out["cover_within15_share_of_island"] = round(float(ar[pl].sum()) / A, 3)
    out["cover_ge085_share_of_island"] = round(float(ar[cc & (z >= 0.85 * L)].sum()) / A, 3)
    out["core_survival_ge085"] = round(float((z[core] >= 0.85 * L[core]).mean()), 3) if core.any() else None
    out["core_mean_over_level"] = round(float((z[core] / L[core]).mean()), 3) if core.any() else None
    nc = cc & ~core
    # the shoulder: the median z / L of the non-core contract cells in 2 km bins of distance from the core; the distance at
    # which the binned median falls below 0.75 / 0.5 / 0.25 of the level (the shoulder's fall)
    fall = {}
    if nc.any() and core.any():
        dv = dcore[nc]; zv = (z / L)[nc]
        bins = np.arange(0.0, float(dv.max()) + 2.0, 2.0)
        idx = np.digitize(dv, bins)
        med = [(bins[i - 1], float(np.median(zv[idx == i]))) for i in range(1, len(bins)) if (idx == i).sum() >= 5]
        for q in (0.75, 0.5, 0.25):
            hit = [b for b, v in med if v < q]
            fall[f"d_km_median_below_{q}L"] = round(float(hit[0]), 1) if hit else None
    out["shoulder_fall"] = fall
    out["shoulder_width_km"] = fall.get("d_km_median_below_0.25L")
    r5 = relief5(z)
    slope = nc & (mem > 0.1) & (mem < 0.9)
    out["relief5_p50_core_m"] = round(float(np.median(r5[core])), 1) if core.any() else None
    out["relief5_p50_slopes_m"] = round(float(np.median(r5[slope])), 1) if slope.any() else None
    out["relief5_p50_all_m"] = round(float(np.median(r5[cc])), 1)
    out["at_ceiling_share"] = round(float((z[cc] >= up[cc] - 5.0).mean()), 4)
    out["over_level_share"] = round(float((z[cc] > up[cc] + 0.5).mean()), 4)
    out["record_mean_m"] = round(float(zrec[cc].mean()), 1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--body", type=int, required=True)
    ap.add_argument("--window", nargs=4, type=int, required=True)
    ap.add_argument("--f17", required=True); ap.add_argument("--f18", required=True)
    ap.add_argument("--lem17", required=True); ap.add_argument("--lem18", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--transect", default="auto")
    ap.add_argument("--iceland", action="store_true")
    ap.add_argument("--lab17", default=None); ap.add_argument("--lab18", default=None)
    ap.add_argument("--tint-max", type=float, default=3000.0)
    a = ap.parse_args()
    slug = a.slug
    y0, x0, h, w = a.window
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    P = np.load(RF / PART[slug] / f"{slug}_partition.npz")
    cls_f, lake_f = P["cls"], P["lake_id"]
    land = ~np.isin(cls_f, (0, 1, 2, 3)) & (lake_f == 0)
    lab, _ = ndimage.label(land, np.ones((3, 3), bool))
    isl = lab[sw] == a.body
    cls = cls_f[sw]
    water = np.isin(cls, (0, 1, 2)) | (lake_f[sw] > 0)
    zrec = np.load(RF / PART[slug] / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
    del lab, land, P
    F8 = np.load(Path(a.f18) / f"{slug}_uplift_field.npz")
    ug8 = F8["upl_group"][sw]; up8 = F8["upl_peak"][sw].astype(np.float64); um8 = F8["upl_mean"][sw].astype(np.float64)
    tab8 = json.loads((Path(a.f18) / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
    row = next(r for r in tab8["uplands_v9"]["island_contract_v18"]["list"] if r["body"] == a.body)
    cc = isl & (ug8 == 25000 + a.body)
    L = np.where(cc, up8, np.nan)
    core = cc & (um8 >= up8 - 0.5)
    mem = np.where(cc, (um8 - zrec) / np.maximum(up8 - zrec, 1.0), 0.0)
    geo = SG.sheet_geom(slug)
    Wf = F8["upl_type"].shape[1]
    ar = np.repeat(np.asarray(geo.area_km2(np.arange(y0, y0 + h), np.full(h, Wf / 2.0)), np.float64)[:, None], w, 1)
    F7 = np.load(Path(a.f17) / f"{slug}_uplift_field.npz")
    ug7 = F7["upl_group"][sw]; ut7 = F7["upl_type"][sw]
    g7 = sorted(set(np.unique(ug7[isl & (ut7 == 3)]).tolist()))
    cy = int(round(row["centroid_yx"][0])) - y0
    dy_km, dx_km = SG.sheet_geom(slug).mean_step_km()
    # local steps at the island's row (as Stage C v18: gyy9 / gxx9 there are the geometry per row; the mean steps here are close enough for the measures)
    dcore = ndimage.distance_transform_edt(~core, sampling=(dy_km, dx_km)) if core.any() else np.zeros(isl.shape)
    z7 = np.load(Path(a.lem17) / f"{slug}_lem.npy").astype(np.float64)
    z8 = np.load(Path(a.lem18) / f"{slug}_lem.npy").astype(np.float64)
    rep7 = json.loads((Path(a.lem17) / "report.json").read_text(encoding="utf-8"))
    rep8 = json.loads((Path(a.lem18) / "report.json").read_text(encoding="utf-8"))
    Lf = np.where(cc, up8, 1.0)
    M = dict(body=a.body, row={k: row[k] for k in ("gazetteer_id", "name", "size_bin", "plateau_class_m", "top_inventory_m", "level_m", "block_levels_m", "cover_target",
                                                   "cover_designed", "blocks", "core_components", "texture", "shoulder_km", "px", "cells", "stamp_px") if k in row} | {k: row[k] for k in ("core_design_share", "k_core", "k_edge", "k_amp", "u_amp", "acc_core_km2", "acc_edge_km2", "d_mult", "survival_assumed", "k0", "acc_km2") if k in row},
             window=[y0, x0, h, w], v17_groups=g7, contract_cells=int(cc.sum()), core_cells=int(core.sum()),
             record=measures(zrec, zrec, isl, cc, core, Lf, up8, ar, dcore, mem),
             v17=measures(z7, zrec, isl, cc, core, Lf, up8, ar, dcore, mem), v18=measures(z8, zrec, isl, cc, core, Lf, up8, ar, dcore, mem),
             gates_v17=rep7.get("gates"), all_green_v17=rep7.get("all_green"), gates_v18=rep8.get("gates"), all_green_v18=rep8.get("all_green"),
             seconds_v17=rep7.get("seconds"), seconds_v18=rep8.get("seconds"),
             island_fit_v17=(rep7.get("uplands_v10") or {}).get("island"), island_fit_v18=(rep8.get("uplands_v10") or {}).get("island"))
    Path(a.out + ".json").write_text(json.dumps(M, indent=1), encoding="utf-8")
    print(json.dumps(M, indent=1)[:6000])
    # ---- plate: record | v17 | v18 (| Iceland ETOPO at the same km/cell), native cells 1:1, fixed light; transect below
    zmax = max(3000.0, float(max(z7[isl].max(), z8[isl].max())))
    ims = [tint_shade(np.where(water, 0, v), water, dy_km, dx_km, a.tint_max) for v in (zrec, z7, z8)]
    labs = [f"record (Stage G feathered)", a.lab17 or f"v17 field -> Stage D v24 (group {g7})", a.lab18 or f"v18 contract -> Stage D v24 (group {25000 + a.body})"]
    if a.iceland:
        e = np.load(RF / "etopo2022_windows_20260924_v1" / "iceland.npz")
        latc = float(np.mean(e["lat"]))
        ns = DA.CELL_DEG * DA.KM_PER_DEG_EARTH; ew = ns * np.cos(np.radians(latc))
        ez = ndimage.gaussian_filter(e["z"].astype(np.float64), (max(0.0, 0.5 * dy_km / ns), max(0.0, 0.5 * dx_km / ew)))
        ez = ndimage.zoom(ez, (ns / dy_km, ew / dx_km), order=1)
        hh, ww = min(ez.shape[0], h), min(ez.shape[1], w)
        oy, ox = (ez.shape[0] - hh) // 2, (ez.shape[1] - ww) // 2
        ezc = ez[oy:oy + hh, ox:ox + ww]
        im4 = np.full((h, w, 3), 215, np.uint8); im4[:hh, :ww] = tint_shade(np.maximum(ezc, 0), ezc <= 0, dy_km, dx_km, 3000.0)
        ims.append(im4); labs.append(f"Iceland ETOPO 2022 at {dy_km:.2f} x {dx_km:.2f} km/cell (same light, tint 0-3000 m)")
    # transect row through the first block centre
    ty = int(row["centres_yx"][0][0]) - y0 if a.transect == "auto" else int(a.transect)
    for im in ims[:3]:
        im[ty, ::2, :] = (255, 0, 0)
    pad = 8; hdr = 70; th = 240
    pw = max(w, 330)   # panel width (small islands: the 1:1 image in a wider panel so the labels fit)
    Wc = max(len(ims) * (pw + pad) + pad, 1250)
    canvas = Image.new("RGB", (Wc, hdr + h + 24 + th + 40), (250, 250, 250)); d = ImageDraw.Draw(canvas)
    r_ = row
    d.text((pad, 6), f"{slug} body {a.body} {r_['gazetteer_id']} {r_['name'] or ''}: {r_['size_bin']}, class {r_['plateau_class_m']:.0f} m, level {r_['level_m']:.0f} m "
                     f"(blocks {', '.join(f'{v:.0f}' for v in r_['block_levels_m'])}), cover target {r_['cover_target']:.2f} (designed {r_['cover_designed']:.2f}), texture {r_['texture']}", font=F15, fill=(0, 0, 0))
    m7, m8 = M["v17"], M["v18"]
    d.text((pad, 28), f"v17: mean {m7['mean_m']:.0f} p99 {m7['p99_m']:.0f} max {m7['max_m']:.0f} cover(+-15%) {m7['cover_within15_share_of_island']:.2f} relief5 core/slope {m7['relief5_p50_core_m']}/{m7['relief5_p50_slopes_m']} m; "
                      f"v18: mean {m8['mean_m']:.0f} p99 {m8['p99_m']:.0f} max {m8['max_m']:.0f} cover(+-15%) {m8['cover_within15_share_of_island']:.2f} relief5 core/slope {m8['relief5_p50_core_m']}/{m8['relief5_p50_slopes_m']} m; at-ceiling {m8['at_ceiling_share']:.3f}; "
                      f"gates v18 {'GREEN' if M['all_green_v18'] else 'RED'}", font=F13, fill=(0, 0, 0))
    d.text((pad, 46), f"native cells 1:1 ({dy_km:.2f} x {dx_km:.2f} km), fixed light 315/45, tint 0-3000 m; red line = the transect (row {ty + y0}); agent_F scratch, untracked", font=F13, fill=(90, 90, 90))
    for i, (im, lb) in enumerate(zip(ims, labs)):
        xo = pad + i * (pw + pad)
        canvas.paste(Image.fromarray(im), (xo, hdr + 16)); d.text((xo, hdr), lb, font=F13, fill=(0, 0, 0))
    # transect chart
    ty0 = hdr + h + 24; x_a, x_b = pad + 40, Wc - pad - 10
    zmx = max(float(max(zrec[ty].max(), z7[ty].max(), z8[ty].max())), float(r_["plateau_class_m"])) * 1.08
    def yy(v):
        return ty0 + th - (v / zmx) * th
    xs = np.linspace(x_a, x_b, w)
    d.rectangle([x_a, ty0, x_b, ty0 + th], outline=(160, 160, 160))
    for lv, col, nm in ((r_["plateau_class_m"], (150, 0, 150), "class"), (r_["level_m"], (0, 120, 0), "level"), (0.85 * r_["level_m"], (0, 170, 90), "0.85 level")):
        d.line([(x_a, yy(lv)), (x_b, yy(lv))], fill=col, width=1); d.text((x_b - 90, yy(lv) - 14), f"{nm} {lv:.0f}", font=F13, fill=col)
    for v, col in ((zrec[ty], (120, 120, 120)), (z7[ty], (30, 90, 200)), (z8[ty], (210, 40, 30))):
        vv = np.where(water[ty], 0.0, v)
        d.line(list(zip(xs.tolist(), [yy(q) for q in vv])), fill=col, width=2)
    d.text((x_a, ty0 + th + 6), "transect (W->E): grey record, blue v17, red v18 contract; y 0 - %.0f m" % zmx, font=F13, fill=(0, 0, 0))
    canvas.save(a.out + ".png")
    print("wrote", a.out + ".png")


if __name__ == "__main__":
    main()
