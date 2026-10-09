#!/usr/bin/env python3
"""c1_stitch_delta_seed_v1.py -- seed a DELTA stitch's work folder with the base stitch's committed tiles whose
dependency digest is unchanged (Agent N2, 2026-10-01; PROPOSED for installation in v3_new_world/modeling/scripts/).

    python c1_stitch_delta_seed_v1.py --grid master --base <base master generation> --manifest <new manifest> --work <new work>
    python c1_stitch_delta_seed_v1.py --grid map32k --base <base map generation> --master <new master generation> --work <new work>

WHY. R116-4 changes one sheet (LP: the two fjord mouths). The producers (c1_world_master_v1, c1_world_raster_2km_v1)
already reuse a committed tile only when its ledger record's dependency digest equals the current one AND its file sha256
and decoded hash re-verify; this tool only puts the base's tiles where that rule can see them. Nothing is trusted that the
producer would not itself re-verify (deep) before reuse; a seeded tile that fails is refused and recomputed by the producer.

  master  the new digests are the new manifest's tile_dependencies (tile, grid, the tile's SOURCES' heights / partition /
          transform sha256, the code digest, the policy): a tile none of whose sources changed keeps its digest.
  map32k  the new digests are the raster producer's own (c1_world_raster_2km_v1.deps_for: the tile + the decoded hashes
          of the master tiles it covers + the code): a map tile over unchanged master tiles keeps its digest -- even when
          those master tiles were recomputed, if they came out bit-identical.

COPY, NEVER MOVE: each seeded file is copied to <work>/tiles/<id>.npz.seedpart, fsynced, its sha256 checked against the
base index / ledger, then renamed; its ledger line is the base record plus seeded_from / seeded_at (fsynced). Rerunning
skips tiles already seeded and verified. Refuses a --work under v3_new_world/modeling (generations are made by the
producers' --finalize only) or under an archive folder. Writes <work>/seed_report_<grid>.json and
<work>/to_compute_<grid>.txt (the comma list of tiles NOT seeded: the replay set).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
_PARENTS = Path(__file__).resolve().parents
_CAND = _PARENTS[3] if len(_PARENTS) > 3 else HERE
PROJECT = _CAND if (_CAND / "v3_new_world").exists() else Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
SCRIPTS = PROJECT / "v3_new_world/modeling/scripts"
for _p in (str(HERE), str(SCRIPTS)):
    if _p not in sys.path:
        sys.path.append(_p)
import cearoi_world_stitch_lib_v1 as L  # noqa: E402


def norm(p):
    return str(p).replace("\\", "/")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--grid", required=True, choices=("master", "map32k"))
    ap.add_argument("--base", required=True, help="the base generation (index.json, tile_ledger.jsonl, tiles/)")
    ap.add_argument("--manifest", default=None, help="(master) the NEW manifest")
    ap.add_argument("--master", default=None, help="(map32k) the NEW finalized master generation")
    ap.add_argument("--work", required=True)
    ap.add_argument("--dry-run", action="store_true", help="count what would be seeded; copy nothing, write no ledger line")
    ap.add_argument("--only", default=None, help="(smoke) consider only these comma-separated tile ids")
    ap.add_argument("--list-computed", action="store_true",
                    help="after the producer ran: write <work>/computed_<grid>.txt, the tiles whose latest committed record "
                         "was computed in this work (not seeded) -- the replay set")
    a = ap.parse_args()
    t0 = time.time()
    work = Path(a.work).resolve()
    if a.list_computed:
        led = L.ledger_read(work / "tile_ledger.jsonl")
        comp = [t["tile_id"] for t in L.tiles(a.grid) if t["tile_id"] in led and not led[t["tile_id"]].get("seeded_from")]
        (work / f"computed_{a.grid}.txt").write_text(",".join(comp), encoding="utf-8")
        print(f"COMPUTED_LIST {a.grid}: {len(comp)} tiles computed in {work.name} ({len(led) - len(comp)} seeded)")
        return
    only = set(a.only.split(",")) if a.only else None
    mod = (PROJECT / "v3_new_world/modeling").resolve()
    if str(work).lower().startswith(str(mod).lower()) or "archive" in norm(work).lower():
        raise SystemExit(f"REFUSED: --work {work} is under v3_new_world/modeling or an archive")
    base = Path(a.base)
    brec = L.ledger_read(base / "tile_ledger.jsonl")
    if (base / "index.json").exists():          # a finalized generation (the normal case)
        bidx = json.loads((base / "index.json").read_text(encoding="utf-8"))
        by_index = {t["tile_id"]: t for t in bidx["tiles"]}
    else:                                        # a work folder (smoke tests): the ledger's own file paths
        by_index = {k: dict(file=norm(r["file"]), file_sha256=r["file_sha256"]) for k, r in brec.items()}
    tiles = L.tiles(a.grid)
    if a.grid == "master":
        if not a.manifest:
            raise SystemExit("REFUSED: --grid master needs --manifest")
        deps = json.loads((Path(a.manifest) / "tile_dependencies.json").read_text(encoding="utf-8"))["master"]
        new_dig = {d["tile_id"]: d["dependency_digest"] for d in deps}
        source_of = {d["tile_id"]: d["sources"] for d in deps}
    else:
        if not a.master:
            raise SystemExit("REFUSED: --grid map32k needs --master")
        import c1_world_raster_2km_v1 as RK
        mos = RK.MasterMosaic(a.master)
        code = {f: L.sha256(Path(RK.__file__).resolve().parent / f) for f in ("cearoi_world_stitch_lib_v1.py", Path(RK.__file__).name)}
        new_dig = {}
        for t in tiles:
            try:
                new_dig[t["tile_id"]] = RK.deps_for(mos, t, code)[1]
            except KeyError:                       # a master tile absent from the index (a partial smoke index only)
                new_dig[t["tile_id"]] = None
        source_of = {}
    (work / "tiles").mkdir(parents=True, exist_ok=True)
    ledger = work / "tile_ledger.jsonl"
    have = L.ledger_read(ledger)
    seeded, already, to_compute, reasons = [], [], [], {}
    nbytes = 0
    for t in tiles:
        tid = t["tile_id"]
        if only is not None and tid not in only:
            continue
        r = brec.get(tid)
        why = None
        if r is None or tid not in by_index:
            why = "not in the base"
        elif r.get("dependency_digest") != new_dig[tid]:
            why = "dependency digest changed"
        elif by_index[tid]["file_sha256"] != r["file_sha256"]:
            why = "base index and ledger disagree"
        if why:
            to_compute.append(tid)
            reasons[why] = reasons.get(why, 0) + 1
            continue
        h = have.get(tid)
        if h is not None and h.get("dependency_digest") == new_dig[tid] and L.verify_committed(work, h, None, deep=False)[0]:
            already.append(tid)
            continue
        src = base / by_index[tid]["file"]
        if a.dry_run:
            seeded.append(tid)
            nbytes += src.stat().st_size if src.exists() else 0
            continue
        if L.sha256(src) != r["file_sha256"]:
            raise SystemExit(f"REFUSED: base tile {tid}: file sha256 differs from its ledger record ({src})")
        rel = Path("tiles") / f"{tid}.npz"
        part = work / (str(rel) + ".seedpart")
        shutil.copyfile(src, part)
        with open(part, "r+b") as f:                     # (Windows: fsync needs a handle opened for writing)
            os.fsync(f.fileno())
        if L.sha256(part) != r["file_sha256"]:
            raise SystemExit(f"REFUSED: the copy of {tid} does not verify")
        os.replace(part, work / rel)
        rec = dict(r, file=str(rel), seeded_from=base.name, seeded_at=time.strftime("%Y-%m-%dT%H:%M:%S"))
        L.ledger_append(ledger, rec)
        nbytes += (work / rel).stat().st_size
        seeded.append(tid)
    rep = dict(producer=Path(__file__).name, grid=a.grid, base=str(base), manifest=a.manifest, master=a.master, work=str(work),
               dry_run=bool(a.dry_run), only=sorted(only) if only else None,
               tiles=len(tiles), seeded=len(seeded), already_seeded=len(already), to_compute=len(to_compute),
               to_compute_reasons=reasons, bytes_copied=nbytes, seconds=round(time.time() - t0, 1),
               to_compute_tiles=to_compute, to_compute_with_sources={k: source_of.get(k) for k in to_compute} if source_of else None)
    tag = "_dryrun" if a.dry_run else ""
    (work / f"seed_report_{a.grid}{tag}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    (work / f"to_compute_{a.grid}{tag}.txt").write_text(",".join(to_compute), encoding="utf-8")
    print(f"SEED_OK{' (DRY RUN)' if a.dry_run else ''} {a.grid}: {len(seeded)} {'would be ' if a.dry_run else ''}seeded "
          f"({nbytes / 1e9:.2f} GB), {len(already)} already, {len(to_compute)} to compute {reasons} ({rep['seconds']} s)")


if __name__ == "__main__":
    main()
