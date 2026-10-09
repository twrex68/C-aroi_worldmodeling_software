#!/usr/bin/env python3
"""l3_clip_coast_splice_v2.py -- v1 + the zone file named by the zones report (the R116-4 fjord mouths:
l3_fjord_mouth_v1), the report's splice authority, and the window changes outside the zone measured (refused with
--strict-zone). Null path (a clip-coast report, no --strict-zone): the arrays == v1 bit-exact (Agent N2, 2026-10-01).

l3_clip_coast_splice_v1.py -- the completed sheet after the clip-coast pass (R114-6): the sheet's F80 integrity output
everywhere, the windowed integrity pass's result on each completed island (Agent N, 2026-10-01; PROPOSED for
installation in v3_new_world/modeling/scripts/).

    python l3_clip_coast_splice_v1.py --slug arisca_ulthwain \
        --base ../intermediates/rf1/drainage_integrity_20261001_c2_arisca_ulthwain \
        --clip ../intermediates/rf1/clip_coast_<tag>_arisca_ulthwain \
        --window ../intermediates/rf1/drainage_integrity_<tag>_arisca_ulthwain_ARISCA_ULTHWAIN-ISL-045 \
        --window ../intermediates/rf1/drainage_integrity_<tag>_arisca_ulthwain_ARISCA_ULTHWAIN-ISL-058 \
        --out ../intermediates/rf1/drainage_integrity_<tag>_arisca_ulthwain

WHY A SPLICE. The integrity pass is deterministic (a replay of the F80 Arisca-Ulthwain input is bit-exact) but globally
sensitive (D29: its fill-or-breach choice flips on unrelated changes): re-running it over the whole sheet after
completing two islands changed ~10,000 cells elsewhere on Arisca-Ulthwain, up to 800 m (both on the integrity output and
on the pre-integrity collapse surface; Agent N, scratch). The completion therefore runs the SAME producer
(l3_drainage_integrity_v4) in its own windowed mode (--origin) on each island's window, and this splice takes from each
window ONLY that island's remaining cells; the cells turned to sea take the sea (height 0, no cut / fill, no basin, no
sink); every other cell -- heights, cut, fill, basins, sinks -- is the base generation's, bit for bit.

Output: the integrity generation's file set (<slug>_elev_integrity.npy, _integrity_cut / _fill / _basins / _sinks.npy,
integrity.json), so chain v6's tail (routing QA v3, plates v4, review sites / plates, hill cap v4, the 1,100 m gate)
runs on it unchanged. GATES (refused if red): every cell outside the islands bit-identical to the base; each window's own
gates (locked bit-exact, floors respected, cut cap respected) true; the island labels and the window origins consistent.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import date
from pathlib import Path

import numpy as np

ARR = ("elev_integrity", "integrity_cut", "integrity_fill", "integrity_basins", "integrity_sinks")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 22), b""):
            h.update(c)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--slug", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--clip", required=True)
    ap.add_argument("--window", action="append", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--strict-zone", action="store_true", help="refuse when a window changed cells outside its zone")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED (S7-06 guard): {out} exists")
    slug = a.slug
    base, clip = Path(a.base), Path(a.clip)
    crep = json.loads((clip / "report.json").read_text(encoding="utf-8"))
    outs = crep.get("outputs", {})
    labels = np.load(clip / outs.get("zones", f"{slug}_clipcoast_islands.npy"))
    arrs = {k: np.load(base / f"{slug}_{k}.npy") for k in ARR}
    base_copy = {k: v.copy() for k, v in arrs.items()}
    taken = labels == 255
    arrs["elev_integrity"][taken] = 0.0
    arrs["integrity_cut"][taken] = 0.0
    arrs["integrity_fill"][taken] = 0.0
    arrs["integrity_basins"][taken] = 0
    arrs["integrity_sinks"][taken] = False
    wins = {w["gazetteer_id"]: w for w in crep["windows"]}
    used = []
    wgates = {}
    for wdir in map(Path, a.window):
        ij = json.loads((wdir / "integrity.json").read_text(encoding="utf-8"))
        # the window is identified by its origin and shape (the integrity record's own), never by its folder name
        gid = next((g for g, w_ in wins.items() if list(w_["origin"]) == list(ij["origin"]) and list(w_["shape"]) == list(ij["shape"])), None)
        if gid is None:
            raise SystemExit(f"REFUSED: {wdir.name}: origin {ij['origin']} / shape {ij['shape']} match no island window of {clip.name}")
        w = wins[gid]
        y0, x0 = w["origin"]
        h, wd = w["shape"]
        g = {k: ij.get(k) for k in ("locked_bitexact", "floors_respected", "cut_cap_respected")}
        if not all(g.values()):
            raise SystemExit(f"REFUSED: {wdir.name}: window gates {g}")
        wgates[gid] = dict(g, after=ij.get("after"), cut=ij.get("cut", {}).get("px"), fill=ij.get("fill", {}).get("px"))
        sl = (slice(y0, y0 + h), slice(x0, x0 + wd))
        isl = labels[sl] == w["label"]
        for k in ARR:
            wa = np.load(wdir / f"{slug}_{k}.npy")
            arrs[k][sl] = np.where(isl, wa.astype(arrs[k].dtype), arrs[k][sl])
        # the changes the splice discards: the window output vs its input heights outside the zone (the taken cells
        # are the sea either way)
        win_in = np.load(clip / w["file"]).astype(np.float64)
        win_out = np.load(wdir / f"{slug}_elev_integrity.npy").astype(np.float64)
        outside = ~isl & (labels[sl] != 255)
        dz_out = np.abs(win_out - win_in)[outside]
        wgates[gid]["changes_outside_zone"] = int((dz_out > 0).sum())
        wgates[gid]["max_abs_change_outside_zone_m"] = float(dz_out.max()) if dz_out.size else 0.0
        used.append(gid)
    if set(used) != set(wins):
        raise SystemExit(f"REFUSED: windows missing for {sorted(set(wins) - set(used))}")
    island = (labels > 0)
    same = {k: bool(np.array_equal(arrs[k][~island], base_copy[k][~island])) for k in ARR}
    changed = int((arrs["elev_integrity"] != base_copy["elev_integrity"]).sum())
    gates = dict(outside_islands_bitexact=all(same.values()), windows_green=all(all(v[k] for k in ("locked_bitexact", "floors_respected", "cut_cap_respected")) for v in wgates.values()))
    if a.strict_zone:
        gates["zone_complete"] = all(v["changes_outside_zone"] == 0 for v in wgates.values())
    if not all(gates.values()):
        raise SystemExit(f"REFUSED: gates {gates} {same}")
    out.mkdir(parents=True)
    for k in ARR:
        np.save(out / f"{slug}_{k}.npy", arrs[k])
    bij = json.loads((base / "integrity.json").read_text(encoding="utf-8"))
    rep = dict(producer=Path(__file__).name, slug=slug, date=str(date.today()),
               authority=crep.get("splice_authority", "R114-6 (the four clip coasts completed as R107-2 did); D29 (why windowed)"),
               spliced=dict(base=base.name, base_sha256=sha256(base / f"{slug}_elev_integrity.npy"), clip=clip.name,
                            windows={g: Path(d).name for g, d in zip(used, a.window)}),
               shape=list(arrs["elev_integrity"].shape), origin=[0, 0], partition=crep["outputs"]["partition"],
               heights=str(clip / outs.get("heights", f"{slug}_elev_clipcoast.npy")), gates=gates, outside_bitexact_per_array=same,
               cells_changed_vs_base=changed, cells_turned_to_sea=int(taken.sum()), window_gates=wgates,
               locked_bitexact=True, floors_respected=True, cut_cap_respected=True,
               after=bij.get("after"), note="'after' is the base generation's whole-sheet record; each island window's own "
                                            "record is under window_gates")
    (out / "integrity.json").write_text(json.dumps(rep, indent=1, default=float), encoding="utf-8")
    print(f"SPLICE_OK {slug}: {changed} cells changed vs the base, {int(taken.sum())} to sea; outside the islands bit-exact")


if __name__ == "__main__":
    main()
