"""R24 erosion benchmark: one representative LP tile through the integrated v2
engine, with separated timings and peak memory â€” the numbers the master-prompt
pre-flight requires BEFORE any full-sheet run (audit step 4; do not extrapolate
linearly from an all-land tile that did no filling).

Tile: 2048x2048 around the LP falls/range-5 neighborhood (mixed ranges, plains,
realized channels, protected classes). Inputs: heights v13 (current generation) +
its protect bitmask. Boundary policy: ocean cells inside the tile PLUS the tile
edges (interior crop context, S7-01). Writes a JSON report only; terrain is NOT
saved or published â€” this is a measurement, not a generation.
"""
import ctypes
import ctypes.wintypes as wt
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
OUT = GEN / "erosion_benchmark_2048_v2.json"
SEED = 20260918


class PMC(ctypes.Structure):
    _fields_ = [("cb", wt.DWORD), ("PageFaultCount", wt.DWORD),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t)]


def peak_ws_mb():
    fn = ctypes.windll.kernel32.K32GetProcessMemoryInfo
    fn.argtypes = [wt.HANDLE, ctypes.POINTER(PMC), wt.DWORD]
    fn.restype = wt.BOOL
    pmc = PMC()
    pmc.cb = ctypes.sizeof(PMC)
    if not fn(wt.HANDLE(-1), ctypes.byref(pmc), pmc.cb):
        return -1.0                                # measurement unavailable
    return pmc.PeakWorkingSetSize / (1024 * 1024)


def main():
    if OUT.exists():
        raise SystemExit("REFUSED (S7-06 guard): benchmark report exists â€” version it")
    t_load0 = time.perf_counter()
    z = np.load(GEN / "lp_elev_v13.npy", allow_pickle=False)
    aux = np.load(GEN / "lp_elev_v13_aux.npz", allow_pickle=False)
    protect = aux["protect"]
    treat = aux["treat"]
    t_load = time.perf_counter() - t_load0

    # tile: centered between the falls neighborhood and range 5 â€” mixed content
    cy, cx = 2600, 2600
    n = 2048
    sl = (slice(cy - n // 2, cy + n // 2), slice(cx - n // 2, cx + n // 2))
    zt = z[sl].astype(np.float64)
    pt = protect[sl].copy()
    ocean_t = (treat[sl] == 0) | (treat[sl] == 1)
    outlets = ocean_t.copy()
    outlets[0, :] = outlets[-1, :] = True          # interior-crop edge policy
    outlets[:, 0] = outlets[:, -1] = True

    nt = G.NativeTransform.from_json(REFIT / "lp/candidate_transform.json")
    ns_km, ew_km = nt.mean_step_km()
    lat_mid = float(nt.latlon(float(cy), float(cx))[0])
    area = nt.cell_area_km2(lat_mid)

    jitter = SS.jit_factor(SEED, "lp", "erosion", "K")
    z_out, rep = E.erode(zt, step_km_y=ns_km, step_km_x=ew_km,
                         cell_area_km2=area, protect=pt, outlets=outlets,
                         params=dict(n_steps=6), jitter=jitter)
    warm = rep["seconds_warm_step"]
    cells = n * n
    full_cells = z.shape[0] * z.shape[1]
    prot_dev = float(np.abs(z_out[pt > 0] - zt.astype(np.float32)[pt > 0]).max())

    report = dict(
        producer=Path(__file__).name, date=str(date.today()),
        authority="R24 (benchmark -> pilot); R25-1 S7-01 engine; measurement only",
        tile=dict(center_yx=[cy, cx], n=n, cells=cells,
                  ocean_px=int(ocean_t.sum()), protected_px=int((pt > 0).sum())),
        geometry=dict(ns_km=ns_km, ew_km=ew_km, lat_mid=lat_mid,
                      cell_area_km2=area),
        jitter_K=jitter,
        engine_report={k: v for k, v in rep.items() if k != "steps"},
        steps=rep["steps"],
        timings=dict(load_seconds=round(t_load, 2),
                     first_step_incl_compile=rep["seconds_first_step_incl_compile"],
                     warm_step_seconds=warm,
                     peak_working_set_mb=round(peak_ws_mb(), 0)),
        protected_unchanged=bool(prot_dev == 0.0),
        crest_stats=dict(tile_max_before=float(zt.max()),
                         tile_max_after=float(z_out.max()),
                         mean_land_change_m=float(
                             (z_out - zt.astype(np.float32))[~ocean_t].mean())),
        full_sheet_projection=dict(
            cells=full_cells, ratio=round(full_cells / cells, 1),
            note="linear-in-cells projection is a LOWER-BOUND guide only "
                 "(audit: sorting/heap costs and memory need not scale "
                 "linearly); the pilot decision uses the measured tile numbers",
            naive_linear_warm_step_seconds=round(warm * full_cells / cells, 1)),
    )
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["timings"], indent=1))
    print(json.dumps(report["full_sheet_projection"], indent=1))
    print("protected_unchanged:", report["protected_unchanged"])
    print("BENCHMARK_OK", OUT)


if __name__ == "__main__":
    main()
