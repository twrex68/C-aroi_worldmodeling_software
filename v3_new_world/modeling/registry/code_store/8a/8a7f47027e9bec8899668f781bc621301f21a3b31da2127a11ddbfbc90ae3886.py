#!/usr/bin/env python3
"""
c1_l5_winds_v7.py  --  (v7 = v6 + INTERFACE ONLY, R72 M1: --tag for a fresh output generation;
--freeze/--purpose; --lag-entry, the freeze entry the circulation lag is derived from, default
"lag_seed_air2d" = the pinned historical air2d r69_w4 (v6 read whatever "air2d" the default
freeze selected). NUMERICS UNCHANGED.)

c1_l5_winds_v6.py  --  v5 with the subtropical-high AMPLITUDE ANCHORED TO EARTH (v5 realized only
~150-210 Pa of interior-to-coast contrast): the unit-amplitude annual pattern is measured and
scaled so that the mean pressure contrast between subtropical (15-35 deg) basin interiors and
eastern-boundary coasts is CONTRAST_PA = 800 Pa -- the annual-mean Earth analog (Pacific High
~1020-1025 hPa vs the California coast ~1013-1015). An Earth pressure observation, not a
climate target.

c1_l5_winds_v5.py  --  v4 + OCEANIC SUBTROPICAL ANTICYCLONES (R70-12, author: "build in
subtropical highs ... then re run"). ONE CHANGE from v4:
  p_H = A_H(t, hemisphere) * exp(-((|lat| - phi_H(t)) / SIG_H)^2) * (O - <O>_row)
  * O = the ocean mask smoothed at basin scale (L_BASIN = 1000 km), so the high sits over
    ocean basins and falls away toward coasts; the ROW MEAN IS REMOVED, so the zonal belts
    (R51-3, carried unchanged) are not double counted -- the term only moves pressure
    from land to ocean at the subtropical latitude.
  * phi_H = 25.3 deg (build spec: "subtropical high 25.3 deg") + 0.4 x the lagged
    circulation shift (+/-6 deg); SIG_H = 10 deg.
  * A_H = 1000 Pa x (1 + 0.4 x the hemisphere's lagged season), i.e. ~6-14 hPa, Earth-
    analog (Pacific/Azores highs run 1020-1030 hPa against ~1012), strongest in summer.
  It enters the same geostrophic + Ekman-turning + friction construction as the thermal
  pressure field. Geostrophy then gives EQUATORWARD flow on each high's eastern flank
  (continent WEST coasts: upwelling, dry summers) and POLEWARD flow on its western flank
  (continent EAST coasts: warm, moist) -- the asymmetry v4 lacks.

c1_l5_winds_v4.py  --  F09/D02: the 2-D, 16-phase wind and stress field, WITH THE
CIRCULATION'S SEASONAL LAG (R70-9, author: "Consistent lag, full chain").

v4 = v3 + ONE CHANGE. v3 tied the belt shift (15 sin Ls) and the land-sea thermal
contrast (via the subsolar latitude) to INSTANTANEOUS insolation. The surface climate lags
insolation by 107 Ed (land) to 140 Ed (ocean) on this planet, and on Earth the ITCZ and
storm tracks follow the THERMAL equator, not the sun. v4 evaluates:
  * the belt shift at the time t - LAG_CIRC, LAG_CIRC = the phase lag of the land/ocean-
    blended zonal surface temperature at 15 deg (the thermal equator);
  * the land-sea thermal contrast at t - LAG_LAND, LAG_LAND = the lag of the land column at 35.
Both lags are DERIVED from the R69 seasonal EBM columns (air2d rec_*_phases, which do not
depend on winds), not tuned. The true solar longitudes are still written; the lagged
"circulation longitudes" are written alongside, for L6.


AUTHORITY
---------
Author 2026-09-22, choosing to promote ALL of F09 rather than only its cheap
half. Audit F09: *"Port l5_winds_v20's spatial construction; integrate stress
over phases (mean of |u|u, not stress at mean wind)."*

WHAT v2 GOT WRONG, MEASURED
---------------------------
v2 is purely ZONAL (taux only, no tauy) with 4 seasonal snapshots + an annual
field, and the L4 port consumes `taux_annual`. Measured on v2's own data:

  * `taux_annual` is exactly rho*Cd*|u_annual|*u_annual -- the stress computed
    FROM the annual-mean wind, which is the error the audit names. Against the
    correct mean of per-phase stresses it runs **+28.8% HIGH** in
    area-weighted magnitude, so every transport downstream inflates with it.
  * `u_annual` is NOT the mean of the seasonal snapshots (they differ by up to
    5 m/s), which is why the two wrong answers sit on opposite sides of the
    right one: stress-at-mean-of-snapshots runs 43% LOW.
  * In the seasonal-reversal zones the nonlinearity is severe: at 25 deg the
    correct mean stress is 17.5x the stress at the mean wind, and at 60 deg
    5.2x, because the mean wind nearly cancels there while |u|u does not.

WHAT v3 DOES
------------
  1. **16 phases** on R51-2's axis (38.75 Ed each), with each phase's solar
     longitude taken from the REAL Kepler orbit (e = 0.0167, perihelion
     337.5 deg) rather than assumed evenly spaced in angle.
  2. **A true 2-D VECTOR field.** The approved R51-3 zonal belt structure is
     carried unchanged as the base state, and the land-sea contrast is added
     as a thermally-driven perturbation -- the legacy `l5_winds_v20` chain
     (2-D temperature -> surface pressure -> geostrophic + friction wind),
     re-pointed at the new map. Carrying the belts rather than re-deriving
     them keeps R51-3's approved structure intact.
  3. **Stress integrated over phases**: the field of record is
     mean_over_phases( rho*Cd*|U|*U ) as a VECTOR, not the stress at the mean
     wind, and not a stress built from an annual-mean profile.

CONSTANTS CORRECTED AGAINST THE LEGACY SOURCE
---------------------------------------------
`l5_winds_v20.py` is stale on several: it carries the old radius
(6530 mi = 10,509 km), the old gravity (1.215 g), an ITCZ amplitude of 17 deg
and the old `g9_land_v11b.npy` map. v3 uses R53-3's radius 10,512.07 km,
R53-1's gravity 1.198 g, R51-3's ITCZ +/-15 deg and the stitched world.

DECLARED CHOICES the sources do not pin
---------------------------------------
  * the continentality amplitude and its latitude shape;
  * the thermal-pressure coefficient (legacy used 55 Pa/K);
  * the Ekman turning angle and the friction reduction factor;
  * the equatorial regularisation of f in the geostrophic step.
All are held IDENTICAL across phases, so phase-to-phase comparisons are
matched even though absolute magnitudes carry this uncertainty.

Run:  python c1_l5_winds_v3.py
"""

