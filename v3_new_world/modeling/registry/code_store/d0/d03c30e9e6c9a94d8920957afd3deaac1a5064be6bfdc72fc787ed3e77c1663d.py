#!/usr/bin/env python3
"""
plates_sheet_build_v5.py (2026-10-01, agent_K; Stage H) -- v4 with --h13 DIR (the record cliff arcs; unset = v4's
table by slug); every other sheet == v4.
plates_sheet_build_v4.py (2026-09-29, agent_J) -- v3 with the sheet geometry through cearoi_s12_sheet_geom_v1 (the mean step
and the profiles' frame from the adapter), so Polnaria (the azeq sheet) runs; the ten sheets == v3 bit-exact.

plates_sheet_build_v3.py -- v2 with --heights (plate a given final surface, e.g. the drainage-integrity output) and --pub-dir.

plates_sheet_build_v2.py -- v1 with the record labelled by its partition generation (v1 said v17d on every sheet).

plates_sheet_build_v1.py -- the sign-off plates for a full-sheet build (heights v17: Stage D mountains + Stage E glacial +
Stage F plains; ADQ-98). Read-only over the generations.

    python plates_sheet_build_v1.py --slug lp --v17 <heights_v17 dir> --lem <Stage D dir> --glacial <Stage E dir> --field <Stage C dir>

Plates (into --out, a new dir; copies to Review/overlays and ai output/S12_sheet_build/ unless --no-publish):
  <slug>_v17_overview.png   the whole sheet, record (v17d) | v17, tinted hillshade, fixed light, the crop sites boxed;
  <slug>_v17_sites_<n>.png  1:1 crops (500 px) at the pilot windows, the sweep windows, the densest glacial ground, the
                            largest delta, the densest cliff coast, (ET) the promoted ranges: record | v17 | the reference
                            (the family's ETOPO 2022 window at the SAME km/px and light for mountain sites; the style
                            contract's poster for plains/coast sites);
  <slug>_v17_profiles.png   long profiles of the three largest rivers (record grey, v17 blue) with the lake-bed field.
Fixed light (315 deg, 45 deg), no per-image stretch, no exaggeration, north up.
"""
import argparse
import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import c1_dem_anchors_v1 as DA
import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_s12_sheet_geom_v1 as SGEO     # v4: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PUB = PROJECT / "Review/overlays and ai output/S12_sheet_build"
REFDIR = PROJECT / "Review/3rd party Reference images/topography and bathymetry"
ETOPO = RF / "etopo2022_windows_20260924_v1"
FAM_ANCHOR = {1: "alps", 8: "norway_fjords", 10: "himalaya_front", 11: "andes_central", 2: "appalachian_vr",
              3: "allegheny_plateau", 16: "basin_and_range", 4: "ethiopian_rift", 5: "colorado_plateau", 9: "maine_coast",
              17: "norway_fjords", 18: "hawaii_big_island"}
POSTERS = {"plain": ("R11", "comprehensive-alabama-rivers-shaded-relief-indepth-exploration-explore-370982632-2775876907.jpg"),
           "dry": ("R23", "kansas-topographic-map-476027560.jpg"),
           "coast": ("R41", "washington-topographic-map-1302098401.jpg")}
SITES = {"lp": [("lp_himalayan", 4352, 3264), ("lp_alpine", 2624, 5504), ("lp_fjord", 896, 3776), ("lp_mountain", 3300, 2600),
                ("lp_plain", 4800, 5200), ("lp_rift_floor", 2900, 5350)],
         "ela_tarem": [("et_alpine", 2368, 3968), ("et_mountain", 5200, 3890), ("et_plain", 2600, 2000), ("et_coast", 1200, 1400),
                       ("ET-R06 crescent (Andean)", 2370, 4168), ("ET-R07 square (dissected)", 6241, 3711)]}
C = 500
F13 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
F16 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)


def shade(z, step_km):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(s, 0, 1)


def tint(z, water):
    x = np.clip(z / 6500.0, 0, 1)
    r = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [70, 110, 160, 200, 185, 235, 255])
    g = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [130, 160, 180, 180, 150, 225, 255])
    b = np.interp(x, [0, .02, .08, .2, .45, .75, 1], [80, 90, 110, 120, 125, 220, 255])
    rgb = np.stack([r, g, b], -1)
    rgb[water] = (120, 160, 205)
    return rgb


