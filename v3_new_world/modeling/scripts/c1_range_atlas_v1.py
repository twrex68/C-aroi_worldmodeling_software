#!/usr/bin/env python3
"""
c1_range_atlas_v1.py -- the numbered RANGE ATLAS (R88-2): every author-circled range (ranges_20260918_v3 owners) on
every sheet, numbered <SHEET>-R<nn> like the island gazetteer, with the evidence for its mountain type:

    python c1_range_atlas_v1.py --out <new dir>

Per range: pixels, area; centroid (native y,x; lat, lon); long-axis bearing (PCA of the metric coordinates, degrees
clockwise from north) with length and width (km, 5-95 percentile extents); envelope (v13) and record crest p99;
distance from the centroid to the nearest sea and the bearing to it; the share of the range within 150 km of the sea;
the SEA SIDE (the flank whose outward normal points at the nearer sea: which side of the long axis is seaward); the
current district family mix (district targets v2, by 96-px block) with every district instance's record id,
class, status and author note (districts loader). No typing is done here -- the reasoning is the integrator's,
written in the atlas document and ASKED (master prompt §2).
Outputs: range_atlas.json, <slug>_range_atlas_plate.png per sheet (relief, ranges coloured by current family,
numbered labels; lone mountains faint).
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import cearoi_districts_loader_v1 as DL
import cearoi_render_v1 as RD
import cearoi_sheet_geom_v2 as SG

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SHEETS = ["lp", "ela_tarem", "alturasia", "arisca_ulthwain", "kal_torith", "kal_ushar", "karas_guran", "kethara",
          "maris", "polnaria", "sironia"]
TAG = {"lp": "LP", "ela_tarem": "ET", "alturasia": "AL", "arisca_ulthwain": "AU", "kal_torith": "KT", "kal_ushar": "KU",
       "karas_guran": "KG", "kethara": "KE", "maris": "MA", "polnaria": "PO", "sironia": "SI"}
FAM_COL = {"alpine": (200, 60, 50), "himalayan": (150, 20, 120), "cordillera": (230, 140, 20), "trellis": (40, 120, 200),
           "dissected": (110, 150, 60), "plateau": (150, 110, 60), "basin_range": (220, 200, 40), "rift": (60, 60, 60),
           "fjord": (40, 170, 170), "rocky_coast": (120, 120, 200)}
BLOCK = 96


def part_dir(slug):
    for g in (f"partition_20260924_v17d_{slug}", f"partition_20260924_v17b_{slug}"):
        if (RF / g).exists():
            return RF / g
    raise FileNotFoundError(slug)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.mkdir(parents=True)
    targets = json.loads((RF / "district_targets_20260924_v2/district_targets_v2.json").read_text(encoding="utf-8"))
    fam_of_record = {r["record_id"]: r["family"] for r in targets["rows"]}
    code_family = {int(k): v["family"] for k, v in targets["class_recipe"].items()}
    atlas = dict(producer=Path(__file__).name, date=str(date.today()), authority="R88-2 (the author: 'show me the ranges "
                 "numbered like we did with islands, and your best reasoning on the mountain type and where the front range sits')",
                 sheets={})
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
    except OSError:
        font = None
    for slug in SHEETS:
        pd = part_dir(slug)
        P = np.load(pd / f"{slug}_partition.npz")
        cls, lake_id = P["cls"], P["lake_id"]
        z = np.load(pd / f"{slug}_elev_feathered.npy")
        rz = np.load(RF / f"ranges_20260918_v3/{slug}_ranges.npz")
        owner = rz["owner"]
        rmeta = json.loads(str(rz["_meta"]))
        h13 = RF / {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(slug, "heights_v13_20260920_v3")
        env = json.loads((h13 / f"{slug}_elev_v13.json").read_text(encoding="utf-8")).get("envelopes", {})
        g = SG.sheet_geom(slug)
        dy, dx = g.mean_step_km()
        H, W = cls.shape
        sea = np.isin(cls, (0, 1))
        d_sea, (iy, ix) = ndimage.distance_transform_edt(~sea, sampling=(dy, dx), return_indices=True)
        dl = DL.load_districts(slug, purpose="terrain")
        dblk, iblk = dl["district"], dl["instance"]
        recs = dl["records"] if isinstance(dl["records"], list) else list(dl["records"].values())
        rec_by_inst = {}
        for r in recs:
            iid = r.get("district_instance_id", "")
            try:
                n = int(iid.split("-E")[-1])
            except ValueError:
                continue
            rec_by_inst[n] = r
        rows = []
        for rr in rmeta["ranges"]:
            rid = int(rr["range_id"])
            m = (owner == rid) & (cls == 4)
            if not m.any():
                m = owner == rid
            ys, xs = np.nonzero(m)
            if not ys.size:
                continue
            cy, cx = float(ys.mean()), float(xs.mean())
            lat, lon = g.latlon(np.array([cy]), np.array([cx]))
            Yk, Xk = (ys - cy) * dy, (xs - cx) * dx                      # km, y down
            C = np.cov(np.vstack([Xk, -Yk]))                             # east, north
            wv, vv = np.linalg.eigh(C)
            ax = vv[:, 1]                                                # long axis (east, north)
            bearing = (np.degrees(np.arctan2(ax[0], ax[1])) + 360) % 180
            pa = Xk * ax[0] + (-Yk) * ax[1]; pc = Xk * (-ax[1]) + (-Yk) * ax[0]
            length = float(np.percentile(pa, 95) - np.percentile(pa, 5)); width = float(np.percentile(pc, 95) - np.percentile(pc, 5))
            iyc, ixc = int(round(cy)), int(round(cx))
            sy_, sx_ = iy[iyc, ixc], ix[iyc, ixc]
            vsea_e, vsea_n = (sx_ - cx) * dx, -(sy_ - cy) * dy
            sea_bearing = (np.degrees(np.arctan2(vsea_e, vsea_n)) + 360) % 360
            side = vsea_e * (-ax[1]) + vsea_n * ax[0]                    # + : seaward on the (-ax_n, ax_e) side
            normal_bearing = (np.degrees(np.arctan2(-ax[1], ax[0])) + 360) % 360
            seaward_flank = normal_bearing if side > 0 else (normal_bearing + 180) % 360
            near = float((d_sea[m] <= 150.0).mean())
            byx = np.clip(ys // BLOCK, 0, dblk.shape[0] - 1), np.clip(xs // BLOCK, 0, dblk.shape[1] - 1)
            fams, cnt = np.unique(dblk[byx], return_counts=True)
            fam_mix = {code_family.get(int(f), str(int(f))): round(int(c) / len(ys), 3) for f, c in zip(fams, cnt)}
            insts, icnt = np.unique(iblk[byx], return_counts=True)
            inst_rows = []
            for i_, c_ in sorted(zip(insts.tolist(), icnt.tolist()), key=lambda t: -t[1]):
                if i_ <= 0 or c_ / len(ys) < 0.05:
                    continue
                r_ = rec_by_inst.get(int(i_), {})
                inst_rows.append(dict(instance=int(i_), share=round(c_ / len(ys), 3), record=r_.get("district_instance_id"),
                                      class_id=r_.get("class_id"), family=fam_of_record.get(r_.get("district_instance_id")),
                                      status=r_.get("status"), note=r_.get("note")))
            rows.append(dict(atlas_id=f"{TAG[slug]}-R{rid:02d}", range_id=rid, px=int(m.sum()),
                             area_km2=round(float(m.sum()) * dy * dx), centroid_yx=[round(cy), round(cx)],
                             lat=round(float(lat[0]), 2), lon=round(float(lon[0]), 2),
                             axis_bearing_deg=round(float(bearing), 1), length_km=round(length), width_km=round(width),
                             width_in_stamps=rr.get("width_in_stamps"), envelope_m=env.get(str(rid)),
                             crest_p99_m=round(float(np.percentile(z[m], 99))),
                             sea_dist_km=round(float(d_sea[iyc, ixc])), sea_bearing_deg=round(float(sea_bearing)),
                             seaward_flank_bearing_deg=round(float(seaward_flank)), share_within_150km_of_sea=round(near, 3),
                             passes=rr.get("passes"), valleys=rr.get("valleys"),
                             family_mix_now=fam_mix, district_instances=inst_rows))
        atlas["sheets"][slug] = dict(step_km=[round(dy, 3), round(dx, 3)], ranges=rows,
                                     lone_px=int(((cls == 5)).sum()))
        # plate
        f = max(1, int(np.ceil(max(H, W) / 1400)))
        s = (slice(0, H, f), slice(0, W, f))
        img = RD.render(z[s], float(np.mean([dy, dx])) * f, cls[s], lake_id[s]).astype(np.float64)
        img = 0.55 * img + 0.45 * 235
        lone = (cls == 5)[s]
        img[lone] = img[lone] * 0.7 + np.array([90, 90, 90]) * 0.3
        for row in rows:
            m = ((owner == row["range_id"]) & (cls == 4))[s]
            famw = max(row["family_mix_now"], key=row["family_mix_now"].get)
            col = np.array(FAM_COL.get(famw, (80, 80, 80)), np.float64)
            img[m] = img[m] * 0.35 + col * 0.65
        im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        for row in rows:
            y_, x_ = row["centroid_yx"][0] / f, row["centroid_yx"][1] / f
            lab = row["atlas_id"].split("-")[1]
            for ox in (-2, -1, 1, 2):
                for oy in (-2, -1, 1, 2):
                    d.text((x_ + ox, y_ + oy), lab, fill=(255, 255, 255), font=font)
            d.text((x_, y_), lab, fill=(10, 10, 10), font=font)
        head = Image.new("RGB", (im.size[0], 64), (250, 250, 250)); dh = ImageDraw.Draw(head)
        dh.text((6, 6), f"RANGE ATLAS {TAG[slug]} ({slug}): {len(rows)} author-circled ranges, numbered R01..; coloured by the CURRENT "
                        f"district family (dominant); grey = lone mountains; north up; 1/{f} scale", fill=(10, 10, 10))
        dh.text((6, 24), "  ".join(f"{k}" for k in FAM_COL), fill=(10, 10, 10))
        xk = 6
        for k, c in FAM_COL.items():
            wdt = int(dh.textlength(k)) if hasattr(dh, "textlength") else 7 * len(k)
            dh.rectangle([xk, 40, xk + wdt, 52], fill=c); xk += wdt + 14
        canvas = Image.new("RGB", (im.size[0], im.size[1] + 64), (250, 250, 250)); canvas.paste(head, (0, 0)); canvas.paste(im, (0, 64))
        canvas.save(out / f"{slug}_range_atlas_plate.png")
        print(slug, len(rows), "ranges")
    (out / "range_atlas.json").write_text(json.dumps(atlas, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
