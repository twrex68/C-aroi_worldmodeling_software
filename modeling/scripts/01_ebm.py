"""Step 1: EBM annual-mean temperature by latitude, expanded to full grid with
elevation lapse and continentality-based seasonal cycle. Persists Tann_v0, Tmon_v0."""
import numpy as np, sys, time
sys.path.insert(0, _os.path.expanduser("~/mnt/Cëaroi Worldbuilding/reference/data-archive/v12/pipeline") if False else "")
import os as _os; exec(open(_os.path.expanduser("~/mnt/Cëaroi Worldbuilding/reference/data-archive/v12/pipeline/00_constants.py")).read())
from scipy import ndimage
t0 = time.time()

land, elev, masks = load_geom()
phi = np.deg2rad(LAT_V)

# ---- 1D annual EBM: solve  S(1-α)/4 * s(φ) = A + B·T - D·L(T) ----
# For calibration match to canon 14.2°C global mean with A=232.44:
# Use analytic annual insolation shape s(φ) ≈ 1 - 0.482*P2(sin φ) where P2 is Legendre 2nd
# so mean-annual-insolation at latitude φ:
S_TOA = S0 * (1 - ALBEDO) / 4  # absorbed flux, W/m² globally averaged
# Latitudinal weight
s_shape = 1 - 0.482 * (3*np.sin(phi)**2 - 1) / 2  # normalized (mean=1)
S_lat = S_TOA * s_shape

# Simple diffusion-free approximation first: T = (S - A) / B
T_no_diff = (S_lat - A_OLR) / B_OLR
print(f"no-diffusion profile: eq {T_no_diff[N_ROWS//2]:.1f}°C, pole {T_no_diff[0]:.1f}°C, global-mean (cosφ-weighted) {(T_no_diff * np.cos(phi)).sum() / np.cos(phi).sum():.2f}°C")

# Apply diffusion by solving tridiagonal EBM: 
# A + B·T - D·d/dx[(1-x²)dT/dx] = S(x)(1-α)
# where x = sin(φ). Simple SOR/direct solve.
D = 0.63  # W/m²/K, Earth-calibrated
x_lat = np.sin(phi)  # 2625 vals from ~1 to ~-1
# solve on x-grid. Discrete: dx not uniform in x (uniform in φ)
# use φ grid; second derivative operator with (1-x²) factor:
# L[T] = d/dx[(1-x²) dT/dx] = d/dφ[cosφ dT/dφ] / cosφ (approximation on φ grid: 1/cosφ * d/dφ(cosφ dT/dφ))
# equivalently: T''_φ - tan(φ) T'_φ  (Legendre operator in φ)
# In matrix form for solving A T = b where b = (S(1-α) - A)/B and A = I - (D/B) * L
# I'll use scipy sparse.
from scipy.sparse import diags, eye
from scipy.sparse.linalg import spsolve
n = N_ROWS
h = DLAT_RAD  # φ step
# Central diffs T''_i ≈ (T_{i-1} - 2T_i + T_{i+1})/h²
# T'_i ≈ (T_{i+1} - T_{i-1})/(2h)
# LapT_i = T''_i - tan(φ_i) T'_i
# Build sparse operator
# Handle poles: cosφ→0. Use Neumann BC (dT/dφ=0) at poles
row_diag = np.full(n, -2/h**2)
row_off = np.full(n-1, 1/h**2)
tanphi = np.tan(phi)
# advection-like term: -tan(φ) * (T_{i+1} - T_{i-1})/(2h)
adv_upper = -tanphi[:-1]/(2*h)  # coefficient on T_{i+1} for row i
adv_lower =  tanphi[1:]/(2*h)   # coefficient on T_{i-1} for row i (careful indexing)

# Assemble
main = row_diag.copy()
upper = row_off + adv_upper
lower = row_off + adv_lower
# Neumann BC at boundaries (rows 0 and n-1): forward/backward difference
main[0] = -1/h**2; upper[0] = 1/h**2
main[-1] = -1/h**2; lower[-1] = 1/h**2

