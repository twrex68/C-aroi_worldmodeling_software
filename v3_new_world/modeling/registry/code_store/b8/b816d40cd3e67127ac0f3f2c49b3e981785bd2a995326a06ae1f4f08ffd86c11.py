"""agent_D: information only -- how smooth is the graded approach, and would keeping a fraction k of the model's carving
under the floor (z' = F - k (F - z)) still pass the frozen proof? Post hoc on the full-sheet v7 final (complex 14) and on
the window-A v23 final. Not in v24."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MOD = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling")
sys.path.insert(0, str(MOD / "scripts")); sys.path.insert(0, str(HERE / "v24"))
import l3_mountain_lem_v24 as D  # noqa: E402

RF = MOD / "intermediates" / "rf1"
BBOX = [2410, 2493, 5395, 5497]
F = np.load(RF / "uplift_field_20260926_v6_lp" / "lp_uplift_field.npz")
Pc = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz")["cls"]
nt = D.G.NativeTransform.from_json(RF / "c1/refit_drymatched_20260918/lp/candidate_transform.json")
zr_all = np.load(RF / "partition_20260924_v17d_lp" / "lp_elev_feathered.npy", mmap_mode="r")
cases = [("full sheet v7", RF / "mountain_lem_20260926_v7_lp", (2330, 5310, 250, 280), True),
         ("window A v23", HERE / "runs" / "w_v23", (2300, 5300, 300, 300), False)]
res = {}
for name, run, (Y0, X0, HH, WW), full in cases:
    sw = (slice(Y0, Y0 + HH), slice(X0, X0 + WW))
    prot = F["protect"][sw].copy(); pcol = F["pass_col"][sw].copy(); zs = F["z_start"][sw].astype(np.float32)
    cls = Pc[sw]; z_rec = zr_all[sw].astype(np.float32)
    rows = D.pass_geometry(cls, prot, pcol, z_rec, zs, nt, Y0, X0)
    r = [q for q in rows if q["bbox"] == BBOX][0]
    if full:
        zf = np.load(run / "lp_lem.npy", mmap_mode="r")[sw].astype(np.float32); dom = np.load(run / "lp_lem_domain.npy", mmap_mode="r")[sw]
        fr = np.load(run / "pass_frame_v19.npz"); rel = fr["released"][sw]; crest = fr["crest"][sw]
    else:
        zf = np.load(run / "lp_lem.npy").astype(np.float32); dom = np.load(run / "lp_lem_domain.npy")
        fr = np.load(run / "pass_frame_v19.npz"); rel = fr["released"]; crest = fr["crest"]
    prot_d = (prot & ~rel) | crest
    Fl, reg = D.pass_ramp_floor(r)
    bs = r["bs"]
    lim = np.where(r["cx"], r["Hc"] + r["tol"], r["ctrl_med"] + r["tol"])
    nv = np.minimum(np.minimum(Fl, np.where(r["cx"], r["Hc"] - D.PASS_GRADE_MIN * r["gc"] * 1000.0, np.inf)), lim)
    zb0 = zf[bs].astype(np.float64)
    md = reg & dom[bs] & ~prot_d[bs] & ~r["crest"] & np.isfinite(nv) & (zb0 < nv)
    out = {}
    for k in (0.0, 0.03, 0.05, 0.10, 0.20):
        z = zf.copy(); zb = z[bs]
        zb[md] = (nv - k * (nv - zb0))[md].astype(np.float32)
        p, _ = D.pass_route_proof(z, r)
        zz = zb.astype(np.float64)
        ew = np.abs(np.diff(zz, axis=1)); mm = md[:, 1:] & md[:, :-1]
        out[k] = dict(ok=p.get("ok"), max_grade=(p.get("route") or {}).get("max_grade"), usable=p.get("usable_crest_share"),
                      ew_step_raised_p50_m=round(float(np.median(ew[mm])), 1) if mm.any() else None,
                      ew_step_raised_p90_m=round(float(np.percentile(ew[mm], 90)), 1) if mm.any() else None)
    ew0 = np.abs(np.diff(zb0, axis=1)); mm = md[:, 1:] & md[:, :-1]
    out["before (the model surface of those cells)"] = dict(ew_step_raised_p50_m=round(float(np.median(ew0[mm])), 1), ew_step_raised_p90_m=round(float(np.percentile(ew0[mm], 90)), 1))
    res[name] = out
    print(name, json.dumps(out, indent=0))
json.dump(res, open(HERE / "diag" / "texture_probe.json", "w"), indent=1, default=str)
