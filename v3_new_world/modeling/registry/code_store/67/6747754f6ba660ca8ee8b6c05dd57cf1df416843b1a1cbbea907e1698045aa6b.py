"""agent_D: prototype the graded approach floor (the pass ramp) post hoc on the full-sheet final of complex 14 and rerun
the driver's own proof. F(x) = max over crest cells c of (Hc(c) - g * geodesic(c, x)) inside the complex + zones; the
domain cells of the region under F are raised to it (the crest, held cells untouched); g = 0.9 x the route grade limit."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix, vstack, hstack
from scipy.sparse.csgraph import dijkstra

MOD = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling")
sys.path.insert(0, str(MOD / "scripts"))
import l3_mountain_lem_v23 as D  # noqa: E402

RF = MOD / "intermediates" / "rf1"
LEM = RF / "mountain_lem_20260926_v7_lp"
BBOX = [2410, 2493, 5395, 5497]
Y0, X0, HH, WW = 2330, 5310, 250, 280
sw = (slice(Y0, Y0 + HH), slice(X0, X0 + WW))
F = np.load(RF / "uplift_field_20260926_v6_lp" / "lp_uplift_field.npz")
prot = F["protect"][sw].copy(); pcol = F["pass_col"][sw].copy(); zs = F["z_start"][sw].astype(np.float32)
P = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz"); cls = P["cls"][sw]
z_rec = np.load(RF / "partition_20260924_v17d_lp" / "lp_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float32)
nt = D.G.NativeTransform.from_json(D.RF / "c1/refit_drymatched_20260918/lp/candidate_transform.json")
zfin = np.load(LEM / "lp_lem.npy", mmap_mode="r")[sw].astype(np.float32)
dom = np.load(LEM / "lp_lem_domain.npy", mmap_mode="r")[sw]
rows = D.pass_geometry(cls, prot, pcol, z_rec, zs, nt, Y0, X0)
r = [q for q in rows if q["bbox"] == BBOX][0]


def ramp_floor(r, g):
    bs = r["bs"]; cx = r["cx"]; dyk, dxk = r["dyk"], r["dxk"]
    reg = cx.copy()
    for z_ in r["zones"]:
        reg |= z_
    G_, idx, ys, xs = D._grid_graph(reg, dyk, dxk)
    n = ys.size
    cr = r["crest"] & reg
    ci = idx[cr]
    hc = np.asarray(r["Hc"], np.float64)[cr]
    off = (hc.max() - hc) / (g * 1000.0) + 1e-9          # km: a lower crest cell starts "further" from the virtual top
    Vrow = csr_matrix((off, (np.zeros(ci.size, np.int64), ci)), shape=(1, n))
    Gv = vstack([hstack([G_, csr_matrix((n, 1))]), hstack([Vrow, csr_matrix((1, 1))])]).tocsr()
    dd = dijkstra(Gv, directed=True, indices=n)[:n]
    Fl = np.full(cx.shape, -np.inf)
    Fl[ys, xs] = hc.max() - g * 1000.0 * dd
    return Fl, reg


for g in (0.225, 0.20):
    Fl, reg = ramp_floor(r, g)
    bs = r["bs"]
    z = zfin.copy()
    zb = z[bs]
    mod = reg & dom[bs] & ~r["crest"] & (zb < Fl)
    rel_ = r["rel"] if "rel" in r else None
    # released cells stay PASS_GRADE_MIN below their crest (the pass fit's cap)
    cap = np.where(r["cx"], r["Hc"] - D.PASS_GRADE_MIN * r["gc"] * 1000.0, np.inf)
    newv = np.minimum(Fl, cap)
    fill = (newv - zb)[mod]
    zb[mod] = newv[mod].astype(np.float32)
    out, path = D.pass_route_proof(z, r)
    print(f"g={g}: raised {int(mod.sum())} cells (complex {int((mod & r['cx']).sum())}, zones {int((mod & ~r['cx']).sum())}); fill m p50/p90/max",
          [round(float(np.percentile(fill, q)), 1) for q in (50, 90)], round(float(fill.max()), 1))
    print(json.dumps({k: out.get(k) for k in ("ok", "ok_route", "ok_usable", "ok_shape", "usable_crest_share", "flat_share", "bottleneck_m",
                                               "bottleneck_foot_m", "bypass", "bypass_foot", "route", "note", "transverse")}, default=str))
    if g == 0.225:
        np.savez_compressed(Path(__file__).resolve().parent / "diag" / "proto_ramp.npz", zb=np.asarray(z[bs], np.float64), mod=mod, Fl=np.where(np.isfinite(Fl), Fl, np.nan),
                            py=np.array(path["y"]) - bs[0].start, px=np.array(path["x"]) - bs[1].start, pz=np.array(path["z"]))
        json.dump(out, open(Path(__file__).resolve().parent / "diag" / "proto_ramp_proof.json", "w"), indent=1, default=str)
