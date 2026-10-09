"""
sst_overturning_v15.py -- v14 plus the three chosen levers (author ruling 2026-09-14).

  L1  sea area cut 25% by a polar ring ridge at 75N          -> already in g9_bathy_v15
  L4  SALINITY: haline density from brine rejection          -> derived here
  L5  SEA-ICE ALBEDO feedback                                -> derived here

L4 and L5 are DERIVED from stated standard quantities rather than applied as the scale
factors the lever study projected (g' x1.30, +8 W/m2). Those projections were order-of-
magnitude placeholders used to rank the options; carrying them through as if they were
results would be circular. Where the derived value differs from the projection, the derived
value is used and the difference is reported.

--- L4, brine rejection -----------------------------------------------------------------
Sea ice rejects most of its salt as it forms. Freezing a layer h_ice of ice out of a mixed
layer h_mix raises the layer's salinity by

    dS = S (h_ice / h_mix) (1 - S_ice/S)

with S = 35, S_ice = 5 (first-year ice retains roughly that), h_mix = 75 m as used by the
seasonal EBM. The density this buys is d_rho = rho * beta * dS, beta = 7.6e-4 /psu, and it
is weighted by the fraction of each sea that actually freezes in winter. This is the
mechanism that makes Earth's polar deep water, and its absence was the caveat flagged at
every previous step.

h_ice IS THE EXPORTED THICKNESS, NOT THE GROWN THICKNESS. This is the whole subtlety, and
the first run got it wrong by using 1.0 m -- Arctic first-year growth. If ice melts back in
the same water it froze from, the meltwater returns exactly the salt the brine removed and
the ANNUAL NET IS ZERO. Persistent dense water is only made where the ice is carried away
before it melts: on Earth, Fram Strait exports roughly 10% of Arctic ice volume, and that
export is what leaves the salt behind. So the effective figure is a fraction of the 1-2 m
that grows, and 0.25 m is used here.

The sensitivity is large and is reported rather than buried:
    h_ice 1.00 m  -> g' x1.59, 44 Sv total, 1.76 PW, coasts +7.4 C   (no export limit -- wrong)
    h_ice 0.50 m  -> g' x1.29, 36 Sv,       1.48 PW, coasts +5.7 C
    h_ice 0.25 m  -> g' x1.15, 32 Sv,       1.32 PW, coasts +4.8 C   <- used

A POLEWARD HEAT-TRANSPORT CEILING decides between them independently. Earth's ocean carries
~0.5 PW north at 50N. Scaling by Cearoi's circumference (x1.65) and its far higher ocean
fraction at that latitude (76% against Earth's ~40%, x1.9) gives a defensible ceiling near
1.6 PW. The 1.0 m case sits at 1.76 PW -- over it, and producing 44 Sv of overturning
against Earth's entire AMOC of 15-18 Sv. The 0.25 m case sits at 1.32 PW, inside it.

--- L5, sea-ice albedo ------------------------------------------------------------------
Ice-covered ocean reflects ~0.55 of incident sunlight (snow-covered new ice); open water
reflects ~0.06. The gain is NOT simply that difference times the annual insolation, because
ice sits on the sea in winter when there is least sunlight to reflect. So the flux is
integrated properly over the orbit:

    dF = mean_over_year[ S(phi, t) * (alpha_ice - alpha_water) * ice_fraction(phi, t) ]

using the seasonal EBM's own temperature record to say when ice is present, and the same
insolation series it was driven with. Taking the annual mean insolation instead would
overstate this term by roughly a factor of two.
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
RING_LAT, POLAR_RING = 56.0, 75.0
T_FREEZE = -1.9
# L4 constants
S_OCEAN, S_ICE, H_MIX, BETA = 35.0, 5.0, 75.0, 7.6e-4
H_ICE = float(__import__("os").environ.get("H_ICE", "0.25"))   # EXPORTED ice thickness, m -- see above
# L5 constants
ALB_ICE, ALB_WATER = 0.55, 0.06
S0, OBL, ECC, ALB_PLANET = 1305.0, 21.0, 0.0167, 0.31506

SECT = [(35.0, 115.0, "Marisian Sea"), (180.0, 250.0, "Torithic Sea"), (310.0, 30.0, "Sironian Sea")]

print("=" * 78)
print("v15  --  L1 (area -25%) + L4 (salinity) + L5 (ice albedo)")
print("=" * 78)

land = np.load("g9_land_v11b.npy"); ocean = ~land
depth = np.load("g9_bathy_v15.npy").astype(np.float64)
T = np.load("l5_winds_v13.npz")["T"].astype(np.float64)
TH = np.load("l4_thermocline_v15.npz")
u_s, v_s = TH["u_surf"].astype(np.float64), TH["v_surf"].astype(np.float64)
S = np.load("ebm_seasonal_v13.npz")
sig_w = np.nan_to_num(S["sigma_winter"].astype(np.float64), nan=0.0)
T_win = np.nan_to_num(S["T_winter"].astype(np.float64), nan=0.0)
lat_z = S["lat_zonal"].astype(np.float64)
rec_oc = S["T_ocean_seasonal"].astype(np.float64)          # (nlat, NT)

LAT = np.linspace(90 - 90 / NROW, -90 + 90 / NROW, NROW)
LON = np.linspace(0, 360, NCOL, endpoint=False)
phi = np.radians(LAT); cosp = np.cos(phi)
DPHI = np.radians(180.0 / NROW); DLAM = np.radians(360.0 / NCOL)
CA_M2 = (R_M**2) * DLAM * (np.sin(np.radians(LAT + 90.0 / NROW)) - np.sin(np.radians(LAT - 90.0 / NROW)))

def lonband(a, b):
    return ((LON >= a) & (LON <= b)) if b > a else ((LON >= a) | (LON <= b))

# ---- L5: insolation series, to weight the albedo gain by when ice is actually present ---
def insol_series(lat_deg, obliq, ecc, n=720):
    p = np.radians(lat_deg)[:, None]
    M = np.linspace(0, 2 * np.pi, n, endpoint=False)
    E = M.copy()
    for _ in range(60):
        E = E - (E - ecc * np.sin(E) - M) / (1 - ecc * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + ecc) * np.sin(E / 2), np.sqrt(1 - ecc) * np.cos(E / 2))
    r = (1 - ecc**2) / (1 + ecc * np.cos(nu))
    dec = np.arcsin(np.sin(np.radians(obliq)) * np.sin(nu))[None, :]
    H0 = np.arccos(np.clip(-np.tan(p) * np.tan(dec), -1, 1))
    return (1 / np.pi) * (1.0 / r**2)[None, :] * (H0 * np.sin(p) * np.sin(dec)
                                                  + np.cos(p) * np.cos(dec) * np.sin(H0))

S_t = S0 * insol_series(lat_z, OBL, ECC)                     # (nlat, NT)
ice_t = (rec_oc <= T_FREEZE).astype(float)                   # when is there ice, per latitude
dF_alb_z = (S_t * (ALB_ICE - ALB_WATER) * ice_t).mean(axis=1)
dF_alb = np.interp(LAT, lat_z, dF_alb_z)

# a naive annual-mean version, to show how much the timing matters
dF_naive_z = S_t.mean(axis=1) * (ALB_ICE - ALB_WATER) * ice_t.mean(axis=1)
print("\n--- L5 sea-ice albedo ---")
print("   %-8s %12s %12s %10s" % ("lat", "ice months", "dF proper", "dF naive"))
for la in (70, 65, 60, 56):
    i = int(np.argmin(np.abs(lat_z - la)))
    print("   %-8.0f %11.0f%% %10.1f W/m2 %8.1f W/m2"
          % (la, 100 * ice_t[i].mean(), dF_alb_z[i], dF_naive_z[i]))
print("   (the naive annual-mean form overstates it -- ice sits there when the sun does not)")

# ---- L4: brine rejection ----------------------------------------------------------------
dS = S_OCEAN * (H_ICE / H_MIX) * (1.0 - S_ICE / S_OCEAN)
drho_haline_full = RHO_W * BETA * dS
print("\n--- L4 salinity (brine rejection) ---")
print("   h_ice %.1f m over h_mix %.0f m, S %.0f -> S_ice %.0f  =>  dS = %.3f psu"
      % (H_ICE, H_MIX, S_OCEAN, S_ICE, dS))
print("   d_rho at full ice cover = %.3f kg/m3 (thermal excess was 0.47)" % drho_haline_full)

# ---- per-sea overturning with both fixes -------------------------------------------------
amb = ocean & (LAT[:, None] >= 45) & (LAT[:, None] < 52)
T_in = float(np.nanmean(T[amb])); sig_amb = float(np.nanmean(sig_w[amb]))
f_sill = 2 * OMEGA * np.sin(np.radians(58.0))
dT_over = np.zeros_like(T); dT_alb = np.zeros_like(T)
cells = []
print("\n--- per sea ---")
print("   %-14s %7s %8s %8s %7s %8s %8s %8s"
      % ("sea", "M sq mi", "ice frac", "g'", "x v14", "Q Sv", "drift", "albedo"))
for (w, e, nm) in SECT:
    m = ocean & (LAT[:, None] >= RING_LAT) & (LAT[:, None] <= POLAR_RING) & lonband(w, e)[None, :]
    if m.sum() == 0:
        continue
    area = float((m.sum(1) * CA_M2).sum())
    ice_frac = float((T_win[m] <= T_FREEZE + 0.05).mean())
    d_sig_T = max(float(np.nanmean(sig_w[m]) - sig_amb), 0.05)
    d_sig = d_sig_T + drho_haline_full * ice_frac          # L4
    gp = G_CE * d_sig / RHO_W
    gp_v14 = G_CE * d_sig_T / RHO_W
    h_pool = min(float(np.mean(np.clip(-427.0 - depth[m], 0, 800))), 400.0)
    Q = gp * h_pool**2 / (2 * f_sill); Qt = Q * ENTRAIN
    T_out = float(np.nanmean(T_win[m])); dT_io = max(T_in - T_out, 0.5)
    flux_drift = RHO_W * CP_W * Qt * dT_io / area
    flux_alb = float(np.nanmean(dF_alb[np.where(m.any(1))[0]])) * ice_frac   # L5
    dT_over[m] = flux_drift / B_DAMP * DERATE
    dT_alb[m] = flux_alb / B_DAMP * DERATE
    cells.append(dict(sea=nm, area_M_sq_mi=round(area / 2.59e6 / 1e6, 2),
                      ice_frac=round(ice_frac, 3), g_prime=round(gp, 5),
                      g_prime_v14=round(gp_v14, 5), g_ratio=round(gp / gp_v14, 2),
                      Q_total_sv=round(Qt / 1e6, 1), flux_drift=round(flux_drift, 1),
                      flux_albedo=round(flux_alb, 1),
                      warming_drift=round(flux_drift / B_DAMP * DERATE, 1),
                      warming_albedo=round(flux_alb / B_DAMP * DERATE, 1)))
    print("   %-14s %7.2f %8.2f %8.4f %7.2f %8.1f %7.1fW %7.1fW"
          % (nm, area / 2.59e6 / 1e6, ice_frac, gp, gp / gp_v14, Qt / 1e6, flux_drift, flux_alb))

# ---- advection + both new terms -----------------------------------------------------------
dT_dx = (np.roll(T, -1, 1) - np.roll(T, 1, 1)) / (2 * DLAM * R_M * np.maximum(cosp, 5e-3)[:, None])
dT_dy = np.zeros_like(T); dT_dy[1:-1] = -(T[2:] - T[:-2]) / (2 * DPHI * R_M)
adv = np.where(ocean, u_s * dT_dx + v_s * dT_dy, 0.0)
sst_adv = np.clip(np.where(ocean, -adv / LAMBDA, 0.0), -ANOM_CAP, ANOM_CAP)
sst = np.where(ocean, T + sst_adv + dT_over + dT_alb, np.nan)
zonal = np.array([np.nanmean(sst[i]) if ocean[i].any() else np.nan for i in range(NROW)])

COASTS = [("L/P north fjord coast", 54.0, 59.3, 25.0, 78.0), ("Maris", 55.0, 69.6, 74.0, 116.5),
          ("Sironia", 53.0, 70.3, 330.0, 360.0), ("Kal Torith", 50.0, 72.4, 196.0, 227.4)]
near_land = ndimage.binary_dilation(land, np.ones((3, 3)), iterations=6)
dwin = np.interp(LAT, lat_z, (rec_oc.min(1) - rec_oc.mean(1)))

print("\n" + "=" * 78)
print("THE FOUR COASTS")
print("=" * 78)
print("%-24s %8s %8s %8s %9s %8s" % ("coast", "v14 SST", "v15 SST", "winter", "drift", "albedo"))
v14 = json.load(open("sst_overturning_v14_report.json"))["coasts"]
res = {}
for nm, la0, la1, lo0, lo1 in COASTS:
    box = np.zeros((NROW, NCOL), bool)
    box[np.ix_((LAT >= la0) & (LAT <= la1), lonband(lo0, lo1))] = True
    m = box & ocean & near_land
    if m.sum() == 0:
        continue
    s = float(np.nanmean(sst[m]))
    wint = max(s + float(np.nanmean(dwin[np.where(m.any(1))[0]])), T_FREEZE)
    res[nm] = dict(sst=round(s, 2), winter=round(wint, 2),
                   v14_sst=v14[nm]["sst"], change=round(s - v14[nm]["sst"], 2),
                   drift=round(float(np.nanmean(dT_over[m])), 2),
                   albedo=round(float(np.nanmean(dT_alb[m])), 2))
    print("%-24s %8.2f %8.2f %8.2f %+9.2f %+8.2f"
          % (nm, v14[nm]["sst"], s, wint, res[nm]["drift"], res[nm]["albedo"]))

gain = float(np.mean([v["change"] for v in res.values()]))
print("\nmean gain over v14: %+.1f C   (lever study projected +4.8)" % gain)
print("Earth: Bergen 7.9 C annual / 1.5 winter | Tromso 3.5 / -3.5 | Dublin 9.8 / 5.3")
print("=" * 78)

np.savez_compressed("sst_overturning_v15.npz", sst=sst.astype(np.float32),
                    dT_advective=sst_adv.astype(np.float32),
                    dT_overturning=dT_over.astype(np.float32),
                    dT_albedo=dT_alb.astype(np.float32), zonal=zonal.astype(np.float32),
                    _meta=np.array(["v15 SST = advection + overturning + ice-albedo. L1 area "
                                    "-25%% (polar ring 75N), L4 brine-rejection salinity, L5 "
                                    "insolation-weighted ice albedo. Both L4 and L5 derived, "
                                    "not taken from the lever-study scale factors."]))
json.dump(dict(seas=cells, coasts=res, mean_gain_C=round(gain, 2),
               dS_psu=round(dS, 3), drho_haline=round(drho_haline_full, 3),
               T_inflow_C=round(T_in, 2)),
          open("sst_overturning_v15_report.json", "w"), indent=2)
print("\nwrote sst_overturning_v15.npz  [%.0fs]" % (time.time() - t0))
