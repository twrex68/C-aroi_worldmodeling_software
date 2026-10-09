"""agent_F: compact measures of several Stage D window runs of one contract island (same window), plus an optional strip
plate (native 1:1 tint+shade, one panel per run). Untracked scratch.

    python sweep_measure.py --slug ela_tarem --body 6 --window y0 x0 h w --field <v18 field dir> --runs name1 name2 ... [--plate out.png]
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import cearoi_sheet_geom_v2 as SG
from measure_window import measures, tint_shade, RF, PART

SP = Path(__file__).resolve().parent
F13 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True); ap.add_argument("--body", type=int, required=True)
    ap.add_argument("--window", nargs=4, type=int, required=True)
    ap.add_argument("--field", required=True)
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--plate", default=None)
    a = ap.parse_args()
    slug = a.slug; y0, x0, h, w = a.window; sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    P = np.load(RF / PART[slug] / f"{slug}_partition.npz")
    land = ~np.isin(P["cls"], (0, 1, 2, 3)) & (P["lake_id"] == 0)
    lab, _ = ndimage.label(land, np.ones((3, 3), bool))
    isl = lab[sw] == a.body; water = np.isin(P["cls"][sw], (0, 1, 2)) | (P["lake_id"][sw] > 0)
    del lab, land
    zrec = np.load(RF / PART[slug] / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
    F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")
    ug = F["upl_group"][sw]; up = F["upl_peak"][sw].astype(np.float64); um = F["upl_mean"][sw].astype(np.float64)
    cc = isl & (ug == 25000 + a.body); core = cc & (um >= up - 0.5)
    mem = np.where(cc, (um - zrec) / np.maximum(up - zrec, 1.0), 0.0)
    geo = SG.sheet_geom(slug); Wf = F["upl_type"].shape[1]
    ar = np.repeat(np.asarray(geo.area_km2(np.arange(y0, y0 + h), np.full(h, Wf / 2.0)), np.float64)[:, None], w, 1)
    dy, dx = geo.mean_step_km()
    dcore = ndimage.distance_transform_edt(~core, sampling=(dy, dx))
    Lf = np.where(cc, up, 1.0)
    ims = []
    res = {}
    for nm in a.runs:
        d = SP / "lem" / nm
        z = np.load(d / f"{slug}_lem.npy").astype(np.float64)
        rp = json.loads((d / "report.json").read_text(encoding="utf-8"))
        m = measures(z, zrec, isl, cc, core, Lf, up, ar, dcore, mem)
        m["green"] = rp.get("all_green")
        res[nm] = m
        print(f"{nm:14s} mean {m['mean_m']:7.1f} p50 {m['p50_m']:7.1f} p99 {m['p99_m']:7.1f} max {m['max_m']:7.1f} cover15 {m['cover_within15_share_of_island']:.3f} "
              f"core_surv {m['core_survival_ge085']} core/L {m['core_mean_over_level']} r5 core {m['relief5_p50_core_m']} slope {m['relief5_p50_slopes_m']} "
              f"sh {m['shoulder_width_km']} atc {m['at_ceiling_share']} green {m['green']}")
        ims.append((nm, tint_shade(np.where(water, 0, z), water, dy, dx)))
    if a.plate:
        pad = 8
        cv = Image.new("RGB", (len(ims) * (w + pad) + pad, h + 40), (250, 250, 250)); dr = ImageDraw.Draw(cv)
        for i, (nm, im) in enumerate(ims):
            m = res[nm]
            cv.paste(Image.fromarray(im), (pad + i * (w + pad), 36))
            dr.text((pad + i * (w + pad), 4), f"{nm}: cover {m['cover_within15_share_of_island']:.2f} p99 {m['p99_m']:.0f}", font=F13, fill=(0, 0, 0))
            dr.text((pad + i * (w + pad), 19), f"r5 core {m['relief5_p50_core_m']} slope {m['relief5_p50_slopes_m']}", font=F13, fill=(0, 0, 0))
        cv.save(a.plate)
    Path(str(a.plate or (SP / "meas" / f"sweep_{slug}_{a.body}.png")).replace(".png", ".json")).write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
