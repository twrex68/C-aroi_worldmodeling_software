#!/usr/bin/env python3
"""
c1_l5_winds_v10.py  --  v9 + (1) wet/lake factors applied BEFORE the deformation-radius smoothing (v9 put a
pressure step at every great-lake shore); (2) --lake-damp D (default 0.5; 1.0 = v9): land anomaly x (1 - D f_lake)
instead of zeroed over lakes (a deep lake damps the seasonal air range over it to ~half the land's, not to the
zonal mean); (3) u_free_phases / v_free_phases, the total wind BEFORE blocking, for L6's orographic uplift (the
air that rains out flows OVER the crest; the blocked surface wind is for L4 stress and surface weather);
(4) --dp-per-k (default 55 = legacy) so the thermal-coefficient decision can be swept. Nulls: --legacy = v7;
--thermal-smooth-km 0 --lake-damp 1.0 = v8 p3a on the v8 keys.

c1_l5_winds_v9.py  --  v8 + (1) the thermal pressure anomaly SMOOTHED at the deformation-radius scale
(--thermal-smooth-km, default 500 km; 0 = v8 bit-for-bit): the air2d field has coastal temperature steps
that the atmosphere's pressure response cannot carry (L_R = N H / f ~ 500-1000 km); with them the 10 m/s
cap bound on 31% of land in some phase (v8 p3a). (2) --thermal-frame {sealevel,surface}, a declared
sensitivity on the plateau convention (v8 = sealevel). (3) an orographic-uplift diagnostic per rung, the
forcing L6's orography term will see. Everything else is v8 (and --legacy is still v7).

c1_l5_winds_v8.py  --  R82-5 (2026-09-24): the WIND-MODEL REPAIRS, "repair first, then carve".

v8 = v7 + the audited defects repaired + the author's interaction list, each as a SWITCH measured on a
LADDER inside one run, with a `--legacy` path that reproduces v7 BIT-FOR-BIT (the null regression).

THE LADDER (each rung adds one change to the rung before; every rung's diagnostics are in report.json)
  V0 legacy       = c1_l5_winds_v7 exactly (its G01 variable shadowing INCLUDED, so the null regression
                    proves the code path unchanged).
  V1 fix_g01      G01 (audit OA-01, VERIFIED at source 2026-09-24): v7 l.220 defines `interior` as the land
                    continentality weight, l.265 overwrites it with an ocean-only subtropical mask, so both
                    land thermal terms were identically zero. V1 gives the two masks their own names.
  V2 balance      G02 (audit OA-02): v7 applied one clockwise 22 deg rotation in both hemispheres, so the
                    frictional component pointed UP the pressure gradient in the north. V2 replaces the
                    rotation + f-floor by the LINEAR DRAG-CORIOLIS BALANCE
                        r u - f v = -P_x / rho,   r v + f u = -P_y / rho
                    whose solution turns toward low pressure in BOTH hemispheres by atan(r/|f|), and goes
                    smoothly to down-gradient flow at the equator (no f floor, no clamp; the bound is the
                    balance itself). r is set from the v7 angle (22 deg at 45 deg lat) so only the physics
                    changes, not the declared magnitude; kappa = 0.60 / cos(22 deg) reproduces v7's 0.60
                    surface/geostrophic ratio at 45 deg.
  V3 surface_bl   the boundary layer differs over sea and land (the author: "thermal mixing", "over seas",
                    "over coasts"): cross-isobar angle ~15 deg over sea, ~35 deg over land; surface wind
                    ~0.70 of geostrophic over sea, ~0.45 over land. Earth boundary-layer observations
                    (Wallace & Hobbs 2006, Atmospheric Science 2nd ed., sec. 7.2 (Ekman layer): 10-20 deg
                    over ocean, 25-45 deg over land, surface wind about 2/3 of geostrophic over sea and
                    about 1/2 over land; Stull 1988, Boundary Layer Meteorology). Blended at coasts by the
                    physics mask's ocean fraction. Configuration-independent (sec. 3b), so valid for Cearoi.
  V4 thermal      the thermal pressure anomaly is taken from the chain's OWN 2-D, 16-phase air temperature
                    (air2d, R68/R81 lever C) instead of v7's parametric continentality (amp 6 K / 9 K /
                    flip 45 deg / separate land lag, all declared and unsourced). air2d already carries the
                    land-sea heat-capacity contrast, the maritime coastal transition (900 km), the elevation
                    lapse, the snow albedo and the correct lags. The anomaly is the SEA-LEVEL-REDUCED
                    temperature's departure from its zonal mean, so a heated plateau gives a summer low and a
                    winter high (the Earth pattern: Tibet), instead of v7's permanent orographic high. Applied
                    over land AND sea (the legacy l5_winds_v20 convention; a warm boundary current is a real
                    pressure driver). dP/dT stays 55 Pa/K (legacy, declared). The v7 subtropical highs
                    (v5/v6, Earth-anchored 800 Pa) are kept unchanged on top.
  V5 wet_lake     (the author: "dry land, wet/vegetated land, interior lakes") the land anomaly is damped by
                    evaporative cooling, x (1 - KAPPA_WET * beta), beta = AET/PET per phase from L8 stage A
                    (the same beta L6 v10 uses), KAPPA_WET 0.30 declared (Bowen-ratio reasoning: wet land
                    returns ~60-70% of net radiation as latent heat, dry land ~10-20%; a 20-40% smaller
                    summer warm anomaly over wet land is the order observed between humid and arid interiors
                    at equal latitude); and x (1 - f_lake): the lake share of a cell does not join the land
                    swing (physics mask). Sensitivity KAPPA_WET 0 / 0.3 / 0.5 is in the report.
  V6 blocking     (the author: "over large mountain ranges") stably stratified flow cannot climb a barrier
                    when the Froude number U_n / (N dh) < 1; the part below the dividing streamline is
                    BLOCKED and DEFLECTED along the barrier (Sheppard 1956; Smith 1989), to the left of the
                    incident flow in the north and to the right in the south (barrier jets). Implemented on
                    the 100-km-smoothed stitch elevation (the same smoothing L6's orography uses): blocked
                    fraction B = clip(1 - Fr, 0, 1) on the uphill component over a rise dh = |grad h| x
                    L_BLOCK (200 km); that component is removed and re-added along the contour, so speed is
                    conserved. N = 0.01 s^-1 x sqrt(g_rel) = 0.0109 (Earth tropospheric value scaled by
                    gravity). Applied to the TOTAL wind (belts + perturbation).
  FIELD OF RECORD = V6 (all on). The stress is still mean over phases of rho Cd |U| U, vector (v3).

CAP. v7 capped the thermal perturbation at 6 m/s (a clamp). The balance bounds the tropics by r itself; the
cap is kept as a safety at CAP_NEW = 10 m/s (the observed range of monsoon surface inflow, 5-10 m/s) and the
fraction of cells it binds is REPORTED per rung; if it binds widely, that is the result (master prompt sec.1).

NEW OUTPUTS for L9 and the synoptic sheet: p_thermal_phases, p_anom_phases (thermal + subtropical), the
annual blocked fraction, and the turning-angle map. Everything v7 wrote is still written.

INPUTS. The stitch (elev, land); air2d via the freeze (--thermal-entry, default "air2d"); the lag entry
(--lag-entry) as v7; physics_mask via the freeze (f_ocean, f_lake); L8 stage A via --land-et <npz> (the L6 v10
pattern; the freeze has no stage-A entry -- M2 debt, same as L6). Regrids use CELL CENTRES on both grids
(audit OA-11/G14: L6 and the thermal core use an edge convention for the source longitude; v8 does not).

NULL REGRESSION.  python c1_l5_winds_v8.py --legacy --tag null_<x> ...  must equal l5_winds_v7 for the same
freeze / lag entry, all arrays bit-identical (checked by c1_l5_winds_v8_null_check_v1.py).

Run (field of record):
  python c1_tracked_run_v2.py --authority R82-5 --why "..." -- c1_l5_winds_v8.py --tag p3a --freeze <f>
      --purpose experiment --lag-entry air2d --thermal-entry air2d --land-et <stage A npz>
"""

