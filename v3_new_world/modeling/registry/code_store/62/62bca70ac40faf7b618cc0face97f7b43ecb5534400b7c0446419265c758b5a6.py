"""
sst_overturning_v19.py -- SST with both ocean heat terms damped by the same constant AND
both applied as zonal ANOMALIES only.

WHAT CHANGED FROM v18, and it is the same error twice. v17 established that the EBM's
diffusion carries the planet's zonal-mean poleward transport, so an ocean term applied here
must be the zonal ANOMALY -- the part saying "this sector is warmer than the rest of its
latitude circle" -- with the zonal mean left to the EBM. That was done for the overturning
term and NOT for the advective one. The v18 advective field is zero-sum globally but its
zonal mean is not zero: +0.54 C at 60N, -1.25 at 50N, up to 1.80 C, p90 1.10. Every bit of
that double counted against Q_ocean's zonal mean, which the EBM had already applied.

v19 applies dT_adv - <dT_adv>_zonal, exactly as it does for Q'. The zonal mean is not thrown
away -- it was already carried by the EBM through Q_ocean; what is removed here is the second
copy.

WHAT CHANGED FROM v17. The advective anomaly is no longer computed here as a local balance.
It is READ from l4_advect_relax_v18.npz, where it is solved as a steady advection-relaxation
problem with lambda derived from the same B_eff = 3.1 W/m2/K that damps the overturning
anomaly. The v17 form used a 90-day relaxation over the mixed layer -- an effective damping of
39.5 W/m2/K, 12.7x the overturning's -- was never held to a transport budget (18.8 PW gross
against a 2.77 PW ceiling), and was unbounded: its largest raw value was 2648 C and 17-19% of
the cells at Maris and Kal Torith sat on the +-15 C clamp, so the clamp was setting those two
coasts rather than the physics. The solved field is bounded by a maximum principle, integrates
to zero, and needs no clamp. See l4_advect_relax_v18.py for the full argument.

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


VERSION NOTE (v20): physics unchanged from v19; re-run on the v20 chain, whose sink field
is solved in sea_temperature_v20.py with the inflow as a boundary condition and the
overturning limb added to the velocity field. B_sea = 15 W/m2/K, the value at which sill
hydraulics and basin absorption agree (1.23 vs 1.27 PW).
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
P_YEAR_S = 620.0 * 86400.0          # one Cearoi year in seconds, for the formation rate
H_ICE = float(os.environ.get("H_ICE", "0.25"))     # EXPORTED ice thickness (see v15 header)
N_MOUTHS = float(os.environ.get("N_MOUTHS", "1"))
SECT = [(35.0, 115.0, "Marisian Sea"), (180.0, 250.0, "Torithic Sea"), (310.0, 30.0, "Sironian Sea")]

print("=" * 78)
print("v19 SST -- both ocean heat terms damped at B_eff, both zero-sum, no clamps")
print("=" * 78)

land = np.load("g9_land_v11b.npy"); ocean = ~land
depth = np.load("g9_bathy_v15.npy").astype(np.float64)
E = np.load("ebm_v20.npz")
T = E["T"].astype(np.float64)                      # already contains Q_ocean's zonal mean
sig_w = np.nan_to_num(E["sigma_winter"].astype(np.float64), nan=0.0)
T_win = np.nan_to_num(E["T_winter"].astype(np.float64), nan=0.0)
lat_z = E["lat_zonal"].astype(np.float64)
rec_oc = E["T_ocean_seasonal"].astype(np.float64)
TH = np.load("l4_thermocline_v20.npz")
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
    # ---- DENSE WATER IS MADE IN THE COLD CORNER, NOT BASIN-WIDE --------------------------
    # Through v22 the density contrast was a basin MEAN with the brine term multiplied by the
    # basin-mean ice fraction. That made the overflow proportional to how much of the whole
    # sea froze, so warming one sector weakened the overflow everywhere -- and in a loop it
    # ratcheted: basin ice 0.671 -> 0.458 over four passes, overflow 18.3 -> 9.1 Sv, with no
    # restoring force. Dense water is not made basin-wide. It is made where ice forms, and it
    # spills from there regardless of how warm the far side of the basin is.
    #
    # So the two quantities the old form conflated are separated:
    #   DENSITY CONTRAST  from the ice-forming region only, at full brine strength;
    #   VOLUME available  from that region's area, one mixed layer per winter;
    # and the overflow is the smaller of what the channel can pass and what the basin makes.
    form = m & (T_win <= T_FREEZE + 0.05)
    a_form = float((form.sum(1) * CA_M2).sum())
    ice_frac = a_form / area if area > 0 else 0.0
    src = form if a_form > 0.02 * area else m          # fall back only if almost nothing freezes
    d_sig = max(float(np.nanmean(sig_w[src]) - sig_amb), 0.05) + drho_haline
    gp = G_CE * d_sig / RHO_W
    h_pool = min(float(np.mean(np.clip(-427.0 - depth[m], 0, 800))), 400.0)
    Q_chan = N_MOUTHS * gp * h_pool**2 / (2 * f_sill) * ENTRAIN      # channel capacity
    Q_form = a_form * H_MIX / P_YEAR_S                                # one mixed layer / winter
    Qt = min(Q_chan, Q_form)
    limit = "channel" if Q_chan <= Q_form else "formation"
    T_out = float(np.nanmean(T_win[src])); dT_io = max(T_in - T_out, 0.5)
    flux = RHO_W * CP_W * Qt * dT_io / area
    cells.append(dict(sea=nm, area_M_sq_mi=round(area / 2.59e6 / 1e6, 2),
                      ice_frac=round(ice_frac, 3), g_prime=round(gp, 5),
                      Q_total_sv=round(Qt / 1e6, 1), flux_drift=round(flux, 1),
                      dT_io=round(dT_io, 1), Q_channel_sv=round(Q_chan / 1e6, 1),
                      Q_formation_sv=round(Q_form / 1e6, 1), limited_by=limit))
    print("   %-15s %8.2f %8.2f %8.4f %9.1f %9.1f   %s-limited (chan %.1f / form %.1f Sv)"
          % (nm, area / 2.59e6 / 1e6, ice_frac, gp, Qt / 1e6, flux, limit,
             Q_chan / 1e6, Q_form / 1e6))
tot_PW = sum(c["flux_drift"] * c["area_M_sq_mi"] * 2.59e6 * 1e6 for c in cells) / 1e15
print("   total %.2f PW, %.0f Sv  (ceiling 2.77 PW from the energy budget)"
      % (tot_PW, sum(c["Q_total_sv"] for c in cells)))

# ---- the zonal ANOMALY of Q_ocean ----------------------------------------------------------
QQ = np.load("q_ocean_v20.npz")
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

# ---- advection: solved upstream, not re-derived here ------------------------------------------
AD = np.load("l4_advect_relax_v20.npz")
sst_adv_full = np.where(ocean, AD["dT_advective"].astype(np.float64), 0.0)
adv_zonal = np.array([sst_adv_full[i][ocean[i]].mean() if ocean[i].any() else 0.0
                      for i in range(NROW)])
sst_adv = np.where(ocean, sst_adv_full - adv_zonal[:, None], 0.0)
print("\n--- the advective term is now a zonal ANOMALY too (v18 applied the full field) ---")
print("   zonal mean removed: range %+.2f .. %+.2f C, p90 |.| %.2f -- this was double counting"
      % (adv_zonal.min(), adv_zonal.max(), np.percentile(np.abs(adv_zonal), 90)))
print("   against Q_ocean's zonal mean, which the EBM had already applied.")
adv_rep = json.load(open("l4_advect_relax_v20_report.json"))
print("\n--- advective anomaly (solved in l4_advect_relax_v20.py) ---")
print("   T' range %+.2f .. %+.2f C, zero-sum, damped at B_eff=%.1f like the overturning term"
      % (sst_adv[ocean].min(), sst_adv[ocean].max(), adv_rep["B_eff"]))
print("   no clamp: the solve has a maximum principle. v17 clamped 17-19%% of the Maris and")
print("   Kal Torith coastal cells at +-15 C.")

sst = np.where(ocean, T + sst_adv + dT_ocean, np.nan)
zonal = np.array([np.nanmean(sst[i]) if ocean[i].any() else np.nan for i in range(NROW)])

# ---- coasts -----------------------------------------------------------------------------------
COASTS = [("L/P north fjord coast", 54.0, 59.3, 25.0, 78.0), ("Maris", 55.0, 69.6, 74.0, 116.5),
          ("Sironia", 53.0, 70.3, 330.0, 360.0), ("Kal Torith", 50.0, 72.4, 196.0, 227.4)]
near_land = ndimage.binary_dilation(land, np.ones((3, 3)), iterations=6)
dwin = np.interp(LAT, lat_z, (rec_oc.min(1) - rec_oc.mean(1)))
prev = json.load(open("sst_overturning_v19_report.json"))["coasts"]

print("\n" + "=" * 78)
print("THE FOUR COASTS")
print("=" * 78)
print("%-24s %8s %8s %8s %9s %9s" % ("coast", "v19", "v20", "winter", "EBM base", "ocean dT"))
res = {}
for nm, la0, la1, lo0, lo1 in COASTS:
    box = np.zeros((NROW, NCOL), bool)
    box[np.ix_((LAT >= la0) & (LAT <= la1), lonband(lo0, lo1))] = True
    m = box & ocean & near_land
    if m.sum() == 0:
        continue
    s = float(np.nanmean(sst[m]))
    wint = max(s + float(np.nanmean(dwin[np.where(m.any(1))[0]])), T_FREEZE)
    res[nm] = dict(sst=round(s, 2), winter=round(wint, 2), v19_sst=prev[nm]["sst"],
                   change=round(s - prev[nm]["sst"], 2),
                   ebm_base=round(float(np.nanmean(T[m])), 2),
                   ocean_dT=round(float(np.nanmean(dT_ocean[m])), 2),
                   advective=round(float(np.nanmean(sst_adv[m])), 2))
    print("%-24s %8.2f %8.2f %8.2f %9.2f %+9.2f"
          % (nm, prev[nm]["sst"], s, wint, res[nm]["ebm_base"], res[nm]["ocean_dT"]))

print("\nEarth: Bergen 7.9 C annual / 1.5 winter | Tromso 3.5 / -3.5 | Dublin 9.8 / 5.3")
print("=" * 78)

np.savez_compressed("sst_overturning_v20.npz", sst=sst.astype(np.float32),
                    dT_advective=sst_adv.astype(np.float32),
                    dT_ocean_anom=dT_ocean.astype(np.float32),
                    zonal=zonal.astype(np.float32),
                    _meta=np.array(["v19 SST. Ocean heat transport split: zonal mean inside "
                                    "the EBM, zonal anomaly applied here against an "
                                    "Earth-calibrated B_eff=3.1 W/m2/K (which is what the old "
                                    "0.67 derate actually was). Advective anomaly solved in "
                                    "l4_advect_relax_v20 at the SAME B_eff. Both terms zero-sum."]))
json.dump(dict(seas=cells, coasts=res, total_PW=round(tot_PW, 3), B_eff=B_EFF,
               N_MOUTHS=N_MOUTHS, h_ice_exported=H_ICE, T_inflow_C=round(T_in, 2)),
          open("sst_overturning_v20_report.json", "w"), indent=2)
print("\nwrote sst_overturning_v20.npz  [%.0fs]" % (time.time() - t0))
