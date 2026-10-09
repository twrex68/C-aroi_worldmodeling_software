#!/usr/bin/env python3
"""c1_world_raster_2km_v1.py -- the 32,768 x 15,360 WORLD MAP GRID (R51-5, R114-2), DERIVED from the finalized detailed
master by exact area-overlap aggregation, in 128 checkpointed tiles (Agent N, 2026-10-01; PROPOSED for installation in
v3_new_world/modeling/scripts/).

    python c1_world_raster_2km_v1.py --master <world_master generation> --work <scratch work root> --out <new rf1 dir>
        [--tiles all | ID,ID | rows:A-B] [--finalize] [--replay]

THE REDUCTION (resampling_contract.json, map32k): the master and the map grid are both regular in lon / lat but not
nested (93,368 / 32,768 = 2.849). Every map pixel's weights over the master are separable and exact:
    w(Y, X <- y, x) = R^2 x [lon overlap of X and x, radians] x [sin(lat_n) - sin(lat_s) of the overlap of Y and y]
  * fractions: area-weighted means (closure kept exact: f_ocean = 1 - f_dry - f_lake);
  * z_dry: weighted by f_dry x w (dry heights never mixed with water);
  * zmax / zmin: max / min over every overlapping master pixel (a master summit survives: Titha 6,500 exact);
  * owner: the area-dominant land owner (land area per owner aggregated, argmax); water_class / lake_uid: the
    area-dominant water identity (water area per class / per lake aggregated); water_level: 0 for ocean / fjord, the
    lake's level from the manifest, a channel's weighted surface;
  * valid / coast recomputed on the map grid from the aggregated fractions, with a 1-pixel halo from the neighbours.
Each map tile depends on the master tiles under its footprint + halo: its dependency digest = their decoded hashes +
the code. Commit / resume / refuse / replay exactly as c1_world_master_v1 (cearoi_world_stitch_lib_v1 tile IO).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import time
from datetime import date
from pathlib import Path

import numpy as np
from scipy import sparse

import cearoi_world_stitch_lib_v1 as L

GRID = "map32k"
FIELDS = [f for f, _ in L.MASTER_FIELDS]
G_M = L.GRIDS["master"]
G_T = L.GRIDS[GRID]


def lon_weights(X0, X1):
    """Sparse (X1-X0) x (master cols) lon-overlap weights (radians) and the master column range [m0, m1)."""
    dT, dM = G_T["dlon"], G_M["dlon"]
    m0 = int(np.floor(X0 * dT / dM))
    m1 = int(np.ceil(X1 * dT / dM))
    rows, cols, vals = [], [], []
    for X in range(X0, X1):
        a, b = X * dT, (X + 1) * dT
        for x in range(int(np.floor(a / dM)), int(np.ceil(b / dM))):
            ov = min(b, (x + 1) * dM) - max(a, x * dM)
            if ov > 0:
                rows.append(X - X0); cols.append(x - m0); vals.append(np.radians(ov))
    return sparse.csr_matrix((vals, (rows, cols)), shape=(X1 - X0, m1 - m0)), m0, m1


def lat_weights(Y0, Y1):
    dT, dM = G_T["dlat"], G_M["dlat"]
    m0 = int(np.floor(Y0 * dT / dM))
    m1 = min(G_M["H"], int(np.ceil(Y1 * dT / dM)))
    rows, cols, vals = [], [], []
    for Y in range(Y0, Y1):
        a, b = Y * dT, (Y + 1) * dT          # degrees south of +84.375
        for y in range(int(np.floor(a / dM)), min(G_M["H"], int(np.ceil(b / dM)))):
            lo, hi = max(a, y * dM), min(b, (y + 1) * dM)
            if hi > lo:
                vals.append(np.sin(np.radians(L.LAT_MAX - lo)) - np.sin(np.radians(L.LAT_MAX - hi)))
                rows.append(Y - Y0); cols.append(y - m0)
    return sparse.csr_matrix((vals, (rows, cols)), shape=(Y1 - Y0, m1 - m0)), m0, m1


class MasterMosaic:
    """Reads master tiles (verified against the master index) and assembles any row / column range (columns wrap)."""

    def __init__(self, master_dir):
        self.dir = Path(master_dir)
        self.index = json.loads((self.dir / "index.json").read_text(encoding="utf-8"))
        self.by = {t["tile_id"]: t for t in self.index["tiles"]}
        self.grid = {(t["ty"], t["tx"]): t for t in self.index["tiles"]}
        self.cache = {}

    def tile(self, ty, tx):
        t = self.grid[(ty, tx)]
        if t["tile_id"] not in self.cache:
            if len(self.cache) > 24:
                self.cache.pop(next(iter(self.cache)))
            f, _ = L.read_tile(self.dir / t["file"], FIELDS)
            if L.decoded_hash(f, FIELDS) != t["decoded_sha256"]:
                raise SystemExit(f"REFUSED: master tile {t['tile_id']} decoded hash differs from the index")
            self.cache[t["tile_id"]] = f
        return self.cache[t["tile_id"]]

    def tiles_for(self, r0, r1, c0, c1):
        ty = range(max(0, r0) // L.TILE, (min(G_M["H"], r1) - 1) // L.TILE + 1)
        cols = np.arange(c0, c1) % G_M["W"]
        txs = sorted(set((cols // L.TILE).tolist()))
        return [self.grid[(a, b)] for a in ty for b in txs]

    def read(self, r0, r1, c0, c1, fields):
        out = {k: None for k in fields}
        cols = np.arange(c0, c1) % G_M["W"]
        for k in fields:
            dt = dict(L.MASTER_FIELDS)[k]
            out[k] = np.empty((r1 - r0, c1 - c0), dt)
        for ty in range(r0 // L.TILE, (r1 - 1) // L.TILE + 1):
            ya, yb = max(r0, ty * L.TILE), min(r1, (ty + 1) * L.TILE)
            for tx in sorted(set((cols // L.TILE).tolist())):
                sel = np.nonzero(cols // L.TILE == tx)[0]
                f = self.tile(ty, tx)
                lc = cols[sel] - tx * L.TILE
                for k in fields:
                    out[k][ya - r0:yb - r0, sel] = f[k][ya - ty * L.TILE:yb - ty * L.TILE][:, lc]
        return out


def aggregate(mos, levels, Y0, Y1, X0, X1, halo=1):
    """The map pixels [Y0, Y1) x [X0, X1) (+ halo) from the master mosaic."""
    YA, YB = max(0, Y0 - halo), min(G_T["H"], Y1 + halo)
    XA, XB = X0 - halo, X1 + halo
    A, r0, r1 = lat_weights(YA, YB)
    B, c0, c1 = lon_weights(XA, XB)
    m = mos.read(r0, r1, c0, c1, FIELDS)
    BT = B.T.tocsr()
    rowA = np.asarray(A.sum(1)).ravel()
    colB = np.asarray(B.sum(1)).ravel()
    area = np.outer(rowA, colB) * L.M.RADIUS_KM ** 2
    agg = lambda F: np.asarray(A @ np.asarray(F @ BT))
    f_dry = agg(m["f_dry"].astype(np.float64)) / (area / L.M.RADIUS_KM ** 2)
    f_lake = agg(m["f_lake"].astype(np.float64)) / (area / L.M.RADIUS_KM ** 2)
    zw = np.nan_to_num(m["z_dry"].astype(np.float64)) * m["f_dry"]
    dsum = agg(m["f_dry"].astype(np.float64))
    z_dry = np.where(dsum > 0, agg(zw) / np.where(dsum > 0, dsum, 1.0), np.nan)   # (dsum is in steradian units: ~1e-8 per pixel)
    # max / min over overlapping master pixels (gather <= 4 x 4)
    def overlap_index(n, m0, dT, dM, XA_):
        idx = np.zeros((n, 4), np.int64)
        for i in range(n):
            a, b = (XA_ + i) * dT, (XA_ + i + 1) * dT
            lo, hi = int(np.floor(a / dM)), int(np.ceil(b / dM)) - 1
            for k in range(4):
                idx[i, k] = min(lo + k, hi) - m0
        return idx
    ci = overlap_index(XB - XA, c0, G_T["dlon"], G_M["dlon"], XA)
    ri = overlap_index(YB - YA, r0, G_T["dlat"], G_M["dlat"], YA)
    ri = np.clip(ri, 0, r1 - r0 - 1)
    zmx = np.where(np.isfinite(m["zmax"]), m["zmax"], -np.inf)
    zmn = np.where(np.isfinite(m["zmin"]), m["zmin"], np.inf)
    cmx = np.max(zmx[:, ci], axis=2)
    cmn = np.min(zmn[:, ci], axis=2)
    zmax = np.max(cmx[ri, :], axis=1)
    zmin = np.min(cmn[ri, :], axis=1)
    zmax = np.where(np.isfinite(zmax), zmax, np.nan).astype(np.float32)
    zmin = np.where(np.isfinite(zmin), zmin, np.nan).astype(np.float32)
    # categorical: the area-dominant land owner and water identity
    land_f = (m["f_dry"] + m["f_lake"]).astype(np.float64)
    owners = [int(o) for o in np.unique(m["owner"]) if o < L.OWNER_NONE_COVERED]
    best = np.zeros_like(f_dry)
    owner = np.full(f_dry.shape, L.OWNER_NONE, np.uint8)
    for o in owners:
        s = agg(land_f * (m["owner"] == o).astype(np.float64))
        better = s > best
        owner = np.where(better, np.uint8(o), owner)
        best = np.maximum(best, s)
    covered = agg(((m["valid"] & L.VALID_COVERED) > 0).astype(np.float64)) > 0
    owner = np.where((owner == L.OWNER_NONE) & covered, np.uint8(L.OWNER_NONE_COVERED), owner)
    water_f = (m["f_ocean"] + m["f_lake"]).astype(np.float64)
    wc_best = np.zeros_like(f_dry)
    wclass = np.zeros(f_dry.shape, np.uint8)
    for c in (L.WATER_OCEAN, L.WATER_FJORD, L.WATER_LAKE, L.WATER_CHANNEL):
        s = agg(water_f * (m["water_class"] == c).astype(np.float64))
        better = s > wc_best
        wclass = np.where(better, np.uint8(c), wclass)
        wc_best = np.maximum(wc_best, s)
    uid_best = np.zeros_like(f_dry)
    lake_uid = np.zeros(f_dry.shape, np.int32)
    for u in [int(v) for v in np.unique(m["lake_uid"]) if v > 0]:
        s = agg(m["f_lake"].astype(np.float64) * (m["lake_uid"] == u).astype(np.float64))
        better = s > uid_best
        lake_uid = np.where(better, np.int32(u), lake_uid)
        uid_best = np.maximum(uid_best, s)
    chan_w = agg(water_f * (m["water_class"] == L.WATER_CHANNEL))
    chan_lv = agg(np.nan_to_num(m["water_level"].astype(np.float64)) * water_f * (m["water_class"] == L.WATER_CHANNEL))
    f_dry32 = np.where(f_dry > 1e-9, f_dry, 0.0).astype(np.float32)      # numerical dust zeroed (as the master)
    f_lake32 = np.where(f_lake > 1e-9, f_lake, 0.0).astype(np.float32)
    z_dry = np.where(f_dry32 > 0, z_dry, np.nan)                            # valid exactly where the stored f_dry > 0
    f_ocean32 = np.clip(np.float32(1.0) - f_dry32 - f_lake32, 0.0, 1.0).astype(np.float32)
    water = (f_ocean32.astype(np.float64) + f_lake32) > 1e-9
    wclass = np.where(water, wclass, L.WATER_NONE).astype(np.uint8)
    wl = np.full(f_dry.shape, np.nan)
    wl = np.where((wclass == L.WATER_OCEAN) | (wclass == L.WATER_FJORD), 0.0, wl)
    if (wclass == L.WATER_LAKE).any():
        lv = np.full(f_dry.shape, np.nan)
        for u in np.unique(lake_uid[wclass == L.WATER_LAKE]):
            lv[lake_uid == u] = levels.get(int(u), np.nan)
        wl = np.where(wclass == L.WATER_LAKE, lv, wl)
    wl = np.where(wclass == L.WATER_CHANNEL, chan_lv / np.maximum(chan_w, 1e-15), wl)
    lake_uid = np.where(f_lake32 > 0, lake_uid, 0).astype(np.int32)
    rows = np.arange(YA, YB)
    valid = (covered * L.VALID_COVERED + (f_dry32 > 0) * L.VALID_ZDRY + water * L.VALID_WATER).astype(np.uint8)
    mf = agg(((m["valid"] & L.VALID_MULTIFRAME) > 0).astype(np.float64)) > 0
    valid |= (mf * L.VALID_MULTIFRAME).astype(np.uint8)
    valid[(rows == 0) | (rows == G_T["H"] - 1), :] |= L.VALID_BOUNDARY_ROW
    landdom = (f_dry32 + f_lake32) >= 0.5
    mixed = (f_ocean32 > 1e-6) & ((f_dry32 + f_lake32) > 1e-6)
    sea_dom = ~landdom
    h, w = landdom.shape
    nb_sea = np.zeros_like(landdom); nb_land = np.zeros_like(landdom)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ys = slice(max(0, dy), h + min(0, dy)); yd = slice(max(0, -dy), h + min(0, -dy))
        xs = slice(max(0, dx), w + min(0, dx)); xd = slice(max(0, -dx), w + min(0, -dx))
        s_ = np.zeros_like(landdom); l_ = np.zeros_like(landdom)
        s_[yd, xd] = sea_dom[ys, xs]; l_[yd, xd] = landdom[ys, xs]
        nb_sea |= s_; nb_land |= l_
    coast = (mixed * L.COAST_MIXED + (landdom & nb_sea) * L.COAST_LAND_EDGE + (sea_dom & nb_land) * L.COAST_SEA_EDGE).astype(np.uint8)
    core = (slice(Y0 - YA, Y0 - YA + (Y1 - Y0)), slice(halo, halo + (X1 - X0)))
    fields = dict(f_dry=f_dry32[core], f_lake=f_lake32[core], f_ocean=f_ocean32[core], z_dry=z_dry.astype(np.float32)[core],
                  zmax=zmax[core], zmin=zmin[core], water_level=wl.astype(np.float32)[core], owner=owner[core],
                  water_class=wclass[core], lake_uid=lake_uid[core], valid=valid[core], coast=coast[core])
    return {k: np.ascontiguousarray(v) for k, v in fields.items()}


def deps_for(mos, t, code):
    A, r0, r1 = lat_weights(max(0, t["y0"] - 1), min(G_T["H"], t["y1"] + 1))
    B, c0, c1 = lon_weights(t["x0"] - 1, t["x1"] + 1)
    mt = mos.tiles_for(r0, r1, c0, c1)
    return [m["tile_id"] for m in mt], L.sha256_json(dict(tile=t, master=sorted((m["tile_id"], m["decoded_sha256"]) for m in mt), code=code))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--master", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--tiles", default="all")
    ap.add_argument("--finalize", action="store_true")
    ap.add_argument("--replay", action="store_true")
    a = ap.parse_args()
    mos = MasterMosaic(a.master)
    man = json.loads((Path(a.master) / "stitch_input_manifest.json").read_text(encoding="utf-8"))
    levels = {}
    for e in man["sources"]:
        for k, v in e["lake_levels_m"].items():
            levels[(e["owner_code"] + 1) * L.LAKE_UID_MULT + int(k)] = float(v)
    here = Path(L.__file__).resolve().parent
    code = {f: L.sha256(here / f) for f in ("cearoi_world_stitch_lib_v1.py", Path(__file__).name)}
    work = Path(a.work); work.mkdir(parents=True, exist_ok=True)
    ledger = work / "tile_ledger.jsonl"
    all_tiles = L.tiles(GRID)
    if a.tiles == "all":
        todo = all_tiles
    elif a.tiles.startswith("rows:"):
        lo, hi = (int(v) for v in a.tiles[5:].split("-"))
        todo = [t for t in all_tiles if lo <= t["ty"] <= hi]
    else:
        todo = [t for t in all_tiles if t["tile_id"] in set(a.tiles.split(","))]
    committed = L.ledger_read(ledger)
    if a.replay:
        rep = []
        for t in todo:
            r = committed.get(t["tile_id"])
            if r is None:
                continue
            f = aggregate(mos, levels, t["y0"], t["y1"], t["x0"], t["x1"])
            rep.append(dict(tile_id=t["tile_id"], replay_equal=L.decoded_hash(f, FIELDS) == r["decoded_sha256"]))
        outp = Path(a.out) if a.out else work / f"replay_{time.strftime('%Y%m%dT%H%M%S')}"
        outp.mkdir(parents=True)
        (outp / "replay_report.json").write_text(json.dumps(dict(tiles=rep, all_equal=all(r["replay_equal"] for r in rep)), indent=1), encoding="utf-8")
        print("REPLAY_DONE", sum(r["replay_equal"] for r in rep), "/", len(rep))
        return
    for t in todo:
        mt, dig = deps_for(mos, t, code)
        r = committed.get(t["tile_id"])
        if r is not None and r.get("dependency_digest") == dig:
            ok, why = L.verify_committed(work, r, FIELDS, deep=True)
            if ok:
                continue
            L.ledger_append(ledger, dict(tile_id=t["tile_id"], status="refused", reason=why))
        t0 = time.time()
        try:
            f = aggregate(mos, levels, t["y0"], t["y1"], t["x0"], t["x1"])
            s = f["f_dry"].astype(np.float64) + f["f_lake"] + f["f_ocean"]
            if float(np.abs(s - 1).max()) > 2e-6:
                raise RuntimeError("fraction closure")
            meta = dict(tile=t, grid=GRID, dependency_digest=dig, master_tiles=mt, code=code, created=str(date.today()))
            rec = L.write_tile(work, t["tile_id"], f, meta, FIELDS)
            rows = np.arange(t["y0"], t["y1"])
            ar = L.row_area_km2(GRID, rows)[:, None]
            rec.update(dependency_digest=dig, seconds=round(time.time() - t0, 2), master_tiles=mt,
                       stats=dict(area_km2=float(ar.sum() * (t["x1"] - t["x0"])), dry_km2=float((f["f_dry"] * ar).sum()),
                                  lake_km2=float((f["f_lake"] * ar).sum()), ocean_km2=float((f["f_ocean"] * ar).sum()),
                                  zmax=float(np.nanmax(f["zmax"])) if np.isfinite(f["zmax"]).any() else None,
                                  zmin=float(np.nanmin(f["zmin"])) if np.isfinite(f["zmin"]).any() else None))
            L.ledger_append(ledger, rec)
            print(f"{t['tile_id']} committed in {rec['seconds']} s ({len(mt)} master tiles)", flush=True)
        except Exception as ex:
            L.ledger_append(ledger, dict(tile_id=t["tile_id"], status="failed", error=repr(ex)[:500]))
            print(f"FAILED {t['tile_id']}: {ex!r}", flush=True)
    if a.finalize:
        committed = L.ledger_read(ledger)
        missing = [t["tile_id"] for t in all_tiles if t["tile_id"] not in committed]
        if missing:
            raise SystemExit(f"NOT FINALIZED: {len(missing)} tiles missing")
        out = Path(a.out)
        if out.exists():
            raise SystemExit(f"REFUSED (S7-06 guard): {out} exists")
        (out / "tiles").mkdir(parents=True)
        index, tot = [], dict(area_km2=0.0, dry_km2=0.0, lake_km2=0.0, ocean_km2=0.0)
        for t in all_tiles:
            r = committed[t["tile_id"]]
            ok, why = L.verify_committed(work, r, FIELDS, deep=True)
            if not ok:
                raise SystemExit(f"NOT FINALIZED: {t['tile_id']} {why}")
            os.replace(work / r["file"], out / "tiles" / f"{t['tile_id']}.npz")
            index.append(dict(t, file=f"tiles/{t['tile_id']}.npz", file_sha256=r["file_sha256"], decoded_sha256=r["decoded_sha256"]))
            for k in tot:
                tot[k] += r["stats"][k]
        shutil.copy2(ledger, out / "tile_ledger.jsonl")
        (out / "index.json").write_text(json.dumps(dict(grid=GRID, fields=FIELDS, tiles=index), indent=1), encoding="utf-8")
        (out / "report.json").write_text(json.dumps(dict(producer=Path(__file__).name, date=str(date.today()), master=Path(a.master).name,
                                                         totals_km2=tot, land_Msqmi_ongrid=(tot["dry_km2"] + tot["lake_km2"]) * 0.3861021585 / 1e6,
                                                         code=code), indent=1), encoding="utf-8")
        print(f"FINALIZED {out.name}")


if __name__ == "__main__":
    main()
