#!/usr/bin/env python3
"""
c1_review_sites_v1.py -- chooses the REVIEW SITES of a full-sheet candidate from the build itself (the fidelity
specification, point 13: "Select examples by landform, not merely by geographic proximity or a convenient available
poster"; regression, transition, seeded and worst-performing sites).

    python c1_review_sites_v1.py --slug lp --field <Stage C dir> --v17 <Stage F dir> --integrity <dir> --partition <dir> --out <new dir>

Sites (native sheet coordinates, crop size in px), each with the reference that demonstrates that landform:
- per mountain family (Stage C family on range cells): the centroid of its largest component -> the family's ETOPO
  anchor window at equal km/px;
- the upland regions: fjord (R94; up to 3 along the axis) -> Norway ETOPO; the largest lone clusters (R95) -> a
  dissected-upland poster; the largest islands of each R98 character -> an island ETOPO window;
- the R99 canyon plateaus -> Colorado Plateau ETOPO; the R97 super river's lower course -> a river-system poster;
- plains transition samples (seeded) -> the plains posters (illustrative);
- the WORST: the largest unresolved integrity residuals (no reference).
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

import cearoi_seeds_v1 as SS

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
FAM_REF = {1: "etopo:alps", 10: "etopo:himalaya_front", 11: "etopo:andes_central", 2: "etopo:appalachian_vr", 3: "etopo:allegheny_plateau",
           16: "etopo:basin_and_range", 4: "etopo:ethiopian_rift", 5: "etopo:colorado_plateau", 18: "etopo:hawaii_big_island",
           17: "etopo:norway_fjords", 8: "etopo:norway_fjords", 9: "etopo:maine_coast"}
FAM_NAME = {1: "alpine", 2: "trellis", 3: "dissected", 4: "rift", 5: "plateau", 8: "fjord", 9: "rocky coast", 10: "himalayan",
            11: "andean", 16: "basin-and-range", 17: "old glaciated", 18: "volcanic"}
POSTER_UPLAND = "img:washington-topographic-map-1302098401.jpg"
POSTER_RIVER = "img:comprehensive-alabama-rivers-shaded-relief-indepth-exploration-explore-370982632-2775876907.jpg"
POSTER_PLAINS = ("img:kansas-topographic-map-476027560.jpg", "img:texas-topographic-map-3162884346.jpg",
                 "img:georgia-topographic-map-5079627.jpg")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--field", required=True)
    ap.add_argument("--v17", required=True)
    ap.add_argument("--integrity", required=True)
    ap.add_argument("--partition", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    F = np.load(Path(a.field) / f"{a.slug}_uplift_field.npz")
    P = np.load(RF / a.partition / f"{a.slug}_partition.npz")
    cls = P["cls"]; H, W = cls.shape
    fam = F["family"]; upl = F["upl_type"]; ugrp = F["upl_group"]
    sites = []

    def add(name, y, x, size, ref, why):
        y = int(np.clip(y, size // 2, H - size // 2 - 1)); x = int(np.clip(x, size // 2, W - size // 2 - 1))
        sites.append(dict(name=name, y=y, x=x, size=int(size), ref=ref, why=why))
    rng_m = cls == 4
    for f in sorted(set(int(v) for v in np.unique(fam[rng_m]) if v > 0)):
        lab, n = ndimage.label(rng_m & (fam == f), np.ones((3, 3), bool))
        if not n:
            continue
        sz = np.bincount(lab.ravel())[1:]
        k = int(np.argmax(sz)) + 1
        if sz[k - 1] < 2000:
            continue
        cy, cx = ndimage.center_of_mass(lab == k)
        add(f"{FAM_NAME.get(f, f)} range (largest)", cy, cx, 420, FAM_REF.get(f, "none"), "mountain family vs its Earth anchor")
    for t, name, ref, top in ((1, "fjord upland", "etopo:norway_fjords", 3), (2, "lone-cluster upland", POSTER_UPLAND, 2),
                              (3, "island", "etopo:iceland", 3), (4, "canyon plateau", "etopo:colorado_plateau", 2)):
        m = upl == t
        if not m.any():
            continue
        if t == 1:
            ys, xs = np.nonzero(m)
            for q in np.linspace(0.2, 0.8, top):
                xq = np.quantile(xs, q); sel = np.abs(xs - xq) < 40
                add(f"{name} (x quantile {q:.1f})", float(np.median(ys[sel])), xq, 460, ref, "R94 fjord texture vs Norway")
            continue
        g = ugrp[m]; gs, cnt = np.unique(g, return_counts=True)
        for gi in gs[np.argsort(-cnt)][:top]:
            cy, cx = ndimage.center_of_mass(m & (ugrp == gi))
            size = 460 if t == 4 else 360
            add(f"{name} {int(gi)}", cy, cx, size, ref, "upland landform (R95/R98/R99)")
    rep = json.loads((Path(a.v17) / f"{a.slug}_heights_v17.json").read_text(encoding="utf-8"))
    st = rep.get("stage", rep)
    for c in (st.get("super_rivers_R97") or {}).get("chosen", []):
        if c.get("in_window") and not c.get("skipped"):
            my, mx = c["mouth_yx"]
            add(f"super river lower course (mouth y{my} x{mx})", my, mx, 520, POSTER_RIVER, "R97 system: floodplain, meanders, delta")
    rngS = SS.rng(20260918, a.slug, "review_sites_v1", "plains")
    pl = (cls == 12)
    ys, xs = np.nonzero(pl[::16, ::16])
    for i in range(3):
        if ys.size:
            j = int(rngS.integers(ys.size))
            add(f"plains sample {i + 1} (seeded)", ys[j] * 16, xs[j] * 16, 460, POSTER_PLAINS[i % 3], "plains variety, drainage, transitions")
    integ = json.loads((Path(a.integrity) / "integrity.json").read_text(encoding="utf-8"))
    for w in integ["after"]["worst"][:3]:
        if w.get("kind") == "UNRESOLVED":
            add(f"WORST: unresolved basin {w['area_km2']} km2, {w['max_depth_m']} m", w["y"], w["x"], 300, "none", "worst-performing site")
    out = Path(a.out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.mkdir(parents=True)
    (out / "sites.json").write_text(json.dumps(dict(slug=a.slug, sites=sites), indent=1), encoding="utf-8")
    lines = [f"{s_['name']}|{s_['y']}|{s_['x']}|{s_['size']}|{s_['ref']}" for s_ in sites]
    (out / "crops.txt").write_text(chr(10).join(lines) + chr(10), encoding="utf-8")
    for s in sites:
        print(s)


if __name__ == "__main__":
    main()
