"""agent C: the fjord-regions v2 proofs against the tracked v1 generation rf1/fjord_regions_20260926_v1_lp:
 (1) v2 without --extend: every array np.array_equal with v1;
 (2) v2 with --extend: outside the extension footprint every array equal to v1; inside it v1's region was 0, and the
     new region / t / w values (counts, the region id, t set, w stats; cells with w = 1; land only; lakes and sea none).
    python fjord_compare.py <v2 null dir> <v2 ext dir> <out.json>"""
import json
import sys
from pathlib import Path

import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
v1 = np.load(RF / "fjord_regions_20260926_v1_lp" / "lp_fjord_regions.npz")
nul = np.load(Path(sys.argv[1]) / "lp_fjord_regions.npz"); ext = np.load(Path(sys.argv[2]) / "lp_fjord_regions.npz")
rep = dict(reference=str(RF / "fjord_regions_20260926_v1_lp" / "lp_fjord_regions.npz"), null=sys.argv[1], extended=sys.argv[2])
rep["null_keys"] = dict(v1=sorted(v1.files), v2=sorted(nul.files))
rep["null_equal"] = {k: bool(np.array_equal(v1[k], nul[k]) and v1[k].dtype == nul[k].dtype) for k in v1.files}
rep["null_all_equal"] = all(rep["null_equal"].values()) and sorted(v1.files) == sorted(nul.files)
E = ext["extension"]
rep["ext_keys"] = sorted(ext.files)
rep["outside_footprint_equal"] = {k: bool(np.array_equal(v1[k][~E], ext[k][~E])) for k in v1.files}
rep["whole_array_diff_cells"] = {k: int((v1[k] != ext[k]).sum()) for k in v1.files}
rep["diff_cells_outside_footprint"] = {k: int(((v1[k] != ext[k]) & ~E).sum()) for k in v1.files}
P = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz"); cls = P["cls"]; lake = P["lake_id"] > 0
we = ext["w"][E]
rep["footprint"] = dict(px=int(E.sum()), v1_region_nonzero_inside=int((v1["region"][E] > 0).sum()), region_ids=sorted(set(np.unique(ext["region"][E]).tolist())),
                        t_values=sorted(set(np.unique(ext["t"][E]).tolist())), w_min_p50_max=[round(float(we.min()), 4), round(float(np.median(we)), 4), round(float(we.max()), 4)],
                        w_eq_1_px=int((we >= 0.999999).sum()), on_sea_or_lake_px=int((E & (np.isin(cls, (0, 1, 2)) | lake)).sum()),
                        classes={int(c): int((E & (cls == c)).sum()) for c in np.unique(cls[E])})
Path(sys.argv[3]).write_text(json.dumps(rep, indent=1), encoding="utf-8")
print(json.dumps(rep, indent=1))
