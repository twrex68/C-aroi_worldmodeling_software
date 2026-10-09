#!/usr/bin/env python3
"""c1_world_stitch_v2.py -- the 65-km PHYSICS GRID of the Stage I base stitch (481 x 1024, the world frame), the physics
mask v2 (merged), the off-grid caps, the world-art check, the sea-pocket passage list, the native overlap gate and the
CANON RELIEF SET (R114-9) (Agent N, 2026-10-01; PROPOSED for installation in v3_new_world/modeling/scripts/).

    python c1_world_stitch_v2.py --manifest <world_stitch_manifest dir> --out ../intermediates/rf1/world_stitch_<tag>_v2

METHOD (the Agent N prototype s01 / s04 / s02 / s11, made a producer): FORWARD area binning -- every native cell centre of
every source (frozen by the manifest; hashes verified) mapped to lat / lon by cearoi_s12_sheet_geom_v3 (v2's arithmetic)
with its true spherical cell area, accumulated into the world cell containing it. Per source fractions are normalised by
the native area the source binned into the cell where its frame covers the whole cell (else by the cell's own area); the
Farhold 'foreign' cells cast no vote. Land layers: elev_mean (area-weighted, lake surfaces included, R44), elev_dry_mean,
zmax / zmin (summit / floor), f_dry / f_lake / f_sea (area-preserving, ADQ-29 c), land_any (the geometry mask, R45-6 a,
R114-8), land_major (comparison), owner. Rows poleward of +-84.375 do not exist: the south cap (Polnaria, R6-2) and the
north tip (Kal Torith, R114-5) go to caps.json, counted in the land total.

R114 choices built in: the polar rules are VERIFIED, never applied (R114-1); Polnaria's drawing wins (R114-4: the R6-3
cells are reported, kept sea); Kal Torith's tip an off-grid record (R114-5); land-only, the ocean is the bathymetry
stage's (R114-7); ANY + fractions + the pocket passage list, Titha's honest mean + the exact summit layer + a feature
record, the overlap rule a guard only (R114-8).

GATES (report.json; any red = refused, nothing written): coverage holes 0; land drawn by two sources 0 at 65 km (at
native resolution: c1_stitch_rechecks_v2);
f_land <= 1 + 0.02; Titha's summit layer 6,500.0; the Sil floors (-3,630 / -2,498.5 / -2,260 / -2,180, within 3 m);
the land total within 0.05 % of the native sum (and reported against R108-2's 155.292 M sq mi); the "any water"
sea is ONE connected component.
"""
from __future__ import annotations

import argparse
import json
import time
from datetime import date
from pathlib import Path

import numba
import numpy as np
from scipy import ndimage

import cearoi_world_stitch_lib_v1 as L

M = L.M
GRID = "physics65"
KM2_TO_MI2 = 0.3861021585
FT = 0.3048
SIL_FLOORS = (-3630.0, -2500.0, -2260.0, -2180.0)   # R40-2 canon (Noxa's 3 m pit fill tolerated: 3 m)
CANON_V3 = dict(mean_ft=1849, median_ft=1054, below_500ft_pct=33.2, above_10000ft_pct=1.21, highest_ft=27641,
                mountain_belts_Msqmi=13.66, dissected_upland_Msqmi=24.88, passes_Msqmi=0.31, enclosed_valleys_Msqmi=0.25,
                lakes_Msqmi=2.62, source="canon_final/02_geology_and_tectonics_REFRESHER.md (v3 build)")
R108_2 = dict(land_Msqmi=155.292, lakes_Msqmi=3.42, share_pct=28.964)


