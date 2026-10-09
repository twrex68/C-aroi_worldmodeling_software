"""Step 2: L5 winds v0. Given EBM temperature, derive:
- Zonal-mean wind belts (Hadley/Ferrel/Polar cells)
- Seasonal ITCZ position from thermal gradient
- Full-grid zonal (u) and meridional (v) wind fields, per month
- Surface wind stress (τ) for L4 forcing.

Cëaroi: Ω=0.855× Earth → annual-mean Hadley terminus 21.3° (per skill),
seasonal envelope ±17° → summer edge ~39° over land. Trade winds (easterly)
equatorward of ~20°, westerlies poleward. All zonal-mean at v0; land/ocean
asymmetry comes in through the SST feedback on next iterations.
"""
import numpy as np, os, time
_home = os.path.expanduser("~")
PIPE = f"{_home}/mnt/Cëaroi Worldbuilding/reference/data-archive/v12/pipeline"
DATA = f"{_home}/mnt/Cëaroi Worldbuilding/reference/data-archive/v12"

t0 = time.time()
N_ROWS, N_COLS = 2625, 5250
R_M = 6530.0 * 1.60934 * 1000
OMEGA = 2 * np.pi / (28*3600)
RHO_AIR = 1.225  # kg/m³
LAT_V = np.linspace(90 - 90/N_ROWS, -90 + 90/N_ROWS, N_ROWS)
LON_V = np.linspace(360/N_COLS/2, 360 - 360/N_COLS/2, N_COLS)
phi = np.deg2rad(LAT_V)

# Load EBM T for gradient
ebm = np.load(f"{PIPE}/step1_ebm_v0.npz")
Tmon = ebm["Tmon"]  # (12, 2625, 5250)

# ---- Belt latitudes (per canon skill worked example) ----
HADLEY_TERM_ANNUAL = 21.3  # deg
ITCZ_AMP = 17.0            # deg peak-to-peak / 2
FERREL_HIGH = 60.0         # rough Ferrel/Polar boundary
# Monthly ITCZ: SH summer (Jan) south of eq, NH summer (Jul) north
ITCZ_month = ITCZ_AMP * np.sin(2*np.pi * (np.arange(12) - 3) / 12)  # peak Jul at ~+17, Jan at ~-17

print(f"Hadley terminus annual {HADLEY_TERM_ANNUAL}°; ITCZ monthly: {ITCZ_month.round(1)}")

# ---- Build zonal-mean wind u(φ, month) ----
# Simple parametric belt model:
# - Trade easterlies (u<0) between ITCZ and Hadley terminus
# - Westerlies (u>0) in mid-latitudes
# - Polar easterlies (u<0) poleward of ~60°
# Peak trades ~-8 m/s, peak westerlies ~+12 m/s (both modest compared to Earth
# due to slow spin reducing Coriolis)
u_zonal_mo = np.zeros((12, N_ROWS), dtype=np.float32)
for mo in range(12):
    itcz = ITCZ_month[mo]
    lat = LAT_V
    u = np.zeros_like(lat)
    # Northern hemisphere
    NH = lat > itcz
    SH = lat <= itcz
    # NH: trade easterly from itcz to (itcz + hadley_extent_NH)
    hadley_ext_NH = 21.3 + (itcz - 0)  # widens on winter side
    hadley_edge_N = itcz + hadley_ext_NH
    for i, la in enumerate(lat):
        if la >= itcz and la < hadley_edge_N:
            # trades: increasing easterly toward hadley edge
            u[i] = -8 * np.sin(np.pi * (la - itcz)/hadley_ext_NH)
        elif la >= hadley_edge_N and la < FERREL_HIGH:
            # westerlies: peak at ~mid latitude
            span = FERREL_HIGH - hadley_edge_N
            u[i] = 12 * np.sin(np.pi * (la - hadley_edge_N)/span)
        elif la >= FERREL_HIGH:
            # polar easterlies
            span = 90 - FERREL_HIGH
            u[i] = -5 * np.sin(np.pi * (la - FERREL_HIGH)/span)
        elif la <= itcz:
            # SH trades
            hadley_ext_SH = 21.3 - (itcz - 0)
            hadley_edge_S = itcz - hadley_ext_SH
            if la > hadley_edge_S:
                u[i] = -8 * np.sin(np.pi * (itcz - la)/hadley_ext_SH)
            elif la > -FERREL_HIGH:
                span = -hadley_edge_S + FERREL_HIGH
                u[i] = 12 * np.sin(np.pi * (hadley_edge_S - la)/span)
            else:
                span = 90 - FERREL_HIGH
                u[i] = -5 * np.sin(np.pi * (-la - FERREL_HIGH)/span)
    u_zonal_mo[mo] = u

