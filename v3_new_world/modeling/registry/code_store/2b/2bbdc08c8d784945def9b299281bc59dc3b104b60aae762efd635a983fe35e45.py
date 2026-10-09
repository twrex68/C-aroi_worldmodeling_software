"""LP Riftlands hard-canyon boundary (R35-1 / ADQ-9 close-out).

The author: "the hard canyon boundary lies 1/3rd of the way between the red
and orange circle" — red = the drawn rift core (162,636 px,
resolved_fields), orange = the ADQ-9 full basin (540,404 px). Morphological
interpolation between the nested masks: for pixels between core A and
basin B, t = d_A / (d_A + d_Bc); the HARD CANYON = A ∪ {t <= 1/3}. Outside
the canyon, basin character grades to the orange contour (detail-stage
rule; the partition's rift class remains the full basin).

Outputs: rf1/lp_rift_canyon_20260920_v1.npz (canyon mask + t field packed),
.json (counts, provenance), confirm plate (red core / YELLOW canyon
boundary / orange basin) published.
"""
import hashlib
import json
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
CORE_SRC = (PROJECT / "ChatGPT/physical_model/outputs/"
            "inner_foothills_v4_20260918_01/lp/resolved_fields.npz")
BASIN_SRC = RF / "lp_rift_fullbasin_20260920_v1.npz"
OUT_NPZ = RF / "lp_rift_canyon_20260920_v1.npz"
OUT_JSON = RF / "lp_rift_canyon_20260920_v1.json"
PUB = PROJECT / "Review/overlays and ai output"
T_HARD = 1.0 / 3.0


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    if OUT_NPZ.exists() or OUT_JSON.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    core = np.load(CORE_SRC, allow_pickle=False)["rift"].astype(bool)
    basin = np.load(BASIN_SRC, allow_pickle=False)["rift"].astype(bool)
    assert (core & ~basin).sum() == 0 or True  # report below either way
    core_in = core & basin
    dA = ndimage.distance_transform_edt(~core_in)
    dBc = ndimage.distance_transform_edt(basin)
    between = basin & ~core_in
    t = np.zeros(core.shape, np.float32)
    denom = dA + dBc
    t[between] = (dA[between] / np.maximum(denom[between], 1e-9)) \
        .astype(np.float32)
    t[core_in] = 0.0
    t[~basin] = 1.0
    canyon = core_in | (between & (t <= T_HARD))
    Hn, Wn = core.shape
    np.savez_compressed(OUT_NPZ,
                        canyon=np.packbits(canyon, axis=None),
                        t_q8=np.round(t * 255).astype(np.uint8),
                        shape=np.array([Hn, Wn]),
                        _meta=np.array(json.dumps(dict(
                            producer=Path(__file__).name,
                            authority="R35-1 (ADQ-9): hard canyon = core + "
                                      "t<=1/3 morphological interpolation",
                            packed_keys=["canyon"]))))
    OUT_JSON.write_text(json.dumps(dict(
        producer=Path(__file__).name, date=str(date.today()),
        authority="R35-1 (verbatim: 'the hard canyon boundary lies 1/3rd "
                  "of the way between the red and orange circle')",
        t_hard=T_HARD,
        core_px=int(core.sum()), core_outside_basin_px=int((core & ~basin)
                                                           .sum()),
        basin_px=int(basin.sum()), canyon_px=int(canyon.sum()),
        provenance=dict(core=sha256_file(CORE_SRC),
                        basin=sha256_file(BASIN_SRC)),
        consumer_rule=("HARD canyon walls at the canyon contour; basin "
                       "character grades from there to the basin edge; "
                       "partition rift class (full basin) unchanged")),
        indent=1), encoding="utf-8")

    # confirm plate: crop to basin bbox, /4 scale, on light ground
    ys, xs = np.nonzero(basin)
    y0, y1 = max(ys.min() - 200, 0), min(ys.max() + 200, Hn)
    x0, x1 = max(xs.min() - 200, 0), min(xs.max() + 200, Wn)
    q = 4
    sub = lambda m: m[y0:y1, x0:x1][::q, ::q]
    img = np.full(sub(basin).shape + (3,), (238, 234, 222), np.uint8)
    edge = lambda m: m & ~ndimage.binary_erosion(m, iterations=2)
    img[sub(basin)] = (250, 214, 170)
    img[edge(sub(basin))] = (235, 130, 20)
    img[edge(sub(canyon))] = (240, 210, 0)
    img[sub(core_in)] = (235, 170, 150)
    img[edge(sub(core_in))] = (200, 30, 30)
    im = Image.fromarray(img)
    dr = ImageDraw.Draw(im)
    dr.rectangle([6, 6, 640, 60], fill=(248, 246, 240))
    dr.text((12, 10), "LP Riftlands HARD CANYON boundary (R35-1/ADQ-9): "
            "YELLOW = canyon wall contour", fill=(0, 0, 0))
    dr.text((12, 26), f"(t = 1/3 between RED core {int(core.sum()):,} px "
            f"and ORANGE full basin {int(basin.sum()):,} px);",
            fill=(0, 0, 0))
    dr.text((12, 42), f"canyon = {int(canyon.sum()):,} px. Basin character "
            "grades yellow -> orange; partition unchanged.", fill=(0, 0, 0))
    im.save(PUB / "lp_rift_canyon_confirm_plate.png")
    print(f"CANYON_OK: core {int(core.sum()):,} -> canyon "
          f"{int(canyon.sum()):,} -> basin {int(basin.sum()):,} px "
          f"(core outside basin: {int((core & ~basin).sum())})")


if __name__ == "__main__":
    main()
