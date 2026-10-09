#!/usr/bin/env python3
"""
c1_l5_lag_check_v1.py -- DIAGNOSTIC: the two circulation lags winds v4-v7 derive from an air2d generation
(LAG_CIRC = the land/ocean-blended zonal seasonal column at 15 deg; LAG_LAND = the land column at 35 deg; first-harmonic
phase against sin(Ls)), for any list of air2d generations -- the same arithmetic as c1_l5_winds_v7 (lines 230-240).
Used by R81 lever C to decide whether the snow-albedo air2d moves the winds.

    python c1_l5_lag_check_v1.py --out l5_lag_check_20260924_v1_p2c l4_air2d_20260922_v3_r69_w4 l4_air2d_20260924_v5_p2c
"""
import argparse
import json
from datetime import date
from pathlib import Path

import numpy as np

import c1_l5_winds_v7 as WV

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
YEAR_ED = 620.0


def lags(gen):
    A2 = np.load(RF / gen / "air2d_v1.npz")
    le_, ro_, rl_ = A2["lat_ebm"], A2["rec_ocean_phases"].astype(float), A2["rec_land_phases"].astype(float)
    lams = WV.phase_solar_longitudes()
    h1 = lambda y: (-np.angle(np.fft.rfft(y)[1]) / (2 * np.pi)) % 1.0
    ref = h1(np.sin(lams))
    i15, i35 = int(np.argmin(np.abs(le_ - 15))), int(np.argmin(np.abs(le_ - 35)))
    fl15 = float(A2["land"][np.argmin(np.abs(A2["lat"] - 15.0))].mean())
    lc = (h1(fl15 * rl_[i15] + (1 - fl15) * ro_[i15]) - ref) % 1.0
    ll = (h1(rl_[i35]) - ref) % 1.0
    return dict(lag_circ_Ed=lc * YEAR_ED, lag_land_Ed=ll * YEAR_ED, lag_circ_frac=lc, lag_land_frac=ll)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("gens", nargs="+")
    a = ap.parse_args()
    OUT = RF / a.out
    if OUT.exists():
        raise SystemExit("REFUSED: exists")
    res = {g: lags(g) for g in a.gens}
    for g, r in res.items():
        print(f"  {g:36s} circulation lag {r['lag_circ_Ed']:6.2f} Ed   land lag {r['lag_land_Ed']:6.2f} Ed")
    OUT.mkdir()
    (OUT / "report.json").write_text(json.dumps(dict(producer=Path(__file__).name, date=str(date.today()), lags=res,
                                                    phase_length_Ed=YEAR_ED / 16), indent=1), encoding="utf-8")
    print(f"wrote {OUT.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
