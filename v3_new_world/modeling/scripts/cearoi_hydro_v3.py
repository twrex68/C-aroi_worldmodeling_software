"""cearoi_hydro_v3.py -- v2 + the Priestley-Taylor coefficient as an ARGUMENT (alpha) of pet_pt
and bucket, for the R75-2 calibration against the Earth anchor. Default stays 1.26 (v2 numerics
reproduce exactly at the default).

cearoi_hydro_v2.py -- v1 + GLACIER STEADY STATE: stage A a1 left 142 permanent-snow cells
(0.05%, high peaks) still accumulating after the 12-yr spin-up (budget error up to 251 mm/yr).
v2: from spin-up year 3 on, a cell whose snow store GREW over a full year is an accumulation
zone and is set to the SWE cap, so its surplus leaves as glacier flow (a steady-state glacier).

cearoi_hydro_v1.py -- L8 water-balance physics (R74-2), shared by the climate-grid run and
the native-sheet run so both use ONE kernel.

WHAT IS HERE
  toa_phase_mean(lat, S0, ...)  daily-mean top-of-atmosphere insolation, W/m2, averaged over
                                each of the 16 model phases (same orbit code as air2d v4).
  pet_pt(...)                   Priestley-Taylor PET (alpha 1.26), mm/day, from the model's own
                                radiation + temperature (FAO-56 radiation terms).
  bucket(...)                   numba kernel: snow store + soil bucket + groundwater store +
                                steady-state glacier store, 16 phases/year, spun up to a
                                periodic state; returns per-phase runoff, AET, PET, SWE.
  fu_q_over_p(phi, w)           the CORRECT Fu equation Q/P = (1 + phi^w)^(1/w) - phi (F12).
  fit_fu_w(phi, qp, weights)    least-squares effective w of a model's annual output.

DECLARED ASSUMPTIONS (each is a parameter, reported by every consumer)
  * Surface shortwave Rs = tau * Ra, tau = 0.72 - 0.20 (1 - exp(-P/1000)) with P the annual
    rate (mm / 360 Ed). Earth anchor: global all-sky surface/TOA ~0.54; deserts ~0.70.
  * Relative humidity for net longwave: RH = 0.45 + 0.35 (1 - exp(-P/800)); ea = RH es(T).
  * Albedo: snow-covered (SWE > 10 mm) 0.60; bare 0.17 + 0.13 exp(-P/400) (desert 0.30 ->
    vegetated 0.17); open water 0.06.
  * Net longwave: FAO-56 eq. 39 with Rso = (0.75 + 2e-5 z) Ra.
  * Surface pressure 101.3 kPa at sea level (no Cearoi value in canon; gamma is weakly
    sensitive), barometric exponent scaled by gravity 1.198 g.
  * Snow: rain/snow ramp -1..+1 C on phase-mean T; degree-day melt 3.0 mm/C/day; no
    sublimation (AET = 0 from snow-covered ground).
  * Soil bucket W_MAX 150 mm; AET = PET * min(1, W / (0.75 W_MAX)); saturation excess splits
    50% quickflow / 50% to a groundwater store released with tau_g = 60 Ed.
  * Glacier: SWE above 3000 mm overflows to a glacier store released with tau = 1 Cearoi year
    (steady-state glacier discharge; no ice dynamics).
  * Phase length 38.75 Ed (620 / 16); every flux in mm per phase.
"""
from __future__ import annotations

import math

import numpy as np
from numba import njit

N_PHASE = 16
YEAR_ED = 620.0
PHASE_D = YEAR_ED / N_PHASE                  # 38.75 Earth days
SUB = 8                                      # sub-steps per phase in the bucket

ALPHA_PT = 1.26
LAMBDA_MJ = 2.45                             # MJ/kg
SIGMA_MJ = 4.903e-9                          # MJ K-4 m-2 day-1
W_TO_MJD = 0.0864                            # W/m2 -> MJ/m2/day
P0_KPA = 101.3
G_REL = 1.198

W_MAX = 150.0
QUICK_FRAC = 0.5
TAU_G_D = 60.0
DDF = 3.0
SWE_SNOWALB = 10.0
SWE_GLACIER = 3000.0
TAU_GL_D = YEAR_ED

