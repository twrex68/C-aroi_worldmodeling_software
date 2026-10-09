"""Polnaria hill-art extraction, R3 rules, adapted to a polar sheet with a drawn graticule.

Source: Review/Polnaria V2 with hills.png, 8192x8192, south-polar azimuthal equidistant,
centre = south pole, rim = 25 deg colatitude (65 S), per intermediates/polnaria_polar.json.

Polnaria is the eleventh sheet and differs from the ten in three ways that stop
`separate_hill_art_v3.py` being reused verbatim:

1. Its land fill is pale KHAKI, not the green the R3 script tests for, so every land pixel
   would fall into `ink` and the whole continent would become one glyph component.
2. The sheet carries a drawn graticule -- meridians, dashed parallels, a title block, rim
   labels and an "S Pole" cross -- over the land. The ten were flat no-grid exports.
3. Outside the polar disc is white page, which is neither land nor ocean.

R3's actual rule is kept: a mountain glyph is ink carrying snow-cap seeds; brown rounded ink is
rough-country extent; the mountain-ink fringe is NOT an automatic foothill belt.

Annotation is rejected by CHROMATICITY, not by geometry or by differencing an older base sheet
(which R3 forbids). Graticule lines, text and the pole marker are neutral greys -- r=g=b. Every
drawn terrain mark carries colour: hills are warm brown, mountains carry cool blue-grey shading
and snow. A connected ink group with no warm and no cool pixels is annotation and is dropped.
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path(__file__).resolve().parents[3]
SRC = PROJECT / "Review/Polnaria V2 with hills.png"
POLAR = PROJECT / "v3_new_world/modeling/intermediates/polnaria_polar.json"
S8 = np.ones((3, 3), bool)

SNOW_SEED_PX = 9      # R3's value, on the full ink mask. (Historical note: R3 uses 9. On NON-WARM ink the hill fields can no
                      # longer bridge, so a lower count is safe and recovers the small lone
                      # stamps. Measured group counts by threshold: 1 -> 44 groups (admits two
                      # contaminated 198k-px groups), 2/3/5 -> 42 groups, 9 -> 40. The band
                      # [2,8] is empty, so 5 sits in a measured gap rather than on a cliff.
HILL_MIN_PX = 200     # R3's brown-hill minimum area, unchanged
SUPPORT_DILATE = 5    # R3's mountain support dilation, unchanged
COAST_BAND_PX = 14    # coastline stroke width plus antialiasing, measured on this sheet
MNT_MIN_PX = 400      # drop specks; the smallest genuine lone stamp measures well above this


def sha256(p):
    import hashlib
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(4 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=True)

    rgb = np.asarray(Image.open(SRC).convert("RGB"))
    H, W, _ = rgb.shape
    r = rgb[..., 0].astype(np.int16)
    g = rgb[..., 1].astype(np.int16)
    b = rgb[..., 2].astype(np.int16)
    lum = ((r.astype(np.int32) + g + b) // 3).astype(np.int16)

    # --- frame ------------------------------------------------------------------------------
    bg = (r >= 240) & (g >= 240) & (b >= 240)          # white page outside the polar disc
    water = (b - r > 15) & ~bg                          # ocean inside the disc
    base = (np.abs(r - g) <= 12) & (g - b >= 12) & (g - b <= 42) & (lum >= 170)  # khaki land fill
    neutral_pre = (np.abs(r - g) <= 5) & (np.abs(g - b) <= 5)

    disc = ~bg
    # The drawn coastline is a neutral dark stroke on the land/ocean boundary -- cartographic
    # linework, like the graticule, not terrain. It must be removed BEFORE components are formed:
    # it runs unbroken around the whole continent, touches many ranges, and where it is
    # antialiased against the pale blue ocean it produces bright bluish pixels that the snow-cap
    # test counts as seeds. Left in, it becomes a mountain component ringing every coast.
    coast_band = ndimage.binary_dilation(water, S8, iterations=COAST_BAND_PX) & ~water
    coast_stroke = coast_band & neutral_pre & (lum < 140)
    ink = disc & ~water & ~base & ~coast_stroke

    # --- chromatic content, used to tell terrain marks from annotation ----------------------
    warm = (r > b + 20) & (r >= g) & (lum < 215)                   # brown hill / rock
    cool = (b >= r + 6) & (lum >= 150)                             # blue-grey shading and snow
    snow = (np.minimum(np.minimum(r, g), b) > 150) & (b >= r) & (lum >= 185)
    neutral = neutral_pre
    del r, g, b
    snow &= ~coast_band   # no seeding a mountain from the coastline's antialiased edge

    # --- annotation groups, on the full ink mask --------------------------------------------
    closed = ndimage.binary_closing(ink, structure=S8, iterations=2)
    lab, n = ndimage.label(closed, structure=S8)
    idx = np.arange(n + 1)
    n_warm = np.bincount(lab[warm], minlength=n + 1)
    n_cool = np.bincount(lab[cool], minlength=n + 1)
    annotation = (n_warm == 0) & (n_cool == 0) & (idx > 0)
    annot = annotation[lab]
    del lab, closed

    # --- mountains, on the FULL ink mask (R7-1 whole-stamp; NON-WARM method rejected) -------
    # Seeding mountains from components of the full ink mask fails on this sheet. Lone mountain
    # stamps are drawn sitting ON brown hill mounds, the 2px closing merges the two, and the
    # merged group carries 1-2 snow pixels against ~100,000 px of hill -- far below any sane
    # seed count, so the stamp is dropped. Measured: 211 groups with zero snow (hill fields),
    # 28 with >=9 (ranges), and exactly 2 in between, both ~100k px hill fields that had
    # swallowed a stamp. Lowering the seed count would flip those whole fields to mountain.
    #
    # The drawing already separates them by colour: hills are warm brown mounds, mountain
    # bodies are grey-green with blue-grey shading and snow. Labelling non-warm ink keeps a
    # range contiguous while refusing to bridge through hill ink, which recovers the lone
    # stamps without promoting the fields they sit on. A mountain's own brown lower slopes
    # fall to hill, which R3 accepts: hill ink marks the rough approach a mountain rises from.
    # R7-1: a mountain stamp is mountain IN FULL -- the lower-slope colour change is artistic
    # only. An earlier version of this script classified mountains on non-warm ink, which cut
    # every stamp's warm lower slopes away to hill and halved Polnaria's mountain share. The
    # whole-stamp treatment below is R3's original and is what R7-1 restores.
    mnt_ink = ink & ~annot
    mclosed = ndimage.binary_closing(mnt_ink, structure=S8, iterations=2)
    mlab, mn = ndimage.label(mclosed, structure=S8)
    marea = np.bincount(mlab.ravel(), minlength=mn + 1)
    m_snow = np.bincount(mlab[snow], minlength=mn + 1)
    midx = np.arange(mn + 1)
    mountain_comp = (m_snow >= SNOW_SEED_PX) & (midx > 0) & (marea >= MNT_MIN_PX)
    mountain = mountain_comp[mlab]
    del mlab, mclosed
    support = ndimage.binary_dilation(mountain, S8, iterations=SUPPORT_DILATE)

    hill_ink = warm & ~support & ~water & ~bg & ~annot
    hc = ndimage.binary_closing(hill_ink, structure=S8, iterations=2)
    hl, nh = ndimage.label(hc, structure=S8)
    ha = np.bincount(hl.ravel(), minlength=nh + 1)
    keep = ha >= HILL_MIN_PX
    keep[0] = False
    hill = keep[hl]

    # Land = what the ocean encloses. Filling holes in `disc & ~water` does NOT work: the
    # antialiased rim where the blue disc meets the white page forms a closed ring of non-water
    # non-background pixels, and fill_holes then floods the entire disc, returning the ocean as
    # land. Filling the OCEAN instead gives ocean plus everything it surrounds; subtracting the
    # ocean leaves exactly the land, and leaves any ocean-coloured interior water as water.
    land = ndimage.binary_fill_holes(water) & ~water & ~bg

    polar = json.loads(POLAR.read_text(encoding="utf-8"))
    ys, xs = np.where(water | land)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    rad = max(xs.max() - cx, cx - xs.min(), ys.max() - cy, cy - ys.min())

    meta = {
        "producer": Path(__file__).name,
        "author_ruling": "R3 extraction rules; R5 session. Polnaria mountains are real, then "
                         "reduced 20% for ice-cap erosion at the elevation step, Polnaria only.",
        "source": str(SRC), "source_sha256": sha256(SRC), "native_shape": [H, W],
        "projection": polar["projection"], "rim_colat_deg": polar["rim_colat_deg"],
        "disc_center_xy": [float(cx), float(cy)], "disc_radius_px": float(rad),
        "method": "khaki base test replaces the R3 green test; coastline stroke removed before "
                  "component forming; annotation rejected as ink groups with zero warm and zero "
                  "cool pixels; mountains are FULL-ink groups (R7-1 whole-stamp; the NON-WARM "
                  "ink method was rejected by R7-1) with >=9 snow seeds and "
                  ">=400px; brown hills exclude mountain support, closed, area>=200px",
        "status": "segmentation proposal; visual review required before elevation",
        "coast_stroke_px": int(coast_stroke.sum()),
        "counts": {"land_px": int(land.sum()), "ocean_px": int(water.sum()),
                   "ink_groups": int(n), "annotation_groups": int(annotation.sum()),
                   "annotation_px": int(annot.sum()),
                   "mountain_groups": int(mountain_comp.sum()), "mountain_px": int(mountain.sum()),
                   "hill_groups": int(keep.sum()), "hill_px": int(hill.sum())},
        "shares_of_land": {
            "mountain_pct": round(100 * float(mountain.sum()) / float(land.sum()), 3),
            "hill_pct": round(100 * float(hill.sum()) / float(land.sum()), 3),
            "annotation_pct": round(100 * float((annot & land).sum()) / float(land.sum()), 3)},
    }
    np.savez_compressed(a.output / "polnaria_rf1_masks.npz", land=land, ocean=water,
                        mountain=mountain, hill=hill, support=support, annotation=annot,
                        _meta=np.array(json.dumps(meta)))
    (a.output / "report.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    overlay = rgb.copy()
    overlay[annot] = (40, 40, 240)
    overlay[support] = (210, 40, 60)
    overlay[hill] = (235, 170, 30)
    im = Image.fromarray(overlay)
    im.thumbnail((1600, 1600))
    im.save(a.output / "_POLN_CLASSES.jpg", quality=92)
    for name, (x0, y0) in (("pole", (3900, 3900)), ("range", (4300, 3100)), ("hills", (3200, 4400))):
        Image.fromarray(overlay[y0:y0 + 700, x0:x0 + 700]).save(a.output / f"_POLN_crop_{name}.png")

    print(json.dumps(meta["counts"], indent=2))
    print(json.dumps(meta["shares_of_land"], indent=2))
    print(f"disc centre ({cx:.1f},{cy:.1f}) radius {rad:.1f} px")
    print(f"wrote {a.output}")


if __name__ == "__main__":
    main()
