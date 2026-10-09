"""agent_H: the window plate (PIL only): the runs side by side, then the Earth references at the same km per pixel.
python plate.py OUT.png "TITLE" GROUP RUN=LABEL [RUN=LABEL ...]
Row 1: hillshade (fixed light az 315 / alt 45, vertical x EXAG, the window's native cells) of each run, then the Appalachian
valley-and-ridge and the Allegheny Plateau ETOPO 2022 windows resampled to the same native cells (the same km per pixel;
centre crop / white pad to the window's extent); the hill region's edge (orange) and the lone-excluded cells' edge (magenta)
on the runs; the profile lines (red E-W, blue N-S). Row 2: the 4x zoom of the centre 100 x 100 cells of each. Row 3: the E-W
and N-S profiles through the centre (the ruled mean and the v32 cap on the region's cells only; Earth mean-shifted).
Each run's caption carries its measure.py numbers (logs/RUN.measure.json)."""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

AG = Path(__file__).resolve().parent
sys.path.insert(0, str(AG))
from etopo_ref import native  # noqa: E402
from measure import load  # noqa: E402

import cearoi_native_geom_v1 as G  # noqa: E402

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
EXAG = 3.0
ZOOM_N, ZOOM_F = 100, 4
COLS = [(110, 110, 110), (200, 20, 20), (150, 0, 150), (0, 140, 140), (230, 120, 0)]


def hs(z, dy, dx, exag=EXAG):
    gy, gx = np.gradient(z.astype(np.float64), dy * 1000.0, dx * 1000.0)
    gy, gx = gy * exag, gx * exag
    a, h = np.radians(315.0), np.radians(45.0)
    lx, ly = np.sin(a), np.cos(a)           # toward the light (az 315 = NW): east component -0.71, north component +0.71
    nx, ny = -gx, gy                        # the surface normal (east, north, up = 1); the array's y grows southward
    s = (np.cos(h) * (nx * lx + ny * ly) + np.sin(h)) / np.sqrt(nx * nx + ny * ny + 1.0)
    return (np.clip(s, 0, 1) * 255).astype(np.uint8)


