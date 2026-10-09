#!/usr/bin/env python3
"""
c1_dem_anchors_v1.py -- Stage A (architecture §A; R85-1 ADQ-81): Earth calibration anchors per terrain family,
measured on NOAA ETOPO 2022 30" windows resampled to OUR sheet scales, with the SAME instruments the terrain gates
use on the Cëaroi sheets (cearoi_f5_metrics_v1: band_rms, network_stats, ridge_continuity).

    python c1_dem_anchors_v1.py --windows <etopo windows generation dir> --out <new generation dir>

Per window, per scale s in SCALES_KM (0.5, 1.0, 1.5, 2.0 km/px; our sheets run 0.44-2.10), per mask
("core": land >= 5 km from the sea and >= 15 km from the window edge; "relief_core": the core cells whose 30-km local
relief is at or above the core median -- the mountain half of the window):
  * band relief RMS, DoG bands (2-6), (3-6), (6-15), (15-40) km   [F5 band_rms; R1.BANDS_KM + the 2-6 band of §A]
  * local relief (max - min in a square of side 10 / 30 km): median, p90
  * drainage density at the 40 km2 channel threshold (km/km2, D8 on the resampled bed, F5 network kernels) and the
    implied valley spacing 1 / (2 Dd)
  * crest continuity (F5 ridge_continuity, sigma 4 px): components, mean and max crest length (km)
  * hypsometric integral (mean - min) / (max - min)
  * the dissected-vs-hull mean deficit: mean(grey closing (square side 10 / 30 km) - z)  [the ADQ-80 number]
  * elevation mean / p99
The sea is set to 0 m after resampling (the Cëaroi sheets carry the sea at 0; bathymetry never enters a land metric).
Resampling: Earth 30" cell = (1/120) deg x 111.195 km (NS) and x cos(lat_centre) (EW); Gaussian anti-alias
prefilter sigma = 0.5 s / cell per axis, then linear zoom to the metric grid.
Outputs: anchors.json (windows x scales x masks, + a family table), a fixed-transfer plate of every window at
1 km/px (the intermediary, master prompt §1), and the parameters.
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_erosion_v4 as E4
import cearoi_f5_metrics_v1 as F5
import cearoi_render_v1 as RD

KM_PER_DEG_EARTH = 111.195
CELL_DEG = 1.0 / 120.0
SCALES_KM = (0.5, 1.0, 1.5, 2.0)
BANDS = ((2, 6), (3, 6), (6, 15), (15, 40))
ACC0_KM2 = 40.0


def resample(z, lat_c, s):
    ns = CELL_DEG * KM_PER_DEG_EARTH
    ew = ns * np.cos(np.radians(lat_c))
    zz = ndimage.gaussian_filter(z.astype(np.float64), (max(0.0, 0.5 * s / ns), max(0.0, 0.5 * s / ew)))
    return ndimage.zoom(zz, (ns / s, ew / s), order=1)


def metrics(z, s, mask, land, outlets):
    out = {}
    if mask.sum() < 50:
        return dict(n_cells=int(mask.sum()), note="too few cells")
    out["n_cells"] = int(mask.sum())
    out["band_rms_m"] = {k: round(v, 2) for k, v in F5.band_rms(z, s, BANDS, mask).items()}
    for L in (10, 30):
        n = max(3, int(round(L / s)) | 1)
        rel = ndimage.maximum_filter(z, n) - ndimage.minimum_filter(z, n)
        out[f"local_relief_{L}km_m"] = dict(median=round(float(np.median(rel[mask])), 1),
                                            p90=round(float(np.percentile(rel[mask], 90)), 1))
        clo = ndimage.grey_closing(z, size=(n, n))
        out[f"hull_deficit_{L}km_m"] = round(float((clo - z)[mask].mean()), 1)
    H, W = z.shape
    geom = E4.geom_from_rows(s, s, None, H, W)
    net, chan = F5.network_stats(z, geom, outlets, ACC0_KM2)
    dd = float((chan & mask).sum()) * s / (float(mask.sum()) * s * s)
    out["drainage_density_km_per_km2"] = round(dd, 4)
    out["valley_spacing_km"] = round(1.0 / (2.0 * dd), 2) if dd > 0 else None
    out["outlet_connected_frac"] = net["outlet_connected_frac"]
    rc = F5.ridge_continuity(z, mask, sigma_px=4.0)
    out["crest_continuity"] = dict(components=rc["components"], mean_len_km=round(rc["mean_len_px"] * s, 1),
                                   max_len_km=round(rc["max_len_px"] * s, 1))
    zm = z[mask]
    out["hypsometric_integral"] = round(float((zm.mean() - zm.min()) / max(zm.max() - zm.min(), 1e-9)), 4)
    out["elev_mean_m"] = round(float(zm.mean()), 1)
    out["elev_p99_m"] = round(float(np.percentile(zm, 99)), 1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--windows", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    wd, out = Path(a.windows), Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    man = json.loads((wd / "manifest.json").read_text(encoding="utf-8"))
    res = dict(producer=Path(__file__).name, date=str(date.today()),
               authority="R85-1 (ADQ-81 a) -- architecture §A Stage 0 anchors",
               source=dict(windows_generation=wd.name, citation=man["citation"], url=man["source"]),
               method=dict(scales_km=SCALES_KM, bands_km=BANDS, acc0_km2=ACC0_KM2,
                           masks=dict(core="land, >= 5 km from sea, >= 15 km from the window edge",
                                      relief_core="core cells with 30-km local relief >= the core median"),
                           instruments="cearoi_f5_metrics_v1 band_rms / network_stats / ridge_continuity (the gates' own)",
                           resampling="gaussian prefilter sigma = 0.5 s / cell per axis, linear zoom; Earth 30\" cell "
                                      "111.195/120 km NS, x cos(lat_c) EW"),
               windows={}, families={})
    tiles = []
    for name, w in man["windows"].items():
        d = np.load(wd / w["file"])
        z0 = d["z"].astype(np.float64)
        lat_c = float(np.mean(d["lat"]))
        res["windows"][name] = dict(family=w["family"], bounds_deg=w["bounds_deg"], scales={})
        for s in SCALES_KM:
            z = resample(z0, lat_c, s)
            land = z > 0
            z = np.maximum(z, 0.0)       # the sea at 0 m, as on the Cëaroi sheets (no bathymetry in land metrics)
            H, W = z.shape
            edge = np.ones((H, W), bool); edge[1:-1, 1:-1] = False
            outlets = (~land) | edge
            d_sea = ndimage.distance_transform_edt(land) * s
            d_edge = ndimage.distance_transform_edt(~edge) * s
            core = land & (d_sea >= 5.0) & (d_edge >= 15.0)
            n30 = max(3, int(round(30 / s)) | 1)
            rel30 = ndimage.maximum_filter(z, n30) - ndimage.minimum_filter(z, n30)
            rcore = core & (rel30 >= np.median(rel30[core])) if core.any() else core
            res["windows"][name]["scales"][str(s)] = dict(shape=[H, W], core=metrics(z, s, core, land, outlets),
                                                          relief_core=metrics(z, s, rcore, land, outlets))
            if s == 1.0:
                tiles.append((name, w["family"], z))
        print(f"{name:20s} done; 1 km/px relief_core band 6-15 km "
              f"{res['windows'][name]['scales']['1.0']['relief_core'].get('band_rms_m', {}).get('6-15km')}", flush=True)
    fam = {}
    for name, w in res["windows"].items():
        fam.setdefault(w["family"], []).append(name)
    res["families"] = {f: dict(windows=v) for f, v in fam.items()}
    out.mkdir(parents=True)
    (out / "anchors.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    # plate: every window at 1 km/px, fixed light, fixed tint (no per-image stretch of the tint)
    T = 360
    ims = []
    for name, fam_, z in tiles:
        img = RD.render(np.where(z > 0, z, -1.0), 1.0)
        img[z <= 0] = RD.SEA
        h, w = img.shape[:2]
        sc = T / max(h, w)
        im = Image.fromarray(img).resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.BILINEAR)
        cell = Image.new("RGB", (T, T + 30), (250, 250, 250))
        cell.paste(im, (0, 30))
        dr = ImageDraw.Draw(cell)
        dr.text((4, 2), name, fill=(10, 10, 10))
        dr.text((4, 15), f"{fam_}; {w}x{h} km", fill=(60, 60, 60))
        ims.append(np.asarray(cell))
    cols = 4
    rows = [np.concatenate(ims[i:i + cols] + [np.full_like(ims[0], 250)] * (cols - len(ims[i:i + cols])), 1)
            for i in range(0, len(ims), cols)]
    plate = np.concatenate(rows, 0)
    Image.fromarray(plate).save(out / "dem_anchor_windows_1km_plate.png")
    print("anchors written:", out / "anchors.json")


if __name__ == "__main__":
    main()
