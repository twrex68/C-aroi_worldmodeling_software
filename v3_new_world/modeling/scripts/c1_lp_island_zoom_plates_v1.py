"""LP island gazetteer ZOOM panels (author request 2026-09-21): the LP
sheet broken into regional close-ups so every island ID reads — NE, NW,
the SE corner, and the southern waters ('throughout the Libera Sea' per
the author; panels titled by compass position, the sea-name assignment
stays the author's). Every island labeled with its ISL number + chain;
tinted relief; labels drawn in OUTPUT space (crisp at any zoom).

Regions are DATA-driven from the frozen ledger (island centroids):
  NW / NE      the northern band (y < H/3), split at its median x
  SE corner    y > 2H/3 and x > 2W/3
  Libera W/C   the remaining southern scatter, split at x = W/2
Mid-band strays join their nearest panel. Published as
lp_islands_{NW,NE,SE_corner,libera_west,libera_central}.png.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_render_v1 as RD

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PUB = PROJECT / "Review/overlays and ai output"
OUTD = RF / "island_gazetteer_20260920_v1"
CHAIN_COLS = [(200, 60, 40), (40, 110, 200), (40, 160, 60), (200, 140, 20),
              (150, 60, 170), (0, 160, 160), (160, 100, 40), (220, 60, 130),
              (100, 130, 20), (90, 90, 200)]


def main():
    led = json.loads((RF / "island_ledger_20260920_v1.json").read_text(
        encoding="utf-8"))["sheets"]["lp"]
    islands = led["islands"]
    chains = {c["chain_id"]: c for c in led["chains"]}
    z = np.load(RF / "heights_v15_20260921_v1/lp_elev_v15.npy",
                mmap_mode="r")
    pz = np.load(RF / "partition_20260920_v3/lp_partition.npz",
                 allow_pickle=False)
    cls, lake = pz["cls"], pz["lake_id"]
    H, W = cls.shape

    ys = np.array([i["centroid_yx"][0] for i in islands])
    xs = np.array([i["centroid_yx"][1] for i in islands])
    north = ys < H / 3
    se = (ys > 2 * H / 3) & (xs > 2 * W / 3)
    xsplit_n = float(np.median(xs[north])) if north.any() else W / 2
    regions = {}
    for k, isl in enumerate(islands):
        y, x = ys[k], xs[k]
        if north[k]:
            r = "NW" if x < xsplit_n else "NE"
        elif se[k]:
            r = "SE_corner"
        elif y > H / 2:
            r = "libera_west" if x < W / 2 else "libera_central"
        else:                                   # mid-band strays
            r = "NW" if x < W / 2 else "NE"
        regions.setdefault(r, []).append(isl)

    f_big = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 20)
    f_mid = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
    f_ttl = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
    titles = dict(NW="LP islands — NORTH-WEST",
                  NE="LP islands — NORTH-EAST",
                  SE_corner="LP islands — SOUTH-EAST CORNER",
                  libera_west="LP islands — southern waters WEST "
                              "(the Libera Sea group, per your note)",
                  libera_central="LP islands — southern waters CENTRAL/"
                                 "EAST (Libera Sea group)")
    for r, members in sorted(regions.items()):
        my = np.array([i["centroid_yx"][0] for i in members])
        mx = np.array([i["centroid_yx"][1] for i in members])
        pad = 140
        y0 = max(0, int(my.min()) - pad)
        y1 = min(H, int(max(my.max(),
                            max(i["bbox"][2] for i in members))) + pad)
        x0 = max(0, int(mx.min()) - pad)
        x1 = min(W, int(max(mx.max(),
                            max(i["bbox"][3] for i in members))) + pad)
        crop_w, crop_h = x1 - x0, y1 - y0
        scale = min(1.6, 1500 / max(crop_w, crop_h))
        img = RD.render(np.asarray(z[y0:y1, x0:x1]), 2.0,
                        cls[y0:y1, x0:x1], lake[y0:y1, x0:x1])
        im = Image.fromarray(img).resize(
            (int(crop_w * scale), int(crop_h * scale)),
            Image.LANCZOS)
        dr = ImageDraw.Draw(im)
        chain_ids = sorted({i["chain_id"] for i in members})
        col_of = {cid: CHAIN_COLS[j % len(CHAIN_COLS)]
                  for j, cid in enumerate(chain_ids)}
        for isl in members:
            iy = (isl["centroid_yx"][0] - y0) * scale
            ix = (isl["centroid_yx"][1] - x0) * scale
            col = col_of[isl["chain_id"]]
            b = isl["bbox"]
            dr.rectangle([(b[1] - x0) * scale - 3, (b[0] - y0) * scale - 3,
                          (b[3] - x0) * scale + 3, (b[2] - y0) * scale + 3],
                         outline=col, width=2)
            tag = isl["id"].split("-")[-1]        # ISL-xxx
            dr.text((ix + 5, iy + 4), tag, font=f_big,
                    fill=(255, 255, 255))
            dr.text((ix + 4, iy + 3), tag, font=f_big, fill=(60, 0, 0))
            dr.text((ix + 4, iy + 25),
                    isl["chain_id"].split("-", 1)[-1], font=f_mid,
                    fill=col)
        hdr_h = 64 + 18 * ((len(chain_ids) + 3) // 4)
        canvas = Image.new("RGB", (im.width, im.height + hdr_h),
                           (248, 246, 240))
        canvas.paste(im, (0, hdr_h))
        dr = ImageDraw.Draw(canvas)
        dr.text((10, 6), titles[r], font=f_ttl, fill=(0, 0, 0))
        dr.text((10, 34), f"{len(members)} islands, {len(chain_ids)} "
                "chains. Labels: ISL number (dark) + chain (color). "
                "IDs match AUTHOR_ISLAND_GAZETTEER_v2.csv.",
                font=f_mid, fill=(20, 20, 20))
        for j, cid in enumerate(chain_ids):
            cx_ = 10 + (j % 4) * 330
            cy_ = 54 + (j // 4) * 18
            c = chains[cid]
            dr.rectangle([cx_, cy_ + 3, cx_ + 12, cy_ + 13],
                         fill=col_of[cid])
            dr.text((cx_ + 17, cy_),
                    f"{cid.split('-', 1)[-1]}: {c['n_islands']} isl, "
                    f"{c['total_px']:,} px", font=f_mid, fill=(0, 0, 0))
        name = f"lp_islands_{r}.png"
        canvas.save(OUTD / name)
        canvas.save(PUB / name)
        print(f"PANEL {r}: {len(members)} islands, {len(chain_ids)} "
              f"chains, {canvas.size}")
    print("LP_ZOOM_PANELS_OK")


if __name__ == "__main__":
    main()
