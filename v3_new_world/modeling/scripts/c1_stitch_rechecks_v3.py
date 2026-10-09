#!/usr/bin/env python3
"""c1_stitch_rechecks_v3.py -- v2 + the R116-4 fjord mouths checked on the master (fjord point and sea point
in one 4-connected f_ocean >= 0.5 component); --require-fjords-connected puts them and the ledger's fjord gates into the
hydrology gate. Null path (no flag, no mouths in the ledger): v2's report (Agent N2, 2026-10-01).

c1_stitch_rechecks_v2.py -- the Stage I base-stitch RECHECKS and integrity report (WORLD_STITCH_INSTRUCTIONS §10;
the architecture's "connectivity and Titha-datum rechecks") (Agent N, 2026-10-01; PROPOSED for installation in
v3_new_world/modeling/scripts/).

    python c1_stitch_rechecks_v2.py --manifest <dir> --stitch65 <gen> --master <gen> --map32k <gen> --ledger <gen> \
        --out <new dir> [--field slug=<uplift field dir> ...]

Gate groups (integrity_report.json; each PASS / FAIL with its evidence):
  inputs_and_authority     every source hash re-verified against the manifest; the master and map32k indexes' tiles
                           complete, their file sha256 and decoded hashes re-verified (every tile decoded)
  grid_coverage_validity   tile counts / bounds = stitch_plan_v1; fraction closure; z_dry NaN exactly where f_dry = 0;
                           no Inf; water_level finite wherever water
  area_and_identities      land per owner: native (the 65-km generation's per-source native sums) vs master vs map32k;
                           totals vs R108-2; lakes by lake_uid (master area); land drawn by two sources at NATIVE
                           resolution (pairwise inverse-map) = 0; clip seams left on any frame edge = 0 (R114-6)
  numerical_fidelity       the master aggregated EXACTLY onto the 65-km grid vs the 65-km generation (|f_land| p50 / p99,
                           |dry mean| p50 / p95); Titha's 6,500 m and the Sil floors in the summit / floor layers of the
                           master and the map; the highest ground preserved
  polar_rules              R114-1 verification on every sheet: range ceiling / taper == the v13 envelope, z <= ceiling + 1 m
  seams_wrap_polar         the 0/360 seam on the master (|dz| across vs between neighbouring columns elsewhere);
                           Polnaria's off-grid cap record; the boundary rows flagged
  hydrology_passages       lakes one level / no sea contact (the ledger); Minith: the drawn gap at the master along 60.2 E
                           (the contract governs); Titha's V-inlet bay connected to the open sea on the master
  tile_independence        by reference: the stability proofs (normal / shifted / subdivided / monolithic; interrupt;
                           corrupt; changed dependency) and the replay reports supplied with --proof
"""
from __future__ import annotations

import argparse
import json
import time
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage, sparse

import cearoi_world_stitch_lib_v1 as L

FIELDS = [f for f, _ in L.MASTER_FIELDS]
KM2_TO_MI2 = 0.3861021585


def overlap_matrix(n_dst, d_dst, n_src, d_src, lat=False):
    """Sparse (n_dst x n_src) exact overlap weights between two regular 1-D grids (degrees from the origin); for latitude
    the weight is sin(lat_n) - sin(lat_s) of the overlap (area), for longitude the overlap in radians."""
    rows, cols, vals = [], [], []
    for i in range(n_dst):
        a, b = i * d_dst, (i + 1) * d_dst
        j0, j1 = int(np.floor(a / d_src)), min(n_src, int(np.ceil(b / d_src)))
        for j in range(j0, j1):
            lo, hi = max(a, j * d_src), min(b, (j + 1) * d_src)
            if hi > lo:
                rows.append(i); cols.append(j)
                vals.append(np.sin(np.radians(L.LAT_MAX - lo)) - np.sin(np.radians(L.LAT_MAX - hi)) if lat else np.radians(hi - lo))
    return sparse.csr_matrix((vals, (rows, cols)), shape=(n_dst, n_src))


