"""agent_A2 scratch: is a lone's cone a perfectly smooth analytic surface? For each lone either driver acted on: the cells
the rule changed (vs the flag-off run of the same driver family: v20_off), their distance from the apex (the highest
changed / footprint cell) in km (the native steps at the lone's latitude), and the residual of the changed cells from their
own radial profile (the median height in 0.25-km distance bins, interpolated): a perfectly smooth analytic cone has a
residual ~0 (only the anisotropy of the grid and binning); the model's incisions carried show as a residual.
usage: python smooth_probe.py <window folder> ..."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

SCR = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts"
sys.path.insert(0, SCR)
import cearoi_native_geom_v1 as G  # noqa: E402

RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
S8 = np.ones((3, 3), bool)


def resid(z, zoff, m, dyk, dxk):
    ch = (np.abs(z.astype(np.float64) - zoff) > 0.01)
    if not ch.any():
        return None
    cand = ch | m
    ay, ax = np.unravel_index(np.argmax(np.where(cand, z, -np.inf)), z.shape)
    Y, X = np.mgrid[0:z.shape[0], 0:z.shape[1]]
    d = np.hypot((Y - ay) * dyk, (X - ax) * dxk)
    dc, zc = d[ch], z[ch].astype(np.float64)
    bins = np.floor(dc / 0.25).astype(int)
    med = {b: float(np.median(zc[bins == b])) for b in np.unique(bins)}
    prof = np.array([med[b] for b in bins])
    r = zc - prof
    # cells alone in their bin carry no information (residual 0 by construction): the share of informative cells
    cnt = {b: int((bins == b).sum()) for b in np.unique(bins)}
    info = np.array([cnt[b] > 1 for b in bins])
    return dict(changed_px=int(ch.sum()), apex_yx=[int(ay), int(ax)],
                residual_rms_m=round(float(np.sqrt(np.mean(r[info] ** 2))) if info.any() else 0.0, 1),
                share_within_1m=round(float((np.abs(r[info]) < 1.0).mean()) if info.any() else 1.0, 3), informative_px=int(info.sum()))


def main(win):
    win = Path(win)
    r20 = json.loads((win / "v20_lp/report.json").read_text(encoding="utf-8"))
    r2c = json.loads((win / "v20c_lp/report.json").read_text(encoding="utf-8"))
    slug = r20["slug"]
    y0, x0, h, w = r20["window"]
    nt = G.NativeTransform.from_json(RF / f"c1/refit_drymatched_20260918/{slug}/candidate_transform.json")
    cls = np.load(RF / r20["partition"] / f"{slug}_partition.npz")["cls"][y0:y0 + h, x0:x0 + w]
    lab = ndimage.label(cls == 5, S8)[0]
    zoff = np.load(win / "v20_off" / f"{slug}_lem.npy").astype(np.float64)
    z20 = np.load(win / "v20_lp" / f"{slug}_lem.npy")
    z2c = np.load(win / "v20c_lp" / f"{slug}_lem.npy")
    acted = sorted({c["lone"] for c in r20["lone_prominence_v19"]["acted"]} | {c["lone"] for c in r2c["lone_prominence_v19"]["acted"]})
    for li in acted:
        ys, xs = np.nonzero(lab == li)
        lat = float(np.asarray(nt.latlon(ys.mean() + y0, xs.mean() + x0)[0]))
        dyk, dxk = (float(v) for v in nt.step_km(lat))
        pad = 12
        sl = (slice(max(0, ys.min() - pad), ys.max() + pad + 1), slice(max(0, xs.min() - pad), xs.max() + pad + 1))
        m = lab[sl] == li
        a = resid(z20[sl], zoff[sl], m, dyk, dxk)
        b = resid(z2c[sl], zoff[sl], m, dyk, dxk)
        print(f"{win.name} lone win#{li} ({int(m.sum())} px, steps {dyk:.3f}/{dxk:.3f} km): v20 {a}  |  v20c {b}")


if __name__ == "__main__":
    for w_ in sys.argv[1:]:
        main(w_)
