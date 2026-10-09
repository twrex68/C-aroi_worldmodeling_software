"""l06: one overview plate of every sheet's lowered cells (run A) + copies of the per-sheet site plates to the Review folder.
usage: python l06_overview.py <run>"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

S = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\agent_L")
REV = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\Review\overlays and ai output\S12_cliff_collapse_v1")
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
SLUGS = ["ela_tarem", "lp", "kethara", "arisca_ulthwain", "karas_guran", "kal_torith", "alturasia", "kal_ushar", "maris", "sironia", "polnaria"]
run = sys.argv[1]


def font(sz):
    try:
        return ImageFont.truetype("arial.ttf", sz)
    except OSError:
        return ImageFont.load_default()


REV.mkdir(parents=True, exist_ok=True)
TH = 520
tiles = []
for slug in SLUGS:
    d = S / "runs" / run / f"collapse_{slug}"
    rep = json.loads((d / "collapse.json").read_text(encoding="utf-8"))
    z = np.load(d / f"{slug}_elev_collapsed.npy", mmap_mode="r")
    P = np.load(RF / rep["partition"] / f"{slug}_partition.npz")
    cls, lid = P["cls"], P["lake_id"]
    H, W = z.shape
    f = int(np.ceil(max(H, W) / TH))
    zz = np.asarray(z[::f, ::f], np.float64)
    water = (np.isin(cls, (0, 1, 2, 3)) | (lid > 0))[::f, ::f]
    gy, gx = np.gradient(zz, 1000.0 * f, 1000.0 * f)
    s_ = np.clip((0.7071 + 0.7071 * (gx * 0.7071 + gy * 0.7071)) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1)
    rgb = (np.stack([s_] * 3, -1) * 215 + 25).astype(np.uint8)
    rgb[water] = (170, 195, 225)
    C = np.load(d / f"{slug}_collapse_cells.npz")
    low = C["idx"][C["z_new"] < C["z_old"]]
    hh, ww = rgb.shape[:2]
    m = np.zeros((hh, ww), bool)
    if low.size:
        m[(low // W) // f, (low % W) // f] = True
        m = ndimage.binary_dilation(m, np.ones((3, 3), bool), iterations=2)
    rgb[m] = (225, 25, 25)
    im = Image.fromarray(rgb)
    canvas = Image.new("RGB", (TH + 10, TH + 92), (255, 255, 255))
    canvas.paste(im, (5, 88))
    dr = ImageDraw.Draw(canvas)
    lw = rep["lowered"]
    pk = rep["per_kind"]
    dr.text((5, 4), {"lp": "LP", "ela_tarem": "Ela Tarëm", "arisca_ulthwain": "Arisca-Ulthwain"}.get(slug, slug.replace("_", " ").title()),
            fill=(0, 0, 0), font=font(17))
    if lw["cells"]:
        dr.text((5, 26), f"lowered {lw['cells']:,} cells, {lw['km2']:,.0f} km2, {lw['volume_km3']:,.0f} km3; p50/p90/max "
                         f"{lw['lowering_p50_p90_max_m'][0]:.0f}/{lw['lowering_p50_p90_max_m'][1]:.0f}/{lw['lowering_p50_p90_max_m'][2]:.0f} m",
                fill=(0, 0, 0), font=font(12))
        kinds = ", ".join(f"{k} {v['cells_lowered']:,}" for k, v in pk.items() if v["cells_lowered"])
        dr.text((5, 44), f"by water: {kinds}; talus run max {lw['talus_run_max_km']:.1f} km, reach max {lw['reach_to_water_max_km']:.1f} km",
                fill=(0, 0, 0), font=font(12))
        b = rep["before_check"]
        dr.text((5, 62), "before (check): " + ", ".join(f"{k} {v['over_limit']}" for k, v in b.items() if v["over_limit"])
                + f"; lone summits lowered {rep['lones']['summits_lowered']}; new pits {rep['depressions']['new_depressions']}",
                fill=(0, 0, 0), font=font(12))
    else:
        dr.text((5, 26), "nothing over the limit: the output is a byte-identical copy" + (" (checked)" if rep["gates"].get("null_copy_identical") else ""),
                fill=(0, 0, 0), font=font(12))
    tiles.append(canvas)
    if (d / f"{slug}_collapse_sites.png").exists():
        shutil.copyfile(d / f"{slug}_collapse_sites.png", REV / f"{slug}_collapse_sites_v1.png")
    print(slug, lw["cells"], flush=True)
cols = 4
rows = -(-len(tiles) // cols)
tw, th = tiles[0].width, max(t.height for t in tiles)
out = Image.new("RGB", (cols * tw, rows * th + 40), (255, 255, 255))
dr = ImageDraw.Draw(out)
dr.text((8, 8), "S12 sea-cliff collapse v1 (R107-7 / R108-1): the cells lowered on each candidate Stage F surface (red, dilated for "
                "visibility); limit 1,100 m above the water, talus 35 deg from the cliff top; native sheet grids, not to scale",
        fill=(0, 0, 0), font=font(16))
for i, t in enumerate(tiles):
    out.paste(t, ((i % cols) * tw, 40 + (i // cols) * th))
out.save(REV / "OVERVIEW_sea_cliff_collapse_v1.png")
print("wrote", REV / "OVERVIEW_sea_cliff_collapse_v1.png")
