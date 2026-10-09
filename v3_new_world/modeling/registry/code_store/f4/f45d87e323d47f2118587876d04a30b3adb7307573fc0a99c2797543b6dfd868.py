"""agent_F scratch: the v17 island groups vs the island inventory bodies (ET, LP)."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

import cearoi_sheet_geom_v2 as SG

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
INV = json.loads((RF / "island_inventory_20260926_v2" / "inventory.json").read_text(encoding="utf-8"))
FLD = {"ela_tarem": ("uplift_field_20260926_v5_ela_tarem", "partition_20260925_v17e_ela_tarem"),
       "lp": ("uplift_field_20260926_v6_lp", "partition_20260924_v17d_lp")}
for slug in sys.argv[1:]:
    fd, pd = FLD[slug]
    P = np.load(RF / pd / f"{slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    H, W = cls.shape
    F = np.load(RF / fd / f"{slug}_uplift_field.npz")
    ut, ug, prot = F["upl_type"], F["upl_group"], F["protect"]
    land_inv = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
    lab, n = ndimage.label(land_inv, np.ones((3, 3), bool))
    rows = [r for r in INV["islands"] if r["sheet"] == slug]
    px = np.bincount(lab.ravel(), minlength=n + 1)
    bad = [r["body"] for r in rows if px[r["body"]] != r["px"]]
    print(slug, "HxW", H, W, "bodies", n, "inv rows", len(rows), "px mismatches", len(bad), bad[:10])
    geom = SG.sheet_geom(slug)
    print(" mean step km", geom.mean_step_km())
    # v17 island groups
    isl_g = (ut == 3)
    gids = np.unique(ug[isl_g])
    print(" v17 island groups", gids.size, "cells", int(isl_g.sum()))
    # per inventory body: cells, type-3 cells, groups, protected share, types present
    tab = []
    for r in rows:
        if not r["eligible"] and not r.get("authored_exception"):
            continue
        b = r["body"]
        y0, x0, y1, x1 = r["bbox_yxyx"]
        m = lab[y0:y1, x0:x1] == b
        t = ut[y0:y1, x0:x1][m]; g = ug[y0:y1, x0:x1][m]; pr = prot[y0:y1, x0:x1][m]; c = cls[y0:y1, x0:x1][m]
        types = {int(k): int(v) for k, v in zip(*np.unique(t, return_counts=True))}
        grp3 = sorted(set(np.unique(g[t == 3]).tolist()))
        grp_other = sorted(set(np.unique(g[(t != 3) & (t > 0)]).tolist()))
        tab.append(dict(body=b, gaz=r["gazetteer_id"], name=r["name"], km2=r["area_km2"], bin=r["size_bin"], elig=r["eligible"],
                        exc=bool(r.get("authored_exception")), cat=r.get("feature_category"), cls_m=r.get("plateau_class_m"),
                        top=r.get("plateau_top_proposed_m"), cover=r.get("plateau_cover_target"), blocks=r.get("plateau_blocks"),
                        px=int(m.sum()), t3=types.get(3, 0), types=types, g3=grp3[:4], gother=grp_other[:6], prot=round(float(pr.mean()), 3),
                        cls_px={int(k): int(v) for k, v in zip(*np.unique(c, return_counts=True))}, cyx=r["centroid_yx"], bbox=r["bbox_yxyx"]))
    for t_ in sorted(tab, key=lambda d: -d["km2"]):
        print(" ", json.dumps(t_))