import argparse
import hashlib
import json
import math
import sys
from datetime import date
from pathlib import Path

import numpy as np
from scipy import ndimage

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cearoi_metric_v1 as M                      # noqa: E402
import cearoi_climate_loader_v1 as CL             # noqa: E402

RF = PROJECT / "v3_new_world/modeling/intermediates/rf1"
STITCH = RF / "world_stitch_20260921_v1"
CONTRAST_PA = 800.0
STH = dict(phi_deg=25.3, sig_deg=10.0, amp_Pa=1000.0, season_frac=0.4, migrate_frac=0.4,
           basin_km=1000.0)

OMEGA_E = 7.2921e-5
OMEGA = 0.855 * OMEGA_E
A_M = M.RADIUS_KM * 1000.0            # R53-3 corrected radius
G_REL = 1.198                         # R53-1
G_ACC = G_REL * 9.80665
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

# v7's declared choices (legacy path and the parametric thermal option)
CONT = dict(
    amp_K=6.0, annual_flip_lat=45.0, lapse_K_per_km=6.5, seasonal_amp_K=9.0,
    dP_per_K=55.0, ekman_turn_deg=22.0, friction_frac=0.60, f_floor_lat=5.0,
    perturb_cap_ms=6.0,
)

# v8 declared choices (each cited in the docstring)
BL = dict(theta_sea_deg=15.0, theta_land_deg=35.0, ratio_sea=0.70, ratio_land=0.45,
          ref_lat_deg=45.0)
WET = dict(kappa_wet=0.30, pet_floor_mm=5.0)
BLOCK = dict(N_s=0.01 * math.sqrt(G_REL), L_km=200.0, h_min_m=50.0, smooth_km=100.0)
CAP_NEW = 10.0
DP_PER_K = CONT["dP_per_K"]


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# carried verbatim from v7
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# v8 pure functions (fixtures in test_c1_l5_winds_v8.py)
# ---------------------------------------------------------------------------

def r_kappa_for(theta_deg, ratio, ref_lat_deg=45.0):
    """Rayleigh friction r (s^-1) giving cross-isobar angle theta at ref_lat, and the multiplier kappa
    giving surface/geostrophic = ratio there (the balance itself supplies cos theta)."""
    f_ref = 2 * OMEGA * math.sin(math.radians(ref_lat_deg))
    r = math.tan(math.radians(theta_deg)) * f_ref
    kappa = ratio / math.cos(math.radians(theta_deg))
    return r, kappa


