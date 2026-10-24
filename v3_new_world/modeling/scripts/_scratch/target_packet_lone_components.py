"""Throwaway read-only LP class-5 component census for target review; not a terrain producer."""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz"
OUT = ROOT / "v3_new_world/modeling/scripts/_scratch/lp_lone_components_review.json"
mask = np.load(SRC)["cls"] == 5
parent = []
segments = []
prior = []


def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


def union(a, b):
    a, b = find(a), find(b)
    if a != b:
        parent[b] = a


for y in range(mask.shape[0]):
    xs = np.flatnonzero(mask[y])
    if len(xs) == 0:
        prior = []
        continue
    breaks = np.flatnonzero(np.diff(xs) > 1) + 1
    starts = np.r_[0, breaks]
    ends = np.r_[breaks, len(xs)]
    current = []
    k = 0
    for s, e in zip(starts, ends):
        x0, x1 = int(xs[s]), int(xs[e - 1])
        i = len(parent)
        parent.append(i)
        segments.append((y, x0, x1))
        while k < len(prior) and prior[k][1] < x0 - 1:
            k += 1
        j = k
        while j < len(prior) and prior[j][0] <= x1 + 1:
            union(i, prior[j][2])
            j += 1
        current.append((x0, x1, i))
    prior = current

groups = {}
for i, (y, x0, x1) in enumerate(segments):
    r = find(i)
    n = x1 - x0 + 1
    if r not in groups:
        groups[r] = [0, 0, 0, y, y, x0, x1]
    a = groups[r]
    a[0] += n
    a[1] += y * n
    a[2] += (x0 + x1) * n / 2
    a[3] = min(a[3], y)
    a[4] = max(a[4], y)
    a[5] = min(a[5], x0)
    a[6] = max(a[6], x1)

rows = []
for a in groups.values():
    n, sy, sx, y0, y1, x0, x1 = a
    rows.append({"pixels": n, "centroid_yx": [round(sy/n, 2), round(sx/n, 2)],
                 "bbox_yxyx": [y0, x0, y1+1, x1+1]})
rows.sort(key=lambda a: (a["centroid_yx"][0], a["centroid_yx"][1]))
for i, a in enumerate(rows, 1):
    a["id"] = f"LP-LONE-C{i:04d}"
OUT.write_text(json.dumps({"source": str(SRC.relative_to(ROOT)), "connectivity": 8,
                           "id_status": "derived from this source generation, not an author stamp ID",
                           "components": rows}, separators=(",", ":")), encoding="utf-8")
print(json.dumps({"components": len(rows), "pixels": sum(a["pixels"] for a in rows), "output": str(OUT)}))
