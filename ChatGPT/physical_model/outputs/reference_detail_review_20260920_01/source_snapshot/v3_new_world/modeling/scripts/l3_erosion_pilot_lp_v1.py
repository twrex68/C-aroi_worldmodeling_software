"""LP moderate erosion pilot (R24, GO by R27) — the first erosion run on Cëaroi.

Two documented components (derivation 20 + calibration v7 record):
1. PHYSICAL PASS — engine v2 on the full LP v13 sheet: priority-flood routing,
   implicit stream-power incision (K x0.75 illiriac, R23 jitter), capacity
   sediment routing with protected-cell denial, stable nonlinear diffusion, and
   a sigma=2 px masked-Gaussian edge softening. This supplies the R24 dendritic
   valleys at stamp scale (tile p90 flank incision ~9%), deposition plains at
   feet, and natural texture. Params: the calibration record's stable band
   (alpha_dt=30, D_mult=300, diff_sub=8, n_steps=20).
2. AUTHORED CREST DENUDATION — R24's stated magnitude ("crest lowering ~8-12%")
   is an AUTHORED number: calibration sweeps v4-v7 measured that simulated
   diffusion cannot reach it without dissolving stamp identity (sigma~14 px) or
   hours of stepping; forcing it through physics would erode the author's drawn
   character. So the magnitude is applied directly, the project's standing
   pattern for authored magnitudes (R23): each mountain-treatment component
   draws its target in [0.08, 0.12] from stable seeds (non-uniform by mandate)
   and loses that fraction of its crest HEIGHT as a relief fraction
   (z' = z - f_rel * (z - base_t)+), tapering to zero at the aprons. Protected
   cells untouched throughout.

Verification in-run: crest diagnostic (calibration v7 definition) pre/post with
median required in [0.08, 0.12]; protected cells bit-exact; mass budgets. Output
is a NEW generation; v13 is untouched. Renders for the R24 visual sign-off.
"""
import ctypes
import ctypes.wintypes as wt
import json
import sys
import time
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cearoi_erosion_v2 as E
import cearoi_native_geom_v1 as G
import cearoi_seeds_v1 as SS
from erosion_calibrate_v1 import crest_sites, lowering_stats

PROJECT = HERE.parents[2]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
GEN = RF / "heights_v13_20260920_v3"
REFIT = RF / "c1/refit_drymatched_20260918"
OUT = RF / "erosion_lp_pilot_20260920_v1"
SEED = 20260918
S8 = np.ones((3, 3), bool)
PARAMS = dict(n_steps=20, dt=2.0e4 * 30.0, D=8.0e-3 * 300.0, diff_sub=8,
              denude_sigma_px=2.0)
CREST_BAND = (0.08, 0.12)          # R24 moderate


