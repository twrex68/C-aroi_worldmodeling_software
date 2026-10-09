"""Render the dry-matched placements for author visual review (master prompt: show the
intermediaries before anything is built on them).

Two outputs:
  _C1_WORLD_DRYMATCHED.png   all ten candidates composited on the world mask, overlap flagged
  _C1_LP_BEFORE_AFTER.png    LP prior-run candidate vs dry-matched candidate, side by side

Diagnostic rendering only. Adopts nothing.
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "ChatGPT/physical_model/scripts"))
import c1_registration_review_v1 as geom
from connected_components_v2 import components
geom.components = components

GEN = PROJECT / "ChatGPT/physical_model/outputs/hill_art_v3_20260918_01"
NEW = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918"
WORLD = PROJECT / "v3_new_world/modeling/intermediates/rf1/c1/_world_land_red8.npy"
OUT = NEW

PAPER = (242, 239, 233)
SEA = (214, 219, 226)
WORLD_LAND = (188, 194, 179)
AGREE = (72, 104, 72)
DETAIL_ONLY = (206, 88, 64)
WORLD_ONLY = (84, 122, 196)
FRESH = (150, 100, 182)
CLASH = (230, 190, 40)


def placed_masks(slug, transform_json):
    t = json.loads(Path(transform_json).read_text(encoding="utf-8"))
    tr = geom.Transform(tuple(t["source_shape"]), tuple(t["reduced_shape"]), t["reflect"],
                        t["rotation_deg"], tuple(t["crop_yxyx"]), tuple(t["scaled_shape"]),
                        tuple(t["offset_yx"]), tuple(t["world_shape"]), t["nominal_scale"])
    with np.load(GEN / slug / f"intermediates/rf1/{slug}_rf1_masks.npz", allow_pickle=False) as z:
        return tr.apply(z["land"]), tr.apply(z["lakes"])


def label(img, lines, y=8):
    d = ImageDraw.Draw(img)
    for i, s in enumerate(lines):
        d.text((10, y + i * 14), s, fill=(20, 20, 20))
    return img


def main():
    world = np.load(WORLD, allow_pickle=False)
    # Only dirs with a candidate_transform.json are continents; auxiliary subdirectories
    # (e.g. authored_islands/) are not and used to crash this enumeration.
    slugs = sorted(p.name for p in NEW.iterdir()
                   if p.is_dir() and (p / "candidate_transform.json").exists())

    union = np.zeros(world.shape, bool)
    clash = np.zeros(world.shape, bool)
    fresh_all = np.zeros(world.shape, bool)
    for s in slugs:
        land, lakes = placed_masks(s, NEW / s / "candidate_transform.json")
        clash |= union & land
        union |= land
        fresh_all |= lakes

    rgb = np.full((*world.shape, 3), SEA, np.uint8)
    rgb[world] = WORLD_LAND
    rgb[union & ~world] = DETAIL_ONLY
    rgb[world & ~union] = WORLD_ONLY
    rgb[union & world] = AGREE
    rgb[fresh_all] = FRESH
    rgb[clash] = CLASH

    scale = 2
    img = Image.fromarray(rgb).resize((world.shape[1] * scale, world.shape[0] * scale), Image.NEAREST)
    canvas = Image.new("RGB", (img.width, img.height + 56), PAPER)
    canvas.paste(img, (0, 56))
    label(canvas, [
        "Cearoi C1 - ten dry-matched candidate placements on the world mask. PROPOSALS, not adopted.",
        "Green both agree   Red detail sheet only   Blue world only (R5-4: these survive)   "
        "Purple freshwater   Yellow continent overlap",
        f"world-only cells {int((world & ~union).sum())}   detail-only {int((union & ~world).sum())}   "
        f"overlap between continents {int(clash.sum())}",
    ])
    canvas.save(OUT / "_C1_WORLD_DRYMATCHED.png")
    print(f"wrote {OUT / '_C1_WORLD_DRYMATCHED.png'}  ({canvas.width}x{canvas.height})")

    prior = PROJECT / "ChatGPT/physical_model/outputs/hill_art_v3_20260918_01/lp/placement"
    panels = []
    for name, tj in (("prior run - pinned at scale bound 1.060", prior / "candidate_transform.json"),
                     ("dry-matched - interior optimum 1.035", NEW / "lp/candidate_transform.json")):
        land, lakes = placed_masks("lp", tj)
        r = np.full((*world.shape, 3), SEA, np.uint8)
        r[world] = WORLD_LAND
        r[land & ~world] = DETAIL_ONLY
        r[world & ~land] = WORLD_ONLY
        r[land & world] = AGREE
        r[lakes] = FRESH
        panels.append((name, Image.fromarray(r)))

    w, h = panels[0][1].size
    cmp_img = Image.new("RGB", (w, h * 2 + 84), PAPER)
    for i, (name, p) in enumerate(panels):
        cmp_img.paste(p, (0, 56 + i * h))
        ImageDraw.Draw(cmp_img).text((10, 42 + i * h + i * 14), name, fill=(20, 20, 20))
    label(cmp_img, [
        "Lishan-Palantine: prior run vs dry-matched refit. PROPOSALS, not adopted.",
        "Green agree   Red detail only   Blue world only   Purple freshwater",
    ])
    cmp_img.save(OUT / "_C1_LP_BEFORE_AFTER.png")
    print(f"wrote {OUT / '_C1_LP_BEFORE_AFTER.png'}")


if __name__ == "__main__":
    main()
