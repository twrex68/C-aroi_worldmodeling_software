"""
sst_overturning_v14.py -- the four coasts on the v14 geography, with overturning.

SST now has TWO sources, and this is the whole point of the v14 geography:

    dT = dT_advective  +  dT_overturning

  dT_advective    the wind-driven part, -(u . grad T_eq)/lambda, as before. This is what
                  delivered -0.4 to -3.0 C on the v13 geography.
  dT_overturning  the thermohaline part. Each walled sea traps winter-dense water below its
                  sill, spills it as a hydraulically-controlled overflow, and must draw an
                  equal volume of warm surface water in over the sill to replace it. That
                  inflow is the drift. Its heat is spread over the sea and set against the
                  EBM's own radiative damping B:

                      dT_overturning = rho cp Q dT_io / (A B)

                  computed PER SEA, because A differs per sea and that is the dominant term.

The overflow per sea is rotating hydraulic control, Q = g' h^2 / 2f, times an entrainment
factor of 2.5. Earth's Denmark Strait runs ~3 Sv by the same scaling, so ~4 Sv per channel
here is the right size.

DERATING. The Earth benchmark for the last step (15 Sv, dT 9 C, Nordic+Arctic area,
B = 2.09) gives +18.8 C against an observed +10 to +15, so the method reads about a third
high. Every reported figure is multiplied by 0.67. Raw values are in the JSON.

WHAT IS STILL MISSING, stated: no salinity (L6 precipitation has not been re-run for v13),
so the density driving the overflow is temperature-only; and the overturning warming is
applied as a basin-uniform flux rather than being advected along the inflow path, so the
drift-facing shore of each sea would really run warmer than these numbers and the far side
cooler.
"""
import json, sys, time
import numpy as np
from scipy import ndimage

sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")

t0 = time.time()
R_M = 6530.0 * 1.60934 * 1000.0
RHO_W, CP_W = 1027.0, 3990.0
G_CE = 1.215 * 9.81
OMEGA = 2 * np.pi / (28 * 3600)
LAMBDA = 1.0 / (3 * 30 * 86400.0)
B_DAMP, ENTRAIN, DERATE = 2.09, 2.5, 0.67
ANOM_CAP = 15.0
NROW, NCOL = 2625, 5250
RING_LAT = 56.0
SECT = [(35.0, 115.0, "Marisian Sea"), (180.0, 250.0, "Torithic Sea"), (310.0, 30.0, "Sironian Sea")]

print("=" * 78)
print("v14 SST WITH OVERTURNING -- the four coasts")
print("=" * 78)

land = np.load("g9_land_v11b.npy"); ocean = ~land
depth = np.load("g9_bathy_v14.npy").astype(np.float64)
T = np.load("l5_winds_v13.npz")["T"].astype(np.float64)
TH = np.load("l4_thermocline_v13_v14.npz") if False else np.load("l4_thermocline_v13.npz")
u_s, v_s = TH["u_surf"].astype(np.float64), TH["v_surf"].astype(np.float64)
h = TH["h"].astype(np.float64); outcrop = TH["outcrop"]
S = np.load("ebm_seasonal_v13.npz")
sig_w = np.nan_to_num(S["sigma_winter"].astype(np.float64), nan=0.0)
T_win = np.nan_to_num(S["T_winter"].astype(np.float64), nan=0.0)

LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
phi = np.radians(LAT); cosp = np.cos(phi)
DPHI = np.radians(180.0 / NROW); DLAM = np.radians(360.0 / NCOL)
CA_M2 = (R_M**2) * DLAM * (np.sin(np.radians(LAT + 90.0 / NROW)) - np.sin(np.radians(LAT - 90.0 / NROW)))

def lonband(a, b):
    return ((LON >= a) & (LON <= b)) if b > a else ((LON >= a) | (LON <= b))

# ---- advective part (unchanged method) -------------------------------------------------
dT_dx = (np.roll(T, -1, 1) - np.roll(T, 1, 1)) / (2 * DLAM * R_M * np.maximum(cosp, 5e-3)[:, None])
dT_dy = np.zeros_like(T)
dT_dy[1:-1] = -(T[2:] - T[:-2]) / (2 * DPHI * R_M)
adv = np.where(ocean, u_s * dT_dx + v_s * dT_dy, 0.0)
sst_adv = np.clip(np.where(ocean, -adv / LAMBDA, 0.0), -ANOM_CAP, ANOM_CAP)

