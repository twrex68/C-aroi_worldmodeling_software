"""PROOF-OF-METHOD probe v2 (scratchpad + review plate only; no generation). v1 let the uplifted mass overshoot the
envelope (p99 8,690 m at step 80 on LP: U0 1.2 mm/yr against K 4-6e-6 gives a steady-state relief far above the cap,
and the fixed point could only halve U every 40 steps), so the final clamp would have truncated the tops. v2:
  * the authored cap is enforced EVERY step (crests are held at the envelope; uplift is the supply that keeps them
    there while the valleys deepen) -- the "uplift-to-envelope" reading;
  * U0 from the steady-state relation for the family: U = K A_mid^m S_target, S_target = envelope relief / flank
    length, i.e. ~5e-4 m/yr here (declared; the fixed point trims it every 30 steps, bounded 0.6-1.5x);
  * crest prior sharpened (shape^1.5 with a 0.15 floor) so the divide, not the whole block, carries the uplift;
  * a mesa check: the share of mountain cells within 5 m of the cap (a plateau top) is reported per step block;
  * optional --glacial: none here (scope question ADQ-83).
Usage: python lem_proof_v2.py <out dir> <newrefs dir> <steps> [U0]
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
sys.path.insert(0, str(PROJECT / "v3_new_world/modeling/scripts"))
import cearoi_erosion_v4 as E4              # noqa: E402
import cearoi_f5_metrics_v1 as F5           # noqa: E402
import cearoi_noise_v1 as NZ                # noqa: E402
import l3_carve_windows_v5 as CW            # noqa: E402
import l3_detail_round2_v1 as R2            # noqa: E402
import l3_detail_candidates_v1 as R1        # noqa: E402

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
NEW = Path(sys.argv[2])
STEPS = int(sys.argv[3]) if len(sys.argv) > 3 else 300
U0 = float(sys.argv[4]) if len(sys.argv) > 4 else 5.0e-4
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13); FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 17)
DT = 2.0e4


def hillshade(z, step_km, exag=1.0):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0 / exag)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(s, 0, 1)


def run(name, slug, cy, cx):
    t0 = time.perf_counter()
    win = CW.load_window(slug, cy, cx)
    z0, cls, prot, geom, step = win["z0"], win["cls"], win["protect"], win["geom"], win["step"]
    H, W = z0.shape
    water = np.isin(cls, (0, 1, 2)); outlets = water.copy(); outlets[0] = outlets[-1] = True; outlets[:, 0] = outlets[:, -1] = True
    outlets &= ~(prot & ~water)
    mtn = np.isin(cls, (4, 5)) & ~prot; hill = (cls == 6) & ~prot
    hts13 = RF / ("heights_v13_20260921_v5" if slug == "ela_tarem" else "heights_v13_20260920_v3")
    sl = (slice(win["y0"], win["y0"] + H), slice(win["x0"], win["x0"] + W))
    z13 = np.asarray(np.load(hts13 / f"{slug}_elev_v13.npy", mmap_mode="r")[sl], np.float64)
    lab, n = ndimage.label(mtn | hill)
    base_local = ndimage.minimum(z13, lab, np.arange(n + 1)); top_local = ndimage.maximum(z13, lab, np.arange(n + 1))
    shape = np.zeros((H, W)); ok = lab > 0
    shape[ok] = np.clip((z13[ok] - base_local[lab[ok]]) / np.maximum(top_local[lab[ok]] - base_local[lab[ok]], 1.0), 0, 1)
    shape = 0.15 + 0.85 * shape ** 1.5
    st = np.load(RF / f"opstruct_20260920_v1/{slug}_struct.npz", allow_pickle=True)
    th = np.kron(st["theta_deg"].astype(np.float64), np.ones((96, 96)))
    th = np.pad(th, ((0, max(0, win["y0"] + H - th.shape[0])), (0, max(0, win["x0"] + W - th.shape[1]))), mode="edge")[sl]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    t = np.radians(th); v = -np.sin(t) * xx + np.cos(t) * yy
    lam_px = 18.0 / step
    ridges = np.cos(2 * np.pi * v / lam_px + 3.0 * NZ.value_noise((H, W), 4 * lam_px, name, "ridgephase", octaves=2))
    mod = 1.0 + 0.45 * ridges
    U = np.where(mtn, U0 * shape * mod, np.where(hill, 0.3 * U0 * shape * mod, 0.0))
    kf = R1.class_field(win["dist_px"], R2.K2, z0.shape, smooth_px=48).astype(np.float64)
    cap = win["cap"].astype(np.float64)
    capf = np.where(np.isfinite(cap), cap, np.inf)
    z = np.minimum(z0.astype(np.float64), capf)
    rec = []
    for k in range(STEPS):
        z[~prot] += U[~prot] * DT
        z = np.minimum(z, capf)                                   # v2: crests held at the envelope every step
        zf, rep = E4.erode(z.astype(np.float32), geom=geom, protect=prot.astype(np.uint8), outlets=outlets,
                           params=dict(K=kf, D=2.0e-3, n_steps=1, dt=DT), fill_mode="drain")
        z = np.minimum(zf.astype(np.float64), capf)
        if (k + 1) % 30 == 0:
            for i in range(1, n + 1):
                m = (lab == i) & mtn
                if m.sum() < 200:
                    continue
                capi = cap[m]; fin = np.isfinite(capi)
                if fin.sum() < 100:
                    continue
                target = float(np.percentile(capi[fin], 50)); achieved = float(np.percentile(z[m][fin], 99))
                U[m] *= float(np.clip(target / max(achieved, 1.0), 0.6, 1.5))
            mesa = float((np.isfinite(cap[mtn]) & (z[mtn] > cap[mtn] - 5.0)).mean())
            rec.append(dict(step=k + 1, seconds=round(time.perf_counter() - t0, 1), mtn_p99=round(float(np.percentile(z[mtn], 99)), 0),
                            mtn_mean=round(float(z[mtn].mean()), 0), at_cap_share=round(mesa, 3),
                            band_2_6=round(F5.band_rms(z.astype(np.float32), step, ((2, 6),), mtn)["2-6km"], 1)))
            print(f"  {name} {rec[-1]}", flush=True)
    z = z.astype(np.float32); z[prot] = z0[prot]
    bands = ((2, 6), (6, 15), (15, 40))
    b = max(4, int(round(64.0 / step)))
    dz = np.where(prot, 0.0, z.astype(np.float64) - z0); bm = ndimage.uniform_filter(dz, b)
    out = dict(name=name, slug=slug, step_km=step, steps=STEPS, U0=U0, seconds=round(time.perf_counter() - t0, 1),
               band_base=F5.band_rms(z0, step, bands, mtn), band_lem=F5.band_rms(z, step, bands, mtn),
               mtn_mean_base=round(float(z0[mtn].mean()), 1), mtn_mean_lem=round(float(z[mtn].mean()), 1),
               mtn_p99_base=round(float(np.percentile(z0[mtn], 99)), 1), mtn_p99_lem=round(float(np.percentile(z[mtn], 99)), 1),
               at_cap_share=round(float((np.isfinite(cap[mtn]) & (z[mtn] > cap[mtn] - 5.0)).mean()), 3),
               plain_mean_dz=round(float(dz[(cls == 12) & ~prot].mean()), 2),
               block64_mean_dz_mtn_p50_min=[round(float(np.percentile(bm[mtn], 50)), 1), round(float(bm[mtn].min()), 1)],
               network=F5.network_stats(z, geom, outlets, 40.0)[0], fixed_point=rec)
    np.save(OUT / f"lem_{name}.npy", z)
    return win, z, out


results = {}; tiles = []
alps = Image.open(NEW / "new_3.jpg").convert("RGB").crop((1180, 1330, 1880, 1830))
for name, slug, cy, cx in (("lp_mountain", "lp", 3300, 2600), ("et_mountain", "ela_tarem", 5200, 3890)):
    win, z, out = run(name, slug, cy, cx); results[name] = out
    z0, step = win["z0"], win["step"]
    c = (slice(774, 1274), slice(674, 1374))
    for lab_, zz in (("base", z0), ("LEM v2", z)):
        tiles.append((Image.fromarray((hillshade(zz[c], step) * 255).astype(np.uint8)).convert("RGB"), f"{name} {lab_} 1:1 ({step:.2f} km/px, fixed light, no exaggeration)"))
    z4 = z.reshape(512, 4, 512, 4).mean(axis=(1, 3)); z04 = z0.reshape(512, 4, 512, 4).mean(axis=(1, 3))
    for lab_, zz in (("base", z04), ("LEM v2", z4)):
        tiles.append((Image.fromarray((hillshade(zz, step * 4) * 255).astype(np.uint8)).convert("RGB").resize((700, 500)), f"{name} {lab_} whole window at {step*4:.1f} km/px"))
tiles.append((alps.resize((700, 500)), "Europe relief (Alps) ~1.8 km/px, native px (reference)"))
cols = 2; rows = (len(tiles) + 1) // 2
plate = Image.new("RGB", (cols * 716 + 8, 40 + rows * 530), (248, 246, 240)); d = ImageDraw.Draw(plate)
d.text((8, 8), f"LEM proof v2: uplift-to-envelope (cap held every step), {STEPS} steps x {DT:.0e} yr, U0 {U0:.1e} m/yr, K by class", font=FB, fill=(0, 0, 0))
for i, (im, lab_) in enumerate(tiles):
    r, cc = divmod(i, cols); x, y = 8 + cc * 716, 40 + r * 530
    plate.paste(im.resize((700, 500)), (x, y)); d.text((x, y + 503), lab_, font=F, fill=(0, 0, 0))
plate.save(OUT / "lem_proof_v2_plate.png")
(OUT / "lem_proof_v2_report.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
for k, v in results.items():
    print(k, {kk: vv for kk, vv in v.items() if kk not in ("fixed_point", "network")}, v["network"])