def scan_grid(gen_dir, grid, phys=None, sites=None):
    """Decode every tile (verifying the index hashes); totals, per-owner land, per-lake area, extrema, validity checks,
    the exact aggregation onto the 65-km grid (phys = (Wlat, Wlon)), and values at named sites."""
    idx = json.loads((Path(gen_dir) / "index.json").read_text(encoding="utf-8"))
    tot = dict(dry=0.0, lake=0.0, ocean=0.0)
    owner_land, lake_area = {}, {}
    zmax = (-np.inf, None); zmin = (np.inf, None)
    bad_hash, closure, nan_bad, inf_bad, wl_bad = [], 0.0, 0, 0, 0
    if phys is not None:
        Wlat, Wlon = phys
        P_land = np.zeros((Wlat.shape[0], Wlon.shape[0])); P_dryz = np.zeros_like(P_land); P_dry = np.zeros_like(P_land)
        P_area = np.zeros_like(P_land)
    site_vals = {k: {} for k in (sites or {})}
    for t in idx["tiles"]:
        p = Path(gen_dir) / t["file"]
        if L.sha256(p) != t["file_sha256"]:
            bad_hash.append((t["tile_id"], "file"))
            continue
        f, _ = L.read_tile(p, FIELDS)
        if L.decoded_hash(f, FIELDS) != t["decoded_sha256"]:
            bad_hash.append((t["tile_id"], "decoded"))
            continue
        rows = np.arange(t["y0"], t["y1"])
        ar = L.row_area_km2(grid, rows)[:, None]
        tot["dry"] += float((f["f_dry"] * ar).sum()); tot["lake"] += float((f["f_lake"] * ar).sum())
        tot["ocean"] += float((f["f_ocean"] * ar).sum())
        land = (f["f_dry"] + f["f_lake"]) * ar
        for o in np.unique(f["owner"]):
            if o < L.OWNER_NONE_COVERED:
                owner_land[int(o)] = owner_land.get(int(o), 0.0) + float(land[f["owner"] == o].sum())
        for u in np.unique(f["lake_uid"]):
            if u > 0:
                lake_area[int(u)] = lake_area.get(int(u), 0.0) + float((f["f_lake"] * ar)[f["lake_uid"] == u].sum())
        if np.isfinite(f["zmax"]).any():
            k = int(np.nanargmax(f["zmax"])); v = float(f["zmax"].ravel()[k])
            if v > zmax[0]:
                yy, xx = np.unravel_index(k, f["zmax"].shape); zmax = (v, [int(t["y0"] + yy), int(t["x0"] + xx)])
        if np.isfinite(f["zmin"]).any():
            k = int(np.nanargmin(f["zmin"])); v = float(f["zmin"].ravel()[k])
            if v < zmin[0]:
                yy, xx = np.unravel_index(k, f["zmin"].shape); zmin = (v, [int(t["y0"] + yy), int(t["x0"] + xx)])
        s = f["f_dry"].astype(np.float64) + f["f_lake"] + f["f_ocean"]
        closure = max(closure, float(np.abs(s - 1).max()))
        nan_bad += int((np.isnan(f["z_dry"]) != (f["f_dry"] <= 0)).sum())
        inf_bad += int(np.isinf(f["z_dry"]).sum() + np.isinf(f["water_level"]).sum())
        wl_bad += int((((f["f_ocean"] + f["f_lake"]) > 0) & np.isnan(f["water_level"])).sum())
        if phys is not None:
            A = Wlat[:, t["y0"]:t["y1"]]; B = Wlon[:, t["x0"]:t["x1"]]
            BT = B.T.tocsr()
            agg = lambda F: np.asarray(A @ np.asarray(F.astype(np.float64) @ BT))
            ones = np.ones_like(f["f_dry"], np.float64)
            P_area += agg(ones)
            P_land += agg(f["f_dry"] + f["f_lake"])
            P_dry += agg(f["f_dry"])
            P_dryz += agg(np.nan_to_num(f["z_dry"]) * f["f_dry"])
        for name, (gy, gx, r) in (sites or {}).items():
            if t["y0"] - r <= gy < t["y1"] + r and t["x0"] - r <= gx < t["x1"] + r:
                ys = slice(max(t["y0"], gy - r) - t["y0"], min(t["y1"], gy + r + 1) - t["y0"])
                xs = slice(max(t["x0"], gx - r) - t["x0"], min(t["x1"], gx + r + 1) - t["x0"])
                if ys.stop > ys.start and xs.stop > xs.start:
                    zx = f["zmax"][ys, xs]; zn = f["zmin"][ys, xs]
                    site_vals[name] = dict(zmax=max(site_vals[name].get("zmax", -np.inf), float(np.nanmax(zx)) if np.isfinite(zx).any() else -np.inf),
                                           zmin=min(site_vals[name].get("zmin", np.inf), float(np.nanmin(zn)) if np.isfinite(zn).any() else np.inf))
    res = dict(tiles=len(idx["tiles"]), bad_hash=bad_hash, totals_km2=tot, owner_land_km2=owner_land, lake_area_km2=lake_area,
               zmax=zmax, zmin=zmin, closure_maxdev=closure, z_dry_nan_mismatch=nan_bad, inf=inf_bad, water_level_nan=wl_bad,
               sites=site_vals)
    if phys is not None:
        res["phys"] = dict(f_land=P_land / np.maximum(P_area, 1e-30), dry_mean=np.where(P_dry > 1e-12, P_dryz / np.maximum(P_dry, 1e-30), np.nan),
                           area=P_area)
    return res