PARAMS = dict(alpha_pt=ALPHA_PT, tau="0.72-0.20(1-exp(-P/1000))", rh="0.45+0.35(1-exp(-P/800))",
              albedo_snow=0.60, albedo_bare="0.17+0.13exp(-P/400)", albedo_water=0.06,
              p0_kPa=P0_KPA, g_rel=G_REL, w_max_mm=W_MAX, quick_frac=QUICK_FRAC, tau_g_Ed=TAU_G_D,
              ddf_mm_per_C_day=DDF, snow_ramp_C=(-1.0, 1.0), swe_glacier_mm=SWE_GLACIER,
              tau_glacier_Ed=TAU_GL_D, phase_Ed=PHASE_D, substeps=SUB)


# ------------------------------------------------------------ insolation ----
def toa_phase_mean(lat_deg, S0, obl=24.0, ecc=0.0167, peri=337.5, n_phase=N_PHASE, sub=16):
    """Daily-mean TOA insolation (W/m2), shape (n_phase, len(lat)), each phase averaged over
    `sub` instants. Phase k covers [k, k+1)/n_phase of the orbit from perihelion (the L6/air2d
    convention). Same Kepler/declination code as c1_l4_air2d_v4.insolation_series, but in
    absolute units: Q = S0/pi * (H sin(la) sin(d) + cos(la) cos(d) sin(H)) / r^2."""
    lat = np.radians(np.asarray(lat_deg, np.float64))
    nt = n_phase * sub
    t = (np.arange(nt) + 0.5) / nt
    Mn = 2 * np.pi * t
    E = Mn.copy()
    for _ in range(60):
        E = E - (E - ecc * np.sin(E) - Mn) / (1 - ecc * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + ecc) * np.sin(E / 2), np.sqrt(1 - ecc) * np.cos(E / 2))
    r = (1 - ecc ** 2) / (1 + ecc * np.cos(nu))
    dec = np.arcsin(math.sin(math.radians(obl)) * np.sin(nu + math.radians(peri)))
    la = lat[None, :]
    d = dec[:, None]
    H = np.arccos(np.clip(-np.tan(la) * np.tan(d), -1, 1))
    q = S0 / np.pi * (H * np.sin(la) * np.sin(d) + np.cos(la) * np.cos(d) * np.sin(H)) / (r[:, None] ** 2)
    return q.reshape(n_phase, sub, -1).mean(1)


# ------------------------------------------------------------------ PET ----
@njit(cache=True)
def _es(T):
    return 0.6108 * math.exp(17.27 * T / (T + 237.3))


@njit(cache=True)
def pet_pt(T, Ra_w, P_ann, elev, albedo_override, alpha=ALPHA_PT):
    """Priestley-Taylor PET, mm/day. T C (phase mean), Ra_w TOA W/m2, P_ann mm/360 Ed,
    elev m. albedo_override < 0 -> bare-land albedo from P; else that albedo."""
    if Ra_w <= 0.0:
        return 0.0
    Ra = Ra_w * W_TO_MJD
    tau = 0.72 - 0.20 * (1.0 - math.exp(-P_ann / 1000.0))
    Rs = tau * Ra
    Rso = (0.75 + 2e-5 * max(elev, 0.0)) * Ra
    if albedo_override >= 0.0:
        a = albedo_override
    else:
        a = 0.17 + 0.13 * math.exp(-P_ann / 400.0)
    Rns = (1.0 - a) * Rs
    es = _es(T)
    rh = 0.45 + 0.35 * (1.0 - math.exp(-P_ann / 800.0))
    ea = rh * es
    ratio = min(Rs / Rso, 1.0) if Rso > 0 else 0.5
    TK = T + 273.16
    Rnl = SIGMA_MJ * TK ** 4 * (0.34 - 0.14 * math.sqrt(ea)) * (1.35 * ratio - 0.35)
    Rn = Rns - Rnl
    if Rn <= 0.0:
        return 0.0
    p = P0_KPA * ((293.0 - 0.0065 * max(elev, 0.0)) / 293.0) ** (5.26 * G_REL)
    gam = 0.000665 * p
    delta = 4098.0 * es / (T + 237.3) ** 2
    return alpha * delta / (delta + gam) * Rn / LAMBDA_MJ


