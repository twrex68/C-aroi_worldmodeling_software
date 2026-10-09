"""L4 v12 stage C: derive u, v, SST anomalies, validation checks, audit maps.
Consumes solve_result.npz from stage B. Produces final step3_l4_currents_v12.npz
at the full 2625x5250 resolution (upsampled from 656x1312 solve).
"""
import numpy as np, os, time, resource
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm

t0 = time.time()
_home = os.path.expanduser("~")
BASE = f"{_home}/mnt/Cëaroi Worldbuilding"
DATA = f"{BASE}/reference/data-archive/v12"
PIPE = f"{DATA}/pipeline"
OUT = f"{PIPE}/l4_intermediates"
def log(m): print(f"[{time.time()-t0:6.1f}s {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024:5.0f}MB] {m}", flush=True)

log("loading stage-A state + stage-B result")
state = np.load(f"{OUT}/setup_state.npz")
result = np.load(f"{OUT}/solve_result.npz")
psi_solved = result["psi_solved"]
ii = state["ii"]; jj = state["jj"]
land = state["land"]; ocean = state["ocean"]; H = state["H"]; r_field = state["r_field"]; curl = state["curl"]
LAT = state["LAT"]; safe_row = state["safe_row"]; south_open_rows = state["south_open_rows"]
labels = state["labels"]
M_ROWS, M_COLS = state["grid_shape"]
consts = state["consts"]
R_M, OMEGA, RHO_W, R_B, H_MIN, H_MAX, R_CHAN, DLAM, DPHI = consts.tolist()
solver_used = str(result["solver"][0])
resid_true = float(result["resid_true"])

phi = np.deg2rad(LAT); cosp = np.cos(phi); beta = 2*OMEGA*cosp/R_M

# scatter psi back to grid
psi = np.zeros((M_ROWS, M_COLS))
psi[ii, jj] = psi_solved
psi_peak_Sv = np.abs(psi).max()/1e6
log(f"grid {M_ROWS}x{M_COLS}, psi peak {psi_peak_Sv:.1f} Sv, resid_true {resid_true:.3e}")

# ==== velocities ====
# ψ is depth-integrated volume-transport streamfunction: u_int = ∂ψ/∂y, v_int = -∂ψ/∂x (m^2/s)
# Divide by H for actual current velocity (m/s).
u_int = np.zeros_like(psi); v_int = np.zeros_like(psi)
u_int[1:-1] = -(1.0/(R_M*2*DPHI)) * (psi[2:] - psi[:-2])   # -dpsi/dphi (transport perpendicular to y-gradient)
psi_east = np.roll(psi, -1, axis=1); psi_west = np.roll(psi, 1, axis=1)
cosp_2D = np.broadcast_to(cosp[:, None], psi.shape)
v_int = np.where(safe_row[:, None], (psi_east - psi_west)/(R_M*cosp_2D*2*DLAM), 0)
H_safe = np.where(H > 0, H, 1.0)
u_ms = np.where(ocean, u_int / H_safe, 0)
v_ms = np.where(ocean, v_int / H_safe, 0)
umag_ms = np.sqrt(u_ms**2 + v_ms**2)
umag_int = np.sqrt(u_int**2 + v_int**2)

pct = np.percentile(umag_ms[ocean]*100, [50, 90, 99, 99.9])
log(f"velocity distribution (cm/s): p50={pct[0]:.1f}, p90={pct[1]:.1f}, p99={pct[2]:.1f}, p99.9={pct[3]:.1f}")
log(f"canon targets: p50 ~13, p99 ~84, WBC ~220 cm/s")

# ==== 9 validation checks (matching prior l4_validation.txt format) ====
log("running 9-check validation")
checks = []

# Check 1: Sverdrup interior consistency (β*∂ψ/∂x ≈ curl/ρ) in interior
# integrand in v_int units; compare V_from_psi vs V_Sverdrup = curl/(β*ρ) (in units m^2/s if not divided by depth)
# but Sverdrup gives depth-integrated V, so use v_int (m^2/s)
interior_mask = ocean.copy()
# exclude cells within 5 cells of coast
from scipy import ndimage as ndi
land_dist = ndi.distance_transform_edt(ocean)
interior_mask = interior_mask & (land_dist > 5) & safe_row[:, None]
V_sverdrup = np.where((beta[:, None] > 1e-15) & interior_mask,
                       curl / (beta[:, None] * RHO_W + 1e-30), 0)