def fit(a, H, W, fill=np.nan):
    out = np.full((H, W), fill, np.float64)
    h, w = a.shape
    y0, x0 = max(0, (h - H) // 2), max(0, (w - W) // 2)
    oy, ox = max(0, (H - h) // 2), max(0, (W - w) // 2)
    hh, ww = min(H, h), min(W, w)
    out[oy:oy + hh, ox:ox + ww] = a[y0:y0 + hh, x0:x0 + ww]
    return out


def rgb_panel(z, dy, dx, water=None, edges=()):
    zz = np.where(np.isfinite(z), z, 0.0)
    rgb = np.stack([hs(zz, dy, dx)] * 3, -1)
    if water is not None:
        rgb[water] = (150, 180, 210)
    rgb[~np.isfinite(z)] = (255, 255, 255)
    for m, col in edges:
        rgb[m & ~ndimage.binary_erosion(m)] = col
    return rgb


def caption(name, grp):
    p = AG / "logs" / f"{name}.measure.json"
    if not p.exists():
        return ""
    g = json.loads(p.read_text(encoding="utf-8"))["groups"].get(str(grp))
    if not g:
        return ""
    f = g.get("v32_fit") or {}
    c = f"plain 5-cell relief p50 {g['plain']['relief5_p10_p50_p90'][1]:.0f} m, 9 km {g['plain']['relief9km_p50']:.0f} m; coh {((g.get('coherence_kept') or {}).get('p50'))}; "
    c += f"mean {100 * g['rel_err_all']:+.2f}%; cap5 {100 * g['within5_cap_v32']:.2f}%; pits {100 * g['pits_gt1m_share']:.1f}%"
    if f:
        c += f"; lam {f.get('lam')}, e99' {f.get('e99_prime')}, s {f.get('s')}"
    return c


def main():
    out, title, grp = sys.argv[1], sys.argv[2], int(sys.argv[3])
    runs = [a.split("=", 1) for a in sys.argv[4:]]
    cmd0, slug, fdir, (y0, x0, h, w), run0, rep0 = load(runs[0][0])
    F = np.load(fdir / f"{slug}_uplift_field.npz")
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    table = json.loads((fdir / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
    clsF = np.load(RF / table["inputs"]["partition"] / f"{slug}_partition.npz")["cls"]; cls = clsF[sw]
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    dy, dx = (float(v) for v in nt.step_km(float(np.asarray(nt.latlon(y0 + h / 2.0, x0 + w / 2.0)[0]))))
    zs = [np.load(AG / "runs" / r / f"{slug}_lem.npy").astype(np.float64) for r, _ in runs]
    H, W = zs[0].shape
    water = np.isin(cls, (0, 1, 2))
    upl = F["upl_type"][sw]; ug = F["upl_group"][sw]; tm = F["upl_mean"][sw].astype(np.float64); tp = F["upl_peak"][sw].astype(np.float64)
    reg = (upl == 2) & (ug == grp)
    dyx = nt.mean_step_km(); pad = int(np.ceil(10.0 / min(dyx))) + 2
    Hf, Wf = clsF.shape
    ya, yb, xa, xb = max(0, y0 - pad), min(Hf, y0 + H + pad), max(0, x0 - pad), min(Wf, x0 + W + pad)
    ln = clsF[ya:yb, xa:xb] == 5
    ex = np.zeros((H, W), bool)
    if ln.any():
        ex = (ndimage.distance_transform_edt(~ln, sampling=dyx) <= 10.0)[y0 - ya:y0 - ya + H, x0 - xa:x0 - xa + W] & reg
    eVR, extVR = native("appalachian_vr", dy, dx); eAL, extAL = native("allegheny_plateau", dy, dx)
    eVR = fit(eVR, H, W); eAL = fit(eAL, H, W)
    panels = [(z, lab, caption(r, grp), water, [(reg, (255, 140, 0)), (ex, (220, 0, 220))]) for z, (r, lab) in zip(zs, runs)]
    panels += [(eVR, f"EARTH: Appalachian valley-and-ridge (ETOPO 2022; {extVR[0]:.0f} x {extVR[1]:.0f} km), same km/px", "", eVR <= 0, []),
               (eAL, f"EARTH: Allegheny Plateau, dendritic dissected hills (ETOPO 2022; {extAL[0]:.0f} x {extAL[1]:.0f} km), same km/px", "", eAL <= 0, [])]
    n = len(panels); gap = 12; top = 48; cap_h = 70
    cy, cx = H // 2, W // 2
    zoomH = ZOOM_N * ZOOM_F
    pw = max(W, zoomH)
    cw = n * pw + (n + 1) * gap
    prof_h = 300
    ch = top + H + cap_h + zoomH + 24 + prof_h + 40
    cv = Image.new("RGB", (cw, ch), (245, 245, 245)); d = ImageDraw.Draw(cv)
    d.text((gap, 6), title, fill=(10, 10, 10))
    d.text((gap, 24), f"hillshade: fixed light az 315 / alt 45, vertical x{EXAG:g}, native cells {dy:.3f} x {dx:.3f} km (N-S x E-W); window [{y0}, {x0}, {H}, {W}] = {H * dy:.0f} x {W * dx:.0f} km; "
                      f"orange = the hill region's edge; magenta = its cells within 10 km of a lone stamp (left out of the v32 fit statistics); red / blue = the profile lines; yellow = the zoom box", fill=(40, 40, 40))
    z0, x0z = cy - ZOOM_N // 2, cx - ZOOM_N // 2
    for i, (z, lab, cp, wat, edges) in enumerate(panels):
        rgb = rgb_panel(z, dy, dx, wat, edges)
        rgb[cy, :] = (220, 30, 30); rgb[:, cx] = (30, 60, 220)
        px = gap + i * (pw + gap)
        cv.paste(Image.fromarray(rgb), (px, top))
        d.rectangle([px + x0z, top + z0, px + x0z + ZOOM_N, top + z0 + ZOOM_N], outline=(255, 220, 0))
        import textwrap
        nch = max(30, int(pw / 6.3))
        d.text((px, top + H + 3), textwrap.shorten(lab, nch), fill=(10, 10, 10))
        for li_, ln_ in enumerate(textwrap.wrap(cp, nch)[:4]):
            d.text((px, top + H + 16 + 12 * li_), ln_, fill=(60, 60, 60))
        zc = rgb_panel(z[z0:z0 + ZOOM_N, x0z:x0z + ZOOM_N], dy, dx, wat[z0:z0 + ZOOM_N, x0z:x0z + ZOOM_N],
                       [(m[z0:z0 + ZOOM_N, x0z:x0z + ZOOM_N], c) for m, c in edges])
        cv.paste(Image.fromarray(np.repeat(np.repeat(zc, ZOOM_F, 0), ZOOM_F, 1)), (px, top + H + cap_h))
    d.text((gap, top + H + cap_h + zoomH + 4), f"4x zoom of the centre {ZOOM_N} x {ZOOM_N} cells ({ZOOM_N * dy:.0f} x {ZOOM_N * dx:.0f} km)", fill=(10, 10, 10))
    py0 = top + H + cap_h + zoomH + 24
    tmr = np.where(reg, tm, np.nan); capr = np.where(reg, tm + 1.4 * np.maximum(tp - tm, 150.0), np.nan)
    for k, (axis_name, sl, stepk) in enumerate((("E-W profile (red line)", (cy, slice(None)), dx), ("N-S profile (blue line)", (slice(None), cx), dy))):
        bx = gap + k * (cw // 2); bw = cw // 2 - 2 * gap; bh = prof_h - 40
        d.rectangle([bx, py0, bx + bw, py0 + bh], outline=(120, 120, 120), fill=(255, 255, 255))
        series = [(np.where(water[sl], np.nan, z[sl]), COLS[i % len(COLS)], lab.split(":")[0]) for i, (z, lab, _, _, _) in enumerate(panels[:-2])]
        series += [(tmr[sl], (0, 0, 0), "ruled mean (region)"), (capr[sl], (0, 150, 0), "v32 cap tm + 1.4 margin' (region)")]
        m_ = np.nanmean(zs[-1][sl])
        for e_, col, nm in ((eVR[sl], (40, 80, 220), "Earth VR (mean-shifted)"), (eAL[sl], (150, 90, 0), "Earth Allegheny (mean-shifted)")):
            if np.isfinite(e_).any():
                series.append((e_ - np.nanmean(e_) + m_, col, nm))
        allv = np.concatenate([s_[np.isfinite(s_)] for s_, _, _ in series if np.isfinite(s_).any()])
        lo, hi = float(np.percentile(allv, 0.5)), float(np.percentile(allv, 99.5))
        lo, hi = lo - 0.05 * (hi - lo), hi + 0.05 * (hi - lo)
        nn = len(series[0][0])
        for s_, col, nm in series:
            pts = []
            for i_, v_ in enumerate(s_):
                if np.isfinite(v_):
                    pts.append((bx + int(i_ * bw / max(nn - 1, 1)), py0 + bh - int((min(max(v_, lo), hi) - lo) / max(hi - lo, 1e-6) * bh)))
                elif len(pts) > 1:
                    d.line(pts, fill=col, width=1); pts = []
                else:
                    pts = []
            if len(pts) > 1:
                d.line(pts, fill=col, width=1)
        d.text((bx + 4, py0 + 3), f"{axis_name}: {nn * stepk:.0f} km; z {lo:.0f} .. {hi:.0f} m", fill=(10, 10, 10))
        for j, (_, col, nm) in enumerate(series):
            d.text((bx + 4 + (j % 4) * (bw // 4), py0 + bh + 4 + 14 * (j // 4)), nm[:48], fill=col)
    cv.save(out)
    print("wrote", out, cv.size)


if __name__ == "__main__":
    main()
