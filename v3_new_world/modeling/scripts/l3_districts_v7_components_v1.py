"""Companion to l3_districts_v7_v1.py: persists the per-component coverage
TABLE (assignments, rules, artifact flags) that the v7 generator computed but
only aggregated into totals. Deterministic from the persisted v7 outputs
(uncovered mask npz + instance raster + partition land mask): same labeling,
same 1-px land-adjacency rule, same ADQ-12 thinness test. Writes
`{slug}_coverage_components.json` NEXT TO the v7 outputs (additive; the v7
generation itself is never touched). Also prints the largest island
components so the Polnaria circular traces can be inspected (DT-02).
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
PART = RF / "partition_20260920_v3"
V7 = RF / "districts_20260920_v7"
BLOCK = 96
S8 = np.ones((3, 3), bool)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    slug = ap.parse_args().slug
    out = V7 / f"{slug}_coverage_components.json"
    if out.exists():
        raise SystemExit("REFUSED (S7-06 guard): output exists")
    cz = np.load(V7 / f"{slug}_coverage.npz", allow_pickle=False)
    Hn, Wn = (int(v) for v in cz["shape"])
    uncovered = np.unpackbits(cz["uncovered"], count=Hn * Wn).astype(bool) \
        .reshape(Hn, Wn)
    z = np.load(V7 / f"{slug}_districts.npz", allow_pickle=False)
    d, inst = z["district"], z["instance"]
    Hb, Wb = d.shape
    land = np.load(PART / f"{slug}_partition.npz",
                   allow_pickle=False)["land_final"].astype(bool)
    cov_up = np.zeros((Hn, Wn), bool)
    cov_up[:Hb * BLOCK, :Wb * BLOCK] = np.kron(
        d > 0, np.ones((BLOCK, BLOCK), bool))

    lab_u, n_u = ndimage.label(uncovered, S8)
    comps = []
    for ci, sl in enumerate(ndimage.find_objects(lab_u), start=1):
        if sl is None:
            continue
        sy, sx = sl
        y0 = max(sy.start - 1, 0); y1 = min(sy.stop + 1, Hn)
        x0 = max(sx.start - 1, 0); x1 = min(sx.stop + 1, Wn)
        m = lab_u[y0:y1, x0:x1] == ci
        n_px = int(m.sum())
        half_t = float(ndimage.distance_transform_edt(m).max())
        ring = ndimage.binary_dilation(m, S8, 1) & ~m
        nb = ring & land[y0:y1, x0:x1] & cov_up[y0:y1, x0:x1]
        assigned = None
        if nb.any():
            yy, xx = np.nonzero(nb)
            by = np.clip((yy + y0) // BLOCK, 0, Hb - 1)
            bx = np.clip((xx + x0) // BLOCK, 0, Wb - 1)
            ids = inst[by, bx]
            ids = ids[ids > 0]
            if ids.size:
                assigned = int(np.bincount(ids).argmax())
        artifact = half_t <= 3.0 and n_px >= 200 and assigned is None
        comps.append(dict(
            component=ci, n_px=n_px,
            bbox_native=[int(sy.start), int(sx.start),
                         int(sy.stop), int(sx.stop)],
            half_thickness_px=round(half_t, 2),
            assigned_instance=(f"{slug.upper()}-E{assigned:03d}"
                               if assigned else None),
            artifact_suspect=bool(artifact)))
    out.write_text(json.dumps(dict(
        producer=Path(__file__).name, slug=slug,
        n_components=len(comps),
        method=("labels the persisted v7 uncovered mask (8-conn); 1-px ring "
                "land-adjacency majority-instance assignment (never across "
                "water); artifact test: half-thickness<=3px & >=200px & "
                "unassigned (ADQ-12 measurement)"),
        components=comps), indent=1), encoding="utf-8")
    islands = sorted((c for c in comps if not c["assigned_instance"]),
                     key=lambda c: -c["n_px"])[:8]
    print(f"COMPONENTS_OK {slug}: {len(comps)} components; top islands:")
    for c in islands:
        print(f"  n_px={c['n_px']:>7} half_t={c['half_thickness_px']:>6} "
              f"bbox={c['bbox_native']} artifact={c['artifact_suspect']}")


if __name__ == "__main__":
    main()