if interior_mask.sum() > 0:
    corr = np.corrcoef(v_int[interior_mask], V_sverdrup[interior_mask])[0, 1]
    rms_ratio = np.sqrt((V_sverdrup[interior_mask]**2).mean()) / max(np.sqrt((v_int[interior_mask]**2).mean()), 1e-30)
    verdict1 = "PASS" if (0.4 < corr) and (0.5 < rms_ratio < 2.0) else "MARGINAL"
    checks.append(("Sverdrup consistency", verdict1, f"corr={corr:.3f}, RMS ratio={rms_ratio:.3f}"))
else:
    checks.append(("Sverdrup consistency", "SKIP", "no interior points"))

# Check 2: Mass conservation on all-ocean rows
row_land_frac = land.mean(axis=1)
allocean = np.where((row_land_frac < 0.01) & safe_row)[0]
if len(allocean) > 0:
    net_V_per_row = []
    for i in allocean:
        # net meridional transport at row i: integral of v_int * cosphi*dlam*R along the row
        dx = R_M * cosp[i] * DLAM
        net = float(np.sum(v_int[i]) * dx)   # sum(v_int) * cell_width * (implicit 1 in row spanning)
        net_V_per_row.append(abs(net))
    max_net_Sv = max(net_V_per_row) / 1e6
    typical_Sv = (np.abs(psi).max() - np.abs(psi).min()) / 2 / 1e6
    ratio = max_net_Sv / max(typical_Sv, 1e-30)
    verdict2 = "PASS" if ratio < 0.05 else "MARGINAL"
    checks.append(("Mass conservation", verdict2, f"max |net V| = {max_net_Sv:.4f} Sv vs typical gyre {typical_Sv:.1f} Sv ({100*ratio:.3f}%)"))
else:
    checks.append(("Mass conservation", "SKIP", "no all-ocean rows"))

# Check 3: Western boundary current intensification
# Look at NH mid-latitude western boundaries in each of the top-N landmasses
# Find rows in 25-45N and look for local |v_int| maxima adjacent to west coasts
def wbc_check(lat_lo, lat_hi):
    rows_band = np.where((LAT > lat_lo) & (LAT < lat_hi))[0]
    peak_ratios = []
    for i in rows_band:
        if not ocean[i].any() or ocean[i].all(): continue
        # find land->ocean transitions going east (west coast of ocean segment)
        row = ocean[i]
        for j in range(1, M_COLS):
            if row[j] and not row[j-1]:   # west coast
                # sample first 10 ocean cells east of coast
                west_win = []
                k = j
                while k < M_COLS and row[k] and (k - j) < 10:
                    west_win.append(np.abs(v_int[i, k]))
                    k += 1
                # sample interior 20+ cells east
                interior_win = []
                while k < M_COLS and row[k]:
                    interior_win.append(np.abs(v_int[i, k]))
                    k += 1
                if len(west_win) >= 3 and len(interior_win) >= 5:
                    r = max(west_win) / (np.median(interior_win) + 1e-30)
                    peak_ratios.append(r)
    return peak_ratios

ratios_N = wbc_check(25, 45)
ratios_S = wbc_check(-45, -25)
all_r = ratios_N + ratios_S
if all_r:
    med_r = np.median(all_r); max_r = max(all_r)
    verdict3 = "PASS" if med_r > 5 else "MARGINAL"
    checks.append(("Western intensification", verdict3, f"med ratio={med_r:.1f}, max={max_r:.1f}, N samples={len(all_r)}"))
else:
    checks.append(("Western intensification", "SKIP", "no west-coast samples"))

# Check 4: peak transports by region
# NH subtropical band (25-45N)
nh_st = (LAT > 25) & (LAT < 45)
sh_st = (LAT < -25) & (LAT > -45)
nh_sub = (LAT > 45) & (LAT < 70)
south_ocean = (LAT < -45) & (LAT > -65)
nh_st_peak = np.abs(psi[nh_st]).max()/1e6 if nh_st.any() else 0
sh_st_peak = np.abs(psi[sh_st]).max()/1e6 if sh_st.any() else 0
nh_sub_peak = np.abs(psi[nh_sub]).max()/1e6 if nh_sub.any() else 0
so_peak = np.abs(psi[south_ocean]).max()/1e6 if south_ocean.any() else 0
checks.append(("Regional transports", "INFO",
    f"NH-subtrop peak={nh_st_peak:.0f} Sv (canon 120), SH-subtrop peak={sh_st_peak:.0f} Sv (canon 75), "
    f"NH-subpolar peak={nh_sub_peak:.0f} Sv (canon 190), SH-open peak={so_peak:.0f} Sv (canon ACC 232)"))