class PMC(ctypes.Structure):
    _fields_ = [("cb", wt.DWORD), ("PageFaultCount", wt.DWORD)] + \
        [(n_, ctypes.c_size_t) for n_ in
         ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
          "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
          "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]


def peak_ws_mb():
    fn = ctypes.windll.kernel32.K32GetProcessMemoryInfo
    fn.argtypes = [wt.HANDLE, ctypes.POINTER(PMC), wt.DWORD]
    fn.restype = wt.BOOL
    pmc = PMC()
    pmc.cb = ctypes.sizeof(PMC)
    return (pmc.PeakWorkingSetSize / 1048576.0
            if fn(wt.HANDLE(-1), ctypes.byref(pmc), pmc.cb) else -1.0)


def main():
    if (OUT / "lp_elev_v13e.npy").exists():
        raise SystemExit("REFUSED (S7-06 guard): pilot output exists — new dir")
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    z13 = np.load(GEN / "lp_elev_v13.npy", allow_pickle=False)
    aux = np.load(GEN / "lp_elev_v13_aux.npz", allow_pickle=False)
    protect, treat, base = aux["protect"], aux["treat"], aux["base"]
    H, W = z13.shape
    nt = G.NativeTransform.from_json(REFIT / "lp/candidate_transform.json")
    ns_km, ew_km = nt.mean_step_km()
    lat_mid = float(nt.latlon((H - 1) / 2.0, (W - 1) / 2.0)[0])
    area = nt.cell_area_km2(lat_mid)
    ocean = (treat == 0) | (treat == 1)
    outlets = ocean.copy()
    outlets[0, :] = outlets[-1, :] = True
    outlets[:, 0] = outlets[:, -1] = True

    sites = crest_sites(z13, treat, protect)
    print(f"crest sites: {len(sites)}")

    # ---- physical pass ------------------------------------------------------------
    jitter = SS.jit_factor(SEED, "lp", "erosion", "K")
    z1, rep = E.erode(z13, step_km_y=ns_km, step_km_x=ew_km, cell_area_km2=area,
                      protect=protect, outlets=outlets, params=PARAMS,
                      jitter=jitter)
    phys = lowering_stats(z1, z13, sites)
    print("physical pass:", json.dumps(phys))

    # ---- authored crest denudation (R24 magnitude; R23 non-uniform draws) ---------
    # per-pixel tapered base (v13's exact affine latitude, chunked)
    c0, cy_, cx_ = nt.lat_affine()
    base_t = np.empty_like(base)
    for y0 in range(0, H, 512):
        y1 = min(H, y0 + 512)
        la = (c0 + cy_ * np.arange(y0, y1, dtype=np.float64)[:, None]
              + cx_ * np.arange(W, dtype=np.float64)[None, :]).astype(np.float32)
        fac = (1.0 - 0.15 * np.clip((la - 55.0) / (84.9 - 55.0), 0, 1)
               - 0.15 * np.clip((-la - 60.0) / (75.0 - 60.0), 0, 1))
        base_t[y0:y1] = base[y0:y1] * fac
    mnt = (treat == 4) | (treat == 5)
    lab, ncomp = ndimage.label(mnt, S8)
    z2 = z1.astype(np.float32).copy()
    comp_rows = []
    sls = ndimage.find_objects(lab)
    for i in range(1, ncomp + 1):
        sl = sls[i - 1]
        m = (lab[sl] == i) & (protect[sl] == 0)
        if not m.any():
            continue
        zz = z2[sl]
        rel = zz - base_t[sl]
        rmax = float(rel[m].max())
        zmax = float(zz[m].max())               # crest AFTER the physical pass
        z13max = float(z13[sl][m].max())        # crest before any erosion
        if rmax < 50.0 or zmax <= 0 or z13max <= 0:
            continue
        r = SS.rng(SEED, "lp", "crestdenude", i)
        target = float(r.uniform(*CREST_BAND))     # TOTAL target, non-uniform
        already = max(0.0, (z13max - zmax) / z13max)   # physics' share so far
        extra = max(0.0, target - already)             # authored top-up only
        f_rel = min(0.95, extra * z13max / rmax)
        dz = np.where(m & (rel > 0), f_rel * rel, 0.0).astype(np.float32)
        z2[sl] = zz - dz
        comp_rows.append(dict(comp=i, px=int(m.sum()), crest_m=round(z13max, 1),
                              target_frac=round(target, 4),
                              physical_frac=round(already, 4),
                              f_rel=round(f_rel, 4)))
    total = lowering_stats(z2, z13, sites)
    print("with authored denudation:", json.dumps(total))

    prot_dev = float(np.abs(z2[protect > 0]
                            - z13[protect > 0]).max(initial=0.0))
    in_band = CREST_BAND[0] <= total["median"] <= CREST_BAND[1]
    report = dict(
        producer=Path(__file__).name, date=str(date.today()),
        authority="R24 moderate + R27 GO; engine derivation 20; calibration "
                  "erosion_calibration_v7.json (stable band + the measured case "
                  "for authored crest magnitude); R23 non-uniform draws",
        inputs=dict(elev=str(GEN / "lp_elev_v13.npy"),
                    aux=str(GEN / "lp_elev_v13_aux.npz")),
        params={k: (v if np.isscalar(v) else str(v)) for k, v in PARAMS.items()},
        jitter_K=jitter, engine_steps=rep["steps"],
        crest_diagnostic=dict(n_sites=len(sites),
                              physical_only=phys, combined=total,
                              band=CREST_BAND, in_band=bool(in_band)),
        authored_denudation=dict(n_components=len(comp_rows),
                                 components=comp_rows[:80],
                                 note="full table in _components.json"),
        protected_max_dev_m=prot_dev,
        timings=dict(total_seconds=round(time.perf_counter() - t0, 1),
                     warm_step_seconds=rep["seconds_warm_step"],
                     peak_working_set_mb=round(peak_ws_mb(), 0)),
    )
    failures = []
    if not in_band:
        failures.append("crest_median_out_of_band")
    if prot_dev != 0.0:
        failures.append("protected_cells_changed")
    report["failures"] = failures
    (OUT / "lp_pilot_components.json").write_text(
        json.dumps(comp_rows, indent=1), encoding="utf-8")
    if failures:
        (OUT / "lp_pilot_FAILED.json").write_text(json.dumps(report, indent=2),
                                                  encoding="utf-8")
        print("PILOT FAILURES:", failures, "— NOT publishing")
        raise SystemExit(2)
    np.save(OUT / "lp_elev_v13e.npy", z2)
    (OUT / "lp_pilot_report.json").write_text(json.dumps(report, indent=2),
                                              encoding="utf-8")
    print(json.dumps(report["crest_diagnostic"]["combined"], indent=1))
    print(json.dumps(report["timings"], indent=1))
    print("PILOT_OK", OUT)


if __name__ == "__main__":
    main()
