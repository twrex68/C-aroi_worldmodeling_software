#!/usr/bin/env python3
"""
c1_l6_convection_v1.py  --  S10 step 9, lever 2 of R70-5 ("Both, one at a time"):
an INTERIOR SUMMER CONVECTION term added to L6 v3 (storm track at 1/2 the ITCZ).

WHY. With the storm track fixed, summer-dry climates still cover 24% of land against
Earth's ~3%. The remaining missing mechanism is heating-driven summer convection over
continental interiors: on Earth, interiors far from any monsoon take most of their rain in
summer (Moscow 0.60 of the year's rain in the warm half, Kyiv 0.62, Omsk 0.74, Winnipeg
0.74). The legacy v26 monsoon covers only land within ~1500 km of a coast and keys on the
land-SEA contrast; the interior term keys on the land's OWN seasonal warming.

THE TERM (declared; one amplitude, set against an Earth benchmark, not against Koppen)
    dT_s   = T_land_local(phase) - T_land_local(annual)          (zonal land column; lapse cancels)
    g      = clip(dT_s / DT_C, 0, 1),   DT_C = 10 K
    f_conv = 1 + A_conv * g * (1 - exp(-d_coast / L_MON)) * min(M / M_ref, 1.2)
  * additive in the warm season only (no winter suppression: convection adds rain);
  * weighted by (1 - monsoon reach) so it does not double the v26 coastal monsoon;
  * limited by the SOLVED moisture M, so a dry interior gains little.
A_conv is bisected so that interior land (> 1000 km from a coast, 40-55 deg) reaches an
area-weighted summer-half precipitation fraction of 0.65, the Earth benchmark above. It is
the only fitted number, and it is fitted to an Earth observation, not to a Cearoi class
share. The result is reported at the fitted value and at x0.5 / x1.5.

WHY A POST-PROCESS IS EXACT. In this L6 the moisture field M does not depend on P (the
rainout sink is tau and orography, not P), so f_conv multiplies the saved per-phase P of
L6 v3 exactly as it would inside the solve.

Run:  python c1_l6_convection_v1.py
"""

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

import cearoi_metric_v1 as M
import cearoi_climate_loader_v1 as CL

PROJECT = Path(__file__).resolve().parents[3]
RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
SRC = RF / "l6_precip_20260922_v3_sf05"
N_PHASE = 16
DT_C, L_MON_KM = 10.0, 1500.0
EARTH_INTERIOR_SUMMER_FRAC = 0.65
INTERIOR_KM, BAND = 1000.0, (40.0, 55.0)


class Tee:
    def __init__(self, path):
        self.f = open(path, "w", encoding="utf-8"); self.o = sys.stdout

    def write(self, s):
        self.o.write(s); self.f.write(s); self.f.flush()

    def flush(self):
        self.o.flush(); self.f.flush()


