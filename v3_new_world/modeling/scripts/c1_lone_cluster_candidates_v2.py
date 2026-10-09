#!/usr/bin/env python3
"""
c1_lone_cluster_candidates_v2.py -- v1 with GAP_STAMPS 0.35 (the gap of the plate the author confirmed, R90-3; 0.75 merged the scattered trails into the ranges).

c1_lone_cluster_candidates_v1.py -- R89-5/6: find the drawn ranges the circled-range extraction missed. The author
named them ("a large squarish range south of the inland great lake", "a coastal crescent range between r01 and r03"
on Ela Tarem; "the range in the interior on the left side" on Polnaria); in the partition they are LONE-mountain
stamps (class 5). This groups lone stamps into candidate clusters (lone mask dilated by GAP_STAMPS x the sheet's
characteristic stamp width, then labelled) and plates every cluster >= MIN_STAMPS stamps with its id, for the author
to confirm which clusters are the missed ranges (master prompt §1: show the intermediary before building on it).

    python c1_lone_cluster_candidates_v1.py --slugs ela_tarem polnaria --out <new dir>
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import cearoi_render_v1 as RD
import cearoi_sheet_geom_v2 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
GAP_STAMPS, MIN_STAMPS = 0.35, 6


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slugs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.mkdir(parents=True)
    rep = dict(producer=Path(__file__).name, date=str(date.today()), authority="R89-5, R89-6",
               method=dict(gap_stamps=GAP_STAMPS, min_stamps=MIN_STAMPS), sheets={})
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
    except OSError:
        font = None
    for slug in a.slugs:
        pd = RF / (f"partition_20260924_v17d_{slug}" if (RF / f"partition_20260924_v17d_{slug}").exists() else f"partition_20260924_v17b_{slug}")
        P = np.load(pd / f"{slug}_partition.npz"); cls, lid = P["cls"], P["lake_id"]
        z = np.load(pd / f"{slug}_elev_feathered.npy")
        rz = np.load(RF / f"ranges_20260918_v3/{slug}_ranges.npz"); rm = json.loads(str(rz["_meta"]))
        sw = float(rm["characteristic_stamp_width_px"]); sp = float(rm["characteristic_stamp_px"])
        g = SG.sheet_geom(slug); dy, dx = g.mean_step_km()
        lone = cls == 5
        near = ndimage.distance_transform_edt(~lone) <= GAP_STAMPS * sw
        lab, n = ndimage.label(near, np.ones((3, 3), bool))
        lab = np.where(lone, lab, 0)
        sizes = np.bincount(lab.ravel(), minlength=n + 1)
        comps_per = [int(ndimage.label(lab == i, np.ones((3, 3), bool))[1]) if sizes[i] >= MIN_STAMPS * sp else 0 for i in range(n + 1)]
        groups = []
        k = 0
        for i in np.argsort(-sizes):
            if i == 0 or sizes[i] < MIN_STAMPS * sp:
                continue
            k += 1
            ys, xs = np.nonzero(lab == i)
            la, lo = g.latlon(np.array([ys.mean()]), np.array([xs.mean()]))
            groups.append(dict(cand=f"C{k:02d}", label=int(i), px=int(sizes[i]), stamps_est=round(sizes[i] / sp, 1),
                               stamps_components=comps_per[i], centroid_yx=[int(ys.mean()), int(xs.mean())],
                               lat=round(float(la[0]), 2), lon=round(float(lo[0]), 2),
                               extent_km=[round(float(np.ptp(ys)) * dy), round(float(np.ptp(xs)) * dx)],
                               z_p99=round(float(np.percentile(z[lab == i], 99)))))
        rep["sheets"][slug] = dict(stamp_width_px=sw, stamp_px=sp, groups=groups)
        np.savez_compressed(out / f"{slug}_lone_clusters.npz", label=lab.astype(np.int32))
        H, W = cls.shape
        f = max(1, int(np.ceil(max(H, W) / 1400)))
        s = (slice(0, H, f), slice(0, W, f))
        img = RD.render(z[s], float(np.mean([dy, dx])) * f, cls[s], lid[s]).astype(np.float64) * 0.55 + 0.45 * 235
        rng_ = (cls == 4)[s]; img[rng_] = img[rng_] * 0.4 + np.array([120, 120, 120]) * 0.6
        pal = np.random.default_rng(3).integers(40, 220, (len(groups) + 1, 3))
        for j, gr in enumerate(groups):
            m = (lab == gr["label"])[s]
            img[m] = img[m] * 0.3 + pal[j] * 0.7
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for gr in groups:
            y_, x_ = gr["centroid_yx"][0] / f, gr["centroid_yx"][1] / f
            for ox in (-2, 2):
                for oy in (-2, 2):
                    d.text((x_ + ox, y_ + oy), gr["cand"], fill=(255, 255, 255), font=font)
            d.text((x_, y_), gr["cand"], fill=(10, 10, 10), font=font)
        head = Image.new("RGB", (im.size[0], 40), (250, 250, 250)); dh = ImageDraw.Draw(head)
        dh.text((6, 6), f"{slug}: candidate RANGE groups among the lone-mountain stamps (R89): C01.. by size; grey = the circled ranges. "
                        f"Which group(s) are the missed range(s)?", fill=(10, 10, 10))
        c = Image.new("RGB", (im.size[0], im.size[1] + 40), (250, 250, 250)); c.paste(head, (0, 0)); c.paste(im, (0, 40))
        c.save(out / f"{slug}_lone_cluster_candidates_plate.png")
        print(slug, [(gr["cand"], gr["stamps_est"], gr["lat"], gr["lon"], gr["extent_km"]) for gr in groups[:14]])
    (out / "candidates.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
