import json, sys
from pathlib import Path
import numpy as np
S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import cearoi_native_geom_v1 as G
RF = S.parent / "intermediates/rf1"
REFIT = RF / "c1/refit_drymatched_20260918"
TEN = ["alturasia", "arisca_ulthwain", "ela_tarem", "kal_torith", "kal_ushar", "karas_guran", "kethara", "lp", "maris", "sironia"]
def ep(s):
    if s == "lp": return RF / "heights_v15_20260921_v1/lp_elev_v15.npy"
    if s == "ela_tarem": return RF / "heights_v14_20260921_v2/ela_tarem_elev_v14.npy"
    return RF / f"heights_v14_20260920_v1/{s}_elev_v14.npy"
def pp(s):
    return RF / ("partition_20260920_v4" if s == "polnaria" else "partition_20260920_v3") / f"{s}_partition.npz"
rc = json.loads((RF / "final_rechecks_20260921_v1.json").read_text(encoding="utf-8"))
tot = 0
for s in TEN + ["polnaria"]:
    z = np.load(ep(s), mmap_mode="r")
    P = np.load(pp(s))
    keys = {k: (P[k].dtype.str, P[k].shape) for k in P.files}
    land = P["land_final"].astype(bool)
    if s != "polnaria":
        nt = G.NativeTransform.from_json(REFIT / s / "candidate_transform.json")
        dy, dx = nt.mean_step_km()
        la = nt.lat_field()
        latr = (float(la[land].min()), float(la[land].max()))
    else:
        fit = RF / "polnaria_20260918_v4/fit2/polnaria_fit.json"
        pa = G.PolnariaAzeq.from_json(fit); dy = dx = pa.radial_km; latr = None
    lk = rc["sheets"][s].get("lake_levels_m")
    print(f"{s:16s} z {z.dtype} {z.shape}  step {dy:.3f}x{dx:.3f} km  land {land.mean():.3f} ({land.sum()/1e6:.1f} Mpx) lat {latr}")
    print(f"      partition keys: {keys}")
    print(f"      lakes: {lk}")
    tot += land.sum()
print("total land px", tot / 1e6, "M")
print("rechecks sheet keys:", list(rc["sheets"]["lp"].keys()))
