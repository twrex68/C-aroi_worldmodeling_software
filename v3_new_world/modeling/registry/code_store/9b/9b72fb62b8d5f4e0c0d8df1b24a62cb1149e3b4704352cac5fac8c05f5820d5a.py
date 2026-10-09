import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
import cearoi_native_geom_v1 as G
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
for slug, fld, frd, part in (("kethara", "uplift_field_20260927_v1_kethara", "fjord_regions_20260927_v1_kethara", "partition_20260924_v17d_kethara"),
                             ("lp", "uplift_field_20260926_v6_lp", "fjord_regions_20260926_v2_lp", "partition_20260924_v17d_lp")):
    F = np.load(RF / fld / f"{slug}_uplift_field.npz")
    print(slug, "field keys", F.files)
    upl = F["upl_type"]; print(" shape", upl.shape, "type counts", {int(k): int(v) for k, v in zip(*np.unique(upl, return_counts=True))})
    FR = np.load(RF / frd / f"{slug}_fjord_regions.npz")
    print(" regions keys", FR.files, {k: (FR[k].shape, FR[k].dtype) for k in FR.files})
    P = np.load(RF / part / f"{slug}_partition.npz")
    cls = P["cls"]
    m1 = upl == 1
    print(" cls of type1", {int(k): int(v) for k, v in zip(*np.unique(cls[m1], return_counts=True))})
    fam = F["family"]
    print(" fam of type1", {int(k): int(v) for k, v in zip(*np.unique(fam[m1], return_counts=True))})
    ys, xs = np.nonzero(m1); print(" bbox", ys.min(), ys.max(), xs.min(), xs.max())
    grp = F["upl_group"][m1]; print(" groups", np.unique(grp).size, np.unique(grp)[:50])
    w = FR["w"]; print(" w>=0.8 on type1", int((m1 & (w >= 0.8)).sum()), "w stats", float(w[m1].min()), float(w[m1].max()))
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    print(" mean_step_km", nt.mean_step_km())
    print(" accf type1 p50", float(np.median(F["acc_crit_km2"][m1])), "k_mult", float(np.median(F["k_mult"][m1])), "d_mult", float(np.median(F["d_mult"][m1])), "u", float(np.median(F["u_shape"][m1])))
    tj = json.loads((RF / frd / "fjord_regions.json").read_text(encoding="utf-8"))
    print(" regions json keys", list(tj.keys())[:20])
