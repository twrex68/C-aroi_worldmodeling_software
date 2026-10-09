#!/usr/bin/env python3
"""c1_world_master_v1.py -- the BASE STITCH on R51-5's DETAILED MASTER layout: 93,368 x 43,766 (~707 m), 2,048-px cores,
46 x 22 = 1,012 tiles (stitch_plan_v1), land / water layers for the bathymetry stage (R114-7, R114-10) (Agent N,
2026-10-01; PROPOSED for installation in v3_new_world/modeling/scripts/).

    python c1_world_master_v1.py --manifest <world_stitch_manifest dir> --work <scratch work root> --out <new rf1 dir>
        [--tiles all | pilot | ID,ID,... | rows:A-B] [--subdivide K] [--finalize] [--replay] [--max-minutes N]

Per tile (cearoi_world_stitch_lib_v1.sample_block; field_schema.json): f_dry, f_lake, f_ocean (closure exact), z_dry,
zmax, zmin, water_level, owner, water_class, lake_uid, valid, coast. The ocean BED is not generated here (R114-7): the
structural bed v7 is a manifest REFERENCE with its coarse status, not a field (a 65-km bed resampled to 707 m would look
like bathymetry and is not; the marine stage realises it against these coasts).

EXECUTION (WORLD_STITCH_INSTRUCTIONS §5): one tile at a time in deterministic row-band order; each tile computed with a
1-px halo, written to a NEW attempt path, flushed + fsynced, read back, its canonical decoded-data hash compared, then
committed by atomic rename and a ledger line (work/tile_ledger.jsonl). A committed tile is reused ONLY when its ledger
record's dependency digest equals tile_dependencies.json's AND the code digest is unchanged AND its file sha256 and
decoded hash re-verify; otherwise it is refused (moved to work/rejected/) and recomputed. Interrupted / failed attempts stay
in work/attempts/ (never adopted). --subdivide K computes each core as K x K sub-blocks (the stability proof: identical
bits). --finalize (all tiles committed and verified) moves the tiles into --out with index.json, the ledger, the contracts
and report.json; nothing is written under --out before that. --replay recomputes every committed tile in THIS process
(run it as a separate tracked process) and compares the decoded arrays bit-for-bit (the silent-corruption rule, §10).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np

import cearoi_world_stitch_lib_v1 as L

GRID = "master"
FIELDS = [f for f, _ in L.MASTER_FIELDS]
PILOT = {   # the representative pilot (WORLD_STITCH_INSTRUCTIONS §11.3; the coordinator's list): resolved to tile ids
    "rotated_edge_maris_south_frame": (53.4, 132.0), "great_lake_islands_lp_carrand": (52.645, 65.466),
    "minith_throat": (-11.09, 60.2), "fjord_coast_lp": (72.3, 96.6), "titha": (-7.67, 13.58),
    "polnaria": (-80.0, 200.0), "seam_0_360_polnaria_east": (-83.0, 0.5), "seam_0_360_polnaria_west": (-83.0, 359.5),
}


def tile_at(lat, lon):
    g = L.GRIDS[GRID]
    y = int((L.LAT_MAX - lat) / g["dlat"])
    x = int((lon % 360.0) / g["dlon"])
    for t in L.tiles(GRID):
        if t["y0"] <= y < t["y1"] and t["x0"] <= x < t["x1"]:
            return t
    raise ValueError((lat, lon))


def select_tiles(spec, all_tiles):
    if spec == "all":
        return all_tiles
    if spec == "pilot":
        ids = []
        for k, (la, lo) in PILOT.items():
            t = tile_at(la, lo)
            if t["tile_id"] not in ids:
                ids.append(t["tile_id"])
        return [t for t in all_tiles if t["tile_id"] in ids]
    if spec.startswith("rows:"):
        a, b = (int(v) for v in spec[5:].split("-"))
        return [t for t in all_tiles if a <= t["ty"] <= b]
    want = set(spec.split(","))
    return [t for t in all_tiles if t["tile_id"] in want]


def compute_tile(t, sources, subdivide=1):
    """The tile's core fields; with K > 1 the core is computed as K x K independent sub-blocks and assembled."""
    h, w = t["y1"] - t["y0"], t["x1"] - t["x0"]
    if subdivide <= 1:
        return L.sample_block(GRID, t["y0"], t["y1"], t["x0"], t["x1"], sources)
    fields = None
    diag = dict(timing={}, land_from_2plus_sources_px=0, land_overflow_px=0)
    ys = np.linspace(0, h, subdivide + 1).astype(int)
    xs = np.linspace(0, w, subdivide + 1).astype(int)
    for i in range(subdivide):
        for j in range(subdivide):
            f, d = L.sample_block(GRID, t["y0"] + ys[i], t["y0"] + ys[i + 1], t["x0"] + xs[j], t["x0"] + xs[j + 1], sources)
            if fields is None:
                fields = {k: np.empty((h, w), v.dtype) for k, v in f.items()}
            for k, v in f.items():
                fields[k][ys[i]:ys[i + 1], xs[j]:xs[j + 1]] = v
            diag["land_from_2plus_sources_px"] += d["land_from_2plus_sources_px"]
            diag["land_overflow_px"] += d["land_overflow_px"]
    return fields, diag


