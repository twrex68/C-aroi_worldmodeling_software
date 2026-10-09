"""
propose_north_geometry_v13.py -- three candidate northern geometries, tested not asserted.

THE PROBLEM, established: Cearoi's northern ocean is open. 75-79% of every latitude circle
from 52N to 64N is water, three gateways 78-117 deg wide run to 6,400 m, and the north polar
art sheet confirms the mask is faithful -- three isolated shields in open water. Canon's
"northern sea" with a "mouth" for the Sill to sit across was never drawn. Nothing can trap
dense water, so no overturning, so no drift, so cold coasts.

THE MECHANISM WE ARE TRYING TO BUY. Earth's Nordic Seas work like this:
  1. Winter cooling makes dense water on the shelf and in the basin interior.
  2. The Greenland-Scotland Ridge (crest ~600 m) traps it BELOW the crest -- it cannot
     simply mix away south, so it pools and deepens.
  3. When the pool is deeper than the crest it SPILLS over as a hydraulically-controlled
     overflow, at a rate set by rotating hydraulics.
  4. Continuity demands an equal volume flow north, and that return flow is warm surface
     water: the North Atlantic Drift. The drift exists BECAUSE the overflow exists.
  5. The heat it carries is spread over the basin and set against radiative damping.

Step 2 is the one Cearoi is missing, and it is a SEA-FLOOR property. A ridge whose crest is
600 m down is invisible on any surface map: no coastline moves, no land is added, nothing
a cartographer would draw changes. That is why two of the three proposals cost nothing at
the surface.

QUANTIFICATION. For each proposal the script:
  - applies the ridge(s) to the bathymetry,
  - re-runs the priority flood to confirm the basin is actually enclosed and at what depth,
  - measures the basin area and the winter-dense-water supply,
  - computes the overflow with BOTH limits (rotating hydraulic, and width-limited) and takes
    the smaller, because the binding constraint is whichever is smaller,
  - converts the resulting heat delivery into a basin-mean warming against the EBM's own
    radiative damping coefficient B, which is the same number canon's +10 to +15 C refers to.

EARTH CHECK on the last step: Q = 15 Sv, inflow-minus-outflow 9 C, Nordic+Arctic area
1.4e13 m^2, B = 2.09 W/m^2/K gives +18.8 C. Earth's observed Norway anomaly is +10 to +15,
so the method is the right size and reads slightly high -- treat its numbers as optimistic
by roughly a third, and they are reported that way below.
"""
import json, sys, heapq
import numpy as np
from scipy import ndimage
from PIL import Image

sys.path.insert(0, "/tmp/claude-0/-home-claude/cf538d4c-b292-51e8-abc5-489e3d3bc618/scratchpad")

NROW, NCOL = 2625, 5250
MR, MC = 656, 1312
RHO_W, CP_W = 1027.0, 3990.0
G_CE = 1.215 * 9.81
OMEGA = 2 * np.pi / (28 * 3600)
B_DAMP = 2.09                      # EBM radiative damping, W/m^2/K
R_M = 6530.0 * 1.60934 * 1000.0
RIDGE_CREST = -600.0               # invisible from the surface; Greenland-Scotland is ~-600
ENTRAIN = 2.5                      # overflow entrains ~2-3x its volume on descent (Earth)

def down(a, r=MR, c=MC):
    return np.asarray(Image.fromarray(np.asarray(a, np.float32), mode="F").resize((c, r), Image.BOX), np.float64)

land = down(np.load("g9_land_v11b.npy").astype(np.float32)) > 0.5
depth0 = down(np.load("g9_bathy_v13.npy"))
S = np.load("ebm_seasonal_v13.npz")
sig_w = down(np.nan_to_num(S["sigma_winter"].astype(np.float32), nan=0.0))
T_w = down(np.nan_to_num(S["T_winter"].astype(np.float32), nan=0.0))
T_ann = down(np.load("l5_winds_v13.npz")["T"])
ocean0 = ~land

LATm = np.linspace(90 - 90 / MR, -90 + 90 / MR, MR)
LONm = np.linspace(0, 360, MC, endpoint=False)
CA_M2 = (R_M**2) * np.radians(360.0 / MC) * (
    np.sin(np.radians(LATm + 90.0 / MR)) - np.sin(np.radians(LATm - 90.0 / MR)))