# ---- Broadcast to 2D per month; add small orographic modulation later ----
u_full = np.broadcast_to(u_zonal_mo[:, :, None], (12, N_ROWS, N_COLS)).astype(np.float32).copy()

# ---- Meridional v: simplified — small equatorward across Hadley return, poleward in cell tops ----
# Set v = 0 for v0; iterations will refine via SST feedback
v_full = np.zeros_like(u_full, dtype=np.float32)

# ---- Wind stress τ = ρ_a * Cd * |U| * U ----
Cd = 1.3e-3
Umag = np.sqrt(u_full**2 + v_full**2)
tau_u = (RHO_AIR * Cd * Umag * u_full).astype(np.float32)
tau_v = (RHO_AIR * Cd * Umag * v_full).astype(np.float32)

# ---- Wind stress curl (needed by L4) ----
# curl(τ) = ∂τ_v/∂x - ∂τ_u/∂y on sphere: 1/(a cosφ) [∂τ_v/∂λ - ∂(τ_u cosφ)/∂φ]
DLAT_RAD = np.deg2rad(180.0/N_ROWS)
DLON_RAD = np.deg2rad(360.0/N_COLS)
cosphi_2D = np.broadcast_to(np.cos(phi)[:, None], (N_ROWS, N_COLS))
# compute for annual mean
tau_u_ann = tau_u.mean(axis=0)
tau_v_ann = tau_v.mean(axis=0)
# ∂τ_v/∂x on lat/lon grid: circular in longitude
d_tauV_dx = (np.roll(tau_v_ann, -1, axis=1) - np.roll(tau_v_ann, 1, axis=1)) / (2*DLON_RAD)
# ∂(τ_u cosφ)/∂φ
tuc = tau_u_ann * cosphi_2D
d_tucdφ = np.zeros_like(tuc)
d_tucdφ[1:-1] = (tuc[2:] - tuc[:-2]) / (2*DLAT_RAD)
curl_tau_ann = (1/(R_M * cosphi_2D)) * (d_tauV_dx/DLON_RAD - d_tucdφ)  # rough; units W/m³
curl_tau_ann = curl_tau_ann.astype(np.float32)

print(f"u mean over land: no land info here; u_zonal Jan trade peak: {u_zonal_mo[0].min():.1f} m/s, westerly peak: {u_zonal_mo[0].max():.1f} m/s")
print(f"τ_u annual mean range: {tau_u_ann.min():.4f} .. {tau_u_ann.max():.4f} N/m²")
print(f"curl(τ) annual range: {np.nanmin(curl_tau_ann):.3e} .. {np.nanmax(curl_tau_ann):.3e}")

# ---- Persist ----
np.savez_compressed(f"{PIPE}/step2_l5_winds_v0.npz",
    u=u_full, v=v_full,
    u_zonal_mo=u_zonal_mo,
    tau_u=tau_u, tau_v=tau_v,
    tau_u_ann=tau_u_ann, tau_v_ann=tau_v_ann,
    curl_tau_ann=curl_tau_ann,
    itcz_month=ITCZ_month.astype(np.float32),
    lat=LAT_V, lon=LON_V,
    _meta=np.array(["L5 winds v0: zonal-mean parametric belts; Hadley 21.3° annual, ITCZ ±17°; no L4 feedback yet"]))
print(f"saved step2_l5_winds_v0.npz: {os.path.getsize(PIPE+'/step2_l5_winds_v0.npz')/1e6:.1f} MB in {time.time()-t0:.1f}s")
