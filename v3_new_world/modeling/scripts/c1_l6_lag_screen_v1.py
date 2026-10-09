#!/usr/bin/env python3
"""
c1_l6_lag_screen_v1.py  --  SCREEN (R70-7 follow-up): does the circulation's missing
seasonal LAG cause the remaining summer-dry climates?

FINDING THAT PROMPTED IT. The author approved an SST-keyed east/west subtropical-high
asymmetry as the third lever. Its premise failed on inspection:
  (1) the coupled ocean has no cold eastern-boundary upwelling (west-coast SST anomaly
      -0.15 C at 25-35, +0.71 C at 35-45; the legacy chain never had coastal upwelling);
  (2) coastal summer-half rain fractions are already 0.62-0.67 on BOTH coast sides.
The Csa that remains is a sharp EARLY-summer dry spell (16-20 mm per 30 Ed at Ls ~80, rain
peaking in late summer/autumn), because the circulation (ITCZ, storm track, Hadley descent:
15 sin(Ls), R51-3/L5) has NO LAG while the surface climate lags insolation by 107 Ed (land)
to 140 Ed (ocean). At the solstice the subsidence is at full strength while land is still
cool and the monsoon is not yet on.

THE SCREEN. P_base, f_itcz and f_sub depend only on (lat, shift), so re-timing the shift is an
EXACT rescaling of the saved L6 v3 phases:
    P_new = P_old * G(lat, shift_lagged) / G(lat, shift_old)
The lag is DERIVED, not tuned: the time lag of the first harmonic of the land/ocean-blended
zonal surface temperature at 15 deg (the ITCZ-relevant latitude) relative to sin(Ls), from the
R69 seasonal EBM. The winds and moisture remain UNLAGGED here (they are solved in L5/air2d/L6),
so this is a PARTIAL screen; a consistent fix lags L5 as well and re-runs the chain.

Run:  python c1_l6_lag_screen_v1.py
"""

import json
import math
from datetime import date
from pathlib import Path

import numpy as np

import c1_l6_precip_v3 as L6

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SRC = RF / "l6_precip_20260922_v3_sf05"
AIR = RF / "l4_air2d_20260922_v3_r69/air2d_v1.npz"
GEN = RF / "l6_precip_20260922_v5_lagscreen"
STORM_FRAC = 0.5


def G(lat, shift):
    pb = L6.p_base(lat, shift, STORM_FRAC * shift)
    f_itcz = 1.0 + 1.5 * np.exp(-((lat - shift) ** 2) / (2 * 6.0 ** 2))
    hn, hs = L6.HADLEY_DESC + 0.3 * shift, -L6.HADLEY_DESC + 0.3 * shift
    f_sub = np.clip(1.0 - 0.5 * (np.exp(-((lat - hn) ** 2) / (2 * 7.0 ** 2))
                                 + np.exp(-((lat - hs) ** 2) / (2 * 7.0 ** 2))), 0.1, 1.0)
    return pb * f_itcz * f_sub


def main():
    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    src = np.load(SRC / "l6_precip_v1.npz")
    a = np.load(AIR)
    lam = src["solar_longitudes_rad"]
    LAT = src["lat"]
    le, ro, rl = a["lat_ebm"], a["rec_ocean_phases"].astype(float), a["rec_land_phases"].astype(float)
    land = src["land"]

    def h1(y):
        return (-np.angle(np.fft.rfft(y)[1]) / (2 * np.pi)) % 1.0
    i15 = int(np.argmin(np.abs(le - 15.0)))
    fl15 = float(land[np.argmin(np.abs(LAT - 15.0))].mean())
    blend = fl15 * rl[i15] + (1 - fl15) * ro[i15]
    lag_frac = (h1(blend) - h1(np.sin(lam))) % 1.0
    print(f"derived lag of the 15N blended surface T behind sin(Ls): {lag_frac*620:.0f} Ed "
          f"({lag_frac:.3f} yr; land fraction at 15N {fl15:.2f})")
    old = 15.0 * np.sin(lam)
    t = (np.arange(16) + 0.5) / 16
    new = np.array([np.interp((tt - lag_frac) % 1.0, t, old, period=1.0) for tt in t])
    print("shift by phase  old: " + " ".join(f"{x:+5.1f}" for x in old))
    print("                new: " + " ".join(f"{x:+5.1f}" for x in new))
    P = src["P_rate_phases"].astype(float)
    Pn = np.stack([P[k] * (G(LAT, new[k]) / G(LAT, old[k]))[:, None] for k in range(16)])
    GEN.mkdir(parents=True)
    np.savez_compressed(GEN / "l6_precip_v1.npz", P_rate_phases=Pn.astype(np.float32),
                        P_rate_annual=Pn.mean(0).astype(np.float32),
                        P_cearoi_year=(Pn.mean(0) * 620 / 360).astype(np.float32),
                        moisture_phases=src["moisture_phases"], monsoon_phases=src["monsoon_phases"],
                        f_lake=src["f_lake"], land=land, lat=LAT, solar_longitudes_rad=lam,
                        basis=src["basis"])
    srep = json.loads((SRC / "report.json").read_text(encoding="utf-8"))
    (GEN / "report.json").write_text(json.dumps(dict(
        producer="c1_l6_lag_screen_v1.py", date=str(date.today()), status="SCREEN (partial: winds unlagged)",
        source=SRC.name, lag_Ed=lag_frac * 620, lag_frac=lag_frac, shift_old=old.tolist(),
        shift_new=new.tolist(), units_test=srep["units_test"]), indent=1), encoding="utf-8")
    print(f"wrote {GEN.name}/")


if __name__ == "__main__":
    main()