# The three gateways measured at 60N (find_north_basins_v13.py)
GW = {"G1": (219.9, 337.2), "G2": (108.7, 196.9), "G3": (1.3, 78.6)}

def lonband(lo0, lo1):
    return ((LONm >= lo0) & (LONm <= lo1)) if lo1 > lo0 else ((LONm >= lo0) | (LONm <= lo1))

def apply_ridge(depth, lonmask=None, la_c=54.0, half_width=1.6, crest=RIDGE_CREST):
    """Raise the sea floor to `crest` along a latitude band, smoothly.

    The ridge must be placed against the coastline AT ITS OWN LATITUDE. The first version
    used the gateway longitudes measured at 60N and laid the ridge at 54N, where the
    coastline is different -- it left an 79-108E leak open to 5,229 m and nothing enclosed.
    lonmask=None now means "every ocean cell on this latitude circle", which is what a
    closed ring actually requires."""
    d = depth.copy()
    prof = np.clip(1.0 - np.abs(LATm - la_c) / half_width, 0.0, 1.0)[:, None]
    lm = np.ones(MC, bool) if lonmask is None else lonmask
    band = lm[None, :] & (~land)
    target = crest + (depth - crest) * (1.0 - prof)
    return np.where(band & (prof > 0), np.maximum(depth, target), depth)

def apply_ridge_meridional(depth, lon_c, la0, la1, half_width_deg=2.0, crest=RIDGE_CREST):
    """Raise the sea floor along a MERIDIAN between two latitudes -- the side wall of a
    compact sea. Half-width is in degrees of longitude, widened by 1/cos(lat) so the ridge
    keeps a constant GROUND width instead of pinching to nothing near the pole."""
    d = depth.copy()
    dlon = np.abs(((LONm - lon_c + 180.0) % 360.0) - 180.0)[None, :]
    hw = half_width_deg / np.maximum(np.cos(np.radians(LATm)), 0.15)[:, None]
    prof = np.clip(1.0 - dlon / hw, 0.0, 1.0)
    prof = prof * ((LATm >= la0) & (LATm <= la1))[:, None]
    target = crest + (depth - crest) * (1.0 - prof)
    return np.where((prof > 0) & (~land), np.maximum(depth, target), depth)


def spill_field(depth, lat_s=40.0):
    """Priority flood: shallowest barrier each northern cell must cross to escape south."""
    ocean = ~land
    INF = 1e9
    spill = np.full((MR, MC), INF)
    row_s = int(np.argmin(np.abs(LATm - lat_s)))
    heap = []
    for j in range(MC):
        if ocean[row_s, j]:
            spill[row_s, j] = depth[row_s, j]
            heapq.heappush(heap, (depth[row_s, j], row_s, j))
    while heap:
        d, i, j = heapq.heappop(heap)
        if d > spill[i, j]:
            continue
        for di, dj in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            i2, j2 = i + di, (j + dj) % MC
            if not (row_s >= i2 >= 0) or not ocean[i2, j2]:
                continue
            nd = max(d, depth[i2, j2])
            if nd < spill[i2, j2] - 1e-9:
                spill[i2, j2] = nd
                heapq.heappush(heap, (nd, i2, j2))
    return spill

COAST_PTS = {"L/P north fjord": (57.0, 54.0), "Maris": (62.0, 95.0),
             "Sironia": (61.0, 347.0), "Kal Torith": (61.0, 212.0)}

def coasts_served(basin):
    """Which of the four test coasts have this basin's water on their doorstep?"""
    near = ndimage.binary_dilation(basin, np.ones((3, 3)), iterations=8)
    out = []
    for nm, (la, lo) in COAST_PTS.items():
        i = int(np.argmin(np.abs(LATm - la))); j = int(np.argmin(np.abs(LONm - lo)))
        if near[max(i-6, 0):i+7, max(j-6, 0):j+7].any():
            out.append(nm)
    return out


