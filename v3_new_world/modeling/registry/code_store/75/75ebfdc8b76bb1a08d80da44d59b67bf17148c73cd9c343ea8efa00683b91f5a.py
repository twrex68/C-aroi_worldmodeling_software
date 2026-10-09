"""agent_F scratch: v17 island labelling vs the inventory's; fjord regions and lake islands on the eligible bodies."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
INV = json.loads((RF / "island_inventory_20260926_v2" / "inventory.json").read_text(encoding="utf-8"))
FLD = {"ela_tarem": ("uplift_field_20260926_v5_ela_tarem", "partition_20260925_v17e_ela_tarem", None),
       "lp": ("uplift_field_20260926_v6_lp", "partition_20260924_v17d_lp", "fjord_regions_20260926_v2_lp")}
for slug in sys.argv[1:]:
    fd, pd, frd = FLD[slug]
    P = np.load(RF / pd / f"{slug}_partition.npz")
    cls, lake_id = P["cls"], P["lake_id"]
    F = np.load(RF / fd / f"{slug}_uplift_field.npz")
    ut, ug = F["upl_type"], F["upl_group"]
    water17 = np.isin(cls, (0, 1, 2)) | (lake_id > 0)
    lab17, n17 = ndimage.label(~water17, np.ones((3, 3), bool))
    sz17 = np.bincount(lab17.ravel(), minlength=n17 + 1)
    main17 = int(np.argmax(sz17[1:]) + 1)
    land_inv = ~np.isin(cls, (0, 1, 2, 3)) & (lake_id == 0)
    lab, n = ndimage.label(land_inv, np.ones((3, 3), bool))
    reg = np.load(RF / frd / f"{slug}_fjord_regions.npz")["region"] if frd else None
    rows = {r["body"]: r for r in INV["islands"] if r["sheet"] == slug}
    objs = ndimage.find_objects(lab)
    print(slug, "v17 components", n17, "main", main17, "inv bodies", n)
    lakeisl = []
    for b, r in sorted(rows.items(), key=lambda kv: -kv[1]["area_km2"]):
        sl = objs[b - 1]
        sl2 = (slice(max(0, sl[0].start - 3), sl[0].stop + 3), slice(max(0, sl[1].start - 3), sl[1].stop + 3))
        m = lab[sl2] == b
        ring = ndimage.binary_dilation(m, np.ones((3, 3), bool), 2) & ~m & ~land_inv[sl2]
        c_ring = cls[sl2][ring]; l_ring = lake_id[sl2][ring]
        n_lake = int(((l_ring > 0) | (c_ring == 2)).sum()); n_sea = int((c_ring == 0).sum()); n_ch = int((c_ring == 3).sum()); n_fj = int((c_ring == 1).sum())
        l17 = np.unique(lab17[sl2][m])
        in_main = main17 in l17.tolist()
        fj = int((reg[sl2][m] > 0).sum()) if reg is not None else 0
        t = ut[sl2][m]
        lake_frac = n_lake / max(n_lake + n_sea + n_fj, 1)
        if lake_frac > 0.5:
            lakeisl.append(b)
        if r["eligible"] or r.get("authored_exception") or lake_frac > 0.5:
            if in_main or fj or lake_frac > 0.05 or len(l17) > 1 or n_ch:
                print(f"  body {b} {r['gazetteer_id']} {r['name']} {r['area_km2']:.0f} km2 elig={r['eligible']} v17comps={l17.tolist()[:5]} in_main17={in_main} "
                      f"ring lake/sea/fjord/chan={n_lake}/{n_sea}/{n_fj}/{n_ch} fjord_region_px={fj} t1={int((t == 1).sum())} t2={int((t == 2).sum())} t3={int((t == 3).sum())} cyx={r['centroid_yx']}")
    print(" lake-ringed bodies:", lakeisl, [(b, rows[b]["area_km2"], rows[b]["eligible"]) for b in lakeisl if rows[b]["area_km2"] >= 100])
    # v17 island groups not in eligible bodies
    g3 = np.unique(ug[ut == 3])
    orphan = []
    for g in g3:
        mm = (ug == g) & (ut == 3)
        bs = np.unique(lab[mm]); bs = bs[bs > 0]
        el = [int(b_) for b_ in bs if rows.get(int(b_), {}).get("eligible")]
        if len(bs) != 1 or not el:
            orphan.append((int(g), int(mm.sum()), [(int(b_), rows.get(int(b_), {}).get("size_bin"), rows.get(int(b_), {}).get("eligible")) for b_ in bs][:5]))
    print(" v17 island groups:", g3.size, "not 1:1 with an eligible body:", len(orphan))
    for o in orphan[:60]:
        print("   ", o)
