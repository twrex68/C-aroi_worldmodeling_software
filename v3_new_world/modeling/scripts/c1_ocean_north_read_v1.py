#!/usr/bin/env python3
"""
c1_ocean_north_read_v1.py  --  R52-5: the early plain-language habitability
read on the ocean result alone -- what it does to the northern coasts.

WHAT A BAROTROPIC SOLVE CAN AND CANNOT SAY
------------------------------------------
psi is a depth-integrated TRANSPORT streamfunction. It says which way water
moves and how much -- it says nothing about temperature. So the honest
question here is not "are the northern coasts warm" (that is the thermal
chain, step 7) but:

    along Sironia, Maris and the north of L/P, does the ocean carry water
    POLEWARD (arriving from warmer latitudes) or EQUATORWARD (arriving from
    colder ones), and how strongly?

Convention (from the solver's interior equation r*lap(psi) + beta*dpsi/dx =
curl(tau)/rho, whose Sverdrup limit is beta*V = curl/rho):

    V = dpsi/dx   meridional transport per unit width, northward positive
    U = -dpsi/dy  zonal transport per unit width, eastward positive

Run:  python c1_ocean_north_read_v1.py <variant-tag> [<variant-tag> ...]
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import cearoi_metric_v1 as M

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
STITCH = RF / "world_stitch_20260921_v1/world_stitch_v1.npz"
SV = 1.0e6
OWN = {"sironia": 9, "maris": 8, "lp": 7, "kal_torith": 3, "kethara": 6}


def owner_on_solver_grid(MR, MC):
    z = np.load(STITCH, allow_pickle=False)
    own = z["owner"].astype(np.float32)
    h, w = own.shape
    n_cap = int(round((90.0 - M.WORLD_LAT_MAX) * h / (2 * M.WORLD_LAT_MAX)))
    full = np.vstack([np.full((n_cap, w), 255, np.float32), own,
                      np.full((n_cap, w), 255, np.float32)])
    return np.asarray(Image.fromarray(full, mode="F").resize((MC, MR),
                                                             Image.NEAREST))


def read(tag):
    g = RF / f"l4_ocean_20260922_v6_{tag}"
    z = np.load(g / "psi_annual.npz", allow_pickle=False)
    rep = json.loads((g / "report.json").read_text(encoding="utf-8"))
    psi, land, lat = z["psi"].astype(np.float64), z["land"], z["lat"]
    MR, MC = psi.shape
    R = M.RADIUS_KM * 1000.0
    dx = R * np.radians(360.0 / MC) * np.maximum(np.cos(np.radians(lat)), 1e-3)
    V = (np.roll(psi, -1, 1) - np.roll(psi, 1, 1)) / (2 * dx[:, None])
    own = owner_on_solver_grid(MR, MC)
    ocean = ~land
    LA = np.repeat(lat[:, None], MC, 1)
    from scipy import ndimage
    out = {}
    for name, code in OWN.items():
        body = (own == code) & land
        if not body.any():
            continue
        near = ndimage.binary_dilation(body, np.ones((5, 5))) & ocean
        north = near & (LA >= 50.0)
        if name in ("kethara",):          # a southern-hemisphere control
            north = near & (LA <= -40.0)
        if not north.any():
            continue
        # net meridional transport carried by the coastal strip, per row,
        # then the area-weighted sense along the whole northern coast
        rows = np.where(north.any(1))[0]
        per_row = [float((V[i, north[i]] * dx[i]).sum() / SV) for i in rows]
        mean_V = float(np.mean(V[north]))
        frac_pole = float(np.mean(np.sign(LA[north]) * V[north] > 0))
        out[name] = dict(
            coastal_cells=int(north.sum()),
            lat_span=[round(float(lat[rows].min()), 1),
                      round(float(lat[rows].max()), 1)],
            net_strip_transport_Sv_mean=round(float(np.mean(per_row)), 2),
            fraction_of_strip_moving_poleward=round(frac_pole, 3),
            sense=("POLEWARD" if frac_pole > 0.55 else
                   "EQUATORWARD" if frac_pole < 0.45 else "MIXED"))
    return rep, out


def main():
    tags = sys.argv[1:] or ["base"]
    for t in tags:
        rep, out = read(t)
        d = rep["diagnostics"]
        print("=" * 74)
        print(f"VARIANT {t}   R_B x{rep['rb_scale']}   residual "
              f"{d['relative_residual']:.1e}   finite {d['finite']}")
        if rep.get("acc_gate"):
            a = rep["acc_gate"]
            print(f"  ACC gate {a['transport_Sv']:+.1f} Sv at {a['lon']:.1f}E "
                  f"(channel ~{a['width_km']:.0f} km)")
        print("  northern coasts (ocean strip within ~2 cells, lat >= 50N;"
              " Kethara <= 40S as a control):")
        for k, v in out.items():
            print(f"    {k:11s} {v['sense']:12s} {100*v['fraction_of_strip_moving_poleward']:5.1f}% "
                  f"of strip poleward  | mean strip transport "
                  f"{v['net_strip_transport_Sv_mean']:+7.2f} Sv/row  "
                  f"| lat {v['lat_span'][0]:+.0f} to {v['lat_span'][1]:+.0f}")
        (RF / f"l4_ocean_20260922_v6_{t}" / "north_read.json").write_text(
            json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
