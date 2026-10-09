"""Scratch (no generation): Cearoi land runoff ratio vs alpha on the climate grid, v3 kernel."""
import sys
from pathlib import Path
import numpy as np
S = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
sys.path.insert(0, str(S))
import cearoi_climate_loader_v1 as CL
import cearoi_hydro_v3 as H
import c1_greenhouse_tunes_v1 as EBM
A2, _ = CL.load("air2d", purpose="solve", expect_keys=["T_surface_phases", "elev", "land", "lat"])
PR, _ = CL.load("precip", purpose="solve", expect_keys=["P_rate_phases", "P_rate_annual", "f_lake"])
land = A2["land"].astype(bool); lat = A2["lat"]; wat = land & (PR["f_lake"] >= 0.5); soil = land & ~wat
idx = np.nonzero(land)
P_mm = (PR["P_rate_phases"][:, idx[0], idx[1]].T * H.PHASE_D / 360).astype(np.float32).copy()
T = A2["T_surface_phases"][:, idx[0], idx[1]].T.astype(np.float32).copy()
Ra = H.toa_phase_mean(lat, EBM.S0_CEAROI * 1.002)[:, idx[0]].T.astype(np.float32).copy()
w = np.cos(np.radians(lat[idx[0]])); s = soil[idx]
for al in (1.26, 1.10, 1.00):
    run, aet, *_ = H.bucket(P_mm, T, Ra, PR["P_rate_annual"][idx].astype(float), A2["elev"][idx].astype(float), wat[idx], 15,
                            H.PHASE_D, H.TAU_GL_D, al)
    rr = float((run.sum(1)[s] * w[s]).sum() / (P_mm.sum(1)[s] * w[s]).sum())
    print(f"alpha {al:.2f}: Cearoi land runoff ratio {rr:.3f}  (Q {float((run.sum(1)[s]*w[s]).sum()/w[s].sum()):.0f} mm/yr)", flush=True)
