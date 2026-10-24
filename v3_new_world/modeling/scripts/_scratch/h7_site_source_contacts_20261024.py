"""Read-only source-contact audit for selected saved H7 lone components.

REUSE CHECK: uses v50 lone_ring and _fill_from_edge, v17d partition and saved
final elevation, domain, glacial-touch and sink masks. It adds no detector or
terrain producer; this <100-line scratch reader is never imported.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

scripts = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(scripts))
import l3_mountain_lem_v50 as lem
from s13_complete_v1 import sha256_file

project = scripts.parents[2]
rf = scripts.parent / "intermediates/rf1"
paths = {
    "heights": rf / "drainage_integrity_20261001_c2_lp/lp_elev_integrity.npy",
    "partition": rf / "partition_20260924_v17d_lp/lp_partition.npz",
    "domain": rf / "mountain_lem_20260929_r1_lp/lp_lem_domain.npy",
    "glacial_touch": rf / "glacial_20260929_r1_lp/lp_glacial_touched.npy",
    "authorized_sink": rf / "drainage_integrity_20261001_c2_lp/lp_integrity_sinks.npy",
}
z = np.load(paths["heights"], mmap_mode="r")
p = np.load(paths["partition"])
cls = p["cls"]
p.close()
dom = np.load(paths["domain"], mmap_mode="r")
gl = np.load(paths["glacial_touch"], mmap_mode="r")
sk = np.load(paths["authorized_sink"], mmap_mode="r")
assert z.shape == cls.shape == dom.shape == gl.shape == sk.shape
lab, n = ndimage.label(cls == 5, lem.S8_)
obj = ndimage.find_objects(lab)
assert n == 252
rows = []
for i in (15, 45, 95, 228):
    s2, m, ring = lem.lone_ring(lab, i, obj[i - 1], cls, 2)
    zi = np.asarray(z[s2], np.float64)
    active = np.asarray(dom[s2], bool)
    dep = lem._fill_from_edge(zi, ndimage.binary_dilation(m, lem.S8_, 2)) - zi
    inner = ndimage.binary_dilation(m, lem.S8_, 2) & ~m
    site = {"lone": i, "footprint_px": int(m.sum())}
    for name, mask in (("footprint", m & active), ("ring", inner & active)):
        if not mask.any():
            site[name] = {"active_px": 0}
            continue
        iy, ix = np.unravel_index(np.argmax(np.where(mask, dep, -np.inf)), dep.shape)
        gy, gx = int(s2[0].start + iy), int(s2[1].start + ix)
        site[name] = {"active_px": int(mask.sum()), "deepest_yx": [gy, gx],
                      "depth_m": round(float(dep[iy, ix]), 1),
                      "glacial_touch_at_deepest": bool(gl[gy, gx]),
                      "authorized_sink_at_deepest": bool(sk[gy, gx]),
                      "glacial_touch_px_in_active": int(np.count_nonzero(gl[s2] & mask)),
                      "authorized_sink_px_in_active": int(np.count_nonzero(sk[s2] & mask))}
    rows.append(site)
out = {"schema": "cearoi_h7_selected_source_contact_v1", "slug": "lp",
       "lineage": "older 2026-09-29 Stage D through 2026-10-01 integrity only",
       "inputs_sha256": {k: sha256_file(v) for k, v in paths.items()}, "sites": rows,
       "interpretation": "Mask contacts are evidence leads, not natural/artificial classifications."}
target = project / "ChatGPT/world_model/evidence/LP_H7_20261024/older_lp_selected_source_contact_v1.json"
if target.exists():
    raise SystemExit("REFUSED: output exists")
target.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({"sites": [{"lone": r["lone"], "footprint": r["footprint"], "ring": r["ring"]} for r in rows]}))
