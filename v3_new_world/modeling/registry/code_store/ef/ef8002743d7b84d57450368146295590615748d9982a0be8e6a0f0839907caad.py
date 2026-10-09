"""Cëaroi planetary constants and shared utilities. Consumed by all pipeline steps."""
import numpy as np

# ==== Planetary constants (from canon) ====
R_MI = 6530.0              # radius, miles
R_KM = R_MI * 1.60934      # km
R_M  = R_KM * 1000         # meters
G    = 1.215 * 9.81        # gravity, m/s²
DAY_SEC = 28 * 3600        # day length in seconds (28-hour day)
OMEGA = 2 * np.pi / DAY_SEC  # rotation rate rad/s ≈ 6.23e-5
OMEGA_EARTH = 7.29e-5
OMEGA_RATIO = OMEGA / OMEGA_EARTH  # ~0.855
BETA_EARTH_EQ = 2.29e-11    # m^-1 s^-1 at equator
# β = 2Ω cosφ / a → equatorial β scale
BETA_SCALE = 2 * OMEGA / R_M  # rad m^-1 s^-1 factor; at cosφ=1
# Cëaroi's equatorial β
BETA_CE_EQ = BETA_SCALE  # = 2Ω/a
print(f"Cëaroi: R={R_KM:.0f} km  Ω={OMEGA:.3e} rad/s ({OMEGA_RATIO:.3f}× Earth)")
print(f"   β_eq={BETA_CE_EQ:.3e} (Earth: {BETA_EARTH_EQ:.3e}, ratio {BETA_CE_EQ/BETA_EARTH_EQ:.3f})")

# ==== Grid ====
N_ROWS = 2625
N_COLS = 5250
LAT_V = np.linspace(90 - 90/N_ROWS, -90 + 90/N_ROWS, N_ROWS)  # cell centers
LON_V = np.linspace(360/N_COLS/2, 360 - 360/N_COLS/2, N_COLS)
DLAT_RAD = np.deg2rad(180.0 / N_ROWS)
DLON_RAD = np.deg2rad(360.0 / N_COLS)

# cell edge lengths in meters
def dy_m(lat_deg): return R_M * DLAT_RAD
def dx_m(lat_deg): return R_M * DLON_RAD * np.cos(np.deg2rad(lat_deg))

# ==== Data paths ====
import os
DATA = os.path.expanduser("~/mnt/Cëaroi Worldbuilding/reference/data-archive/v12")
PIPE = os.path.join(DATA, "pipeline")

# ==== Insolation & greenhouse (from canon) ====
S0 = 1361.2 * 1.02          # slight brightening applied earlier per canon → very close to Earth's
ALBEDO = 0.30
A_OLR = 232.44             # W/m²K OLR intercept (from canon)
B_OLR = 2.09               # W/m²K OLR slope

# ==== Loader helpers ====
def load_geom():
    land = np.load(f"{DATA}/g9_land_v3fix9.npy")
    elev = np.load(f"{DATA}/g9_elev_v3fix9.npy")
    masks = np.load(f"{DATA}/g9_masks_v3fix9.npz")
    return land, elev, masks
