"""Step 2: L5 winds v0.1 — corrected for L4 forcing.

Fixes vs v0:
1. Air density = 1.42 kg/m³ (Cëaroi, per canon), not Earth's 1.225.
2. Belt centers are stationary — only the near-equatorial Hadley/trade zone
   migrates with the ITCZ. Mid-latitude westerlies and polar easterlies stay
   fixed at their climatological positions so the annual-mean profile doesn't
   collapse when the ITCZ swings 17° north/south.
3. Peak amplitudes tuned to hit canon annual-mean stress targets:
   trades -60..-110 mPa, westerlies +100..+200 mPa.
"""
import numpy as np, os, time
_home = os.path.expanduser("~")
PIPE = f"{_home}/mnt/Cëaroi Worldbuilding/reference/data-archive/v12/pipeline"

t0 = time.time()
N_ROWS, N_COLS = 2625, 5250
R_M = 6530.0 * 1.60934 * 1000
OMEGA = 2 * np.pi / (28*3600)
RHO_AIR = 1.42                    # kg/m³ — Cëaroi canon, was Earth 1.225 in v0
LAT_V = np.linspace(90 - 90/N_ROWS, -90 + 90/N_ROWS, N_ROWS)
LON_V = np.linspace(360/N_COLS/2, 360 - 360/N_COLS/2, N_COLS)
phi = np.deg2rad(LAT_V)

HADLEY_TERM = 21.3                # Hadley terminus latitude (Ω-derived, per skill)
ITCZ_AMP = 17.0                   # ITCZ excursion amplitude
FERREL_HIGH = 60.0                # polar-front latitude — STATIONARY
TRADE_PEAK = -10.0                # m/s — peak trade easterly
WESTERLY_PEAK = 12.0              # m/s — peak Ferrel westerly (canon target)
POLAR_PEAK = -5.0                 # m/s — polar easterly peak

def wind_profile(lat, itcz):
    """Stationary belts with only Hadley/trade zone tracking ITCZ."""
    u = np.zeros_like(lat, dtype=np.float32)
    # NH mid-lat westerly belt (STATIONARY, centred ~47°, spans HADLEY_TERM..FERREL_HIGH)
    NH_west = (lat > HADLEY_TERM) & (lat < FERREL_HIGH)
    u[NH_west] = WESTERLY_PEAK * np.sin(np.pi * (lat[NH_west] - HADLEY_TERM)/(FERREL_HIGH - HADLEY_TERM))
    # SH mid-lat westerly belt (stationary, mirror)
    SH_west = (lat < -HADLEY_TERM) & (lat > -FERREL_HIGH)
    u[SH_west] = WESTERLY_PEAK * np.sin(np.pi * (-lat[SH_west] - HADLEY_TERM)/(FERREL_HIGH - HADLEY_TERM))
    # NH polar easterlies (stationary)
    NH_polar = lat >= FERREL_HIGH
    u[NH_polar] = POLAR_PEAK * np.sin(np.pi * (lat[NH_polar] - FERREL_HIGH)/(90 - FERREL_HIGH))
    # SH polar easterlies
    SH_polar = lat <= -FERREL_HIGH
    u[SH_polar] = POLAR_PEAK * np.sin(np.pi * (-lat[SH_polar] - FERREL_HIGH)/(90 - FERREL_HIGH))
    # Trade belt — only this zone migrates with ITCZ
    # NH trades from itcz to HADLEY_TERM (or shifted by itcz)
    NH_trade_lo = itcz
    NH_trade_hi = HADLEY_TERM      # stationary outer edge
    NH_trade = (lat > NH_trade_lo) & (lat <= NH_trade_hi)
    if NH_trade.any() and NH_trade_hi > NH_trade_lo:
        u[NH_trade] = TRADE_PEAK * np.sin(np.pi * (lat[NH_trade] - NH_trade_lo)/(NH_trade_hi - NH_trade_lo))
    # SH trades from -HADLEY_TERM to itcz
    SH_trade_hi = itcz
    SH_trade_lo = -HADLEY_TERM
    SH_trade = (lat < SH_trade_hi) & (lat >= SH_trade_lo)
    if SH_trade.any() and SH_trade_hi > SH_trade_lo:
        u[SH_trade] = TRADE_PEAK * np.sin(np.pi * (SH_trade_hi - lat[SH_trade])/(SH_trade_hi - SH_trade_lo))
    return u

