"""agent_D: diagnose LP pass complex 14 (mountain_lem_20260926_v7_lp) on the full-sheet arrays.
Rebuilds the driver's pass_geometry row (imported from l3_mountain_lem_v23) on a window holding the padded bbox, reruns
pass_route_proof on the final surface (must reproduce the report), then measures why no route exists."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

MOD = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling")
sys.path.insert(0, str(MOD / "scripts"))
import l3_mountain_lem_v23 as D  # noqa: E402

RF = MOD / "intermediates" / "rf1"
LEM = RF / "mountain_lem_20260926_v7_lp"
FLD = RF / "uplift_field_20260926_v6_lp" / "lp_uplift_field.npz"
PART = RF / "partition_20260924_v17d_lp"
OUT = Path(__file__).resolve().parent / "diag"
OUT.mkdir(exist_ok=True)
BBOX = [2410, 2493, 5395, 5497]
Y0, X0, HH, WW = 2330, 5310, 250, 280        # the diagnosis window (holds the padded bbox with margin)
sw = (slice(Y0, Y0 + HH), slice(X0, X0 + WW))

F = np.load(FLD)
prot = F["protect"][sw].copy(); pcol = F["pass_col"][sw].copy(); zs = F["z_start"][sw].astype(np.float32)
P = np.load(PART / "lp_partition.npz"); cls = P["cls"][sw]
z_rec = np.load(PART / "lp_elev_feathered.npy", mmap_mode="r")[sw].astype(np.float32)
nt = D.G.NativeTransform.from_json(D.RF / "c1/refit_drymatched_20260918/lp/candidate_transform.json")
zfin = np.load(LEM / "lp_lem.npy", mmap_mode="r")[sw].astype(np.float32)
zraw = np.load(LEM / "lp_lem_raw.npy", mmap_mode="r")[sw].astype(np.float32)
zst = np.load(LEM / "lp_lem_start.npy", mmap_mode="r")[sw].astype(np.float32)
dom = np.load(LEM / "lp_lem_domain.npy", mmap_mode="r")[sw]
fr = np.load(LEM / "pass_frame_v19.npz"); rel_f = fr["released"][sw]; crest_f = fr["crest"][sw]
rep = json.load(open(LEM / "report.json", encoding="utf-8"))
c14 = [c for c in rep["pass_saddles_v19"]["complexes"] if c["id"] == 14][0]

rows = D.pass_geometry(cls, prot, pcol, z_rec, zs, nt, Y0, X0)
r = [q for q in rows if q["bbox"] == BBOX][0]
print("row", r["id"], r["px"], r["skip"], r["mode"], "dyk dxk", round(r["dyk"], 4), round(r["dxk"], 4), "L_app", r["L_app_km"], "zones", r["zone_px"])
out, path = D.pass_route_proof(zfin, r)
chk = {k: (out.get(k), c14.get(k)) for k in ("bottleneck_m", "usable_crest_share", "max_over_crest_ceiling_m", "z_p5_p50_p95", "flat_share", "route")}
print("proof reproduced:", chk)
bs = r["bs"]; cx = r["cx"]; dyk, dxk = r["dyk"], r["dxk"]
z1, z2 = r["zones"]; reg = cx | z1 | z2
zb = zfin[bs].astype(np.float64)
lim = np.where(cx, r["Hc"] + r["tol"], r["ctrl_med"] + r["tol"])
src_m = z1 & (zb <= np.percentile(zb[z1], 25)); dst_m = z2 & (zb <= np.percentile(zb[z2], 25))
sub = reg & (zb <= lim + 0.01)
lb, nl = ndimage.label(sub, D.S8_)
same = np.intersect1d(np.unique(lb[src_m & sub]), np.unique(lb[dst_m & sub]))
print("sub-graph (<= control+tol): cells", int(sub.sum()), "of region", int(reg.sum()), "components", nl, "src&dst share a component:", bool((same > 0).any()))
print("src cells", int((src_m & sub).sum()), "dst cells", int((dst_m & sub).sum()), "src z p25", round(float(np.percentile(zb[z1], 25)), 1), "dst z p25", round(float(np.percentile(zb[z2], 25)), 1))

# ---- the graph of sub with grades
G_, idx, ys, xs = D._grid_graph(sub, dyk, dxk, zb, D.PASS_CLIMB_W)
Gc = G_.tocoo(); a_, b_ = Gc.row, Gc.col
ln = np.hypot((ys[b_] - ys[a_]) * dyk, (xs[b_] - xs[a_]) * dxk) * 1000.0
gr = np.abs(zb[ys[b_], xs[b_]] - zb[ys[a_], xs[a_]]) / np.maximum(ln, 1e-6)
n = ys.size
src = idx[src_m & sub]; dst = idx[dst_m & sub]


# minimax grade (union-find over edges sorted by grade)
def find(p, i):
    while p[i] != i:
        p[i] = p[p[i]]; i = p[i]
    return i


par = np.arange(n + 2)
S_, T_ = n, n + 1
for s in src:
    par[find(par, s)] = find(par, S_)
for t in dst:
    par[find(par, t)] = find(par, T_)
order = np.argsort(gr, kind="stable")
g_star = None
for e in order:
    ra, rb = find(par, a_[e]), find(par, b_[e])
    if ra != rb:
        par[ra] = rb
    if find(par, S_) == find(par, T_):
        g_star = float(gr[e]); e_star = int(e)
        break
print("BOTTLENECK GRADE (the minimal max-step that connects the sides inside the sub-graph):", round(g_star, 4))

# reachability at the frozen limit (undirected, grade <= 0.25) from src and from dst
keep = gr <= D.PASS_ROUTE_GRADE_MAX
Gk = csr_matrix((np.ones(int(keep.sum())), (a_[keep], b_[keep])), shape=(n, n))
_, labk = __import__("scipy.sparse.csgraph", fromlist=["connected_components"]).connected_components(Gk, directed=False)
A_src = np.isin(labk, np.unique(labk[src])); A_dst = np.isin(labk, np.unique(labk[dst]))
reach_s = np.zeros(sub.shape, bool); reach_d = np.zeros(sub.shape, bool)
reach_s[ys[A_src], xs[A_src]] = True; reach_d[ys[A_dst], xs[A_dst]] = True
print("reachable at <= 0.25: from side 1", int(reach_s.sum()), "from side 2", int(reach_d.sum()))
# the blocking edges: the sub-graph edges from the side-1 reachable set to the rest (grade > 0.25 by construction)
bl = A_src[a_] & ~A_src[b_]
blk_a = np.zeros(sub.shape, bool); blk_b = np.zeros(sub.shape, bool)
blk_a[ys[a_[bl]], xs[a_[bl]]] = True; blk_b[ys[b_[bl]], xs[b_[bl]]] = True
print("frontier edges of the side-1 set:", int(bl.sum()), "grade p10/p50/min", [round(float(np.percentile(gr[bl], q)), 3) for q in (10, 50)], round(float(gr[bl].min()), 3))
bl2 = A_dst[a_] & ~A_dst[b_]
print("frontier edges of the side-2 set:", int(bl2.sum()), "grade min", round(float(gr[bl2].min()), 3) if bl2.any() else None)

# the proof's least-climb path with the grade limit RELAXED
d_, pred, _ = dijkstra(G_, directed=True, indices=src, min_only=True, return_predecessors=True)
j = int(dst[np.argmin(d_[dst])]); pth = [j]
while pred[pth[-1]] >= 0:
    pth.append(int(pred[pth[-1]]))
pth = pth[::-1]
py, px_ = ys[pth], xs[pth]
pz = zb[py, px_]
stp = np.hypot(np.diff(py) * dyk, np.diff(px_) * dxk) * 1000.0
pgr = np.diff(pz) / np.maximum(stp, 1e-6)
print("relaxed least-climb path: cells", len(pth), "length km", round(stp.sum() / 1000, 1), "max z", round(float(pz.max()), 1), "steps > 0.25:", int((np.abs(pgr) > 0.25).sum()), "max |grade|", round(float(np.abs(pgr).max()), 3))

# the minimax-grade path: Dijkstra on edges with grade <= g_star (cost = the proof's cost)
k2 = gr <= g_star + 1e-12
G2 = csr_matrix((G_.tocoo().data[k2], (a_[k2], b_[k2])), shape=(n, n))
d2, pred2, _ = dijkstra(G2, directed=True, indices=src, min_only=True, return_predecessors=True)
okd = np.isfinite(d2[dst])
if not okd.any():   # directedness: the union-find was undirected; try the reverse
    print("minimax path: not reachable directed at g*; using the undirected cost")
    G2 = G2.maximum(G2.T)
    d2, pred2, _ = dijkstra(G2, directed=False, indices=src, min_only=True, return_predecessors=True)
j2 = int(dst[np.argmin(d2[dst])]); p2 = [j2]
while pred2[p2[-1]] >= 0:
    p2.append(int(pred2[p2[-1]]))
p2 = p2[::-1]
qy, qx = ys[p2], xs[p2]; qz = zb[qy, qx]
qst = np.hypot(np.diff(qy) * dyk, np.diff(qx) * dxk) * 1000.0
qgr = np.diff(qz) / np.maximum(qst, 1e-6)
print("minimax path: cells", len(p2), "km", round(qst.sum() / 1000, 1), "max |grade|", round(float(np.abs(qgr).max()), 3), "steps > 0.25:", int((np.abs(qgr) > 0.25).sum()))

# the cells of the too-steep steps on the relaxed path and the minimax path: what they are
ya, xa = bs[0].start, bs[1].start
rel_b = rel_f[bs]; crest_b = crest_f[bs]; rim_b = r["rim"]; spur_b = r["spur"]
zraw_b = zraw[bs].astype(np.float64); zst_b = zst[bs].astype(np.float64); z0_b = None
dom_b = dom[bs]; cls_b = cls[bs]


def cell_info(y, x):
    return dict(y=int(y + ya + Y0), x=int(x + xa + X0), cls=int(cls_b[y, x]), zone=1 if z1[y, x] else 2 if z2[y, x] else 0,
                complex=bool(cx[y, x]), crest=bool(crest_b[y, x]), released=bool(rel_b[y, x]), rim=bool(rim_b[y, x]), spur=bool(spur_b[y, x]),
                domain=bool(dom_b[y, x]), z_final=round(float(zb[y, x]), 1), z_raw=round(float(zraw_b[y, x]), 1), z_start=round(float(zst_b[y, x]), 1),
                z_record=round(float(z_rec[bs][y, x]), 1), q=round(float(r["q"][y, x]), 3), lim=round(float(lim[y, x]), 1))


def steep_steps(yy, xx, zz, gg, name):
    lst = []
    for i in np.nonzero(np.abs(gg) > D.PASS_ROUTE_GRADE_MAX)[0]:
        lst.append(dict(step=int(i), grade=round(float(gg[i]), 3), dz_m=round(float(zz[i + 1] - zz[i]), 1),
                        len_m=round(float(np.hypot((yy[i + 1] - yy[i]) * dyk, (xx[i + 1] - xx[i]) * dxk) * 1000), 1),
                        a=cell_info(yy[i], xx[i]), b=cell_info(yy[i + 1], xx[i + 1])))
    print(name, "steep steps:", len(lst))
    for s in lst[:12]:
        print("  ", s)
    return lst


st_relax = steep_steps(py, px_, pz, pgr, "relaxed least-climb")
st_mm = steep_steps(qy, qx, qz, qgr, "minimax")
# the frontier: classify the lower cell and the upper cell of every blocking edge across the side-1 set
fa = [cell_info(ys[a_[e]], xs[a_[e]]) for e in np.nonzero(bl)[0]]
fb = [cell_info(ys[b_[e]], xs[b_[e]]) for e in np.nonzero(bl)[0]]


def tally(lst, k):
    v, c = np.unique([str(d[k]) for d in lst], return_counts=True)
    return dict(zip(v.tolist(), c.tolist()))


front = dict(inside=dict(cls=tally(fa, "cls"), zone=tally(fa, "zone"), complex=tally(fa, "complex"), released=tally(fa, "released"), crest=tally(fa, "crest"), rim=tally(fa, "rim")),
             outside=dict(cls=tally(fb, "cls"), zone=tally(fb, "zone"), complex=tally(fb, "complex"), released=tally(fb, "released"), crest=tally(fb, "crest"), rim=tally(fb, "rim")))
print("side-1 frontier:", front)

# the profile along the crest-normal: the approach climb per side (zone low ground -> crest), final vs raw vs start
gc = r["gc"]; ga = r["ga"]
for nm, zz_ in (("start", zst_b), ("raw", zraw_b), ("final", zb)):
    sl_ = D._slope_max(zz_, dyk, dxk)
    print(nm, "slope>0.25 share: complex", round(float((sl_[cx] > 0.25).mean()), 3), "zone1", round(float((sl_[z1] > 0.25).mean()), 3),
          "zone2", round(float((sl_[z2] > 0.25).mean()), 3), "crest", round(float((sl_[r["crest"]] > 0.25).mean()), 3))
# the drop geometry: distance crest -> side contact along the route (gc+ga) and the drop
print("half-route km (gc+ga) in the complex p10/p50/p90", [round(float(np.percentile((gc + ga)[cx], q)), 1) for q in (10, 50, 90)])
print("drop m p10/p50/p90", [round(float(np.percentile(r["drop"][cx], q)), 1) for q in (10, 50, 90)])
print("zone z final p5/p25/p50/p95 side1", [round(float(np.percentile(zb[z1], q)), 1) for q in (5, 25, 50, 95)],
      "side2", [round(float(np.percentile(zb[z2], q)), 1) for q in (5, 25, 50, 95)])
print("zone classes side1", tally([dict(c=int(v)) for v in cls_b[z1]], "c"), "side2", tally([dict(c=int(v)) for v in cls_b[z2]], "c"))
print("zone domain share side1", round(float(dom_b[z1].mean()), 3), "side2", round(float(dom_b[z2].mean()), 3))

np.savez_compressed(OUT / "c14_diag.npz", zb=zb, zraw=zraw_b, zst=zst_b, zrec=z_rec[bs], cls=cls_b, cx=cx, cx0=r["cx0"], z1=z1, z2=z2, crest=r["crest"],
                    rim=rim_b, spur=spur_b, rel=rel_b, dom=dom_b, sub=sub, lim=lim, src=src_m, dst=dst_m, reach_s=reach_s, reach_d=reach_d,
                    blk_a=blk_a, blk_b=blk_b, py=py, px=px_, pz=pz, qy=qy, qx=qx, qz=qz, dyk=dyk, dxk=dxk, origin=np.array([ya + Y0, xa + X0]),
                    Hc=r["Hc"], q=r["q"], gc=gc, ga=ga, s1=r["s1"], s2=r["s2"])
json.dump(dict(row=dict(id_window=r["id"], bbox=r["bbox"], dyk=dyk, dxk=dxk, L_app_km=r["L_app_km"], zone_px=r["zone_px"]), proof=out,
               g_star=g_star, steep_relaxed=st_relax, steep_minimax=st_mm, frontier=front,
               relaxed_path=dict(cells=len(pth), km=round(stp.sum() / 1000, 2), max_abs_grade=round(float(np.abs(pgr).max()), 4)),
               minimax_path=dict(cells=len(p2), km=round(qst.sum() / 1000, 2), max_abs_grade=round(float(np.abs(qgr).max()), 4))),
          open(OUT / "c14_diag.json", "w"), indent=1, default=str)
print("saved", OUT)
