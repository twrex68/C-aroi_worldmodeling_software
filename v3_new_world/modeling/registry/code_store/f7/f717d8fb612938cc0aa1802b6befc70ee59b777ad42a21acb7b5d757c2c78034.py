# REUSE CHECK: native read binding and optional diagnostic-plate suppression; see make_terrain_routing_qa_v5.py.
#!/usr/bin/env python3
"""
c1_terrain_routing_qa_v4.py (2026-10-01, Worker B1; D37) -- v3 with L8's own year basis: runoff (mm per 620-Ed Cearoi year,
L8) is converted with cearoi_hydro_v2.YEAR_ED x 86,400 s, not 3.15576e7 s (v3 was x1.69747 high); report key `year_basis`;
PROJECT honours CEAROI_PROJECT. Everything independent of Q is v3 bit-exact.
c1_terrain_routing_qa_v3.py (2026-09-29, agent_J) -- v2 with the sheet geometry through cearoi_s12_sheet_geom_v1 (the window's
frame from the adapter), so Polnaria (the azeq sheet) runs; the ten sheets == v2 bit-exact.

c1_terrain_routing_qa_v2.py -- v1 with the integrity stage's sanctioned sinks and basin classes (--sinks,
--basins: conditioning split into sanctioned / unresolved / other) and long profiles of the largest rivers.

c1_terrain_routing_qa_v1.py -- FINAL-SURFACE DRAINAGE QA (the author's fidelity specification, points 6, 7, 8, 13):
routes water over a built heights field and reports whether the terrain, the routed water and the displayed rivers agree.

    python c1_terrain_routing_qa_v1.py --slug lp --heights <npy> [--origin Y0 X0] --partition <dir> --lem <Stage D dir>
        --field <Stage C dir> --out <new dir> [--a0-km2 10]

1. OUTLETS: sea and drawn fjords (partition classes 0/1) and the sheet edge; sanctioned sinks kept as sinks: L8 terminal
   lakes and the L8 terminal sinks (rcv == -2: endorheic terminals and the Riftlands aquifer terminals, R80); the
   basins draining to them (dest_kind 2 / 3) are reported separately as sanctioned systems.
   Lakes are routed THROUGH (their surfaces are the record's level; render-only lake beds are never used).
2. CONDITIONING: priority-flood fill with an epsilon gradient from those outlets -> the conditioned surface; the
   difference (conditioned - raw) is the conditioning. Reported: cells, area, depth distribution, the depressions ranked
   by volume (location, area, max depth), and the channel length that crosses a filled cell ("affected reach").
3. ROUTING: steepest-descent receivers on the conditioned surface (the per-cell metric), accumulation of area and of
   L8 runoff (-> a discharge estimate Q, m3/s; provisional: pass-2 forcing).
4. NETWORK: potential drainage lines = accumulation >= A0 km2 (declared); rivers = Q >= 5 m3/s (the L8 river floor);
   large rivers = Q >= 500 m3/s. (USGS: DEM accumulation lines are not necessarily real streams.)
5. AGREEMENT: a channel cell "sits in its valley" when its RAW height is at or below the mean raw height of the cells
   2 px to either side across its flow direction; the share of channel length in-valley, on filled cells, and on
   ridge-like cells is reported by class (potential / river / large river).
6. DENSITY and REACHES: drainage density = channel length (km, physical, per-cell metric) / dry-land area (km2) at A0, by
   Stage C family and overall; Strahler orders; reach length and sinuosity distributions by order; channel spacing
   ~ 1 / (2 density).
7. GRID ALIGNMENT: orientation of channel chords 6 cells long, in PHYSICAL coordinates, histogram in 5-degree bins; the
   raster-axis index = share within +-2.5 deg of the E-W / N-S / native-diagonal directions over the share expected from
   a uniform distribution.
8. SEAMS: height-gradient jumps along Stage D tile edges and across mountain-domain / plain boundaries, against the
   same statistic one cell inside.
Outputs: conditioned.npy, conditioning.npy, network.npz, report.json, plates.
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
import cearoi_hydro_v2 as HY                 # v4 (D37): L8's year basis
import cearoi_native_geom_v1 as G
import cearoi_s12_sheet_geom_v1 as SGEO     # v3: the sheet geometry adapter (the ten sheets' NativeTransform; Polnaria's azeq frame)

import os
PROJECT = Path(os.environ.get("CEAROI_PROJECT", str(Path(__file__).resolve().parents[3])))   # v4: overridable
YEAR_S = HY.YEAR_ED * 86400.0                # v4 (D37): seconds per Cearoi year (620 Ed), the basis of L8 runoff_mm_yr
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
D8Y = np.array([-1, -1, 0, 1, 1, 1, 0, -1]); D8X = np.array([0, 1, 1, 1, 0, -1, -1, -1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--heights", required=True)
    ap.add_argument("--origin", nargs=2, type=int, default=[0, 0])
    ap.add_argument("--partition", required=True)
    ap.add_argument("--lem", default=None)
    ap.add_argument("--field", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--a0-km2", type=float, default=10.0)
    ap.add_argument("--sinks", default=None, help="v2: integrity sanctioned sinks (bool npy)")
    ap.add_argument("--basins", default=None, help="v2: integrity basin classes (uint8 npy: 1 Riftlands, 2 endorheic, 3 unresolved)")
    ap.add_argument("--profiles", type=int, default=6, help="v2: long profiles of the N largest rivers")
    ap.add_argument("--native-source", action="store_true")
    ap.add_argument("--no-plates", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    t0 = time.perf_counter()
    z = np.load(a.heights).astype(np.float64)
    H, W = z.shape
    y0w, x0w = a.origin
    sw = (slice(y0w, y0w + H), slice(x0w, x0w + W))
    P = np.load(RF / a.partition / f"{a.slug}_partition.npz")
    cls, lake_id = P["cls"][sw], P["lake_id"][sw]
    Hf, Wf = P["cls"].shape
    native=None
    if a.native_source:
        if not a.field:raise ValueError("Native routing QA needs the verified source field")
        import l3_source_support_v15 as NATIVE
        with np.load(Path(a.field)/f"{a.slug}_uplift_field.npz") as field:
            native=NATIVE.native_downstream_field(field,sw,z)
        cls,lake_id=native["cls"],native["lake"]
    sea = np.isin(cls, (0, 1))
    lake = (cls == 2) | (lake_id > 0)
    land = ~sea & ~lake
    nt = SGEO.sheet_geom(a.slug, Hf, Wf)     # v3: the adapter (the ten sheets: v2's NativeTransform arithmetic; Polnaria: azeq)
    geom = nt.geom_grid(np.arange(y0w, y0w + H, dtype=np.float64), np.arange(x0w, x0w + W, dtype=np.float64))
    gyy = np.hypot(np.asarray(geom["gyy"], np.float64), np.asarray(geom["gxy"], np.float64))
    gxx = np.hypot(np.asarray(geom["gyx"], np.float64), np.asarray(geom["gxx"], np.float64))
    area = np.asarray(geom["area_km2"], np.float64)
    # 1 outlets and sanctioned sinks
    l8 = np.load(RF / f"l8_routing_20260924_v16_p2d_{a.slug}/{a.slug}_l8.npz", mmap_mode="r")
    rcvF = np.asarray(l8["rcv"])
    ys_, xs_ = np.mgrid[y0w:y0w + H, x0w:x0w + W]
    rc_w = rcvF[(ys_ * Wf + xs_).ravel()].reshape(H, W)
    del ys_, xs_
    term = np.asarray(l8["terminal_lake"][sw]).astype(bool)
    sinks = (rc_w == -2) & land                    # L8 terminal sinks: endorheic terminal lakes and the Riftlands aquifer terminals (R80)
    dk_w = np.asarray(l8['dest_kind'][sw])         # 1 sea, 2 endorheic, 3 Riftlands aquifer
    outlets = sea.copy(); outlets[0, :] = outlets[-1, :] = outlets[:, 0] = outlets[:, -1] = True
    outlets |= term | sinks
    isinks = np.load(a.sinks) if a.sinks else None
    if isinks is not None:
        outlets |= isinks
    basins = np.load(a.basins) if a.basins else None
    # 2 conditioning
    zc = np.asarray(E5.fill_epsilon(z, np.ascontiguousarray(outlets), 1e-4, np.ones(8, np.float64), False)).reshape(H, W)
    cond = zc - z
    filled = (cond > 0.5) & land
    lab_f, n_f = ndimage.label(filled, np.ones((3, 3), bool))
    deps = []
    if n_f:
        vol = ndimage.sum(cond * area * 1e6, lab_f, np.arange(1, n_f + 1))
        ar = ndimage.sum(area, lab_f, np.arange(1, n_f + 1))
        mx = ndimage.maximum(cond, lab_f, np.arange(1, n_f + 1))
        com = ndimage.center_of_mass(filled, lab_f, np.arange(1, n_f + 1))
        order = np.argsort(-np.asarray(vol))
        for j in order[:30]:
            deps.append(dict(y=int(com[j][0]) + y0w, x=int(com[j][1]) + x0w, area_km2=round(float(ar[j]), 1),
                             max_depth_m=round(float(mx[j]), 1), volume_km3=round(float(vol[j]) / 1e9, 3)))
    by_kind = None
    if basins is not None:
        san_ = filled & np.isin(basins, (1, 2)); unr_ = filled & (basins == 3); oth_ = filled & ~san_ & ~unr_
        by_kind = dict(sanctioned_km2=round(float(area[san_].sum())), unresolved_km2=round(float(area[unr_].sum())),
                       other_km2=round(float(area[oth_].sum())), other_share_of_land=round(float(area[oth_].sum()) / max(float(area[land].sum()), 1e-9), 6),
                       other_depth_max_m=round(float(cond[oth_].max()), 1) if oth_.any() else 0.0)
    # 3 routing
    gyy32 = np.ascontiguousarray(geom["gyy"], np.float32).ravel(); gxy32 = np.ascontiguousarray(geom["gxy"], np.float32).ravel()
    gyx32 = np.ascontiguousarray(geom["gyx"], np.float32).ravel(); gxx32 = np.ascontiguousarray(geom["gxx"], np.float32).ravel()
    recv, dist = E5.steepest_receivers(zc.ravel(), outlets.ravel(), gyy32, gxy32, gyx32, gxx32, H, W, False)
    recv = np.asarray(recv); dist = np.asarray(dist)
    order_ = np.argsort(zc.ravel(), kind="stable").astype(np.int32)
    acc = np.zeros(H * W); E5.accumulate_area(order_, recv, np.ascontiguousarray(area.ravel()), acc)
    ro = np.nan_to_num(np.asarray(l8["runoff_mm_yr"][sw], np.float64), nan=0.0)
    qw = np.zeros(H * W); E5.accumulate_area(order_, recv, np.ascontiguousarray((ro * area * 1e3 / YEAR_S).ravel()), qw)   # m3/s (v4: L8's year basis; v3 divided by 3.15576e7 s)
    acc = acc.reshape(H, W); qw = qw.reshape(H, W)
    # 4 network
    pot = (acc >= a.a0_km2) & land
    river = pot & (qw >= 5.0)
    large = pot & (qw >= 500.0)
    # 5 agreement: raw height of the channel cell vs the cells 2 px across its flow direction
    rr = recv.reshape(H, W)
    yy, xx = np.nonzero(pot)
    tgt = rr[yy, xx]
    ok = tgt >= 0
    ty, tx = np.divmod(np.where(ok, tgt, 0), W)
    fy = (ty - yy).astype(np.float64); fx = (tx - xx).astype(np.float64)
    nrm = np.maximum(np.hypot(fy, fx), 1e-9)
    py, px = -fx / nrm, fy / nrm
    y1 = np.clip(np.rint(yy + 2 * py).astype(int), 0, H - 1); x1 = np.clip(np.rint(xx + 2 * px).astype(int), 0, W - 1)
    y2 = np.clip(np.rint(yy - 2 * py).astype(int), 0, H - 1); x2 = np.clip(np.rint(xx - 2 * px).astype(int), 0, W - 1)
    side = 0.5 * (z[y1, x1] + z[y2, x2])
    invalley = (z[yy, xx] <= side + 0.5)
    ridge_like = (z[yy, xx] > np.maximum(z[y1, x1], z[y2, x2]) + 0.5)
    onfill = filled[yy, xx]
    seglen = dist.reshape(H, W)[yy, xx] / 1000.0      # km to the receiver
    agree = {}
    for nm, m_ in (("potential", pot), ("river", river), ("large_river", large)):
        sel = m_[yy, xx] & ok
        L_ = float(seglen[sel].sum())
        agree[nm] = dict(length_km=round(L_), in_valley_share=round(float(seglen[sel & invalley].sum() / max(L_, 1e-9)), 4),
                         ridge_like_share=round(float(seglen[sel & ridge_like].sum() / max(L_, 1e-9)), 4),
                         on_filled_share=round(float(seglen[sel & onfill].sum() / max(L_, 1e-9)), 4))
    # 6 density by family, orders, reaches
    fam = None
    if a.field:
        fam = np.load(Path(a.field) / f"{a.slug}_uplift_field.npz")["family"][sw]
    dry_area = float(area[land].sum())
    dens = dict(overall_km_per_km2=round(float(seglen[pot[yy, xx] & ok].sum()) / max(dry_area, 1e-9), 4), a0_km2=a.a0_km2)
    if fam is not None:
        fams = {}
        for f_ in np.unique(fam[land]):
            mm = land & (fam == f_)
            if mm.sum() < 20000:
                continue
            ch = pot & mm
            sel = ch[yy, xx] & ok
            fams[int(f_)] = round(float(seglen[sel].sum()) / max(float(area[mm].sum()), 1e-9), 4)
        dens["by_family_km_per_km2"] = fams
    # Strahler order on the potential network (upstream to downstream)
    zs_order = np.argsort(-zc.ravel(), kind="stable")
    potf = pot.ravel(); strah = np.zeros(H * W, np.int16); cnt_max = np.zeros(H * W, np.int16)
    rec_f = recv
    for c in zs_order[potf[zs_order]]:
        if strah[c] == 0:
            strah[c] = 1
        t = rec_f[c]
        if t >= 0 and potf[t]:
            if strah[c] > strah[t]:
                strah[t] = strah[c]; cnt_max[t] = 1
            elif strah[c] == strah[t]:
                cnt_max[t] += 1
                if cnt_max[t] >= 2:
                    strah[t] = strah[c] + 1; cnt_max[t] = 0
    strah = strah.reshape(H, W)
    by_order = {}
    for o_ in range(1, int(strah.max()) + 1):
        sel = (strah[yy, xx] == o_) & ok
        by_order[o_] = dict(length_km=round(float(seglen[sel].sum())), cells=int(sel.sum()))
    # 7 grid alignment: chords of 6 cells along the flow path, physical coordinates
    ang_list = []
    rflat = recv
    samp = np.nonzero(pot.ravel())[0]
    rng = np.random.default_rng(7)
    if samp.size > 200000:
        samp = rng.choice(samp, 200000, replace=False)
    for c in samp:
        t = c; k = 0
        while k < 6 and rflat[t] >= 0:
            t = rflat[t]; k += 1
        if k < 6:
            continue
        ya_, xa_ = divmod(int(c), W); yb_, xb_ = divmod(int(t), W)
        dyk = (yb_ - ya_) * gyy[ya_, xa_]; dxk = (xb_ - xa_) * gxx[ya_, xa_]
        ang_list.append(np.degrees(np.arctan2(-dyk, dxk)) % 180.0)
    ang = np.asarray(ang_list)
    hist = np.histogram(ang, bins=36, range=(0, 180))[0] if ang.size else np.zeros(36)
    diag = float(np.degrees(np.arctan2(float(np.median(gyy)), float(np.median(gxx)))))
    axes_deg = [0.0, 90.0, diag, 180.0 - diag]
    near = np.zeros(ang.size, bool)
    for ad in axes_deg:
        dd_ = np.abs(((ang - ad) + 90.0) % 180.0 - 90.0)
        near |= dd_ <= 2.5
    expected = len(axes_deg) * 5.0 / 180.0
    align = dict(chords=int(ang.size), raster_axis_share=round(float(near.mean()) if ang.size else 0.0, 4),
                 uniform_expectation=round(expected, 4), index=round(float(near.mean()) / expected, 3) if ang.size else None,
                 native_diagonal_deg=round(diag, 1), hist_5deg=[int(v) for v in hist])
    # 8 seams: gradient jumps on Stage D tile edges and on domain / plain boundaries
    gy_, gx_ = np.gradient(z)
    gmag = np.hypot(gy_ / (gyy * 1000.0), gx_ / (gxx * 1000.0))
    lap = np.abs(ndimage.laplace(z))
    seams = {}
    if a.lem:
        rep_l = json.loads((Path(a.lem) / "report.json").read_text(encoding="utf-8"))
        edge = np.zeros((H, W), bool)
        for t_ in rep_l.get("tile_ledger", []):
            y0t, y1t, x0t, x1t = (int(v) for v in t_["bbox"])
            y0t -= y0w; y1t -= y0w; x0t -= x0w; x1t -= x0w
            for yy_e in (y0t, y1t - 1):
                if 0 <= yy_e < H:
                    edge[yy_e, max(0, x0t):max(0, min(W, x1t))] = True
            for xx_e in (x0t, x1t - 1):
                if 0 <= xx_e < W:
                    edge[max(0, y0t):max(0, min(H, y1t)), xx_e] = True
        dom = np.load(Path(a.lem) / f"{a.slug}_lem_domain.npy")
        if dom.shape != (H, W):
            dom = dom[sw] if dom.shape == (Hf, Wf) else np.zeros((H, W), bool)
        bnd = dom & ndimage.binary_dilation(~dom & land, np.ones((3, 3), bool)) & land
        inner = dom & ~ndimage.binary_dilation(~dom, np.ones((3, 3), bool), 3) & land
        edge &= land
        seams = dict(tile_edge_laplacian_p95=round(float(np.percentile(lap[edge], 95)), 2) if edge.any() else None,
                     domain_boundary_laplacian_p95=round(float(np.percentile(lap[bnd], 95)), 2) if bnd.any() else None,
                     domain_interior_laplacian_p95=round(float(np.percentile(lap[inner], 95)), 2) if inner.any() else None,
                     land_laplacian_p95=round(float(np.percentile(lap[land], 95)), 2))
    # v2: LONG PROFILES of the largest rivers (mouth -> headwater along the largest-area tributary)
    profiles = []
    rflat_ = recv; accf_ = acc.ravel(); qf_ = qw.ravel()
    mouths = np.nonzero(pot.ravel() & (rflat_ < 0) | (pot.ravel() & (rflat_ >= 0) & ~land.ravel()[np.maximum(rflat_, 0)]))[0]
    mouths = mouths[np.argsort(-qf_[mouths])]
    donors = [[] for _ in range(0)]
    if mouths.size:
        # donor lists for the channel cells only (upstream tracing)
        potf_ = pot.ravel()
        chan_ = np.nonzero(potf_)[0]
        rcv_c = rflat_[chan_]
        okc = rcv_c >= 0
        order_d = np.argsort(rcv_c[okc], kind='stable')
        src_sorted = chan_[okc][order_d]; dst_sorted = rcv_c[okc][order_d]
        taken = np.zeros(H * W, bool)
        for m0 in mouths:
            if len(profiles) >= a.profiles:
                break
            if taken[m0]:
                continue
            path_ = [int(m0)]; c_ = int(m0)
            while True:
                lo_ = np.searchsorted(dst_sorted, c_, 'left'); hi_ = np.searchsorted(dst_sorted, c_, 'right')
                if hi_ <= lo_:
                    break
                cand = src_sorted[lo_:hi_]
                c_ = int(cand[np.argmax(accf_[cand])]); path_.append(c_)
                if len(path_) > 20000:
                    break
            if len(path_) < 20:
                continue
            pa = np.asarray(path_[::-1])
            taken[pa] = True
            py_, px_ = np.divmod(pa, W)
            dkm = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(py_) * gyy[py_[1:], px_[1:]], np.diff(px_) * gxx[py_[1:], px_[1:]]))])
            zr_ = z[py_, px_]; zc_ = zc[py_, px_]
            up_ = np.maximum.accumulate(zr_[::-1])[::-1]
            rise = float(np.max(np.maximum(0.0, zr_[1:] - zr_[:-1]))) if zr_.size > 1 else 0.0
            profiles.append(dict(mouth=[int(py_[-1]) + y0w, int(px_[-1]) + x0w], head=[int(py_[0]) + y0w, int(px_[0]) + x0w],
                                 length_km=round(float(dkm[-1]), 1), q_mouth_m3s=round(float(qf_[pa[-1]]), 1), acc_mouth_km2=round(float(accf_[pa[-1]])),
                                 head_m=round(float(zr_[0]), 1), mouth_m=round(float(zr_[-1]), 1),
                                 conditioned_km=round(float(dkm[-1] * np.mean(zc_ - zr_ > 0.5)), 1), max_raw_rise_m=round(rise, 1),
                                 lake_km=round(float(dkm[-1] * np.mean(lake[py_, px_])), 1)))
            profiles[-1]['_arr'] = (dkm, zr_, zc_, lake[py_, px_], (sinks | (isinks if isinks is not None else sinks))[py_, px_])
    rep = dict(producer=Path(__file__).name, slug=a.slug, date=str(date.today()), heights=a.heights, origin=[y0w, x0w],
               partition=a.partition, forcing=f"l8_routing_20260924_v16_p2d_{a.slug} (pass 2, provisional)",
               year_basis=dict(seconds_per_year=YEAR_S, source="cearoi_hydro_v2.YEAR_ED x 86400 (L8 runoff_mm_yr is per 620-Ed year)",
                               v3_seconds=3.15576e7, v3_over_v4_factor=round(YEAR_S / 3.15576e7, 6)),   # v4 (D37)
               cell_km=dict(ns_p50=round(float(np.median(gyy)), 3), ew_p50=round(float(np.median(gxx)), 3),
                            ew_min=round(float(gxx.min()), 3), ew_max=round(float(gxx.max()), 3)),
               outlets=dict(sea_px=int(sea.sum()), terminal_lake_px=int(term.sum()), sanctioned_sink_px=int(sinks.sum()),
                            endorheic_basin_km2=round(float(area[land & (dk_w == 2)].sum())), riftlands_basin_km2=round(float(area[land & (dk_w == 3)].sum()))),
               conditioning=dict(filled_px=int(filled.sum()), filled_km2=round(float(area[filled].sum())), by_kind=by_kind,
                                 filled_share_of_land=round(float(area[filled].sum()) / max(dry_area, 1e-9), 5),
                                 depth_p50_p95_max=[round(float(np.percentile(cond[filled], q_)), 2) for q_ in (50, 95)] + [round(float(cond[filled].max()), 1)] if filled.any() else None,
                                 depressions=n_f, worst=deps),
               agreement=agree, density=dens, strahler=by_order, grid_alignment=align, seams=seams,
               long_profiles=[{k_: v_ for k_, v_ in pr.items() if k_ != '_arr'} for pr in profiles],
               seconds=round(time.perf_counter() - t0, 1))
    if native is not None:
        rep["native_source"]=native["summary"]
        rep["native_flowing_water_nodes"]=int((native["wet"]&~sea&~lake).sum())
        rep["native_readback"]=NATIVE.check_native_downstream(native,z,z)
        rep["scope"]="Conditioned-network diagnostic with raw-rise screens; L8 runoff provisional; not final prescribed-network or P3 hydraulics certification"
    out.mkdir(parents=True)
    np.save(out / f"{a.slug}_conditioned.npy", zc.astype(np.float32))
    np.save(out / f"{a.slug}_conditioning.npy", cond.astype(np.float32))
    np.savez_compressed(out / f"{a.slug}_network.npz", acc_km2=acc.astype(np.float32), q_m3s=qw.astype(np.float32), strahler=strah)
    (out / "routing_qa.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    if a.no_plates:
        print(json.dumps({k:rep[k] for k in ("outlets","conditioning","seconds")}))
        return
    # plate: hillshade + routed network (potential grey, rivers blue, large rivers dark blue) + fill depth (red)
    f = max(1, int(np.ceil(max(H, W) / 1400)))
    zz_ = z[::f, ::f]
    gy2, gx2 = np.gradient(zz_, float(np.median(gyy)) * 1000 * f, float(np.median(gxx)) * 1000 * f)
    s_ = np.clip((np.sin(np.radians(45)) + np.cos(np.radians(45)) * (gx2 * np.cos(np.radians(315)) - gy2 * np.sin(np.radians(315)))) / np.sqrt(1 + gx2 ** 2 + gy2 ** 2), 0, 1)
    rgb = (np.stack([s_] * 3, -1) * 230).astype(np.uint8)
    rgb[sea[::f, ::f] | lake[::f, ::f]] = (150, 180, 215)
    pot_d = ndimage.maximum_filter(pot.astype(np.uint8), size=f)[::f, ::f].astype(bool)
    riv_d = ndimage.maximum_filter(river.astype(np.uint8), size=f)[::f, ::f].astype(bool)
    lar_d = ndimage.maximum_filter(large.astype(np.uint8), size=f)[::f, ::f].astype(bool)
    fil_d = ndimage.maximum_filter(filled.astype(np.uint8), size=f)[::f, ::f].astype(bool)
    rgb[pot_d] = (175, 175, 190); rgb[riv_d] = (60, 110, 200); rgb[lar_d] = (10, 40, 140)
    rgb[fil_d & ~riv_d] = (220, 80, 60)
    im = Image.fromarray(rgb); d = ImageDraw.Draw(im)
    d.text((6, 6), f"routing QA {a.slug}: grey = potential lines (>= {a.a0_km2:g} km2), blue = rivers (Q >= 5), dark = Q >= 500; red = conditioned (filled) ground", fill=(255, 255, 0))
    im.save(out / f"{a.slug}_routing_qa.png")
    if profiles:
        pw, ph = 640, 230
        cv_ = Image.new('RGB', (2 * pw + 30, ((len(profiles) + 1) // 2) * (ph + 10) + 40), (250, 250, 248)); dd_ = ImageDraw.Draw(cv_)
        dd_.text((8, 8), f'long profiles {a.slug}: black = raw terrain, red = routing-conditioned surface, blue = lake surface, green = sanctioned sink', fill=(10, 10, 10))
        for i_, pr in enumerate(profiles):
            dkm, zr_, zc_, lk_, sk_ = pr['_arr']
            ox_, oy_ = 10 + (i_ % 2) * (pw + 10), 34 + (i_ // 2) * (ph + 10)
            dd_.rectangle([ox_, oy_, ox_ + pw, oy_ + ph], outline=(120, 120, 120), fill=(255, 255, 255))
            zmax = max(float(np.max(zc_)), 10.0); zmin = min(float(np.min(zr_)), 0.0)
            X = ox_ + 30 + (dkm / max(float(dkm[-1]), 1e-6)) * (pw - 40); Y = lambda v: oy_ + ph - 20 - (v - zmin) / (zmax - zmin) * (ph - 40)
            for arr_, col_ in ((zc_, (210, 50, 40)), (zr_, (20, 20, 20))):
                pts = list(zip(X.tolist(), [Y(v) for v in arr_]))
                dd_.line(pts, fill=col_, width=1)
            for j_ in np.nonzero(lk_)[0][::3]:
                dd_.point((float(X[j_]), Y(float(zr_[j_]))), fill=(40, 90, 220))
            for j_ in np.nonzero(sk_)[0]:
                dd_.ellipse([float(X[j_]) - 3, Y(float(zr_[j_])) - 3, float(X[j_]) + 3, Y(float(zr_[j_])) + 3], outline=(0, 150, 0))
            dd_.text((ox_ + 6, oy_ + 4), f"#{i_ + 1} mouth y{pr['mouth'][0]} x{pr['mouth'][1]}: {pr['length_km']:.0f} km, Q {pr['q_mouth_m3s']:.0f} m3/s, head {pr['head_m']:.0f} m; conditioned {pr['conditioned_km']:.0f} km; max raw rise {pr['max_raw_rise_m']:.0f} m", fill=(10, 10, 10))
        cv_.save(out / f'{a.slug}_long_profiles.png')
    print(json.dumps({k_: rep[k_] for k_ in ("cell_km", "conditioning", "agreement", "density", "grid_alignment", "seams", "seconds")}, default=str)[:3000])


if __name__ == "__main__":
    main()
