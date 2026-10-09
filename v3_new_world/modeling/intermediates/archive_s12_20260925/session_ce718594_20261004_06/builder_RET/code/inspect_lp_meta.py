import json
import numpy as np
from pathlib import Path

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
d = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz", allow_pickle=True)
meta = d["_meta"]
print(type(meta), meta.shape if hasattr(meta, "shape") else "")
try:
    print(meta.item())
except Exception as e:
    print("item() failed:", e)
    print(meta)

lid = d["lake_id"]
print("lake_id dtype", lid.dtype, "unique:", np.unique(lid)[:20])
