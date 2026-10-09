"""agent_G2: D31 diagnosis on the FULL-SHEET v30 rollout arrays (read-only): which cells make KT-1's e99_lift = 136?
Emulates v30's fallback for group 40001 from the saved raw model (lem_raw) and the field; the region's cells split
into plain / hill (cls 6) / stamps (cls 4, 5, 11) / other."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
LEM = RF / "mountain_lem_20260927_v1_kal_torith"
F = np.load(RF / "uplift_field_20260927_v1_kal_torith" / "kal_torith_uplift_field.npz")
P = np.load(RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")
cls = P["cls"]
rep = json.loads((LEM / "report.json").read_text(encoding="utf-8"))
g30 = [g for g in rep["upland_fit_v30"]["groups"] if g["group"] == 40001][0]
print("report v30 row:", g30)
dom = np.load(LEM / "kal_torith_lem_domain.npy")
zraw = np.load(LEM / "kal_torith_lem_raw.npy", mmap_mode="r")
zfin = np.load(LEM / "kal_torith_lem.npy", mmap_mode="r")
zst = np.load(LEM / "kal_torith_lem_start.npy", mmap_mode="r")
ug = F["upl_group"]; ut = F["upl_type"]
sel = dom & (ut == 2) & (ug == 40001)
print("group cells in domain", int(sel.sum()))
ys, xs = np.nonzero(sel)
zu = np.asarray(zraw)[sel].astype(np.float64)
# zs_fit = the record start after the pass saddles; the field's z_start is the record start before them; the saved
# lem_start is the pre-carve start (raised). The pass cells are outside the region fit domain mostly; use z_start.
zsu = F["z_start"][sel].astype(np.float64)
tm = F["upl_mean"][sel].astype(np.float64); tp = F["upl_peak"][sel].astype(np.float64)
c_ = cls[sel]
print("record-start mean", zsu.mean(), "model mean", zu.mean(), "target mean", tm.mean())
rise = np.maximum(tm - zsu, 0.0)
lam = (tm.mean() - zu.mean()) / max(rise.mean(), 1e-6)
zl = zu + lam * rise
mg = np.maximum(tp - tm, 1e-3)
ab = zl > tm
e = (zl - tm) / mg
e99 = float(np.percentile(e[ab], 99))
print(f"emulated lam {lam:.4f} (report {g30['lam']}), e99_lift {e99:.3f} (report {g30['e99_lift']}), s {min(1, 1 / e99):.4f}")
kinds = {"plain": ~np.isin(c_, (4, 5, 6, 11)), "hill6": c_ == 6, "lone5": c_ == 5, "range4": c_ == 4, "margin11": c_ == 11}
for k, m in kinds.items():
    print(f"  {k}: {int(m.sum())} cells; above-mean {int((ab & m).sum())}; e p50/p90/p99 over above-mean",
          [round(float(np.percentile(e[ab & m], q)), 2) for q in (50, 90, 99)] if (ab & m).any() else None)
thr = e99
top = ab & (e >= thr)
print("top-1% cells (e >= e99):", int(top.sum()), {k: int((top & m).sum()) for k, m in kinds.items()})
# the margin itself: small-margin cells blow e up
for q in (1, 5, 10, 25, 50, 75, 90):
    print(f"  margin tp-tm p{q}: {np.percentile(tp - tm, q):.1f} m")
print("  top-1% cells: margin p10/p50/p90", [round(float(np.percentile((tp - tm)[top], q)), 1) for q in (10, 50, 90)],
      "zl - tm p10/p50/p90", [round(float(np.percentile((zl - tm)[top], q)), 1) for q in (10, 50, 90)])
# e99 over the plain cells only
pl = kinds["plain"]
e99p = float(np.percentile(e[ab & pl], 99))
print(f"e99 over plain cells only: {e99p:.3f} -> s {min(1, 1 / e99p):.4f}")
# the model relief on plain cells: 5-cell relief of raw model (window-free), and of the final
for nm, zz in (("raw", zraw), ("final", zfin)):
    zz = np.asarray(zz)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sub = zz[y0:y1, x0:x1].astype(np.float64)
    r5 = ndimage.maximum_filter(sub, 5) - ndimage.minimum_filter(sub, 5)
    ms = sel[y0:y1, x0:x1]; cs = cls[y0:y1, x0:x1]
    mp = ms & ~np.isin(cs, (4, 5, 6, 11)); mh = ms & (cs == 6)
    print(f"  {nm}: 5-cell relief p50 plain {np.median(r5[mp]):.1f} m, hill {np.median(r5[mh]):.1f} m, all {np.median(r5[ms]):.1f}")
# the margin floor (a): tp' = max(tp, tm + 150)
for SC in (100.0, 150.0, 200.0):
    tp2 = np.maximum(tp, tm + SC)
    mg2 = np.maximum(tp2 - tm, 1e-3)
    e2 = (zl - tm) / mg2
    e99b = float(np.percentile(e2[ab], 99)); e99bp = float(np.percentile(e2[ab & pl], 99))
    s2 = min(1.0, 1.0 / e99b)
    zf2 = tm + s2 * (zl - tm)
    print(f"margin floor {SC:.0f} m: e99 all {e99b:.3f} (s {s2:.4f}), plain-only {e99bp:.3f} (s {min(1, 1 / e99bp):.4f}); cells widened {int((tp2 > tp).sum())} ({(tp2 > tp).mean():.3f})")