L_op = diags([lower, main, upper], [-1, 0, 1], shape=(n, n), format='csr')
# Solve (B*I - D*L) T = (S(1-α) - A)
M = B_OLR * eye(n) - D * L_op
rhs = S_lat - A_OLR
T_zonal = spsolve(M.tocsr(), rhs)
glm = (T_zonal * np.cos(phi)).sum() / np.cos(phi).sum()
print(f"EBM annual zonal solve: eq {T_zonal[N_ROWS//2]:.1f}°C, pole {T_zonal[0]:.1f}°C, N-45 {T_zonal[np.argmin(np.abs(LAT_V-45))]:.1f}°C, global-mean {glm:.2f}°C")

# Nudge to hit canon 14.20°C exactly
T_zonal += 14.20 - glm
print(f"after nudge to 14.20: eq {T_zonal[N_ROWS//2]:.1f}°C, pole {T_zonal[0]:.1f}°C")

# ---- Expand to 2D + elevation lapse ----
T_ann_2D = np.broadcast_to(T_zonal[:, None], (N_ROWS, N_COLS)).astype(np.float32).copy()
elev_km = np.clip(elev, 0, 30000) * 0.0003048
T_ann_2D -= (6.5 * elev_km).astype(np.float32)

# ---- Continentality (distance from coast, km) ----
coast = land.astype(bool) & ~ndimage.binary_erosion(land.astype(bool))
ocean = (land == 0)
d_to_coast_cells = ndimage.distance_transform_edt(~coast)
cell_km_eq = 2*np.pi*R_KM / N_COLS
d_to_coast_km = (d_to_coast_cells * cell_km_eq).astype(np.float32)
cont_factor = (1 - np.exp(-d_to_coast_km/800.0)).astype(np.float32)
cont_factor[ocean] = 0.0
print(f"cont_factor land mean: {cont_factor[~ocean].mean():.3f}")

# ---- Seasonal cycle ----
lat_amp_1D = 6.0 + 24.0 * np.abs(np.sin(phi))**1.3  # 6°C tropics, ~30°C polar
lat_amp_2D = np.broadcast_to(lat_amp_1D[:, None], (N_ROWS, N_COLS))
amp = 5.0 + (lat_amp_2D - 5.0) * cont_factor  # land amp
ocean_amp_1D = 5.0 + 3.0 * np.abs(np.sin(phi))
ocean_amp_2D = np.broadcast_to(ocean_amp_1D[:, None], (N_ROWS, N_COLS))
amp = np.where(ocean, ocean_amp_2D, amp).astype(np.float32)

hemi_sign_1D = np.where(phi >= 0, 1.0, -1.0)  # phase: NH peaks Jul, SH peaks Jan
Tmon = np.zeros((12, N_ROWS, N_COLS), dtype=np.float32)
for mo in range(12):
    seas = -np.cos(2*np.pi * mo / 12)   # NH shape (peak at mo=6)
    seas_2D = (seas * hemi_sign_1D[:, None]).astype(np.float32)
    Tmon[mo] = T_ann_2D + amp * seas_2D

print(f"Tmon Jan land mean: {Tmon[0][~ocean].mean():.2f}°C, Jul land mean: {Tmon[6][~ocean].mean():.2f}°C")
print(f"Tmon Jan ocean mean: {Tmon[0][ocean].mean():.2f}°C, Jul ocean mean: {Tmon[6][ocean].mean():.2f}°C")

# ---- Persist ----
np.savez_compressed(f"{PIPE}/step1_ebm_v0.npz",
    T_zonal=T_zonal.astype(np.float32),
    Tann=T_ann_2D,
    Tmon=Tmon,
    cont_factor=cont_factor,
    amp=amp,
    d_to_coast_km=d_to_coast_km,
    lat=LAT_V, lon=LON_V,
    _meta=np.array(["EBM v0 baseline; D=0.63 A=232.44 target 14.2C; no ocean feedback"]))
import os
print(f"saved step1_ebm_v0.npz: {os.path.getsize(PIPE+'/step1_ebm_v0.npz')/1e6:.1f} MB in {time.time()-t0:.1f}s")
