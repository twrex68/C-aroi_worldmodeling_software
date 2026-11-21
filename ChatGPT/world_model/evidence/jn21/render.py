"""Single D-62 comparison, rendered from retained pilot heights on one scale."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = Path(__file__).resolve().parent
LAND = [(48, 89, 84), (111, 145, 111), (186, 184, 137), (171, 145, 121), (235, 230, 216)]
DELTA = [(55, 87, 153), (133, 172, 199), (245, 241, 225), (126, 177, 136), (25, 99, 88)]


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def paint(array, lo, hi, colors, shade=False):
    pos = np.linspace(lo, hi, len(colors))
    rgb = np.stack([np.interp(array, pos, [c[i] for c in colors]) for i in range(3)], axis=-1)
    if shade:
        gy, gx = np.gradient(array, 50., 50.)
        factor = np.clip(.96 + .65*(gy+gx)/np.sqrt(1+gy*gy+gx*gx), .5, 1.35)
        rgb *= factor[:, :, None]
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


def render(out):
    source = D/"candidate_r1/out"
    proof = read(D/"verify_r1/out/VERIFY.json")
    full = (source/"TERRAIN.npy").exists()
    front_file = source/"FRONT.npy"
    sheet = Image.new("RGB", (1440, 960), "#f7f5ef")
    draw = ImageDraw.Draw(sheet)

    def label(x, y, message, size=18, bold=False, fill="#25342f"):
        font = ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if bold else "arial.ttf"), size)
        draw.text((x, y), message, font=font, fill=fill)

    label(28, 20, "Attempt 26   |   LP-E008 collision front and LP-E024 rolling plain", 32, True)
    label(30, 68, "C2 input and saved terrain share an elevation scale. North is up.", 20)
    if front_file.exists():
        receipt = read(source/"FRONT.json")
        assert digest(front_file) == receipt["sha256"]
        if full:
            terrain_path = source/"TERRAIN.npy"
            value_hash = read(source/"GENERATION.json")["terrain_sha256"]
        else:
            terrain_path, value_hash = front_file, receipt["sha256"]
        assert digest(terrain_path) == value_hash
        z = np.load(terrain_path, mmap_mode="r", allow_pickle=False)
        with np.load(D.parent/"rc21/chart_r2/out/CHART.npz", allow_pickle=False) as chart:
            base = chart["parent_halo_m"][1:1+z.shape[0], 1:1+z.shape[1]]
        diff = z-base
        lo, hi = float(min(base.min(), z.min())), float(max(base.max(), z.max()))
        span = max(1., np.ceil(np.max(np.abs(diff))/5)*5)
        col_x = [34, 346, 658]
        for x, title, layer, lim, cmap, shaded in zip(
                col_x, ["C2 elevations", "Saved elevations", "Change from C2"],
                (base, z, diff), ((lo, hi), (lo, hi), (-span, span)), (LAND, LAND, DELTA), (True, True, False)):
            label(x, 121, title, 22, True)
            overview = paint(layer, *lim, cmap, shaded)
            overview.thumbnail((282, 650), Image.Resampling.LANCZOS)
            left, top = x+(282-overview.width)//2, 175
            sheet.paste(overview, (left, top))
            draw.rectangle((left-1, top-1, left+overview.width, top+overview.height), outline="#697970")
            if full:
                seam_x = left+round(overview.width*(receipt["toe_col"]+1)/z.shape[1])
                draw.line((seam_x, top-11, seam_x, top-1), fill="#9b4328", width=3)
                draw.line((seam_x, top+overview.height, seam_x, top+overview.height+10), fill="#9b4328", width=3)
            for j in range(230):
                color = tuple(int(np.interp(j/229, np.linspace(0,1,len(cmap)), [c[i] for c in cmap])) for i in range(3))
                draw.line((x+20+j, 859, x+20+j, 872), fill=color)
            label(x+10, 879, f"{lim[0]:,.0f} m", 16)
            label(x+194, 879, f"{lim[1]:,.0f} m", 16)
        label(992, 121, "Drainage witnesses", 22, True)
        split = receipt["toe_col"]+1
        for index, (axis, lineage) in enumerate(zip(receipt["axis_rows"], (5041, 5064))):
            x0, x1 = max(0, split-220), min(z.shape[1], split+220)
            y0, y1 = axis-130, axis+130
            tile = paint(z[y0:y1,x0:x1], lo, hi, LAND, True)
            tile.thumbnail((402, 242), Image.Resampling.LANCZOS)
            x, y = 992, 187+index*322
            label(x, y-31, f"L8 {lineage}", 17)
            sheet.paste(tile, (x,y))
            if full:
                mark = x+round((split-x0)/(x1-x0)*tile.width)
                draw.line((mark,y-6,mark,y), fill="#9b4328", width=3)
                draw.line((mark,y+tile.height,mark,y+tile.height+7), fill="#9b4328", width=3)
        label(991, 825, "Ticks mark the district boundary." if full else "Only the western front was saved.", 17)
    else:
        value_hash = None
        label(32, 170, "Generation stopped before saving either panel.", 23)
    label(30, 923, "Independent readback: " + proof["status"].replace("_", " ").lower(), 17)
    path = out/"REVIEW.png"
    sheet.save(path)
    with Image.open(path) as image:
        image.verify()
    (out/"RENDER.json").write_text(json.dumps(dict(layouts=1, complete_join=full, width=sheet.width,
        height=sheet.height, candidate_field_sha256=value_hash, image_sha256=digest(path)), indent=2)+"\n",
        encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for key in ("root", "work", "out"):
        parser.add_argument("--"+key, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    render(args.out)
