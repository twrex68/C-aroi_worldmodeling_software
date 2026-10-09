#!/usr/bin/env python3
"""check_stageI_independent_v1.py -- the INDEPENDENT CHECKER of the Stage I base stitch (Agent N, 2026-10-01; for the
checking agent of RUNBOOK_stageI_v1.md §CHECK; a test, not a producer: it writes one JSON report and nothing else).

    python check_stageI_independent_v1.py --manifest <manifest gen> --stitch65 <gen> --master <gen> --map32k <gen> \
        [--clip-coast <clip_coast gen> ...] [--proto-dir <agent_N/full2km>] [--partial] [--seed 7] --out <report.json>

It does NOT import the stitch library's sampler or aggregator. Each check re-derives its numbers with its own code:
  hashes      every tile file's sha256 and canonical decoded hash (name, dtype, shape, C-order bytes, the index's field
              order) against the index; field dtypes / shapes; fraction closure; z_dry NaN exactly where f_dry == 0
  totals      land per grid from the tiles with its own spherical row areas, against the 65-km report's on-grid native
              land (master <= 1e-3 relative) and the master (map <= 1e-6 relative); per-owner master land vs the native
  lakes       one water level per lake uid on the master (pixels whose water class is lake); the count of lake uids
  aggregate   N map tiles recomputed from the master by CUMULATIVE INTEGRALS (piecewise-constant integration in
              sin(lat) and lon, evaluated at the map edges -- not the producer's overlap matrices): f_dry, f_lake,
              f_ocean, z_dry; plus zmax / owner on sampled pixels by explicit slicing
  spot        sampled wholly-dry, single-owner master pixels inverse-mapped into their sheet: the master z_dry lies
              inside the [min, max] of the native dry heights in a 9 x 9 window (z_dry is a convex combination), and
              the forward map of the inverse returns the pixel centre (< 1e-6 deg)
  datums      Titha 6,500 m on the master / map summit layers; Sil floors -3,630 / -2,500 / -2,260 / -2,180 (+-3 m)
  splice      per clip-coast sheet: the completed integrity heights / cut / fill / basins / sinks are bit-identical to the
              F80 base outside the island windows; the completed partition equals the base outside the taken cells
  expected    (with --expected) the decoded hashes of Agent N's final-code smoke tiles, the 65-km arrays and the three
              completed sheets' arrays: the tracked run must reproduce them bit-for-bit (same code, deterministic)
  prototype   (with --proto-dir) the map grid against the Agent N prototype 2-km raster (F80 inputs): land totals and
              per-pixel |f_land| outside the completed islands' boxes
--partial accepts partial (smoke) indexes: totals become per-tile consistency only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
for p in (str(HERE), str(SCRIPTS)):
    if p not in sys.path:
        sys.path.append(p)
import cearoi_metric_v1 as M  # noqa: E402  (canon constants: radius, the +-84.375 band)
import cearoi_s12_sheet_geom_v3 as G3  # noqa: E402  (the geometry: it has its own null proof)

LATMAX = M.WORLD_LAT_MAX
R = M.RADIUS_KM
SHAPES = {"master": (43766, 93368), "map32k": (15360, 32768)}
KM2_TO_MI2 = 0.3861021585


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def dhash(arrs, order):
    h = hashlib.sha256()
    for k in order:
        a = np.ascontiguousarray(arrs[k])
        h.update(k.encode()); h.update(str(a.dtype).encode()); h.update(str(a.shape).encode()); h.update(a.tobytes())
    return h.hexdigest()


def steps(grid):
    H, W = SHAPES[grid]
    return 2 * LATMAX / H, 360.0 / W


def row_area(grid, rows):
    dlat, dlon = steps(grid)
    rows = np.asarray(rows, np.float64)
    return R * R * np.radians(dlon) * (np.sin(np.radians(LATMAX - rows * dlat)) - np.sin(np.radians(LATMAX - (rows + 1) * dlat)))


def load(gen, t, fields=None):
    with np.load(Path(gen) / t["file"]) as z:
        return {k: z[k] for k in (fields or [k for k in z.files if k != "_meta"])}


def index(gen):
    return json.loads((Path(gen) / "index.json").read_text(encoding="utf-8"))


# ----------------------------------------------------------------------------------------------------------- checks
def check_hashes_totals_lakes(gen, grid, sites):
    idx = index(gen)
    order = idx["fields"]
    bad, shape_bad, closure, nan_bad = [], [], 0.0, 0
    land = dry = lake = 0.0
    owner_land, lvl = {}, {}
    site_v = {k: None for k in sites}
    for t in idx["tiles"]:
        p = Path(gen) / t["file"]
        if sha256(p) != t["file_sha256"]:
            bad.append([t["tile_id"], "file sha256"]); continue
        f = load(gen, t, order)
        if dhash(f, order) != t["decoded_sha256"]:
            bad.append([t["tile_id"], "decoded hash"]); continue
        h, w = t["y1"] - t["y0"], t["x1"] - t["x0"]
        if any(v.shape != (h, w) for v in f.values()):
            shape_bad.append(t["tile_id"])
        s = f["f_dry"].astype(np.float64) + f["f_lake"] + f["f_ocean"]
        closure = max(closure, float(np.abs(s - 1).max()))
        nan_bad += int((np.isnan(f["z_dry"]) != (f["f_dry"] == 0)).sum())
        a = row_area(grid, np.arange(t["y0"], t["y1"]))[:, None]
        L_ = (f["f_dry"].astype(np.float64) + f["f_lake"]) * a
        land += float(L_.sum()); dry += float((f["f_dry"] * a).sum()); lake += float((f["f_lake"] * a).sum())
        for o in np.unique(f["owner"]):
            if o < 254:
                owner_land[int(o)] = owner_land.get(int(o), 0.0) + float(L_[f["owner"] == o].sum())
        lk = (f["water_class"] == 3) & (f["lake_uid"] > 0)
        if lk.any():
            for u in np.unique(f["lake_uid"][lk]):
                v = f["water_level"][lk & (f["lake_uid"] == u)]
                lo, hi = float(np.nanmin(v)), float(np.nanmax(v))
                a0 = lvl.get(int(u), (np.inf, -np.inf))
                lvl[int(u)] = (min(a0[0], lo), max(a0[1], hi))
        for name, (la, lo_, rad, kind) in sites.items():
            dlat, dlon = steps(grid)
            gy, gx = int((LATMAX - la) / dlat), int((lo_ % 360.0) / dlon)
            if t["y0"] - rad <= gy < t["y1"] + rad and t["x0"] - rad <= gx < t["x1"] + rad:
                ys = slice(max(t["y0"], gy - rad) - t["y0"], min(t["y1"], gy + rad + 1) - t["y0"])
                xs = slice(max(t["x0"], gx - rad) - t["x0"], min(t["x1"], gx + rad + 1) - t["x0"])
                if ys.stop > ys.start and xs.stop > xs.start:
                    arr = f["zmax" if kind == "max" else "zmin"][ys, xs]
                    if np.isfinite(arr).any():
                        v = float(np.nanmax(arr) if kind == "max" else np.nanmin(arr))
                        cur = site_v[name]
                        site_v[name] = v if cur is None else (max(cur, v) if kind == "max" else min(cur, v))
    spread = {u: hi - lo for u, (lo, hi) in lvl.items()}
    return dict(tiles=len(idx["tiles"]), bad_hash=bad, shape_bad=shape_bad, closure_maxdev=closure, z_dry_nan_mismatch=nan_bad,
                land_km2=land, dry_km2=dry, lake_km2=lake, owner_land_km2=owner_land, lake_uids=len(lvl),
                lake_level_max_spread_m=max(spread.values()) if spread else 0.0,
                lakes_with_spread_gt_1mm=[u for u, s in spread.items() if s > 1e-3], sites=site_v)


def cum_integral(F, edges_src, edges_dst, axis):
    """Integral of a piecewise-constant F (cells between consecutive edges_src, increasing) from edges_src[0] to each
    edges_dst value, along `axis`: C(e_j) by cumulative sums, then the partial cell by linear extension."""
    F = np.moveaxis(F, axis, 0)
    d = np.diff(edges_src)
    C = np.concatenate([np.zeros((1,) + F.shape[1:]), np.cumsum(F * d.reshape((-1,) + (1,) * (F.ndim - 1)), axis=0)], 0)
    j = np.clip(np.searchsorted(edges_src, edges_dst, side="right") - 1, 0, F.shape[0] - 1)
    part = (edges_dst - edges_src[j]).reshape((-1,) + (1,) * (F.ndim - 1))
    out = C[j] + F[j] * part
    return np.moveaxis(out, 0, axis)


def read_master_window(mgen, midx, r0, r1, c0, c1, fields):
    H, W = SHAPES["master"]
    cols = np.arange(c0, c1) % W
    out = {k: None for k in fields}
    by = {(t["ty"], t["tx"]): t for t in midx["tiles"]}
    for ty in range(r0 // 2048, (r1 - 1) // 2048 + 1):
        ya, yb = max(r0, ty * 2048), min(r1, (ty + 1) * 2048)
        for tx in sorted(set((cols // 2048).tolist())):
            t = by.get((ty, tx))
            if t is None:
                return None
            f = load(mgen, t, fields)
            sel = np.nonzero(cols // 2048 == tx)[0]
            for k in fields:
                if out[k] is None:
                    out[k] = np.empty((r1 - r0, c1 - c0), f[k].dtype)
                out[k][ya - r0:yb - r0, sel] = f[k][ya - ty * 2048:yb - ty * 2048][:, cols[sel] - tx * 2048]
    return out


def check_aggregate(mgen, kgen, n_tiles, n_px, rng):
    midx, kidx = index(mgen), index(kgen)
    dM, dMl = steps("master")
    dK, dKl = steps("map32k")
    res = []
    cand = list(kidx["tiles"])
    rng.shuffle(cand)
    for t in cand:
        if len(res) >= n_tiles:
            break
        Y0, Y1, X0, X1 = t["y0"], t["y1"], t["x0"], t["x1"]
        r0 = int(np.floor(Y0 * dK / dM)); r1 = min(SHAPES["master"][0], int(np.ceil(Y1 * dK / dM)) + 1)
        c0 = int(np.floor(X0 * dKl / dMl)); c1 = int(np.ceil(X1 * dKl / dMl)) + 1
        m = read_master_window(mgen, midx, r0, r1, c0, c1, ["f_dry", "f_lake", "f_ocean", "z_dry", "zmax", "owner"])
        if m is None:
            continue
        k = load(kgen, t, ["f_dry", "f_lake", "f_ocean", "z_dry", "zmax", "owner"])
        # edges: rows in u = -sin(lat) (increasing), cols in lon (degrees)
        u_src = -np.sin(np.radians(LATMAX - np.arange(r0, r1 + 1) * dM))
        u_dst = -np.sin(np.radians(LATMAX - np.arange(Y0, Y1 + 1) * dK))
        l_src = np.arange(c0, c1 + 1) * dMl
        l_dst = np.arange(X0, X1 + 1) * dKl

        def integ(F):
            A = cum_integral(F.astype(np.float64), u_src, u_dst, 0)
            A = np.diff(A, axis=0)
            B = cum_integral(A, l_src, l_dst, 1)
            return np.diff(B, axis=1)
        area = integ(np.ones(m["f_dry"].shape))
        fd = integ(m["f_dry"]) / area
        fl = integ(m["f_lake"]) / area
        fo = integ(m["f_ocean"]) / area
        ds = integ(m["f_dry"])
        zd = np.where(ds > 0, integ(np.nan_to_num(m["z_dry"].astype(np.float64)) * m["f_dry"]) / np.where(ds > 0, ds, 1), np.nan)
        dz = np.abs(zd - k["z_dry"])
        both = np.isfinite(zd) & np.isfinite(k["z_dry"])
        # sampled pixels: zmax and owner by explicit slicing of the overlapping master pixels
        py = rng.integers(0, Y1 - Y0, n_px); px = rng.integers(0, X1 - X0, n_px)
        zbad = obad = 0
        for yy, xx in zip(py, px):
            a, b = (Y0 + yy) * dK, (Y0 + yy + 1) * dK
            ra, rb = int(np.floor(a / dM)) - r0, int(np.ceil(b / dM)) - r0
            a, b = (X0 + xx) * dKl, (X0 + xx + 1) * dKl
            ca, cb = int(np.floor(a / dMl)) - c0, int(np.ceil(b / dMl)) - c0
            blk = m["zmax"][ra:rb, ca:cb]
            ref = float(np.nanmax(blk)) if np.isfinite(blk).any() else np.nan
            got = float(k["zmax"][yy, xx])
            if not ((np.isnan(ref) and np.isnan(got)) or ref == got):
                zbad += 1
            own = set(np.unique(m["owner"][ra:rb, ca:cb]).tolist())
            if int(k["owner"][yy, xx]) not in own:
                obad += 1
        res.append(dict(tile_id=t["tile_id"], land_share=float((k["f_dry"] + k["f_lake"]).mean()),
                        f_dry_maxabs=float(np.abs(fd - k["f_dry"]).max()), f_lake_maxabs=float(np.abs(fl - k["f_lake"]).max()),
                        f_ocean_maxabs=float(np.abs(fo - k["f_ocean"]).max()),
                        z_dry_maxabs_m=float(dz[both].max()) if both.any() else 0.0,
                        z_dry_nan_pattern_differs=int((np.isfinite(zd) != np.isfinite(k["z_dry"])).sum()),
                        zmax_sample_mismatch=zbad, owner_sample_not_in_overlap=obad, samples=int(n_px)))
    ok = bool(res) and all(r["f_dry_maxabs"] <= 1e-6 and r["f_lake_maxabs"] <= 1e-6 and r["f_ocean_maxabs"] <= 1e-6
                           and r["z_dry_maxabs_m"] <= 0.01 and r["zmax_sample_mismatch"] == 0 and r["owner_sample_not_in_overlap"] == 0
                           for r in res)
    return dict(pass_=ok, tiles=res, note="z_dry NaN-pattern differences are reported, not gated (pixels whose dry share "
                                          "is float dust: the producer zeroes f32 fractions < 1e-9)")


def check_spot(man, mgen, n_tiles, n_px, rng):
    midx = index(mgen)
    srcs = {e["owner_code"]: e for e in man["sources"]}
    geos, Z, P = {}, {}, {}
    dM, dMl = steps("master")
    out = dict(checked=0, outside_range=0, roundtrip_max_deg=0.0, not_dry_nearest=0, per_owner={}, examples=[])
    tiles = list(midx["tiles"])
    rng.shuffle(tiles)
    for t in tiles[:n_tiles]:
        f = load(mgen, t, ["f_dry", "z_dry", "owner", "valid"])
        cand = np.argwhere((f["f_dry"] >= 0.999) & (f["owner"] < 254) & ((f["valid"] & 8) == 0))
        if cand.size == 0:
            continue
        pick = cand[rng.choice(len(cand), min(n_px, len(cand)), replace=False)]
        for yy, xx in pick:
            o = int(f["owner"][yy, xx])
            e = srcs[o]
            s = e["slug"]
            if s not in geos:
                geos[s] = G3.sheet_geom(s)
                Z[s] = np.load(e["heights"]["path"], mmap_mode="r")
                with np.load(e["partition"]["path"]) as pz:
                    P[s] = (pz["cls"], pz["land_final"].astype(bool), pz["foreign"].astype(bool) if "foreign" in pz.files else None)
            g = geos[s]
            la = LATMAX - (t["y0"] + yy + 0.5) * dM
            lo = (t["x0"] + xx + 0.5) * dMl
            cy, cx = g.inverse(np.array([la]), np.array([lo]))
            la2, lo2, _ = g.forward_cells(cy, cx)
            out["roundtrip_max_deg"] = max(out["roundtrip_max_deg"], float(abs(la2[0] - la)),
                                           float(abs(((lo2[0] - lo + 180) % 360) - 180)))
            iy, ix = int(round(cy[0])), int(round(cx[0]))
            cls, land, foreign = P[s]
            H, W = cls.shape
            ya, yb, xa, xb = max(0, iy - 4), min(H, iy + 5), max(0, ix - 4), min(W, ix + 5)
            dry = land[ya:yb, xa:xb] & (cls[ya:yb, xa:xb] >= 4)
            if foreign is not None:
                dry &= ~foreign[ya:yb, xa:xb]
            zz = np.asarray(Z[s][ya:yb, xa:xb], np.float64)[dry]
            v = float(f["z_dry"][yy, xx])
            out["checked"] += 1
            po = out["per_owner"].setdefault(s, dict(checked=0, outside=0))
            po["checked"] += 1
            if 0 <= iy < H and 0 <= ix < W and not (land[iy, ix] and cls[iy, ix] >= 4):
                out["not_dry_nearest"] += 1
            if zz.size == 0 or not (zz.min() - 0.01 <= v <= zz.max() + 0.01):
                out["outside_range"] += 1
                po["outside"] += 1
                if len(out["examples"]) < 10:
                    out["examples"].append(dict(tile=t["tile_id"], px=[int(yy), int(xx)], owner=s, z=v,
                                                native_min=float(zz.min()) if zz.size else None,
                                                native_max=float(zz.max()) if zz.size else None))
    out["pass_"] = bool(out["checked"] > 0 and out["outside_range"] == 0 and out["roundtrip_max_deg"] < 1e-6)
    out["note"] = "not_dry_nearest is reported (a wholly-dry master pixel may sit next to a native coast cell), not gated"
    return out


def check_splice(man, clip_dirs):
    rows = []
    by = {e["slug"]: e for e in man["sources"]}
    for cd in clip_dirs:
        cd = Path(cd)
        rep = json.loads((cd / "report.json").read_text(encoding="utf-8"))
        s = rep["slug"]
        base_h = Path(rep["inputs"]["heights"]["path"])
        if not base_h.is_absolute():
            base_h = (SCRIPTS / base_h).resolve()
        base_dir = base_h.parent
        cc_dir = Path(by[s]["heights"]["path"]).parent
        win = np.zeros(np.load(base_h, mmap_mode="r").shape, bool)
        for w in rep["windows"]:
            (y0, x0), (h, w_) = w["origin"], w["shape"]
            win[y0:y0 + h, x0:x0 + w_] = True
        r = dict(slug=s, base=str(base_dir), completed=str(cc_dir), window_cells=int(win.sum()), arrays={})
        for nm in ("elev_integrity", "integrity_cut", "integrity_fill", "integrity_basins", "integrity_sinks"):
            a = np.load(base_dir / f"{s}_{nm}.npy", mmap_mode="r")
            b = np.load(cc_dir / f"{s}_{nm}.npy", mmap_mode="r")
            if a.shape != b.shape or a.dtype != b.dtype:
                r["arrays"][nm] = dict(equal_outside=False, why=f"{a.shape}/{a.dtype} vs {b.shape}/{b.dtype}")
                continue
            eq = np.asarray(a)[~win] == np.asarray(b)[~win]
            if a.dtype.kind == "f":
                eq |= np.isnan(np.asarray(a)[~win]) & np.isnan(np.asarray(b)[~win])
            r["arrays"][nm] = dict(equal_outside=bool(eq.all()), cells_changed_inside=int((np.asarray(a)[win] != np.asarray(b)[win]).sum()))
        taken = np.load(cd / f"{s}_clipcoast_taken.npy").astype(bool)
        with np.load(rep["inputs"]["partition"]["path"]) as pa, np.load(by[s]["partition"]["path"]) as pb:
            r["partition_equal_outside_taken"] = {k: bool(np.array_equal(pa[k][~taken], pb[k][~taken]))
                                                  for k in ("cls", "lake_id", "valley_id", "corridor_id", "land_final")}
            r["partition_taken_now_sea"] = bool((pb["cls"][taken] == 0).all())
        r["pass_"] = all(v["equal_outside"] for v in r["arrays"].values()) and all(r["partition_equal_outside_taken"].values()) \
            and r["partition_taken_now_sea"]
        rows.append(r)
    return dict(pass_=all(r["pass_"] for r in rows) if rows else None, sheets=rows)


def check_prototype(kgen, proto, clip_dirs):
    kidx = index(kgen)
    pf = np.load(Path(proto) / "f_land.npy", mmap_mode="r")
    dK, dKl = steps("map32k")
    boxes = []
    for cd in clip_dirs:
        rep = json.loads((Path(cd) / "report.json").read_text(encoding="utf-8"))
        g = G3.sheet_geom(rep["slug"])
        for i in rep["islands"]:
            y0, y1, x0, x1 = i["box"]
            la, lo, _ = g.forward_cells(np.array([y0, y0, y1, y1], float), np.array([x0, x1, x0, x1], float))
            boxes.append((int((LATMAX - la.max()) / dK) - 3, int((LATMAX - la.min()) / dK) + 4, int(lo.min() / dKl) - 3, int(lo.max() / dKl) + 4))
    an = ao = 0.0
    d = []
    for t in kidx["tiles"]:
        f = load(kgen, t, ["f_dry", "f_lake"])
        P = np.asarray(pf[t["y0"]:t["y1"], t["x0"]:t["x1"]], np.float64)
        a = row_area("map32k", np.arange(t["y0"], t["y1"]))[:, None]
        fl = f["f_dry"].astype(np.float64) + f["f_lake"]
        mask = np.ones(fl.shape, bool)
        for (y0, y1, x0, x1) in boxes:
            ya, yb = max(y0, t["y0"]), min(y1, t["y1"]); xa, xb = max(x0, t["x0"]), min(x1, t["x1"])
            if yb > ya and xb > xa:
                mask[ya - t["y0"]:yb - t["y0"], xa - t["x0"]:xb - t["x0"]] = False
        an += float((fl * a)[mask].sum()); ao += float((P * a)[mask].sum())
        d.append(np.abs(fl - P)[mask][::11])
    d = np.concatenate(d) if d else np.zeros(1)
    return dict(tiles=len(kidx["tiles"]), land_km2_outside_boxes=an, prototype_land_km2_outside_boxes=ao,
                rel=an / ao - 1 if ao else None, f_land_absdiff_p50=float(np.percentile(d, 50)),
                f_land_absdiff_p99=float(np.percentile(d, 99)), f_land_absdiff_max=float(d.max()),
                pass_=bool(ao > 0 and abs(an / ao - 1) <= 1e-4 and np.percentile(d, 99) <= 0.02),
                note="the prototype sampled the natives at 2 km directly; the producer aggregates the master exactly -- "
                     "equivalent reductions, not bit-equal; outside the completed islands' boxes only; every 11th pixel")


def check_expected(man, s65, mgen, kgen, exp_path):
    """The tracked run against Agent N's final-code smoke (same code, deterministic producers): decoded hashes of the
    smoke's master / map tiles, the 65-km arrays, and the three completed sheets' arrays (.npy file bytes are
    deterministic; .npz containers carry timestamps, so their ARRAYS are compared)."""
    exp = json.loads(Path(exp_path).read_text(encoding="utf-8"))
    res = dict(master_tiles_mismatch=[], map_tiles_mismatch=[], stitch65_mismatch=[], clip_coast={})
    for key, gen, name in (("master_tiles", mgen, "master_tiles_mismatch"), ("map32k_tiles", kgen, "map_tiles_mismatch")):
        by = {t["tile_id"]: t["decoded_sha256"] for t in index(gen)["tiles"]}
        for tid, h in exp[key].items():
            if tid in by and by[tid] != h:
                res[name].append(tid)
        res[name.replace("mismatch", "compared")] = sum(1 for tid in exp[key] if tid in by)
    for f, arrs in exp["stitch65_arrays"].items():
        with np.load(Path(s65) / f) as z:
            for k, h in arrs.items():
                if k not in z.files or dhash({k: z[k]}, [k]) != h:
                    res["stitch65_mismatch"].append(f"{f}:{k}")
    cc = check_expected_cc(man, exp_path)
    res["clip_coast"] = cc["sheets"]
    res["pass_"] = (not res["master_tiles_mismatch"] and not res["map_tiles_mismatch"] and not res["stitch65_mismatch"]
                    and cc["pass_"])
    return res


def check_expected_cc(man, exp_path):
    """The three completed sheets (the manifest's sources) against the t4 smoke arrays: the integrity .npy file bytes and
    the partition arrays. Needs only the manifest: run it right after step B, before the long steps."""
    exp = json.loads(Path(exp_path).read_text(encoding="utf-8"))
    by = {e["slug"]: e for e in man["sources"]}
    out = {}
    for s, d in exp["clip_coast_t4"].items():
        r = {}
        idir = Path(by[s]["heights"]["path"]).parent
        for nm in ("elev_integrity", "integrity_cut", "integrity_fill", "integrity_basins", "integrity_sinks"):
            r[nm] = sha256(idir / f"{s}_{nm}.npy") == d[f"integrity_{nm}_npy_sha256"]
        with np.load(by[s]["partition"]["path"]) as z:
            r["partition_arrays"] = all(k in z.files and dhash({k: z[k]}, [k]) == h for k, h in d["partition_arrays"].items())
        out[s] = r
    return dict(pass_=all(all(v.values()) for v in out.values()), sheets=out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--expected", default=None, help="expected_stageI_smoke_v1.json (Agent N's final-code smoke)")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--stitch65", default=None, help="needed by hashes / datums / expected")
    ap.add_argument("--master", default=None, help="needed by hashes / datums / aggregate / spot / expected")
    ap.add_argument("--map32k", default=None, help="needed by hashes / datums / aggregate / expected / prototype")
    ap.add_argument("--clip-coast", action="append", default=[])
    ap.add_argument("--proto-dir", default=None)
    ap.add_argument("--partial", action="store_true")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--map-tiles", type=int, default=4)
    ap.add_argument("--spot-tiles", type=int, default=12)
    ap.add_argument("--spot-px", type=int, default=300)
    ap.add_argument("--checks", default="hashes,aggregate,spot,datums,splice,expected,prototype")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if Path(a.out).exists():
        raise SystemExit(f"REFUSED: {a.out} exists")
    t0 = time.time()
    rng = np.random.default_rng(a.seed)
    want = set(a.checks.split(","))
    man = json.loads((Path(a.manifest) / "stitch_input_manifest.json").read_text(encoding="utf-8"))
    need = dict(hashes=("stitch65", "master", "map32k"), datums=("stitch65", "master", "map32k"), aggregate=("master", "map32k"),
                spot=("master",), expected=("stitch65", "master", "map32k"), prototype=("map32k",))
    for c in want:
        miss = [n for n in need.get(c, ()) if getattr(a, n) is None]
        if miss:
            raise SystemExit(f"REFUSED: check '{c}' needs --{' --'.join(miss)}")
    out = dict(checker=Path(__file__).name, date=time.strftime("%Y-%m-%d %H:%M"), partial=a.partial, seed=a.seed,
               inputs=dict(manifest=a.manifest, stitch65=a.stitch65, master=a.master, map32k=a.map32k, clip_coast=a.clip_coast))
    G = {}
    # the datum sites (the native positions recorded by the connectivity ledger v2: Titha's summit cell, the four Sil floors)
    sites = {"titha": (-7.67212821537349, 13.585345731468323, 3, "max"),
             "sil_0": (45.74887422147014, 81.50052584134615, 3, "min"), "sil_1": (44.61030185866533, 79.74045973557692, 3, "min"),
             "sil_2": (47.291456132366974, 81.59899107803254, 3, "min"), "sil_3": (44.74497170802934, 83.45752242048816, 3, "min")}
    if "hashes" in want or "datums" in want:
        rep65 = json.loads((Path(a.stitch65) / "report.json").read_text(encoding="utf-8"))
        rel = json.loads((Path(a.stitch65) / "relief_set.json").read_text(encoding="utf-8"))
        print("scanning the master ...", flush=True)
        sm = check_hashes_totals_lakes(a.master, "master", sites)
        print(f"   {time.time() - t0:.0f} s; scanning the map ...", flush=True)
        sk = check_hashes_totals_lakes(a.map32k, "map32k", {"titha": sites["titha"]})
        native = rep65["areas"]["ongrid_land_km2"]
        full = sm["tiles"] == 1012 and sk["tiles"] == 128
        per_src = rel["per_source"]
        own_rel = {}
        for e in man["sources"]:
            v = sm["owner_land_km2"].get(e["owner_code"])
            if v is not None and per_src[e["slug"]]["ongrid_km2"]:
                own_rel[e["slug"]] = v / per_src[e["slug"]]["ongrid_km2"] - 1
        G["hashes"] = dict(pass_=not sm["bad_hash"] and not sk["bad_hash"] and not sm["shape_bad"] and not sk["shape_bad"]
                           and sm["closure_maxdev"] <= 2e-6 and sk["closure_maxdev"] <= 2e-6
                           and sm["z_dry_nan_mismatch"] == 0 and sk["z_dry_nan_mismatch"] == 0 and (full or a.partial),
                           master={k: v for k, v in sm.items() if k != "owner_land_km2"}, map32k={k: v for k, v in sk.items() if k != "owner_land_km2"})
        G["totals"] = dict(pass_=(None if not full else bool(abs(sm["land_km2"] / native - 1) <= 1e-3 and abs(sk["land_km2"] / sm["land_km2"] - 1) <= 1e-6
                                                            and all(abs(v) <= 2e-3 for v in own_rel.values()))),
                           native_ongrid_km2=native, master_km2=sm["land_km2"], map_km2=sk["land_km2"],
                           master_rel=sm["land_km2"] / native - 1, map_rel_vs_master=sk["land_km2"] / sm["land_km2"] - 1 if sm["land_km2"] else None,
                           per_owner_master_rel=own_rel,
                           total_with_caps_Msqmi=(sm["land_km2"] + rep65["areas"]["north_cap_land_km2"] + rep65["areas"]["south_cap_land_km2"]) * KM2_TO_MI2 / 1e6,
                           note="per-owner rel <= 2e-3: ownership is the area-dominant source per pixel, so a few coast pixels move between owners")
        G["lakes"] = dict(pass_=sm["lake_level_max_spread_m"] <= 1e-3, lake_uids_master=sm["lake_uids"],
                          max_level_spread_m=sm["lake_level_max_spread_m"], lakes_with_spread=sm["lakes_with_spread_gt_1mm"],
                          note="41 lake bodies in the ledger; the master's uid count can differ where a channel or a sub-pixel lake carries no lake-class pixel")
        canon = {"sil_0": -3630.0, "sil_1": -2500.0, "sil_2": -2260.0, "sil_3": -2180.0}
        dat = dict(titha_master=sm["sites"]["titha"], titha_map=sk["sites"]["titha"],
                   sil_master={k: sm["sites"][k] for k in canon})
        conds = [dat["titha_master"] == 6500.0 if dat["titha_master"] is not None else None,
                 dat["titha_map"] == 6500.0 if dat["titha_map"] is not None else None]
        conds += [abs(sm["sites"][k] - c) <= 3.0 if sm["sites"][k] is not None else None for k, c in canon.items()]
        dat["pass_"] = False if any(c is False for c in conds) else (None if any(c is None for c in conds) else True)
        G["datums"] = dat
    if "aggregate" in want:
        print(f"   {time.time() - t0:.0f} s; aggregation recompute ...", flush=True)
        G["aggregate"] = check_aggregate(a.master, a.map32k, a.map_tiles, 400, rng)
    if "spot" in want:
        print(f"   {time.time() - t0:.0f} s; spot checks against the natives ...", flush=True)
        G["spot"] = check_spot(man, a.master, a.spot_tiles, a.spot_px, rng)
    if "splice" in want and a.clip_coast:
        print(f"   {time.time() - t0:.0f} s; splice ...", flush=True)
        G["splice"] = check_splice(man, a.clip_coast)
    if "expected_cc" in want and a.expected:
        G["expected_cc"] = check_expected_cc(man, a.expected)
    if "expected" in want and a.expected:
        print(f"   {time.time() - t0:.0f} s; against the smoke's expected hashes ...", flush=True)
        G["expected"] = check_expected(man, a.stitch65, a.master, a.map32k, a.expected)
    if "prototype" in want and a.proto_dir:
        print(f"   {time.time() - t0:.0f} s; prototype ...", flush=True)
        G["prototype"] = check_prototype(a.map32k, a.proto_dir, a.clip_coast)
    out["gates"] = {k: v.get("pass_") for k, v in G.items()}
    out["checks"] = G
    out["seconds"] = round(time.time() - t0, 1)
    Path(a.out).write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    print(f"CHECK_DONE {out['gates']}  ({out['seconds']} s)")


if __name__ == "__main__":
    main()
