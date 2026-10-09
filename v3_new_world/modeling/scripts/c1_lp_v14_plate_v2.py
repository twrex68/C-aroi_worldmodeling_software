"""Re-render the LP v14 pilot plate (layout fix; the v14 field and gates
are untouched). Changes vs the in-run plate: full-width canvas, drainage
overlay at TRUNK level (acc >= 400 km2, protected/lake cells excluded) so
networks read as rivers rather than carpet, low-freq diff and gate text
inside the canvas. Published as lp_v14_pilot_plate_v2.png.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_erosion_v4 as E4
import cearoi_f5_metrics_v1 as F5
import cearoi_native_geom_v1 as G
import cearoi_metric_v1 as M
import l3_detail_candidates_v1 as R1

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
GEN = RF / "heights_v14_20260920_v1"
PUB = PROJECT / "Review/overlays and ai output"
SLUG = "lp"
BLOCK = 96


def main():
    z2 = np.load(GEN / f"{SLUG}_elev_v14.npy")
    z0 = np.load(RF / f"heights_v13_20260920_v3/{SLUG}_elev_v13.npy")
    rep = json.loads((GEN / f"{SLUG}_elev_v14.json").read_text(
        encoding="utf-8"))
    pz = np.load(RF / f"partition_20260920_v3/{SLUG}_partition.npz",
                 allow_pickle=False)
    cls, lake_id = pz["cls"], pz["lake_id"]
    aux = np.load(RF / f"heights_v13_20260920_v3/{SLUG}_elev_v13_aux.npz",
                  allow_pickle=False)
    protect = (aux["protect"] > 0) | np.isin(cls, (0, 1, 2, 3)) | \
        (lake_id > 0)
    H, W = z2.shape
    nt = G.NativeTransform.from_json(
        RF / f"c1/refit_drymatched_20260918/{SLUG}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine()
    lat = (c0 + np.add.outer(cy * np.arange(H, dtype=np.float64),
                             cx * np.arange(W, dtype=np.float64)))
    J = nt.jacobian()
    WH, WW = nt.world_shape
    geom = E4.geom_from_affine(J, (2 * M.WORLD_LAT_MAX / WH) * M.KM_PER_DEG,
                               (360.0 / WW) * M.KM_PER_DEG, lat)
    del lat
    step = float(np.mean(nt.mean_step_km()))
    _, chan = F5.network_stats(z2, geom, np.isin(cls, (0, 1)), 400.0)
    chan &= ~protect
    dz9 = np.load(RF / "districts_20260920_v9/lp_districts.npz",
                  allow_pickle=False)
    dist_px = np.kron(dz9["district"], np.ones((BLOCK, BLOCK), np.uint8))
    dist_px = np.pad(dist_px, ((0, H - dist_px.shape[0]),
                               (0, W - dist_px.shape[1])), mode="edge")
    land = (dist_px > 0) & ~protect
    mountain = np.isin(dist_px, R1.MOUNTAIN_CODES) & land
    quiet = np.isin(dist_px, R1.QUIET_CODES) & land
    fjord = (dist_px == 8) & land

    def crop_at(mask):
        d = ndimage.uniform_filter(mask.astype(np.float32), 384)
        yq, xq = np.unravel_index(int(d.argmax()), d.shape)
        return (int(np.clip(yq, 256, H - 256)),
                int(np.clip(xq, 256, W - 256)))
    crops = dict(mountain=crop_at(mountain), quiet_plain=crop_at(quiet),
                 fjord_coast=crop_at(fjord))

    f13 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)
    f18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    q = max(1, int(np.ceil(max(H, W) / 900)))
    ovw, ovh = W // q, H // q
    tile = 512
    width = 8 + 2 * (ovw + 8) + 3 * (tile + 8) + 8
    height = 60 + max(ovh + 40, tile + 40) * 2 + 40
    plate = Image.new("RGB", (width, height), (248, 246, 240))
    dr = ImageDraw.Draw(plate)
    dr.text((10, 8), "LP RE-PILOT v14 (R37) - row 1: base | v14 | three "
            "v14 1:1 crops with TRUNK drainage (acc>=400 km2); row 2: "
            "low-freq diff overview | gates | per-crop low-freq diff",
            font=f18, fill=(0, 0, 0))
    y1 = 40
    plate.paste(Image.fromarray(
        R1.hillshade(z0, step)[::q, ::q]).convert("RGB"), (8, y1))
    dr.text((10, y1 + ovh + 2), "base v13", font=f13, fill=(0, 0, 0))
    plate.paste(Image.fromarray(
        R1.hillshade(z2, step)[::q, ::q]).convert("RGB"),
        (8 + ovw + 8, y1))
    dr.text((8 + ovw + 10, y1 + ovh + 2), "v14 pilot", font=f13,
            fill=(0, 0, 0))
    xw = 8 + 2 * (ovw + 8)
    for i, (name, (cyc, cxc)) in enumerate(crops.items()):
        sl = (slice(cyc - 256, cyc + 256), slice(cxc - 256, cxc + 256))
        c = np.stack([R1.hillshade(z2[sl], step)] * 3, -1)
        c[chan[sl]] = (30, 90, 220)
        c[(lake_id[sl] > 0)] = (140, 190, 225)
        plate.paste(Image.fromarray(c), (xw + i * (tile + 8), y1))
        dr.text((xw + i * (tile + 8), y1 + tile + 2),
                f"{name} 1:1 (v14)", font=f13, fill=(0, 0, 0))
    y2 = y1 + max(ovh, tile) + 40
    lfall = ndimage.gaussian_filter(
        z2.astype(np.float64) - z0.astype(np.float64), 20)
    lfi = np.zeros((H // q + 1, W // q + 1, 3), np.uint8)[:ovh, :ovw]
    sub = lfall[::q, ::q][:ovh, :ovw]
    lfi = np.zeros(sub.shape + (3,), np.uint8)
    lfi[..., 0] = np.clip(127 + sub * 2.0, 0, 255)
    lfi[..., 2] = np.clip(127 - sub * 2.0, 0, 255)
    lfi[..., 1] = 127
    plate.paste(Image.fromarray(lfi), (8, y2))
    dr.text((10, y2 + ovh + 2), "low-freq diff (red +, blue -; +-64 m "
            "saturation)", font=f13, fill=(0, 0, 0))
    g = rep["gates"]
    tx = 8 + ovw + 16
    lines = ["v14 gate summary (full report: lp_elev_v14.json):",
             "mountain band gains: " + ", ".join(
                 f"{k} {v['gain']}" for k, v in g['texture']['mountain']
                 .items()),
             "quiet band gains: " + ", ".join(
                 f"{k} {v['gain']}" for k, v in g['texture']['quiet']
                 .items()),
             f"valley cut on channels: mean "
             f"{g['valley_cut_on_channels_m']['mean']} m / p90 "
             f"{g['valley_cut_on_channels_m']['p90']} m",
             f"authored courses re-verified on the final bed: "
             f"{g['required_connections']['declared']} / broken "
             f"{g['required_connections']['broken']}",
             f"envelope clamps (fabric trims at V1 ceilings): "
             f"{g['envelope']['pre_clamp_exceed_px']:,} px",
             f"outlet-connected drainage: "
             f"{g['network']['outlet_connected_frac']}",
             f"new pits (diagnostic): "
             f"{g['hygiene']['new_interior_pits']:,}",
             "protection: BIT-EXACT" if g['hygiene']['protected_bitexact']
             else "protection: FAIL"]
    for i, t in enumerate(lines):
        dr.text((tx, y2 + 4 + 18 * i), t, font=f13, fill=(0, 0, 0))
    for i, (name, (cyc, cxc)) in enumerate(crops.items()):
        sl = (slice(cyc - 256, cyc + 256), slice(cxc - 256, cxc + 256))
        lf = lfall[sl]
        li = np.zeros((512, 512, 3), np.uint8)
        li[..., 0] = np.clip(127 + lf * 2.0, 0, 255)
        li[..., 2] = np.clip(127 - lf * 2.0, 0, 255)
        li[..., 1] = 127
        plate.paste(Image.fromarray(li), (xw + i * (tile + 8), y2))
        dr.text((xw + i * (tile + 8), y2 + tile + 2),
                f"{name} low-freq diff", font=f13, fill=(0, 0, 0))
    plate.save(GEN / "lp_v14_pilot_plate_v2.png")
    plate.save(PUB / "lp_v14_pilot_plate_v2.png")
    print("PLATE_V2_OK", plate.size)


if __name__ == "__main__":
    main()