# ---- overturning part, per sea ---------------------------------------------------------
print("\n--- overturning, per walled sea ---")
amb = ocean & (LAT[:, None] >= 45) & (LAT[:, None] < 52)
T_in = float(np.nanmean(T[amb]))
sig_amb = float(np.nanmean(sig_w[amb]))
f_sill = 2 * OMEGA * np.sin(np.radians(58.0))
dT_over = np.zeros_like(T)
cells = []
print("   inflow water: %.2f C (45-52N ambient)" % T_in)
print("   %-16s %10s %8s %8s %9s %9s" % ("sea", "M sq mi", "g'", "Q Sv", "W/m2", "warming"))
for (w, e, nm) in SECT:
    m = ocean & (LAT[:, None] >= RING_LAT) & lonband(w, e)[None, :]
    if m.sum() == 0:
        continue
    area = float((m.sum(1) * CA_M2).sum())
    d_sig = max(float(np.nanmean(sig_w[m]) - sig_amb), 0.05)
    gp = G_CE * d_sig / RHO_W
    # dense pool thickness above the sill crest (-427 m), capped as before
    h_pool = min(float(np.mean(np.clip(-427.0 - depth[m], 0, 800))), 400.0)
    Q = gp * h_pool**2 / (2 * f_sill)
    Qt = Q * ENTRAIN
    T_out = float(np.nanmean(T_win[m]))
    dT_io = max(T_in - T_out, 0.5)
    flux = RHO_W * CP_W * Qt * dT_io / area
    warm = flux / B_DAMP * DERATE
    dT_over[m] = warm
    cells.append(dict(sea=nm, lon=(w, e), area_M_sq_mi=round(area / 2.59e6 / 1e6, 2),
                      g_prime=round(gp, 5), h_pool_m=round(h_pool), Q_sv=round(Q / 1e6, 2),
                      Q_total_sv=round(Qt / 1e6, 1), T_out=round(T_out, 2),
                      dT_io=round(dT_io, 1), flux_W_m2=round(flux, 1),
                      warming_C=round(warm, 1), warming_raw_C=round(warm / DERATE, 1)))
    print("   %-16s %10.2f %8.4f %8.1f %9.1f %8.1f C"
          % (nm, area / 2.59e6 / 1e6, gp, Qt / 1e6, flux, warm))

sst_anom = sst_adv + dT_over
sst = np.where(ocean, T + sst_anom, np.nan)
zonal = np.array([np.nanmean(sst[i]) if ocean[i].any() else np.nan for i in range(NROW)])

# ---- the four coasts -------------------------------------------------------------------
COASTS = [("L/P north fjord coast", 54.0, 59.3, 25.0, 78.0),
          ("Maris", 55.0, 69.6, 74.0, 116.5),
          ("Sironia", 53.0, 70.3, 330.0, 360.0),
          ("Kal Torith", 50.0, 72.4, 196.0, 227.4)]
near_land = ndimage.binary_dilation(land, np.ones((3, 3)), iterations=6)

print("\n" + "=" * 78)
print("THE FOUR COASTS  --  canon asks for +10 to +15 C")
print("=" * 78)
print("%-24s %8s %8s %9s %9s %9s" % ("coast", "SST C", "zonal", "vs zonal", "advective", "overturn"))
res = {}
for nm, la0, la1, lo0, lo1 in COASTS:
    box = np.zeros((NROW, NCOL), bool)
    box[np.ix_((LAT >= la0) & (LAT <= la1), lonband(lo0, lo1))] = True
    m = box & ocean & near_land
    if m.sum() == 0:
        continue
    rows = np.where(m.any(axis=1))[0]
    s, z = float(np.nanmean(sst[m])), float(np.nanmean(zonal[rows]))
    res[nm] = dict(sst=round(s, 2), zonal=round(z, 2), vs_zonal=round(s - z, 2),
                   advective=round(float(np.nanmean(sst_adv[m])), 2),
                   overturning=round(float(np.nanmean(dT_over[m])), 2),
                   n_cells=int(m.sum()))
    print("%-24s %8.2f %8.2f %+9.2f %+9.2f %+9.2f"
          % (nm, s, z, s - z, res[nm]["advective"], res[nm]["overturning"]))

hit = sum(1 for v in res.values() if v["vs_zonal"] >= 10.0)
warm = sum(1 for v in res.values() if v["vs_zonal"] >= 5.0)
print("\n" + "=" * 78)
print("coasts at canon's +10 C bar: %d of 4   |   coasts above +5 C: %d of 4" % (hit, warm))
print("baseline before v14 was  -0.4, -2.7, -0.8, -2.6")
print("=" * 78)

np.savez_compressed("sst_overturning_v14.npz",
                    sst=sst.astype(np.float32), sst_anom=sst_anom.astype(np.float32),
                    dT_advective=sst_adv.astype(np.float32), dT_overturning=dT_over.astype(np.float32),
                    zonal=zonal.astype(np.float32),
                    _meta=np.array(["v14 SST = wind-driven advection + per-sea overturning. "
                                    "Three walled seas on the v14 bathymetry, each with a "
                                    "-427 m mouth. Derated 0.67 from the Earth benchmark. "
                                    "Temperature-only density; no salinity field."]))
json.dump(dict(seas=cells, coasts=res, coasts_at_10C=hit, coasts_above_5C=warm,
               T_inflow_C=round(T_in, 2)), open("sst_overturning_v14_report.json", "w"), indent=2)
print("\nwrote sst_overturning_v14.npz  [%.0fs]" % (time.time() - t0))
