"""agent C: what each region's support (membership > 0.01) holds in the v16 field -- region cells (upl_type 2, group
>= 40000), fjord uplands (1), islands (3), canyon plateaus (4), other v15 uplands, ranges / lones / margins / protected /
water (never region cells), and the plain left out -- plus the region cells' target peak rise p50 / p90.
    python region_support_composition.py <slug> <v16 field dir> <out.json>"""
import json
import sys
from pathlib import Path

import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
slug, d16, outp = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
F = np.load(d16 / f"{slug}_uplift_field.npz")
T = json.loads((d16 / f"{slug}_uplift_table.json").read_text(encoding="utf-8"))
part = T["inputs"]["partition"]
P = np.load(RF / part / f"{slug}_partition.npz"); cls = P["cls"]; lake = P["lake_id"] > 0
zr = np.load(RF / part / f"{slug}_elev_feathered.npy").astype(np.float32)
m, rid, t, g, prot, pk = F["region_m"], F["region_id"], F["upl_type"], F["upl_group"], F["protect"], F["upl_peak"]
out = {}
for i, r in enumerate(T["uplands_v9"]["regions_v16"]["regions"], 1):
    s = (m > 0.01) & (rid == i)
    rc = s & (t == 2) & (g == 40000 + i)
    d = dict(support_px=int(s.sum()), region_cells=int(rc.sum()), fjord_upland=int((s & (t == 1)).sum()), island=int((s & (t == 3)).sum()),
             canyon=int((s & (t == 4)).sum()), other_type2=int((s & (t == 2) & (g != 40000 + i)).sum()),
             range_lone_margin=int((s & np.isin(cls, (4, 5, 11))).sum()), water=int((s & (np.isin(cls, (0, 1, 2, 3)) | lake)).sum()),
             protected_land=int((s & prot & ~np.isin(cls, (0, 1, 2, 3)) & ~lake).sum()),
             peak_rise_m_p50_p90=[round(float(v), 1) for v in np.percentile((pk - zr)[rc], (50, 90))] if rc.any() else None)
    out[r["region"]] = d
    print(r["region"], d, flush=True)
outp.write_text(json.dumps(out, indent=1), encoding="utf-8")
