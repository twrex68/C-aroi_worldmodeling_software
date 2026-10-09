#!/usr/bin/env python3
"""
l3_glacial_v4.py (2026-10-01, agent_K; Stage H) -- v3 with the districts loader v2 (+ the sparse generation v11 that
carries the world-island sheets); every other sheet == v3.
l3_glacial_v3.py (2026-09-29, agent_J) -- v2 with the sheet geometry through cearoi_s12_sheet_geom_v1 (the window's frame and
the mean steps from the adapter), so Polnaria (the azeq sheet) runs; the ten sheets == v2 bit-exact.

l3_glacial_v2.py -- v1 with the fjord-family trough geometry as parameters (--fjord-w0/-wmax/-g0/-gmax/-rcap; the
fjord calibration, R93-1) and the created (not total) depth on the trough-lake candidates.

l3_glacial_v1.py -- Stage E, the glacial pass (architecture §E; ADQ-83 (a) accepted in R85: glacial sculpture where the
district is flagged glacial OR the range crest sits above the local snowline; scope re-read after climate pass 3).
Declared as LANDFORM GEOMETRY, not ice physics; every number is a candidate judged on the plates.

    python l3_glacial_v1.py --slug lp --field <Stage C dir> --lem <Stage D dir> --out <new dir>

1. SOURCES (ice accumulation areas), inside the sculpt domain (the Stage D domain + unprotected valley/pass-corridor
   cells + unprotected plain cells of fjord-coast district blocks, so fjord troughs reach the coast):
     - the R33-1 glacial overlay blocks (glacial_overlay_20260920_v1: LP's selected cold-latitude chunks + E038);
     - the fjord (8) and old-glaciated (17) families;
     - the snowline proxy (PROVISIONAL until pass 3): L8 p2d peak SWE >= SWE_G mm on the Stage D surface's mountain cells.
2. GLACIATED TRUNKS: on the Stage D surface's D8 network, cells whose ice-source catchment acc_g >= A_G0 km2 and whose
   catchment is at least half ice source (valley glaciers descend from the sources until the share falls below 1/2).
3. OVERDEEPENING: trunk floors lowered by min(G_MAX, G0 (acc_g / A_G0)^0.3), never more than 35% of the local 10-km relief.
4. U-TROUGHS: every cell within the half-width w = W0 (acc_g / A_G0)^0.3 km (<= W_MAX) of its nearest trunk cell is
   re-profiled toward the trunk floor f: z' = f + (z - f) * max(0, (t - FF) / (1 - FF)), t = d / w (flat floor FF w,
   walls steepening to the trough shoulder, continuous at t = 1); only lowering. Tributary troughs are not regraded to the
   deepened trunk, so they HANG where the trunk was overdeepened.
5. CIRQUES at the trunk heads at or above CIRQUE_MIN_M: bowls of radius R_C km, floor D_C m (+-3% seeded) below the head, z' = h + (z - h) (d / R_C)^2.
   Arêtes are below the native pixel (~2 km) and are not drawn (declared).
6. INFILL: the closed basins the pass creates (overdeepenings, cirque tarns) are filled to their sills (sediment flats;
   capped at the pre-pass height); their footprints are listed as TROUGH-LAKE CANDIDATES for the author (new water bodies
   are the author's call, R84-4 spirit) -- not added to the partition.
7. Protected cells, lone summits (the 0.5-m top set) and every cell outside the sculpt domain are bit-exact.
Outputs <slug>_glacial.npy (heights), <slug>_glacial_touched.npy (bool), candidates.json, report.json, plate.
"""
import argparse
import json
import time
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

import cearoi_erosion_v6 as E5
import cearoi_metric_v1 as M
import cearoi_native_geom_v1 as G
import cearoi_s12_sheet_geom_v1 as SGEO     # v3: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)
import cearoi_seeds_v1 as SS

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SEED = 20260918
BLOCK = 96
SWE_G = 1000.0         # mm peak SWE: the provisional snowline proxy (pass 3 re-reads the scope)
A_G0 = 25.0            # km2 ice catchment for a glaciated trunk
G0, G_MAX = 60.0, 350.0
W0, W_MAX = 2.0, 9.0   # km half-width
FF = 0.3
R_C, D_C = 2.5, 110.0  # km, m
CIRQUE_MIN_M = 500.0   # cirques only at heads at or above this height (declared)


