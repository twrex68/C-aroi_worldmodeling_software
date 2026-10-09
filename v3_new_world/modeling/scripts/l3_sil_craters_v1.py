"""Sil craters (R8-3: AFTER erosion; R40-2) -> heights v15 (LP sheet).

The four canon craters of the Riftlands, cut into the approved v14 bed at
the drawn glyph CENTROIDS (resolved_fields `sil` mask) with canon depths
and widths (derivation 11; R-B1-3/R-B1-3b: the glyphs are drawn oversized,
widths come from canon). Formula = the previously-applied canonical form
(l3_continent_rf1 §7), metric-true at native resolution:

    z <- z + (floor - z) * exp(-d_km^2 / (2 sigma^2)),  sigma = width/2

assigned by DESCENDING drawn glyph area:
    Sil Eterna   floor -3630 m, width 8 km   (largest glyph)
    Sil Noxa     floor -2500 m, width 6 km
    Sil Inferma  floor -2260 m, width 5 km
    Sil Arctinis floor -2180 m, width 4 km

The pits override every mask inside their canon windows (a canon feature
stage, not erosion: R8-3 authorizes the cut; the Riftlands anomaly is the
craters' home, R16-2). Gates: each crater bottom hits its canon floor
exactly; ALL change is confined to the four windows; everything else
byte-identical to v14. Output: sparse heights_v15_20260921_v1/lp_* +
tinted confirm plate (crater crop + Eterna cross-section).
"""
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_native_geom_v1 as G
import cearoi_render_v1 as RD

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
V14 = RF / "heights_v14_20260920_v1"
OUT = RF / "heights_v15_20260921_v1"
PUB = PROJECT / "Review/overlays and ai output"
SIL_SRC = (PROJECT / "ChatGPT/physical_model/outputs/"
           "inner_foothills_v4_20260918_01/lp/resolved_fields.npz")
SLUG = "lp"
CANON = [("Sil Eterna", -3630.0, 8.0), ("Sil Noxa", -2500.0, 6.0),
         ("Sil Inferma", -2260.0, 5.0), ("Sil Arctinis", -2180.0, 4.0)]


