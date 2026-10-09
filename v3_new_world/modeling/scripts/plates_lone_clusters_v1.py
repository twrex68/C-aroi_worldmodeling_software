"""Classification plate for multi-stamp uncircled lone components (ADQ-13).

The two author exemplars conflict with any simple geometric rule: LP-252 (6.7 stamps, one
component) is a MODEST RANGE (R17-1/C2), Ela Tarëm-67 (3.2 stamps, one component) is a
DRAMATIC LONE MOUNTAIN (R17-1/D). Heights differ greatly (~2,950 vs ~6,200), so per the
master prompt's ask-don't-decide rule every multi-stamp (>= 2 stamps of ink) uncircled
component — 65 world-wide — is plated for the author to classify by ID:
reply "D" (dramatic massif, prominence-forward) or "R" (modest micro-range, ~2,950 band),
e.g. "all R except ET-67, KU-305" or per-ID lines. Singles are unaffected (E relation).

Crops come from the flat sheets (R16-1), looked up in Review/ or the reorganized
Review/Cearoi reference images/ (R16-6).
"""
import json, shutil
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path(__file__).resolve().parents[3]
REVIEW = PROJECT / "Review"
RANGES = PROJECT / "v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3"
OUT = PROJECT / "v3_new_world/modeling/intermediates/rf1/plates_20260919_v3"
PUB = REVIEW / "overlays and ai output"

ART = {
    "lp": "Lishan and Palantine V2 flat hill extent.png",
    "alturasia": "Altruëasia v2 flat hill extent.png",
    "arisca_ulthwain": "Arisca and ulthwain flat hill extent.png",
    "ela_tarem": "Ela Tarëm hill extent.png",
    "kal_torith": "Kal Torith flat hill extent.png",
    "kal_ushar": "Kal Ushar update flat zoom hill extent.png",
    "karas_guran": "Karas Guran flat hill extent.png",
    "kethara": "Kethara Detail flat hill extent.png",
    "maris": "Maris Flat hill extent.png",
    "sironia": "Sironia flat hill extent.png",
    "polnaria": "Polnaria V2 with hills.png",
}
PFX = {"lp": "LP", "alturasia": "ALT", "arisca_ulthwain": "AU", "ela_tarem": "ET",
       "kal_torith": "KT", "kal_ushar": "KU", "karas_guran": "KG", "kethara": "KE",
       "maris": "MA", "sironia": "SI", "polnaria": "PO"}
S8 = np.ones((3, 3), bool)


def art_path(slug):
    for base in (REVIEW, REVIEW / "Cearoi reference images"):
        p = base / ART[slug]
        if p.exists():
            return p
    raise FileNotFoundError(ART[slug])


def font(sz, bold=True):
    return ImageFont.truetype(f"C:/Windows/Fonts/{'arialbd' if bold else 'arial'}.ttf", sz)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tiles = []
    rep = {"producer": Path(__file__).name, "date": str(date.today()),
           "authority": "ADQ-13; R17-1 exemplars; ask-dont-decide (master prompt §2)",
           "components": []}
    for slug in ART:
        z = np.load(RANGES / f"{slug}_ranges.npz", allow_pickle=False)
        meta = json.loads(str(z["_meta"]))
        stamp_px = meta["characteristic_stamp_px"]
        lone = z["lone_mnt"] | z["amb_mnt"]
        ll, ln = ndimage.label(lone, S8)
        a = np.bincount(ll.ravel(), minlength=ln + 1); a[0] = 0
        comps = np.flatnonzero(a >= 2 * stamp_px)
        if not len(comps):
            continue
        src = Image.open(art_path(slug)).convert("RGB")
        for ci in comps:
            ys, xs = np.nonzero(ll == ci)
            y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
            pad = int(0.6 * max(y1 - y0, x1 - x0)) + 60
            c = src.crop((max(0, x0 - pad), max(0, y0 - pad),
                          min(src.width, x1 + pad), min(src.height, y1 + pad)))
            s = 236 / max(c.size)
            c = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))))
            tile = Image.new("RGB", (240, 268), (250, 247, 240))
            tile.paste(c, ((240 - c.width) // 2, (238 - c.height) // 2))
            dd = ImageDraw.Draw(tile)
            ox, oy = (240 - c.width) // 2, (238 - c.height) // 2
            dd.rectangle([ox + (x0 - max(0, x0 - pad)) * s - 5,
                          oy + (y0 - max(0, y0 - pad)) * s - 5,
                          ox + (x1 - max(0, x0 - pad)) * s + 5,
                          oy + (y1 - max(0, y0 - pad)) * s + 5],
                         outline=(230, 30, 30), width=3)
            iid = f"{PFX[slug]}-{ci}"
            note = ""
            if slug == "lp" and ci == 252:
                note = "  =your C2 (R)"
            if slug == "ela_tarem" and ci == 67:
                note = "  =your D"
            dd.rectangle([0, 238, 240, 268], fill=(255, 255, 255))
            dd.text((6, 241), f"{iid}  {a[ci] / stamp_px:.1f} stamps{note}",
                    font=font(15), fill=(0, 0, 0))
            tiles.append(tile)
            rep["components"].append({"id": iid, "slug": slug, "component": int(ci),
                                      "stamps": round(float(a[ci] / stamp_px), 2)})
    cols = 7
    rows = (len(tiles) + cols - 1) // cols
    W, Hh = cols * 248 + 20, rows * 276 + 130
    sheet = Image.new("RGB", (W, Hh), (245, 240, 230))
    d = ImageDraw.Draw(sheet)
    d.text((14, 10), "Multi-stamp lone components — classify each by ID (ADQ-13)",
           font=font(26), fill=(0, 0, 0))
    d.text((14, 46), "D = dramatic lone massif (prominence-forward, like your Ela Tarëm "
                     "circle)   ·   R = modest micro-range (~2,950 m band, like LP-252).\n"
                     "Shorthand welcome: e.g. \"all R except ET-67, KU-305\". Red box marks "
                     "the component; neighbours in a crop are separate.",
           font=font(16, False), fill=(50, 50, 50))
    for i, t in enumerate(tiles):
        sheet.paste(t, (10 + (i % cols) * 248, 110 + (i // cols) * 276))
    sheet.save(OUT / "plate_LONE_CLUSTERS_v1.png")
    (OUT / "lone_clusters_report.json").write_text(json.dumps(rep, indent=2),
                                                  encoding="utf-8")
    shutil.copy2(OUT / "plate_LONE_CLUSTERS_v1.png", PUB / "plate_LONE_CLUSTERS_v1.png")
    print(f"PLATE_OK {len(tiles)} components")


if __name__ == "__main__":
    main()