@numba.njit(cache=True)
def accum(iy, ix, area, z, cls, land, skip, W, H, A_tot, A_sea, A_lake, A_dry, SZ, SZd, ZMAX, ZMIN, cap):
    for i in range(iy.size):
        if skip[i]:
            continue
        y = iy[i]
        a = area[i]
        if y < 0 or y >= H:
            k = 0 if y < 0 else 1
            if land[i]:
                cap[k, 0] += a
                cap[k, 1] += a * z[i]
                if z[i] > cap[k, 2]:
                    cap[k, 2] = z[i]
                if cls[i] == 2 or cls[i] == 3:
                    cap[k, 4] += a
            else:
                cap[k, 3] += a
            continue
        j = y * W + ix[i]
        A_tot[j] += a
        if not land[i]:
            A_sea[j] += a
            continue
        zz = z[i]
        c = cls[i]
        if c == 2 or c == 3:
            A_lake[j] += a
        else:
            A_dry[j] += a
            SZd[j] += a * zz
            if zz > ZMAX[j]:
                ZMAX[j] = zz
            if zz < ZMIN[j]:
                ZMIN[j] = zz
        SZ[j] += a * zz


def bin_source(src, H, W, edges, relief):
    N = H * W
    acc = dict(A_tot=np.zeros(N), A_sea=np.zeros(N), A_lake=np.zeros(N), A_dry=np.zeros(N), SZ=np.zeros(N), SZd=np.zeros(N))
    ZMAX = np.full(N, -1e9)
    ZMIN = np.full(N, 1e9)
    cap = np.zeros((2, 5))
    cap[:, 2] = -1e9
    Hn, Wn = src.geo.frame_shape
    xs = np.arange(Wn, dtype=np.float64)
    vote = src.vote()
    hist_all = np.zeros(edges.size - 1)
    hist_dry = np.zeros(edges.size - 1)
    cls_area = np.zeros(256)
    top = (-1e9, None)
    for y0 in range(0, Hn, 256):
        y1 = min(Hn, y0 + 256)
        Y, X = np.meshgrid(np.arange(y0, y1, dtype=np.float64), xs, indexing="ij")
        lat, lon, area = src.geo.forward_cells(Y.ravel(), X.ravel())
        iy = np.floor((L.LAT_MAX - lat) / L.GRIDS[GRID]["dlat"]).astype(np.int64)
        ix = (np.floor(lon / L.GRIDS[GRID]["dlon"]).astype(np.int64)) % W
        lnd = src.land[y0:y1].ravel()
        cl = src.cls[y0:y1].ravel()
        zz = np.ascontiguousarray(np.asarray(src.z[y0:y1], np.float32).ravel())
        skip = (~vote[y0:y1].ravel()) if vote is not None else np.zeros(lnd.size, bool)
        accum(iy, ix, np.ascontiguousarray(area), zz, np.ascontiguousarray(cl), np.ascontiguousarray(lnd),
              np.ascontiguousarray(skip), W, H, acc["A_tot"], acc["A_sea"], acc["A_lake"], acc["A_dry"], acc["SZ"],
              acc["SZd"], ZMAX, ZMIN, cap)
        if relief:
            m = lnd & ~skip
            if m.any():
                hist_all += np.histogram(zz[m], edges, weights=area[m])[0]
                d = m & ~np.isin(cl, (2, 3))
                hist_dry += np.histogram(zz[d], edges, weights=area[d])[0]
                cls_area += np.bincount(cl[m], weights=area[m], minlength=256)
                k = int(np.argmax(np.where(d, zz, -1e9)))
                if d[k] and zz[k] > top[0]:
                    top = (float(zz[k]), [float(lat[k]), float(lon[k])])
    sh = (H, W)
    out = {k: v.reshape(sh) for k, v in acc.items()}
    out["ZMAX"] = ZMAX.reshape(sh)
    out["ZMIN"] = ZMIN.reshape(sh)
    return out, cap, hist_all, hist_dry, cls_area, top


