"""Scratch (2026-09-26, handoff check): hill cells HELD FLAT on their R19 cap in the candidates.
The Stage D report's hill_at_cap_share (cells within 5 m of the ceiling) stayed at 9-11% after the v13 soft ceiling
(F31). This finds the cells within 0.5 m of the cap (record + 100 m), splits the Stage D START from the field start,
follows them to the final surface, and renders the largest patch at physical proportions with the flat cells outlined.

    python hill_cap_check.py <out_dir>
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scratch_2026-09-25"))
from render_phys import phys, tint_shade  # noqa: E402

RF = HERE.parents[2] / "intermediates/rf1"
SETS = [("ela_tarem", "uplift_field_20260926_v4_ela_tarem", "partition_20260925_v17e_ela_tarem",
         "mountain_lem_20260926_v4_ela_tarem", "drainage_integrity_20260926_v4_ela_tarem"),
        ("lp", "uplift_field_20260926_v4_lp", "partition_20260924_v17d_lp",
         "mountain_lem_20260926_v5_lp", "drainage_integrity_20260926_v5_lp")]
KMPX = 1.0
CROP = 200


def pct(a, q=(10, 50, 90)):
    return [round(float(v), 1) for v in np.percentile(a, q)] if a.size else None


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    rep = {}
    for slug, fld, part, lem, integ in SETS:
        F = np.load(RF / fld / f"{slug}_uplift_field.npz")
        ceil = F["ceiling"].astype(np.float64); zst = F["z_start"].astype(np.float64); upl = F["upl_type"]
        P = np.load(RF / part / f"{slug}_partition.npz"); cls = P["cls"]; lid = P["lake_id"]
        zr = np.asarray(np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r"), np.float64)
        dom = np.load(RF / lem / f"{slug}_lem_domain.npy")
        z = np.asarray(np.load(RF / lem / f"{slug}_lem.npy", mmap_mode="r"), np.float64)
        zs = np.asarray(np.load(RF / lem / f"{slug}_lem_start.npy", mmap_mode="r"), np.float64)
        zf = np.asarray(np.load(RF / integ / f"{slug}_elev_integrity.npy", mmap_mode="r"), np.float64)
        hm = dom & (cls == 6) & np.isfinite(ceil)
        flat = hm & (z >= ceil - 0.5)
        lab, n = ndimage.label(flat, np.ones((3, 3), bool))
        sz = np.bincount(lab.ravel())[1:]
        big = np.argmax(sz) + 1
        ys, xs = np.nonzero(lab == big)
        cy, cx = int(ys.mean()), int(xs.mean())
        # the flat cells on the FINAL surface: still within 0.5 m of the cap?
        still = flat & (zf >= ceil - 0.5)
        # local relief of the final surface over 5x5 cells, flat cells vs other hills
        mx = ndimage.maximum_filter(zf, 5); mn = ndimage.minimum_filter(zf, 5); rel = mx - mn
        r = dict(domain_hills=int(hm.sum()),
                 within_5m=round(float((hm & (z >= ceil - 5.0)).sum() / hm.sum()), 4),
                 within_0p5m=int(flat.sum()), within_0p5m_share=round(float(flat.sum() / hm.sum()), 4),
                 in_uplands=int((flat & (upl > 0)).sum()),
                 ceiling_minus_record=pct((ceil - zr)[flat]),
                 field_start_minus_record=pct((zst - zr)[flat]),
                 stageD_start_minus_record=pct((zs - zr)[flat]),
                 stageD_start_minus_field_start=pct((zs - zst)[flat]),
                 still_flat_on_final=int(still.sum()),
                 final_relief_5cell_p50=dict(flat=pct(rel[flat], (50,)), other_hills=pct(rel[hm & ~flat], (50,))),
                 patches=int(n), patch_px_p50_p90_max=[float(np.percentile(sz, 50)), float(np.percentile(sz, 90)), int(sz.max())],
                 px_in_patches_ge_50=int(sz[sz >= 50].sum()), largest_patch_yx=[cy, cx])
        rep[slug] = r
        print(slug, json.dumps(r))
        y0 = max(0, cy - CROP // 2); x0 = max(0, cx - CROP // 2)
        zc = zf[y0:y0 + CROP, x0:x0 + CROP]
        wat = (np.isin(cls[y0:y0 + CROP, x0:x0 + CROP], (0, 1, 2)) | (lid[y0:y0 + CROP, x0:x0 + CROP] > 0))
        zp, wp, inside = phys(zc, wat, slug, y0, x0, KMPX)
        im = tint_shade(zp, wp, KMPX); im[~inside] = (230, 230, 230)
        fp, _, _ = phys(flat[y0:y0 + CROP, x0:x0 + CROP].astype(np.float64), wat, slug, y0, x0, KMPX)
        edge = (fp > 0.5) & ~ndimage.binary_erosion(fp > 0.5)
        im2 = im.copy(); im2[edge] = (220, 30, 30)
        pa, pb = Image.fromarray(im), Image.fromarray(im2)
        W_, H_ = pa.size
        cv = Image.new("RGB", (2 * W_ + 8, H_ + 22), (245, 245, 245))
        cv.paste(pa, (0, 22)); cv.paste(pb, (W_ + 8, 22))
        ImageDraw.Draw(cv).text((4, 4), f"{slug} final surface, largest hill patch held on the R19 cap (red outline), "
                                          f"native {y0},{x0} {CROP}px, {KMPX} km/px", fill=(0, 0, 0))
        cv.save(out / f"hill_cap_{slug}.png")
    (out / "hill_cap_check.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print("wrote", out)


main()
