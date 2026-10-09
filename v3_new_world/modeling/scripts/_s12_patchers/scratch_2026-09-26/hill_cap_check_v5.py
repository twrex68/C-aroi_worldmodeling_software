"""hill_cap_check_v5.py (2026-10-01, agent_K; Stage H): v4 with the adapter v2 (a world-island frame runs: a latlon
frame takes the local-step resample) and a sheet without hill cells reported as vacuous; every v4 sheet == v4.

hill_cap_check_v4.py (2026-09-29, agent_J): v3 with the physical render through cearoi_s12_sheet_geom_v1 (Polnaria,
the azeq sheet, runs) and a Stage D window run measured on its window (window_v4); every full-sheet run of the ten
sheets == v3 bit-exact.

hill_cap_check_v3.py (2026-09-26): the D27 measure corrected for the v18 driver.

v1/v2 counted hill cells with z >= field ceiling - 0.5 as "on the cap". With driver v14 nothing could exceed the R19 cap
(record + 100 m), so that was "at the cap". With v18 the plateau hills' ceiling is LIFTED with their start, so cells
legitimately stand above the old cap and v2 mis-reported them (ET v5: 6,188 "on the cap", of which 6,097 were simply
above it). v3 reports three things separately, for the plateau hills and for all hills:
  at_old_cap_unlifted  |z - (record + 100)| <= 0.5 m where the start was NOT lifted (< 0.5 m): the genuinely unrepaired;
  at_lifted_cap        |z - (field ceiling + lift)| <= 0.5 m, lift = Stage D start - field start: cells on the run's own cap;
  above_old_cap        z > record + 100.5 m: cells the repair released.
plus the relief and smoothness of the plateau hills on the final surface and a render of the largest at-lifted-cap patch.

    python hill_cap_check_v3.py --slug S --field F --partition P --lem L --integrity I --out O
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
from render_phys import phys as phys_v3, tint_shade  # noqa: E402
import cearoi_s12_sheet_geom_v2 as SGEO  # noqa: E402  (v5: the adapter v2 -- v1's dispatch and classes for the eleven sheets)


def phys(zn, water, slug, y0, x0, kmpx):
    """v4: the ten sheets: render_phys.phys unchanged (its NativeTransform row frame); an azeq sheet (Polnaria): the crop
    resampled to kmpx on the adapter's local cell lengths at the crop centre (y0, x0 = the crop's SHEET coordinates)."""
    g = SGEO.sheet_geom(slug)
    if g.kind == "affine" and getattr(g, "frame_kind", None) != "latlon":     # v5: a latlon frame (no refit record) resamples below
        return phys_v3(zn, water, slug, y0, x0, kmpx)
    H, W = zn.shape
    sy, sx = g.step_at(y0 + H / 2.0, x0 + W / 2.0)
    Ho, Wo = max(1, int(H * sy / kmpx)), max(1, int(W * sx / kmpx))
    yo = (np.arange(Ho) + 0.5) * kmpx / sy - 0.5
    xo = (np.arange(Wo) + 0.5) * kmpx / sx - 0.5
    yy, xx = np.meshgrid(yo, xo, indexing="ij")
    inside = (xx >= 0) & (xx <= W - 1) & (yy >= 0) & (yy <= H - 1)
    zp = ndimage.map_coordinates(zn.astype(np.float64), [yy, xx], order=1, mode="nearest")
    wp = ndimage.map_coordinates(water.astype(np.float32), [yy, xx], order=0, mode="nearest") > 0.5
    return zp, wp, inside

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
    # v4: a Stage D window run -- the full-sheet field / partition / record sliced to the report's window (a full-sheet run
    # keeps v3's arrays untouched)
    y0w4, x0w4 = (int(v_) for v_ in (rep_d.get("window") or [0, 0])[:2])
    windowed4 = z.shape != cls.shape
    if windowed4:
        sw4 = (slice(y0w4, y0w4 + z.shape[0]), slice(x0w4, x0w4 + z.shape[1]))
        ceil, zst, upl, cls, lid, zr = ceil[sw4], zst[sw4], upl[sw4], cls[sw4], lid[sw4], zr[sw4]
    else:
        y0w4 = x0w4 = 0
    hm = dom & (cls == 6) & np.isfinite(ceil)
    lab_h, n_h = ndimage.label(cls == 6, np.ones((3, 3), bool))
    near = ndimage.binary_dilation(upl > 0, np.ones((3, 3), bool), 3)
    th = np.zeros(n_h + 1, bool); th[np.unique(lab_h[near & (lab_h > 0)])] = True; th[0] = False
    ph = th[lab_h] & dom & ~(upl > 0) & np.isfinite(ceil)
    lift = np.where(hm, np.maximum(zs - zst, 0.0), 0.0)
    ceil_l = ceil + lift
    at_old = hm & (np.abs(z - ceil) <= 0.5) & (lift < 0.5)
    at_lift = hm & (np.abs(z - ceil_l) <= 0.5)
    above_old = hm & (z > ceil + 0.5)
    at_lift_f = hm & (np.abs(zf - ceil_l) <= 0.5)
    mx = ndimage.maximum_filter(zf, 5); mn = ndimage.minimum_filter(zf, 5); rel = mx - mn

    def block(m):
        return dict(px=int(m.sum()), at_old_cap_unlifted=int((at_old & m).sum()), at_lifted_cap=int((at_lift & m).sum()),
                    at_lifted_cap_share=round(float((at_lift & m).sum() / max(m.sum(), 1)), 4), above_old_cap=int((above_old & m).sum()),
                    at_lifted_cap_on_final=int((at_lift_f & m).sum()),
                    lift_m=pct(lift[m]), final_minus_record=pct((zf - zr)[m]), stageD_minus_record=pct((z - zr)[m]),
                    relief_5cell=pct(rel[m]), smooth_share_lt_10m=round(float((rel[m] < 10.0).mean()), 4) if m.any() else None)
    r = dict(producer=Path(__file__).name, date=str(date.today()), slug=slug, **({"window_v4": [y0w4, x0w4, int(z.shape[0]), int(z.shape[1])]} if windowed4 else {}),
             inputs=dict(field=str(fld.name), partition=str(part.name), lem=str(lem.name), integrity=str(integ.name)),
             plateau_hills=block(ph), other_hills=block(hm & ~ph), all_hills=block(hm),
             driver_report=dict(hill_at_cap_share=rep_d.get("hill_at_cap_share"), plateau_hill_ceiling_v16=rep_d.get("plateau_hill_ceiling_v16"),
                                plateau_hill_base_fit_v18=rep_d.get("plateau_hill_base_fit_v18"), all_green=rep_d.get("all_green")))
    lab, n = ndimage.label(at_lift & ph, np.ones((3, 3), bool))
    sz = np.bincount(lab.ravel())[1:] if n else np.zeros(0, int)
    r["at_lifted_cap_patches"] = dict(n=int(n), px_p50_p90_max=[float(np.percentile(sz, 50)), float(np.percentile(sz, 90)), int(sz.max())] if sz.size else None,
                                      px_in_patches_ge_50=int(sz[sz >= 50].sum()) if sz.size else 0)
    if sz.size:
        big = int(np.argmax(sz)) + 1; ys, xs = np.nonzero(lab == big)
    else:
        ys, xs = np.nonzero(ph) if ph.any() else np.nonzero(hm)
    if ys.size == 0:     # v5: no hill cells (cls 6) in the domain: the D27 / D28 measure is vacuous; no render
        r["render"] = "none: no hill cells (class 6) in the Stage D domain -- the measure is vacuous (v5)"
        (out / "hill_cap_check.json").write_text(json.dumps(r, indent=1), encoding="utf-8")
        print(slug, "no hill cells: vacuous"); print("wrote", out)
        return
    cy, cx = int(ys.mean()), int(xs.mean())
    r["render_centre_yx"] = [cy, cx]
    print(slug, json.dumps(r))
    y0 = max(0, cy - CROP // 2); x0 = max(0, cx - CROP // 2)
    zc = zf[y0:y0 + CROP, x0:x0 + CROP]
    wat = (np.isin(cls[y0:y0 + CROP, x0:x0 + CROP], (0, 1, 2)) | (lid[y0:y0 + CROP, x0:x0 + CROP] > 0))
    zp, wp, inside = phys(zc, wat, slug, y0 + y0w4, x0 + x0w4, KMPX)
    im = tint_shade(zp, wp, KMPX); im[~inside] = (230, 230, 230)
    fp, _, _ = phys(ph[y0:y0 + CROP, x0:x0 + CROP].astype(np.float64), wat, slug, y0 + y0w4, x0 + x0w4, KMPX)
    edge = (fp > 0.5) & ~ndimage.binary_erosion(fp > 0.5)
    im2 = im.copy(); im2[edge] = (220, 30, 30)
    ap_, _, _ = phys((at_lift & ph)[y0:y0 + CROP, x0:x0 + CROP].astype(np.float64), wat, slug, y0 + y0w4, x0 + x0w4, KMPX)
    im2[ap_ > 0.5] = (255, 255, 0)
    pa, pb = Image.fromarray(im), Image.fromarray(im2)
    W_, H_ = pa.size
    cv = Image.new("RGB", (2 * W_ + 8, H_ + 22), (245, 245, 245))
    cv.paste(pa, (0, 22)); cv.paste(pb, (W_ + 8, 22))
    ImageDraw.Draw(cv).text((4, 4), f"{slug} {integ.name}: plateau hills {r['plateau_hills']['px']} cells, at their lifted cap {r['plateau_hills']['at_lifted_cap']} (yellow), "
                                      f"unrepaired at the old cap {r['plateau_hills']['at_old_cap_unlifted']}; red = plateau-hill outline; native {y0},{x0} {CROP}px, {KMPX} km/px", fill=(0, 0, 0))
    cv.save(out / f"hill_cap_{slug}.png")
    (out / "hill_cap_check.json").write_text(json.dumps(r, indent=1), encoding="utf-8")
    print("wrote", out)


main()
