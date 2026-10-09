"""PROOF-OF-METHOD probe (scratchpad + review plate only; no generation): uplift-to-envelope landscape evolution on the
two mountain windows (LP, Ela Tarem), to show what steady-state stream-power dissection produces at our resolution,
beside the Alps reference at the same km/px.

Method:
  U(x) = U0 * shape(x) on mountain classes (partition cls 4 range, 5 lone; hills 6 at 0.3x), shape = the v13 crest
         prior normalised 0..1 per range (the dome IS the crest skeleton: its maximum is the stamp's medial axis),
         modulated by a seeded ridge-parallel fabric (1 +/- 0.45, wavelength ~18 km along the OP-STRUCT theta) so that
         broad massifs develop sub-parallel secondary ridges;
  each step: z += U dt on unprotected cells, then engine v4 erode() one step (implicit stream power, sediment,
         diffusion) with K by district class (round-2 table), dt 2e4;
  every 40 steps the per-range 99th-percentile height is compared with the envelope and U is rescaled (bounded 0.5-2x):
         the uplift-to-envelope fixed point; the authored cap (v14 clamp) is applied at the end.
Reports: band relief 2-6/6-15/15-40 km on mountain cells; crest p99 vs envelope; block-mean elevation change over
mountain blocks (the climate-cell question); steps; seconds. Plate: base | LEM at 1:1 and 4x | Alps crop.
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
STEPS = int(sys.argv[3]) if len(sys.argv) > 3 else 160
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13); FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 17)
DT = 2.0e4
U0 = 1.2e-3            # m/yr, Alpine order; rescaled by the fixed point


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
    # crest prior: the v13 base surface itself (dome = distance-to-edge profile), normalised per range component
    hts13 = RF / ("heights_v13_20260921_v5" if slug == "ela_tarem" else "heights_v13_20260920_v3")
    sl = (slice(win["y0"], win["y0"] + H), slice(win["x0"], win["x0"] + W))
    z13 = np.asarray(np.load(hts13 / f"{slug}_elev_v13.npy", mmap_mode="r")[sl], np.float64)
    lab, n = ndimage.label(mtn | hill)
    base_local = ndimage.minimum(z13, lab, np.arange(n + 1))
    top_local = ndimage.maximum(z13, lab, np.arange(n + 1))
    shape = np.zeros((H, W))
    ok = lab > 0
    shape[ok] = np.clip((z13[ok] - base_local[lab[ok]]) / np.maximum(top_local[lab[ok]] - base_local[lab[ok]], 1.0), 0, 1)
    shape = 0.25 + 0.75 * shape ** 0.7           # the whole range rises; the crest most
    # ridge-parallel modulation from OP-STRUCT theta (block field -> pixels)
    st = np.load(RF / f"opstruct_20260920_v1/{slug}_struct.npz", allow_pickle=True)
    th = np.kron(st["theta_deg"].astype(np.float64), np.ones((96, 96)))
    th = np.pad(th, ((0, max(0, win["y0"] + H - th.shape[0])), (0, max(0, win["x0"] + W - th.shape[1]))), mode="edge")[sl]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    t = np.radians(th)
    v = -np.sin(t) * xx + np.cos(t) * yy          # across-ridge coordinate
    lam_px = 18.0 / step
    ridges = np.cos(2 * np.pi * v / lam_px + 3.0 * NZ.value_noise((H, W), 4 * lam_px, name, "ridgephase", octaves=2))
    mod = 1.0 + 0.45 * ridges
    U = np.where(mtn, U0 * shape * mod, np.where(hill, 0.3 * U0 * shape * mod, 0.0))
    kf = R1.class_field(win["dist_px"], R2.K2, z0.shape, smooth_px=48).astype(np.float64)
    cap = win["cap"]
    # per-range envelope from the cap (finite where a range envelope applies)
    z = z0.astype(np.float64).copy()
    rec = []
    for k in range(STEPS):
        z[~prot] += U[~prot] * DT
        zf, rep = E4.erode(z.astype(np.float32), geom=geom, protect=prot.astype(np.uint8), outlets=outlets,
                           params=dict(K=kf, D=2.0e-3, n_steps=1, dt=DT), fill_mode="drain")
        z = zf.astype(np.float64)
        if (k + 1) % 40 == 0:
            # fixed point: rescale U per component so that p99 of z in the component approaches the cap there
            for i in range(1, n + 1):
                m = (lab == i) & mtn
                if m.sum() < 200:
                    continue
                capi = cap[m]; fin = np.isfinite(capi)
                if fin.sum() < 100:
                    continue
                target = float(np.percentile(capi[fin], 50)); achieved = float(np.percentile(z[m][fin], 99))
                r = float(np.clip(target / max(achieved, 1.0), 0.5, 2.0))
                U[m] *= r
            rec.append(dict(step=k + 1, seconds=round(time.perf_counter() - t0, 1),
                            mtn_p99=round(float(np.percentile(z[mtn], 99)), 0), mtn_mean=round(float(z[mtn].mean()), 0)))
            print(f"  {name} step {k+1}: {rec[-1]}", flush=True)
    z = np.minimum(z, cap).astype(np.float32)
    z[prot] = z0[prot]
    # metrics
    bands = ((2, 6), (6, 15), (15, 40))
    out = dict(name=name, slug=slug, step_km=step, steps=STEPS, seconds=round(time.perf_counter() - t0, 1),
               band_base=F5.band_rms(z0, step, bands, mtn), band_lem=F5.band_rms(z, step, bands, mtn),
               mtn_mean_base=round(float(z0[mtn].mean()), 1), mtn_mean_lem=round(float(z[mtn].mean()), 1),
               mtn_p99_base=round(float(np.percentile(z0[mtn], 99)), 1), mtn_p99_lem=round(float(np.percentile(z[mtn], 99)), 1),
               cap_p50_on_mtn=round(float(np.percentile(cap[mtn][np.isfinite(cap[mtn])], 50)), 1) if np.isfinite(cap[mtn]).any() else None,
               plain_mean_dz=round(float((z - z0)[(cls == 12) & ~prot].mean()), 2), fixed_point=rec)
    b = max(4, int(round(64.0 / step)))
    dz = np.where(prot, 0.0, z.astype(np.float64) - z0)
    bm = ndimage.uniform_filter(dz, b)
    out["block64_mean_dz_over_mountain_blocks_p50_min"] = [round(float(np.percentile(bm[mtn], 50)), 1), round(float(bm[mtn].min()), 1)]
    np.save(OUT / f"lem_{name}.npy", z)
    return win, z, out


results = {}
tiles = []
alps = Image.open(NEW / "new_3.jpg").convert("RGB").crop((1180, 1330, 1880, 1830))
for name, slug, cy, cx in (("lp_mountain", "lp", 3300, 2600), ("et_mountain", "ela_tarem", 5200, 3890)):
    win, z, out = run(name, slug, cy, cx)
    results[name] = out
    z0, step = win["z0"], win["step"]
    c = (slice(774, 1274), slice(674, 1374))       # 500x700 at 1:1 near the centre
    for lab_, zz in (("base", z0), ("LEM", z)):
        tiles.append((Image.fromarray((hillshade(zz[c], step) * 255).astype(np.uint8)).convert("RGB"), f"{name} {lab_} 1:1 ({step:.2f} km/px, fixed light, no exaggeration)"))
    z4 = z.reshape(512, 4, 512, 4).mean(axis=(1, 3)); z04 = z0.reshape(512, 4, 512, 4).mean(axis=(1, 3))
    for lab_, zz in (("base", z04), ("LEM", z4)):
        hs = hillshade(zz, step * 4)
        tiles.append((Image.fromarray((hs * 255).astype(np.uint8)).convert("RGB").resize((700, 500)), f"{name} {lab_} whole window at {step*4:.1f} km/px"))
tiles.append((alps.resize((700, 500)), "Europe relief (Alps) ~1.8 km/px, native px (reference)"))
cols = 2; rows = (len(tiles) + 1) // 2
plate = Image.new("RGB", (cols * 716 + 8, 40 + rows * 530), (248, 246, 240)); d = ImageDraw.Draw(plate)
d.text((8, 8), f"LEM proof: uplift-to-envelope stream power, {STEPS} steps x {DT:.0e} yr, K by class, fixed-light hillshade", font=FB, fill=(0, 0, 0))
for i, (im, lab_) in enumerate(tiles):
    r, cc = divmod(i, cols); x, y = 8 + cc * 716, 40 + r * 530
    plate.paste(im.resize((700, 500)), (x, y)); d.text((x, y + 503), lab_, font=F, fill=(0, 0, 0))
plate.save(OUT / "lem_proof_plate.png")
(OUT / "lem_proof_report.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
for k, v in results.items():
    print(k, {kk: vv for kk, vv in v.items() if kk != "fixed_point"})
