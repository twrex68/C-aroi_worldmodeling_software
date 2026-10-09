#!/usr/bin/env python3
"""plates_stitch_v3.py -- v2 + --site name=lat,lon[,px] (extra master windows, e.g. the R116-4 fjord mouths);
null path (no --site) == v2 byte-identical (Agent N2, 2026-10-01).

plates_stitch_v2.py -- review plates of the Stage I base stitch (Agent N, 2026-10-01; PROPOSED for installation in
v3_new_world/modeling/scripts/).

    python plates_stitch_v2.py --master <gen> --map32k <gen> --stitch65 <gen> --ledger <gen> --rechecks <gen> \
        --out <new dir> [--pub-dir S12_stitch_v2_base] [--clip-coast <gen> ...]

  world_overview_4096.png     the map grid reduced 8 x 8 (exact: 32,768 / 4,096 and 15,360 / 1,920 nest) -- land =
                              f_dry + f_lake >= 0.5, hypso x hillshade (true E-W spacing), lakes, owner-coloured coasts,
                              ocean a flat house tint (the bed is the bathymetry stage's, R114-7)
  master_<site>.png           1,536-px master windows (~707 m) at the representative pilot sites: the Carrand lake system
                              and its islands, the Minith junction, an LP fjord coast, Titha (summit layer), Polnaria,
                              Maris (rotated, fine), the 0/360 seam, and each completed clip coast; coast bits overlaid
  datums.png / polar.png      from the rechecks report: Titha / Sil at native, master, map, 65 km; the R114-1 verification
House style (cearoi_render_v1): the HYPSO ramp, the hillshade formula with per-row E-W spacing; fixed lighting, no per-tile
normalisation (the hillshade percentiles are taken over the whole plate).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cearoi_world_stitch_lib_v1 as L
import cearoi_render_v1 as RD

OWN_COL = [(230, 120, 40), (40, 120, 220), (200, 40, 160), (20, 160, 160), (150, 90, 30), (120, 60, 200), (20, 140, 60),
           (220, 30, 30), (90, 90, 90), (0, 90, 140), (60, 60, 200), (230, 180, 0)]
SITES = {"carrand_lakes_islands": (52.645, 65.466), "minith_junction": (-11.09, 60.2), "lp_fjord_coast": (72.3, 96.6),
         "titha": (-7.672, 13.585), "polnaria": (-80.0, 200.0), "maris_rotated_fine": (70.0, 135.0),
         "seam_0_360": (-83.0, 0.0)}


def font(sz, bold=False):
    try:
        return ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf", sz)
    except OSError:
        return ImageFont.load_default()


def hillshade(z, lat_rows, dlat, dlon, exag):
    ns = dlat * L.M.KM_PER_DEG * 1000.0 / exag
    ew = (dlon * L.M.KM_PER_DEG * 1000.0 * np.cos(np.radians(lat_rows)))[:, None] / exag
    zz = np.nan_to_num(z.astype(np.float64))
    gy = np.gradient(zz, axis=0) / ns
    gx = np.gradient(zz, axis=1) / ew
    az, alt = np.radians(315.0), np.radians(45.0)
    s = (np.sin(alt) + np.cos(alt) * (gx * np.cos(az) - gy * np.sin(az))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    lo, hi = np.percentile(s, 1), np.percentile(s, 99)
    return np.clip((s - lo) / max(hi - lo, 1e-9), 0, 1)


def render(f, lat_rows, grid_d, exag=3.0):
    land = (f["f_dry"] + f["f_lake"]) >= 0.5
    lake = land & (f["f_lake"] > f["f_dry"])
    z = np.where(land, np.nan_to_num(f["z_dry"], nan=0.0), 0.0)
    z = np.where(lake, np.nan_to_num(f["water_level"], nan=0.0), z)
    hs = hillshade(z, lat_rows, grid_d[0], grid_d[1], exag)[..., None]
    img = RD.hypso_tint(np.maximum(z, 0)) * (0.35 + 0.65 * hs)
    neg = land & (z < 0)
    img[neg] = (np.array([150, 130, 190]) * (0.45 + 0.55 * hs[neg]))
    img[~land] = RD.SEA
    img[lake] = RD.LAKE
    if "owner" in f:
        er = np.zeros_like(land)
        er[1:-1, 1:-1] = land[1:-1, 1:-1] & ~(land[:-2, 1:-1] & land[2:, 1:-1] & land[1:-1, :-2] & land[1:-1, 2:])
        for o in np.unique(f["owner"][er]):
            if o < len(OWN_COL):
                img[er & (f["owner"] == o)] = OWN_COL[o]
    return np.clip(img, 0, 255).astype(np.uint8)


def read_window(gen, grid, y0, y1, x0, x1, fields):
    idx = json.loads((Path(gen) / "index.json").read_text(encoding="utf-8"))
    g = L.GRIDS[grid]
    cols = np.arange(x0, x1) % g["W"]
    dt = dict(L.MASTER_FIELDS)
    out = {k: np.zeros((y1 - y0, x1 - x0), dt[k]) for k in fields}   # a pixel no tile covers reads as sea (a partial index)
    for k in ("z_dry", "zmax", "water_level"):
        if k in out:
            out[k][:] = np.nan
    if "owner" in out:
        out["owner"][:] = L.OWNER_NONE
    for t in idx["tiles"]:
        if t["y1"] <= y0 or t["y0"] >= y1:
            continue
        sel = np.nonzero((cols >= t["x0"]) & (cols < t["x1"]))[0]
        if sel.size == 0:
            continue
        f, _ = L.read_tile(Path(gen) / t["file"], fields)
        ya, yb = max(y0, t["y0"]), min(y1, t["y1"])
        for k in fields:
            out[k][ya - y0:yb - y0, sel] = f[k][ya - t["y0"]:yb - t["y0"]][:, cols[sel] - t["x0"]]
    return out


def titled(img, lines, w=None):
    im = Image.fromarray(img) if isinstance(img, np.ndarray) else img
    bar = Image.new("RGB", (im.width, 22 * len(lines) + 10), (248, 246, 240))
    d = ImageDraw.Draw(bar)
    for i, t in enumerate(lines):
        d.text((8, 5 + 22 * i), t, font=font(15 if i == 0 else 13, i == 0), fill=(0, 0, 0))
    out = Image.new("RGB", (im.width, im.height + bar.height), (255, 255, 255))
    out.paste(bar, (0, 0)); out.paste(im, (0, bar.height))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("master", "map32k", "stitch65", "ledger", "rechecks", "out"):
        ap.add_argument(f"--{k}", required=True)
    ap.add_argument("--pub-dir", default=None)
    ap.add_argument("--clip-coast", action="append", default=[])
    ap.add_argument("--site", action="append", default=[], help="extra master window name=lat,lon[,px] (default 512 px)")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED (S7-06 guard): {out} exists")
    out.mkdir(parents=True)
    pub = (L.PUB_ROOT / a.pub_dir) if a.pub_dir else None
    if pub:
        pub.mkdir(parents=True, exist_ok=True)
    rk = json.loads((Path(a.rechecks) / "integrity_report.json").read_text(encoding="utf-8"))
    files = []

    def save(im, name):
        im.save(out / name, optimize=True)
        if pub:
            im.save(pub / name, optimize=True)
        files.append(name)

    # 1. the overview from the map grid (8 x 8 nested reduction)
    gk = L.GRIDS["map32k"]
    H8, W8 = gk["H"] // 8, gk["W"] // 8
    acc = {k: np.zeros((H8, W8)) for k in ("dry", "lake", "zd", "wl", "a")}
    own = np.full((H8, W8), 255, np.uint8)
    idx = json.loads((Path(a.map32k) / "index.json").read_text(encoding="utf-8"))
    for t in idx["tiles"]:
        f, _ = L.read_tile(Path(a.map32k) / t["file"], ["f_dry", "f_lake", "z_dry", "water_level", "owner"])
        rows = np.arange(t["y0"], t["y1"])
        ar = np.repeat(L.row_area_km2("map32k", rows)[:, None], t["x1"] - t["x0"], 1)
        rs = lambda v: v.reshape((t["y1"] - t["y0"]) // 8, 8, (t["x1"] - t["x0"]) // 8, 8).sum(axis=(1, 3))
        ys, xs = slice(t["y0"] // 8, t["y1"] // 8), slice(t["x0"] // 8, t["x1"] // 8)
        acc["a"][ys, xs] = rs(ar); acc["dry"][ys, xs] = rs(f["f_dry"] * ar); acc["lake"][ys, xs] = rs(f["f_lake"] * ar)
        acc["zd"][ys, xs] = rs(np.nan_to_num(f["z_dry"]) * f["f_dry"] * ar)
        acc["wl"][ys, xs] = rs(np.nan_to_num(f["water_level"]) * f["f_lake"] * ar)
        own[ys, xs] = f["owner"][4::8, 4::8]
    aa = np.maximum(acc["a"], 1e-30)                                  # a pixel no tile covers reads as sea (a partial index)
    fo = dict(f_dry=acc["dry"] / aa, f_lake=acc["lake"] / aa,
              z_dry=np.where(acc["dry"] > 0, acc["zd"] / np.maximum(acc["dry"], 1e-12), np.nan),
              water_level=np.where(acc["lake"] > 0, acc["wl"] / np.maximum(acc["lake"], 1e-12), np.nan), owner=own)
    lat8 = L.LAT_MAX - (np.arange(H8) + 0.5) * gk["dlat"] * 8
    img = render(fo, lat8, (gk["dlat"] * 8, gk["dlon"] * 8), exag=4.0)
    ar_ = rk["groups"]["area_and_identities"]
    save(titled(img, [f"STITCH v2 BASE (Stage I, R114) - the world map grid reduced 8 x 8 (4,096 x 1,920, ~16 km/px); land only, "
                      f"the ocean bed is the bathymetry stage's (R114-7)",
                      f"land {ar_['total_land_Msqmi_master_plus_caps']:.4f} M sq mi with the off-grid caps (R108-2 155.292); "
                      f"master vs native {100 * ar_['master_rel_vs_native']:+.4f}%; map vs master {100 * ar_['map_rel_vs_master']:+.6f}%; "
                      f"gates {rk['gates']}"]), "world_overview_4096.png")
    # 2. master windows at the pilot sites (+ the completed clip coasts)
    gm = L.GRIDS["master"]
    sites = dict(SITES)
    extra_n = {}
    for spec in a.site:
        nm_, v_ = spec.split("=", 1)
        parts_ = [float(x) for x in v_.split(",")]
        sites[f"site_{nm_}"] = (parts_[0], parts_[1])
        extra_n[f"site_{nm_}"] = int(parts_[2]) if len(parts_) > 2 else 512
    for cdir in a.clip_coast:
        r = json.loads((Path(cdir) / "report.json").read_text(encoding="utf-8"))
        geo = L.G3.sheet_geom(r["slug"])
        for i in r["islands"]:
            y0, y1, x0, x1 = i["box"]
            la, lo = geo.latlon(np.array([(y0 + y1) / 2]), np.array([(x0 + x1) / 2]))
            sites[f"clip_{i['gazetteer_id']}"] = (float(la[0]), float(lo[0]))
    for name, (la, lo) in sites.items():
        n = extra_n.get(name, 1536 if not name.startswith("clip_") else 512)
        y = int((L.LAT_MAX - la) / gm["dlat"]); x = int((lo % 360.0) / gm["dlon"])
        y0, y1 = max(0, y - n // 2), min(gm["H"], y + n // 2)
        x0, x1 = x - n // 2, x + n // 2
        f = read_window(a.master, "master", y0, y1, x0, x1, ["f_dry", "f_lake", "f_ocean", "z_dry", "zmax", "water_level", "owner", "coast"])
        latr = L.LAT_MAX - (np.arange(y0, y1) + 0.5) * gm["dlat"]
        img = render(f, latr, (gm["dlat"], gm["dlon"]), exag=3.0)
        cm = (f["coast"] & L.COAST_MIXED) > 0
        img[cm] = (0.6 * img[cm] + 0.4 * np.array([20, 20, 20])).astype(np.uint8)
        zmx = float(np.nanmax(f["zmax"])) if np.isfinite(f["zmax"]).any() else None
        im = Image.fromarray(img)
        if n == 512:
            im = im.resize((1024, 1024), Image.NEAREST)
        save(titled(im, [f"STITCH v2 BASE - master window {name} ({la:.2f}, {lo:.2f}); {y1 - y0} x {x1 - x0} px at 0.00386 deg (~707 m N-S)",
                         f"land f >= 0.5; dark = mixed coastal pixels (coast bit 1); owners {sorted(set(np.unique(f['owner']).tolist()))}; "
                         f"summit layer max {zmx}"]), f"master_{name}.png")
    # 3. datums / polar
    nf = rk["groups"]["numerical_fidelity"]
    pr = rk["groups"]["polar_rules"]["per_sheet"]
    fl65 = nf.get("master_vs_65km_f_land") or dict(p50=np.nan, p99=np.nan)
    dz65 = nf.get("master_vs_65km_dry_mean_m") or dict(p50=np.nan, p95=np.nan)
    W_, H_ = 1500, 120 + 22 * (9 + len(pr))
    im = Image.new("RGB", (W_, H_), (252, 251, 248))
    d = ImageDraw.Draw(im)
    d.text((10, 8), "STITCH v2 BASE - datums and polar rules (from c1_stitch_rechecks_v2)", font=font(16, True), fill=(0, 0, 0))
    y = 40
    for line in [f"Titha summit layer: master {nf['titha']['master']}, map {nf['titha']['map32k']} (native 6,500.0)",
                 f"Sil floors native: {[round(c['floor_m'], 1) for c in nf['sil']['native']]}",
                 f"   master floor layer: {[round(v.get('zmin', np.nan), 1) for v in nf['sil']['master'].values()]}",
                 f"   map floor layer: {[round(v.get('zmin', np.nan), 1) for v in nf['sil']['map32k'].values()]}",
                 f"highest: native {nf['highest']['native']['m']:.1f} m ({nf['highest']['native']['sheet']}), master {nf['highest']['master']}, map {nf['highest']['map32k']}",
                 f"master vs 65 km |f_land| p50 {fl65['p50']:.4f} p99 {fl65['p99']:.4f}; "
                 f"dry mean |dz| p50 {dz65['p50']:.1f} m p95 {dz65['p95']:.1f} m",
                 ("[PARTIAL INDEX - smoke only] " if rk.get("partial_index") else "") + "gates: "
                 + ", ".join(f"{k}={v}" for k, v in rk["gates"].items()),
                 "R114-1 polar rules (verified, not applied): range ceiling / taper = the v13 envelope; cells above ceiling + 1 m:"]:
        d.text((14, y), line, font=font(13), fill=(0, 0, 0)); y += 22
    for s, v in pr.items():
        d.text((30, y), f"{s}: {('checked, ' + str(v['range_cells_above_ceiling_plus_1m']) + ' above; envelopes ' + str(v['envelopes_v13_recovered'])) if v['checked'] else v['note']}",
               font=font(12), fill=(0, 0, 0)); y += 22
    save(im, "datums_polar.png")
    (out / "plates.json").write_text(json.dumps(dict(files=files, pub=str(pub) if pub else None), indent=1), encoding="utf-8")
    print(f"PLATES_OK {len(files)} plates")


if __name__ == "__main__":
    main()
