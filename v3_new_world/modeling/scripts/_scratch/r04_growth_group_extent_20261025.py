"""Short read-only source-group extent screen for LP-R04 crop planning."""
# REUSE CHECK: use the installed v13 hash-checking source reader and Stage D's
# documented four-cell group dilation; no importer, producer or runner is created.
import argparse
import json
import time
from pathlib import Path
import numpy as np
from scipy import ndimage
from l3_source_support_v13 import VerifiedNativeSource

ap = argparse.ArgumentParser()
ap.add_argument("row0", type=int)
ap.add_argument("row1", type=int)
ap.add_argument("col0", type=int)
ap.add_argument("col1", type=int)
a = ap.parse_args()
assert 0 <= a.row0 < a.row1 <= 30 and 0 <= a.col0 < a.col1 <= 64
root = Path.cwd().parents[2]
profile = json.loads((root / "ChatGPT/world_model/profiles/lp_verified_native_source_contract_v1.json").read_text(encoding="utf-8"))
ref = profile["rollout"]
reader = VerifiedNativeSource(root, root / ref["path"], ref["sha256"])
y0, y1, x0, x1 = a.row0*256, min(a.row1*256, 7572), a.col0*128, a.col1*128
shape = (y1-y0, x1-x0)
domain = np.zeros(shape, bool)
range4 = np.zeros(shape, bool)
owner = np.zeros(shape, np.uint8)
start = time.perf_counter()
for row in range(a.row0, a.row1):
    for col in range(a.col0, a.col1):
        group = row*8 + col//8 + 1
        tile = f"tile_{row:02d}_{col:02d}"
        fields, (ty0, ty1, tx0, tx1) = reader.read(
            group, tile, ["u_shape", "cls", "driver_protect", "lem_extra"])
        sl = np.s_[ty0-y0:ty1-y0, tx0-x0:tx1-x0]
        owner[sl] += 1
        cls = fields["cls"]
        domain[sl] = (~fields["driver_protect"] & (fields["u_shape"] > 0)
                      & (np.isin(cls, (4, 5, 6, 11)) | fields["lem_extra"]))
        range4[sl] = cls == 4
assert owner.min() == owner.max() == 1
near = ndimage.distance_transform_edt(~domain) <= 4
labels, _ = ndimage.label(near, np.ones((3, 3), bool))
target = np.zeros(shape, bool)
target[max(3300-y0, 0):min(3811-y0, shape[0]),
       max(3852-x0, 0):min(4435-x0, shape[1])] = True
ids, counts = np.unique(labels[target & range4], return_counts=True)
valid = ids > 0
assert valid.any()
chosen = int(ids[valid][np.argmax(counts[valid])])
ys, xs = np.where(labels == chosen)
group_mask = labels == chosen
range_labels, _ = ndimage.label(range4, np.ones((3, 3), bool))
range_sizes = np.bincount(range_labels.ravel())
range_ids = np.argsort(range_sizes[1:])[::-1][:6] + 1
range_components = []
for i in range_ids:
    ry, rx = np.where(range_labels == i)
    range_components.append(dict(cells=int(range_sizes[i]),
                                 in_growth_group=int(np.count_nonzero((range_labels == i) & group_mask)),
                                 bbox_global=[int(ry.min()+y0), int(ry.max()+y0),
                                              int(rx.min()+x0), int(rx.max()+x0)]))
result = dict(tiles=(a.row1-a.row0)*(a.col1-a.col0),
              seconds=round(time.perf_counter()-start, 3),
              window_global=[y0, y1, x0, x1], unique_owner=True,
              source_growth_cells=int(domain.sum()),
              group_pixels_including_dilation=int(group_mask.sum()),
              group_growth_cells=int((domain & group_mask).sum()),
              southwest_class4_cells_in_group=int((target & range4 & group_mask).sum()),
              largest_class4_components=range_components,
              group_bbox_global=[int(ys.min()+y0), int(ys.max()+y0),
                                 int(xs.min()+x0), int(xs.max()+x0)],
              group_touches_window=[bool(np.any(group_mask[0, :])),
                                    bool(np.any(group_mask[-1, :])),
                                    bool(np.any(group_mask[:, 0])),
                                    bool(np.any(group_mask[:, -1]))])
print(json.dumps(result))
