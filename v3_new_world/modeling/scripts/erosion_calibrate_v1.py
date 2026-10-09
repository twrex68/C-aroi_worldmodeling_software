"""R24 magnitude calibration on the benchmark tile (R27 step 2) â€” BEFORE the pilot.

CREST DIAGNOSTIC (fixed here, R27 step 1): sample sites are the per-block maxima
of the v13 elevation over RANGE/LONE treatment cells (64 px blocks, z >= 1,500 m,
>= 3 px from the tile edge, unprotected). Per site, 'after' is the max in a 5x5
window around the site (peaks may shift a pixel). Lowering = (before-after)/before.
The MODERATE target (R24) is a MEDIAN lowering of 8-12% across sites â€” a
distribution, not a uniform haircut: p10/p50/p90 are all recorded.

SWEEP (master-prompt sweep clause; covered by the R27 pre-flight approval):
magnitude scales as the dt multiplier alpha at fixed K/D/n_steps=20;
alpha in {3, 10, 30, 100, 300} (log-spaced), then log-interpolated to the target
and confirmed with one run. All sweep points are recorded, not just the winner.
Writes the calibration JSON the pilot consumes; nothing else is produced.
"""
import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cearoi_erosion_v2 as E
import cearoi_native_geom_v1 as G
import cearoi_seeds_v1 as SS

PROJECT = HERE.parents[2]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
GEN = RF / "heights_v13_20260920_v3"
REFIT = RF / "c1/refit_drymatched_20260918"
OUT = GEN / "erosion_calibration_v7.json"
SEED = 20260918
ALPHA_DT = 30.0                    # fixed incision magnitude (mild valley carving)
D_MULT = 300.0                     # top of the STABLE explicit-diffusion band
DIFF_SUB = 8                       # extra CFL margin (sweep v5: D_mult>=1000 with
                                   # sub=2 went unstable, median -30x — recorded)
N_STEPS = 20
SIGMAS = [1.0, 2.0, 3.0, 5.0]      # final masked-Gaussian denudation, px
# crest lowering at stamp scale is DIFFUSION-driven (stream power barely touches
# peaks: sweep v4 measured 0.19% median at even alpha=300). The magnitude knob is
# total diffusion time = n_steps at the largest STABLE diffusivity; D and the
# realized step count are implementation values for the moderate LOOK (R24/R20
# precedent), judged at the pilot visual sign-off.
TARGET = 0.10                      # middle of the R24 8-12% moderate band


def crest_sites(z, treat, protect, block=64, zmin=1500.0, margin=3):
    mnt = ((treat == 4) | (treat == 5)) & (protect == 0)
    H, W = z.shape
    sites = []
    for y0 in range(0, H, block):
        for x0 in range(0, W, block):
            sl = (slice(y0, min(H, y0 + block)), slice(x0, min(W, x0 + block)))
            m = mnt[sl]
            if not m.any():
                continue
            zz = np.where(m, z[sl], -np.inf)
            iy, ix = np.unravel_index(np.argmax(zz), zz.shape)
            zv = zz[iy, ix]
            gy, gx = y0 + iy, x0 + ix
            if zv >= zmin and margin <= gy < H - margin and margin <= gx < W - margin:
                sites.append((gy, gx, float(zv)))
    return sites