# --------------------------------------------------------------- bucket ----
@njit(cache=True)
def bucket(P_mm, T, Ra, P_ann, elev, is_water, n_years, phase_d=PHASE_D, tau_gl_d=TAU_GL_D, alpha=ALPHA_PT):
    """Per-pixel periodic water balance.

    P_mm (N,16) mm per phase; T (N,16) C; Ra (N,16) W/m2 TOA; P_ann (N,) mm/360 Ed;
    elev (N,); phase_d = phase length in Earth days (38.75 for Cearoi, 365.25/16 for the
    Earth anchor); tau_gl_d = glacier release time (one year of the planet); is_water (N,) bool (open water: evaporation at PT with albedo 0.06, frozen
    below -1 C, no bucket). Returns runoff, aet, pet (N,16) mm per phase, swe_end (N,16) mm,
    and glacier (N,) = final glacier-store release per year (mm) for diagnostics."""
    N = P_mm.shape[0]
    run = np.zeros((N, N_PHASE), np.float32)
    aet = np.zeros((N, N_PHASE), np.float32)
    pet = np.zeros((N, N_PHASE), np.float32)
    swe_o = np.zeros((N, N_PHASE), np.float32)
    glac = np.zeros(N, np.float32)
    dts = phase_d / SUB
    kg = 1.0 - math.exp(-dts / TAU_G_D)
    kgl = 1.0 - math.exp(-dts / tau_gl_d)
    for i in range(N):
        W = 0.5 * W_MAX
        G = 0.0
        S = 0.0
        GL = 0.0
        for yr in range(n_years):
            last = yr == n_years - 1
            gl_year = 0.0
            S_start = S
            for k in range(N_PHASE):
                Tk = T[i, k]
                Pk = P_mm[i, k] / SUB
                r_acc = 0.0
                e_acc = 0.0
                pe_acc = 0.0
                for s in range(SUB):
                    if is_water[i]:
                        if Tk > -1.0:
                            pe = pet_pt(Tk, Ra[i, k], P_ann[i], elev[i], 0.06, alpha) * dts
                        else:
                            pe = 0.0
                        pe_acc += pe
                        e_acc += pe                     # open water evaporates at potential
                        r_acc += Pk - pe                # net (may be negative: lake loss)
                        continue
                    fs = min(max((1.0 - Tk) / 2.0, 0.0), 1.0)
                    snow = Pk * fs
                    rain = Pk - snow
                    S += snow
                    melt = min(S, DDF * max(Tk, 0.0) * dts)
                    S -= melt
                    if S > SWE_GLACIER:
                        GL += S - SWE_GLACIER
                        S = SWE_GLACIER
                    alb = 0.60 if S > SWE_SNOWALB else -1.0
                    pe = pet_pt(Tk, Ra[i, k], P_ann[i], elev[i], alb, alpha) * dts
                    pe_acc += pe
                    W += rain + melt
                    if S > SWE_SNOWALB:
                        ea = 0.0                         # snow-covered: no AET (declared)
                    else:
                        ea = pe * min(1.0, W / (0.75 * W_MAX))
                        ea = min(ea, W)
                    W -= ea
                    e_acc += ea
                    q = 0.0
                    if W > W_MAX:
                        ex = W - W_MAX
                        W = W_MAX
                        q += QUICK_FRAC * ex
                        G += (1.0 - QUICK_FRAC) * ex
                    b = G * kg
                    G -= b
                    gr = GL * kgl
                    GL -= gr
                    gl_year += gr
                    r_acc += q + b + gr
                if last:
                    run[i, k] = r_acc
                    aet[i, k] = e_acc
                    pet[i, k] = pe_acc
                    swe_o[i, k] = S
            if yr >= 2 and yr < n_years - 2 and S > S_start + 1.0 and S < SWE_GLACIER:
                S = SWE_GLACIER                         # v2: accumulation zone -> steady glacier
            if last:
                glac[i] = gl_year
    return run, aet, pet, swe_o, glac


# ------------------------------------------------------------------- Fu ----
def fu_q_over_p(phi, w):
    phi = np.asarray(phi, np.float64)
    return (1.0 + phi ** w) ** (1.0 / w) - phi


def fit_fu_w(phi, qp, weights=None):
    """Effective Fu w minimising weighted squared error of Q/P over w in [1.1, 8]."""
    phi = np.asarray(phi, np.float64); qp = np.asarray(qp, np.float64)
    wts = np.ones_like(phi) if weights is None else np.asarray(weights, np.float64)
    ok = np.isfinite(phi) & np.isfinite(qp) & (phi > 0)
    ws = np.linspace(1.1, 8.0, 691)
    err = [np.sum(wts[ok] * (fu_q_over_p(phi[ok], w) - qp[ok]) ** 2) for w in ws]
    return float(ws[int(np.argmin(err))])
