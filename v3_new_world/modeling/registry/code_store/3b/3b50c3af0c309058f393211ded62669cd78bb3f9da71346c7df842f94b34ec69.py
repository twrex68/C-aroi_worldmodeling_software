"""agent_F: the DESIGNED island contract (Stage C v18 field only): per island the driver's pre-carve surface
(start + (0.85 upl_peak - start) x u / max(u), as l3_mountain_lem_v24.py:1051-1055), the core outline and the texture
fields (k_mult), beside the v17 field's pre-carve surface. Untracked scratch evidence.

    python design_plate.py --slug ela_tarem --f17 <dir> --f18 <dir> --bodies 6 13 38 --out <png>
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import cearoi_sheet_geom_v2 as SG
from measure_window import tint_shade

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
PART = {"ela_tarem": "partition_20260925_v17e_ela_tarem", "lp": "partition_20260924_v17d_lp"}
F13 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13)


def pre_raise(F, sw, grp_sel):
    zs = F["z_start"][sw].astype(np.float64); u = F["u_shape"][sw].astype(np.float64); up = F["upl_peak"][sw].astype(np.float64)
    ug = F["upl_group"][sw]; ut = F["upl_type"][sw]
    pre = zs.copy()
    for g in np.unique(ug[(ut == 3) & grp_sel]):
        mm = (ug == g) & (ut == 3)
        gm = float(u[mm].max())
        pre[mm] = zs[mm] + np.maximum(0.85 * up[mm] - zs[mm], 0.0) * (u[mm] / max(gm, 1e-6))
    return pre


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--f17", required=True); ap.add_argument("--f18", required=True)
    ap.add_argument("--bodies", nargs="+", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--maxpx", type=int, default=420)
    a = ap.parse_args()
    slug = a.slug
    P = np.load(RF / PART[slug] / f"{slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    land = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
    lab, _ = ndimage.label(land, np.ones((3, 3), bool))
    objs = ndimage.find_objects(lab)
    F7 = np.load(Path(a.f17) / f"{slug}_uplift_field.npz"); F8 = np.load(Path(a.f18) / f"{slug}_uplift_field.npz")
    tab = json.loads((Path(a.f18) / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
    rows = {r["body"]: r for r in tab["uplands_v9"]["island_contract_v18"]["list"]}
    dy, dx = SG.sheet_geom(slug).mean_step_km()
    panels = []
    for b in a.bodies:
        sl = objs[b - 1]
        sw = (slice(max(0, sl[0].start - 6), sl[0].stop + 6), slice(max(0, sl[1].start - 6), sl[1].stop + 6))
        isl = lab[sw] == b
        water = np.isin(cls[sw], (0, 1, 2)) | (lake_id[sw] > 0)
        p7 = pre_raise(F7, sw, isl); p8 = pre_raise(F8, sw, isl)
        um = F8["upl_mean"][sw]; up = F8["upl_peak"][sw]
        core = isl & (F8["upl_group"][sw] == 25000 + b) & (um >= up - 0.5)
        edge = core & ~ndimage.binary_erosion(core)
        im7 = tint_shade(np.where(water, 0, p7), water, dy, dx); im8 = tint_shade(np.where(water, 0, p8), water, dy, dx)
        im8c = im8.copy(); im8c[edge] = (255, 0, 255)
        km = F8["k_mult"][sw].astype(np.float64)
        kg = np.clip((np.log2(np.maximum(km, 0.1)) + 1.5) / 3.5, 0, 1)
        imk = (np.stack([kg] * 3, -1) * 255).astype(np.uint8); imk[water] = (120, 160, 205)
        f = max(1, int(np.ceil(max(im8.shape[:2]) / a.maxpx)))
        r = rows[b]
        panels.append((f"body {b} {r['gazetteer_id']} {r['name'] or ''} {r['size_bin']} {r['texture']} L {r['level_m']:.0f} cover {r['cover_designed']:.2f} blocks {r['blocks']} comps {r['core_components']} (1/{f})",
                       [im7[::f, ::f], im8c[::f, ::f], imk[::f, ::f]]))
    Wt = max(sum(im.shape[1] + 8 for im in ims) for _, ims in panels) + 8
    Ht = sum(max(im.shape[0] for im in ims) + 24 for _, ims in panels) + 30
    cv = Image.new("RGB", (Wt, Ht), (250, 250, 250)); d = ImageDraw.Draw(cv)
    d.text((8, 6), f"{slug}: the driver's pre-carve surface, v17 field | v18 contract (magenta = core edge) | v18 k_mult (log2, -1.5..2); tint 0-3000 m", font=F13, fill=(0, 0, 0))
    y = 30
    for lb, ims in panels:
        d.text((8, y), lb, font=F13, fill=(0, 0, 0)); x = 8
        for im in ims:
            cv.paste(Image.fromarray(im), (x, y + 18)); x += im.shape[1] + 8
        y += max(im.shape[0] for im in ims) + 24
    cv.save(a.out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