# Build monthly zonal wind
ITCZ_month = ITCZ_AMP * np.sin(2*np.pi * (np.arange(12) - 3) / 12)
print(f"ITCZ monthly (°): {ITCZ_month.round(1)}")
u_zonal_mo = np.zeros((12, N_ROWS), dtype=np.float32)
for mo in range(12):
    u_zonal_mo[mo] = wind_profile(LAT_V.astype(np.float32), ITCZ_month[mo])

u_zonal_ann = u_zonal_mo.mean(axis=0)
print(f"Annual-mean zonal wind: at 45°N {u_zonal_ann[np.argmin(np.abs(LAT_V-45))]:.2f}, at 15°N {u_zonal_ann[np.argmin(np.abs(LAT_V-15))]:.2f}, at 45°S {u_zonal_ann[np.argmin(np.abs(LAT_V+45))]:.2f} m/s")

# Broadcast to 2D
u_full_ann = np.broadcast_to(u_zonal_ann[:, None], (N_ROWS, N_COLS)).astype(np.float32).copy()
v_full_ann = np.zeros_like(u_full_ann)

# Wind stress τ = ρ_a * Cd * |U| * U
Cd = 1.3e-3
Umag = np.abs(u_full_ann)
tau_u_ann = (RHO_AIR * Cd * Umag * u_full_ann).astype(np.float32)
tau_v_ann = np.zeros_like(tau_u_ann)
print(f"τ_u range: [{tau_u_ann.min()*1000:.1f}, {tau_u_ann.max()*1000:.1f}] mPa (canon trades -60..-110, westerlies +100..+200)")

# Curl(τ) on sphere: 1/(a cosφ) [∂τ_v/∂λ - ∂(τ_u cosφ)/∂φ]
DLAT_RAD = np.deg2rad(180.0/N_ROWS)
DLON_RAD = np.deg2rad(360.0/N_COLS)
cosphi_2D = np.broadcast_to(np.cos(phi)[:, None], (N_ROWS, N_COLS))
d_tauV_dx = (np.roll(tau_v_ann, -1, axis=1) - np.roll(tau_v_ann, 1, axis=1)) / (2*DLON_RAD)
tuc = tau_u_ann * cosphi_2D
d_tucdφ = np.zeros_like(tuc)
d_tucdφ[1:-1] = (tuc[2:] - tuc[:-2]) / (2*DLAT_RAD)
curl_tau_ann = (1/(R_M * cosphi_2D)) * (d_tauV_dx/DLON_RAD - d_tucdφ)
curl_tau_ann = curl_tau_ann.astype(np.float32)
print(f"curl(τ) range: [{np.nanmin(curl_tau_ann):.3e}, {np.nanmax(curl_tau_ann):.3e}] N/m³")
print(f"  at 30°N: {np.nanmean(curl_tau_ann[np.argmin(np.abs(LAT_V-30))]):.3e} (was 7.4e-9 in v0, canon target ~1e-7)")

# Save — replace v0 (per data preservation rule, back it up first)
backup = f"{PIPE}/step2_l5_winds_v0_prev.npz"
if not os.path.exists(backup):
    import shutil; shutil.copy(f"{PIPE}/step2_l5_winds_v0.npz", backup)
    print(f"backed up v0 → step2_l5_winds_v0_prev.npz")
np.savez_compressed(f"{PIPE}/step2_l5_winds_v0.npz",
    u_zonal_mo=u_zonal_mo, u_zonal_ann=u_zonal_ann,
    v_zonal_ann=np.zeros_like(u_zonal_ann),
    tau_u_ann=tau_u_ann, tau_v_ann=tau_v_ann,
    curl_zonal_ann=curl_tau_ann.mean(axis=1),
    curl_tau_ann=curl_tau_ann,
    itcz_month=ITCZ_month.astype(np.float32),
    lat=LAT_V, lon=LON_V,
    _meta=np.array([f"L5 v0.1: stationary Ferrel/Polar belts, ITCZ only shifts trade zone; ρ_air=1.42; peaks -10/+12/-5 m/s; RHO_AIR fixed from Earth 1.225"]))
print(f"saved (v0.1) in {time.time()-t0:.1f}s")
