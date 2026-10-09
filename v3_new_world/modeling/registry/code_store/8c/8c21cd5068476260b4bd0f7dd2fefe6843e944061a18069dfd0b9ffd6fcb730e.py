"""agent_H2: the Maris tile-plan plate (PIL). The sheet in physical proportions (every 8th cell); left: the cell aspect
len_y / len_x of the NATIVE grid (v32: every tile ran on it); right: the model-grid aspect under v33 'coarse' (each inverse
tile's rows decimated by its one factor fy = Hc / Ht: (len_y / fy) / len_x), diverging colours (blue < 1 < red; white = 1;
the ISO band 0.8-1.25 marked by the legend); the tile bboxes (tile 0 = the giant group tile, thick), the domain edge, the
W1 / W1s windows; the numbers from logs/tileplan_maris.json.   python plate_plan.py OUT.png"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

AG = Path(__file__).resolve().parent
SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS))
import os  # noqa: E402

os.chdir(SCRIPTS)
import l3_mountain_lem_v33 as D  # noqa: E402

RF = SCRIPTS.parent / "intermediates/rf1"
S = 8
KMPX = 3.2


def col(a):
    """aspect -> RGB: log2 diverging, +-1.5 octaves saturate."""
    t = np.clip(np.log2(a) / 1.5, -1, 1)
    r = np.where(t > 0, 255, 255 * (1 + t)); g = 255 * (1 - np.abs(t)); b = np.where(t < 0, 255, 255 * (1 - t))
    return np.stack([r, g, b], -1)


def main():
    out = sys.argv[1]
    plan = json.loads((AG / "logs" / "tileplan_maris.json").read_text(encoding="utf-8"))
    nt = D.G.NativeTransform.from_json(RF / "c1/refit_drymatched_20260918/maris/candidate_transform.json")
    c0, cy, cx = nt.lat_affine(); WH, WW = nt.world_shape; J = nt.jacobian()
    Hs, Ws = 8192, 8192
    ys = np.arange(0, Hs, S); xs = np.arange(0, Ws, S)
    lat = c0 + np.add.outer(cy * ys.astype(float), cx * xs.astype(float))
    g = D.E5.geom_from_affine(J, (2 * D.M.WORLD_LAT_MAX / WH) * D.M.KM_PER_DEG, (360.0 / WW) * D.M.KM_PER_DEG, lat)
    ly = np.hypot(g['gyy'].astype(float), g['gxy'].astype(float)); lx = np.hypot(g['gyx'].astype(float), g['gxx'].astype(float))
    cls = np.load(RF / "partition_20260924_v17d_maris" / "maris_partition.npz")["cls"][::S, ::S]
    land = cls != 0
    dom = np.isin(cls, (4, 5, 6, 11))
    asp_n = ly / lx
    asp_c = asp_n.copy()
    for t in plan["tiles"]:
        y0, y1, x0, x1 = t["bbox"]
        fy = t["coarse"]["model_hw"][0] / (y1 - y0)
        sl = (slice(y0 // S, -(-y1 // S)), slice(x0 // S, -(-x1 // S)))
        asp_c[sl] = asp_n[sl] / fy
    panels = []
    for nm, a in (("NATIVE grid (v32, both modes): len_y / len_x", asp_n), ("v33 'coarse' model grid: (len_y / fy) / len_x", asp_c)):
        rgb = col(a)
        rgb = np.where(land[..., None], rgb * 0.85 + 0.15 * 255, np.array([210, 225, 240]))
        e = dom & ~ndimage.binary_erosion(dom)
        rgb[e] = (40, 40, 40)
        im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
        # physical proportions: mean steps
        dy, dx = nt.mean_step_km()
        Wp, Hp = int(round(Ws * dx / KMPX)), int(round(Hs * dy / KMPX))
        im = im.resize((Wp, Hp), Image.NEAREST)
        d = ImageDraw.Draw(im)
        fx_, fy_ = Wp / Ws, Hp / Hs
        for t in plan["tiles"]:
            y0, y1, x0, x1 = t["bbox"]
            d.rectangle([x0 * fx_, y0 * fy_, x1 * fx_, y1 * fy_], outline=(0, 0, 0), width=3 if t["tile"] == 0 else 1)
        for (wy, wx, wh, ww), c_ in (((1600, 3790, 400, 1000), (0, 120, 0)), ((1700, 4040, 200, 500), (160, 0, 160))):
            d.rectangle([wx * fx_, wy * fy_, (wx + ww) * fx_, (wy + wh) * fy_], outline=c_, width=2)
        panels.append((nm, im))
    Wt = max(p.size[0] for _, p in panels) + 20
    t0 = plan["tiles"][0]
    lines = [
        "Maris Stage D tile plan (the driver's own planning: v33 imported, _tile_job stubbed; field uplift_field_20260927_v1_maris; the rollout's flags, --iso-mode coarse)",
        f"8 tiles, 38,509,000 bbox cells; ALL 8 inverse (fiso 0.370-0.576): coarse {plan['totals']['coarse_px']:,} model cells, fine {plan['totals']['fine_px']:,}, native (v32) {plan['totals']['native_px']:,}",
        f"tile 0 (thick box) {t0['bbox']}: native {t0['native_px']:,} (fiso {t0['fiso']}, len_y {t0['native']['len_y_range']} km, len_x {t0['native']['len_x_range']} km) -> coarse {t0['coarse']['model_hw']} = {t0['coarse']['cells']:,}; fine {t0['fine']['model_hw']} = {t0['fine']['cells']:,}",
        f"tile 0 model len_y range: coarse {t0['coarse']['len_y_range']} km vs len_x 0.634 -> aspect {round(t0['coarse']['len_y_range'][0] / 0.634, 2)}-{round(t0['coarse']['len_y_range'][1] / 0.634, 2)}; diffusion substeps n_sub native {t0['native']['n_sub']}, coarse {t0['coarse']['n_sub']}, fine {t0['fine']['n_sub']}",
        "colour: log2 aspect, blue < 1 (y cell shorter) - white 1 - red > 1, saturating at 2^+-1.5; green box W1 [1600, 3790, 400, 1000], magenta W1s [1700, 4040, 200, 500]; grey-blue = sea; dark line = the Stage D domain edge",
    ]
    Ht = 20 + 14 * len(lines) + sum(p.size[1] + 24 for _, p in panels)
    im = Image.new("RGB", (Wt, Ht), (255, 255, 255))
    d = ImageDraw.Draw(im)
    yy = 8
    for ln in lines:
        d.text((10, yy), ln, fill=(0, 0, 0)); yy += 14
    yy += 6
    for nm, p in panels:
        d.text((10, yy), nm, fill=(0, 0, 0)); yy += 14
        im.paste(p, (10, yy)); yy += p.size[1] + 10
    im.save(out)
    print("wrote", out, im.size)


if __name__ == "__main__":
    main()