def render(z, water, step_km):
    s = shade(z, step_km)
    rgb = tint(z, water) * (0.45 + 0.75 * s[..., None])
    rgb[water] = (120, 160, 205)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def gray(z, step_km):
    return (np.stack([shade(z, step_km)] * 3, -1) * 255).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--v17", required=True)
    ap.add_argument("--lem", required=True)
    ap.add_argument("--glacial", required=True)
    ap.add_argument("--field", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--h13", default=None, help="v5: the heights-v13 folder holding <slug>_elev_v13_aux.npz; unset = v4's table by slug")
    ap.add_argument("--no-publish", action="store_true")
    ap.add_argument("--heights", default=None, help="v3: plate this final surface (npy) instead of <v17>/<slug>_elev_v17.npy")
    ap.add_argument("--pub-dir", default="S12_sheet_build", help="v3: Review/overlays and ai output/<pub-dir>")
    a = ap.parse_args()
    PUB_ = PUB.parent / a.pub_dir   # v3
    slug, V = a.slug, Path(a.v17)
    rep = json.loads((V / f"{slug}_heights_v17.json").read_text(encoding="utf-8"))
    part = rep["inputs"]["partition"]
    y0w, x0w, hw, ww = rep.get("window", [0, 0, None, None])
    P = np.load(RF / part / f"{slug}_partition.npz")
    Hf, Wf = P["cls"].shape
    hw = hw or Hf; ww = ww or Wf
    sw = (slice(y0w, y0w + hw), slice(x0w, x0w + ww))
    cls, lake_id = P["cls"][sw], P["lake_id"][sw]
    water = np.isin(cls, (0, 1, 2)) | (lake_id > 0)
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy")[sw].astype(np.float32)
    z = np.load(a.heights if a.heights else V / f"{slug}_elev_v17.npy").astype(np.float32)   # v3: --heights
    lb = np.load(V / f"{slug}_lake_bed.npy")
    fam = np.load(Path(a.field) / f"{slug}_uplift_field.npz")["family"][sw]
    touched = np.load(Path(a.glacial) / f"{slug}_glacial_touched.npy")
    H, W = z.shape
    nt = SGEO.sheet_geom(slug, Hf, Wf)     # v4: the adapter (the ten sheets: v3's NativeTransform arithmetic; Polnaria: azeq)
    step = float(np.mean(nt.mean_step_km()))
    O = Path(a.out)
    if O.exists():
        raise SystemExit(f"REFUSED: {O} exists")
    O.mkdir(parents=True)
    if not a.no_publish:
        PUB_.mkdir(parents=True, exist_ok=True)
    # ---- sites
    sites = [(n, y - y0w, x - x0w) for n, y, x in SITES.get(slug, []) if 0 <= y - y0w < H and 0 <= x - x0w < W]
    if touched.any():
        k = max(1, int(round(60.0 / step)))
        dens = ndimage.uniform_filter(touched.astype(np.float32), k)
        cy, cx = np.unravel_index(np.argmax(dens), dens.shape); sites.append(("glacial pass (densest)", int(cy), int(cx)))
    dl = rep["stage"].get("deltas") or []
    if dl:
        big = max(dl, key=lambda d_: d_["q_m3s"]); sites.append((f"delta, Q {big['q_m3s']} m3/s", big["y"], big["x"]))
    h13 = Path(a.h13) if a.h13 else RF / {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(slug, "heights_v13_20260920_v3")   # v5
    cliff = np.load(h13 / f"{slug}_elev_v13_aux.npz")["cliff_arcs"][sw]
    if cliff.any():
        dens = ndimage.uniform_filter(cliff.astype(np.float32), 60)
        cy, cx = np.unravel_index(np.argmax(dens), dens.shape); sites.append(("cliff coast (R23-3)", int(cy), int(cx)))
    boxes = []
    rows = []
    for name, cy, cx in sites:
        y0 = int(np.clip(cy - C // 2, 0, max(0, H - C))); x0 = int(np.clip(cx - C // 2, 0, max(0, W - C)))
        s = (slice(y0, y0 + C), slice(x0, x0 + C))
        boxes.append((name, y0, x0))
        wz = water[s]
        mt = np.isin(cls[s], (4, 5)) & (fam[s] > 0)
        if mt.sum() > 0.05 * mt.size:
            code = int(np.bincount(fam[s][mt]).argmax())
            win = FAM_ANCHOR.get(code, "alps")
            e = np.load(ETOPO / f"{win}.npz")
            ez = np.maximum(DA.resample(e["z"].astype(np.float64), float(np.mean(e["lat"])), step), 0.0)
            ey = max(0, (ez.shape[0] - C) // 2); ex = max(0, (ez.shape[1] - C) // 2)
            ezc = ez[ey:ey + C, ex:ex + C]
            ref = render(ezc, ezc <= 0.5, step); ref_lab = f"Earth: {win} (ETOPO 2022) at {step:.2f} km/px, same light"
        else:
            key = "coast" if ("coast" in name or "cliff" in name or "delta" in name) else "plain"
            rid, fn = POSTERS[key]
            im = Image.open(REFDIR / fn).convert("RGB"); w_, h_ = im.size
            ref = np.asarray(im.crop((w_ // 2 - C // 2, h_ // 2 - C // 2, w_ // 2 + C // 2, h_ // 2 + C // 2)))
            ref_lab = f"style reference {rid} (poster, not to scale)"
        rows.append((name, y0 + y0w, x0 + x0w, render(z_rec[s], wz, step), render(z[s], wz, step), ref, ref_lab,
                     gray(z_rec[s], step), gray(z[s], step)))
    per = 3
    for pi in range(0, len(rows), per):
        chunk = rows[pi:pi + per]
        cv = Image.new("RGB", (3 * (C + 10) + 10, len(chunk) * 2 * (C + 30) + 50), (245, 245, 245)); d = ImageDraw.Draw(cv)
        d.text((10, 10), f"heights v17 {slug} (full build: D mountains + E glacial + F plains) -- 1:1 crops, fixed light, no exaggeration, north up",
               font=F16, fill=(10, 10, 10))
        for ri, (name, gy0, gx0, A_, B_, R_, rl, Ag, Bg) in enumerate(chunk):
            yb = 50 + ri * 2 * (C + 30)
            for ci, (im, lab) in enumerate(((A_, f"{name}: record {part.split(chr(95))[2] if part.count(chr(95)) >= 2 else part} (y{gy0} x{gx0})"), (B_, "v17 full build"), (R_, rl))):
                cv.paste(Image.fromarray(im), (10 + ci * (C + 10), yb + 18)); d.text((10 + ci * (C + 10), yb), lab, font=F13, fill=(10, 10, 10))
            for ci, (im, lab) in enumerate(((Ag, "record, hillshade only"), (Bg, "v17, hillshade only"))):
                cv.paste(Image.fromarray(im), (10 + ci * (C + 10), yb + C + 48)); d.text((10 + ci * (C + 10), yb + C + 30), lab, font=F13, fill=(10, 10, 10))
        fn = O / f"{slug}_v17_sites_{pi // per + 1}.png"
        cv.save(fn)
        if not a.no_publish:
            shutil.copy2(fn, PUB_ / fn.name)
    # ---- overview
    f = max(1, int(np.ceil(max(H, W) / 1100)))
    A_ = render(z_rec[::f, ::f], water[::f, ::f], step * f); B_ = render(z[::f, ::f], water[::f, ::f], step * f)
    cv = Image.new("RGB", (2 * A_.shape[1] + 30, A_.shape[0] + 50), (245, 245, 245)); d = ImageDraw.Draw(cv)
    d.text((10, 10), f"heights v17 {slug}: record ({part}) | v17 full build; tinted fixed-light hillshade at 1/{f}; boxes = the 1:1 crop sites", font=F16, fill=(10, 10, 10))
    for ci, im in enumerate((A_, B_)):
        pim = Image.fromarray(im); dd = ImageDraw.Draw(pim)
        for name, by, bx in boxes:
            dd.rectangle([bx // f, by // f, (bx + C) // f, (by + C) // f], outline=(200, 30, 30), width=2)
            dd.text((bx // f + 3, by // f + 2), name.split(" ")[0], font=F13, fill=(200, 30, 30))
        cv.paste(pim, (10 + ci * (A_.shape[1] + 10), 50))
    fn = O / f"{slug}_v17_overview.png"; cv.save(fn)
    if not a.no_publish:
        shutil.copy2(fn, PUB_ / fn.name)
    # ---- long profiles of the three largest rivers (v17 network)
    outl = np.isin(cls, (0, 1, 2)); outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
    geom = nt.geom_grid(np.arange(y0w, y0w + H, dtype=np.float64), np.arange(x0w, x0w + W, dtype=np.float64))     # v4: the adapter
    gyy = np.ascontiguousarray(geom["gyy"], np.float32).ravel(); gxy = np.ascontiguousarray(geom["gxy"], np.float32).ravel()
    gyx = np.ascontiguousarray(geom["gyx"], np.float32).ravel(); gxx = np.ascontiguousarray(geom["gxx"], np.float32).ravel()
    zf = E5.fill_epsilon(z.astype(np.float64), outl, 1e-4, np.ones(8, np.float64), False)
    recv, dist = E5.steepest_receivers(zf, outl.ravel(), gyy, gxy, gyx, gxx, H, W, False)
    order = np.argsort(zf, kind="stable").astype(np.int32)
    acc = np.zeros(H * W); E5.accumulate_area(order, recv, np.ascontiguousarray(geom["area_km2"], np.float64).ravel(), acc)
    recv = np.asarray(recv); dist = np.asarray(dist)
    land = ~outl.ravel()
    ends = np.nonzero(land & ((recv < 0) | outl.ravel()[np.maximum(recv, 0)]))[0]
    ends = ends[np.argsort(-acc[ends])]
    picked = []
    for e_ in ends:
        if all(abs(e_ // W - p // W) + abs(e_ % W - p % W) > 200 for p in picked):
            picked.append(e_)
        if len(picked) == 3:
            break
    # upstream trace: at each cell, the donor with the largest accumulation
    donors_best = np.full(H * W, -1, np.int64)
    src = np.nonzero(recv >= 0)[0]
    tgt = recv[src]
    o = np.lexsort((acc[src], tgt))
    donors_best[tgt[o]] = src[o]
    PW, PH = 1500, 330
    cv = Image.new("RGB", (PW + 40, len(picked) * (PH + 40) + 50), (250, 250, 250)); d = ImageDraw.Draw(cv)
    d.text((10, 10), f"heights v17 {slug}: long profiles of the three largest rivers (grey record, blue v17; brown = lake bed below the surface)",
           font=F16, fill=(10, 10, 10))
    for pi, e_ in enumerate(picked):
        path = [e_]
        while donors_best[path[-1]] >= 0 and len(path) < 20000:
            path.append(int(donors_best[path[-1]]))
        path = path[::-1]
        py, px = np.divmod(np.array(path), W)
        dk = np.concatenate([[0], np.cumsum(dist[np.array(path[:-1])] / 1000.0)])
        zr, zv, zb = z_rec[py, px], z[py, px], z[py, px] - lb[py, px]
        top = max(float(zr.max()), float(zv.max()), 50.0); bot = min(float(zb.min()), 0.0)
        y_ = 50 + pi * (PH + 40)
        d.rectangle([20, y_, 20 + PW, y_ + PH], outline=(120, 120, 120))
        X = 20 + dk / max(dk[-1], 1e-6) * PW
        def Y(v):
            return y_ + PH - (v - bot) / max(top - bot, 1.0) * PH
        d.line(list(zip(X, Y(zb))), fill=(150, 110, 70), width=1)
        d.line(list(zip(X, Y(zr))), fill=(150, 150, 150), width=2)
        d.line(list(zip(X, Y(zv))), fill=(30, 80, 200), width=2)
        d.text((26, y_ + 4), f"river {pi + 1}: mouth y{int(py[-1]) + y0w} x{int(px[-1]) + x0w}, {dk[-1]:.0f} km, catchment {acc[e_]:.0f} km2; "
                             f"elevation {bot:.0f}..{top:.0f} m", font=F13, fill=(10, 10, 10))
    fn = O / f"{slug}_v17_profiles.png"; cv.save(fn)
    if not a.no_publish:
        shutil.copy2(fn, PUB_ / fn.name)
    print(json.dumps(dict(sites=[b[0] for b in boxes], plates=sorted(p.name for p in O.glob(f"{slug}_v17_*.png")))))


if __name__ == "__main__":
    main()