def hyps(h, edges):
    mid = 0.5 * (edges[1:] + edges[:-1])
    c = np.cumsum(h)
    tot = c[-1]
    q = lambda f: float(mid[np.searchsorted(c, f * tot)])
    share = lambda lo, hi: float(h[(mid >= lo) & (mid < hi)].sum() / tot)
    return dict(km2=float(tot), Msqmi=float(tot * KM2_TO_MI2 / 1e6), mean_m=float((h * mid).sum() / tot),
                mean_ft=float((h * mid).sum() / tot / FT), median_m=q(0.5), median_ft=q(0.5) / FT,
                p90_m=q(0.9), p99_m=q(0.99), below_0_pct=100 * share(-1e9, 0.0),
                below_500ft_pct=100 * share(-1e9, 500 * FT), above_10000ft_pct=100 * share(10000 * FT, 1e9),
                bands_pct={"<0": 100 * share(-1e9, 0), "0-500 m": 100 * share(0, 500), "500-1500 m": 100 * share(500, 1500),
                           "1500-3000 m": 100 * share(1500, 3000), ">3000 m": 100 * share(3000, 1e9)})


def sea_components(seamask):
    st4 = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)
    pad = np.concatenate([seamask, seamask[:, :1]], 1)
    lab, n = ndimage.label(pad, st4)
    parent = list(range(n + 1))

    def f(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for u, v in zip(lab[:, 0], lab[:, -1]):
        if u and v:
            parent[f(u)] = f(v)
    lut = np.array([f(x) for x in range(n + 1)])
    return lut[lab[:, :-1]]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-verify-sources", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED (S7-06 guard): {out} exists")
    t0 = time.time()
    mdir = Path(a.manifest)
    man = json.loads((mdir / "stitch_input_manifest.json").read_text(encoding="utf-8"))
    srcs = L.load_sources(man, verify=not a.no_verify_sources)
    H, W = L.GRIDS[GRID]["H"], L.GRIDS[GRID]["W"]
    lat, lon = M.world_latlon((H, W))
    CELL = np.repeat(L.row_area_km2(GRID, np.arange(H))[:, None], W, 1)
    LA = np.repeat(lat[:, None], W, 1)
    LO = np.repeat(lon[None, :], H, 0)
    n = len(srcs)
    edges = np.arange(-4000.0, 8601.0, 1.0)
    Aland = np.zeros((n, H, W)); Adry = np.zeros((n, H, W)); Alake = np.zeros((n, H, W)); Atot = np.zeros((n, H, W))
    SZ = np.zeros((H, W)); SZd = np.zeros((H, W))
    ZMX = np.full((H, W), -1e9); ZMN = np.full((H, W), 1e9)
    caps = {}
    h_all = np.zeros(edges.size - 1); h_dry = np.zeros(edges.size - 1)
    cls_area = np.zeros(256)
    per = {}
    tops = []
    for i, s in enumerate(srcs):
        o, cap, ha, hd, ca, top = bin_source(s, H, W, edges, relief=True)
        Adry[i], Alake[i], Atot[i] = o["A_dry"], o["A_lake"], o["A_tot"]
        Aland[i] = Adry[i] + Alake[i]
        SZ += o["SZ"]; SZd += o["SZd"]
        ZMX = np.maximum(ZMX, o["ZMAX"]); ZMN = np.minimum(ZMN, o["ZMIN"])
        caps[s.slug] = dict(north=dict(land_km2=float(cap[0, 0]), lake_km2=float(cap[0, 4]), sea_km2=float(cap[0, 3]),
                                       mean_m=float(cap[0, 1] / cap[0, 0]) if cap[0, 0] else None,
                                       max_m=float(cap[0, 2]) if cap[0, 0] else None),
                            south=dict(land_km2=float(cap[1, 0]), lake_km2=float(cap[1, 4]), sea_km2=float(cap[1, 3]),
                                       mean_m=float(cap[1, 1] / cap[1, 0]) if cap[1, 0] else None,
                                       max_m=float(cap[1, 2]) if cap[1, 0] else None))
        h_all += ha; h_dry += hd; cls_area += ca
        tops.append((top[0], s.slug, top[1]))
        mid = 0.5 * (edges[1:] + edges[:-1])
        per[s.slug] = dict(land_km2=float(ha.sum()), land_Msqmi=float(ha.sum() * KM2_TO_MI2 / 1e6),
                           lake_km2=float(ha.sum() - hd.sum()), mean_m=float((ha * mid).sum() / max(ha.sum(), 1e-9)),
                           ongrid_km2=float(Aland[i].sum()), offgrid_km2=float(cap[0, 0] + cap[1, 0]))
        print(f"{s.slug:16s} land {per[s.slug]['land_Msqmi']:8.4f} M sq mi  caps N {cap[0, 0]:.0f} S {cap[1, 0]:.0f} km2  "
              f"{time.time() - t0:.0f} s", flush=True)
    # ---- fractions (normalised per source by the binned native area where the frame covers the whole cell)
    CLA, CLO = np.meshgrid(L.LAT_MAX - np.arange(H + 1) * L.GRIDS[GRID]["dlat"], np.arange(W + 1) * L.GRIDS[GRID]["dlon"], indexing="ij")
    full = np.zeros((n, H, W), bool)
    for i, s in enumerate(srcs):
        yy, xx = s.geo.inverse(CLA.ravel(), CLO.ravel())
        ins = s.geo.inside(yy, xx, 0.5).reshape(H + 1, W + 1)
        full[i] = ins[:-1, :-1] & ins[1:, :-1] & ins[:-1, 1:] & ins[1:, 1:]
    den = np.where(full, Atot, CELL[None])
    with np.errstate(invalid="ignore", divide="ignore"):
        f_dry = np.where(den > 0, Adry / den, 0.0).sum(0)
        f_lake = np.where(den > 0, Alake / den, 0.0).sum(0)
    f_land_raw = f_dry + f_lake
    over = f_land_raw > 1.0
    sc = np.where(over, 1.0 / np.where(over, f_land_raw, 1.0), 1.0)
    f_dry, f_lake = f_dry * sc, f_lake * sc
    f_land = f_dry + f_lake
    f_sea = np.clip(1.0 - f_land, 0.0, 1.0)
    A_land = Aland.sum(0)
    land_any = A_land > 0
    land_major = f_land >= 0.5
    owner = np.where(land_any, np.argmax(Aland, 0), L.OWNER_NONE).astype(np.uint8)
    owner = np.where(land_any, np.array([s.code for s in srcs], np.uint8)[np.argmax(Aland, 0)], owner).astype(np.uint8)
    with np.errstate(invalid="ignore", divide="ignore"):
        elev_mean = np.where(land_any, SZ / A_land, np.nan)
        A_dry = Adry.sum(0)
        elev_dry_mean = np.where(A_dry > 0, SZd / A_dry, np.nan)
    zmax = np.where(ZMX > -1e8, ZMX, np.nan)
    zmin = np.where(ZMN < 1e8, ZMN, np.nan)
    n_land_src = (Aland > 0).sum(0)
    # ---- world-art check (R5-4; R6-3 reported, kept sea by R114-4)
    world = np.load(man["world_art"]["path"]).astype(bool)
    wonly = world & ~land_any
    lab, nl = ndimage.label(wonly, np.ones((3, 3), bool))
    comps = []
    pi = next(i for i, s in enumerate(srcs) if s.slug == "polnaria")
    for k in range(1, nl + 1):
        mm = lab == k
        near = (ndimage.binary_dilation(mm, np.ones((3, 3), bool)) & land_any).any()
        comps.append(dict(cells=int(mm.sum()), km2=float(CELL[mm].sum()), lat=round(float(LA[mm].mean()), 2),
                          lon=round(float(LO[mm].mean()), 2), kind="fringe" if near else "standalone",
                          polnaria_frame_r63=bool((Atot[pi][mm] > 0).all() and LA[mm].mean() < -50)))
    comps.sort(key=lambda r: -r["cells"])
    r63 = world & ~land_any & (Atot[pi] > 0) & (LA < -50)
    # ---- connectivity: pockets under ANY / majority; the 'any water' sea
    any_water = sea_components(f_sea > 1e-9)
    n_any_water = int(np.unique(any_water[any_water > 0]).size)
    pockets = {}
    for name, lm in (("any", land_any), ("major", land_major)):
        labs = sea_components(~lm)
        ids, cnt = np.unique(labs[labs > 0], return_counts=True)
        main_id = ids[np.argmax(cnt)]
        rows = []
        for pid in ids:
            if pid == main_id:
                continue
            mm = labs == pid
            ring = ndimage.binary_dilation(mm, np.ones((3, 3), bool)) & land_any
            own = np.bincount(owner[ring], minlength=256)
            rows.append(dict(pocket=int(pid), cells=int(mm.sum()), km2=float(CELL[mm].sum()), lat=round(float(LA[mm].mean()), 2),
                             lon=round(float(LO[mm].mean()), 2), owner=[s.slug for s in srcs if s.code == int(np.argmax(own))][0]
                             if own.sum() else None,
                             open_at_native=bool(n_any_water == 1),
                             passage="carried as DATA: the cell fractions keep it connected (f_sea > 0); L4 consumes "
                                     "the fraction field or this record, not the ANY raster"))
        rows.sort(key=lambda r: -r["cells"])
        pockets[name] = dict(enclosed=len(rows), km2=float(sum(r["km2"] for r in rows)), pockets=rows)
    # ---- datums
    fi = next(i for i, s in enumerate(srcs) if s.slug == "farhold_group")
    k = np.nanargmax(np.where(owner == srcs[fi].code, zmax, np.nan))
    ty, tx = np.unravel_index(k, (H, W))
    titha = dict(cell=[int(ty), int(tx)], lat=float(lat[ty]), lon=float(lon[tx]), zmax=float(zmax[ty, tx]),
                 elev_mean=float(elev_mean[ty, tx]), record="R15-5 / R107-4 / R114-8: the 6,500 m datum lives in the summit "
                 "layer and this record; the cell mean stays honest")
    li = next(i for i, s in enumerate(srcs) if s.slug == "lp")
    lpmask = owner == srcs[li].code
    floors = []
    zmin_lp = np.where(lpmask, zmin, np.nan)
    labf, nf = ndimage.label(np.nan_to_num(zmin_lp, nan=0.0) < -1500.0, np.ones((3, 3), bool))
    for kk in range(1, nf + 1):
        mm = labf == kk
        v = np.nanmin(np.where(mm, zmin_lp, np.nan))
        yy_, xx_ = np.unravel_index(np.nanargmin(np.where(mm, zmin_lp, np.nan)), (H, W))
        floors.append(dict(floor_m=float(v), cell=[int(yy_), int(xx_)], lat=float(lat[yy_]), lon=float(lon[xx_])))
    floors.sort(key=lambda r: r["floor_m"])
    sil_ok = len(floors) >= 4 and all(abs(f_["floor_m"] - c) <= 3.0 for f_, c in zip(floors[:4], SIL_FLOORS))
    # ---- areas
    cap_n = sum(c["north"]["land_km2"] for c in caps.values())
    cap_s = sum(c["south"]["land_km2"] for c in caps.values())
    native_total = float(sum(p["land_km2"] for p in per.values()))
    total = float(A_land.sum() + cap_n + cap_s)
    planet = 4 * np.pi * M.RADIUS_KM ** 2
    cap_area = planet * (1 - np.sin(np.radians(L.LAT_MAX))) / 2
    areas = dict(ongrid_land_km2=float(A_land.sum()), ongrid_dry_km2=float(A_dry.sum()), ongrid_lake_km2=float(Alake.sum()),
                 north_cap_land_km2=cap_n, south_cap_land_km2=cap_s, total_land_km2=total,
                 total_land_Msqmi=total * KM2_TO_MI2 / 1e6, share_pct=100 * total / planet,
                 native_sum_km2=native_total, rel_vs_native=total / native_total - 1,
                 R108_2=R108_2, delta_vs_R108_2_pct=100 * (total * KM2_TO_MI2 / 1e6 / R108_2["land_Msqmi"] - 1),
                 any_mask_Msqmi_ongrid=float((CELL * land_any).sum()) * KM2_TO_MI2 / 1e6,
                 major_mask_Msqmi_ongrid=float((CELL * land_major).sum()) * KM2_TO_MI2 / 1e6,
                 south_cap_area_km2=cap_area, south_cap_land_fraction=cap_s / cap_area, north_cap_land_fraction=cap_n / cap_area,
                 r63_cells_kept_sea=int(r63.sum()), r63_km2_whole_cells=float(CELL[r63].sum()))
    # ---- the relief set (R114-9)
    ha, hd = hyps(h_all, edges), hyps(h_dry, edges)
    cls_names = {2: "lake", 3: "channel", 4: "range", 5: "lone", 6: "hill", 7: "pass_authored", 8: "valley",
                 9: "pass_corridor", 10: "rift", 11: "margin", 12: "plain"}
    cls_km2 = {cls_names.get(c, str(c)): float(cls_area[c]) for c in range(256) if cls_area[c] > 0}
    msq = lambda v: v * KM2_TO_MI2 / 1e6
    land_tot = sum(cls_km2.values())
    top_v = max(tops, key=lambda r: r[0])
    relief = dict(
        convention="native cells, area-weighted (each cell's spherical area); lakes counted as land at their surface "
                   "(R44 / R108-2); the off-grid caps included; Farhold 'foreign' cells excluded",
        land_Msqmi=msq(land_tot), land_share_pct=100 * land_tot / planet,
        incl_lakes=ha, dry_only=hd,
        highest_ground=dict(m=top_v[0], ft=top_v[0] / FT, sheet=top_v[1], at=top_v[2]),
        lowest_land_m=float(np.nanmin(zmin)), land_below_sea_level_km2=float(h_all[(0.5 * (edges[1:] + edges[:-1])) < 0].sum()),
        partition_classes_km2=cls_km2,
        proposed_canon_lines=dict(
            mountain_belts=dict(Msqmi=msq(cls_km2.get("range", 0) + cls_km2.get("lone", 0)),
                                pct_of_land=100 * (cls_km2.get("range", 0) + cls_km2.get("lone", 0)) / land_tot,
                                classes="range + lone stamps (the montane crest the author's circles and stamps draw)"),
            dissected_upland_foothill=dict(Msqmi=msq(cls_km2.get("hill", 0) + cls_km2.get("margin", 0)),
                                           pct_of_land=100 * (cls_km2.get("hill", 0) + cls_km2.get("margin", 0)) / land_tot,
                                           classes="hill stamps + circle margins (R91: foothills / hinterland)"),
            high_saddle_passes=dict(Msqmi=msq(cls_km2.get("pass_authored", 0) + cls_km2.get("pass_corridor", 0)),
                                    pct_of_land=100 * (cls_km2.get("pass_authored", 0) + cls_km2.get("pass_corridor", 0)) / land_tot),
            enclosed_mountain_valleys=dict(Msqmi=msq(cls_km2.get("valley", 0)), pct_of_land=100 * cls_km2.get("valley", 0) / land_tot),
            lakes=dict(Msqmi=msq(cls_km2.get("lake", 0) + cls_km2.get("channel", 0)), note="lakes + authored channels"),
            riftlands_class=dict(Msqmi=msq(cls_km2.get("rift", 0)))),
        mapping_note="the class-to-canon-line mapping is a PROPOSAL for the integrator / author (canon's v3 lines were "
                     "glyph readings of the old build); the height-band figures need no mapping",
        canon_v3=CANON_V3, per_source=per)
    # ---- gates
    gates = dict(coverage_holes=int((land_any & ~np.isfinite(elev_mean)).sum()) == 0,
                 land_from_2plus_sources_65km=int((n_land_src >= 2).sum()) == 0,
                 f_land_le_1p02=bool(f_land_raw.max() <= 1.02),
                 titha_summit_6500=bool(abs(titha["zmax"] - 6500.0) < 1e-3),
                 sil_floors_canon=bool(sil_ok),
                 land_total_vs_native=bool(abs(areas["rel_vs_native"]) <= 5e-4),
                 any_water_one_sea=n_any_water == 1,
                 standalone_world_only_islands_none=all(c["kind"] != "standalone" for c in comps))
    rep = dict(producer=Path(__file__).name, date=str(date.today()), grid=GRID, shape=[H, W], manifest=mdir.name,
               authority=man["authority"], gates=gates, gates_all_green=all(gates.values()), areas=areas,
               titha=titha, sil_floors=floors[:6], land_cells_any=int(land_any.sum()), land_cells_major=int(land_major.sum()),
               f_land_raw_max=float(f_land_raw.max()), cells_land_2plus=int((n_land_src >= 2).sum()),
               any_water_sea_components=n_any_water, seconds=round(time.time() - t0, 1),
               polar_rules="R114-1: verified upstream (v13 record + Stage C ceilings), not applied here")
    if not rep["gates_all_green"]:
        print(json.dumps(rep, indent=1, default=float)[:3000])
        raise SystemExit(f"REFUSED: gates {[k for k, v in gates.items() if not v]}")
    out.mkdir(parents=True)
    np.savez_compressed(out / "world_stitch_v2.npz", elev_mean=elev_mean.astype(np.float32),
                        elev_dry_mean=elev_dry_mean.astype(np.float32), zmax=zmax.astype(np.float32),
                        zmin=zmin.astype(np.float32), land_any=land_any, land_major=land_major, owner=owner,
                        f_land=f_land.astype(np.float32), lat=lat, lon=lon,
                        _meta=np.array(json.dumps(dict(producer=Path(__file__).name, manifest=mdir.name, grid=GRID))))
    np.savez_compressed(out / "physics_mask_v2.npz", f_dry=f_dry.astype(np.float32), f_lake=f_lake.astype(np.float32),
                        f_sea=f_sea.astype(np.float32), a_dry_km2=(f_dry * CELL).astype(np.float32),
                        a_lake_km2=(f_lake * CELL).astype(np.float32), a_sea_km2=(f_sea * CELL).astype(np.float32),
                        lat=lat, lon=lon,
                        _meta=np.array(json.dumps(dict(producer=Path(__file__).name, note="ADQ-29 (c) / R114-8: the "
                                                       "area-preserving fractions beside the ANY mask; caps in caps.json"))))
    (out / "caps.json").write_text(json.dumps(dict(per_source=caps, south_cap_area_km2=cap_area,
                                                   south_cap_land_fraction=areas["south_cap_land_fraction"],
                                                   north=dict(land_km2=cap_n, record="R114-5: Kal Torith's tip, off-grid; "
                                                              "viewable on its detail plate or the globe"),
                                                   south=dict(land_km2=cap_s, record="R6-2: Polnaria's native data south of -84.375")),
                                              indent=1, default=float), encoding="utf-8")
    (out / "world_art_check.json").write_text(json.dumps(dict(components=len(comps), standalone=[c for c in comps if c["kind"] == "standalone"],
                                                              fringe=dict(n=sum(1 for c in comps if c["kind"] == "fringe"),
                                                                          cells=sum(c["cells"] for c in comps if c["kind"] == "fringe")),
                                                              r63=dict(cells=int(r63.sum()), km2_whole_cells=float(CELL[r63].sum()),
                                                                       ruling="R114-4: kept SEA (Polnaria's drawing wins)"),
                                                              top=comps[:20]), indent=1, default=float), encoding="utf-8")
    (out / "pockets.json").write_text(json.dumps(pockets, indent=1, default=float), encoding="utf-8")
    (out / "relief_set.json").write_text(json.dumps(relief, indent=1, default=float), encoding="utf-8")
    (out / "report.json").write_text(json.dumps(rep, indent=1, default=float), encoding="utf-8")
    print(f"STITCH65_OK {out.name}: land {areas['total_land_Msqmi']:.4f} M sq mi ({areas['share_pct']:.3f}%), "
          f"Titha {titha['zmax']}, gates green; relief mean {ha['mean_ft']:.0f} ft median {ha['median_ft']:.0f} ft "
          f">10k ft {ha['above_10000ft_pct']:.2f}%  {rep['seconds']} s")


if __name__ == "__main__":
    main()