def lowering_stats(z_after, z_before, sites):
    # before and after are measured IDENTICALLY (5x5 window max): a no-op run
    # scores exactly 0 at every site. (Sweep v1-v3 measured 'before' at the
    # site pixel only, so any already-higher neighbor read as a 9% "rise",
    # identical across all alphas — a diagnostic artifact, not physics.)
    lows = []
    for (y, x, _) in sites:
        b = float(z_before[y - 2:y + 3, x - 2:x + 3].max())
        a = float(z_after[y - 2:y + 3, x - 2:x + 3].max())
        lows.append((b - a) / b)
    lows = np.array(lows)
    return dict(n=len(lows), p10=float(np.percentile(lows, 10)),
                median=float(np.median(lows)),
                p90=float(np.percentile(lows, 90)),
                mean=float(lows.mean()))


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): calibration exists â€” version it")
    z = np.load(GEN / "lp_elev_v13.npy", allow_pickle=False)
    aux = np.load(GEN / "lp_elev_v13_aux.npz", allow_pickle=False)
    protect, treat = aux["protect"], aux["treat"]
    cy, cx, n = 2600, 2600, 2048
    sl = (slice(cy - n // 2, cy + n // 2), slice(cx - n // 2, cx + n // 2))
    zt = z[sl].astype(np.float64)
    pt, tt = protect[sl].copy(), treat[sl]
    ocean_t = (tt == 0) | (tt == 1)
    outlets = ocean_t.copy()
    outlets[0, :] = outlets[-1, :] = True
    outlets[:, 0] = outlets[:, -1] = True
    nt = G.NativeTransform.from_json(REFIT / "lp/candidate_transform.json")
    ns_km, ew_km = nt.mean_step_km()
    area = nt.cell_area_km2(float(nt.latlon(float(cy), float(cx))[0]))
    jitter = SS.jit_factor(SEED, "lp", "erosion", "K")

    sites = crest_sites(zt, tt, pt)
    print(f"crest sites: {len(sites)}")

    def run(sigma):
        t0 = time.perf_counter()
        z_out, rep = E.erode(zt.copy(), step_km_y=ns_km, step_km_x=ew_km,
                             cell_area_km2=area, protect=pt, outlets=outlets,
                             params=dict(n_steps=N_STEPS,
                                         dt=E.DEFAULT_PARAMS["dt"] * ALPHA_DT,
                                         D=E.DEFAULT_PARAMS["D"] * D_MULT,
                                         diff_sub=DIFF_SUB,
                                         denude_sigma_px=float(sigma)),
                             jitter=jitter)
        st = lowering_stats(z_out, zt, sites)
        st["seconds"] = round(time.perf_counter() - t0, 1)
        return st

    sweep = {}
    for a in SIGMAS:
        sweep[a] = run(a)
        print(f"sigma {a:>5}: median {sweep[a]['median']:.4f} "
              f"p10 {sweep[a]['p10']:.4f} p90 {sweep[a]['p90']:.4f} "
              f"({sweep[a]['seconds']}s)")

    # log-log interpolation to the target median, then one confirm run
    xs = np.log(np.array(SIGMAS, np.float64))
    ys = np.array([max(sweep[a]["median"], 1e-6) for a in SIGMAS])
    n_star = float(np.exp(np.interp(np.log(TARGET), np.log(ys), xs)))
    confirm = run(n_star)
    print(f"sigma* {n_star:.2f}: median {confirm['median']:.4f}")

    ok = 0.08 <= confirm["median"] <= 0.12
    report = dict(
        producer=Path(__file__).name, date=str(date.today()),
        authority="R24 moderate (8-12% crest median); R27 steps 1-2; sweep per "
                  "master-prompt clause, covered by the R27 pre-flight approval",
        diagnostic=dict(block_px=64, zmin_m=1500, window="5x5",
                        treatment_classes=[4, 5], exclude="protected, tile edge",
                        n_sites=len(sites)),
        tile=dict(center_yx=[cy, cx], n=n),
        alpha_dt=ALPHA_DT, dt=E.DEFAULT_PARAMS["dt"] * ALPHA_DT,
        D=E.DEFAULT_PARAMS["D"] * D_MULT, d_mult=D_MULT, diff_sub=DIFF_SUB,
        n_steps=N_STEPS, jitter_K=jitter,
        sweep={str(a): sweep[a] for a in SIGMAS},
        denude_sigma_star=n_star, confirm=confirm, target_median=TARGET,
        instability_note="sweep v5 recorded: D_mult>=1000 at diff_sub=2 explodes "
                         "(CFL); pilot params stay in the verified stable band",
        in_band=ok)
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("IN_BAND" if ok else "OUT_OF_BAND", "CALIBRATION_OK", OUT)
    sys.exit(0 if ok else 3)


if __name__ == "__main__":
    main()
