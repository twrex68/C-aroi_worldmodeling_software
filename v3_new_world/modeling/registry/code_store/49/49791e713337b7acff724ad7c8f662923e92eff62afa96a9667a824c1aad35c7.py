"""agent_G2 (read-only): W2 candidates inside KT-1: share, hills, lones, and a proxy of v30's fit on the window
(full-sheet raw model: r_g, e99 of the lift) so the window reproduces the fallback."""
from pathlib import Path
import numpy as np

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
LEM = RF / "mountain_lem_20260927_v1_kal_torith"
F = np.load(RF / "uplift_field_20260927_v1_kal_torith" / "kal_torith_uplift_field.npz")
cls = np.load(RF / "partition_20260924_v17d_kal_torith" / "kal_torith_partition.npz")["cls"]
dom = np.load(LEM / "kal_torith_lem_domain.npy")
zr = np.load(LEM / "kal_torith_lem_raw.npy", mmap_mode="r")
ug = F["upl_group"]; ut = F["upl_type"]; zs0 = F["z_start"]; tmF = F["upl_mean"]; tpF = F["upl_peak"]
H = 400
for (y0, x0) in ((3370, 2760), (3772, 2769), (3700, 2700), (3772, 2900), (3600, 3000), (3850, 2600), (3500, 2500), (3700, 3100)):
    S = (slice(y0, y0 + H), slice(x0, x0 + H))
    m = dom[S] & (ut[S] == 2) & (ug[S] == 40001)
    c = cls[S]
    if m.sum() < 1000:
        print(y0, x0, "few KT-1 cells", int(m.sum())); continue
    zu = np.asarray(zr[S])[m].astype(np.float64); zsu = zs0[S][m].astype(np.float64); tm = tmF[S][m].astype(np.float64); tp = tpF[S][m].astype(np.float64)
    rg = (tm.mean() - zsu.mean()) / max(zu.mean() - zsu.mean(), 1.0)
    rise = np.maximum(tm - zsu, 0.0); lam = (tm.mean() - zu.mean()) / max(rise.mean(), 1e-6)
    zl = zu + lam * rise; ab = zl > tm
    e99 = float(np.percentile(((zl - tm) / np.maximum(tp - tm, 1e-3))[ab], 99)) if ab.any() else 0
    print(y0, x0, dict(kt1=round(float(m.mean()), 3), water=int(np.isin(c, (0, 1, 2)).sum()), hills=int((c == 6).sum()), lones=int((c == 5).sum()),
                       ranges=int((c == 4).sum()), margins=int((c == 11).sum()), rg_proxy=round(rg, 2), e99_proxy=round(e99, 1),
                       margin_p50=round(float(np.median(tp - tm)), 1), rise_p50=round(float(np.median(tm - zsu)), 1)))