def blocks_to_px(blk, H, W):
    a = np.kron(blk, np.ones((BLOCK, BLOCK), blk.dtype))
    return np.pad(a, ((0, max(0, H - a.shape[0])), (0, max(0, W - a.shape[1]))), mode="edge")[:H, :W]


def network(z, geom, outlets, w=None):
    H, W = z.shape
    gyy = np.ascontiguousarray(geom["gyy"], np.float32).ravel(); gxy = np.ascontiguousarray(geom["gxy"], np.float32).ravel()
    gyx = np.ascontiguousarray(geom["gyx"], np.float32).ravel(); gxx = np.ascontiguousarray(geom["gxx"], np.float32).ravel()
    area = np.ascontiguousarray(geom["area_km2"], np.float64).ravel()
    seeds = np.ascontiguousarray(outlets)
    zf = E5.fill_epsilon(z.astype(np.float64), seeds, 1e-4, np.ones(8, np.float64), False)
    recv, dist = E5.steepest_receivers(zf, seeds.ravel(), gyy, gxy, gyx, gxx, H, W, False)
    order = np.argsort(zf, kind="stable").astype(np.int32)
    acc = np.zeros(H * W, np.float64)
    E5.accumulate_area(order, recv, area, acc)
    accg = None
    if w is not None:
        accg = np.zeros(H * W, np.float64)
        E5.accumulate_area(order, recv, area * w.ravel(), accg)
        accg = accg.reshape(H, W)
    return zf, recv, acc.reshape(H, W), accg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default="lp")
    ap.add_argument("--field", required=True)
    ap.add_argument("--lem", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fjord-w0", type=float, default=W0)
    ap.add_argument("--fjord-wmax", type=float, default=W_MAX)
    ap.add_argument("--fjord-g0", type=float, default=G0)
    ap.add_argument("--fjord-gmax", type=float, default=G_MAX)
    ap.add_argument("--fjord-rcap", type=float, default=0.35)
    a = ap.parse_args()
    slug, out = a.slug, Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    t0 = time.perf_counter()
    F = np.load(Path(a.field) / f"{slug}_uplift_field.npz")
    lemrep = json.loads((Path(a.lem) / "report.json").read_text(encoding="utf-8"))
    y0w, x0w, hw, ww = lemrep["window"]
    sw = (slice(y0w, y0w + hw), slice(x0w, x0w + ww))
    prot, outl, fam = F["protect"][sw], F["outlets"][sw].copy(), F["family"][sw]
    part = lemrep["partition"]
    cls_f = np.load(RF / part / f"{slug}_partition.npz")["cls"]
    Hf, Wf = cls_f.shape
    cls = cls_f[sw]
    if (hw, ww) != (Hf, Wf):
        outl[0, :] = outl[-1, :] = outl[:, 0] = outl[:, -1] = True
    zD = np.load(Path(a.lem) / f"{slug}_lem.npy").astype(np.float64)
    dom = np.load(Path(a.lem) / f"{slug}_lem_domain.npy")
    H, W = zD.shape
    nt = SGEO.sheet_geom(slug, Hf, Wf)     # v3: the adapter (the ten sheets: v2's NativeTransform arithmetic; Polnaria: azeq)
    geom = nt.geom_grid(np.arange(y0w, y0w + H, dtype=np.float64), np.arange(x0w, x0w + W, dtype=np.float64))
    dy, dx = nt.mean_step_km(); step = 0.5 * (dy + dx)
    gyy_l = np.hypot(np.asarray(geom['gyy'], np.float64), np.asarray(geom['gxy'], np.float64))   # local N-S cell length (km)
    gxx_l = np.hypot(np.asarray(geom['gyx'], np.float64), np.asarray(geom['gxx'], np.float64))   # local E-W cell length (km)
    import cearoi_districts_loader_v2 as DL     # v4: + the Stage H generation v11 (sparse; every other sheet == v3)
    dfam = blocks_to_px(DL.load_districts(slug, purpose="terrain")["district"].astype(np.uint8), Hf, Wf)[sw]
    gpath = RF / "glacial_overlay_20260920_v1" / f"{slug}_glacial.npz"
    gflag = blocks_to_px(np.load(gpath)["glacial"].astype(np.uint8), Hf, Wf)[sw].astype(bool) if gpath.exists() else np.zeros((H, W), bool)
    swe = np.asarray(np.load(RF / f"l8_routing_20260924_v16_p2d_{slug}/{slug}_l8.npz", mmap_mode="r")["swe_peak_mm"][sw], np.float32)
    swe = np.nan_to_num(swe, nan=0.0)
    # ---- 1 sculpt domain and ice sources
    sculpt = (dom | (np.isin(cls, (8, 9)) & ~prot) | ((dfam == 8) & (cls == 12) & ~prot)) & ~prot
    lone_top = np.zeros((H, W), bool)
    lab_l, n_l = ndimage.label(cls == 5, np.ones((3, 3), bool))
    for i, sl in enumerate(ndimage.find_objects(lab_l), 1):
        if sl is None:
            continue
        m = lab_l[sl] == i
        zi = zD[sl]; top = zi[m].max()
        lone_top[sl] |= m & (zi >= top - 0.5)
    sculpt &= ~lone_top
    src_flag = gflag & sculpt
    src_fam = np.isin(fam, (8, 17)) & sculpt
    src_swe = (swe >= SWE_G) & dom
    src = src_flag | src_fam | src_swe
    # ---- 2 glaciated trunks
    zf, recv, acc, accg = network(zD, geom, outl, src.astype(np.float64))
    trunk = sculpt & (accg >= A_G0) & (accg >= 0.5 * acc)
    rr = recv.ravel()
    tr = trunk.ravel()
    has_td = np.zeros(H * W, bool)
    idx = np.nonzero(tr & (rr >= 0))[0]
    has_td[rr[idx]] = True
    heads = trunk & ~has_td.reshape(H, W)
    # ---- 3 overdeepening (relative to the local 10-km relief)
    n10 = max(3, int(round(10.0 / step)) | 1)
    relief10 = ndimage.maximum_filter(zD, size=n10) - zD
    ratio = np.clip(accg / A_G0, 1.0, None)
    fjf = np.isin(fam, (8, 17))                                    # v2: fjord / old-glaciated trunks take the fjord set
    g0c = np.where(fjf, a.fjord_g0, G0); gmc = np.where(fjf, a.fjord_gmax, G_MAX); rcc = np.where(fjf, a.fjord_rcap, 0.35)
    deep = np.where(trunk, np.minimum(np.minimum(gmc, g0c * ratio ** 0.3), rcc * relief10), 0.0)
    del g0c, gmc, rcc
    floor = np.where(trunk, zD - deep, np.nan)
    floor = np.where(trunk & (floor < 1.0), np.minimum(zD, 1.0), floor)
    # ---- 4 U-troughs
    z = zD.copy()
    if trunk.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~trunk, sampling=(float(np.median(gyy_l)), float(np.median(gxx_l))), return_indices=True)
        Yg, Xg = np.indices((H, W))
        dist = np.hypot((Yg - iy) * gyy_l, (Xg - ix) * gxx_l)            # local metric (km)
        del Yg, Xg
        wkm = np.where(fjf, np.minimum(a.fjord_wmax, a.fjord_w0 * ratio ** 0.3), np.minimum(W_MAX, W0 * ratio ** 0.3))
        wn = wkm[iy, ix]
        near = sculpt & (dist < wn)
        ny, nx_ = np.nonzero(near)
        f = floor[iy[ny, nx_], ix[ny, nx_]]
        t = dist[ny, nx_] / wn[ny, nx_]
        zc = z[ny, nx_]
        prof = np.clip((t - FF) / (1.0 - FF), 0.0, 1.0)
        zn = np.where(zc > f, f + (zc - f) * prof, zc)
        z[ny, nx_] = np.minimum(zc, zn)
        z[trunk] = np.minimum(z[trunk], floor[trunk])
        del dist, iy, ix, wn
    # ---- 5 cirques at the heads
    hy, hx = np.nonzero(heads & (z >= CIRQUE_MIN_M))
    rng = SS.rng(SEED, slug, "glacial_v1", "cirques")
    rpx = int(np.ceil(R_C / float(gxx_l.min()))) + 1
    for y, x in zip(hy, hx):
        dc = D_C * float(rng.uniform(0.97, 1.03))
        h = max(z[y, x] - dc, min(float(z[y, x]), 1.0))
        ya, yb, xa, xb = max(0, y - rpx), min(H, y + rpx + 1), max(0, x - rpx), min(W, x + rpx + 1)
        yy, xx = np.mgrid[ya:yb, xa:xb]
        d = np.hypot((yy - y) * gyy_l[y, x], (xx - x) * gxx_l[y, x]) / R_C
        sub = z[ya:yb, xa:xb]; ok = (d < 1.0) & sculpt[ya:yb, xa:xb] & (sub > h)
        sub[ok] = np.minimum(sub[ok], h + (sub[ok] - h) * d[ok] ** 2)
    # ---- 6 infill the created closed basins (to the sill, capped at the pre-pass height); list candidates
    z = np.maximum(z, np.minimum(zD, 1.0))
    changed = z < zD - 1e-6
    zfill = np.asarray(E5.fill_epsilon(z, np.ascontiguousarray(outl), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)
    zfill0 = np.asarray(E5.fill_epsilon(zD, np.ascontiguousarray(outl), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)
    basin = changed & ((zfill - z) > (zfill0 - zD) + 0.5)
    created = np.where(basin, (zfill - z) - (zfill0 - zD), 0.0)   # v2: the created depth
    del zfill0
    zb = np.where(basin, np.minimum(zfill, zD), z)
    lab_b, n_b = ndimage.label(basin, np.ones((3, 3), bool))
    cand = []
    if n_b:
        area_km2 = np.asarray(geom["area_km2"], np.float64)
        dep = created
        for i, sl in enumerate(ndimage.find_objects(lab_b), 1):
            m = lab_b[sl] == i
            A = float(area_km2[sl][m].sum())
            if A < 20.0:
                continue
            yy, xx = np.nonzero(m)
            cand.append(dict(id=len(cand) + 1, y=int(sl[0].start + yy.mean()), x=int(sl[1].start + xx.mean()), area_km2=round(A, 1),
                             max_depth_m=round(float(dep[sl][m].max()), 1), sill_m=round(float(zfill[sl][m].max()), 1)))
        cand.sort(key=lambda c_: -c_["area_km2"])
    z = zb
    z[~sculpt] = zD[~sculpt]
    z32 = z.astype(np.float32)
    touched = z32 != zD.astype(np.float32)
    # ---- gates
    g = dict(protection_bit_exact=bool(np.array_equal(z32[prot], zD.astype(np.float32)[prot])),
             outside_domain_bit_exact=bool(np.array_equal(z32[~sculpt], zD.astype(np.float32)[~sculpt])),
             only_lowering=bool((z32 <= zD.astype(np.float32) + 1e-3).all()),
             lone_summits_kept=bool(np.array_equal(z32[lone_top], zD.astype(np.float32)[lone_top])),
             land_above_sea=bool((z32[touched] >= np.minimum(zD.astype(np.float32)[touched], 1.0) - 1e-3).all()) if touched.any() else True)
    bpx = max(4, int(round(64.0 / step)))
    dz = np.where(touched, z - zD, 0.0)
    bm = ndimage.uniform_filter(dz, bpx)
    rep = dict(producer=Path(__file__).name, slug=slug, generation=out.name, date=str(date.today()),
               authority="ADQ-83 (a) (R85); the author 2026-09-25 'build full sheet ... and all'; architecture §E",
               window=[y0w, x0w, hw, ww], inputs=dict(field=Path(a.field).name, lem=Path(a.lem).name, partition=part, glacial_overlay=gpath.parent.name if gpath.exists() else None,
                           l8=f"l8_routing_20260924_v16_p2d_{slug}"),
               params=dict(SWE_G_mm=SWE_G, A_G0_km2=A_G0, G0_m=G0, G_MAX_m=G_MAX, W0_km=W0, W_MAX_km=W_MAX, fjord_families=[8, 17], fjord_w0_km=a.fjord_w0, fjord_wmax_km=a.fjord_wmax, fjord_g0_m=a.fjord_g0, fjord_gmax_m=a.fjord_gmax, fjord_relief_cap=a.fjord_rcap, FF=FF, R_C_km=R_C, D_C_m=D_C,
                           relief_cap="0.35 x local 10-km relief", seeds=[slug, "glacial_v1", "cirques"]),
               sources_px=dict(overlay=int(src_flag.sum()), family_fjord_oldglac=int(src_fam.sum()), snowline_swe=int(src_swe.sum()), total=int(src.sum())),
               trunk_px=int(trunk.sum()), trunk_km=round(float(trunk.sum() * step), 1), heads=int(heads.sum()),
               deepening_m=dict(p50=round(float(np.median(deep[trunk])), 1), max=round(float(deep[trunk].max()), 1)) if trunk.any() else None,
               touched_px=int(touched.sum()), lowered_m=dict(p50=round(float(np.median(-dz[touched])), 1), p99=round(float(np.percentile(-dz[touched], 99)), 1)) if touched.any() else None,
               infilled_px=int(basin.sum()), trough_lake_candidates=len(cand),
               block64_mean_change_m=dict(min=round(float(bm.min()), 1)),
               gates=g, all_green=all(g.values()), seconds=round(time.perf_counter() - t0, 1))
    out.mkdir(parents=True)
    np.save(out / f"{slug}_glacial.npy", z32)
    np.save(out / f"{slug}_glacial_touched.npy", touched)
    (out / "trough_lake_candidates.json").write_text(json.dumps(dict(slug=slug, note="closed basins created by the glacial pass, INFILLED to their sills in this generation; each is a trough-lake candidate for the author's word (R84-4: the drawing decides water)", candidates=cand), indent=1), encoding="utf-8")
    (out / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    # plate: the densest glacial 600-px crop, before | after | lowering
    if touched.any():
        k = max(1, int(round(60.0 / step)))
        dens = ndimage.uniform_filter(touched.astype(np.float32), k)
        cy_, cx_ = np.unravel_index(np.argmax(dens), dens.shape)
        C = 600
        y0 = int(np.clip(cy_ - C // 2, 0, max(0, H - C))); x0 = int(np.clip(cx_ - C // 2, 0, max(0, W - C)))
        s = (slice(y0, y0 + C), slice(x0, x0 + C))

        def hs(zz):
            gy, gx = np.gradient(zz.astype(np.float64), step * 1000.0)
            a_, h_ = np.radians(315.0), np.radians(45.0)
            v = (np.sin(h_) + np.cos(h_) * (gx * np.cos(a_) - gy * np.sin(a_))) / np.sqrt(1 + gx ** 2 + gy ** 2)
            return (np.clip(v, 0, 1) * 255).astype(np.uint8)
        low = np.clip(-dz[s] / 300.0, 0, 1)
        L3 = np.stack([255 * np.ones_like(low), 255 * (1 - low), 255 * (1 - low)], -1).astype(np.uint8)
        cv = Image.new("RGB", (3 * (C + 8), C + 40), (240, 240, 240)); d = ImageDraw.Draw(cv)
        d.text((6, 6), f"Stage E {slug} at y{y0} x{x0}: Stage D | glacial pass | lowering (0-300 m); trunks {rep['trunk_km']} km, "
                       f"heads {rep['heads']}, candidates {len(cand)}; gates {'GREEN' if rep['all_green'] else g}", fill=(10, 10, 10))
        for i_, im in enumerate((hs(zD[s]), hs(z[s]))):
            cv.paste(Image.fromarray(im).convert("RGB"), (i_ * (C + 8), 40))
        cv.paste(Image.fromarray(L3), (2 * (C + 8), 40))
        cv.save(out / f"{slug}_glacial_plate.png")
    print(json.dumps({k: rep[k] for k in ("sources_px", "trunk_km", "heads", "deepening_m", "touched_px", "lowered_m", "infilled_px",
                                           "trough_lake_candidates", "gates", "seconds")}, indent=0))


if __name__ == "__main__":
    main()
