"""hill_cap_check_v2.py (2026-09-26, day session): the D27 measure as a small tracked producer with arguments.

v1 (hill_cap_check.py, the handoff check) had the two candidate sets hard-coded. v2 takes one set on the command line
and writes hill_cap_check.json + hill_cap_<slug>.png into --out (refused if it exists). The measure is v1's: hill
cells within 0.5 m of the R19 cap (the FIELD ceiling, record + 100 m) in the Stage D result and still on it in the final
surface, the plateau-hill share of them, the 5-cell local relief of the final surface on flat cells vs other hills, and a
physical-proportion render of the largest patch with the flat cells outlined.

    python hill_cap_check_v2.py --slug S --field F --partition P --lem L --integrity I --out O
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scratch_2026-09-25"))
sys.path.insert(0, str(HERE.parents[1]))
from render_phys import phys, tint_shade  # noqa: E402

RF = HERE.parents[2] / "intermediates/rf1"
KMPX = 1.0
CROP = 200


def pct(a, q=(10, 50, 90)):
    return [round(float(v), 1) for v in np.percentile(a, q)] if a.size else None


def resolve(p):
    p = Path(p)
    return p if p.exists() else RF / p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--field", required=True)
    ap.add_argument("--partition", required=True)
    ap.add_argument("--lem", required=True)
    ap.add_argument("--integrity", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.mkdir(parents=True)
    slug = a.slug
    fld, part, lem, integ = resolve(a.field), resolve(a.partition), resolve(a.lem), resolve(a.integrity)
    F = np.load(fld / f"{slug}_uplift_field.npz")
    ceil = F["ceiling"].astype(np.float64); zst = F["z_start"].astype(np.float64); upl = F["upl_type"]
    P = np.load(part / f"{slug}_partition.npz"); cls = P["cls"]; lid = P["lake_id"]
    zr = np.asarray(np.load(part / f"{slug}_elev_feathered.npy", mmap_mode="r"), np.float64)
    dom = np.load(lem / f"{slug}_lem_domain.npy")
    z = np.asarray(np.load(lem / f"{slug}_lem.npy", mmap_mode="r"), np.float64)
    zs = np.asarray(np.load(lem / f"{slug}_lem_start.npy", mmap_mode="r"), np.float64)
    zf = np.asarray(np.load(integ / f"{slug}_elev_integrity.npy", mmap_mode="r"), np.float64)
    rep_d = json.loads((lem / "report.json").read_text(encoding="utf-8"))
    hm = dom & (cls == 6) & np.isfinite(ceil)
    flat = hm & (z >= ceil - 0.5)
    # the plateau hills: hill components touching an upland (the driver's rule: within 3 cells)
    lab_h, n_h = ndimage.label(cls == 6, np.ones((3, 3), bool))
    near = ndimage.binary_dilation(upl > 0, np.ones((3, 3), bool), 3)
    th = np.zeros(n_h + 1, bool); th[np.unique(lab_h[near & (lab_h > 0)])] = True; th[0] = False
    ph = th[lab_h] & dom & ~(upl > 0) & np.isfinite(ceil)
    lab, n = ndimage.label(flat, np.ones((3, 3), bool))
    sz = np.bincount(lab.ravel())[1:] if n else np.zeros(0, int)
    still = flat & (zf >= ceil - 0.5)
    mx = ndimage.maximum_filter(zf, 5); mn = ndimage.minimum_filter(zf, 5); rel = mx - mn
    r = dict(producer=Path(__file__).name, date=str(date.today()), slug=slug, inputs=dict(field=str(fld.name), partition=str(part.name), lem=str(lem.name), integrity=str(integ.name)),
             domain_hills=int(hm.sum()), plateau_hills=int(ph.sum()),
             within_5m=round(float((hm & (z >= ceil - 5.0)).sum() / max(hm.sum(), 1)), 4),
             within_0p5m=int(flat.sum()), within_0p5m_share=round(float(flat.sum() / max(hm.sum(), 1)), 4),
             within_0p5m_plateau_hills=int((flat & ph).sum()), plateau_hill_share_on_cap=round(float((flat & ph).sum() / max(ph.sum(), 1)), 4),
             in_uplands=int((flat & (upl > 0)).sum()),
             ceiling_minus_record=pct((ceil - zr)[flat]), field_start_minus_record=pct((zst - zr)[flat]),
             stageD_start_minus_record=pct((zs - zr)[flat]), stageD_start_minus_field_start=pct((zs - zst)[flat]),
             plateau_hills_final_minus_record=pct((zf - zr)[ph]), plateau_hills_relief_5cell=pct(rel[ph]),
             plateau_hills_smooth_share_lt_10m=round(float((rel[ph] < 10.0).mean()), 4) if ph.any() else None,
             still_flat_on_final=int(still.sum()),
             final_relief_5cell_p50=dict(flat=pct(rel[flat], (50,)), other_hills=pct(rel[hm & ~flat], (50,))),
             patches=int(n), patch_px_p50_p90_max=[float(np.percentile(sz, 50)), float(np.percentile(sz, 90)), int(sz.max())] if sz.size else None,
             px_in_patches_ge_50=int(sz[sz >= 50].sum()) if sz.size else 0,
             driver_report=dict(hill_at_cap_share=rep_d.get("hill_at_cap_share"), plateau_hill_ceiling_v16=rep_d.get("plateau_hill_ceiling_v16"),
                                plateau_hill_base_fit_v18=rep_d.get("plateau_hill_base_fit_v18"), all_green=rep_d.get("all_green")))
    if sz.size:
        big = int(np.argmax(sz)) + 1
        ys, xs = np.nonzero(lab == big)
        cy, cx = int(ys.mean()), int(xs.mean())
    else:
        ys, xs = np.nonzero(ph) if ph.any() else np.nonzero(hm)
        cy, cx = int(ys.mean()), int(xs.mean())
    r["largest_patch_yx"] = [cy, cx]
    print(slug, json.dumps(r))
    y0 = max(0, cy - CROP // 2); x0 = max(0, cx - CROP // 2)
    zc = zf[y0:y0 + CROP, x0:x0 + CROP]
    wat = (np.isin(cls[y0:y0 + CROP, x0:x0 + CROP], (0, 1, 2)) | (lid[y0:y0 + CROP, x0:x0 + CROP] > 0))
    zp, wp, inside = phys(zc, wat, slug, y0, x0, KMPX)
    im = tint_shade(zp, wp, KMPX); im[~inside] = (230, 230, 230)
    fp, _, _ = phys(ph[y0:y0 + CROP, x0:x0 + CROP].astype(np.float64), wat, slug, y0, x0, KMPX)
    edge = (fp > 0.5) & ~ndimage.binary_erosion(fp > 0.5)
    im2 = im.copy(); im2[edge] = (220, 30, 30)
    pa, pb = Image.fromarray(im), Image.fromarray(im2)
    W_, H_ = pa.size
    cv = Image.new("RGB", (2 * W_ + 8, H_ + 22), (245, 245, 245))
    cv.paste(pa, (0, 22)); cv.paste(pb, (W_ + 8, 22))
    ImageDraw.Draw(cv).text((4, 4), f"{slug} final surface {integ.name}: {r['within_0p5m']} hill cells on the R19 cap ({r['within_0p5m_share']:.1%}); "
                                      f"the plateau hills outlined (red) at native {y0},{x0} {CROP}px, {KMPX} km/px", fill=(0, 0, 0))
    cv.save(out / f"hill_cap_{slug}.png")
    (out / "hill_cap_check.json").write_text(json.dumps(r, indent=1), encoding="utf-8")
    print("wrote", out)


main()