import hashlib
import json
import math
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_metric_v1 as M

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
STITCH = RF / "world_stitch_20260921_v1"
CONTRAST_PA = 800.0
STH = dict(phi_deg=25.3, sig_deg=10.0, amp_Pa=1000.0, season_frac=0.4, migrate_frac=0.4,
           basin_km=1000.0)

OMEGA_E = 7.2921e-5
OMEGA = 0.855 * OMEGA_E
A_M = M.RADIUS_KM * 1000.0            # R53-3 corrected radius
G_ACC = 1.198 * 9.80665               # R53-1 corrected gravity
TILT = 24.0                           # R51
ECC, PERI_DEG = 0.0167, 337.5         # R53-9 / canon
YEAR_ED = 620.0                       # R51
N_PHASE = 16                          # R51-2
P_SURF_ATM = 1.15                     # R53-11 (held)
RHO_AIR = 1.225 * P_SURF_ATM
RHO_SW = 1027.0
CD = 1.3e-3

WIND = dict(                          # R51-3, carried UNCHANGED
    trade_peak_ms=8.0, trade_lat=11.0, trade_width=11.0,
    westerly_peak_ms=12.5, westerly_lat=42.5, westerly_width=12.5,
    polar_peak_ms=5.0, polar_lat=74.0, polar_width=9.0,
    itcz_migration_deg=15.0,
)