def tile_gates(t, f):
    s = f["f_dry"].astype(np.float64) + f["f_lake"] + f["f_ocean"]
    return dict(fraction_closure_maxdev=float(np.abs(s - 1.0).max()),
                fractions_in_range=bool((f["f_dry"] >= 0).all() and (f["f_lake"] >= 0).all() and (f["f_ocean"] >= 0).all()
                                        and (f["f_dry"] <= 1).all() and (f["f_lake"] <= 1).all() and (f["f_ocean"] <= 1).all()),
                z_dry_nan_iff_no_dry=bool(np.array_equal(np.isnan(f["z_dry"]), f["f_dry"] <= 1e-9) or
                                          not (np.isnan(f["z_dry"]) & (f["f_dry"] > 1e-6)).any()),
                no_inf=bool(not np.isinf(f["z_dry"]).any() and not np.isinf(f["water_level"]).any()),
                shape_ok=all(v.shape == (t["y1"] - t["y0"], t["x1"] - t["x0"]) for v in f.values()))


def tile_stats(t, f):
    rows = np.arange(t["y0"], t["y1"])
    a = L.row_area_km2(GRID, rows)[:, None]
    return dict(area_km2=float(a.sum() * (t["x1"] - t["x0"])), dry_km2=float((f["f_dry"] * a).sum()),
                lake_km2=float((f["f_lake"] * a).sum()), ocean_km2=float((f["f_ocean"] * a).sum()),
                zmax=float(np.nanmax(f["zmax"])) if np.isfinite(f["zmax"]).any() else None,
                zmin=float(np.nanmin(f["zmin"])) if np.isfinite(f["zmin"]).any() else None,
                owners={int(k): int(v) for k, v in zip(*np.unique(f["owner"], return_counts=True))})


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--tiles", default="all")
    ap.add_argument("--subdivide", type=int, default=1)
    ap.add_argument("--finalize", action="store_true")
    ap.add_argument("--replay", action="store_true")
    ap.add_argument("--max-minutes", type=float, default=None, help="stop cleanly after this long (resume by rerunning)")
    ap.add_argument("--no-verify-sources", action="store_true", help="(tests) skip re-hashing the sources")
    a = ap.parse_args()
    mdir = Path(a.manifest)
    man = json.loads((mdir / "stitch_input_manifest.json").read_text(encoding="utf-8"))
    deps = json.loads((mdir / "tile_dependencies.json").read_text(encoding="utf-8"))[GRID]
    deps_by = {d["tile_id"]: d for d in deps}
    here = Path(L.__file__).resolve().parent
    code_now = {f: L.sha256(here / f) for f in man["code"]}
    if code_now != man["code"]:
        raise SystemExit(f"REFUSED: the code differs from the manifest's code digest (re-freeze the manifest): "
                         f"{[k for k in code_now if code_now[k] != man['code'].get(k)]}")
    work = Path(a.work)
    work.mkdir(parents=True, exist_ok=True)
    ledger = work / "tile_ledger.jsonl"
    all_tiles = L.tiles(GRID)
    todo = select_tiles(a.tiles, all_tiles)
    t_start = time.time()
    committed = L.ledger_read(ledger)
    if a.replay:
        rep = []
        srcs = L.load_sources(man, verify=not a.no_verify_sources)
        for t in todo:
            r = committed.get(t["tile_id"])
            if r is None:
                rep.append(dict(tile_id=t["tile_id"], replay="not committed"))
                continue
            ss = [s for s in srcs if s.slug in deps_by[t["tile_id"]]["sources"]]
            f, _ = compute_tile(t, ss, a.subdivide)
            dh = L.decoded_hash(f, FIELDS)
            rep.append(dict(tile_id=t["tile_id"], replay_equal=dh == r["decoded_sha256"], decoded_sha256=dh))
            print(f"replay {t['tile_id']}: {'EQUAL' if dh == r['decoded_sha256'] else 'DIFFERENT'}", flush=True)
        outp = Path(a.out) if a.out else work / f"replay_{time.strftime('%Y%m%dT%H%M%S')}"
        outp.mkdir(parents=True, exist_ok=False)
        (outp / "replay_report.json").write_text(json.dumps(dict(tiles=rep, all_equal=all(r.get("replay_equal") for r in rep)),
                                                            indent=1), encoding="utf-8")
        print("REPLAY_DONE", sum(1 for r in rep if r.get("replay_equal")), "/", len(rep))
        return
    srcs = None
    n_done = n_reused = 0
    for t in todo:
        tid = t["tile_id"]
        dep = deps_by[tid]
        r = committed.get(tid)
        if r is not None and r.get("dependency_digest") == dep["dependency_digest"]:
            ok, why = L.verify_committed(work, r, FIELDS, deep=True)
            if ok:
                n_reused += 1
                continue
            rej = work / "rejected"
            rej.mkdir(exist_ok=True)
            p = work / r["file"]
            if p.exists():
                os.replace(p, rej / f"{tid}__{time.strftime('%Y%m%dT%H%M%S')}.npz")
            L.ledger_append(ledger, dict(tile_id=tid, status="refused", reason=why))
            print(f"REFUSED committed {tid}: {why}; recomputing", flush=True)
        if a.max_minutes and (time.time() - t_start) / 60.0 > a.max_minutes:
            print(f"STOP after {a.max_minutes} min (resume by rerunning)", flush=True)
            break
        if srcs is None:
            srcs = L.load_sources(man, verify=not a.no_verify_sources)
        ss = [s for s in srcs if s.slug in dep["sources"]]
        t0 = time.time()
        try:
            f, diag = compute_tile(t, ss, a.subdivide)
            g = tile_gates(t, f)
            if not (g["fraction_closure_maxdev"] <= 2e-6 and g["fractions_in_range"] and g["no_inf"] and g["shape_ok"]):
                raise RuntimeError(f"tile gates failed {g}")
            meta = dict(tile=t, grid=GRID, dependency_digest=dep["dependency_digest"], code=code_now,
                        sources=[s.slug for s in ss], lib=L.LIB_VERSION, fields=FIELDS, created=str(date.today()))
            rec = L.write_tile(work, tid, f, meta, FIELDS)
            rec.update(dependency_digest=dep["dependency_digest"], seconds=round(time.time() - t0, 2), gates=g,
                       stats=tile_stats(t, f), diag=diag, sources=[s.slug for s in ss], subdivide=a.subdivide)
            L.ledger_append(ledger, rec)
            n_done += 1
            print(f"{tid} committed in {rec['seconds']} s ({len(ss)} sources, {rec['bytes'] / 1e6:.1f} MB) "
                  f"2+src {diag['land_from_2plus_sources_px']}", flush=True)
        except Exception as ex:  # preserved, recorded, the run continues with the next tile
            L.ledger_append(ledger, dict(tile_id=tid, status="failed", error=repr(ex)[:500], seconds=round(time.time() - t0, 2)))
            print(f"FAILED {tid}: {ex!r}", flush=True)
    print(f"computed {n_done}, reused {n_reused}, requested {len(todo)}", flush=True)
    if a.finalize:
        committed = L.ledger_read(ledger)
        missing = [t["tile_id"] for t in all_tiles if t["tile_id"] not in committed]
        if missing:
            raise SystemExit(f"NOT FINALIZED: {len(missing)} tiles not committed (first {missing[:5]})")
        out = Path(a.out)
        if out.exists():
            raise SystemExit(f"REFUSED (S7-06 guard): {out} exists")
        bad = []
        for t in all_tiles:
            r = committed[t["tile_id"]]
            ok, why = L.verify_committed(work, r, FIELDS, deep=True)
            if not ok or r["dependency_digest"] != deps_by[t["tile_id"]]["dependency_digest"]:
                bad.append((t["tile_id"], why))
        if bad:
            raise SystemExit(f"NOT FINALIZED: {len(bad)} tiles fail verification {bad[:5]}")
        (out / "tiles").mkdir(parents=True)
        index = []
        tot = dict(area_km2=0.0, dry_km2=0.0, lake_km2=0.0, ocean_km2=0.0)
        for t in all_tiles:
            r = committed[t["tile_id"]]
            src = work / r["file"]
            dst = out / "tiles" / f"{t['tile_id']}.npz"
            os.replace(src, dst)
            index.append(dict(t, file=f"tiles/{t['tile_id']}.npz", file_sha256=r["file_sha256"],
                              decoded_sha256=r["decoded_sha256"], bytes=r["bytes"], sources=r["sources"]))
            for k in tot:
                tot[k] += r["stats"][k]
        shutil.copy2(ledger, out / "tile_ledger.jsonl")
        for fn in ("stitch_input_manifest.json", "grid_and_datum.json", "source_ownership.json", "field_schema.json",
                   "resampling_contract.json", "tile_dependencies.json"):
            shutil.copy2(mdir / fn, out / fn)
        (out / "index.json").write_text(json.dumps(dict(grid=GRID, fields=FIELDS, tiles=index), indent=1), encoding="utf-8")
        planet = 4 * np.pi * L.M.RADIUS_KM ** 2
        rep = dict(producer=Path(__file__).name, date=str(date.today()), grid=GRID, shape=[L.GRIDS[GRID]["H"], L.GRIDS[GRID]["W"]],
                   tiles=len(index), totals_km2=tot, land_Msqmi_ongrid=(tot["dry_km2"] + tot["lake_km2"]) * 0.3861021585 / 1e6,
                   grid_area_check=dict(sum_tiles_km2=tot["area_km2"], band_area_km2=planet * np.sin(np.radians(L.LAT_MAX))),
                   status="BASE STITCH master land / water layers; the ocean bed is the bathymetry stage's (R114-7)",
                   manifest=mdir.name, code=code_now)
        (out / "report.json").write_text(json.dumps(rep, indent=1, default=float), encoding="utf-8")
        print(f"FINALIZED {out.name}: {len(index)} tiles; land on-grid {rep['land_Msqmi_ongrid']:.4f} M sq mi")


if __name__ == "__main__":
    main()