def evaluate(name, depth, note, surface_change):
    ocean = ~land
    spill = spill_field(depth)
    north = ocean & (LATm[:, None] >= 52.0)
    # THE BASIN IS THE TRAPPED REGION, NOT "ALL NORTHERN OCEAN". The first version scored
    # every proposal on the median spill depth of all water north of 55N. For a COMPACT sea
    # most of that water lies outside the walls, so a perfectly good basin was reported as
    # "not enclosed" because the ocean around it is still open. Score each basin on itself.
    trapped = north & (spill < 1e8) & (depth < spill - 100.0)
    lab, nlab = ndimage.label(trapped, structure=np.ones((3, 3)))
    for i in range(MR):
        a, b = lab[i, 0], lab[i, -1]
        if a and b and a != b:
            lab[lab == b] = a
    best, area = None, 0.0
    for k in range(1, nlab + 1):
        m = lab == k
        if not m.any():
            continue
        a = float((m.sum(1) * CA_M2).sum())
        if a > area:
            best, area = m, a
    if best is None or area < 1e11:
        print("\n%-34s  NOT ENCLOSED -- no trapped basin of usable size" % name)
        return dict(name=name, enclosed=False, note=note, surface_change=surface_change)
    basin = best
    med_sill = float(np.median(spill[basin]))
    n_coast = coasts_served(basin)
    # dense water supply: winter surface density inside the basin vs ambient outside at
    # the same latitudes but south of the ridge
    amb = ocean & (LATm[:, None] >= 45) & (LATm[:, None] < 52)
    d_sigma = float(np.nanmean(sig_w[basin]) - np.nanmean(sig_w[amb]))
    d_sigma = max(d_sigma, 0.05)
    g_prime = G_CE * d_sigma / RHO_W

    # overflow: take the SMALLER of the rotating-hydraulic and width-limited estimates
    f_sill = 2 * OMEGA * np.sin(np.radians(56.0))
    h_pool = float(np.mean(np.clip(spill[basin] - depth[basin], 0, 800)))
    h_pool = min(h_pool, 400.0)                   # dense pool thickness above the crest
    Q_rot = g_prime * h_pool**2 / (2 * f_sill)
    # width of the gateway(s) still open at the crest
    crest_row = int(np.argmin(np.abs(LATm - 54.0)))
    open_w = float((ocean[crest_row] & (depth[crest_row] < RIDGE_CREST - 50)).sum()
                   * 2 * np.pi * R_M * np.cos(np.radians(54.0)) / MC)
    W_eff = max(open_w, 50e3)
    Q_wid = W_eff * h_pool * np.sqrt(max(g_prime * h_pool, 1e-9))
    Q = min(Q_rot, Q_wid)
    Q_tot = Q * ENTRAIN

    # heat: the return flow is warm surface water; basin warming set against radiative damping
    T_in = float(np.nanmean(T_ann[amb]))
    T_out = float(np.nanmean(T_w[basin]))
    dT_io = max(T_in - T_out, 0.5)
    heat_W = RHO_W * CP_W * Q_tot * dT_io
    flux = heat_W / area
    warming = flux / B_DAMP

    print("\n%-34s  %s" % (name, "SURFACE MAP CHANGES" if surface_change else "no surface change"))
    print("   %s" % note)
    print("   enclosed basin area   %8.2f M sq mi   median northern sill %6.0f m"
          % (area / 2.59e6 / 1e6, med_sill))
    print("   winter density excess %8.3f kg/m3     g' %.2e m/s2   dense pool %.0f m"
          % (d_sigma, g_prime, h_pool))
    print("   overflow: rotating %.2f Sv | width-limited %.2f Sv -> binding %.2f Sv"
          % (Q_rot / 1e6, Q_wid / 1e6, Q / 1e6))
    print("   with entrainment x%.1f  ->  %.1f Sv circulating" % (ENTRAIN, Q_tot / 1e6))
    print("   inflow %.1f C, outflow %.1f C, delta %.1f C -> %.1f W/m2 over the basin"
          % (T_in, T_out, dT_io, flux))
    print("   BASIN-MEAN WARMING  %+.1f C   (method reads ~1/3 high: realistic %+.1f C)"
          % (warming, warming * 0.67))
    print("   coasts served: %s" % (", ".join(n_coast) if n_coast else "NONE"))
    return dict(name=name, enclosed=True, area_M_sq_mi=round(area / 2.59e6 / 1e6, 2),
                median_sill_m=round(med_sill), d_sigma=round(d_sigma, 3),
                Q_sv=round(Q / 1e6, 2), Q_total_sv=round(Q_tot / 1e6, 1),
                dT_io=round(dT_io, 1), flux_W_m2=round(flux, 1),
                warming_C=round(warming, 1), warming_realistic_C=round(warming * 0.67, 1), coasts_served=n_coast,
                note=note, surface_change=surface_change)