# declared, not pinned by any source
CONT = dict(
    amp_K=6.0,              # ANNUAL land-sea contrast: warmer inland in the
                            # subtropics, colder inland at high latitude
    annual_flip_lat=45.0,   # latitude at which that annual sign flips
    lapse_K_per_km=6.5,     # elevation cooling fed into the pressure field
    seasonal_amp_K=9.0,     # seasonal swing added over continental interiors
    dP_per_K=55.0,          # Pa per K thermal pressure anomaly (legacy value)
    ekman_turn_deg=22.0,    # surface wind turning across the isobars
    friction_frac=0.60,     # surface wind as a fraction of geostrophic
    f_floor_lat=5.0,        # equatorial regularisation of f
    perturb_cap_ms=6.0,     # cap on the thermal perturbation magnitude
)


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def zonal_wind(lat_deg, shift_deg=0.0):
    """R51-3 belt structure, carried unchanged from c1_l5_winds_v2.py."""
    p = lat_deg - shift_deg
    ab = np.abs(p)
    trades = -WIND["trade_peak_ms"] * np.exp(
        -((ab - WIND["trade_lat"]) / WIND["trade_width"]) ** 2)
    west = WIND["westerly_peak_ms"] * np.exp(
        -((ab - WIND["westerly_lat"]) / WIND["westerly_width"]) ** 2)
    polar = -WIND["polar_peak_ms"] * np.exp(
        -((ab - WIND["polar_lat"]) / WIND["polar_width"]) ** 2)
    u = trades + west + polar
    return u * (1.0 - 0.55 * np.exp(-(p / 4.5) ** 2))


