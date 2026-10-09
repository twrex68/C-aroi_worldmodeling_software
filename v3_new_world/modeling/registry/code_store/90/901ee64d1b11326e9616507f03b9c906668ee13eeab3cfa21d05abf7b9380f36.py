"""Debug harness (read-only, scratchpad): reproduce the carve pilot C2 state on lp_mountain up to the floors, then run
the meander step reach by reach with dz checks and timing, to find the catastrophic drop and the cost."""
import sys, time
import numpy as np
from scipy import ndimage
sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
import l3_carve_windows_v1 as CW
import cearoi_operators_v1 as OPS
import cearoi_channels_v1 as CH
import cearoi_seeds_v1 as SS

win = CW.load_window("lp", 3300, 2600)
z0 = win["z0"]; prot = win["protect"]; cls = win["cls"]
fields, meander_ok, mountain, quiet = CW.recipe_fields(win["dist_px"], cls, prot)
water = np.isin(cls, (0, 1, 2)); outlets = water.copy(); outlets[0] = outlets[-1] = True; outlets[:, 0] = outlets[:, -1] = True; outlets &= ~(prot & ~water)
weights = np.clip(win["runoff"] / max(float(win["runoff"][~water].mean()), 1e-6), 0.1, 3.0)
a = 1.0; keys = ("dbg", "C2")
z1, _ = CW.prerelief(z0, fields["prerelief"] * a, prot, water, win["step"], *keys)
z = z1
for sname, acc0, dshare, wshare in CW.SCALES:
    zf, recv, dist_m, acc = CW.network(z, win["geom"], outlets, weights)
    if sname == "fine":
        t = time.perf_counter(); z, nf = CW.fans(z, cls, acc, recv, prot, CW.SCALES[1][1], a, *keys); print(f"fans {nf} in {time.perf_counter()-t:.1f}s; dz max {(z.astype(float)-z0)[~prot].max():.1f}")
        zf, recv, dist_m, acc = CW.network(z, win["geom"], outlets, weights)
    z, chan, cmax = CW.dissect(z, z1, acc, recv, fields["depth"], fields["width"], fields["floor_frac"], acc0, dshare, wshare, prot, ~(cls == 10), a)
    if sname == "mid":
        chan_mid = chan.copy(); zf_mid, recv_mid, dist_mid = zf, recv, dist_m
    if sname == "fine":
        chan_fine = chan.copy()
z, _ = OPS.op_fabric(z, fields["fabric"] * a, 8.0, win["step"], *keys, protect=prot)
z, _ = OPS.op_ridge(z, float(fields["ridge"].max() * a), prot, mountain, *keys)
z, _ = OPS.op_floor(z, chan_fine, prot, 3.0, 8.0, 1.5, *keys)
d = z.astype(float) - z0; print(f"pre-meander: dz min {d[~prot].min():.0f} max {d[~prot].max():.0f}")

# ---- the meander step, instrumented ----
H, W = z.shape
rr = recv_mid.reshape(H, W); slope = np.zeros((H, W)); ok = rr >= 0; zfl = zf_mid.ravel()
slope.ravel()[ok.ravel()] = (zfl[ok.ravel()] - zfl[rr.ravel()[ok.ravel()]]) / np.maximum(dist_mid.ravel()[ok.ravel()], 1.0)
low = chan_mid & meander_ok & np.isin(cls, (12, 10)) & (slope < 0.0008) & ~prot
lab, n = ndimage.label(low, np.ones((3, 3), bool))
sizes = ndimage.sum(low, lab, range(1, n + 1))
print(f"components {n}; >=24 px: {int((sizes>=24).sum())}; >=60: {int((sizes>=60).sum())}; >=150: {int((sizes>=150).sum())}; largest {int(sizes.max())}")
out = z.astype(np.float64); valid = ~prot & ~np.isin(cls, (0, 1, 2, 3))
rng = SS.rng(CW.PROJECT_SEED, "carve-meander", *keys)
t_path = t_mc = t_carve = 0.0; done = 0
for i in np.argsort(-sizes)[:60] + 1:
    comp = lab == i
    if comp.sum() < 24: continue
    t = time.perf_counter(); path = CH._farthest_pair_path(comp); t_path += time.perf_counter() - t
    if path is None or len(path) < 12: continue
    path = np.asarray(path, np.float64)
    L = float(np.sum(np.hypot(*np.diff(path, axis=0).T)))
    width_px = max(1.0, 1.5 * a); corridor = float(np.clip(0.06 * L, 4.0, 18.0))
    t = time.perf_counter()
    course = CH.meander_course(path, CW.PROJECT_SEED, (*keys, "reach", int(i)), corridor, width_px, terrain=out, valid=valid, h=3.0, n_waves=7)
    t_mc += time.perf_counter() - t
    yy = np.clip(np.rint(course[:, 0]).astype(int), 0, H - 1); xx = np.clip(np.rint(course[:, 1]).astype(int), 0, W - 1)
    before = out.copy()
    t = time.perf_counter()
    prof = out[yy, xx] - (3.0 + 4.0 * a)
    prof = np.minimum.accumulate(prof) if out[yy[0], xx[0]] >= out[yy[-1], xx[-1]] else np.minimum.accumulate(prof[::-1])[::-1]
    cm = np.zeros((H, W), bool)
    for k in range(len(yy)):
        if not prot[yy[k], xx[k]]:
            out[yy[k], xx[k]] = min(out[yy[k], xx[k]], prof[k]); cm[yy[k], xx[k]] = True
    if width_px > 1.2:
        dil = ndimage.binary_dilation(cm, iterations=int(round(width_px - 1)))
        bank = dil & ~cm & ~prot
        dd, (iy, ix) = ndimage.distance_transform_edt(~cm, return_indices=True)
        out[bank] = np.minimum(out[bank], out[iy, ix][bank] + 1.0)
    t_carve += time.perf_counter() - t
    dch = out - before
    done += 1
    if dch.min() < -100 or (dch != 0).sum() > 20 * len(yy) + 5000:
        print(f"  REACH {i}: px {int(comp.sum())} course {len(yy)} path {len(path)} L {L:.0f}: dz min {dch.min():.0f}, changed cells {int((dch!=0).sum())}, prof range {prof.min():.0f}..{prof.max():.0f}, surf along course {out[yy,xx].min():.0f}..{before[yy,xx].max():.0f}")
        break
print(f"done {done} reaches: path {t_path:.1f}s meander {t_mc:.1f}s carve {t_carve:.1f}s; dz min now {(out-z0)[~prot].min():.0f}")
