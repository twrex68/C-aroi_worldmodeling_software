#!/usr/bin/env python3
"""c1_stitch_delta_sources_v1.py -- print the --source arguments of a DELTA manifest: the base manifest's twelve sources,
with the named slugs replaced (Agent N2, 2026-10-01; PROPOSED for installation in v3_new_world/modeling/scripts/).

    python c1_stitch_delta_sources_v1.py --base-manifest <base manifest gen> --replace lp=<heights dir>|<partition dir> [...]

Prints one `slug=<heights dir>|<partition dir>` per line (the '|' form of c1_stitch_manifest_v1 --source), in the base
manifest's order, for the chain to read into an array. Refuses an unknown slug, a replacement whose folders lack the
slug's heights / partition files, or a base manifest without all twelve sources. Writes nothing.
"""
import argparse
import json
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--base-manifest", required=True)
    ap.add_argument("--replace", action="append", default=[])
    a = ap.parse_args()
    man = json.loads((Path(a.base_manifest) / "stitch_input_manifest.json").read_text(encoding="utf-8"))
    srcs = man["sources"]
    if len(srcs) != 12:
        raise SystemExit(f"REFUSED: the base manifest has {len(srcs)} sources, not twelve")
    rep = {}
    for r in a.replace:
        slug, rest = r.split("=", 1)
        h, p = rest.split("|", 1)
        if slug not in {e["slug"] for e in srcs}:
            raise SystemExit(f"REFUSED: unknown slug {slug}")
        hd, pd = Path(h), Path(p)
        if not (hd / f"{slug}_elev_integrity.npy").exists() and len(list(hd.glob(f"{slug}_elev_*.npy"))) != 1:
            raise SystemExit(f"REFUSED: {slug}: no heights array in {hd}")
        if not (pd / f"{slug}_partition.npz").exists():
            raise SystemExit(f"REFUSED: {slug}: no partition in {pd}")
        rep[slug] = (str(hd.resolve()), str(pd.resolve()))
    parents = Path(__file__).resolve().parents
    cand = parents[3] if len(parents) > 3 else Path(__file__).resolve().parent
    project = cand if (cand / "v3_new_world").exists() else Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
    rf = (project / "v3_new_world/modeling/intermediates/rf1").resolve()

    def short(d):
        """A folder directly under rf1 is written as its generation NAME (the manifest resolves names under rf1), so the
        printed lines stay ASCII through a Windows pipe (the project path holds a non-ASCII letter)."""
        d = Path(d).resolve()
        return d.name if d.parent == rf else str(d)

    for e in srcs:
        s = e["slug"]
        h, p = rep.get(s, (str(Path(e["heights"]["path"]).parent), str(Path(e["partition"]["path"]).parent)))
        sys.stdout.write(f"{s}={short(h)}|{short(p)}\n")


if __name__ == "__main__":
    main()