def phase_solar_longitudes(n=N_PHASE):
    """Solar longitude at the centre of each of the n equal-TIME phases,
    integrated on the real Kepler orbit rather than assumed uniform in angle."""
    m = 200000
    t = np.linspace(0.0, 1.0, m, endpoint=False)
    Mn = 2 * np.pi * t
    E = Mn.copy()
    for _ in range(60):
        E = E - (E - ECC * np.sin(E) - Mn) / (1 - ECC * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + ECC) * np.sin(E / 2),
                        np.sqrt(1 - ECC) * np.cos(E / 2))
    lam = np.mod(nu + math.radians(PERI_DEG), 2 * np.pi)
    edges = np.linspace(0, m, n + 1).astype(int)
    return np.array([lam[(a + b) // 2] for a, b in zip(edges[:-1], edges[1:])])


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--freeze", default=None)
    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    ap.add_argument("--lag-entry", default="lag_seed_air2d",
                    help="freeze entry whose EBM columns set the lag (R71: lag_seed_air2d)")
    a = ap.parse_args()
    FZ = Path(a.freeze) if a.freeze else None
    GEN = RF / f"l5_winds_20260922_v7_{a.tag}"
    if GEN.exists():
        raise SystemExit("REFUSED (S7-06 guard): generation exists")
    z = np.load(STITCH / "world_stitch_v1.npz", allow_pickle=False)
    land, elev = z["land"], z["elev"]
    H, W = land.shape
    lat, lon = M.world_latlon((H, W))
    LA = np.repeat(lat[:, None], W, 1)
    cosp = np.clip(np.cos(np.radians(LA)), 0.02, None)
    f = 2 * OMEGA * np.sin(np.radians(LA))
    f_reg = np.where(np.abs(LA) < CONT["f_floor_lat"],
                     2 * OMEGA * np.sin(np.radians(CONT["f_floor_lat"]))
                     * np.sign(np.where(LA == 0, 1.0, LA)), f)

    dlat_m = (2 * M.WORLD_LAT_MAX / H) * np.pi / 180.0 * A_M
    dlon_m = (360.0 / W) * np.pi / 180.0 * A_M * cosp

    # continentality: distance from the coast, normalised -> interior weight
    d_coast = ndimage.distance_transform_edt(land) * dlat_m / 1000.0
    interior = np.tanh(d_coast / 900.0)          # 0 at the coast -> 1 deep inland

    print("=" * 74)
    print("L5 WINDS v3 — 2-D, 16 phases, phase-integrated stress")
    print("=" * 74)
    print(f"radius {M.RADIUS_KM:,.2f} km (R53-3)   gravity {G_ACC/9.80665:.3f} g "
          f"(R53-1)   tilt {TILT} deg   ITCZ +/-{WIND['itcz_migration_deg']} deg")
    lams = phase_solar_longitudes()
    # ---- v4: the derived lags ----------------------------------------------
    import cearoi_climate_loader_v1 as CL
    A2, a2m = CL.load(a.lag_entry, purpose=a.purpose, freeze_path=FZ,
                      expect_keys=["rec_ocean_phases", "rec_land_phases", "lat_ebm", "land", "lat"])
    le_, ro_, rl_ = A2["lat_ebm"], A2["rec_ocean_phases"].astype(float), A2["rec_land_phases"].astype(float)
    h1 = lambda y: (-np.angle(np.fft.rfft(y)[1]) / (2 * np.pi)) % 1.0
    ref = h1(np.sin(lams))
    i15, i35 = int(np.argmin(np.abs(le_ - 15))), int(np.argmin(np.abs(le_ - 35)))
    fl15 = float(A2["land"][np.argmin(np.abs(A2["lat"] - 15.0))].mean())
    LAG_CIRC = (h1(fl15 * rl_[i15] + (1 - fl15) * ro_[i15]) - ref) % 1.0
    LAG_LAND = (h1(rl_[i35]) - ref) % 1.0
    print(f"v4 lags (derived, air2d {a2m['version']}): circulation {LAG_CIRC*YEAR_ED:.0f} Ed, "
          f"land thermal contrast {LAG_LAND*YEAR_ED:.0f} Ed")
    lam_fine = phase_solar_longitudes(3200)
    tf = (np.arange(3200) + 0.5) / 3200
    def ls_at(tfrac):
        return float(np.interp(tfrac % 1.0, tf, np.unwrap(lam_fine), period=1.0) % (2 * np.pi))
    tk = (np.arange(N_PHASE) + 0.5) / N_PHASE
    lam_circ = np.array([ls_at(t - LAG_CIRC) for t in tk])
    lam_land = np.array([ls_at(t - LAG_LAND) for t in tk])
    # ---- v5: the basin-scale ocean weight, once ------------------------------
    ocean_f = (~land).astype(float)
    Ob = np.empty_like(ocean_f)
    for r_ in range(H):
        sx_ = min(STH["basin_km"] * 1000.0 / max(float(dlon_m[r_, 0]), 1.0), W / 4)
        Ob[r_] = ndimage.gaussian_filter1d(ocean_f[r_], sx_, mode="wrap")
    Ob = ndimage.gaussian_filter1d(Ob, STH["basin_km"] * 1000.0 / float(dlat_m), axis=0, mode="nearest")
    O_anom = Ob - Ob.mean(axis=1, keepdims=True)
    PH_rec = np.zeros((N_PHASE, H, W))
    # ---- v6: anchor the realized contrast to Earth ---------------------------
    unit = np.exp(-((np.abs(LA) - STH["phi_deg"]) / STH["sig_deg"]) ** 2) * O_anom
    unit = unit - unit.mean(axis=1, keepdims=True)
    eastland = np.zeros_like(land); westland = np.zeros_like(land)
    for kk_ in range(1, 4):
        eastland |= np.roll(land, -kk_, 1); westland |= np.roll(land, kk_, 1)
    sub = (np.abs(LA) >= 15) & (np.abs(LA) < 35) & ~land
    eb = sub & eastland & ~westland
    interior = sub & ~eastland & ~westland
    c_unit = float(unit[interior].mean() - unit[eb].mean())
    STH["amp_Pa"] = CONTRAST_PA / max(c_unit, 1e-9)
    print(f"v6: unit-pattern interior-to-eastern-coast contrast {c_unit:.3f} -> amplitude "
          f"{STH['amp_Pa']:.0f} Pa for a realized {CONTRAST_PA:.0f} Pa")
    print(f"{N_PHASE} phases of {YEAR_ED/N_PHASE:.2f} Ed, solar longitudes from the "
          f"real orbit (e={ECC}, peri={PERI_DEG} deg)")

    TAUX = np.zeros((N_PHASE, H, W))
    TAUY = np.zeros((N_PHASE, H, W))
    U2 = np.zeros((N_PHASE, H, W))
    V2 = np.zeros((N_PHASE, H, W))

    for k, lam in enumerate(lams):
        # v4: the land-sea contrast follows the LAND's lagged season; the belts the thermal equator
        subsolar = math.degrees(math.asin(math.sin(math.radians(TILT))
                                          * math.sin(lam_land[k])))
        shift = WIND["itcz_migration_deg"] * math.sin(lam_circ[k])
        u_zonal = np.repeat(zonal_wind(lat, shift)[:, None], W, 1)

        # --- 2-D thermal anomaly: land-sea contrast, seasonally driven ------
        # land runs warmer than ocean in its summer and colder in its winter;
        # the swing grows with distance inland. Sign follows the subsolar
        # hemisphere, so it reverses between phases as a monsoon must.
        hemi = np.sign(LA)
        season_drive = math.sin(math.radians(subsolar)) / max(
            math.sin(math.radians(TILT)), 1e-9)
        # SEASONAL term: land warms in its own summer and cools in its winter,
        # more strongly the further inland. This is what reverses the monsoon
        # between phases.
        dT_seasonal = CONT["seasonal_amp_K"] * interior * hemi * season_drive
        # ANNUAL term: per l5_winds_v20's own note, land runs a warmer annual
        # mean in the subtropics and a COLDER one at high latitudes. The sign
        # flips at CONT["annual_flip_lat"].
        flip = np.tanh((CONT["annual_flip_lat"] - np.abs(LA)) / 12.0)
        dT_annual = CONT["amp_K"] * interior * flip
        dT = np.where(land, dT_seasonal + dT_annual, 0.0)
        # ELEVATION: high ground is colder, which deepens the thermal high
        # over it. Enters the PRESSURE construction, not just the map.
        dT = dT - np.where(land & (elev > 0), CONT["lapse_K_per_km"]
                           * elev / 1000.0, 0.0)

        # --- thermal pressure anomaly and the geostrophic response ----------
        P = -CONT["dP_per_K"] * dT
        # ---- v5: oceanic subtropical highs ------------------------------------
        seas_h = np.sign(LA) * math.sin(lam_circ[k])          # + in each hemisphere's summer
        phi_h = STH["phi_deg"] + STH["migrate_frac"] * np.sign(LA) * shift
        A_h = STH["amp_Pa"] * (1.0 + STH["season_frac"] * seas_h)
        pH = A_h * np.exp(-((np.abs(LA) - phi_h) / STH["sig_deg"]) ** 2) * O_anom
        pH = pH - pH.mean(axis=1, keepdims=True)
        PH_rec[k] = pH
        P = P + pH
        dPdy = np.gradient(P, axis=0) / (-dlat_m)      # +y is north; row grows south
        dPdx = np.gradient(P, axis=1) / dlon_m
        dPdx = (np.roll(P, -1, axis=1) - np.roll(P, 1, axis=1)) / (2 * dlon_m)

        ug = -dPdy / (RHO_AIR * f_reg)
        vg = dPdx / (RHO_AIR * f_reg)
        # Ekman turning toward low pressure + friction reduction
        th = math.radians(CONT["ekman_turn_deg"])
        up = CONT["friction_frac"] * (ug * math.cos(th) + vg * math.sin(th))
        vp = CONT["friction_frac"] * (-ug * math.sin(th) + vg * math.cos(th))
        mag = np.sqrt(up ** 2 + vp ** 2)
        scale = np.where(mag > CONT["perturb_cap_ms"],
                         CONT["perturb_cap_ms"] / np.maximum(mag, 1e-9), 1.0)
        up, vp = up * scale, vp * scale

        u = u_zonal + up
        v = vp
        spd = np.sqrt(u ** 2 + v ** 2)
        TAUX[k] = RHO_AIR * CD * spd * u
        TAUY[k] = RHO_AIR * CD * spd * v
        U2[k], V2[k] = u, v

    # --- THE FIELD OF RECORD: stress integrated over phases ----------------
    taux_int = TAUX.mean(axis=0)
    tauy_int = TAUY.mean(axis=0)
    # the wrong constructions, computed so the difference is on the record
    u_mean, v_mean = U2.mean(axis=0), V2.mean(axis=0)
    spd_mean = np.sqrt(u_mean ** 2 + v_mean ** 2)
    taux_atmean = RHO_AIR * CD * spd_mean * u_mean

    w = np.cos(np.radians(LA))
    wm = lambda x: float(np.sum(np.abs(x) * w) / np.sum(w))
    print(f"\narea-weighted |taux|:")
    print(f"  phase-integrated (FIELD OF RECORD)  {wm(taux_int):.5f}")
    print(f"  stress at the mean wind (WRONG)     {wm(taux_atmean):.5f}   "
          f"ratio {wm(taux_int)/max(wm(taux_atmean),1e-12):.3f}")
    print(f"area-weighted |tauy| (v2 had NONE)    {wm(tauy_int):.5f}  "
          f"= {100*wm(tauy_int)/max(wm(taux_int),1e-12):.1f}% of |taux|")

    # curl of the phase-integrated stress
    dtaux_dy = np.gradient(taux_int, axis=0) / (-dlat_m)
    dtauy_dx = (np.roll(tauy_int, -1, axis=1)
                - np.roll(tauy_int, 1, axis=1)) / (2 * dlon_m)
    curl = dtauy_dx - dtaux_dy

    # land-sea contrast actually realised
    lsc = wm(np.where(land, tauy_int, 0.0)) - wm(np.where(~land, tauy_int, 0.0))
    print(f"\nmonsoon check: |tauy| over land {wm(np.where(land,tauy_int,0)):.5f} "
          f"vs ocean {wm(np.where(~land,tauy_int,0)):.5f}")
    seasonal_reversal = float(np.abs(TAUY[0] - TAUY[N_PHASE // 2]).max())
    print(f"seasonal reversal: max |tauy(phase 0) - tauy(phase 8)| "
          f"{seasonal_reversal:.4f}  (v2 had no meridional stress at all)")

    GEN.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        GEN / "l5_winds_v7.npz",
        lat=lat, lon=lon,
        taux=taux_int.astype(np.float32), tauy=tauy_int.astype(np.float32),
        curl=curl.astype(np.float32),
        taux_phases=TAUX.astype(np.float32), tauy_phases=TAUY.astype(np.float32),
        u_phases=U2.astype(np.float32), v_phases=V2.astype(np.float32),
        solar_longitudes_rad=lams,
        circulation_longitudes_rad=lam_circ, land_season_longitudes_rad=lam_land,
        lag_circ_frac=np.float64(LAG_CIRC), lag_land_frac=np.float64(LAG_LAND),
        p_subtropical_high_phases=PH_rec.astype(np.float32),
    )
    report = dict(
        producer="c1_l5_winds_v7.py", date=str(date.today()), contrast_Pa=CONTRAST_PA, tag=a.tag,
        lag_entry=a.lag_entry,
        v5_change=dict(subtropical_highs=STH, authority="R70-12",
                       pH_max_Pa=float(np.abs(PH_rec).max())),
        v4_change=dict(lag_circ_Ed=LAG_CIRC * YEAR_ED, lag_land_Ed=LAG_LAND * YEAR_ED,
                       derived_from=a2m["version"], authority="R70-9"),
        authority="F09/D02 (audit); author 2026-09-22 promoted ALL of F09; "
                  "R51-2 16-phase axis; R51-3 belt structure carried unchanged",
        supersedes="l5_winds_20260922_v2 (zonal only, stress from the "
                   "annual-mean wind, +28.8% high)",
        constants=dict(radius_km=M.RADIUS_KM, gravity_g=G_ACC / 9.80665,
                       tilt_deg=TILT, ecc=ECC, perihelion_deg=PERI_DEG,
                       n_phases=N_PHASE, phase_len_Ed=YEAR_ED / N_PHASE,
                       rho_air=RHO_AIR, Cd=CD, **WIND),
        declared_choices=CONT,
        stress_field_of_record="mean over phases of rho*Cd*|U|*U, VECTOR",
        diagnostics=dict(
            taux_phase_integrated=round(wm(taux_int), 5),
            taux_at_mean_wind=round(wm(taux_atmean), 5),
            ratio=round(wm(taux_int) / max(wm(taux_atmean), 1e-12), 3),
            tauy_phase_integrated=round(wm(tauy_int), 5),
            tauy_fraction_of_taux=round(
                100 * wm(tauy_int) / max(wm(taux_int), 1e-12), 1),
            seasonal_tauy_reversal_max=round(seasonal_reversal, 4),
        ),
        provenance={"world_stitch": sha256(STITCH / "world_stitch_v1.npz")},
        caveats=[
            "the belt structure is R51-3's, carried unchanged; only the "
            "land-sea perturbation is new",
            "FIRST v3 RUN DISCARDED before use: amp_K and the elevation-lapse "
            "term were multiplied by 0.0, so two DECLARED parameters did "
            "nothing. Caught by reading the script's own output against its "
            "own parameter block. Nothing consumed that run.",
            "the thermal perturbation is parametric (declared constants), not "
            "a solved 2-D EBM; the build spec's own seasonal treatment is "
            "parametric for the same reason",
            "no orographic blocking; elevation enters through the thermal "
            "pressure field but does not block flow",
        ],
    )
    (GEN / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"  v5 subtropical highs: max |p_H| {np.abs(PH_rec).max():.0f} Pa")
    print(f"\nwrote {GEN.name}/l5_winds_v7.npz")


if __name__ == "__main__":
    main()
