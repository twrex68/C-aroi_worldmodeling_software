#!/usr/bin/env python3
"""test_cearoi_districts_loader_v2.py (Agent K, 2026-10-01): the loader v2 null proof -- for every sheet with districts in
the v1 chain (the eleven continent sheets), load_districts(slug, purpose) from v1 and v2 return the same files and the same
arrays (district, instance, glacial, lat_blk, area_blk_km2: dtype, shape, values), the same report and records and the same
pending summary -- or raise the same error -- for purpose 'terrain' and 'review'; and, when a v11 folder is given
(--v11 DIR, the world-island districts), v2 loads farhold_group from it with purpose 'terrain'.
    python test_cearoi_districts_loader_v2.py [--v11 DIR] [--json OUT]"""
import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROJECT = Path(os.environ["CEAROI_PROJECT"]) if os.environ.get("CEAROI_PROJECT") else HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_districts_loader_v1 as L1  # noqa: E402
import cearoi_districts_loader_v2 as L2  # noqa: E402

SHEETS = ("alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith", "kal_ushar", "karas_guran", "kethara", "lp", "maris",
          "polnaria", "sironia")
KEYS = ("district", "instance", "glacial", "lat_blk", "area_blk_km2")


def call(mod, slug, purpose):
    try:
        return mod.load_districts(slug, purpose=purpose), None
    except Exception as e:      # noqa: BLE001
        return None, f"{type(e).__name__}: {e}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v11", default=None)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    res = {}
    for slug in SHEETS:
        for purpose in ("terrain", "review"):
            r1, e1 = call(L1, slug, purpose)
            r2, e2 = call(L2, slug, purpose)
            ok = (e1 == e2)
            if r1 is not None and r2 is not None:
                ok = ok and all(r1[k].dtype == r2[k].dtype and r1[k].shape == r2[k].shape and np.array_equal(r1[k], r2[k]) for k in KEYS)
                ok = ok and r1["report"] == r2["report"] and r1["records"] == r2["records"] and r1["pending"] == r2["pending"]
            res[f"{slug}/{purpose}"] = dict(same=bool(ok), error_v1=e1, error_v2=e2)
    if a.v11:
        L2.GENERATIONS["v11"] = Path(a.v11)
        r, e = call(L2, "farhold_group", "terrain")
        res["farhold_group/terrain (v11)"] = dict(loaded=r is not None, error=e,
                                                  district_codes=sorted(int(v) for v in np.unique(r["district"])) if r is not None else None,
                                                  instances=len(r["records"]) if r is not None else None)
    green = all(v.get("same", v.get("loaded")) for v in res.values())
    out = dict(test="cearoi_districts_loader_v2 null proof", all_green=bool(green), results=res)
    print(json.dumps(out, indent=1))
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