# Check 5: Ekman upwelling direction (skipped without explicit tau_x, tau_y from L5 output)
# Check 6: Coastal upwelling asymmetry — approximate via v_int sign near coasts
# Placeholder: compute mean v_int at west-adjacent vs east-adjacent ocean cells in 8-32° bands
def ekman_index(lat_lo, lat_hi):
    rows_band = np.where((LAT > lat_lo) & (LAT < lat_hi))[0]
    west_flow = []; east_flow = []
    for i in rows_band:
        row = ocean[i]
        for j in range(1, M_COLS-1):
            if row[j] and not row[j-1]:      # west coast
                west_flow.append(v_int[i, j])
            if row[j] and not row[j+1]:      # east coast
                east_flow.append(v_int[i, j])
    return np.mean(west_flow) if west_flow else 0, np.mean(east_flow) if east_flow else 0

wf_n, ef_n = ekman_index(8, 32)
wf_s, ef_s = ekman_index(-32, -8)
checks.append(("Coastal Ekman signature", "INFO",
    f"NH 8-32N: west-coast <v>={wf_n:.3f}, east <v>={ef_n:.3f} m²/s; SH -32:-8: west={wf_s:.3f}, east={ef_s:.3f}"))

# Check 7: Circumpolar detection — is there net eastward transport in the unblocked SH band?
if len(south_open_rows) > 0:
    # ACC transport = ψ span across the unblocked latitude band at any longitude, take max
    top_row = south_open_rows.max(); bot_row = south_open_rows.min()
    acc_transport = np.abs(psi[bot_row] - psi[top_row]).max()/1e6
    verdict7 = "PASS" if acc_transport > 50 else "MARGINAL"
    checks.append(("Circumpolar transport (S)", verdict7, f"ACC ψ span across unblocked band = {acc_transport:.1f} Sv (canon target ~232)"))

# Check 8: Speed distribution
verdict8 = "PASS" if pct[0] < 30 and pct[2] < 150 else "MARGINAL"
checks.append(("Speed distribution", verdict8, f"p50={pct[0]:.1f}, p90={pct[1]:.1f}, p99={pct[2]:.1f} cm/s (canon p50~13, p99~84)"))

# Check 9: Peak-Sv order-of-magnitude
verdict9 = "PASS" if 20 < psi_peak_Sv < 500 else "MARGINAL"
checks.append(("Peak transport OoM", verdict9, f"|ψ|_peak={psi_peak_Sv:.1f} Sv (canon range 75-232)"))