def surface_wind_balance(dPdx, dPdy, f, r, kappa, cap):
    """Linear drag-Coriolis balance  r u - f v = -Px/rho,  r v + f u = -Py/rho  (SI).
    Turns toward LOW pressure in both hemispheres by atan(r/|f|); pure down-gradient at f = 0.
    Returns (u, v, cap_binding_mask)."""
    den = RHO_AIR * (r * r + f * f)
    u = -(r * dPdx + f * dPdy) / den
    v = -(r * dPdy - f * dPdx) / den
    u, v = kappa * u, kappa * v
    mag = np.sqrt(u * u + v * v)
    bind = mag > cap
    scale = np.where(bind, cap / np.maximum(mag, 1e-9), 1.0)
    return u * scale, v * scale, bind


def block_deflect(u, v, gx, gy, sign_f, N_s, L_m, h_min_m):
    """Orographic blocking + deflection of the TOTAL surface wind.
    gx, gy: gradient of the smoothed terrain (m/m, east and north). The uphill component U_n over a rise
    dh = |grad h| L is blocked by B = clip(1 - U_n/(N dh), 0, 1) when U_n > 0 and dh > h_min; the blocked
    part is turned along the contour to the left of the flow where sign_f > 0 (north), right where < 0,
    preserving speed. Returns (u2, v2, B)."""
    g = np.hypot(gx, gy)
    ok = g > (h_min_m / L_m)
    nx = np.where(ok, gx / np.maximum(g, 1e-30), 0.0)
    ny = np.where(ok, gy / np.maximum(g, 1e-30), 0.0)
    Un = u * nx + v * ny                                    # uphill component
    dh = g * L_m
    Fr = np.where((Un > 0) & ok, Un / np.maximum(N_s * dh, 1e-9), np.inf)
    B = np.clip(1.0 - Fr, 0.0, 1.0)
    b = B * np.maximum(Un, 0.0)
    # contour direction: left-normal of the uphill normal is (-ny, nx); choose the sign so that the
    # deflection lies to the left (north) / right (south) of the incident flow
    tx, ty = -ny, nx
    left_of_flow = -v * tx + u * ty                          # cross(flow, t) > 0 -> t is left of the flow
    s = np.where(left_of_flow * sign_f >= 0, 1.0, -1.0)
    tx, ty = s * tx, s * ty
    u2 = u - b * nx + b * tx
    v2 = v - b * ny + b * ty
    return u2, v2, B


def smoothed_terrain_gradient(elev, land, dlat_m, dlon_m, smooth_km):
    """Elevation smoothed at smooth_km (latitude-scaled in x), gradient in m/m (east, north)."""
    H, W = elev.shape
    es = np.where(land, elev, 0.0).astype(np.float64)
    for r_ in range(H):
        sx = min(smooth_km * 1000.0 / max(float(dlon_m[r_, 0]), 1.0), W / 4)
        es[r_] = ndimage.gaussian_filter1d(es[r_], sx, mode="wrap")
    es = ndimage.gaussian_filter1d(es, smooth_km * 1000.0 / float(dlat_m), axis=0, mode="nearest")
    gx = (np.roll(es, -1, axis=1) - np.roll(es, 1, axis=1)) / (2 * dlon_m)
    gy = np.zeros_like(es)
    gy[1:-1] = -(es[2:] - es[:-2]) / (2 * dlat_m)            # row grows south
    return es, gx, gy


def regrid_centres(F, src_lat, src_W, dst_lat, dst_lon):
    """(Hs, Ws) field with row centres src_lat (descending) and column centres (j+0.5)*360/Ws
    -> (Hd, Wd) at dst_lat (descending) x dst_lon (centres). Periodic in longitude."""
    src_lon = (np.arange(src_W) + 0.5) * 360.0 / src_W
    inl = np.empty((F.shape[0], len(dst_lon)))
    for r_ in range(F.shape[0]):
        inl[r_] = np.interp(dst_lon, src_lon, F[r_], period=360.0)
    out = np.empty((len(dst_lat), len(dst_lon)))
    sl = src_lat[::-1]
    for c_ in range(len(dst_lon)):
        out[:, c_] = np.interp(dst_lat, sl, inl[::-1, c_])
    return out


# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--freeze", default=None)
    ap.add_argument("--purpose", default="solve", choices=["solve", "experiment"])
    ap.add_argument("--lag-entry", default="lag_seed_air2d")
    ap.add_argument("--thermal-entry", default="air2d", help="freeze entry for the 2-D air temperature (V4+)")
    ap.add_argument("--land-et", default=None, help="L8 stage A npz (aet_phases/pet_phases) for V5's beta")
    ap.add_argument("--legacy", action="store_true", help="V0 only: reproduce v7 bit-for-bit (null regression)")
    ap.add_argument("--record", default="V6", help="which rung is the field of record (default V6)")
    ap.add_argument("--thermal-smooth-km", type=float, default=500.0,
                    help="v9: deformation-radius smoothing of the thermal anomaly (0 = v8)")
    ap.add_argument("--thermal-frame", default="sealevel", choices=["sealevel", "surface"],
                    help="v9: plateau convention for the air2d anomaly (sealevel = v8)")
    ap.add_argument("--lake-damp", type=float, default=0.5, help="v10: land anomaly x (1 - D f_lake); 1.0 = v9")
    ap.add_argument("--dp-per-k", type=float, default=CONT["dP_per_K"], help="v10: thermal pressure coefficient, Pa/K (55 = legacy)")
    a = ap.parse_args()
    FZ = Path(a.freeze) if a.freeze else None
    GEN = RF / f"l5_winds_20260924_v10_{a.tag}"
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
    sign_f = np.sign(np.where(LA == 0, 1.0, LA))
    dlat_m = (2 * M.WORLD_LAT_MAX / H) * np.pi / 180.0 * A_M
    dlon_m = (360.0 / W) * np.pi / 180.0 * A_M * cosp

    # continentality (v7 l.220), under its OWN name
    d_coast = ndimage.distance_transform_edt(land) * dlat_m / 1000.0
    land_cont = np.tanh(d_coast / 900.0)

    print("=" * 74)
    print("L5 WINDS v8 -- R82-5 repairs; ladder V0..V6; legacy null path" if not a.legacy
          else "L5 WINDS v8 -- LEGACY (V0) null-regression path")
    print("=" * 74)
    lams = phase_solar_longitudes()
    # ---- the derived lags (v4/v7, verbatim) --------------------------------------
    A2, a2m = CL.load(a.lag_entry, purpose=a.purpose, freeze_path=FZ,
                      expect_keys=["rec_ocean_phases", "rec_land_phases", "lat_ebm", "land", "lat"])
    le_, ro_, rl_ = A2["lat_ebm"], A2["rec_ocean_phases"].astype(float), A2["rec_land_phases"].astype(float)
    h1 = lambda y: (-np.angle(np.fft.rfft(y)[1]) / (2 * np.pi)) % 1.0
    ref = h1(np.sin(lams))
    i15, i35 = int(np.argmin(np.abs(le_ - 15))), int(np.argmin(np.abs(le_ - 35)))
    fl15 = float(A2["land"][np.argmin(np.abs(A2["lat"] - 15.0))].mean())
    LAG_CIRC = (h1(fl15 * rl_[i15] + (1 - fl15) * ro_[i15]) - ref) % 1.0
    LAG_LAND = (h1(rl_[i35]) - ref) % 1.0
    print(f"lags (derived, {a.lag_entry} {a2m['version']}): circulation {LAG_CIRC*YEAR_ED:.0f} Ed, "
          f"land thermal contrast {LAG_LAND*YEAR_ED:.0f} Ed")
    lam_fine = phase_solar_longitudes(3200)
    tf = (np.arange(3200) + 0.5) / 3200

    def ls_at(tfrac):
        return float(np.interp(tfrac % 1.0, tf, np.unwrap(lam_fine), period=1.0) % (2 * np.pi))
    tk = (np.arange(N_PHASE) + 0.5) / N_PHASE
    lam_circ = np.array([ls_at(t - LAG_CIRC) for t in tk])
    lam_land = np.array([ls_at(t - LAG_LAND) for t in tk])
    # ---- v5/v6 subtropical highs, verbatim, with the masks NAMED -------------------
    ocean_f = (~land).astype(float)
    Ob = np.empty_like(ocean_f)
    for r_ in range(H):
        sx_ = min(STH["basin_km"] * 1000.0 / max(float(dlon_m[r_, 0]), 1.0), W / 4)
        Ob[r_] = ndimage.gaussian_filter1d(ocean_f[r_], sx_, mode="wrap")
    Ob = ndimage.gaussian_filter1d(Ob, STH["basin_km"] * 1000.0 / float(dlat_m), axis=0, mode="nearest")
    O_anom = Ob - Ob.mean(axis=1, keepdims=True)
    unit = np.exp(-((np.abs(LA) - STH["phi_deg"]) / STH["sig_deg"]) ** 2) * O_anom
    unit = unit - unit.mean(axis=1, keepdims=True)
    eastland = np.zeros_like(land); westland = np.zeros_like(land)
    for kk_ in range(1, 4):
        eastland |= np.roll(land, -kk_, 1); westland |= np.roll(land, kk_, 1)
    sub = (np.abs(LA) >= 15) & (np.abs(LA) < 35) & ~land
    eb = sub & eastland & ~westland
    sub_interior = sub & ~eastland & ~westland          # v7 called this `interior` too (G01)
    c_unit = float(unit[sub_interior].mean() - unit[eb].mean())
    STH["amp_Pa"] = CONTRAST_PA / max(c_unit, 1e-9)
    print(f"v6 anchor: unit-pattern contrast {c_unit:.3f} -> amplitude {STH['amp_Pa']:.0f} Pa "
          f"for a realized {CONTRAST_PA:.0f} Pa")

    # ---- v8 inputs (not loaded on the legacy path) ----------------------------------
    f_ocean = f_lake = None
    dT_air = None
    beta_w = None
    es = gx = gy = None
    if not a.legacy:
        PM, pmm = CL.load("physics_mask", purpose=a.purpose, freeze_path=FZ, expect_keys=["f_ocean", "f_lake"])
        f_ocean = PM["f_ocean"].astype(np.float64)
        f_lake = PM["f_lake"].astype(np.float64)
        T2, t2m = CL.load(a.thermal_entry, purpose=a.purpose, freeze_path=FZ,
                          expect_keys=["T_surface_phases", "lapse_land", "lat"])
        Ts, lap, lat_s = T2["T_surface_phases"].astype(np.float64), T2["lapse_land"].astype(np.float64), T2["lat"]
        Ws = Ts.shape[2]
        dT_air = np.empty((N_PHASE, H, W))
        for k in range(N_PHASE):
            tsl = (Ts[k] + lap) if a.thermal_frame == "sealevel" else Ts[k]     # v9 frame option
            dT_air[k] = regrid_centres(tsl - tsl.mean(axis=1, keepdims=True), lat_s, Ws, lat, lon)
        # v10: the L_R smoothing is applied per rung AFTER the wet/lake factors (see smooth_LR)
        print(f"thermal anomaly from {a.thermal_entry} {t2m['version']} (frame {a.thermal_frame}, smooth "
              f"{a.thermal_smooth_km:.0f} km): |dT| p99 {np.percentile(np.abs(dT_air), 99):.2f} K, max "
              f"{np.abs(dT_air).max():.2f} K")
        if a.land_et:
            wb = np.load(a.land_et, allow_pickle=False)
            aet, pet = wb["aet_phases"].astype(np.float64), wb["pet_phases"].astype(np.float64)
            beta_src = np.where(pet > WET["pet_floor_mm"], np.clip(aet / np.maximum(pet, 1e-9), 0, 1), 1.0)
            beta_w = np.empty((N_PHASE, H, W))
            for k in range(N_PHASE):
                beta_w[k] = np.clip(regrid_centres(beta_src[k], wb["lat"], beta_src.shape[2], lat, lon), 0, 1)
            print(f"beta = AET/PET from {Path(a.land_et).parent.name}: land mean {beta_w[:, land].mean():.3f}")
        else:
            print("no --land-et: V5 wet factor is 1 (declared)")
    es, gx, gy = smoothed_terrain_gradient(elev, land, dlat_m, dlon_m, BLOCK["smooth_km"])   # v9: always (diag)

    # ---- boundary-layer parameters -------------------------------------------------
    r22, k22 = r_kappa_for(CONT["ekman_turn_deg"], CONT["friction_frac"], BL["ref_lat_deg"])
    r_sea, k_sea = r_kappa_for(BL["theta_sea_deg"], BL["ratio_sea"], BL["ref_lat_deg"])
    r_land, k_land = r_kappa_for(BL["theta_land_deg"], BL["ratio_land"], BL["ref_lat_deg"])
    if f_ocean is not None:
        r_surf = f_ocean * r_sea + (1 - f_ocean) * r_land
        k_surf = f_ocean * k_sea + (1 - f_ocean) * k_land

    def smooth_LR(F):
        """v10: deformation-radius smoothing of a thermal anomaly field (0 km = identity, bit-exact)."""
        if a.thermal_smooth_km <= 0:
            return F
        sm = F.copy()
        for r_ in range(H):
            sx_ = min(a.thermal_smooth_km * 1000.0 / max(float(dlon_m[r_, 0]), 1.0), W / 4)
            sm[r_] = ndimage.gaussian_filter1d(sm[r_], sx_, mode="wrap")
        return ndimage.gaussian_filter1d(sm, a.thermal_smooth_km * 1000.0 / float(dlat_m), axis=0, mode="nearest")

    RUNGS = [
        ("V0", dict(fix_g01=False, balance=False, surface_bl=False, thermal="param", wet_lake=False, blocking=False, cap=CONT["perturb_cap_ms"])),
        ("V1", dict(fix_g01=True, balance=False, surface_bl=False, thermal="param", wet_lake=False, blocking=False, cap=CONT["perturb_cap_ms"])),
        ("V2", dict(fix_g01=True, balance=True, surface_bl=False, thermal="param", wet_lake=False, blocking=False, cap=CONT["perturb_cap_ms"])),
        ("V3", dict(fix_g01=True, balance=True, surface_bl=True, thermal="param", wet_lake=False, blocking=False, cap=CONT["perturb_cap_ms"])),
        ("V4", dict(fix_g01=True, balance=True, surface_bl=True, thermal="air2d", wet_lake=False, blocking=False, cap=CAP_NEW)),
        ("V5", dict(fix_g01=True, balance=True, surface_bl=True, thermal="air2d", wet_lake=True, blocking=False, cap=CAP_NEW)),
        ("V6", dict(fix_g01=True, balance=True, surface_bl=True, thermal="air2d", wet_lake=True, blocking=True, cap=CAP_NEW)),
    ]
    if a.legacy:
        RUNGS = RUNGS[:1]
        a.record = "V0"

    w = np.cos(np.radians(LA))
    wm = lambda x: float(np.sum(np.abs(x) * w) / np.sum(w))
    interior_hi = land & (d_coast > 1000.0) & (np.abs(LA) >= 45) & (np.abs(LA) < 65)
    subtrop_land = land & (np.abs(LA) >= 15) & (np.abs(LA) < 35)
    trop_coast_land = land & (np.abs(LA) < 30) & (d_coast < 500.0)
    mountain = land & (elev > 1500.0)
    upland = land & (elev > 500.0) & (elev <= 1500.0)
    lowland = land & (elev <= 500.0)

    def run_rung(cfg, kappa_wet=WET["kappa_wet"]):
        TAUX = np.zeros((N_PHASE, H, W)); TAUY = np.zeros((N_PHASE, H, W))
        U2 = np.zeros((N_PHASE, H, W)); V2 = np.zeros((N_PHASE, H, W))
        PTH = np.zeros((N_PHASE, H, W), np.float32); PH_rec = np.zeros((N_PHASE, H, W), np.float32)
        BREC = np.zeros((H, W)); bind_frac = []
        UF = np.zeros((N_PHASE, H, W)); VF = np.zeros((N_PHASE, H, W))
        for k, lam in enumerate(lams):
            subsolar = math.degrees(math.asin(math.sin(math.radians(TILT)) * math.sin(lam_land[k])))
            shift = WIND["itcz_migration_deg"] * math.sin(lam_circ[k])
            u_zonal = np.repeat(zonal_wind(lat, shift)[:, None], W, 1)
            # ---- thermal pressure anomaly ----
            if cfg["thermal"] == "param":
                mult = land_cont if cfg["fix_g01"] else sub_interior     # V0 reproduces G01 exactly
                hemi = np.sign(LA)
                season_drive = math.sin(math.radians(subsolar)) / max(math.sin(math.radians(TILT)), 1e-9)
                dT_seasonal = CONT["seasonal_amp_K"] * mult * hemi * season_drive
                flip = np.tanh((CONT["annual_flip_lat"] - np.abs(LA)) / 12.0)
                dT_annual = CONT["amp_K"] * mult * flip
                dT = np.where(land, dT_seasonal + dT_annual, 0.0)
                dT = dT - np.where(land & (elev > 0), CONT["lapse_K_per_km"] * elev / 1000.0, 0.0)
            else:
                dT = dT_air[k].copy()
                if cfg["wet_lake"]:
                    fac = np.ones((H, W))
                    if beta_w is not None:
                        fac = fac * (1.0 - kappa_wet * beta_w[k])
                    fac = fac * (1.0 - a.lake_damp * f_lake)                 # v10: damped, not zeroed
                    dT = np.where(land, dT * fac, dT)
                dT = smooth_LR(dT)                                          # v10: after the factors
            P = -(a.dp_per_k if cfg["thermal"] == "air2d" else CONT["dP_per_K"]) * dT
            PTH[k] = P
            # ---- v5 subtropical highs (verbatim) ----
            seas_h = np.sign(LA) * math.sin(lam_circ[k])
            phi_h = STH["phi_deg"] + STH["migrate_frac"] * np.sign(LA) * shift
            A_h = STH["amp_Pa"] * (1.0 + STH["season_frac"] * seas_h)
            pH = A_h * np.exp(-((np.abs(LA) - phi_h) / STH["sig_deg"]) ** 2) * O_anom
            pH = pH - pH.mean(axis=1, keepdims=True)
            PH_rec[k] = pH
            P = P + pH
            dPdy = np.gradient(P, axis=0) / (-dlat_m)
            dPdx = np.gradient(P, axis=1) / dlon_m
            dPdx = (np.roll(P, -1, axis=1) - np.roll(P, 1, axis=1)) / (2 * dlon_m)
            # ---- surface wind from the pressure anomaly ----
            if not cfg["balance"]:                                     # v7 verbatim (G02 included)
                ug = -dPdy / (RHO_AIR * f_reg)
                vg = dPdx / (RHO_AIR * f_reg)
                th = math.radians(CONT["ekman_turn_deg"])
                up = CONT["friction_frac"] * (ug * math.cos(th) + vg * math.sin(th))
                vp = CONT["friction_frac"] * (-ug * math.sin(th) + vg * math.cos(th))
                mag = np.sqrt(up ** 2 + vp ** 2)
                bind = mag > cfg["cap"]
                scale = np.where(bind, cfg["cap"] / np.maximum(mag, 1e-9), 1.0)
                up, vp = up * scale, vp * scale
            else:
                rr = r_surf if cfg["surface_bl"] else r22
                kk = k_surf if cfg["surface_bl"] else k22
                up, vp, bind = surface_wind_balance(dPdx, dPdy, f, rr, kk, cfg["cap"])
            bind_frac.append(float(bind.mean()))
            u = u_zonal + up
            v = vp
            UF[k], VF[k] = u, v                                   # v10: free wind (pre-blocking)
            if cfg["blocking"]:
                u, v, B = block_deflect(u, v, gx, gy, sign_f, BLOCK["N_s"], BLOCK["L_km"] * 1000.0, BLOCK["h_min_m"])
                BREC = np.maximum(BREC, B)
            spd = np.sqrt(u ** 2 + v ** 2)
            TAUX[k] = RHO_AIR * CD * spd * u
            TAUY[k] = RHO_AIR * CD * spd * v
            U2[k], V2[k] = u, v
        taux_int, tauy_int = TAUX.mean(axis=0), TAUY.mean(axis=0)
        u_mean, v_mean = U2.mean(axis=0), V2.mean(axis=0)
        # diagnostics
        pth_swing = PTH.max(axis=0) - PTH.min(axis=0)
        uplift = np.maximum(U2 * gx[None] + V2 * gy[None], 0.0).mean(axis=0)     # surface (blocked) wind
        uplift_f = np.maximum(UF * gx[None] + VF * gy[None], 0.0).mean(axis=0)   # v10: FREE wind = what L6 reads
        diag = dict(
            taux_phase_integrated=round(wm(taux_int), 5),
            tauy_phase_integrated=round(wm(tauy_int), 5),
            tauy_fraction_of_taux=round(100 * wm(tauy_int) / max(wm(taux_int), 1e-12), 1),
            tauy_land=round(wm(np.where(land, tauy_int, 0.0)), 5),
            tauy_ocean=round(wm(np.where(~land, tauy_int, 0.0)), 5),
            seasonal_tauy_reversal_max=round(float(np.abs(TAUY[0] - TAUY[N_PHASE // 2]).max()), 4),
            cap_binding_frac_mean=round(float(np.mean(bind_frac)), 4),
            cap_binding_frac_land_max=round(float(np.mean([b for b in bind_frac])), 4),
            p_thermal_abs_max_hPa=round(float(np.abs(PTH).max()) / 100.0, 2),
            interior_45_65_seasonal_swing_hPa=(round(float(pth_swing[interior_hi].mean()) / 100.0, 2)
                                               if interior_hi.any() else None),
            subtropical_land_lowest_decile_hPa=(round(float(np.percentile(PTH.min(axis=0)[subtrop_land], 10)) / 100.0, 2)
                                                if subtrop_land.any() else None),
            tropical_coast_land_perturbation_range_ms=(round(float(np.mean(
                (np.hypot(U2 - u_zonal_annual(lat, W, lam_circ), V2).max(axis=0) - np.hypot(U2 - u_zonal_annual(lat, W, lam_circ), V2).min(axis=0))[trop_coast_land])), 3)
                if trop_coast_land.any() else None),
            mean_speed_land=round(float(np.hypot(U2, V2)[:, land].mean()), 3),
            mean_speed_ocean=round(float(np.hypot(U2, V2)[:, ~land].mean()), 3),
            uplift_proxy_sum_mountain=round(float((uplift * w)[mountain].sum()), 3),
            uplift_proxy_sum_upland=round(float((uplift * w)[upland].sum()), 3),
            uplift_proxy_sum_lowland=round(float((uplift * w)[lowland].sum()), 3),
            uplift_free_sum_mountain=round(float((uplift_f * w)[mountain].sum()), 3),
            uplift_free_sum_upland=round(float((uplift_f * w)[upland].sum()), 3),
            uplift_free_sum_lowland=round(float((uplift_f * w)[lowland].sum()), 3),
            blocked_frac_gt_0p5_of_mountain=(round(float((BREC[mountain] > 0.5).mean()), 4) if cfg["blocking"] else 0.0),
            blocked_mean_over_mountain=(round(float(BREC[mountain].mean()), 4) if cfg["blocking"] else 0.0),
        )
        return dict(TAUX=TAUX, TAUY=TAUY, U2=U2, V2=V2, UF=UF, VF=VF, PTH=PTH, PH=PH_rec, B=BREC,
                    taux=taux_int, tauy=tauy_int, u_mean=u_mean, v_mean=v_mean, diag=diag)

    def u_zonal_annual(lat_, W_, lam_c):
        return np.repeat(np.mean([zonal_wind(lat_, WIND["itcz_migration_deg"] * math.sin(l)) for l in lam_c], axis=0)[:, None], W_, 1)

    ladder = {}
    results = {}
    for name, cfg in RUNGS:
        res = run_rung(cfg)
        ladder[name] = dict(cfg=cfg, **res["diag"])
        results[name] = res
        print(f"{name}: |taux| {res['diag']['taux_phase_integrated']:.5f}  |tauy| {res['diag']['tauy_phase_integrated']:.5f} "
              f"({res['diag']['tauy_fraction_of_taux']}% ; land {res['diag']['tauy_land']:.5f} / ocean {res['diag']['tauy_ocean']:.5f})  "
              f"reversal {res['diag']['seasonal_tauy_reversal_max']:.4f}  cap-bind {res['diag']['cap_binding_frac_mean']:.4f}  "
              f"|p_th|max {res['diag']['p_thermal_abs_max_hPa']} hPa  interior swing {res['diag']['interior_45_65_seasonal_swing_hPa']} hPa  "
              f"subtrop low {res['diag']['subtropical_land_lowest_decile_hPa']} hPa  blocked>0.5 {res['diag']['blocked_frac_gt_0p5_of_mountain']}")
    sens = {}
    if not a.legacy and beta_w is not None:
        for kw in (0.0, 0.5):
            r_ = run_rung(dict(RUNGS[-1][1]), kappa_wet=kw)
            sens[f"kappa_wet_{kw}"] = dict(tauy_land=r_["diag"]["tauy_land"],
                                           subtropical_land_lowest_decile_hPa=r_["diag"]["subtropical_land_lowest_decile_hPa"],
                                           interior_45_65_seasonal_swing_hPa=r_["diag"]["interior_45_65_seasonal_swing_hPa"])

    R = results[a.record]
    # turning-angle map (annual) for the record
    if a.legacy:
        turn = np.full((H, W), CONT["ekman_turn_deg"], np.float32)
    else:
        turn = np.degrees(np.arctan2(r_surf, np.abs(f))).astype(np.float32)
    dtaux_dy = np.gradient(R["taux"], axis=0) / (-dlat_m)
    dtauy_dx = (np.roll(R["tauy"], -1, axis=1) - np.roll(R["tauy"], 1, axis=1)) / (2 * dlon_m)
    curl = dtauy_dx - dtaux_dy

    GEN.mkdir(parents=True, exist_ok=True)
    out = dict(
        lat=lat, lon=lon,
        taux=R["taux"].astype(np.float32), tauy=R["tauy"].astype(np.float32), curl=curl.astype(np.float32),
        taux_phases=R["TAUX"].astype(np.float32), tauy_phases=R["TAUY"].astype(np.float32),
        u_phases=R["U2"].astype(np.float32), v_phases=R["V2"].astype(np.float32),
        solar_longitudes_rad=lams, circulation_longitudes_rad=lam_circ, land_season_longitudes_rad=lam_land,
        lag_circ_frac=np.float64(LAG_CIRC), lag_land_frac=np.float64(LAG_LAND),
        p_subtropical_high_phases=R["PH"].astype(np.float32),
    )
    if not a.legacy:
        out.update(p_thermal_phases=R["PTH"].astype(np.float32),
                   p_anom_phases=(R["PTH"] + R["PH"]).astype(np.float32),
                   blocked_frac_annual_max=R["B"].astype(np.float32),
                   u_free_phases=R["UF"].astype(np.float32), v_free_phases=R["VF"].astype(np.float32),
                   turn_angle_deg=turn,
                   terrain_smoothed_m=es.astype(np.float32))
    np.savez_compressed(GEN / "l5_winds_v10.npz", **out)
    report = dict(
        producer="c1_l5_winds_v10.py", date=str(date.today()), tag=a.tag, legacy=bool(a.legacy),
        lake_damp=(None if a.legacy else a.lake_damp), dp_per_k=(None if a.legacy else a.dp_per_k),
        thermal_smooth_km=(None if a.legacy else a.thermal_smooth_km), thermal_frame=(None if a.legacy else a.thermal_frame),
        field_of_record=a.record, contrast_Pa=CONTRAST_PA, lag_entry=a.lag_entry,
        thermal_entry=(None if a.legacy else a.thermal_entry), land_et=(a.land_et or None),
        authority="R82-5 (2026-09-24): repair first, then carve; audit OA-01/OA-02 (G01 verified at source, "
                  "G02 confirmed), the author's interaction list; R51-2 axis and R51-3 belts carried unchanged",
        supersedes="l5_winds_20260924_v9_p3b (lake factor after smoothing: shore pressure steps; no free wind for L6); "
                   "l5_winds_20260924_v8_p3a (unsmoothed thermal anomaly: cap bound on 31% of land); "
                   "l5_winds_20260922_v7_* (G01: land thermal terms zero; G02: NH turning up-gradient)",
        lags=dict(lag_circ_Ed=LAG_CIRC * YEAR_ED, lag_land_Ed=LAG_LAND * YEAR_ED, derived_from=a2m["version"]),
        constants=dict(radius_km=M.RADIUS_KM, gravity_g=G_REL, tilt_deg=TILT, ecc=ECC, perihelion_deg=PERI_DEG,
                       n_phases=N_PHASE, phase_len_Ed=YEAR_ED / N_PHASE, rho_air=RHO_AIR, Cd=CD, **WIND),
        declared_legacy=CONT, declared_v8=dict(boundary_layer=BL, wet=WET, blocking=BLOCK, cap_new_ms=CAP_NEW,
                                                dP_per_K=DP_PER_K, r_sea=r_sea, r_land=r_land, kappa_sea=k_sea,
                                                kappa_land=k_land, r_legacy22=r22, kappa_legacy22=k22),
        sources=["Wallace & Hobbs 2006, Atmospheric Science 2nd ed., sec. 7.2 (Ekman layer angles/reduction)",
                 "Stull 1988, An Introduction to Boundary Layer Meteorology",
                 "Sheppard 1956 QJRMS (dividing streamline); Smith 1989 Adv. Geophys. 31 (flow over/around hills)",
                 "legacy l5_winds_v20: dP/dT 55 Pa/K, full-field thermal anomaly"],
        earth_anchors=dict(interior_seasonal_pressure_swing_hPa="Siberian high/summer low ~30 (45-65 N interior)",
                           subtropical_summer_heat_low_hPa="Saharan/Arabian heat low ~ -5 to -10 vs surroundings",
                           monsoon_surface_inflow_ms="5-10"),
        ladder=ladder, kappa_wet_sensitivity=sens,
        stress_field_of_record="mean over phases of rho*Cd*|U|*U, VECTOR",
        provenance={"world_stitch": sha256(STITCH / "world_stitch_v1.npz"),
                    **({"land_et": sha256(a.land_et)} if a.land_et else {})},
        caveats=[
            "V0 reproduces v7 INCLUDING its G01/G02 defects, on purpose (null regression)",
            "the thermal pressure coefficient 55 Pa/K is the legacy value (declared); the realized interior swing and "
            "heat-low depth are reported against Earth anchors, not tuned to them",
            "blocking acts on the 100-km-smoothed terrain at 64-km cells: ranges narrower than that are not blocked",
            "the perturbation cap binding fraction is reported per rung; a widely binding cap is a result to act on",
            "v10: L6 must read u_free_phases/v_free_phases for orographic uplift; u_phases/v_phases are the BLOCKED "
            "surface wind for L4 stress and surface weather",
            "v10: LAKE_DAMP 0.5 declared (Great Lakes: seasonal air range over a deep lake ~half the land's)",
            "v9: the deformation-radius smoothing scale (500 km) is DECLARED, uniform in latitude (L_R grows toward "
            "the equator; a latitude-dependent scale is a refinement, not adopted)",
            "regrids use cell centres on both grids (audit OA-11); L6 v10 and the thermal core use an edge "
            "convention for the source longitude (half a cell, 25-32 km) -- not changed here",
        ],
    )
    (GEN / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"\nwrote {GEN.name}/l5_winds_v10.npz  (record {a.record})")


if __name__ == "__main__":
    main()
