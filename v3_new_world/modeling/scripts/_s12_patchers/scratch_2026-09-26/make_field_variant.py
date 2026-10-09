"""Scratch (2026-09-26): a copy of a Stage C field with test variants on ONE family's range cells (the ET-R07 combing tests).

    python make_field_variant.py <field dir> <slug> <partition> <out dir> [--family 3] [--flat ALPHA]
           [--k-noise AMP] [--u-noise AMP] [--scales 16,8,4] [--window y0 x0 h w]

--flat ALPHA   the start pulled toward a smooth local base (the network forms on a gentle surface)
--k-noise AMP  lithologic heterogeneity: k_mult x exp(AMP * n), n a seeded multi-scale unit noise (clipped +-2.5)
--u-noise AMP  uplift heterogeneity: u_shape x clip(1 + AMP * n, 0.3, 2)
The noise is generated on the window only (a scratch test); scales in km use the sheet's mean step.
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(SCRIPTS))
RF = SCRIPTS.parent / "intermediates/rf1"

ap = argparse.ArgumentParser()
ap.add_argument("field"); ap.add_argument("slug"); ap.add_argument("partition"); ap.add_argument("out")
ap.add_argument("--family", type=int, default=3)
ap.add_argument("--upl-type", type=int, default=0, help="select upland cells of this type instead of a family's range cells")
ap.add_argument("--flat", type=float, default=None)
ap.add_argument("--k-noise", type=float, default=0.0)
ap.add_argument("--k-scale", type=float, default=1.0)
ap.add_argument("--u-noise", type=float, default=0.0)
ap.add_argument("--z-noise", type=float, default=0.0, help="start relief (m) of the multi-scale unit noise")
ap.add_argument("--compress", action="store_true", help="savez_compressed (smaller scratch copies)")
ap.add_argument("--scales", default="16,8,4")
ap.add_argument("--window", nargs=4, type=int, required=True)
ap.add_argument("--step-km", type=float, default=1.5)
ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args()
fld, out = Path(a.field), Path(a.out)
out.mkdir(parents=True, exist_ok=False)
F = np.load(fld / f"{a.slug}_uplift_field.npz")
arrs = {k: F[k] for k in F.files}
cls = np.load(RF / a.partition / f"{a.slug}_partition.npz")["cls"]
y0, x0, h, w = a.window
sw = (slice(y0, y0 + h), slice(x0, x0 + w))
sel_full = ((arrs["upl_type"] == a.upl_type) if a.upl_type else ((arrs["family"] == a.family) & np.isin(cls, (4, 5)))) & ~arrs["protect"].astype(bool)
sel = sel_full[sw]
rep = dict(source=str(fld), family=a.family, window=a.window, px=int(sel.sum()))
rng = np.random.default_rng(a.seed)


def unit_noise():
    acc = np.zeros((h, w))
    wts = []
    for i, sc in enumerate(float(v) for v in a.scales.split(",")):
        sig = max(1.0, sc / a.step_km)
        f_ = ndimage.gaussian_filter(rng.standard_normal((h, w)), sig)
        f_ = (f_ - f_.mean()) / max(f_.std(), 1e-9)
        wt = 0.5 ** i
        acc += wt * f_; wts.append(wt)
    acc /= np.sqrt(sum(wt * wt for wt in wts))
    return np.clip(acc, -2.5, 2.5)


if a.flat is not None:
    zs = arrs["z_start"].astype(np.float64)
    zw = zs[sw]
    base = ndimage.gaussian_filter(ndimage.minimum_filter(zw, size=41), 10)
    base = np.minimum(base, zw)
    znew = zw.copy(); znew[sel] = base[sel] + a.flat * (zw[sel] - base[sel])
    zs[sw] = znew; arrs["z_start"] = zs.astype(F["z_start"].dtype)
    rep["flat"] = dict(alpha=a.flat, mean_before=round(float(zw[sel].mean()), 1), mean_after=round(float(znew[sel].mean()), 1))
if a.k_scale != 1.0:
    km_ = arrs["k_mult"].astype(np.float64); kw_ = km_[sw].copy(); kw_[sel] *= a.k_scale; km_[sw] = kw_; arrs["k_mult"] = km_.astype(F["k_mult"].dtype)
    rep["k_scale"] = a.k_scale
if a.k_noise > 0:
    km = arrs["k_mult"].astype(np.float64); kw = km[sw].copy()
    n = unit_noise()
    kw[sel] = kw[sel] * np.exp(a.k_noise * n[sel])
    km[sw] = kw; arrs["k_mult"] = km.astype(F["k_mult"].dtype)
    rep["k_noise"] = dict(amp=a.k_noise, scales_km=a.scales, k_p10_p50_p90=[round(float(np.percentile(kw[sel], q)), 3) for q in (10, 50, 90)])
if a.z_noise > 0:
    zs = arrs["z_start"].astype(np.float64); zw = zs[sw].copy()
    n = unit_noise()
    zw[sel] = zw[sel] + a.z_noise * n[sel]
    zs[sw] = zw; arrs["z_start"] = zs.astype(F["z_start"].dtype)
    rep["z_noise"] = dict(amp_m=a.z_noise, scales_km=a.scales)
if a.u_noise > 0:
    u = arrs["u_shape"].astype(np.float64); uw = u[sw].copy()
    n = unit_noise()
    uw[sel] = uw[sel] * np.clip(1.0 + a.u_noise * n[sel], 0.3, 2.0)
    u[sw] = uw; arrs["u_shape"] = u.astype(F["u_shape"].dtype)
    rep["u_noise"] = dict(amp=a.u_noise, scales_km=a.scales)
(np.savez_compressed if a.compress else np.savez)(out / f"{a.slug}_uplift_field.npz", **arrs)
shutil.copy(fld / f"{a.slug}_uplift_table.json", out / f"{a.slug}_uplift_table.json")
(out / "variant.json").write_text(json.dumps(rep, indent=1))
print(rep)
