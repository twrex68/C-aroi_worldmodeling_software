"""agent_D: the full-sheet preview of --pass-ramp on the LP v7 final (post hoc, no model run). v24's graded approach is
post-model (the tile signature is v23's, the flag-off path bit-exact), so a full-sheet v24 run resuming the v7 tiles
would apply it to exactly this surface. Rebuilds every pass row on the full sheet, proves all shaped complexes on the v7
final, applies v24's own pass_ramp_floor to the failing ones as the driver does, and re-proves all of them."""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MOD = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling")
sys.path.insert(0, str(MOD / "scripts")); sys.path.insert(0, str(HERE / "v24"))
import l3_mountain_lem_v24 as D  # noqa: E402

t0 = time.perf_counter()
RF = MOD / "intermediates" / "rf1"
LEM = RF / "mountain_lem_20260926_v7_lp"
F = np.load(RF / "uplift_field_20260926_v6_lp" / "lp_uplift_field.npz")
prot = F["protect"]; pcol = F["pass_col"]; zs = F["z_start"].astype(np.float32); ceil = F["ceiling"].astype(np.float64)
P = np.load(RF / "partition_20260924_v17d_lp" / "lp_partition.npz"); cls = P["cls"]
z_rec = np.load(RF / "partition_20260924_v17d_lp" / "lp_elev_feathered.npy").astype(np.float32)
nt = D.G.NativeTransform.from_json(RF / "c1/refit_drymatched_20260918/lp/candidate_transform.json")
z = np.load(LEM / "lp_lem.npy").astype(np.float32)
dom = np.load(LEM / "lp_lem_domain.npy")
fr_ = np.load(LEM / "pass_frame_v19.npz")
prot_d = (prot & ~fr_["released"]) | fr_["crest"]      # the driver's prot after the pass saddles block (released: unheld; crest: held)
rep = json.load(open(LEM / "report.json", encoding="utf-8"))
rows = D.pass_geometry(cls, prot, pcol, z_rec, zs, nt, 0, 0)
shaped = [r for r in rows if not r["skip"]]
print("rows", len(rows), "shaped", len(shaped), f"{time.perf_counter() - t0:.0f} s")
old = {c["id"]: c for c in rep["pass_saddles_v19"]["complexes"]}
before = {}
for r in shaped:
    p, _ = D.pass_route_proof(z, r)
    before[r["id"]] = p
    o = old[r["id"]]
    assert o["bbox"] == r["bbox"] and o.get("ok") == p.get("ok") and o.get("usable_crest_share") == p.get("usable_crest_share"), r["id"]
print("the report's proofs reproduced on the v7 final for all", len(shaped))
z0 = z.copy()
ramp = []
for r in shaped:                                   # the driver's v24 block (dom: the final domain, which excludes every held cell)
    if r["s2"] is None:
        continue
    p0 = before[r["id"]]
    if p0.get("route") is not None and p0.get("ok_usable"):
        continue
    Fl, reg = D.pass_ramp_floor(r)
    bs = r["bs"]; zb = z[bs]; cb = ceil[bs]
    lim = np.where(r["cx"], r["Hc"] + r["tol"], r["ctrl_med"] + r["tol"])
    nv = np.minimum(np.minimum(Fl, np.where(r["cx"], r["Hc"] - D.PASS_GRADE_MIN * r["gc"] * 1000.0, np.inf)), lim)
    md = reg & dom[bs] & ~prot_d[bs] & ~r["crest"] & np.isfinite(nv) & (zb.astype(np.float64) < nv)
    fill = (nv - zb.astype(np.float64))[md]
    lift = md & np.isfinite(cb) & (cb < nv)
    zb[md] = nv[md].astype(np.float32)
    ramp.append(dict(id=r["id"], raised_px=int(md.sum()), raised_complex_px=int((md & r["cx"]).sum()), raised_zone_px=int((md & ~r["cx"]).sum()),
                     fill_m_p50_p90_max=[round(float(np.percentile(fill, 50)), 1), round(float(np.percentile(fill, 90)), 1), round(float(fill.max()), 1)],
                     ceiling_lower_than_floor_px=int(lift.sum()), classes={int(k): int(v) for k, v in zip(*np.unique(cls[bs][md], return_counts=True))}))
print("ramped:", ramp)
chg = z != z0
print("changed cells on the sheet:", int(chg.sum()), "all in the domain:", bool(dom[chg].all()), "none held by the driver:", bool(not prot_d[chg].any()), "released:", int(fr_["released"][chg].sum()))
tab = []
for r in shaped:
    p1, path = D.pass_route_proof(z, r)
    p0 = before[r["id"]]
    same = json.dumps(p0, sort_keys=True, default=str) == json.dumps(p1, sort_keys=True, default=str)
    rt = p1.get("route") or {}
    tab.append(dict(id=r["id"], ok_before=p0.get("ok"), ok_after=p1.get("ok"), row_identical=same, max_grade=rt.get("max_grade"),
                    counter=rt.get("counter_climb_m"), usable=p1.get("usable_crest_share"), flat=p1.get("flat_share"),
                    bypass=[p1.get("bypass"), p1.get("bypass_foot")], col=rt.get("max_m"), drop=rt.get("drop_to_sides_m"), len_km=rt.get("length_km")))
    print(tab[-1])
print("pass_route_proof gate after:", all(t["ok_after"] is not False for t in tab), f"{time.perf_counter() - t0:.0f} s")
json.dump(dict(ramp=ramp, table=tab, changed_px=int(chg.sum())), open(HERE / "diag" / "fullsheet_preview.json", "w"), indent=1, default=str)
