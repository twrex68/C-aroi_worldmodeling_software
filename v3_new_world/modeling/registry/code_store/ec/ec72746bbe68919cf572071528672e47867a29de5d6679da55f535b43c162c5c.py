"""agent_G2: window measures + review plate (read-only on the runs). Panels = Stage D window outputs (label=dir) and an
ETOPO reference, each hillshaded with the same light (315 deg / 45 deg) on an ISOTROPIC grid at the finer native axis
(the small cells are 0.90 x 0.56 km: shown unstretched), same physical extent; a 4x zoom row (a quarter of the extent).
    python plate_w.py --slug kal_torith --kind range|region --out <png> --json <json> --etopo norway_fjords
                      --zoom Y X (window coords) label=dir [label=dir ...]"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SCRIPTS / "_s12_patchers" / "scratch_2026-09-26"))
import cearoi_f5_metrics_v1 as F5  # noqa: E402
import cearoi_native_geom_v1 as G  # noqa: E402
import texture_coherence_probe as TCP  # noqa: E402

RF = SCRIPTS.parent / "intermediates/rf1"
BANDS = ((2, 6), (6, 15), (15, 40))
ETOPO_DY = (1.0 / 120.0) * 111.195


def hillshade(z, dy, dx):
    gy, gx = np.gradient(z.astype(np.float64), dy * 1000.0, dx * 1000.0)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return (np.clip(s, 0, 1) * 255).astype(np.uint8)


def iso(z, dy, dx, s, order=1):
    return ndimage.zoom(z.astype(np.float64), (dy / s, dx / s), order=order)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="kal_torith")
    ap.add_argument("--kind", choices=("range", "region"), default="range")
    ap.add_argument("--out", required=True)
    ap.add_argument("--json", required=True)
    ap.add_argument("--etopo", default="norway_fjords")
    ap.add_argument("--anchor", default="alps")
    ap.add_argument("--zoom", nargs=2, type=int, default=None)
    ap.add_argument("--group", type=int, default=40001)
    ap.add_argument("--title", default="")
    ap.add_argument("--crop", nargs=4, type=int, default=None, help="Y0 X0 H W inside each run's own extent (full-sheet runs)")
    ap.add_argument("--exag", type=float, default=1.0, help="vertical exaggeration of the BUILD panels' hillshade (ETOPO stays x1)")
    ap.add_argument("panels", nargs="+")
    a = ap.parse_args()
    slug = a.slug
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    dy, dx = [float(v) for v in nt.mean_step_km()]
    step = (dy + dx) / 2.0     # the driver's sheet step (the bands as the driver measures them)
    loc = None
    s = min(dy, dx)
    anchors = json.loads((RF / "dem_anchors_20260924_v1/anchors.json").read_text(encoding="utf-8"))
    import c1_dem_anchors_v1 as DA
    sc = min(DA.SCALES_KM, key=lambda s_: abs(s_ - step))
    anc = anchors["windows"][a.anchor]["scales"][str(sc)]["relief_core"]["band_rms_m"]
    out = dict(step_km=[dy, dx], anchor=a.anchor, anchor_scale_km=sc, anchor_bands=anc, panels={})
    imgs = []; zooms = []; labels = []
    for p in a.panels:
        lab, d = p.rsplit("=", 1)
        d = Path(d)
        rep = json.loads((d / "report.json").read_text(encoding="utf-8"))
        y0r, x0r, hr, wr = rep["window"]
        cy0, cx0, h, w = a.crop if a.crop else (0, 0, hr, wr)
        y0w, x0w = y0r + cy0, x0r + cx0
        CR = (slice(cy0, cy0 + h), slice(cx0, cx0 + w))
        if loc is None:
            lat_ = float(nt.latlon(y0w + h / 2.0, x0w + w / 2.0)[0]); loc = [float(v) for v in nt.step_km(lat_)]
            dy, dx = loc; s = min(dy, dx); out['local_step_km_yx'] = loc; out['window_centre_lat'] = round(lat_, 3)
        z = np.load(d / f"{slug}_lem.npy", mmap_mode="r")[CR].astype(np.float64)
        dom = np.load(d / f"{slug}_lem_domain.npy", mmap_mode="r")[CR].copy()
        part = rep["partition"]
        clsr = np.load(RF / part / f"{slug}_partition.npz")["cls"][y0r:y0r + hr, x0r:x0r + wr]
        cls = clsr[CR]
        r5 = ndimage.maximum_filter(z, 5) - ndimage.minimum_filter(z, 5)
        n9 = max(5, int(round(9.0 / step)) | 1)
        r9 = ndimage.maximum_filter(z, n9) - ndimage.minimum_filter(z, n9)
        inner = np.zeros_like(dom); bd = int(np.ceil(40.0 / step)) + 4
        inner[bd:-bd, bd:-bd] = True
        row = dict(dir=str(d), window=rep["window"], gates_all_green=rep.get("all_green"), gates=rep.get("gates"))
        if a.kind == "range":
            m = dom & (cls == 4)
            mi = m & inner
            b = F5.band_rms(z, step, BANDS, mi)
            atc = rep.get("at_ceiling") or []
            px = sum(r_["px"] for r_ in atc)
            row.update(range_px=int(m.sum()), range_px_interior=int(mi.sum()),
                       at_ceiling_px_weighted=round(sum(r_["px"] * r_["at_ceiling_share"] for r_ in atc) / max(px, 1), 4),
                       at_ceiling_max=max([r_["at_ceiling_share"] for r_ in atc], default=None),
                       bands_m={k: round(v, 1) for k, v in b.items()},
                       bands_over_anchor={k: round(b[k] / anc[k], 2) for k in b},
                       relief5_p50=round(float(np.median(r5[m])), 1), relief9km_p50=round(float(np.median(r9[m])), 1),
                       smooth_lt10=round(float((r5[m] < 10).mean()), 4), mean_m=round(float(z[m].mean()), 1),
                       rescale=sorted([r_ for r_ in rep.get("rescale", []) if r_.get("px", 0) >= 1000], key=lambda r_: -r_["px"])[:4],
                       family_bands_vs_earth=rep.get("family_bands_vs_earth"))
            big = row["rescale"][0] if row["rescale"] else None
            if big:
                lr, _ = ndimage.label(clsr == 4, np.ones((3, 3), bool)); lr = lr[CR]
                mm = (lr == big["comp"]) & dom
                row["hyps_main_comp"] = round((float(z[mm].mean()) - big["base"]) / max(big["envelope"] - big["base"], 1.0), 3)
                row["near_base50_main_comp"] = round(float((z[mm] < big["base"] + 50.0).mean()), 4)
            v31 = rep.get("small_cell_case_v31") or {}
            if v31.get("part1"):
                row["v31_part1"] = {k: v for k, v in v31["part1"].items() if k in ("components", "px", "v30_floored", "plain_unfloored", "at_ceiling_px_weighted", "margins")}
                row["v31_part1_rows"] = [{k: r_[k] for k in ("comp", "px", "q", "mode", "r_lo", "r_hi", "composite_p99_over_envelope", "v30_scale")} for r_ in v31["part1"]["rows"] if r_["px"] >= 1000]
            if v31.get("kvar_v31"):
                row["v31_kvar"] = v31["kvar_v31"]
        else:
            F = np.load(RF / rep["field"] / f"{slug}_uplift_field.npz")
            ug = F["upl_group"][y0w:y0w + h, x0w:x0w + w]; ut = F["upl_type"][y0w:y0w + h, x0w:x0w + w]
            g = dom & (ut == 2) & (ug == a.group)
            pl = g & ~np.isin(cls, (4, 5, 6, 11)); hl = g & (cls == 6)
            fin = [r_ for r_ in (rep.get("region_kinds_v25") or {}).get("regions", []) if r_.get("group") == a.group]
            f30 = [r_ for r_ in (rep.get("upland_fit_v30") or {}).get("groups", []) if r_.get("group") == a.group]
            v31 = [r_ for r_ in ((rep.get("small_cell_case_v31") or {}).get("part2") or {}).get("groups", []) if r_.get("group") == a.group]
            row.update(group=a.group, px=int(g.sum()), plain_px=int(pl.sum()), hill_px=int(hl.sum()),
                       relief5_plain_p10_p50_p90=[round(float(np.percentile(r5[pl], q)), 1) for q in (10, 50, 90)],
                       relief5_hill_p50=round(float(np.median(r5[hl])), 1) if hl.any() else None,
                       relief9km_plain_p50=round(float(np.median(r9[pl])), 1), window_9km_cells=n9,
                       smooth_lt10_plain=round(float((r5[pl] < 10).mean()), 4),
                       mean_m=round(float(z[g].mean()), 1), target_mean_m=round(float(F["upl_mean"][y0w:y0w + h, x0w:x0w + w][g].mean()), 1),
                       final_v25=(fin[0].get("final") if fin else None), fit_v30=(f30[0] if f30 else None), part2_v31=(v31[0] if v31 else None))
        # the texture-coherence probe on the window (the ETOPO references at the build spacing are added once below)
        try:
            b_, sp_ = TCP.build_crops(d / f"{slug}_lem.npy", slug, [("win", y0w + h // 2, x0w + w // 2)], size=min(h, w), origin=(y0r, x0r))
            row["coherence"] = b_["win"]; out["coherence_spacing_km"] = round(sp_, 3)
        except Exception as e_:
            row["coherence"] = f"failed: {e_!r}"
        out["panels"][lab] = row
        zi = iso(z, dy, dx, s)
        hs = hillshade(zi * a.exag, s, s)
        wat = ndimage.zoom(np.isin(cls, (0, 1, 2)).astype(np.uint8), (dy / s, dx / s), order=0).astype(bool)
        rgb = np.stack([hs] * 3, -1); rgb[wat[:hs.shape[0], :hs.shape[1]]] = (150, 180, 210)
        imgs.append(rgb); labels.append(lab + (f" (vert x{a.exag:g})" if a.exag != 1 else ""))
        if a.zoom:
            zy, zx = a.zoom
        else:
            yy_, xx_ = np.nonzero(dom); zy, zx = int(np.median(yy_)), int(np.median(xx_))
        zooms.append((rgb, int(zy * dy / s), int(zx * dx / s)))
    # ETOPO reference: resampled to the same isotropic spacing, the same physical extent from its centre
    E = np.load(RF / "etopo2022_windows_20260924_v1" / f"{a.etopo}.npz")
    ez = E["z"].astype(np.float64); elat = float(np.mean(E["lat"]))
    edx = ETOPO_DY * np.cos(np.radians(elat))
    ezi = iso(ez, ETOPO_DY, edx, s)
    Hh, Ww = imgs[0].shape[:2]
    cy_, cx_ = ezi.shape[0] // 2, ezi.shape[1] // 2
    ey0, ex0 = max(0, cy_ - Hh // 2), max(0, cx_ - Ww // 2)
    ec = ezi[ey0:ey0 + Hh, ex0:ex0 + Ww]
    ehs = hillshade(ec, s, s)
    erg = np.stack([ehs] * 3, -1); erg[ec <= 0] = (150, 180, 210)
    pad = np.full((Hh, Ww, 3), 240, np.uint8); pad[:erg.shape[0], :erg.shape[1]] = erg
    imgs.append(pad); labels.append(f"ETOPO {a.etopo} (same km extent, iso {s:.3f} km)")
    zooms.append((pad, Hh // 2, Ww // 2))
    try:
        out["etopo_coherence_at_build_spacing"] = TCP.etopo(out.get("coherence_spacing_km", max(dy, dx)))
    except Exception as e_:
        out["etopo_coherence_at_build_spacing"] = f"failed: {e_!r}"
    # the canvas: row 1 full panels, row 2 the 4x zooms (a quarter of the extent around the zoom centre)
    gap, top = 8, 44
    W_ = len(imgs) * Ww + (len(imgs) + 1) * gap
    cv = Image.new("RGB", (W_, top + 2 * (Hh + 22) + gap), (245, 245, 245)); dr = ImageDraw.Draw(cv)
    dr.text((gap, 6), a.title or f"{slug} {a.kind} window: Stage D, fixed light 315/45, isotropic {s:.3f} km/px (N-S cells resampled {dy / s:.2f}x); row 2: 4x zoom", fill=(0, 0, 0))
    dr.text((gap, 22), f"extent {Hh * s:.0f} x {Ww * s:.0f} km per panel; zoom {Hh * s / 4:.0f} x {Ww * s / 4:.0f} km", fill=(60, 60, 60))
    for k, (im, lab) in enumerate(zip(imgs, labels)):
        x0 = gap + k * (Ww + gap)
        cv.paste(Image.fromarray(im), (x0, top + 16)); dr.text((x0, top), lab[:60], fill=(0, 0, 0))
        zim, zy_, zx_ = zooms[k]
        hq, wq = Hh // 4, Ww // 4
        y0q = int(np.clip(zy_ - hq // 2, 0, zim.shape[0] - hq)); x0q = int(np.clip(zx_ - wq // 2, 0, zim.shape[1] - wq))
        crop = Image.fromarray(zim[y0q:y0q + hq, x0q:x0q + wq]).resize((wq * 4, hq * 4), Image.NEAREST)
        cv.paste(crop, (x0, top + Hh + 22 + 16 + gap)); dr.text((x0, top + Hh + 22 + gap), f"{lab[:40]} 4x", fill=(0, 0, 0))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    cv.save(a.out)
    Path(a.json).write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ("rescale", "family_bands_vs_earth", "gates", "v31_part1_rows", "final_v25", "fit_v30", "part2_v31")} for k, v in out["panels"].items()}, indent=1, default=str))


if __name__ == "__main__":
    main()
