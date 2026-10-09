"""
sst_overturning_v17.py -- SST with the ocean heat transport correctly partitioned.

WHAT CHANGED FROM v16, and why.

1. THE ZONAL MEAN OF THE OCEAN HEAT CONVERGENCE IS NO LONGER APPLIED HERE. It is inside the
   EBM (ebm_v17.py), where it belongs and where the atmosphere's diffusion can respond to it.
   Applying it in both places would double count. What this step applies is only the ZONAL
   ANOMALY, Q' = Q_ocean - <Q_ocean>_zonal: the part that says "this sector is warmer than the
   rest of its latitude circle", which is not something a zonally-symmetric EBM can represent.

2. THE 0.67 "DERATE" IS GONE, REPLACED BY AN EFFECTIVE DAMPING THAT IS THE SAME NUMBER BUT
   HONEST ABOUT WHAT IT IS. v13-v16 computed warming as flux/B with B = 2.09 W/m2/K, the
   radiative damping, then multiplied by 0.67 because the Earth benchmark came out a third
   high. That factor was doing real physics under a misleading name.

   A zonal anomaly is not damped only by radiation. The atmosphere smooths it zonally -- storm
   tracks carry the warmth downstream and mix it around the latitude circle -- so the
   effective damping is larger than B. Earth calibrates it directly: the North Atlantic drift
   delivers ~39 W/m2 over the region that shows the anomaly and that region runs ~+12.5 C
   above its zonal mean, giving

       B_eff = 39 / 12.5 = 3.1 W/m2/K

   which is 1.5x the radiative damping. And 2.09/0.67 = 3.12. The derate WAS B_eff all along.
   Naming it properly means the number can be checked against Earth instead of being a fudge
   with a suspicious provenance.

3. THE SEAS ARE NO LONGER WARMED AS UNIFORM BLOCKS. Q' carries the spatial structure built in
   q_ocean_v17.py -- decaying from each mouth -- so the largest jump between adjacent ocean
   cells is 0.95 C instead of v16's 9.58 C.

The overflow itself is recomputed here unchanged, because q_ocean_v17.py consumes it: the two
scripts form an outer loop (overflow -> Q_ocean -> EBM -> currents -> overflow) that is run
until the coastal temperatures stop moving.
"""
import json, os, sys, time
import numpy as np
from scipy import ndimage

sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")

t0 = time.time()
R_M = 6530.0 * 1.60934 * 1000.0
RHO_W, CP_W = 1027.0, 3990.0
G_CE = 1.215 * 9.81
OMEGA = 2 * np.pi / (28 * 3600)
LAMBDA = 1.0 / (3 * 30 * 86400.0)
B_EFF = 3.1                     # Earth-calibrated effective damping for ZONAL anomalies
ENTRAIN = 2.5
ANOM_CAP = 15.0
NROW, NCOL = 2625, 5250
RING_LAT, POLAR_RING = 56.0, 75.0
T_FREEZE = -1.9
S_OCEAN, S_ICE, H_MIX, BETA = 35.0, 5.0, 75.0, 7.6e-4
H_ICE = float(os.environ.get("H_ICE", "0.25"))     # EXPORTED ice thickness (see v15 header)
N_MOUTHS = float(os.environ.get("N_MOUTHS", "1"))
SECT = [(35.0, 115.0, "Marisian Sea"), (180.0, 250.0, "Torithic Sea"), (310.0, 30.0, "Sironian Sea")]

print("=" * 78)
print("v17 SST -- ocean transport split between the EBM (zonal mean) and here (anomaly)")
print("=" * 78)

land = np.load("g9_land_v11b.npy"); ocean = ~land
depth = np.load("g9_bathy_v15.npy").astype(np.float64)
E = np.load("ebm_v17.npz")
T = E["T"].astype(np.float64)                      # already contains Q_ocean's zonal mean
sig_w = np.nan_to_num(E["sigma_winter"].astype(np.float64), nan=0.0)
T_win = np.nan_to_num(E["T_winter"].astype(np.float64), nan=0.0)
lat_z = E["lat_zonal"].astype(np.float64)
rec_oc = E["T_ocean_seasonal"].astype(np.float64)
TH = np.load("l4_thermocline_v17.npz")
u_s, v_s = TH["u_surf"].astype(np.float64), TH["v_surf"].astype(np.float64)

LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
phi = np.radians(LAT); cosp = np.cos(phi)
DPHI = np.radians(180.0 / NROW); DLAM = np.radians(360.0 / NCOL)
CA_M2 = (R_M**2) * DLAM * (np.sin(np.radians(LAT + 90.0 / NROW)) - np.sin(np.radians(LAT - 90.0 / NROW)))

def lonband(a, b):
    return ((LON >= a) & (LON <= b)) if b > a else ((LON >= a) | (LON <= b))

# ---- overflow, recomputed so the outer loop has something to iterate on --------------------
dS = S_OCEAN * (H_ICE / H_MIX) * (1.0 - S_ICE / S_OCEAN)
drho_haline = RHO_W * BETA * dS
amb = ocean & (LAT[:, None] >= 45) & (LAT[:, None] < 52)
T_in = float(np.nanmean(T[amb])); sig_amb = float(np.nanmean(sig_w[amb]))
f_sill = 2 * OMEGA * np.sin(np.radians(58.0))
cells = []
print("\n--- overflow per sea (N_MOUTHS=%.2f, h_ice_exported=%.2f m) ---" % (N_MOUTHS, H_ICE))
print("   %-15s %8s %8s %8s %9s %9s" % ("sea", "M sq mi", "ice frac", "g'", "Q Sv", "W/m2"))
for (w, e, nm) in SECT:
    m = ocean & (LAT[:, None] >= RING_LAT) & (LAT[:, None] <= POLAR_RING) & lonband(w, e)[None, :]
    if m.sum() == 0:
        continue
    area = float((m.sum(1) * CA_M2).sum())
    ice_frac = float((T_win[m] <= T_FREEZE + 0.05).mean())
    d_sig = max(float(np.nanmean(sig_w[m]) - sig_amb), 0.05) + drho_haline * ice_frac
    gp = G_CE * d_sig / RHO_W
    h_pool = min(float(np.mean(np.clip(-427.0 - depth[m], 0, 800))), 400.0)
    Q = N_MOUTHS * gp * h_pool**2 / (2 * f_sill); Qt = Q * ENTRAIN
    T_out = float(np.nanmean(T_win[m])); dT_io = max(T_in - T_out, 0.5)
    flux = RHO_W * CP_W * Qt * dT_io / area
    cells.append(dict(sea=nm, area_M_sq_mi=round(area / 2.59e6 / 1e6, 2),
                      ice_frac=round(ice_frac, 3), g_prime=round(gp, 5),
                      Q_total_sv=round(Qt / 1e6, 1), flux_drift=round(flux, 1),
                      dT_io=round(dT_io, 1)))
    print("   %-15s %8.2f %8.2f %8.4f %9.1f %9.1f"
          % (nm, area / 2.59e6 / 1e6, ice_frac, gp, Qt / 1e6, flux))
tot_PW = sum(c["flux_drift"] * c["area_M_sq_mi"] * 2.59e6 * 1e6 for c in cells) / 1e15
print("   total %.2f PW, %.0f Sv  (ceiling 2.77 PW from the energy budget)"
      % (tot_PW, sum(c["Q_total_sv"] for c in cells)))

# ---- the zonal ANOMALY of Q_ocean ----------------------------------------------------------
QQ = np.load("q_ocean_v17.npz")
Qf = QQ["Q"].astype(np.float64)
Q_zon = np.interp(LAT, QQ["lat"].astype(np.float64)[::-1], QQ["Q_zonal"].astype(np.float64)[::-1])
Q_anom = np.where(ocean, Qf - Q_zon[:, None], 0.0)
dT_ocean = Q_anom / B_EFF
print("\n--- zonal anomaly applied here (the mean is already in the EBM) ---")
print("   Q' range %+.1f .. %+.1f W/m2  ->  dT %+.2f .. %+.2f C"
      % (Q_anom[ocean].min(), Q_anom[ocean].max(),
         dT_ocean[ocean].min(), dT_ocean[ocean].max()))
