"""agent_A v20 (2026-09-26, R102-6): measure the pass-saddle window runs and render the plates (v20 copy of measure_passes.py:
the run arguments may be folder PATHS -- the v19 reference and the v20 runs live in different folders -- and the
file names use the folders' base names; the proof and frame are the given driver's own).

    python measure_passes.py <driver.py> <slug> <field> <dir> <y0> <x0> <h> <w> <ref> <null> <fix> [--zoom-pad N]

<dir> holds the run folders <ref> (v18), <null> (v19, flags off) and <fix> (v19 --pass-saddles). Measured:
  - the null test: <null> == <ref> bit-for-bit on the driver's four arrays (lem, domain, start, raw);
  - per shaped pass complex (the driver's own pass_geometry, imported): the route proof (pass_route_proof, imported) on
    <ref> and on <fix>; the along-route profile (the proven route of each surface) and the ACROSS profile (a straight line
    through the col along the crest's principal axis, extended 25 km into the flanks at each end), the share of flat
    cells (5-cell relief < 2 m) in the original polygon, the carved depth under the saddle start;
  - the changes outside the passes (the approach margins that faded, the rest bit-exact?).
Writes passes_measure_<fix>.json and the plates passes_<fix>_c<id>.png (before | after, physical proportions, the polygon
magenta, the crest yellow, the route red; the two profiles underneath).
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

SCR = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCR / "_s12_patchers" / "scratch_2026-09-25"))
sys.path.insert(0, str(SCR))
from render_phys import phys, tint_shade  # noqa: E402
import cearoi_native_geom_v1 as G  # noqa: E402

RF = SCR.parents[0] / "intermediates" / "rf1"
KMPX = 1.0


def chart(w, h, series, title, hlines=(), xlab="km"):
    """A small PIL line chart: series = [(label, x km array, z m array, rgb)], hlines = [(z, rgb, label)]."""
    im = Image.new("RGB", (w, h), (252, 252, 252)); d = ImageDraw.Draw(im)
    xs = np.concatenate([s[1] for s in series if len(s[1])]); zs = np.concatenate([s[2] for s in series if len(s[2])])
    zlo = min(float(np.nanmin(zs)), min((v for v, _, _ in hlines), default=1e9)); zhi = max(float(np.nanmax(zs)), max((v for v, _, _ in hlines), default=-1e9))
    pad = 0.06 * max(zhi - zlo, 1.0); zlo -= pad; zhi += pad
    x0, x1 = float(np.nanmin(xs)), float(np.nanmax(xs))
    L, R, T, B = 52, w - 8, 18, h - 22

    def tx(x):
        return L + (x - x0) / max(x1 - x0, 1e-9) * (R - L)

    def tz(z):
        return B - (z - zlo) / max(zhi - zlo, 1e-9) * (B - T)
    d.rectangle([L, T, R, B], outline=(160, 160, 160))
    for k in range(5):
        zv = zlo + k * (zhi - zlo) / 4.0
        d.line([L - 3, tz(zv), L, tz(zv)], fill=(120, 120, 120)); d.text((2, tz(zv) - 6), f"{zv:.0f}", fill=(60, 60, 60))
    d.text((L, B + 4), f"{x0:.0f}", fill=(60, 60, 60)); d.text((R - 40, B + 4), f"{x1:.0f} {xlab}", fill=(60, 60, 60))
    for zv, col, lab in hlines:
        d.line([L, tz(zv), R, tz(zv)], fill=col); d.text((R - 150, tz(zv) - 12), lab, fill=col)
    for i, (lab, x, z, col) in enumerate(series):
        pts = [(tx(a), tz(b)) for a, b in zip(x, z) if np.isfinite(b)]
        if len(pts) > 1:
            d.line(pts, fill=col, width=2)
        d.text((L + 6 + 180 * i, T + 2), lab, fill=col)
    d.text((L, 2), title, fill=(0, 0, 0))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("driver"); ap.add_argument("slug"); ap.add_argument("field"); ap.add_argument("dir")
    ap.add_argument("y0", type=int); ap.add_argument("x0", type=int); ap.add_argument("h", type=int); ap.add_argument("w", type=int)
    ap.add_argument("ref"); ap.add_argument("null"); ap.add_argument("fix")
    ap.add_argument("--zoom-pad", type=int, default=30)
    a = ap.parse_args()
    spec = importlib.util.spec_from_file_location("d19", a.driver)
    D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
    d = Path(a.dir); slug = a.slug; y0, x0, h, w = a.y0, a.x0, a.h, a.w
    nm_ = {k: Path(k).name for k in (a.ref, a.null, a.fix)}
    sw = (slice(y0, y0 + h), slice(x0, x0 + w))
    F = np.load(RF / a.field / f"{slug}_uplift_field.npz")
    part = json.loads((RF / a.field / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))["inputs"]["partition"]
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls = P["cls"][sw]; lid = P["lake_id"][sw]
    z_rec = np.load(RF / part / f"{slug}_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float32)
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    runs = {}
    for k in (a.ref, a.null, a.fix):
        runs[k] = {nm: np.load(d / k / f"{slug}_lem{sfx}.npy") for nm, sfx in (("z", ""), ("dom", "_domain"), ("zs", "_start"), ("raw", "_raw"))}
        runs[k]["rep"] = json.loads((d / k / "report.json").read_text(encoding="utf-8"))
    rep = dict(slug=slug, window=[y0, x0, h, w], driver=Path(a.driver).name, runs=[a.ref, a.null, a.fix])
    rep["null_bit_exact"] = {nm: bool(np.array_equal(runs[a.ref][nm], runs[a.null][nm])) for nm in ("z", "dom", "zs", "raw")}
    rep["null_report_gates_equal"] = runs[a.ref]["rep"]["gates"] == {k_: v_ for k_, v_ in runs[a.null]["rep"]["gates"].items()}
    rows = D.pass_geometry(cls, F["protect"][sw], F["pass_col"][sw], z_rec, F["z_start"][sw].astype(np.float32), nt, y0, x0)
    shaped = [r for r in rows if not r["skip"]]
    rep["complexes"] = [dict(id=r["id"], px=r["px"], skip=r["skip"], mode=r["mode"]) for r in rows]
    frame = np.zeros(cls.shape, bool)
    for r in shaped:
        frame[r["bs"]] |= r["cx"] | r["zones"][0] | (r["zones"][1] if len(r["zones"]) > 1 else False)
    zf = runs[a.fix]["z"].astype(np.float64); zr_ = runs[a.ref]["z"].astype(np.float64)
    diff = np.abs(zf - zr_) > 0
    rep["changed_cells"] = dict(total=int(diff.sum()), inside_pass_frames=int((diff & frame).sum()), outside=int((diff & ~frame).sum()),
                                outside_max_abs_m=round(float(np.abs(zf - zr_)[diff & ~frame].max()), 2) if (diff & ~frame).any() else 0.0,
                                outside_classes={int(k_): int(v_) for k_, v_ in zip(*np.unique(cls[diff & ~frame], return_counts=True))})
    wat = np.isin(cls, (0, 1, 2)) | (lid > 0)
    out_c = []
    for r in shaped:
        bs = r["bs"]; cx0 = r["cx0"]
        ent = dict(id=r["id"], px=r["px"], pocket_px=r["pocket_px"], crest_px=r["crest_px"], crest_extent_km=r["crest_extent_km"], control_m=round(r["ctrl_med"], 1),
                   tol_m=round(r["tol"], 1), L_app_km=r["L_app_km"])
        paths = {}
        for k in (a.ref, a.fix):
            pr, path = D.pass_route_proof(runs[k]["z"], r)
            ent[k] = pr; paths[k] = path
            zb = runs[k]["z"][bs].astype(np.float64)
            rel5 = ndimage.maximum_filter(zb, 5) - ndimage.minimum_filter(zb, 5)
            ent[k]["polygon_flat_share_rel5_lt_2m"] = round(float((rel5[cx0] < 2.0).mean()), 4)
            # MASKED flatness (the driver's 5-cell probe reads outside a small polygon): the 3x3 relief over the ORIGINAL
            # polygon's own cells only; a held plate reads 0 everywhere whatever its size
            mx_ = ndimage.maximum_filter(np.where(cx0, zb, -np.inf), 3); mn_ = ndimage.minimum_filter(np.where(cx0, zb, np.inf), 3)
            ent[k]["polygon_flat_share_masked3_lt_2m"] = round(float(((mx_ - mn_)[cx0] < 2.0).mean()), 4)
            ent[k]["polygon_unique_heights"] = int(np.unique(np.round(zb[cx0], 2)).size)
            ent[k]["polygon_constant_share"] = round(float(np.isclose(zb[cx0], np.median(zb[cx0]), atol=0.05).mean()), 4)
            # TERRAIN DETAIL: the detrended relief (z minus its 2-cell Gaussian smooth), RMS and p90 |.|, on the released
            # polygon cells, and for comparison on the approach-zone land and on the range cells within 15 km of the crest
            rel_ = r["cx"] & ~r["crest"]
            zone_ = (r["zones"][0] | (r["zones"][1] if len(r["zones"]) > 1 else False)) & ~r["cx"]
            rng_ = r["mtn"] & r["foot"] & ~r["cx"]
            det_rms, det_p90 = {}, {}
            for nm, mk in (("pass_polygon", r["cx"]), ("approach_zones", zone_), ("range_within_15km", rng_)):
                # a MASKED detrend (the region's own 2-cell smooth), read >= 3 cells inside the region: no edge contamination
                sm_ = ndimage.gaussian_filter(np.where(mk, zb, 0.0), 2.0) / np.maximum(ndimage.gaussian_filter(mk.astype(np.float64), 2.0), 1e-6)
                inn_ = ndimage.binary_erosion(mk, iterations=3)
                d_ = (zb - sm_)[inn_]
                det_rms[nm] = round(float(np.sqrt(np.mean(d_ ** 2))), 1) if d_.size else None
                det_p90[nm] = round(float(np.percentile(np.abs(d_), 90)), 1) if d_.size else None
            ent[k]["detail_rms_m"] = det_rms; ent[k]["detail_p90_abs_m"] = det_p90
            # PINNED: released cells held down on the fit's grade cap (Hc - 1% x distance from the crest): planar, uncarved ground
            cap_ = r["Hc"] - D.PASS_GRADE_MIN * r["gc"] * 1000.0
            ent[k]["pinned_on_grade_cap_share"] = round(float((np.abs(zb - cap_)[rel_] < 1.0).mean()), 4) if rel_.any() else None
            # PARALLEL-SCRATCH index (the method of texture_coherence_probe.py, spec point 4, without its rough-ground
            # filter): structure-tensor coherence of the 6-km high-pass relief in 8-km windows, median over the region
            s_ = 0.5 * (r["dyk"] + r["dxk"])
            hp_ = zb - ndimage.gaussian_filter(zb, 6.0 / s_)
            gy_, gx_ = np.gradient(hp_)
            jxx = ndimage.gaussian_filter(gx_ * gx_, 8.0 / s_ / 2.0); jyy = ndimage.gaussian_filter(gy_ * gy_, 8.0 / s_ / 2.0)
            jxy = ndimage.gaussian_filter(gx_ * gy_, 8.0 / s_ / 2.0)
            coh_ = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / np.maximum(jxx + jyy, 1e-9)
            ent[k]["coherence_p50"] = {nm: round(float(np.median(coh_[mk])), 3) if mk.any() else None
                                       for nm, mk in (("pass_polygon", r["cx0"]), ("approach_zones", zone_), ("range_within_15km", rng_))}
        # the ACROSS profile: a line through the col along the crest's principal axis, 25 km into the flanks at each end
        cy_, cxx_ = np.nonzero(r["crest"])
        P_ = np.stack([cy_ * r["dyk"], cxx_ * r["dxk"]], 1)
        mu = P_.mean(0); _, _, vt = np.linalg.svd(P_ - mu, full_matrices=False); ax = vt[0]
        t_ = (P_ - mu) @ ax
        pth = paths[a.fix]
        if pth is not None:
            k_ = int(np.argmax(pth["z"])); cyc, cxc = pth["y"][k_] - bs[0].start, pth["x"][k_] - bs[1].start
        else:
            cyc, cxc = float(cy_.mean()), float(cxx_.mean())
        ccol = np.array([cyc * r["dyk"], cxc * r["dxk"]])
        tt = np.arange(t_.min() - (ccol - mu) @ ax - 25.0, t_.max() - (ccol - mu) @ ax + 25.0, 0.5)
        py_ = (ccol[0] + tt * ax[0]) / r["dyk"] + bs[0].start; px_ = (ccol[1] + tt * ax[1]) / r["dxk"] + bs[1].start
        ok_ = (py_ >= 0) & (py_ <= h - 1) & (px_ >= 0) & (px_ <= w - 1)
        across = {}
        for k in (a.ref, a.fix):
            across[k] = ndimage.map_coordinates(runs[k]["z"].astype(np.float64), [py_[ok_], px_[ok_]], order=1)
        crest_rows = ndimage.map_coordinates(np.pad(r["crest"], 0).astype(np.float32), [py_[ok_] - bs[0].start, px_[ok_] - bs[1].start], order=0, cval=0)
        cls_line = ndimage.map_coordinates(cls.astype(np.float32), [py_[ok_], px_[ok_]], order=0)
        ent["across"] = dict(km=[round(float(v), 1) for v in tt[ok_]], classes=[int(v) for v in cls_line],
                             **{k: [round(float(v), 1) for v in across[k]] for k in (a.ref, a.fix)})
        on_c = crest_rows > 0.5
        mt_ = np.isin(cls_line, (4, 5))
        for k in (a.ref, a.fix):
            zl = across[k]
            ent[k]["across_crest_min_max_m"] = [round(float(zl[on_c].min()), 1), round(float(zl[on_c].max()), 1)] if on_c.any() else None
            ent[k]["across_flank_max_m"] = round(float(zl[mt_].max()), 1) if mt_.any() else None
            ent[k]["across_rises_into_flanks"] = bool(mt_.any() and on_c.any() and zl[mt_].max() > zl[on_c].min() + r["tol"])
        # carving under the saddle start (the fix run): depth p50/p90 of (start - final) on the released cells
        rel_ = r["cx"] & ~r["crest"]
        cv = (runs[a.fix]["zs"][bs].astype(np.float64) - runs[a.fix]["z"][bs].astype(np.float64))[rel_]
        ent["fix_carved_below_start_m_p50_p90_max"] = [round(float(np.percentile(cv, q)), 1) for q in (50, 90)] + [round(float(cv.max()), 1)]
        ent["fix_above_start_m_max"] = round(float((-cv).max()), 1)
        ent["paths"] = {k: paths[k] for k in (a.ref, a.fix)}
        out_c.append(ent)
        # ---- plate: before | after at physical proportions, zoomed on the complex, with the two profiles
        ya = max(0, bs[0].start - a.zoom_pad); yb = min(h, bs[0].stop + a.zoom_pad)
        xa = max(0, bs[1].start - a.zoom_pad); xb = min(w, bs[1].stop + a.zoom_pad)
        zs_ = (slice(ya, yb), slice(xa, xb))
        polym = np.zeros(cls.shape, np.float32); polym[bs][r["cx0"]] = 1.0
        pockm = np.zeros(cls.shape, np.float32); pockm[bs][r["cx"] & ~r["cx0"]] = 1.0
        crm = np.zeros(cls.shape, np.float32); crm[bs][r["crest"]] = 1.0
        ims = []
        for k in (a.ref, a.fix):
            zp, wp, ins = phys(runs[k]["z"][zs_].astype(np.float64), wat[zs_], slug, y0 + ya, x0 + xa, KMPX)
            im = tint_shade(zp, wp, KMPX); im[~ins] = (230, 230, 230)
            for msk, col in ((polym, (255, 0, 255)), (pockm, (255, 150, 255))):
                mp, _, _ = phys(msk[zs_].astype(np.float64), wat[zs_], slug, y0 + ya, x0 + xa, KMPX)
                e = (mp > 0.5) & ~ndimage.binary_erosion(mp > 0.5); im[e] = col
            cp, _, _ = phys(crm[zs_].astype(np.float64), wat[zs_], slug, y0 + ya, x0 + xa, KMPX)
            im[(cp > 0.5) & ~ndimage.binary_erosion(cp > 0.5)] = (255, 230, 0)
            if "spur" in r and r["spur"].any():
                spm = np.zeros(cls.shape, np.float32); spm[bs][r["spur"]] = 1.0
                spp, _, _ = phys(spm[zs_].astype(np.float64), wat[zs_], slug, y0 + ya, x0 + xa, KMPX)
                im[spp > 0.5] = (255, 120, 0)
            if paths[k] is not None:
                rm = np.zeros(cls.shape, np.float32)
                rm[np.array(paths[k]["y"]), np.array(paths[k]["x"])] = 1.0          # the proof returns WINDOW coordinates
                rp, _, _ = phys(ndimage.binary_dilation(rm > 0)[zs_].astype(np.float64), wat[zs_], slug, y0 + ya, x0 + xa, KMPX)
                im[rp > 0.5] = (220, 20, 20)
            lm = np.zeros(cls.shape, np.float32)
            lm[np.clip(np.rint(py_[ok_]).astype(int), 0, h - 1), np.clip(np.rint(px_[ok_]).astype(int), 0, w - 1)] = 1.0
            lp_, _, _ = phys(lm[zs_].astype(np.float64), wat[zs_], slug, y0 + ya, x0 + xa, KMPX)
            im[lp_ > 0.5] = (20, 120, 255)
            ims.append(Image.fromarray(im))
        W_, H_ = ims[0].size
        cw = max(2 * W_ + 12, 900)
        c1 = chart(cw // 2 - 6, 260, [(f"{nm_[k]} route", np.concatenate([[0], np.cumsum(np.hypot(np.diff(paths[k]["y"]) * r["dyk"], np.diff(paths[k]["x"]) * r["dxk"]))]),
                                        np.array(paths[k]["z"]), col) for k, col in ((a.ref, (120, 120, 120)), (a.fix, (220, 20, 20))) if paths[k] is not None],
                   "ALONG the proven route (side 1 low ground -> col -> side 2 low ground)",
                   hlines=((r["ctrl_med"], (0, 140, 0), f"control {r['ctrl_med']:.0f} m"), (r["ctrl_med"] + r["tol"], (200, 120, 0), f"+tol {r['ctrl_med'] + r['tol']:.0f}")))
        c2 = chart(cw // 2 - 6, 260, [(f"{nm_[k]}", tt[ok_], across[k], col) for k, col in ((a.ref, (120, 120, 120)), (a.fix, (20, 120, 255)))],
                   "ACROSS: along the crest through the col, 25 km into the flanks",
                   hlines=((r["ctrl_med"], (0, 140, 0), "control"), (r["ctrl_med"] + r["tol"], (200, 120, 0), "+tol")))
        cv_ = Image.new("RGB", (cw, H_ + 60 + 270), (245, 245, 245)); dr = ImageDraw.Draw(cv_)
        cv_.paste(ims[0], (0, 40)); cv_.paste(ims[1], (W_ + 12, 40))
        pf = ent[a.fix]; pr0 = ent[a.ref]
        dr.text((4, 2), f"ADQ-112 pass {slug} complex {r['id']} (native {bs[0].start + y0},{bs[1].start + x0}; {r['px']} px + pocket {r['pocket_px']}) at {KMPX} km/px. "
                        f"LEFT {nm_[a.ref]}: flat share {pr0['polygon_flat_share_rel5_lt_2m']}, proof ok={pr0.get('ok')}. RIGHT {nm_[a.fix]}: flat share {pf['polygon_flat_share_rel5_lt_2m']}, "
                        f"route max {pf['route']['max_m'] if pf.get('route') else None} vs control {r['ctrl_med']:.1f}+{r['tol']:.0f}, usable {pf.get('usable_crest_share')}, ok={pf.get('ok')}", fill=(0, 0, 0))
        dr.text((4, 18), "magenta = the authored polygon, pink = the absorbed pocket, yellow = the crest (held), orange = the held divide spur, red = the proven route, blue = the across line", fill=(0, 0, 0))
        cv_.paste(c1, (0, H_ + 50)); cv_.paste(c2, (cw // 2 + 6, H_ + 50))
        cv_.save(d / f"passes_{nm_[a.fix]}_c{r['id']}.png")
        print("wrote", d / f"passes_{nm_[a.fix]}_c{r['id']}.png")
    for e_ in out_c:                       # the run keys as the folders' base names
        for k in (a.ref, a.fix):
            e_[nm_[k]] = e_.pop(k)
        e_["paths"] = {nm_[k]: v for k, v in e_["paths"].items()}
    rep["runs"] = [nm_[k] for k in (a.ref, a.null, a.fix)]
    rep["run_paths"] = [a.ref, a.null, a.fix]
    rep["passes"] = out_c
    (d / f"passes_measure_{nm_[a.fix]}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if k != "passes"}, indent=1))
    for e in out_c:
        print(e["id"], {nm_[k]: {kk: e[nm_[k]].get(kk) for kk in ("ok", "ok_route", "ok_usable", "ok_shape", "flat_share", "flat_share_v19", "polygon_flat_share_masked3_lt_2m", "usable_crest_share", "bottleneck_foot_m", "bottleneck_foot30_m", "bypass_foot",
                                                           "across_crest_min_max_m", "across_flank_max_m", "across_rises_into_flanks", "detail_rms_m", "coherence_p50")} for k in (a.ref, a.fix)})
        print("   route", nm_[a.fix], e[nm_[a.fix]].get("route"))


if __name__ == "__main__":
    main()