def main():
    tags = {"fit": 1.0, "half": 0.5, "x1p5": 1.5}
    gens = {t: RF / f"l6_precip_20260922_v4_conv_{t}" for t in tags}
    for g in gens.values():
        if g.exists():
            raise SystemExit(f"REFUSED (S7-06 guard): {g.name} exists")
    gens["fit"].mkdir(parents=True)
    sys.stdout = Tee(gens["fit"] / "run.log")
    print("=" * 78)
    print("L6 v4 -- interior summer convection on L6 v3 (storm track 1/2 ITCZ)")
    print("=" * 78)
    A2, a2m = CL.load("air2d", purpose="solve",
                      expect_keys=["T_surface_phases", "rec_land_phases", "land", "lat", "lat_ebm"])
    src = np.load(SRC / "l6_precip_v1.npz")
    P = src["P_rate_phases"].astype(float)
    Mph = src["moisture_phases"].astype(float)
    land, LAT = A2["land"], A2["lat"]
    ocean = ~land
    le, rl = A2["lat_ebm"], A2["rec_land_phases"].astype(float)
    Tph = A2["T_surface_phases"].astype(float)
    MR, MC = land.shape
    R_M = M.RADIUS_KM * 1000.0
    ca = (R_M ** 2) * np.radians(360.0 / MC) * np.abs(
        np.sin(np.radians(LAT + 90.0 / MR)) - np.sin(np.radians(LAT - 90.0 / MR)))
    AR = np.repeat(ca[:, None], MC, 1)
    lon = np.arange(MC) * 360.0 / MC
    print(f"  source L6: {SRC.name};  air2d {a2m['version']} [{a2m['status']}]")

    def vec(la, lo):
        p_, l_ = np.radians(la), np.radians(lo)
        return np.stack([np.cos(p_) * np.cos(l_), np.cos(p_) * np.sin(l_), np.sin(p_)], -1)
    GR, GC = np.meshgrid(np.arange(MR), np.arange(MC), indexing="ij")
    orr, occ = np.nonzero(ocean)
    ch, _ = cKDTree(vec(LAT[orr], lon[occ])).query(vec(LAT[GR.ravel()], lon[GC.ravel()]), k=1)
    D_COAST = (2 * R_M * np.arcsin(np.clip(ch / 2, 0, 1)) / 1000.0).reshape(MR, MC)
    interior_w = np.where(land, 1.0 - np.exp(-D_COAST / L_MON_KM), 0.0)
    coast_land = land & ndimage.binary_dilation(ocean, np.ones((3, 3)))
    M_REF = float(np.mean(Mph[0][coast_land]))

    zl = np.stack([np.interp(LAT, le, rl[:, k]) for k in range(N_PHASE)])      # (16, MR)
    dTs = zl - zl.mean(0)[None]
    g = np.clip(dTs / DT_C, 0.0, 1.0)[:, :, None]                              # (16, MR, 1)
    moist = np.minimum(Mph / M_REF, 1.2)
    shape = g * interior_w[None] * moist                                        # (16, MR, MC)

    # summer half = the 8 contiguous warmest phases per cell (as L7)
    ext = np.concatenate([Tph, Tph[:8]], 0)
    start = np.stack([ext[s:s + 8].mean(0) for s in range(N_PHASE)]).argmax(0)
    summer = np.zeros((N_PHASE, MR, MC), bool)
    for s in range(N_PHASE):
        m = start == s
        for k in range(8):
            summer[(s + k) % N_PHASE] |= m
    bench = land & (D_COAST > INTERIOR_KM) & (np.abs(LAT) >= BAND[0])[:, None] & (np.abs(LAT) < BAND[1])[:, None]
    print(f"  benchmark cells: land > {INTERIOR_KM:.0f} km inland, {BAND[0]:.0f}-{BAND[1]:.0f} deg: "
          f"{100*float(AR[bench].sum()/AR[land].sum()):.1f}% of land")

    def sfrac(Pp):
        ps = (Pp * summer).sum(0); pt = Pp.sum(0)
        return float((AR * ps)[bench].sum() / (AR * pt)[bench].sum())
    f0 = sfrac(P)
    lo, hi = 0.0, 20.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if sfrac(P * (1 + mid * shape)) < EARTH_INTERIOR_SUMMER_FRAC:
            lo = mid
        else:
            hi = mid
    A_fit = 0.5 * (lo + hi)
    print(f"  interior summer fraction without convection {f0:.3f}  (Earth ~{EARTH_INTERIOR_SUMMER_FRAC})")
    print(f"  A_conv fitted to the Earth benchmark: {A_fit:.3f}  -> summer fraction {sfrac(P*(1+A_fit*shape)):.3f}")

    def land_mean(Pp):
        r = Pp.mean(0); Lm = land
        return float(np.average(r[Lm], weights=AR[Lm]))
    for t, mult in tags.items():
        A = A_fit * mult
        Pn = P * (1.0 + A * shape)
        print(f"  [{t:5s}] A_conv {A:.3f}: interior summer frac {sfrac(Pn):.3f}; land mean rate "
              f"{land_mean(P):.0f} -> {land_mean(Pn):.0f} mm / 360 Ed")
        g_ = gens[t]; g_.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(g_ / "l6_precip_v1.npz",   # same schema as the L6 generations
                            P_rate_phases=Pn.astype(np.float32),
                            P_rate_annual=Pn.mean(0).astype(np.float32),
                            P_cearoi_year=(Pn.mean(0) * 620.0 / 360.0).astype(np.float32),
                            moisture_phases=src["moisture_phases"], monsoon_phases=src["monsoon_phases"],
                            convection_factor_phases=(1.0 + A * shape).astype(np.float32),
                            f_lake=src["f_lake"], land=land, lat=LAT,
                            solar_longitudes_rad=src["solar_longitudes_rad"], basis=src["basis"])
        srep = json.loads((SRC / "report.json").read_text(encoding="utf-8"))
        (g_ / "report.json").write_text(json.dumps(dict(
            producer="c1_l6_convection_v1.py", date=str(date.today()), source=SRC.name,
            authority="R70-5 lever 2 (interior summer convection)", A_conv=A, A_fit=A_fit,
            multiplier=mult, DT_C=DT_C, L_mon_km=L_MON_KM,
            benchmark=dict(target=EARTH_INTERIOR_SUMMER_FRAC, interior_km=INTERIOR_KM, band=BAND,
                           before=f0, after=sfrac(Pn)),
            land_rate_before=land_mean(P), land_rate_after=land_mean(Pn),
            units_test=dict(srep["units_test"], land_rate=land_mean(Pn)),
            input_graph=CL.provenance()), indent=1, default=float), encoding="utf-8")
    print("\nwrote " + ", ".join(g.name for g in gens.values()))


if __name__ == "__main__":
    main()
