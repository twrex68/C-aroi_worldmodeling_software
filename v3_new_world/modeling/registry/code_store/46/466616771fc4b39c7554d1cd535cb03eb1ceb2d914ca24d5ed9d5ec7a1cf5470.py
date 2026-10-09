#!/usr/bin/env python3
"""
l3_lake_lobe_v2.py -- v1 + the PERCHED-LAKE hold (as feather producer v4): land near lake k no higher than
its level is held, dilated by the seal + 1 px (v1 unsealed perched lakes on Kal Ushar and Karas Guran).

l3_lake_lobe_v1.py -- the LAKES-ONLY lobe pass (R86-2; ADQ-85): reshape the 50-150 km lobe shapes of every lake on a
sheet, on top of partition v17 (the feathered shores), keeping each lake's area, drawn islands and seal exactly.
Sea coasts are untouched.

    python l3_lake_lobe_v1.py --slug lp --base <partition_20260924_v17_<slug> dir> --frac 0.08 --out <new dir>

Per lake k (sequentially, each on its bounding box + margin), with the Stage G core (cearoi_shore_feather_v4.feather: neck-only thin holds):
  * width W_k = 2 x mean inscribed distance of the lake (km); eq. diameter D_k = 2 sqrt(area / pi);
  * wavelengths lam_max = clip(0.3 D_k, 40, 150) km, lam_max/2, lam_max/4 (the lobe scale only -- the feathered
    detail below it is carried by the level set), weights (lam/lam_max)^0.55 (the R78 / Stage G spectrum);
  * A_rms = frac x W_k, A_peak = 2 A_rms (frac: the plate candidate, e.g. 0.04 / 0.08 / 0.12);
  * held: every pixel nearer to another water body (the sea, other lakes) than to lake k, every pixel farther from
    lake k than the band, channels, pass/valley/corridor classes, the Riftlands, range and lone classes, the drainage
    graph's ports and edge courses, the Sil crater windows -- each dilated 3 px; the core adds thin features and the
    land between different water bodies, and gates topology (8- and 4-connectivity);
  * area of lake k and of every land component (each drawn island) exact to the pixel (the core's keyed offsets).
Applied: new water -> the lake (class 2, lake id, its level); new land -> the nearest original land pixel's class,
height, valley/corridor ids. Everything else bit-identical.
Outputs: <slug>_partition.npz (+ .json), <slug>_elev_feathered.npy, report.json (per lake: scales, amplitude,
area, islands, compactness, ring seal, sea gap, changed px), and a whole-lake plate per lake (base | lobe pass).
Exit 2 on any red gate.
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_render_v1 as RD
import cearoi_seeds_v1 as SS
import cearoi_sheet_geom_v2 as SG
import cearoi_shore_feather_v4 as SF

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SEED = 20260918
HOLD_CLS = (3, 4, 5, 7, 8, 9, 10)


def lobe_noise(shape, step_yx, lam_max, slug, k):
    dy, dx = step_yx
    out = np.zeros(shape, np.float32)
    lams = [lam_max, lam_max / 2, lam_max / 4]
    for lam in lams:
        wn = SS.rng(SEED, slug, "lake_lobe_v1", int(k), int(round(lam * 1000))).standard_normal(shape, dtype=np.float32)
        g = ndimage.gaussian_filter(wn, (lam / 4.0 / dy, lam / 4.0 / dx))
        s = float(g.std())
        if s > 0:
            out += ((lam / lams[0]) ** SF.SPEC_EXP / s) * g
    return out / max(float(out.std()), 1e-9), lams


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--base", required=True)
    ap.add_argument("--frac", type=float, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    slug, base, out = a.slug, Path(a.base), Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    P = dict(np.load(base / f"{slug}_partition.npz"))
    z = np.load(base / f"{slug}_elev_feathered.npy")
    cls0, lid0, z0 = P["cls"].copy(), P["lake_id"].copy(), z.copy()
    cls, lid = P["cls"].copy(), P["lake_id"].copy()
    vid, cid = P["valley_id"].copy(), P["corridor_id"].copy()
    H, W = cls.shape
    dy, dx = SG.sheet_geom(slug).mean_step_km()
    px = 0.5 * (dy + dx)
    # caller protections (whole sheet), 3 px margin
    prot = np.isin(cls, HOLD_CLS)
    gp = SG.graph_path(slug)
    G = json.loads(gp.read_text(encoding="utf-8")) if gp.exists() else {"ports": [], "edges": []}
    for p_ in G.get("ports", []):
        yy, xx = p_["yx"]
        prot[max(0, yy - 8):yy + 9, max(0, xx - 8):xx + 9] = True
    for e_ in G.get("edges", []):
        for yy, xx in e_.get("course_yx", []):
            iy, ix = int(round(yy)), int(round(xx))
            if 0 <= iy < H and 0 <= ix < W:
                prot[max(0, iy - 4):iy + 5, max(0, ix - 4):ix + 5] = True
    hj = SG.elev_path(slug).with_suffix(".json")
    craters = json.loads(hj.read_text(encoding="utf-8")).get("craters", []) if hj.exists() else []
    for c_ in craters:
        y0, x0, y1, x1 = c_["window"]
        prot[y0:y1 + 1, x0:x1 + 1] = True
    prot = ndimage.distance_transform_edt(~prot) <= 3 if prot.any() else prot
    lake_ids = [int(k) for k in np.unique(lid) if k > 0]
    names = {int(b["lake_id"]): b.get("name", "") for b in json.loads(str(P["_meta"])).get("lake_bodies", [])}
    lakes_rep = []
    all_green = True
    for k in lake_ids:
        m = lid == k
        area_km2 = float(m.sum()) * dy * dx
        ys, xs = np.nonzero(m)
        pad0 = 10
        sl0 = (slice(max(0, ys.min() - pad0), min(H, ys.max() + pad0 + 1)), slice(max(0, xs.min() - pad0), min(W, xs.max() + pad0 + 1)))
        dins = ndimage.distance_transform_edt(m[sl0], sampling=(dy, dx))[m[sl0]]
        width = 2.0 * float(dins.mean())
        eqd = 2.0 * np.sqrt(area_km2 / np.pi)
        lam_max = float(np.clip(0.3 * eqd, 40.0, 150.0))
        a_rms = a.frac * width
        a_peak = 2.0 * a_rms
        pad = int(np.ceil((a_peak * 1.25 * 2 + lam_max) / min(dy, dx))) + 10
        sl = (slice(max(0, ys.min() - pad), min(H, ys.max() + pad + 1)), slice(max(0, xs.min() - pad), min(W, xs.max() + pad + 1)))
        c_ = cls[sl]; l_ = lid[sl]
        sea = np.isin(c_, (0, 1))
        sea_lab, n_sea = ndimage.label(sea, SF.S8)
        body = sea_lab.astype(np.int32)
        body[l_ > 0] = n_sea + l_[l_ > 0].astype(np.int32)
        me = l_ == k
        other = (body > 0) & ~me
        d_me = ndimage.distance_transform_edt(~me, sampling=(dy, dx))
        d_ot = ndimage.distance_transform_edt(~other, sampling=(dy, dx)) if other.any() else np.full(me.shape, np.inf)
        band = a_peak * 1.25 + px
        hold = prot[sl] | (d_ot <= d_me) | (d_me > band + 2 * px)
        lvl_k = float(np.unique(z[sl][me])[0])
        low = (~me) & ~(l_ > 0) & ~np.isin(c_, (0, 1, 3)) & (z[sl] <= lvl_k) & (d_me <= band + 4 * px)
        if low.any():
            hold |= ndimage.distance_transform_edt(~low) <= 4
        perched_px = int(low.sum())
        # the lake's own interior far from any shore cannot change anyway; the islands' shores are lake k's shores
        noise, lams = lobe_noise(c_.shape, (dy, dx), lam_max, slug, k)
        nb_, frep = SF.feather(body, hold, noise, (dy, dx), a_rms, a_peak, log=lambda *_: None)
        w0 = body > 0; w1 = nb_ > 0
        gained_land = w0 & ~w1; lost_land = ~w0 & w1
        assert not (gained_land & ~me).any() and not (lost_land & ~(nb_ == n_sea + k)).any(), "a non-target body changed"
        # apply inside the crop
        Cc, Lc, Zc, Vc, Oc = cls[sl], lid[sl], z[sl], vid[sl], cid[sl]
        lvl = float(np.unique(Zc[me])[0])
        _, iL = ndimage.distance_transform_edt(w0, return_indices=True)
        gy, gx = np.nonzero(gained_land)
        sy, sx = iL[0][gy, gx], iL[1][gy, gx]
        del iL
        Cn, Ln, Zn, Vn, On = Cc.copy(), Lc.copy(), Zc.copy(), Vc.copy(), Oc.copy()
        Cn[gy, gx] = Cc[sy, sx]; Zn[gy, gx] = Zc[sy, sx]; Ln[gy, gx] = 0; Vn[gy, gx] = Vc[sy, sx]; On[gy, gx] = Oc[sy, sx]
        ly, lx = np.nonzero(lost_land)
        Cn[ly, lx] = 2; Zn[ly, lx] = lvl; Ln[ly, lx] = k; Vn[ly, lx] = 0; On[ly, lx] = 0
        m0c, m1c = me, Ln == k
        i0, i1 = SF.enclosed_islands(m0c), SF.enclosed_islands(m1c)
        seac = np.isin(Cn, (0, 1))
        r0 = ndimage.binary_dilation(m0c, SF.S8, 3) & ~m0c & ~np.isin(Cc, (0, 1)) & ~(Lc > 0)
        r1 = ndimage.binary_dilation(m1c, SF.S8, 3) & ~m1c & ~seac & ~(Ln > 0)
        gap0 = float(ndimage.distance_transform_edt(~sea, sampling=(dy, dx))[m0c].min()) if sea.any() else float("inf")
        gap1 = float(ndimage.distance_transform_edt(~seac, sampling=(dy, dx))[m1c].min()) if seac.any() else float("inf")
        g = dict(topology_ok=bool(frep["topology_ok"]), area_exact=int(m1c.sum()) == int(m0c.sum()),
                 islands_unchanged=len(i0) == len(i1),
                 lake_sea_contact_zero=not bool((ndimage.binary_dilation(seac, SF.S8) & (Ln > 0)).any()),
                 ring_sealed=(float(Zn[r1].min()) > lvl) if (r1.any() and r0.any() and float(Zc[r0].min()) > lvl) else True,
                 sea_gap_held=gap1 >= min(gap0, float(frep.get("gap_km", 0.0))) - 1e-6,
                 protected_bit_exact=bool(np.array_equal(Cn[prot[sl]], Cc[prot[sl]]) and np.array_equal(Zn[prot[sl]], Zc[prot[sl]])))
        cls[sl], lid[sl], z[sl], vid[sl], cid[sl] = Cn, Ln, Zn, Vn, On
        green = all(g.values())
        all_green &= green
        lakes_rep.append(dict(lake_id=k, name=names.get(k, ""), area_km2=round(area_km2), width_km=round(width, 1),
                              eq_diam_km=round(eqd, 1), lam_km=[round(v, 1) for v in lams], a_rms_km=round(a_rms, 2),
                              a_peak_km=round(a_peak, 2), px0=int(m0c.sum()), px1=int(m1c.sum()),
                              changed_px=int((gained_land | lost_land).sum()), islands0=len(i0), islands1=len(i1),
                              compactness0=round(SF.compactness(m0c), 4), compactness1=round(SF.compactness(m1c), 4),
                              perimeter_px0=SF.perimeter_px(m0c), perimeter_px1=SF.perimeter_px(m1c),
                              sea_gap_km0=round(gap0, 2), sea_gap_km1=round(gap1, 2), level_m=round(lvl, 2),
                              feather=dict(rounds=frep.get("rounds"), hold_px=frep.get("hold_px"),
                                           extra_hold_px=frep.get("extra_hold_px"), shore_attenuation=frep.get("shore_attenuation")),
                              perched_low_px=perched_px,
                              gates=g, crop=[int(sl[0].start), int(sl[0].stop), int(sl[1].start), int(sl[1].stop)]))
        print(f"lake {k} ({names.get(k, '')[:30]}): W {width:.0f} km, lam_max {lam_max:.0f} km, A_rms {a_rms:.1f} km; changed "
              f"{lakes_rep[-1]['changed_px']:,} px; compactness {lakes_rep[-1]['compactness0']} -> {lakes_rep[-1]['compactness1']}; "
              f"islands {len(i0)} -> {len(i1)}; gates {'green' if green else g}", flush=True)
    # global: nothing outside the lakes' crops' changes; sea untouched
    sea0 = np.isin(cls0, (0, 1))
    glob = dict(sea_unchanged=bool(np.array_equal(sea0, np.isin(cls, (0, 1)))),
                lakes_all_green=bool(all_green))
    all_green = all(glob.values())
    out.mkdir(parents=True)
    Pm = json.loads(str(P["_meta"]))
    Pm.update(producer=Path(__file__).name, generation=out.name, date=str(date.today()),
              derived_from=f"{base.name}/{slug}_partition.npz",
              authority="R86-2 (ADQ-85: lakes-only lobe pass, plates first)",
              change=f"lake shores reshaped at the lobe scale (frac {a.frac}); sea coasts and all else identical")
    for lb_ in Pm.get("lake_bodies", []):
        lb_["pixels"] = int((lid == lb_["lake_id"]).sum())
    P.update(cls=cls, lake_id=lid, land_final=~np.isin(cls, (0, 1)), valley_id=vid, corridor_id=cid, _meta=np.array(json.dumps(Pm)))
    np.savez_compressed(out / f"{slug}_partition.npz", **P)
    (out / f"{slug}_partition.json").write_text(json.dumps(Pm, indent=1), encoding="utf-8")
    np.save(out / f"{slug}_elev_feathered.npy", z)
    rep = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()),
               authority="R86-2 (ADQ-85)", base=base.name, frac=a.frac,
               method=dict(width="2 x mean inscribed distance", lam_max="clip(0.3 eq-diam, 40, 150) km; + /2, /4",
                           a_rms="frac x width", a_peak="2 a_rms", spec_exp=SF.SPEC_EXP, hold_classes=HOLD_CLS,
                           core="cearoi_shore_feather_v4.feather"),
               seeds=dict(project_seed=SEED, seed_schema=SS.SEED_SCHEMA, keys=[slug, "lake_lobe_v1", "<lake id>", "<lam m>"]),
               lakes=lakes_rep, global_gates=glob, all_green=all_green)
    (out / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    # plate: each lake, whole, base | lobe pass, scaled to 700 px wide
    tiles = []
    for L_ in lakes_rep:
        y0, y1, x0, x1 = L_["crop"]
        f = max(1, int(np.ceil(max(y1 - y0, x1 - x0) / 700)))
        sl = (slice(y0, y1, f), slice(x0, x1, f))
        ims = [RD.render(zz[sl], px * f, cc[sl], ll[sl]) for zz, cc, ll in ((z0, cls0, lid0), (z, cls, lid))]
        row = np.concatenate([ims[0], np.full((ims[0].shape[0], 10, 3), 250, np.uint8), ims[1]], 1)
        cap = Image.new("RGB", (row.shape[1], 34), (250, 250, 250)); d = ImageDraw.Draw(cap)
        d.text((4, 3), f"lake {L_['lake_id']} {L_['name'][:40]}: base (v17 feathered) | lobe pass frac {a.frac} "
                       f"(A_rms {L_['a_rms_km']} km, lobes to {L_['lam_km'][0]} km); 1/{f} scale", fill=(10, 10, 10))
        d.text((4, 18), f"compactness {L_['compactness0']} -> {L_['compactness1']}; islands {L_['islands0']} -> {L_['islands1']}; "
                        f"area exact {L_['gates']['area_exact']}; gates {'green' if all(L_['gates'].values()) else 'RED'}", fill=(10, 10, 10))
        tiles.append(np.concatenate([np.asarray(cap), row], 0))
    if tiles:
        Wd = max(t.shape[1] for t in tiles)
        tiles = [np.pad(t, ((0, 8), (0, Wd - t.shape[1]), (0, 0)), constant_values=250) for t in tiles]
        Image.fromarray(np.concatenate(tiles, 0)).save(out / f"{slug}_lake_lobe_plate.png")
    print("ALL GATES GREEN" if all_green else f"GATES RED {glob}")
    sys.exit(0 if all_green else 2)


if __name__ == "__main__":
    main()
