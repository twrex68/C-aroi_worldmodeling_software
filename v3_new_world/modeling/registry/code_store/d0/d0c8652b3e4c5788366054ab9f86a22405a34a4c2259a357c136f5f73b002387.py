"""PROOF-OF-METHOD probe v7 (v6 + a GUARDED per-range rescale: scale clipped to [0.5, 3.0]; components whose free relief
is below 10% of the target are left unscaled and flagged (v6 multiplied near-zero relief by thousands: the black patches);
K x250, between the v5 and v6 regimes, so the free relief is nearer the envelope and the rescale is mild).

PROOF-OF-METHOD probe v6 (scratchpad + review plate only; no generation).
v4 reached the envelope by rescale but was not at steady state at 200 steps (p99 still rising 9.1 -> 16.4 km), so the
uplift pattern printed through as whorls. v5: K x KMULT (default 4; the response time scales as 1/K, the relief as
U/K) so the balance is reached inside the run, the structural modulation weakened to +/-0.12, 300 steps.
Usage: python lem_proof_v5.py <out> <newrefs> <steps> [U0] [dt] [KMULT]

PROOF-OF-METHOD probe v4 (scratchpad + review plate only; no generation).
v3's fixed point raised U x1.4 every 25 steps while the crests were still growing and could not lower it once the
clamped p99 met the cap (ratio 1), so U ended 4-5x the balanced value and the block filled to the cap (at-cap 0.81).
v4 = the linear-stream-power construction: a FIXED physical U0 (no fixed point, no cap during the run) to steady state,
then a per-range LINEAR RESCALE so the crest p99 meets the envelope (exact for n = 1: z_ss is proportional to U and the
drainage directions do not change), then the cap clamp. The at-cap share should be near zero except on the crests.

PROOF-OF-METHOD probe v3 (scratchpad + review plate only; no generation).
v1 (free top, dome start, periodic ridge modulation): the block outran erosion (crests 10 km, block means +1.5 km) and
the 18-km cosine modulation printed through as parallel stripes. v2 (cap held every step, dome start): the interior of
the dome, with almost no drainage area, could not erode and filled up to the cap (a mesa; at-cap share rising).
v3 = the standard landscape-evolution construction:
  * START LOW: inside each range the initial surface is the local base (the v13 minimum of the component) + a faint
    0.12x copy of the dome (to seed the divide on the stamp's medial axis) + 5 m noise; plains/coasts/protected cells
    keep their heights of record;
  * GROW UNDER UPLIFT: U(x) = U0 * shape(x), shape = the v13 dome normalised per range (0.15 floor, ^1.5), modulated by
    a NON-PERIODIC anisotropic value noise stretched x4 along the OP-STRUCT ridge direction (+/-0.30), so secondary
    ridges follow the structure without a fixed wavelength;
  * implicit stream power + sediment + diffusion each step at dt 1e5 yr (the implicit scheme is unconditionally stable;
    diffusion substeps are derived), so a 4-6 km range is built in ~100-150 steps and reaches steady state by ~200;
  * the fixed point every 25 steps: U per range x clip(envelope_p50 / ridge_p99, 0.7, 1.4); the cap is a ceiling each
    step but should bind only on the highest ridge cells (the at-cap share is the check);
  * at the end: cap clamp, protected cells restored, metrics, plate.
Usage: python lem_proof_v3.py <out dir> <newrefs dir> <steps> [U0 m/yr] [dt yr]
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
STEPS = int(sys.argv[3]) if len(sys.argv) > 3 else 200
U0 = float(sys.argv[4]) if len(sys.argv) > 4 else 6.0e-4
DT = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0e5
KMULT = float(sys.argv[6]) if len(sys.argv) > 6 else 4.0
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 13); FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 17)


def hillshade(z, step_km, exag=1.0):
    gy, gx = np.gradient(z.astype(np.float64), step_km * 1000.0 / exag)
    a, h = np.radians(315.0), np.radians(45.0)
    s = (np.sin(h) + np.cos(h) * (gx * np.cos(a) - gy * np.sin(a))) / np.sqrt(1 + gx ** 2 + gy ** 2)
    return np.clip(s, 0, 1)


def aniso_noise(H, W, theta_deg, wl_px, *keys, stretch=4.0):
    """Value noise stretched along the ridge direction theta (like op_fabric's combing), unit std."""
    th = np.radians(theta_deg)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    u = np.cos(th) * xx + np.sin(th) * yy; v = -np.sin(th) * xx + np.cos(th) * yy
    base = NZ.value_noise((H + 256, W + 256), wl_px, *keys, "aniso", octaves=3)
    cu = np.clip((u / stretch) % (W + 255), 0, W + 255); cv = np.clip(v % (H + 255), 0, H + 255)
    f = ndimage.map_coordinates(base, [cv, cu], order=1, mode="wrap")
    return (f - f.mean()) / max(f.std(), 1e-9)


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
    rel = np.zeros((H, W)); rel[ok] = np.clip((z13[ok] - base_local[lab[ok]]) / np.maximum(top_local[lab[ok]] - base_local[lab[ok]], 1.0), 0, 1)
    shape = 0.15 + 0.85 * rel ** 1.5
    st = np.load(RF / f"opstruct_20260920_v1/{slug}_struct.npz", allow_pickle=True)
    th = np.kron(st["theta_deg"].astype(np.float64), np.ones((96, 96)))
    th = np.pad(th, ((0, max(0, win["y0"] + H - th.shape[0])), (0, max(0, win["x0"] + W - th.shape[1]))), mode="edge")[sl]
    th = ndimage.gaussian_filter(th, 24)
    mod = 1.0 + 0.12 * np.clip(aniso_noise(H, W, th, 12.0 / step, name, "v3"), -2, 2)
    U = np.where(mtn, U0 * shape * mod, np.where(hill, 0.3 * U0 * shape * mod, 0.0))
    kf = KMULT * R1.class_field(win["dist_px"], R2.K2, z0.shape, smooth_px=48).astype(np.float64)
    cap = win["cap"].astype(np.float64); capf = np.where(np.isfinite(cap), cap, np.inf)
    # START LOW inside the ranges
    z = z0.astype(np.float64).copy()
    low = np.zeros((H, W)); low[ok] = base_local[lab[ok]] + 0.12 * (z13[ok] - base_local[lab[ok]])
    low += 5.0 * NZ.value_noise((H, W), 3.0, name, "seed", octaves=2)
    z[ok & ~prot] = low[ok & ~prot]
    z_start = z.copy()
    rec = []
    for k in range(STEPS):
        z[~prot] += U[~prot] * DT
        zf, rep = E4.erode(z.astype(np.float32), geom=geom, protect=prot.astype(np.uint8), outlets=outlets,
                           params=dict(K=kf, D=2.0e-3, n_steps=1, dt=DT), fill_mode="drain")
        z = zf.astype(np.float64)
        if (k + 1) % 25 == 0:
            mesa = float((np.isfinite(cap[mtn]) & (z[mtn] > cap[mtn] - 5.0)).mean())
            rec.append(dict(step=k + 1, seconds=round(time.perf_counter() - t0, 1), mtn_p99=round(float(np.percentile(z[mtn], 99)), 0),
                            mtn_mean=round(float(z[mtn].mean()), 0), at_cap_share=round(mesa, 3),
                            bands=F5.band_rms(z.astype(np.float32), step, ((2, 6), (6, 15), (15, 40)), mtn)))
            print(f"  {name} {rec[-1]}", flush=True)
    # v4: per-range linear rescale so the crest p99 meets the envelope (n = 1 linearity), then the cap
    scale_rec = []
    for i in range(1, n + 1):
        m = (lab == i) & (mtn | hill)
        if m.sum() < 200:
            continue
        capi = cap[m]; fin = np.isfinite(capi)
        if fin.sum() < 100:
            continue
        target = float(np.percentile(capi[fin], 50)); bl = float(base_local[i])
        achieved = float(np.percentile(z[m], 99))
        r = (target - bl) / max(achieved - bl, 1.0)
        if (achieved - bl) < 0.10 * (target - bl):
            scale_rec.append(dict(comp=i, px=int(m.sum()), base=round(bl), p99_free=round(achieved), envelope=round(target), scale=None, flag='free relief < 10% of target: left unscaled'))
            continue
        r = float(np.clip(r, 0.5, 3.0))
        z[m] = bl + (z[m] - bl) * r
        scale_rec.append(dict(comp=i, px=int(m.sum()), base=round(bl), p99_free=round(achieved), envelope=round(target), scale=round(r, 3)))
    z = np.minimum(z, capf)
    z = z.astype(np.float32); z[prot] = z0[prot]
    bands = ((2, 6), (6, 15), (15, 40))
    b = max(4, int(round(64.0 / step)))
    dz = np.where(prot, 0.0, z.astype(np.float64) - z0); bm = ndimage.uniform_filter(dz, b)
    out = dict(name=name, slug=slug, step_km=step, steps=STEPS, U0=U0, dt=DT, kmult=KMULT, seconds=round(time.perf_counter() - t0, 1),
               band_base=F5.band_rms(z0, step, bands, mtn), band_lem=F5.band_rms(z, step, bands, mtn),
               mtn_mean_base=round(float(z0[mtn].mean()), 1), mtn_mean_lem=round(float(z[mtn].mean()), 1),
               mtn_p99_base=round(float(np.percentile(z0[mtn], 99)), 1), mtn_p99_lem=round(float(np.percentile(z[mtn], 99)), 1),
               cap_p50_on_mtn=round(float(np.percentile(cap[mtn][np.isfinite(cap[mtn])], 50)), 1),
               at_cap_share=round(float((np.isfinite(cap[mtn]) & (z[mtn] > cap[mtn] - 5.0)).mean()), 3),
               plain_mean_dz=round(float(dz[(cls == 12) & ~prot].mean()), 2),
               block64_mean_dz_mtn_p50_min=[round(float(np.percentile(bm[mtn], 50)), 1), round(float(bm[mtn].min()), 1)],
               network=F5.network_stats(z, geom, outlets, 40.0)[0], ridge=F5.ridge_continuity(z, mtn), steps_rec=rec, rescale=scale_rec)
    np.save(OUT / f"lem_{name}.npy", z)
    return win, z, z_start, out


results = {}; tiles = []
alps = Image.open(NEW / "new_3.jpg").convert("RGB").crop((1180, 1330, 1880, 1830))
for name, slug, cy, cx in (("lp_mountain", "lp", 3300, 2600), ("et_mountain", "ela_tarem", 5200, 3890)):
    win, z, zs, out = run(name, slug, cy, cx); results[name] = out
    z0, step = win["z0"], win["step"]
    c = (slice(774, 1274), slice(674, 1374))
    for lab_, zz in (("base (heights of record)", z0), ("LEM v7", z)):
        tiles.append((Image.fromarray((hillshade(zz[c], step) * 255).astype(np.uint8)).convert("RGB"), f"{name} {lab_} 1:1 ({step:.2f} km/px, fixed light, no exaggeration)"))
    z4 = z.reshape(512, 4, 512, 4).mean(axis=(1, 3)); z04 = z0.reshape(512, 4, 512, 4).mean(axis=(1, 3))
    for lab_, zz in (("base", z04), ("LEM v7", z4)):
        tiles.append((Image.fromarray((hillshade(zz, step * 4) * 255).astype(np.uint8)).convert("RGB").resize((700, 500)), f"{name} {lab_} whole window at {step*4:.1f} km/px (continent scale)"))
tiles.append((alps.resize((700, 500)), "Europe relief (Alps) ~1.8 km/px, native px (reference)"))
cols = 2; rows = (len(tiles) + 1) // 2
plate = Image.new("RGB", (cols * 716 + 8, 40 + rows * 530), (248, 246, 240)); d = ImageDraw.Draw(plate)
d.text((8, 8), f"LEM proof v7: K x250 (balance regime), grown from a low start, GUARDED rescale per range to the envelope; {STEPS} steps x {DT:.0e} yr, U0 {U0:.1e} m/yr, K by class", font=FB, fill=(0, 0, 0))
for i, (im, lab_) in enumerate(tiles):
    r, cc = divmod(i, cols); x, y = 8 + cc * 716, 40 + r * 530
    plate.paste(im.resize((700, 500)), (x, y)); d.text((x, y + 503), lab_, font=F, fill=(0, 0, 0))
plate.save(OUT / "lem_proof_v7_plate.png")
(OUT / "lem_proof_v7_report.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
for k, v in results.items():
    print(k, {kk: vv for kk, vv in v.items() if kk not in ("steps_rec", "network", "ridge", "rescale")}, v["network"], v["ridge"])