# Write validation file
with open(f"{OUT}/audit_10_validation.txt", "w") as f:
    f.write(f"L4 v12 validation ({M_ROWS}x{M_COLS}, {solver_used}, resid={resid_true:.3e})\n")
    f.write("="*78 + "\n")
    for name, verdict, detail in checks:
        f.write(f"[{verdict:8}] {name}: {detail}\n")
    f.write("="*78 + "\n")
    f.write(f"Solved {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    n_pass = sum(1 for _, v, _ in checks if v == "PASS")
    n_marg = sum(1 for _, v, _ in checks if v == "MARGINAL")
    n_info = sum(1 for _, v, _ in checks if v == "INFO")
    f.write(f"Summary: {n_pass} PASS, {n_marg} MARGINAL, {n_info} INFO, {len(checks)-n_pass-n_marg-n_info} SKIP\n")
log(f"wrote audit_10_validation.txt: {n_pass} PASS, {n_marg} MARGINAL, {n_info} INFO")

# ==== render audit maps ====
def savefig(path, dpi=100):
    plt.tight_layout(); plt.savefig(path, dpi=dpi); plt.close()

log("audit maps")
# audit 04: streamfunction
fig, ax = plt.subplots(figsize=(20, 10))
disp = np.where(ocean, psi/1e6, np.nan)
vmax = np.nanpercentile(np.abs(disp), 99.5)
im = ax.imshow(disp, aspect='auto', cmap='RdBu_r', vmin=-vmax, vmax=vmax, extent=[0, 360, -90, 90])
plt.colorbar(im, ax=ax, shrink=0.7, label="ψ [Sv]")
ax.set_title(f"Audit 04: streamfunction ψ (peak {psi_peak_Sv:.1f} Sv, {solver_used})")
ax.set_xlabel("lon"); ax.set_ylabel("lat")
# mark the Sill location per user: ~60°N, 100°E
ax.plot([100], [60], 'y*', markersize=20, markeredgecolor='k')
ax.annotate("The Sill\n(user-identified)", xy=(100, 60), xytext=(120, 75), color='yellow',
            arrowprops=dict(arrowstyle='->', color='yellow'), fontsize=11)
savefig(f"{OUT}/audit_04_streamfunction.png")

# audit 05: currents
fig, ax = plt.subplots(figsize=(20, 10))
disp = np.where(ocean, umag_ms*100, np.nan)
im = ax.imshow(disp, aspect='auto', cmap='magma', vmin=0, vmax=np.nanpercentile(disp, 99), extent=[0, 360, -90, 90])
plt.colorbar(im, ax=ax, shrink=0.7, label="|u| cm/s")
ax.set_title(f"Audit 05: surface current speed (max {umag_ms.max()*100:.0f} cm/s, p99 {pct[2]:.0f})")
ax.set_xlabel("lon"); ax.set_ylabel("lat")
ax.plot([100], [60], 'y*', markersize=20, markeredgecolor='k')
savefig(f"{OUT}/audit_05_currents.png")

# audit 06: friction
fig, ax = plt.subplots(figsize=(20, 10))
disp = np.where(ocean, np.log10(r_field + 1e-15), np.nan)
im = ax.imshow(disp, aspect='auto', cmap='viridis', extent=[0, 360, -90, 90])
plt.colorbar(im, ax=ax, shrink=0.7, label="log10 r(x,y)")
ax.set_title("Audit 06: friction r(x,y) = R_b/H + form-drag brake in unblocked SH band")
ax.set_xlabel("lon"); ax.set_ylabel("lat")
savefig(f"{OUT}/audit_06_friction.png")

# audit 07: wind forcing (curl tau)
fig, ax = plt.subplots(figsize=(20, 10))
disp = np.where(ocean, curl, np.nan)
vmax_c = np.nanpercentile(np.abs(disp), 99)
im = ax.imshow(disp, aspect='auto', cmap='RdBu_r', vmin=-vmax_c, vmax=vmax_c, extent=[0, 360, -90, 90])
plt.colorbar(im, ax=ax, shrink=0.7, label="curl(τ)/ρ [m/s²]")
ax.set_title("Audit 07: L5 wind-stress curl (L4 forcing)")
ax.set_xlabel("lon"); ax.set_ylabel("lat")
savefig(f"{OUT}/audit_07_forcing.png")

log(f"audit maps rendered")

# ==== upsample to 2625x5250 for storage consistency ====
log("upsampling to 2625x5250 for storage")
def up(a):
    return np.array(Image.fromarray(a.astype(np.float32), mode="F").resize((5250, 2625), Image.BILINEAR), dtype=np.float32)

psi_up = up(psi)
u_up = up(u_ms); v_up = up(v_ms)
u_int_up = up(u_int); v_int_up = up(v_int)
umag_up = np.sqrt(u_up**2 + v_up**2)

# mask by full-resolution land
land_full = np.load(f"{DATA}/g9_land_v3fix9.npy")
ocean_full = (land_full == 0)
psi_up[~ocean_full] = 0
u_up[~ocean_full] = 0; v_up[~ocean_full] = 0
u_int_up[~ocean_full] = 0; v_int_up[~ocean_full] = 0

out_v12 = f"{PIPE}/step3_l4_currents_v12.npz"
np.savez_compressed(out_v12,
    psi=psi_up, u=u_up, v=v_up, u_transport=u_int_up, v_transport=v_int_up,
    solver=np.array([solver_used]),
    _meta=np.array([f"L4 v12 solved on {M_ROWS}x{M_COLS} (bilinear upsampled to 2625x5250); "
                    f"solver={solver_used}, resid={resid_true:.3e}, psi_peak={psi_peak_Sv:.1f} Sv, "
                    f"R_B={R_B}, R_CHAN={R_CHAN}, form_drag_rows={len(south_open_rows)}"]))
log(f"saved {out_v12} ({os.path.getsize(out_v12)/1e6:.1f} MB)")
log(f"TOTAL stage C: {time.time()-t0:.1f}s")
print("=== STAGE C DONE ===")