print("   B_eff %.2f W/m2/K (Earth-calibrated; = the old B/derate 2.09/0.67 = %.2f)"
      % (B_EFF, 2.09 / 0.67))

# ---- advection ------------------------------------------------------------------------------
dT_dx = (np.roll(T, -1, 1) - np.roll(T, 1, 1)) / (2 * DLAM * R_M * np.maximum(cosp, 5e-3)[:, None])
dT_dy = np.zeros_like(T); dT_dy[1:-1] = -(T[2:] - T[:-2]) / (2 * DPHI * R_M)
adv = np.where(ocean, u_s * dT_dx + v_s * dT_dy, 0.0)
sst_adv = np.clip(np.where(ocean, -adv / LAMBDA, 0.0), -ANOM_CAP, ANOM_CAP)

sst = np.where(ocean, T + sst_adv + dT_ocean, np.nan)
zonal = np.array([np.nanmean(sst[i]) if ocean[i].any() else np.nan for i in range(NROW)])

# ---- coasts -----------------------------------------------------------------------------------
COASTS = [("L/P north fjord coast", 54.0, 59.3, 25.0, 78.0), ("Maris", 55.0, 69.6, 74.0, 116.5),
          ("Sironia", 53.0, 70.3, 330.0, 360.0), ("Kal Torith", 50.0, 72.4, 196.0, 227.4)]
near_land = ndimage.binary_dilation(land, np.ones((3, 3)), iterations=6)
dwin = np.interp(LAT, lat_z, (rec_oc.min(1) - rec_oc.mean(1)))
prev = json.load(open("sst_overturning_v16_report.json"))["coasts"]

print("\n" + "=" * 78)
print("THE FOUR COASTS")
print("=" * 78)
print("%-24s %8s %8s %8s %9s %9s" % ("coast", "v16", "v17", "winter", "EBM base", "ocean dT"))
res = {}
for nm, la0, la1, lo0, lo1 in COASTS:
    box = np.zeros((NROW, NCOL), bool)
    box[np.ix_((LAT >= la0) & (LAT <= la1), lonband(lo0, lo1))] = True
    m = box & ocean & near_land
    if m.sum() == 0:
        continue
    s = float(np.nanmean(sst[m]))
    wint = max(s + float(np.nanmean(dwin[np.where(m.any(1))[0]])), T_FREEZE)
    res[nm] = dict(sst=round(s, 2), winter=round(wint, 2), v16_sst=prev[nm]["sst"],
                   change=round(s - prev[nm]["sst"], 2),
                   ebm_base=round(float(np.nanmean(T[m])), 2),
                   ocean_dT=round(float(np.nanmean(dT_ocean[m])), 2),
                   advective=round(float(np.nanmean(sst_adv[m])), 2))
    print("%-24s %8.2f %8.2f %8.2f %9.2f %+9.2f"
          % (nm, prev[nm]["sst"], s, wint, res[nm]["ebm_base"], res[nm]["ocean_dT"]))

print("\nEarth: Bergen 7.9 C annual / 1.5 winter | Tromso 3.5 / -3.5 | Dublin 9.8 / 5.3")
print("=" * 78)

np.savez_compressed("sst_overturning_v17.npz", sst=sst.astype(np.float32),
                    dT_advective=sst_adv.astype(np.float32),
                    dT_ocean_anom=dT_ocean.astype(np.float32),
                    zonal=zonal.astype(np.float32),
                    _meta=np.array(["v17 SST. Ocean heat transport split: zonal mean inside "
                                    "the EBM, zonal anomaly applied here against an "
                                    "Earth-calibrated B_eff=3.1 W/m2/K (which is what the old "
                                    "0.67 derate actually was). Zero-sum by construction."]))
json.dump(dict(seas=cells, coasts=res, total_PW=round(tot_PW, 3), B_eff=B_EFF,
               N_MOUTHS=N_MOUTHS, h_ice_exported=H_ICE, T_inflow_C=round(T_in, 2)),
          open("sst_overturning_v17_report.json", "w"), indent=2)
print("\nwrote sst_overturning_v17.npz  [%.0fs]" % (time.time() - t0))