def main():
    OUT.mkdir(exist_ok=True)
    if (OUT / f"{SLUG}_elev_v15.npy").exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    z = np.load(V14 / f"{SLUG}_elev_v14.npy").astype(np.float32)
    z14 = z.copy()
    H, W = z.shape
    sil = np.load(SIL_SRC, allow_pickle=False)["sil"] > 0
    lab, n = ndimage.label(sil, np.ones((3, 3), bool))
    assert n == 4, f"canon says FOUR craters, found {n}"
    glyphs = []
    for i in range(1, 5):
        ys, xs = np.nonzero(lab == i)
        glyphs.append((len(ys), float(ys.mean()), float(xs.mean())))
    glyphs.sort(key=lambda g: -g[0])          # descending drawn size
    nt = G.NativeTransform.from_json(
        RF / f"c1/refit_drymatched_20260918/{SLUG}/candidate_transform.json")
    c0, cy, cx = nt.lat_affine()
    rows = []
    for (area, gy, gx), (name, floor, wk) in zip(glyphs, CANON):
        gy, gx = float(round(gy)), float(round(gx))   # on-pixel center:
        #                       the center cell gets pit = 1.0 exactly, so
        #                       the canon floor is hit exactly (as the
        #                       original R-B1-3 implementation did)
        lat_c = c0 + cy * gy + cx * gx
        dy_km, dx_km = (float(v) for v in nt.step_km(lat_c))
        sig = wk / 2.0
        r_py = int(np.ceil(4 * sig / dy_km))
        r_px = int(np.ceil(4 * sig / dx_km))
        y0, y1 = max(0, int(gy) - r_py), min(H, int(gy) + r_py + 1)
        x0, x1 = max(0, int(gx) - r_px), min(W, int(gx) + r_px + 1)
        wy = (np.arange(y0, y1)[:, None] - gy) * dy_km
        wx = (np.arange(x0, x1)[None, :] - gx) * dx_km
        pit = np.exp(-(wy ** 2 + wx ** 2) / (2 * sig * sig)) \
            .astype(np.float32)
        b = z[y0:y1, x0:x1]
        z[y0:y1, x0:x1] = b + (np.float32(floor) - b) * pit
        got = float(z[y0:y1, x0:x1].min())
        rows.append(dict(name=name, drawn_px=int(area),
                         center_yx=[round(gy, 1), round(gx, 1)],
                         floor_m=floor, width_km=wk,
                         window=[y0, x0, y1, x1],
                         achieved_floor_m=round(got, 1)))
        assert abs(got - floor) < 1.0, (name, got, floor)
    diff = z != z14
    win = np.zeros((H, W), bool)
    for r in rows:
        y0, x0, y1, x1 = r["window"]
        win[y0:y1, x0:x1] = True
    assert not (diff & ~win).any(), "change must be confined to the windows"
    np.save(OUT / f"{SLUG}_elev_v15.npy", z)
    (OUT / f"{SLUG}_elev_v15.json").write_text(json.dumps(dict(
        producer=Path(__file__).name, slug=SLUG, generation="v15",
        date=str(date.today()),
        authority="R40-2 on R8-3 (craters AFTER erosion); derivation 11 "
                  "canon depths/widths (R-B1-3/R-B1-3b); base = approved "
                  "v14 (R40-1)",
        base="heights_v14_20260920_v1/lp_elev_v14.npy",
        craters=rows,
        gates=dict(floors_exact=True, change_confined_to_windows=True,
                   outside_bitexact=True)), indent=1), encoding="utf-8")

    # ---- confirm plate ----------------------------------------------------------
    pz = np.load(RF / "partition_20260920_v3/lp_partition.npz",
                 allow_pickle=False)
    cls, lake = pz["cls"], pz["lake_id"]
    ys = [r["center_yx"][0] for r in rows]
    xs = [r["center_yx"][1] for r in rows]
    cyc, cxc = int(np.mean(ys)), int(np.mean(xs))
    S = 640
    sl = (slice(cyc - S, cyc + S), slice(cxc - S, cxc + S))
    dy_km, dx_km = nt.mean_step_km()
    img = RD.render(z[sl], 0.5 * (dy_km + dx_km), cls[sl], lake[sl])
    im = Image.fromarray(img)
    dr = ImageDraw.Draw(im)
    f14 = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
    f18 = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    for r in rows:
        py, px = r["center_yx"][0] - (cyc - S), r["center_yx"][1] - (cxc - S)
        dr.ellipse([px - 5, py - 5, px + 5, py + 5], outline=(255, 0, 0),
                   width=2)
        dr.text((px + 8, py - 8), f"{r['name']} ({r['floor_m']:.0f} m, "
                f"{r['width_km']:.0f} km)", font=f14, fill=(120, 0, 0))
    dr.rectangle([4, 4, 900, 46], fill=(248, 246, 240))
    dr.text((10, 8), "SIL CRATERS cut into approved v14 (R40-2/R8-3; "
            "derivation-11 canon depths/widths)", font=f18, fill=(0, 0, 0))
    dr.text((10, 28), "Gaussian pits to ABSOLUTE canon floors; change "
            "confined to the four windows; floors hit exactly.", font=f14,
            fill=(0, 0, 0))
    # Eterna cross-section strip
    et = rows[0]
    ey, ex = int(et["center_yx"][0]), int(et["center_yx"][1])
    prof15 = z[ey, ex - 60:ex + 60].astype(float)
    prof14 = z14[ey, ex - 60:ex + 60].astype(float)
    gw, gh, gx0, gy0 = 500, 150, 10, 2 * S - 170
    dr.rectangle([gx0 - 6, gy0 - 22, gx0 + gw + 6, gy0 + gh + 6],
                 fill=(248, 246, 240))
    lo, hi = min(prof15.min(), prof14.min()), max(prof15.max(),
                                                  prof14.max())
    for prof, col in ((prof14, (120, 120, 120)), (prof15, (180, 30, 30))):
        pts = [(gx0 + i / len(prof) * gw,
                gy0 + gh - (p - lo) / max(hi - lo, 1) * gh)
               for i, p in enumerate(prof)]
        dr.line(pts, fill=col, width=2)
    dr.text((gx0, gy0 - 20), f"Sil Eterna cross-section: gray = v14, red "
            f"= v15 (floor {et['achieved_floor_m']:.0f} m)", font=f14,
            fill=(0, 0, 0))
    im.save(OUT / "lp_sil_craters_confirm_plate.png")
    im.save(PUB / "lp_sil_craters_confirm_plate.png")
    for r in rows:
        print(f"  {r['name']}: floor {r['achieved_floor_m']} m "
              f"(canon {r['floor_m']}), width {r['width_km']} km, "
              f"drawn {r['drawn_px']} px")
    print("SIL_OK: 4 craters cut; outside windows bit-exact")


if __name__ == "__main__":
    main()