print("=" * 78)
print("NORTHERN GEOMETRY PROPOSALS -- tested against the v13 fields")
print("=" * 78)
results = [evaluate("P0  baseline (as built)", depth0,
                    "the geography as it stands: three open gateways to 6,400 m", False)]

# --- P1: full polar ring ---------------------------------------------------------------
d1 = apply_ridge(depth0, None)
results.append(evaluate("P1  full polar ring", d1,
                        "one submarine ridge, crest -600 m, right around the polar ocean at "
                        "54N. Encloses everything north of it as a single sea.", False))

# --- P2: compact Marisian Sea ----------------------------------------------------------
# A Nordic-Seas-scale basin: the sector holding Maris and L/P's north fjord coast, walled by
# a ridge at 57N and two meridional ridges running to the pole.
d2 = apply_ridge(depth0, lonband(25.0, 125.0), la_c=57.0)
d2 = apply_ridge_meridional(d2, 25.0, 57.0, 90.0)
d2 = apply_ridge_meridional(d2, 125.0, 57.0, 90.0)
d2 = apply_ridge(d2, lonband(40.0, 80.0), la_c=57.0, crest=-427.0)   # the mouth = the Sill
results.append(evaluate("P2  compact Marisian Sea", d2,
                        "ridge at 57N from 25E to 125E plus meridional walls at 25E and 125E "
                        "running to the pole; the 40-80E stretch is left at the canon Sill "
                        "crest of -427 m as the mouth. Serves Maris and L/P north.", False))

# --- P2b: two compact seas -------------------------------------------------------------
d2b = d2.copy()
d2b = apply_ridge(d2b, lonband(185.0, 360.0), la_c=57.0)
d2b = apply_ridge_meridional(d2b, 185.0, 57.0, 90.0)
d2b = apply_ridge(d2b, lonband(200.0, 230.0), la_c=57.0, crest=-427.0)   # second mouth
results.append(evaluate("P2b two compact seas", d2b,
                        "P2 plus a second walled sea from 185E round to 360E with its own "
                        "mouth at 200-230E. Serves all four coasts, at half the overflow each.",
                        False))

# --- P3: compact sea with island arcs (map changes) ------------------------------------
d3 = apply_ridge(depth0, lonband(25.0, 125.0), la_c=57.0, crest=-40.0)
d3 = apply_ridge_meridional(d3, 25.0, 57.0, 90.0, crest=-40.0)
d3 = apply_ridge_meridional(d3, 125.0, 57.0, 90.0, crest=-40.0)
d3 = apply_ridge(d3, lonband(40.0, 80.0), la_c=57.0, crest=-427.0)
results.append(evaluate("P3  Marisian Sea, island arcs", d3,
                        "the P2 basin, but its walls shoal to -40 m: banks and island chains "
                        "that break the surface. New land, new coastline, new fjords.", True))

json.dump(results, open("north_geometry_proposals_v13.json", "w"), indent=2)
np.savez_compressed("north_geometry_proposals_v13.npz",
                    depth_P1=d1.astype(np.float32), depth_P2=d2.astype(np.float32),
                    depth_P2b=d2b.astype(np.float32), depth_P3=d3.astype(np.float32), land=land,
                    _meta=np.array(["Candidate northern geometries. Ridge crest -600 m is "
                                    "invisible at the surface (Greenland-Scotland is ~-600). "
                                    "P3 shoals to -40 m and DOES change the drawn map."]))
print("\nwrote north_geometry_proposals_v13.json/.npz")
