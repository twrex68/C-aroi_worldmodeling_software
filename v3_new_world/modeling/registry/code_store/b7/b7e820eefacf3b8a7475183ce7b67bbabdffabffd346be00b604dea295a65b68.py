"""Scratch (2026-09-26, D27): measure the three window runs of d27_window_tests.sh and render the v14 / v16-on pair.

    python d27_window_measure.py <dir> <y0> <x0> <h> <w>

<dir> holds v14/, v16off/, v16on/ (driver outputs on the same window). Reports: the null test (v16 off == v14
bit-for-bit), the plateau-hill cells on the field's R19 cap before and after, their 5-cell local relief, and the
driver's own plateau_hill_ceiling_v16 report; writes d27_window.json and d27_window_<y0>_<x0>.png.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scratch_2026-09-25"))
sys.path.insert(0, str(HERE.parents[1]))
from render_phys import phys, tint_shade  # noqa: E402

RF = HERE.parents[2] / "intermediates/rf1"
SLUG, FLD, PART = "ela_tarem", "uplift_field_20260926_v4_ela_tarem", "partition_20260925_v17e_ela_tarem"
KMPX = 1.0


def pct(a, q=(10, 50, 90)):
    return [round(float(v), 1) for v in np.percentile(a, q)] if a.size else None


def main():
    d = Path(sys.argv[1]); y0, x0, h, w = (int(v) for v in sys.argv[2:6])
    FIX = sys.argv[6] if len(sys.argv) > 6 else "v16on"       # the repaired run to compare with v14
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    F = np.load(RF / FLD / f"{SLUG}_uplift_field.npz")
    ceil = F["ceiling"][sw].astype(np.float64); upl = F["upl_type"][sw]
    P = np.load(RF / PART / f"{SLUG}_partition.npz"); cls = P["cls"][sw]; lid = P["lake_id"][sw]
    zr = np.load(RF / PART / f"{SLUG}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float64)
    runs = {}
    for k in ("v14", "v16off", FIX):
        runs[k] = dict(z=np.load(d / k / f"{SLUG}_lem.npy").astype(np.float64), dom=np.load(d / k / f"{SLUG}_lem_domain.npy"),
                       zs=np.load(d / k / f"{SLUG}_lem_start.npy").astype(np.float64), rep=json.loads((d / k / "report.json").read_text(encoding="utf-8")))
    rep = {}
    rep["null_bit_exact"] = bool(np.array_equal(runs["v14"]["z"], runs["v16off"]["z"]))
    rep["null_max_abs_diff_m"] = float(np.abs(runs["v14"]["z"] - runs["v16off"]["z"]).max())
    dom = runs["v14"]["dom"]
    UM = upl > 0
    lab_h, n_h = ndimage.label(cls == 6, np.ones((3, 3), bool))
    near = ndimage.binary_dilation(UM, np.ones((3, 3), bool), 3)
    th = np.zeros(n_h + 1, bool); th[np.unique(lab_h[near & (lab_h > 0)])] = True; th[0] = False
    ph = th[lab_h] & dom & ~UM & np.isfinite(ceil)
    rep["plateau_hill_px"] = int(ph.sum()); rep["plateau_hill_components"] = int(th.sum())
    for k in ("v14", FIX):
        z = runs[k]["z"]; zs = runs[k]["zs"]
        mx = ndimage.maximum_filter(z, 5); mn = ndimage.minimum_filter(z, 5); rel = mx - mn
        r = dict(on_field_cap_0p5m=int((ph & (z >= ceil - 0.5)).sum()), on_field_cap_share=round(float((ph & (z >= ceil - 0.5)).sum() / max(ph.sum(), 1)), 4),
                 above_field_cap=int((ph & (z > ceil + 0.5)).sum()),
                 start_minus_record_p10_50_90=pct((zs - zr)[ph]), final_minus_record_p10_50_90=pct((z - zr)[ph]),
                 local_relief_5cell_p10_50_90=pct(rel[ph]), flat_share_relief_lt_2m=round(float((rel[ph] < 2.0).mean()), 4) if ph.any() else None,
                 other_hills_relief_p50=pct(rel[(cls == 6) & dom & ~ph], (50,)), gates_all_green=runs[k]["rep"].get("all_green"))
        rep[k] = r
    rep["fix_run"] = FIX
    rep[FIX + "_driver_report"] = runs[FIX]["rep"].get("plateau_hill_ceiling_v16")
    rep[FIX + "_minus_v14_on_plateau_hills_p10_50_90"] = pct((runs[FIX]["z"] - runs["v14"]["z"])[ph])
    rep[FIX + "_minus_v14_elsewhere_max_abs"] = float(np.abs((runs[FIX]["z"] - runs["v14"]["z"])[dom & ~ph]).max()) if (dom & ~ph).any() else None
    # the knee-compressed share: plateau-hill cells within 60 m of THEIR final ceiling cannot be told from here (the
    # lifted ceiling is not saved); the driver report carries within_5m_share. Smoothness instead: cells whose 5-cell
    # relief is under 10 m while the start relief there exceeds 10 m (uncarved, compressed)
    zsr = ndimage.maximum_filter(runs[FIX]["zs"], 5) - ndimage.minimum_filter(runs[FIX]["zs"], 5)
    for k in ("v14", FIX):
        z = runs[k]["z"]; rel = ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)
        rep[k]["smooth_share_relief_lt_10m"] = round(float((rel[ph] < 10.0).mean()), 4) if ph.any() else None
    print(json.dumps(rep, indent=1))
    (d / f"d27_window_{FIX}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    # render: the pair at physical proportions, the plateau hills outlined
    wat = np.isin(cls, (0, 1, 2)) | (lid > 0)
    ims = []
    for k in ("v14", FIX):
        zp, wp, inside = phys(runs[k]["z"], wat, SLUG, y0, x0, KMPX)
        im = tint_shade(zp, wp, KMPX); im[~inside] = (230, 230, 230)
        fp, _, _ = phys(ph.astype(np.float64), wat, SLUG, y0, x0, KMPX)
        edge = (fp > 0.5) & ~ndimage.binary_erosion(fp > 0.5)
        im[edge] = (220, 30, 30)
        ims.append(Image.fromarray(im))
    W_, H_ = ims[0].size
    cv = Image.new("RGB", (2 * W_ + 12, H_ + 40), (245, 245, 245))
    cv.paste(ims[0], (0, 40)); cv.paste(ims[1], (W_ + 12, 40))
    dr = ImageDraw.Draw(cv)
    dr.text((4, 4), f"D27 window {SLUG} native {y0},{x0} {h}x{w} px at {KMPX} km/px, plateau hills outlined red. LEFT: driver v14 "
                    f"({rep['v14']['on_field_cap_0p5m']} of {rep['plateau_hill_px']} cells on the R19 cap, relief p50 {rep['v14']['local_relief_5cell_p10_50_90'][1]} m). "
                    f"RIGHT: {FIX} ({rep[FIX]['on_field_cap_0p5m']} on the old cap, relief p50 {rep[FIX]['local_relief_5cell_p10_50_90'][1]} m). "
                    f"Null: v16 off == v14 bit-exact = {rep['null_bit_exact']}.", fill=(0, 0, 0))
    cv.save(d / f"d27_window_{y0}_{x0}_{FIX}.png")
    print("wrote", d / f"d27_window_{y0}_{x0}_{FIX}.png")


main()