def master_window(gen_dir, y0, y1, x0, x1, fields):
    """The window's fields from the index's tiles; out['_full'] is True only when every pixel of the window is covered
    (a partial smoke index can leave holes, and a gate on a holed window is NOT evaluated)."""
    idx = json.loads((Path(gen_dir) / "index.json").read_text(encoding="utf-8"))
    out = {k: None for k in fields}
    cov = np.zeros((y1 - y0, x1 - x0), bool)
    for t in idx["tiles"]:
        if t["y1"] <= y0 or t["y0"] >= y1 or t["x1"] <= x0 or t["x0"] >= x1:
            continue
        f, _ = L.read_tile(Path(gen_dir) / t["file"], fields)
        ya, yb = max(y0, t["y0"]), min(y1, t["y1"]); xa, xb = max(x0, t["x0"]), min(x1, t["x1"])
        cov[ya - y0:yb - y0, xa - x0:xb - x0] = True
        for k in fields:
            if out[k] is None:
                out[k] = np.zeros((y1 - y0, x1 - x0), f[k].dtype)
            out[k][ya - y0:yb - y0, xa - x0:xb - x0] = f[k][ya - t["y0"]:yb - t["y0"], xa - t["x0"]:xb - t["x0"]]
    out["_full"] = bool(cov.all())
    return out


def gidx(grid, lat, lon):
    g = L.GRIDS[grid]
    return int((L.LAT_MAX - lat) / g["dlat"]), int((lon % 360.0) / g["dlon"])


def polar_verify(srcs, field_map):
    res = {}
    for s in srcs:
        if s.slug == "farhold_group":
            continue
        fld = field_map.get(s.slug)
        if fld is None:
            pv = Path(s.e["heights"]["path"]).parent / "PROVENANCE.json"
            if pv.exists():
                c = json.loads(pv.read_text(encoding="utf-8"))["run"]["command"]
                if "--field" in c:
                    fld = str((L.SCRIPTS / c[c.index("--field") + 1]).resolve())
        if fld is None:
            res[s.slug] = dict(checked=False, note="no Stage C field located (pass --field slug=DIR)")
            continue
        F = np.load(Path(fld) / f"{s.slug}_uplift_field.npz")
        ceil = F["ceiling"]
        h13 = {"polnaria": "heights_v13_20260920_v4", "ela_tarem": "heights_v13_20260921_v5"}.get(s.slug, "heights_v13_20260920_v3")
        env = json.loads((L.RF / h13 / f"{s.slug}_elev_v13.json").read_text(encoding="utf-8")).get("envelopes", {})
        ry, rx = np.nonzero(s.cls == 4)
        la, _, _ = s.geo.forward_cells(ry.astype(np.float64), rx.astype(np.float64))
        tp = np.full_like(la, 0.80) if s.slug == "polnaria" else (1 - 0.15 * np.clip((la - 55) / 29.9, 0, 1) - 0.15 * np.clip((-la - 60) / 15, 0, 1))
        cc = ceil[ry, rx]
        ok = np.isfinite(cc)
        z = np.asarray(s.z)[ry, rx]
        inferred = np.unique(np.round(cc[ok] / tp[ok], 1))
        res[s.slug] = dict(checked=True, field=Path(fld).name, range_cells=int(ry.size),
                           envelopes_v13_recovered=[float(v) for v in inferred if any(abs(v - e) < 0.6 for e in env.values())],
                           ceiling_over_taper_distinct=[float(v) for v in inferred[:12]],
                           range_cells_above_ceiling_plus_1m=int((z[ok] > cc[ok] + 1.0).sum()),
                           taper_min=float(tp.min()) if tp.size else None)
    return res


def native_overlap(srcs):
    """Land of A that falls on land of B (inverse map, nearest cell), every ordered pair whose frames meet."""
    tot = 0.0
    rows = []
    for A in srcs:
        yy, xx = np.nonzero(A.land & (~A.foreign if A.foreign is not None else True))
        la, lo, ar = A.geo.forward_cells(yy.astype(np.float64), xx.astype(np.float64))
        cs = slice(None, None, max(1, la.size // 200000))
        for B in srcs:
            if B is A:
                continue
            cy_, cx_ = B.geo.inverse(la[cs], lo[cs])          # a cheap prefilter on a sample of A's land
            if not B.geo.inside(cy_, cx_, 64.0).any():
                continue
            by, bx = B.geo.inverse(la, lo)
            ins = B.geo.inside(by, bx, 0.5)
            if not ins.any():
                continue
            iy = np.clip(np.rint(by[ins]).astype(int), 0, B.land.shape[0] - 1)
            ix = np.clip(np.rint(bx[ins]).astype(int), 0, B.land.shape[1] - 1)
            onl = B.land[iy, ix] & (~B.foreign[iy, ix] if B.foreign is not None else True)
            v = float(ar[ins][onl].sum())
            tot += v
            rows.append(dict(a=A.slug, b=B.slug, a_land_in_b_frame_km2=float(ar[ins].sum()), on_b_land_km2=v))
    return tot, rows


def border_runs(srcs):
    out = {}
    for s in srcs:
        lb = s.land & (~s.foreign if s.foreign is not None else True)
        n = int(lb[0].sum() + lb[-1].sum() + lb[:, 0].sum() + lb[:, -1].sum())
        if n:
            out[s.slug] = dict(top=int(lb[0].sum()), bottom=int(lb[-1].sum()), left=int(lb[:, 0].sum()), right=int(lb[:, -1].sum()))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--stitch65", required=True)
    ap.add_argument("--master", required=True)
    ap.add_argument("--map32k", required=True)
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--field", action="append", default=[], help="slug=<Stage C field dir> (when a source's PROVENANCE is absent)")
    ap.add_argument("--proof", action="append", default=[], help="proof / replay report JSONs to cite (tile independence)")
    ap.add_argument("--require-fjords-connected", action="store_true", help="R116-4: the hydrology gate requires the fjords open")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED (S7-06 guard): {out} exists")
    t0 = time.time()
    man = json.loads((Path(a.manifest) / "stitch_input_manifest.json").read_text(encoding="utf-8"))
    srcs = L.load_sources(man, verify=True)
    s65 = Path(a.stitch65)
    rep65 = json.loads((s65 / "report.json").read_text(encoding="utf-8"))
    rel = json.loads((s65 / "relief_set.json").read_text(encoding="utf-8"))
    W65 = np.load(s65 / "world_stitch_v2.npz")
    led = json.loads((Path(a.ledger) / "ledger.json").read_text(encoding="utf-8"))
    gm, gp = L.GRIDS["master"], L.GRIDS["physics65"]
    Wlat = overlap_matrix(gp["H"], gp["dlat"], gm["H"], gm["dlat"], lat=True).tocsc()
    Wlon = overlap_matrix(gp["W"], gp["dlon"], gm["W"], gm["dlon"]).tocsc()
    ti = led["protected"]["titha_summit"]
    sites_m = {"titha": (*gidx("master", ti["lat"], ti["lon"]), 2)}
    sites_k = {"titha": (*gidx("map32k", ti["lat"], ti["lon"]), 1)}
    for i, c in enumerate(led["protected"]["sil_craters"]["floors"][:4]):
        sites_m[f"sil_{i}"] = (*gidx("master", c["lat"], c["lon"]), 3)
        sites_k[f"sil_{i}"] = (*gidx("map32k", c["lat"], c["lon"]), 2)
    print("scanning the master ...", flush=True)
    sm = scan_grid(a.master, "master", phys=(Wlat, Wlon), sites=sites_m)
    print(f"   {time.time() - t0:.0f} s; scanning the map ...", flush=True)
    sk = scan_grid(a.map32k, "map32k", sites=sites_k)
    print(f"   {time.time() - t0:.0f} s; native overlap, border runs, polar ...", flush=True)
    ov_tot, ov_rows = native_overlap(srcs)
    br = border_runs(srcs)
    fmap = dict(x.split("=", 1) for x in a.field)
    polar = polar_verify(srcs, fmap)
    # 65-km consistency
    f65 = W65["f_land"].astype(np.float64)
    fm = sm["phys"]["f_land"]
    full_area = np.outer(np.asarray(Wlat.sum(axis=1)).ravel(), np.asarray(Wlon.sum(axis=1)).ravel())
    covered = sm["phys"]["area"] >= full_area * (1 - 1e-9)      # 65-km cells wholly inside the index's tiles
    dm = np.abs(fm - f65)[covered]
    dry65 = W65["elev_dry_mean"].astype(np.float64)
    mdry = sm["phys"]["dry_mean"]
    both = np.isfinite(dry65) & np.isfinite(mdry) & (f65 > 0.2) & covered
    dz = np.abs(mdry - dry65)[both]
    partial = sm["tiles"] != 1012 or sk["tiles"] != 128
    # Minith and Titha's bay on the master
    yT, xT = gidx("master", -11.09, 60.2)
    win = master_window(a.master, yT - 600, yT + 600, xT - 2, xT + 3, ["f_ocean"])
    minith_gap_km = None                     # None = the window is not fully covered by this master index (a partial run)
    if win["f_ocean"] is not None and win["_full"]:
        col = win["f_ocean"][:, 2] >= 0.5
        up, dn = 600, 600
        while up > 0 and col[up]:
            up -= 1
        while dn < col.size - 1 and col[dn]:
            dn += 1
        minith_gap_km = (dn - up - 1) * gm["dlat"] * L.M.KM_PER_DEG if col[600] else 0.0
    yB, xB = gidx("master", -3.02, 13.53)
    wb = master_window(a.master, yB - 700, yB + 700, xB - 700, xB + 700, ["f_ocean"])
    bay_ok = None                            # None = not evaluated (the window is not fully covered: a partial run)
    if wb["f_ocean"] is not None and wb["_full"]:
        sea = wb["f_ocean"] >= 0.5
        lab, n = ndimage.label(sea, ndimage.generate_binary_structure(2, 1))
        # open = the bay pixel is sea and its 4-connected sea reaches the window's border (+-700 px, ~270 km): the bay
        # is not enclosed at master resolution (the window's open sea may be split by land inside the window and join
        # outside it, so "the largest component in the window" is NOT the test)
        bl = int(lab[700, 700])
        edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        bay_ok = bool(bl > 0 and bl in set(edge.tolist()))
    # the 0/360 seam on the master
    seam = []
    for ty in range(0, gm["H"], L.TILE):
        y1 = min(gm["H"], ty + L.TILE)
        w = master_window(a.master, ty, y1, gm["W"] - 3, gm["W"], ["z_dry"])
        e = master_window(a.master, ty, y1, 0, 3, ["z_dry"])
        if w["z_dry"] is None or e["z_dry"] is None or not (w["_full"] and e["_full"]):
            continue
        zz = np.concatenate([w["z_dry"], e["z_dry"]], 1).astype(np.float64)
        if np.isfinite(zz).sum() < 10:
            continue
        across = np.abs(zz[:, 3] - zz[:, 2])
        inner = np.abs(np.diff(zz, axis=1))[:, [0, 1, 3, 4]]
        seam.append(dict(rows=[ty, y1], across_p99=float(np.nanpercentile(across, 99)) if np.isfinite(across).any() else None,
                         neighbours_p99=float(np.nanpercentile(inner, 99)) if np.isfinite(inner).any() else None))
    native_land = {s.slug: rel["per_source"][s.slug]["ongrid_km2"] for s in srcs}
    owner_names = {s.code: s.slug for s in srcs}
    per_owner = {owner_names[o]: dict(native_ongrid_km2=native_land[owner_names[o]], master_km2=v,
                                      map32k_km2=sk["owner_land_km2"].get(o),
                                      master_rel=v / native_land[owner_names[o]] - 1 if native_land[owner_names[o]] else None)
                 for o, v in sm["owner_land_km2"].items()}
    land_master = sm["totals_km2"]["dry"] + sm["totals_km2"]["lake"]
    land_map = sk["totals_km2"]["dry"] + sk["totals_km2"]["lake"]
    native_ongrid = rep65["areas"]["ongrid_land_km2"]
    caps = rep65["areas"]["north_cap_land_km2"] + rep65["areas"]["south_cap_land_km2"]
    floors = led["protected"]["sil_craters"]["floors"][:4]
    canon_f = (-3630.0, -2500.0, -2260.0, -2180.0)
    def _all(*conds):
        """A gate over its conditions: False if any evaluated condition fails; None if some condition could not be
        evaluated (a partial smoke index: a window or a site outside the index's tiles) and none failed; else True."""
        if any(c is False for c in conds):
            return False
        if any(c is None for c in conds):
            return None
        return True

    def _site_eq(site, v):
        return None if site.get("zmax") is None else bool(site["zmax"] == v)

    def _sil_ok(i, c):
        s = sm["sites"].get(f"sil_{i}", {})
        return None if s.get("zmin") is None else bool(abs(s["zmin"] - c) <= 3.0)

    full_only = (lambda ok: None) if partial else (lambda ok: bool(ok))
    G = {}
    G["inputs_and_authority"] = dict(pass_=_all(not sm["bad_hash"] and not sk["bad_hash"], full_only(sm["tiles"] == 1012 and sk["tiles"] == 128)),
                                     sources_reverified=len(srcs), master_tiles=sm["tiles"], map_tiles=sk["tiles"],
                                     bad=sm["bad_hash"] + sk["bad_hash"])
    G["grid_coverage_validity"] = dict(pass_=sm["closure_maxdev"] <= 2e-6 and sk["closure_maxdev"] <= 2e-6 and sm["z_dry_nan_mismatch"] == 0
                                       and sk["z_dry_nan_mismatch"] == 0 and sm["inf"] == 0 and sk["inf"] == 0
                                       and sm["water_level_nan"] == 0 and sk["water_level_nan"] == 0,
                                       closure=[sm["closure_maxdev"], sk["closure_maxdev"]],
                                       z_dry_nan_mismatch=[sm["z_dry_nan_mismatch"], sk["z_dry_nan_mismatch"]],
                                       inf=[sm["inf"], sk["inf"]], water_level_nan=[sm["water_level_nan"], sk["water_level_nan"]])
    G["area_and_identities"] = dict(
        pass_=_all(full_only(abs(land_master / native_ongrid - 1) <= 1e-3 and abs(land_map / land_master - 1) <= 1e-6),
                   ov_tot == 0.0 and not br),
        land_native_ongrid_km2=native_ongrid, land_master_km2=land_master, land_map32k_km2=land_map,
        master_rel_vs_native=land_master / native_ongrid - 1, map_rel_vs_master=land_map / land_master - 1,
        total_land_Msqmi_master_plus_caps=(land_master + caps) * KM2_TO_MI2 / 1e6, R108_2=155.292,
        per_owner=per_owner, lakes_master_km2=sm["lake_area_km2"], native_land_overlap_km2=ov_tot,
        native_overlap_pairs=[r for r in ov_rows if r["a_land_in_b_frame_km2"] > 0], clip_seams_left=br)
    G["numerical_fidelity"] = dict(
        pass_=_all(bool(np.percentile(dm, 99) <= 0.03) if dm.size else None,
                   _site_eq(sm["sites"]["titha"], 6500.0), _site_eq(sk["sites"]["titha"], 6500.0),
                   *[_sil_ok(i, c) for i, c in enumerate(canon_f)],
                   full_only(abs(sm["zmax"][0] - rel["highest_ground"]["m"]) < 1e-3)),
        cells_65km_compared=int(dm.size),
        master_vs_65km_f_land=dict(p50=float(np.percentile(dm, 50)), p99=float(np.percentile(dm, 99)), max=float(dm.max())) if dm.size else None,
        master_vs_65km_dry_mean_m=dict(p50=float(np.percentile(dz, 50)), p95=float(np.percentile(dz, 95))) if dz.size else None,
        titha=dict(master=sm["sites"]["titha"], map32k=sk["sites"]["titha"]),
        sil=dict(native=floors, master={k: v for k, v in sm["sites"].items() if k.startswith("sil")},
                 map32k={k: v for k, v in sk["sites"].items() if k.startswith("sil")}),
        highest=dict(native=rel["highest_ground"], master=sm["zmax"], map32k=sk["zmax"]),
        lowest=dict(master=sm["zmin"], map32k=sk["zmin"]))
    G["polar_rules"] = dict(pass_=all((not v["checked"]) or v["range_cells_above_ceiling_plus_1m"] == 0 for v in polar.values()),
                            per_sheet=polar, ruling="R114-1: verified, never applied")
    seam_ok = all((r["across_p99"] or 0) <= 3 * max(r["neighbours_p99"] or 1, 1) for r in seam)
    G["seams_wrap_polar"] = dict(pass_=_all(seam_ok, (None if partial and not seam else True)),
                                 seam_0_360=seam, south_cap=rep65["areas"]["south_cap_land_km2"],
                                 north_cap=rep65["areas"]["north_cap_land_km2"])
    # R116-4: each fjord mouth open on the master (fjord point and sea point in one 4-connected f_ocean >= 0.5 component)
    fm_master = {}
    for m_ in led.get("fjord_mouths", []):
        fp_, sp_ = m_.get("fjord_point"), m_.get("sea_point")
        if not fp_ or not sp_:
            fm_master[m_["id"]] = None
            continue
        yF, xF = gidx("master", fp_["lat"], fp_["lon"])
        yS, xS = gidx("master", sp_["lat"], sp_["lon"])
        y0_, y1_ = max(0, min(yF, yS) - 64), min(gm["H"], max(yF, yS) + 65)
        x0_, x1_ = min(xF, xS) - 64, max(xF, xS) + 65
        wm_ = master_window(a.master, y0_, y1_, x0_, x1_, ["f_ocean"])
        if wm_["f_ocean"] is None or not wm_["_full"]:
            fm_master[m_["id"]] = None
            continue
        lab_, _ = ndimage.label(wm_["f_ocean"] >= 0.5, ndimage.generate_binary_structure(2, 1))
        lf_, ls_ = int(lab_[yF - y0_, xF - x0_]), int(lab_[yS - y0_, xS - x0_])
        fm_master[m_["id"]] = bool(lf_ > 0 and lf_ == ls_)
    fj_conds = []
    if a.require_fjords_connected:
        fj_conds = [bool(led["gates"].get("fjords_connected")), bool(led["gates"].get("fjords_connected_main_ocean")),
                    bool(fm_master)] + list(fm_master.values())
    G["hydrology_passages"] = dict(pass_=_all(bool(led["gates"]["lakes_one_level"] and led["gates"]["lakes_no_sea_contact"]), bay_ok,
                                              None if minith_gap_km is None else bool(minith_gap_km > 0), *fj_conds),
                                   ledger_gates=led["gates"], minith_drawn_gap_master_km=minith_gap_km,
                                   minith_open_on_master=None if minith_gap_km is None else bool(minith_gap_km > 0),
                                   minith_contract=led["protected"]["minith"]["contract"]["contracts"][0],
                                   titha_bay_open_on_master=bay_ok)
    if fm_master or a.require_fjords_connected:
        G["hydrology_passages"]["fjord_mouths_open_on_master"] = fm_master
        G["hydrology_passages"]["fjords_required_connected"] = bool(a.require_fjords_connected)
    G["tile_independence"] = dict(pass_=None, proofs=[str(p) for p in a.proof],
                                  note="the stability / replay proofs are separate runs; cited, not recomputed here")
    rep = dict(producer=Path(__file__).name, date=str(date.today()), manifest=Path(a.manifest).name, stitch65=s65.name,
               master=Path(a.master).name, map32k=Path(a.map32k).name, ledger=Path(a.ledger).name,
               partial_index=partial, gate_semantics="True pass / False fail / None not evaluable on a partial index",
               gates={k: v["pass_"] for k, v in G.items()}, groups=G, seconds=round(time.time() - t0, 1),
               relief_set=rel)
    out.mkdir(parents=True)
    np.savez_compressed(out / "master_on_physics65.npz", f_land=fm.astype(np.float32), dry_mean=mdry.astype(np.float32))
    (out / "integrity_report.json").write_text(json.dumps(rep, indent=1, default=float), encoding="utf-8")
    print(f"RECHECKS {out.name}: {rep['gates']}  ({rep['seconds']} s)")


if __name__ == "__main__":
    main()
